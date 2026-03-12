"""
LLM Provider Abstraction - LLM 提供商抽象层

支持多个 LLM 提供商（OpenAI、Anthropic、本地模型等）。
"""

import os
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any


class LLMProvider(ABC):
    """LLM 提供商抽象基类"""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gpt-4"):
        """
        初始化 LLM 提供商

        Args:
            api_key: API 密钥
            model_name: 模型名称
        """
        self.api_key = api_key or os.environ.get(f"{self.__class__.__name__.upper()}_API_KEY")
        self.model_name = model_name

    @abstractmethod
    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        生成响应

        Args:
            messages: 消息列表，格式：[{"role": "system", "content": "..."}, ...]
            temperature: 温度参数
            max_tokens: 最大 token 数量（可选）

        Returns:
            dict 包含：
            - content: 生成的文本内容
            - model: 使用的模型名称
            - usage: Token 使用情况（如果可用）
        """
        pass

    @abstractmethod
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI LLM 提供商"""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gpt-4"):
        """
        初始化 OpenAI 提供商

        Args:
            api_key: API 密钥（从 OPENAI_API_KEY 环境变量读取）
            model_name: 模型名称（默认 gpt-4）
        """
        super().__init__(api_key, model_name)
        self._client = None

    def _get_client(self):
        """获取 OpenAI 客户端"""
        if self._client is not None:
            return self._client

        try:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key)
            return self._client
        except ImportError:
            raise ImportError(
                "OpenAI package not installed. Install with: pip install openai"
            )

    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        使用 OpenAI API 生成响应

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大 token 数量（可选）

        Returns:
            dict 包含：content, model, usage
        """
        client = self._get_client()

        response = client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

        return {
            "content": response.choices[0].message.content.strip(),
            "model": self.model_name,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens if hasattr(response, 'usage') else None,
                "completion_tokens": response.usage.completion_tokens if hasattr(response, 'usage') else None,
                "total_tokens": response.usage.total_tokens if hasattr(response, 'usage') else None
            }
        }

    def get_model_info(self) -> Dict[str, Any]:
        """获取 OpenAI 模型信息"""
        return {
            "provider": "openai",
            "model": self.model_name,
            "type": "chat"
        }


class AnthropicProvider(LLMProvider):
    """Anthropic (Claude) LLM 提供商"""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "claude-3-opus-20240229"):
        """
        初始化 Anthropic 提供商

        Args:
            api_key: API 密钥（从 ANTHROPIC_API_KEY 环境变量读取）
            model_name: 模型名称（默认 claude-3-opus-20240229）
        """
        super().__init__(api_key, model_name)
        self._client = None

    def _get_client(self):
        """获取 Anthropic 客户端"""
        if self._client is not None:
            return self._client

        try:
            import anthropic
            self._client = anthropic.Anthropic(api_key=self.api_key)
            return self._client
        except ImportError:
            raise ImportError(
                "Anthropic package not installed. Install with: pip install anthropic"
            )

    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        使用 Anthropic API 生成响应

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大 token 数量（可选）

        Returns:
            dict 包含：content, model, usage
        """
        client = self._get_client()

        # 转换消息格式（Anthropic 使用 system 角色）
        system_prompt = ""
        chat_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_prompt += msg["content"]
            else:
                chat_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

        response = client.messages.create(
            model=self.model_name,
            system=system_prompt,
            messages=chat_messages,
            temperature=temperature,
            max_tokens=max_tokens or 1024
        )

        return {
            "content": response.content[0].text.strip() if hasattr(response.content[0], 'text') else str(response.content[0]),
            "model": self.model_name,
            "usage": {
                "input_tokens": response.usage.input_tokens if hasattr(response.usage, 'input_tokens') else None,
                "output_tokens": response.usage.output_tokens if hasattr(response.usage, 'output_tokens') else None
            }
        }

    def get_model_info(self) -> Dict[str, Any]:
        """获取 Anthropic 模型信息"""
        return {
            "provider": "anthropic",
            "model": self.model_name,
            "type": "chat"
        }


class LocalProvider(LLMProvider):
    """
    本地 LLM 提供商（用于本地模型或模拟测试）

    当没有 API key 时，返回预设的响应。
    """

    def __init__(self, api_key: Optional[str] = None, model_name: str = "local"):
        """
        初始化本地提供商

        Args:
            api_key: API 密钥（忽略，本地模式不需要）
            model_name: 模型名称
        """
        super().__init__(None, model_name)

    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        使用本地模式生成响应（模拟）

        Args:
            messages: 消息列表
            temperature: 温度参数（忽略）
            max_tokens: 最大 token 数量（可选）

        Returns:
            dict 包含：content, model, usage
        """
        # 构建一个简单的响应
        user_message = ""
        for msg in messages:
            if msg["role"] == "user":
                user_message = msg["content"]
                break

        return {
            "content": f"[Local Model Response]\nAnalyzing: {user_message[:50]}...",
            "model": self.model_name,
            "usage": None
        }

    def get_model_info(self) -> Dict[str, Any]:
        """获取本地模型信息"""
        return {
            "provider": "local",
            "model": self.model_name,
            "type": "chat"
        }


# Provider factory function
def create_provider(provider_name: str, api_key: Optional[str] = None, model_name: str = "gpt-4") -> LLMProvider:
    """
    创建指定类型的 LLM 提供商

    Args:
        provider_name: 提供商名称（"openai", "anthropic", "local"）
        api_key: API 密钥
        model_name: 模型名称

    Returns:
        LLMProvider 实例

    Raises:
        ValueError: 如果/provider_name 不支持
    """
    provider_map = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "local": LocalProvider,
    }

    if provider_name.lower() not in provider_map:
        raise ValueError(
            f"Unsupported provider: {provider_name}. "
            f"Supported providers: {list(provider_map.keys())}"
        )

    # 从环境变量读取 API key（如果未提供）
    if api_key is None and provider_name == "openai":
        api_key = os.environ.get("OPENAI_API_KEY")
    elif api_key is None and provider_name == "anthropic":
        api_key = os.environ.get("ANTHROPIC_API_KEY")

    return provider_map[provider_name.lower()](api_key=api_key, model_name=model_name)


# Provider registry
PROVIDER_REGISTRY: Dict[str, str] = {
    "openai": "OpenAI GPT-4 系列模型",
    "anthropic": "Anthropic Claude 系列模型",
    "local": "本地/模拟模型（无 API 调用）",
}
