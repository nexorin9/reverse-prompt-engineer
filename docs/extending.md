# Reverse Prompt Engineer - 扩展指南

## 目录

- [概述](#概述)
- [添加新的模式检测器](#添加新的模式检测器)
- [添加新的 LLM 提供商](#添加新的-llm-提供商)
- [修改 CLI 接口](#修改-cli-接口)
- [自定义推理策略](#自定义推理策略)

## 概述

Reverse Prompt Engineer 设计为高度可扩展的系统。本文档介绍如何：

1. 添加新的模式检测器
2. 集成新的 LLM 提供商
3. 扩展 CLI 功能
4. 自定义推理策略

## 添加新的模式检测器

### 步骤 1：在 patterns.py 中添加新方法

```python
# src/core/patterns.py

class OutputPattern:
    def detect_new_pattern(self, output: str) -> Optional[Dict[str, Any]]:
        """
        检测新模式

        Args:
            output: 输出内容

        Returns:
            dict 包含检测结果，或 None
        """
        # 实现检测逻辑
        pattern = r'your_regex_here'
        if re.search(pattern, output):
            return {
                "feature": "detected",
                "details": "additional info"
            }
        return None
```

### 步骤 2：在 InversePrompter 中集成

```python
# src/core/inverse_prompt.py

class InversePrompter:
    def _rule_based_inference(self, output: str) -> Dict[str, Any]:
        # ... 现有模式检测 ...

        # 添加新的模式检测
        new_match = self._detect_new_pattern(output)
        if new_match:
            return {
                "success": True,
                "prompt": f"Please follow the new pattern{new_match.get('info', '')}",
                "details": {"pattern": "new", **new_match}
            }

        # ... 其他模式 ...
```

### 步骤 3：添加测试

```python
# tests/test_patterns.py

def test_detect_new_pattern():
    """Test new pattern detection"""
    pattern = OutputPattern()

    result = pattern.detect_new_pattern("your_test_input")
    assert result is not None
    assert result["feature"] == "detected"
```

## 添加新的 LLM 提供商

### 步骤 1：创建提供商类

```python
# src/core/providers.py

class NewProvider(LLMProvider):
    """New LLM Provider"""

    def __init__(self, api_key=None, model_name="gpt-4"):
        super().__init__(api_key, model_name)
        self._client = None

    def _get_client(self):
        """Initialize and return client"""
        if self._client is not None:
            return self._client

        # Initialize your API client here
        # from your_api import Client
        # self._client = Client(api_key=self.api_key)

        raise NotImplementedError("Client initialization not implemented")

    def generate(self, messages, temperature=0.7, max_tokens=None):
        """Generate response using the provider's API"""
        client = self._get_client()

        # Call the API
        # response = client.generate(...)

        return {
            "content": "response content",
            "model": self.model_name,
            "usage": None
        }

    def get_model_info(self):
        """Get provider model information"""
        return {
            "provider": "new_provider",
            "model": self.model_name,
            "type": "chat"
        }
```

### 步骤 2：在 providers.py 中注册

```python
# src/core/providers.py

PROVIDER_REGISTRY = {
    "openai": "OpenAI GPT-4 系列模型",
    "anthropic": "Anthropic Claude 系列模型",
    "local": "本地/模拟模型（无 API 调用）",
    "new_provider": "Your New Provider Name",  # 添加新提供商
}
```

### 步骤 3：在 InversePrompter 中集成

```python
# src/core/inverse_prompt.py

class InversePrompter:
    def _get_provider(self) -> LLMProvider:
        if self._provider_instance is not None:
            return self._provider_instance

        provider_map = {
            "openai": OpenAIProvider,
            "anthropic": AnthropicProvider,
            "local": LocalProvider,
            "new_provider": NewProvider,  # 添加新提供商
        }

        provider_class = provider_map.get(self.provider.lower(), OpenAIProvider)

        if self.provider.lower() == "new_provider":
            api_key = self.api_key or os.environ.get("NEW_PROVIDER_API_KEY")
            self._provider_instance = provider_class(api_key=api_key, model_name=self.model_name)

        # ... 其他提供商 ...
```

### 步骤 4：添加测试

```python
# tests/test_providers.py

def test_new_provider():
    """Test new provider initialization"""
    from src.core.providers import NewProvider

    provider = NewProvider(api_key="test_key", model_name="model")
    assert provider.api_key == "test_key"
    assert provider.model_name == "model"
```

## 修改 CLI 接口

### 添加新参数

```python
# src/cli/main.py

def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(...)

    # 添加新参数
    parser.add_argument(
        "--new-flag",
        action="store_true",
        help="Enable new feature"
    )

    return parser
```

### 处理新参数

```python
def main(args=None):
    parsed_args = parser.parse_args(args)

    if parsed_args.new_flag:
        # 实现新功能
        print("New feature enabled!")

    # ...
```

### 添加格式化输出

```python
def format_output(result: dict, output_format: str) -> str:
    if output_format == "new_format":
        # 自定义输出格式
        return f"Custom format: {result['prompt']}"

    # ... 其他格式 ...
```

## 自定义推理策略

### 方法 1：修改置信度计算

```python
# src/core/inverse_prompt.py

class InversePrompter:
    def _calculate_confidence(self, result: Dict[str, Any], output: str) -> float:
        base_score = super()._calculate_confidence(result, output)

        # 自定义调整
        if len(output) > 1000:
            base_score += 0.1  # 长输出更可信

        return min(max(base_score, 0.0), 1.0)
```

### 方法 2：添加自定义模式匹配

```python
class InversePrompter:
    def _rule_based_inference(self, output: str) -> Dict[str, Any]:
        # 添加自定义匹配逻辑
        if self._is_special_case(output):
            return {
                "success": True,
                "prompt": "Special prompt for custom case",
                "details": {"pattern": "custom"}
            }

        # ... 现有匹配 ...

    def _is_special_case(self, output: str) -> bool:
        """Check if output matches special pattern"""
        return "special_text" in output
```

### 方法 3：自定义 LLM 提示

```python
class InversePrompter:
    def _llm_assisted_inference(self, output: str) -> Dict[str, Any]:
        # 自定义 meta-prompt
        prompt_template = """你是一个专业的反向提示工程师。

Output:
{output}

请分析输出并推断最可能的 prompt：
"""

        # ... 使用自定义提示 ...
```

### 方法 4：修改 fallback 策略

```python
class InversePrompter:
    def infer(self, output: str, confidence_score=False) -> Dict[str, Any]:
        # 自定义 fallback 策略
        rule_result = self._rule_based_inference(output)

        if not rule_result["success"]:
            # 可以选择不使用 LLM，而是返回默认 prompt
            return {
                "prompt": "Please provide well-structured output",
                "method": "fallback",
                "details": {"reason": "no_pattern_match"}
            }

        # ... 现有逻辑 ...
```

## 性能优化

### 添加预处理

```python
class InversePrompter:
    def _preprocess_output(self, output: str) -> str:
        """Preprocess output before inference"""
        # Remove extra whitespace
        return ' '.join(output.split())

    def infer(self, output: str, confidence_score=False) -> Dict[str, Any]:
        output = self._preprocess_output(output)
        # ... 现有逻辑 ...
```

### 批量处理优化

```python
class InversePrompter:
    def batch_infer(self, outputs: List[str], confidence_score=False) -> List[Dict]:
        """Batch process multiple outputs"""
        results = []

        for output in outputs:
            result = self.infer(output, confidence_score)
            results.append(result)

        return results
```

## 示例：完整扩展

以下是一个完整的示例，添加一个新的"代码片段"模式检测器：

```python
# src/core/patterns.py
class OutputPattern:
    def detect_code_snippet(self, output: str) -> Optional[Dict[str, Any]]:
        """Detect code snippet patterns"""
        # 检查单行代码
        single_line = r'^\s*[\w\.]+\s*\('
        if re.match(single_line, output):
            return {"pattern": "single_call", "code_type": "method_call"}

        return None

# src/core/inverse_prompt.py
class InversePrompter:
    def _rule_based_inference(self, output: str) -> Dict[str, Any]:
        # ... 现有检测 ...

        code_snippet = self._detect_code_snippet(output)
        if code_snippet:
            return {
                "success": True,
                "prompt": "Please provide a method call or function invocation",
                "details": {"pattern": "code_snippet", **code_snippet}
            }

        # ... 其他检测 ...
```
