"""
Output Pattern Detection - 输出模式匹配模块

检测常见输出结构（JSON、代码块、Markdown 等），并提取模板片段。
"""

import re
from typing import Optional, Dict, Any, List, Tuple


class OutputPattern:
    """
    输出模式检测类

    功能：
    - 检测 JSON、代码块、Markdown 等输出结构
    - 提取可替换的模板片段
    """

    def __init__(self):
        """初始化 OutputPattern"""
        self.patterns = self._compile_patterns()

    def _compile_patterns(self) -> Dict[str, re.Pattern]:
        """
        编译所有正则表达式模式

        Returns:
            字典，键为模式名称，值为编译的正则表达式
        """
        return {
            # JSON 模式
            "json_simple": re.compile(r'^\s*\{[^{}]*\}\s*$', re.DOTALL),
            "json_nested": re.compile(r'^\s*\{[\s\S]*\}\s*$'),
            "json_array": re.compile(r'^\s*\[.*\]\s*$', re.DOTALL),

            # 代码块模式
            "code_block": re.compile(r'```(\w*)\s*([\s\S]*?)\s*```', re.MULTILINE),
            "inline_code": re.compile(r'`[^`]+`'),

            # Markdown 模式
            "md_heading": re.compile(r'^#{1,6}\s+', re.MULTILINE),
            "md_list": re.compile(r'^[-*]\s+|\d+\.\s+', re.MULTILINE),
            "md_link": re.compile(r'\[([^\]]*)\]\(([^)]*)\)'),
            "md_image": re.compile(r'!\[[^\]]*\]\([^)]*\)'),
            "md_table": re.compile(r'\|\s*[-:]+\s*\|'),

            # 列表模式
            "list_item": re.compile(r'^[-*]\s+|\d+\.\s+', re.MULTILINE),

            # 问答模式
            "qa_format": re.compile(r'Q:\s*(.+?)\s*\n\s*A:\s*(.+)', re.IGNORECASE | re.DOTALL),
            "question_prefix": re.compile(r'^(Question|Q)\s*:', re.IGNORECASE),

            # 表格模式
            "table_pipe": re.compile(r'^\|.+\|$'),
            "table_delimiter": re.compile(r'\|\s*-+\|'),

            # 代码指示符
            "python_import": re.compile(r'import\s+\w+'),
            "java_class": re.compile(r'\b(public|private|class|void)\b'),
        }

    def detect_json_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测 JSON 输出并提取结构信息

        Args:
            output: 输出内容

        Returns:
            dict 包含：
            - is_json: 是否为 JSON
            - json_type: JSON 类型（object/array）
            - keys: 如果是对象，返回键名列表
            - depth: 嵌套深度
            或 None
        """
        output = output.strip()

        # 简单 JSON 对象
        if self.patterns["json_simple"].match(output):
            return {
                "is_json": True,
                "json_type": "object",
                "keys": self._extract_json_keys(output),
                "depth": 1
            }

        # JSON 数组
        if self.patterns["json_array"].match(output):
            return {
                "is_json": True,
                "json_type": "array",
                "keys": None,
                "depth": self._calculate_json_depth(output)
            }

        # 复杂嵌套 JSON
        if self.patterns["json_nested"].match(output):
            return {
                "is_json": True,
                "json_type": "object",
                "keys": self._extract_json_keys(output),
                "depth": self._calculate_json_depth(output)
            }

        return None

    def _extract_json_keys(self, json_str: str) -> Optional[List[str]]:
        """
        从 JSON 字符串中提取键名

        Args:
            json_str: JSON 字符串

        Returns:
            键名列表，或 None
        """
        # 简单的键值对模式
        pattern = r'"(\w+)"\s*:'
        matches = re.findall(pattern, json_str)
        return matches if matches else None

    def _calculate_json_depth(self, json_str: str) -> int:
        """
        计算 JSON 嵌套深度

        Args:
            json_str: JSON 字符串

        Returns:
            深度值
        """
        max_depth = 0
        current_depth = 0

        for char in json_str:
            if char == '{':
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char == '}':
                current_depth = max(0, current_depth - 1)

        return max_depth

    def detect_code_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测代码输出并提取语言类型和关键内容

        Args:
            output: 输出内容

        Returns:
            dict 包含：
            - is_code: 是否包含代码
            - language: 代码语言（如 python, java, html）
            - code_blocks: 代码块列表
            或 None
        """
        # 检查代码块标记
        match = self.patterns["code_block"].search(output)

        if match:
            language = match.group(1) or "generic"
            code_content = match.group(2).strip()

            return {
                "is_code": True,
                "language": language,
                "code_blocks": [code_content]
            }

        # 检查行内代码
        inline_matches = self.patterns["inline_code"].findall(output)
        if inline_matches:
            return {
                "is_code": True,
                "language": None,
                "code_blocks": inline_matches
            }

        # 检测特定语言的代码特征
        python_match = self.patterns["python_import"].search(output)
        java_match = self.patterns["java_class"].search(output)

        if python_match:
            return {
                "is_code": True,
                "language": "python",
                "code_blocks": None
            }
        elif java_match:
            return {
                "is_code": True,
                "language": "java/c#",
                "code_blocks": None
            }

        # 检查缩进代码（Markdown 格式）
        lines = output.split('\n')
        indented_lines = [l for l in lines if (l.startswith('    ') or l.startswith('\t')) and l.strip()]

        if len(indented_lines) >= 2:
            return {
                "is_code": True,
                "language": None,
                "code_blocks": None
            }

        return None

    def detect_markdown_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测 Markdown 结构

        Args:
            output: 输出内容

        Returns:
            dict 包含：
            - is_markdown: 是否为 Markdown
            - has_headings: 是否包含标题
            - has_lists: 是否包含列表
            - has_links: 是否包含链接
            - has_images: 是否包含图片
            - has_tables: 是否包含表格
            或 None
        """
        results = {
            "is_markdown": False,
            "has_headings": False,
            "has_lists": False,
            "has_links": False,
            "has_images": False,
            "has_tables": False
        }

        # 检查各项特征
        if self.patterns["md_heading"].search(output):
            results["has_headings"] = True

        if self.patterns["md_list"].search(output):
            results["has_lists"] = True

        if self.patterns["md_link"].search(output):
            results["has_links"] = True

        if self.patterns["md_image"].search(output):
            results["has_images"] = True

        if self.patterns["md_table"].search(output):
            results["has_tables"] = True

        # 如果有任何特征，返回结果
        has_any_feature = any(v for k, v in results.items() if k != "is_markdown")

        if has_any_feature:
            results["is_markdown"] = True
            return results

        return None

    def extract_template_fragments(self, output: str) -> List[Dict[str, Any]]:
        """
        从模式中提取可替换的模板片段

        Args:
            output: 输出内容

        Returns:
            模板片段列表，每个片段包含：
            - type: 片段类型（json, code, markdown 等）
            - content: 原始内容
            - template: 可替换的模板形式
            - placeholder: 占位符名称
        """
        fragments = []

        # 提取 JSON 模板
        json_result = self.detect_json_pattern(output)
        if json_result and json_result.get("keys"):
            template = self._create_json_template(json_result["keys"])
            fragments.append({
                "type": "json",
                "content": output,
                "template": template,
                "placeholder": "{json_content}"
            })

        # 提取代码模板
        code_result = self.detect_code_pattern(output)
        if code_result and code_result.get("code_blocks"):
            for i, code in enumerate(code_result["code_blocks"]):
                fragments.append({
                    "type": "code",
                    "content": code,
                    "template": f"```{{language}}\n{{code_content}}\n```",
                    "placeholder": "{code_block}"
                })

        # 提取 Markdown 模板
        md_result = self.detect_markdown_pattern(output)
        if md_result and md_result.get("is_markdown"):
            fragments.append({
                "type": "markdown",
                "content": output,
                "template": "{markdown_content}",
                "placeholder": "{markdown}"
            })

        # 提取列表模板
        list_matches = self.patterns["list_item"].findall(output)
        if len(list_matches) >= 3:
            template = "\n".join([f"{{item_{i}}}" for i in range(len(list_matches))])
            fragments.append({
                "type": "list",
                "content": output,
                "template": template,
                "placeholder": "{list_items}"
            })

        return fragments

    def _create_json_template(self, keys: List[str]) -> str:
        """
        创建 JSON 模板字符串

        Args:
            keys: 键名列表

        Returns:
            模板字符串
        """
        if not keys:
            return "{json_content}"

        items = []
        for key in keys[:5]:  # 最多显示 5 个键
            items.append(f'    "{key}": "{{{key}_value}}"')

        return "{\n" + ",\n".join(items) + "\n}"
