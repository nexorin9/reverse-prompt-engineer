"""
Inverse Prompt Engine - 反向提示推理核心模块
给定 LLM 的输出，自动推测最可能的 prompt。

功能：
- 基于规则的模式匹配（JSON、代码块、Markdown）
- 使用 LLM 进行复杂情况推断
- 置信度评分系统
- 性能缓存机制（LRU cache）
"""

import os
import re
import time
import hashlib
from typing import Optional, Dict, Any, List, Tuple, Callable
from functools import wraps

# 导入 providers 模块
from src.core.providers import (
    LLMProvider,
    OpenAIProvider,
    AnthropicProvider,
    LocalProvider,
    create_provider
)


def simple_lru_cache(maxsize: int = 100):
    """
    简单的 LRU 缓存装饰器

    Args:
        maxsize: 最大缓存数量
    """
    def decorator(func: Callable) -> Callable:
        cache: Dict[str, Tuple[float, Any]] = {}
        order: List[str] = []

        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存 key（基于函数参数）
            cache_key = hashlib.md5(
                str(args).encode() + str(sorted(kwargs.items())).encode()
            ).hexdigest()

            current_time = time.time()

            # 检查缓存
            if cache_key in cache:
                timestamp, result = cache[cache_key]
                # 简单的过期时间检查（30分钟）
                if current_time - timestamp < 1800:
                    return result

            # 缓存未命中，执行函数
            result = func(*args, **kwargs)

            # 更新缓存
            cache[cache_key] = (current_time, result)
            order.append(cache_key)

            # 移除旧缓存（LRU）
            while len(order) > maxsize:
                old_key = order.pop(0)
                if old_key in cache:
                    del cache[old_key]

            return result

        return wrapper
    return decorator


