# Reverse Prompt Engineer - 架构设计文档

## 目录

- [概述](#概述)
- [架构总览](#架构总览)
- [模块详解](#模块详解)
- [数据流](#数据流)
- [扩展指南](#扩展指南)

## 概述

Reverse Prompt Engineer 采用模块化设计，主要包含以下核心组件：

```
┌─────────────────────────────────────────────────────────────┐
│                      CLI Interface                          │
│                    (src/cli/main.py)                        │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│                  InversePrompter                            │
│              (src/core/inverse_prompt.py)                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  - Rule-based inference                             │   │
│  │  - LLM-assisted inference                           │   │
│  │  - Confidence scoring                               │   │
│  │  - Result filtering                                   │   │
│  └─────────────────────────────────────────────────────┘   │
└───────────────────┬─────────────────────────────────────────┘
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
┌─────────────┐ ┌───────────┐ ┌──────────────┐
│  Patterns   │ │  LLM      │ │    Cache     │
│ (patterns)  │ │(providers)│ │   (LRU)      │
└─────────────┘ └───────────┘ └──────────────┘
```

## 架构总览

### 核心设计原则

1. **模块化**：每个功能独立成模块，便于测试和扩展
2. **策略模式**：LLM 提供商使用抽象接口，支持多种后端
3. **缓存优化**：LRU 缓存避免重复计算
4. **容错性**：规则匹配失败时自动 fallback 到 LLM

### 技术栈

- Python 3.8+
- Type hints for better IDE support
- pytest for testing
- argparse for CLI

## 模块详解

### 1. 核心推理引擎 (`src/core/inverse_prompt.py`)

#### InversePrompter 类

**职责**：主要的推理引擎，负责将输出映射到最可能的 prompt。

**核心方法**：

```python
class InversePrompter:
    def __init__(self, model_name="gpt-4", api_key=None, provider="openai", use_cache=True)

    def infer(self, output: str, confidence_score=False) -> Dict[str, Any]

    def _rule_based_inference(self, output: str) -> Dict[str, Any]

    def _llm_assisted_inference(self, output: str) -> Dict[str, Any]

    def _calculate_confidence(self, result: Dict[str, Any], output: str) -> float

    def filter_results(self, results: List[Dict], confidence_threshold=None)
```

**工作流程**：

1. 检查缓存（如果启用）
2. 尝试规则匹配
3. 如果规则匹配失败，使用 LLM 辅助推断
4. 计算置信度
5. 返回结果

### 2. 模式匹配模块 (`src/core/patterns.py`)

#### OutputPattern 类

**职责**：检测和提取常见的输出结构。

**支持的模式**：

| 模式 | 检测特征 |
|------|----------|
| JSON | 对象、数组、键值对 |
| Code | 代码块、行内代码、语言特征 |
| Markdown | 标题、列表、链接、表格 |
| List | 列表项（- 或数字） |
| QA | Q/A 格式 |
| Table | 表格结构 |

**核心方法**：

```python
class OutputPattern:
    def detect_json_pattern(self, output: str) -> Optional[Dict]

    def detect_code_pattern(self, output: str) -> Optional[Dict]

    def detect_markdown_pattern(self, output: str) -> Optional[Dict]

    def extract_template_fragments(self, output: str) -> List[Dict]
```

### 3. LLM 提供商抽象 (`src/core/providers.py`)

#### 设计目标

提供统一的接口，支持多种 LLM 提供商。

**提供商列表**：

| 提供商 | 类名 | API key 环境变量 |
|--------|------|------------------|
| OpenAI | `OpenAIProvider` | `OPENAI_API_KEY` |
| Anthropic | `AnthropicProvider` | `ANTHROPIC_API_KEY` |
| Local | `LocalProvider` | 无需 |

**接口定义**：

```python
class LLMProvider(ABC):
    @abstractmethod
    def generate(self, messages: List[Dict], temperature=0.7, max_tokens=None) -> Dict

    @abstractmethod
    def get_model_info(self) -> Dict
```

### 4. CLI 接口 (`src/cli/main.py`)

**职责**：提供命令行工具，支持多种参数和输出格式。

**主要功能**：

- 参数解析（argparse）
- 结果格式化（output/json/text）
- 错误处理
- 缓存统计显示

## 数据流

### 推断流程

```
1. 用户输入 → CLI 解析参数
              │
              ▼
2. InversePrompter.infer(output)
              │
              ├─> [Cache Check] ──是──> 返回缓存结果
              │
              ▼ 否
3. _rule_based_inference(output)
              │
              ├─> JSON Match? ──是──> 返回 JSON prompt
              │  │
              │  └─> No
              │
              ├─> Code Match? ──是──> 返回 Code prompt
              │  │
              │  └─> No
              │
              ├─> Markdown Match? ──是──> 返回 MD prompt
              │  │
              │  └─> No
              │
              ▼
4. _llm_assisted_inference(output)
              │
              ▼
5. 计算置信度
              │
              ▼
6. 返回最终结果
```

### 缓存策略

- **缓存内容**：规则匹配结果（不缓存 LLM 调用）
- **缓存时间**：30 分钟
- **缓存大小**：LRU，最多 100 条
- **命中率统计**：hits/misses

## 扩展指南

### 添加新的模式检测器

在 `src/core/patterns.py` 中添加：

```python
class OutputPattern:
    def detect_new_pattern(self, output: str) -> Optional[Dict]:
        """检测新模式"""
        # 实现检测逻辑
        if re.search(your_pattern, output):
            return {"feature": "detected"}
        return None
```

### 添加新的 LLM 提供商

在 `src/core/providers.py` 中添加：

```python
class NewProvider(LLMProvider):
    def __init__(self, api_key=None, model_name="gpt-4"):
        super().__init__(api_key, model_name)

    def generate(self, messages, temperature=0.7, max_tokens=None):
        # 实现 API 调用
        return {"content": response}
```

在 `InversePrompter._get_provider()` 中注册：

```python
def _get_provider(self):
    provider_map = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "local": LocalProvider,
        "new": NewProvider,  # 添加新的提供商
    }
```

### 修改 CLI 参数

在 `src/cli/main.py` 中添加：

```python
parser.add_argument(
    "--new-flag",
    action="store_true",
    help="New feature flag"
)
```

然后在 `main()` 函数中处理：

```python
if parsed_args.new_flag:
    # 实现新功能
```

## 性能考虑

### 缓存优化

- 规则匹配结果缓存，避免重复计算
- LLM 调用不缓存（避免过期响应）

### 内存管理

- LRU 缓存限制最大条目数
- 定期清理旧缓存

### 批量处理

- 重用 InversePrompter 实例
- 启用缓存提高命中率

## 测试策略

### 单元测试

- `tests/test_core.py` - 核心推理引擎
- `tests/test_patterns.py` - 模式匹配
- `tests/test_cli.py` - CLI 接口
- `tests/test_providers.py` - LLM 提供商
- `tests/test_performance.py` - 性能测试

### 运行测试

```bash
pytest tests/ -v
```
