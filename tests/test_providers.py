#!/usr/bin/env python
"""
LLM Provider 测试

测试 OpenAIProvider、AnthropicProvider 和 LocalProvider 的基本功能。
"""

import os
import sys

# 添加 src 目录到路径（处理不同运行方式）
test_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(test_dir)
sys.path.insert(0, project_dir)

from src.core.providers import (
    LLMProvider,
    OpenAIProvider,
    AnthropicProvider,
    LocalProvider,
    create_provider,
    PROVIDER_REGISTRY
)


def test_local_provider():
    """测试本地提供商（无需 API key）"""
    provider = LocalProvider(model_name="local")

    # 测试生成响应
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello, how are you?"}
    ]

    response = provider.generate(messages, temperature=0.7)

    assert "content" in response
    assert response["model"] == "local"
    assert "Local Model Response" in response["content"]

    # 测试获取模型信息
    info = provider.get_model_info()
    assert info["provider"] == "local"

    print("PASS: test_local_provider")


def test_openai_provider_creation():
    """测试 OpenAIProvider 创建（不需要实际 API 调用）"""
    # 使用空的 API key 创建（不会进行实际调用）
    provider = OpenAIProvider(model_name="gpt-4")

    assert provider.model_name == "gpt-4"

    # 测试获取模型信息
    info = provider.get_model_info()
    assert info["provider"] == "openai"

    print("PASS: test_openai_provider_creation")


def test_anthropic_provider_creation():
    """测试 AnthropicProvider 创建（不需要实际 API 调用）"""
    # 使用空的 API key 创建（不会进行实际调用）
    provider = AnthropicProvider(model_name="claude-3-opus-20240229")

    assert provider.model_name == "claude-3-opus-20240229"

    # 测试获取模型信息
    info = provider.get_model_info()
    assert info["provider"] == "anthropic"

    print("PASS: test_anthropic_provider_creation")


def test_create_provider_factory():
    """测试 create_provider 工厂函数"""
    # 测试 OpenAI 提供商
    provider = create_provider("openai", model_name="gpt-4")
    assert isinstance(provider, OpenAIProvider)
    assert provider.model_name == "gpt-4"

    # 测试 Anthropic 提供商
    provider = create_provider("anthropic", model_name="claude-3-opus-20240229")
    assert isinstance(provider, AnthropicProvider)
    assert provider.model_name == "claude-3-opus-20240229"

    # 测试 Local 提供商
    provider = create_provider("local", model_name="local")
    assert isinstance(provider, LocalProvider)

    # 测试无效提供商名称
    try:
        create_provider("invalid_provider")
        assert False, "Should raise ValueError"
    except ValueError as e:
        assert "Unsupported provider" in str(e)

    print("PASS: test_create_provider_factory")


def test_provider_registry():
    """测试提供商注册表"""
    assert "openai" in PROVIDER_REGISTRY
    assert "anthropic" in PROVIDER_REGISTRY

    # 检查描述内容
    assert "GPT-4" in PROVIDER_REGISTRY["openai"]
    assert "Claude" in PROVIDER_REGISTRY["anthropic"]

    print("PASS: test_provider_registry")


def test_abc_inheritance():
    """测试抽象基类继承"""
    # 所有 provider 都应该是 LLMProvider 的子类
    local = LocalProvider()
    openai = OpenAIProvider(api_key="")
    anthropic = AnthropicProvider(api_key="")

    assert isinstance(local, LLMProvider)
    assert isinstance(openai, LLMProvider)
    assert isinstance(anthropic, LLMProvider)

    print("PASS: test_abc_inheritance")


def run_all_provider_tests():
    """运行所有 provider 测试"""
    tests = [
        test_local_provider,
        test_openai_provider_creation,
        test_anthropic_provider_creation,
        test_create_provider_factory,
        test_provider_registry,
        test_abc_inheritance,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"FAIL: {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"ERROR: {test.__name__}: {type(e).__name__}: {e}")
            failed += 1

    print(f"\n{'='*50}")
    print(f"Provider Tests: {passed} passed, {failed} failed")
    print('='*50)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(run_all_provider_tests())