class InversePrompter:
    """
    反向提示推理引擎

    功能：
    - 基于规则的模式匹配（JSON、代码块、Markdown）
    - 使用 LLM 进行复杂情况推断
    - 置信度评分系统
    """

    def __init__(
        self,
        model_name: str = "gpt-4",
        api_key: Optional[str] = None,
        provider: str = "openai",
        use_cache: bool = True
    ):
        """
        初始化 InversePrompter

        Args:
            model_name: 使用的模型名称（默认 gpt-4）
            api_key: API 密钥（从环境变量 OPENAI_API_KEY 读取）
            provider: LLM 提供商（"openai", "anthropic" 等）
            use_cache: 是否启用缓存（默认 True）
        """
        self.model_name = model_name
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.provider = provider
        self.use_cache = use_cache

        # 置信度阈值
        self.confidence_threshold = 0.5

        # LLM 提供商实例（延迟初始化）
        self._provider_instance: Optional[LLMProvider] = None

        # 规则匹配结果缓存（key: output hash, value: result）
        self._rule_cache: Dict[str, Dict[str, Any]] = {}

        # 缓存统计信息
        self.cache_stats = {"hits": 0, "misses": 0}

    def infer(
        self,
        output: str,
        confidence_score: bool = False
    ) -> Dict[str, Any]:
        """
        给定输出，推断最可能的 prompt

        Args:
            output: LLM 的输出内容
            confidence_score: 是否返回置信度

        Returns:
            dict 包含：
            - prompt: 推断出的 prompt 字符串
            - confidence: 置信度分数（如果请求）
            - method: 使用的方法（"rule_based" 或 "llm_assisted"）
            - details: 额外信息（如匹配模式）
        """
        # 清理输出
        output = output.strip()

        # 生成缓存 key
        cache_key = hashlib.md5(output.encode()).hexdigest() if self.use_cache else None

        # 尝试从缓存读取规则匹配结果
        if self.use_cache and cache_key and cache_key in self._rule_cache:
            cached_result = self._rule_cache[cache_key]
            result = {
                "prompt": cached_result["prompt"],
                "method": "rule_based",
                "details": cached_result.get("details", {})
            }
            self.cache_stats["hits"] += 1

            if confidence_score:
                confidence = self._calculate_confidence(cached_result, output)
                result["confidence"] = confidence

            return result

        # 尝试规则匹配
        rule_result = self._rule_based_inference(output)

        if cache_key:
            self._rule_cache[cache_key] = rule_result
            self.cache_stats["misses"] += 1

        if rule_result["success"]:
            result = {
                "prompt": rule_result["prompt"],
                "method": "rule_based",
                "details": rule_result.get("details", {})
            }

            if confidence_score:
                confidence = self._calculate_confidence(rule_result, output)
                result["confidence"] = confidence

            return result

        # 规则匹配失败，使用 LLM 辅助推断
        llm_result = self._llm_assisted_inference(output)

        result = {
            "prompt": llm_result["prompt"],
            "method": "llm_assisted",
            "details": {"fallback_reason": rule_result.get("reason", "no matching pattern")}
        }

        if confidence_score:
            confidence = self._calculate_confidence(llm_result, output)
            result["confidence"] = confidence

        return result

    def _rule_based_inference(self, output: str) -> Dict[str, Any]:
        """
        基于规则的模式匹配推断

        Args:
            output: LLM 的输出内容

        Returns:
            dict 包含：
            - success: 是否成功匹配
            - prompt: 推断出的 prompt（如果成功）
            - reason: 失败原因（如果不成功）
            - details: 额外信息
        """
        # 尝试多种模式

        # 模式1: JSON 输出
        json_match = self._detect_json_pattern(output)
        if json_match:
            return {
                "success": True,
                "prompt": f"Please output a valid JSON object{json_match.get('structure_info', '')}",
                "details": {"pattern": "json", **json_match}
            }

        # 模式2: 代码块输出
        code_match = self._detect_code_pattern(output)
        if code_match:
            return {
                "success": True,
                "prompt": f"Please write a{code_match.get('language', '')} code block",
                "details": {"pattern": "code", **code_match}
            }

        # 模式3: Markdown 输出
        md_match = self._detect_markdown_pattern(output)
        if md_match:
            return {
                "success": True,
                "prompt": f"Please format your response using Markdown{md_match.get('structure_info', '')}",
                "details": {"pattern": "markdown", **md_match}
            }

        # 模式4: 列表/枚举输出
        list_match = self._detect_list_pattern(output)
        if list_match:
            return {
                "success": True,
                "prompt": f"Please provide a{list_match.get('format', '')} list",
                "details": {"pattern": "list", **list_match}
            }

        # 模式5: 问答格式输出
        qa_match = self._detect_qa_pattern(output)
        if qa_match:
            return {
                "success": True,
                "prompt": "Please answer the following question",
                "details": {"pattern": "qa", **qa_match}
            }

        # 模式6: 表格输出
        table_match = self._detect_table_pattern(output)
        if table_match:
            return {
                "success": True,
                "prompt": f"Please format your response as a{table_match.get('type', '')} table",
                "details": {"pattern": "table", **table_match}
            }

        # 没有匹配到任何模式
        return {
            "success": False,
            "reason": "no matching pattern found in output",
            "details": {}
        }

    def _llm_assisted_inference(self, output: str) -> Dict[str, Any]:
        """
        使用 LLM 进行复杂情况的反向推断

        Args:
            output: LLM 的输出内容

        Returns:
            dict 包含：
            - prompt: 推断出的 prompt
            - success: 是否成功
        """
        # 构建 meta-prompt 用于反向推断
        prompt_template = """你是一个反向提示工程师。你的任务是根据 LLM 的输出，推测最可能的原始 prompt。
请分析以下输出内容，并给出最可能的 prompt。

Output:
{output}

请只返回推断出的 prompt（不超过 100 字），不要添加其他解释：
"""

        # 如果没有 API key，返回一个通用的 fallback
        if not self.api_key:
            return {
                "prompt": f"Please analyze the following content and respond appropriately:\n\n{output[:200]}...",
                "success": False,
                "reason": "no_api_key_available"
            }

        try:
            # 使用 provider 获取 LLM 响应
            provider = self._get_provider()
            response = provider.generate(
                messages=[
                    {"role": "system", "content": "You are a helpful assistant specialized in reverse prompt engineering."},
                    {"role": "user", "content": prompt_template.format(output=output[:1000])}
                ],
                temperature=0.7
            )

            inferred_prompt = response["content"].strip()

            return {
                "prompt": inferred_prompt,
                "success": True
            }

        except Exception as e:
            # Fallback: 返回通用 prompt
            return {
                "prompt": f"Please analyze the following content and respond in a structured format:\n\n{output[:500]}...",
                "success": False,
                "reason": str(e)
            }

    def _get_provider(self) -> LLMProvider:
        """
        获取 LLM 提供商实例

        Returns:
            LLMProvider 实例
        """
        if self._provider_instance is not None:
            return self._provider_instance

        # 根据 provider 名称创建对应的实例
        provider_map = {
            "openai": OpenAIProvider,
            "anthropic": AnthropicProvider,
            "local": LocalProvider,
        }

        provider_class = provider_map.get(self.provider.lower(), OpenAIProvider)

        if self.provider.lower() == "openai":
            api_key = self.api_key or os.environ.get("OPENAI_API_KEY")
            self._provider_instance = provider_class(api_key=api_key, model_name=self.model_name)
        elif self.provider.lower() == "anthropic":
            api_key = self.api_key or os.environ.get("ANTHROPIC_API_KEY")
            self._provider_instance = provider_class(api_key=api_key, model_name=self.model_name)
        else:
            # local 或其他提供商
            self._provider_instance = LocalProvider(model_name=self.model_name)

        return self._provider_instance

    # ========== 模式检测方法 ==========

    def _detect_json_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测 JSON 输出模式

        Args:
            output: 输出内容

        Returns:
            dict 包含结构信息，或 None
        """
        # 去除首尾空白
        output = output.strip()

        # 检查是否是纯 JSON 对象
        json_pattern = r'^\s*\{[^{}]*\}\s*$'
        if re.match(json_pattern, output, re.DOTALL):
            # 简单的 JSON 对象
            return {"structure_info": " (e.g., {\"key\": \"value\"})"}

        # 检查是否包含多个键值对（提示需要结构化输出）
        if re.search(r'"\w+"\s*:\s*"[^"]*"', output):
            return {
                "structure_info": " with key-value pairs (e.g., {\"name\": \"Alice\", \"age\": 30})"
            }

        # 检查 JSON 数组
        if re.match(r'^\s*\[.*\]\s*$', output, re.DOTALL):
            return {"structure_info": " as a JSON array"}

        return None

    def _detect_code_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测代码块输出模式

        Args:
            output: 输出内容

        Returns:
            dict 包含语言信息，或 None
        """
        # 检查代码块标记
        code_block_pattern = r'```(\w*)\s*([\s\S]*?)\s*```'
        match = re.search(code_block_pattern, output)

        if match:
            language = match.group(1) or "code"
            return {"language": f" {language}"}

        # 检查常见的代码模式
        code_indicators = [
            (r'import\s+\w+', "Python"),
            (r'\b(public|private|class|void)\b', "Java/C#"),
            (r'\b(int|float|string|bool)\s+\w+\s*=', "Typed language"),
            (r'<\w+>.*</\w+>', "HTML/XML"),
        ]

        for pattern, lang in code_indicators:
            if re.search(pattern, output):
                return {"language": f" {lang}"}

        # 检查缩进代码（Markdown 格式）
        lines = output.split('\n')
        indented_lines = [l for l in lines if l.startswith('    ') or l.startswith('\t')]

        if len(indented_lines) > 2:
            return {"language": " code"}

        return None

    def _detect_markdown_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测 Markdown 输出模式

        Args:
            output: 输出内容

        Returns:
            dict 包含结构信息，或 None
        """
        md_indicators = [
            (r'#\s+', " headings"),
            (r'>\s+', " blockquotes"),
            (r'-\s+|\*\s+|\d+\.\s+', " lists"),
            (r'\[.*\]\(.*\)', " links"),
            (r'!\[.*\]\(.*\)', " images"),
        ]

        found = []
        for pattern, desc in md_indicators:
            if re.search(pattern, output):
                found.append(desc)

        if found:
            return {"structure_info": f" with{', '.join(found)}"}

        return None

    def _detect_list_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测列表输出模式

        Args:
            output: 输出内容

        Returns:
            dict 包含格式信息，或 None
        """
        lines = output.strip().split('\n')

        # 统计列表行数
        list_lines = 0
        for line in lines:
            if re.match(r'^[-*]\s+|\d+\.\s+', line.strip()):
                list_lines += 1

        total_lines = len([l for l in lines if l.strip()])

        if total_lines > 0 and list_lines / total_lines > 0.5:
            return {"format": " bullet or numbered"}

        return None

    def _detect_qa_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测问答格式输出模式

        Args:
            output: 输出内容

        Returns:
            dict 包含信息，或 None
        """
        # 检查 Q/A 或 Question/Answer 格式
        if re.search(r'\bQ:\s*(.+?)\s*\n\s*A:\s*(.+)', output, re.IGNORECASE | re.DOTALL):
            return {"format": " Q&A format"}

        # 检查以 "Question:" 开头，"Answer:" 或 "A:" 结尾
        if re.match(r'Question:', output, re.IGNORECASE) or \
           re.search(r'\bQuestion\s*:\s*(.+)', output, re.IGNORECASE):
            return {"format": " question-answer"}

        return None

    def _detect_table_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测表格输出模式

        Args:
            output: 输出内容

        Returns:
            dict 包含类型信息，或 None
        """
        # 检查 Markdown 表格
        if re.search(r'\|\s*[-:]+\s*\|', output):
            return {"type": " markdown"}

        # 检查制表符分隔的表格
        lines = output.split('\n')
        pipe_count = [l.count('|') for l in lines if '|' in l]

        if len(pipe_count) > 1 and len(set(pipe_count)) == 1:
            return {"type": " pipe-delimited"}

        # 检查制表符分隔
        tab_lines = [l for l in lines if '\t' in l]
        if len(tab_lines) >= 2:
            return {"type": " tab-separated"}

        return None

    def _calculate_confidence(self, result: Dict[str, Any], output: str) -> float:
        """
        计算推断结果的置信度

        Args:
            result: 推断结果
            output: 原始输出

        Returns:
            置信度分数 (0-1)
        """
        base_score = 0.5

        # 方法类型加权
        method_scores = {
            "rule_based": 0.8,
            "llm_assisted": 0.5
        }
        base_score *= method_scores.get(result.get("method", ""), 0.5)

        # 检查输出长度对规则匹配的影响
        output_len = len(output.strip())
        if output_len > 100:
            base_score += 0.1

        # 规则匹配的具体模式加权
        details = result.get("details", {})
        pattern = details.get("pattern", "")

        pattern_scores = {
            "json": 0.9,
            "markdown": 0.85,
            "code": 0.8,
            "list": 0.75,
            "qa": 0.7,
            "table": 0.7
        }

        if pattern:
            base_score = max(base_score, pattern_scores.get(pattern, 0.6))

        # 确保范围在 0-1
        return round(min(max(base_score, 0.0), 1.0), 2)

    def filter_results(
        self,
        results: List[Dict[str, Any]],
        confidence_threshold: float = None
    ) -> List[Dict[str, Any]]:
        """
        根据置信度过滤结果

        Args:
            results: 推断结果列表
            confidence_threshold: 置信度阈值（默认使用实例的 threshold）

        Returns:
            过滤后的结果列表
        """
        if confidence_threshold is None:
            confidence_threshold = self.confidence_threshold

        return [
            r for r in results
            if r.get("confidence", 0) >= confidence_threshold
        ]

    def clear_cache(self):
        """清空所有缓存"""
        self._rule_cache.clear()
        self.cache_stats = {"hits": 0, "misses": 0}

    def get_cache_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息

        Returns:
            dict 包含：cache_size, hits, misses, hit_rate
        """
        total = self.cache_stats["hits"] + self.cache_stats["misses"]
        hit_rate = self.cache_stats["hits"] / total if total > 0 else 0.0

        return {
            "cache_size": len(self._rule_cache),
            "hits": self.cache_stats["hits"],
            "misses": self.cache_stats["misses"],
            "hit_rate": round(hit_rate, 4)
        }
