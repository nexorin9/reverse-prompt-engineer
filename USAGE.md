# Reverse Prompt Engineer - 详细使用指南

## 目录

- [概述](#概述)
- [安装](#安装)
- [快速开始](#快速开始)
- [CLI 使用详解](#cli-使用详解)
- [编程接口](#编程接口)
- [模式匹配规则](#模式匹配规则)
- [配置说明](#配置说明)
- [高级用法](#高级用法)

## 概述

Reverse Prompt Engineer 是一个反向提示工程工具，可以：

- 根据 LLM 的输出内容，自动推测最可能的原始 prompt
- 支持多种输出格式（JSON、代码块、Markdown 等）
- 提供置信度评分系统
- 支持批量处理和缓存优化

## 安装

```bash
cd reverse-prompt-engineer
pip install -r requirements.txt
```

### 依赖项

- `langchain` - LLM 集成框架
- `openai` - OpenAI API 客户端
- `python-dotenv` - 环境变量管理
- `pytest` - 测试框架

## 快速开始

### CLI 基本用法

```bash
# 最简单的用法
python -m src.cli.main --output "{'name': 'Alice'}"

# 使用短参数
python -m src.cli.main -o "Here is some code:"
```

### 编程接口基本用法

```python
from src.core.inverse_prompt import InversePrompter

# 创建推理器实例
prompter = InversePrompter()

# 推断 prompt
result = prompter.infer("{'name': 'Alice'}", confidence_score=True)

print(f"推断的 prompt: {result['prompt']}")
print(f"置信度: {result['confidence']}")
```

## CLI 使用详解

### 必需参数

| 参数 | 说明 |
|------|------|
| `--output` / `-o` | LLM 的输出内容（必填） |

```bash
python -m src.cli.main --output "Your output here"
```

### 可选参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--model` / `-m` | `gpt-4` | 使用的模型名称 |
| `--format` / `-f` | `output` | 输出格式：`output`、`json`、`text` |
| `--confidence` / `-c` | `0.5` | 置信度阈值（0-1） |
| `--provider` | `openai` | LLM 提供商：`openai`、`anthropic`、`local` |

### 常用示例

#### 1. JSON 输出格式

```bash
python -m src.cli.main --output "{'name': 'Alice', 'age': 30}" --format json
```

输出：
```json
{
  "prompt": "Please output a valid JSON object with key-value pairs",
  "method": "rule_based",
  "confidence": 0.95,
  "details": {
    "pattern": "json"
  }
}
```

#### 2. 文本输出格式

```bash
python -m src.cli.main --output "# Title\nContent" --format text
```

输出：
```
Prompt: Please format your response using Markdown with headings
Method: rule_based
Confidence: 0.85
Details: {"pattern": "markdown", ...}
```

#### 3. 使用不同模型

```bash
# 使用 gpt-4（默认）
python -m src.cli.main --output "..." --model gpt-4

# 使用 gpt-3.5-turbo
python -m src.cli.main --output "..." --model gpt-3.5-turbo
```

#### 4. 调整置信度阈值

```bash
# 只显示高置信度结果
python -m src.cli.main --output "..." --confidence 0.7

# 显示所有结果（包括低置信度）
python -m src.cli.main --output "..." --confidence 0.3
```

#### 5. 使用本地模式（无 API 调用）

```bash
python -m src.cli.main --output "..." --provider local
```

### 特殊参数

| 参数 | 说明 |
|------|------|
| `--help` / `-h` | 显示帮助信息 |
| `--version` / `-v` | 显示版本信息 |
| `--show-confidence` | 显示置信度分数（即使格式不是 json） |
| `--show-cache-stats` | 显示缓存统计信息 |
| `--disable-cache` | 禁用缓存 |

## 编程接口

### InversePrompter 类

#### 初始化参数

```python
from src.core.inverse_prompt import InversePrompter

# 基本初始化
prompter = InversePrompter()

# 自定义模型和 API key
prompter = InversePrompter(
    model_name="gpt-4",
    api_key="your_api_key_here",
    provider="openai",
    use_cache=True  # 是否启用缓存（默认 True）
)
```

#### 主要方法

##### `infer(output, confidence_score=False)`

推断最可能的 prompt。

```python
result = prompter.infer("{'name': 'Alice'}", confidence_score=True)

# result 结构：
{
    "prompt": "Please output a valid JSON object...",
    "method": "rule_based",  # 或 "llm_assisted"
    "confidence": 0.95,      # 如果请求
    "details": {
        "pattern": "json",
        ...
    }
}
```

##### `_calculate_confidence(result, output)`

计算推断结果的置信度。

```python
result = prompter.infer("{'name': 'Alice'}")
confidence = prompter._calculate_confidence(result, "{'name': 'Alice'}")
print(confidence)  # 0.95
```

##### `filter_results(results, confidence_threshold=None)`

根据置信度过滤结果。

```python
results = [
    {"prompt": "A", "confidence": 0.9},
    {"prompt": "B", "confidence": 0.3},
]

filtered = prompter.filter_results(results, confidence_threshold=0.5)
# 只保留置信度 >= 0.5 的结果
```

##### `get_cache_stats()`

获取缓存统计信息。

```python
stats = prompter.get_cache_stats()
# {
#     "cache_size": 10,
#     "hits": 8,
#     "misses": 2,
#     "hit_rate": 0.8
# }
```

##### `clear_cache()`

清空所有缓存。

```python
prompter.clear_cache()
```

### OutputPattern 类

用于检测和提取输出模式。

```python
from src.core.patterns import OutputPattern

pattern = OutputPattern()

# 检测 JSON
json_result = pattern.detect_json_pattern("{'name': 'Alice'}")
# {"is_json": True, "json_type": "object", ...}

# 检测代码
code_result = pattern.detect_code_pattern("```python\nprint('hello')\n```")
# {"is_code": True, "language": "python", ...}

# 检测 Markdown
md_result = pattern.detect_markdown_pattern("# Title\nContent")
# {"is_markdown": True, "has_headings": True, ...}

# 提取模板片段
fragments = pattern.extract_template_fragments("{'name': 'Alice'}")
```

## 模式匹配规则

### JSON 模式

检测以下特征：
- 纯 JSON 对象：`{"key": "value"}`
- JSON 数组：`[1, 2, 3]`
- 包含键值对的结构

### 代码块模式

检测以下特征：
- Markdown 代码块：```python\n...\n```
- 行内代码：`print('hello')`
- Python 特征：`import ...`
- Java/C# 特征：`public class`, `void`

### Markdown 模式

检测以下特征：
- 标题：`# Title`, `## Section`
- 列表：`- item`, `1. item`
- 链接：`[text](url)`
- 图片：`![alt](url)`
- 表格：`| header |`

### 列表模式

检测以 `-` 或数字开头的行。

### 问答模式

检测 Q/A 格式：
```
Q: What is this?
A: This is that.
```

### 表格模式

检测以下格式：
- Markdown 表格：`| header | column |
  |--------|--------|`
- 管道分隔表格
- 制表符分隔表格

## 配置说明

### 环境变量

复制 `.env.example` 到 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

### API 提供商配置

| 提供商 | 环境变量 | 说明 |
|--------|----------|------|
| openai | `OPENAI_API_KEY` | OpenAI GPT-4 系列模型 |
| anthropic | `ANTHROPIC_API_KEY` | Anthropic Claude 系列模型 |
| local | 无需 API key | 本地模式（无 API 调用） |

## 高级用法

### 批量处理

```python
from src.core.inverse_prompt import InversePrompter

prompter = InversePrompter()

outputs = [
    "{'name': 'Alice'}",
    "{'name': 'Bob'}",
    "{'name': 'Charlie'}"
]

for output in outputs:
    result = prompter.infer(output)
    print(f"Output: {output}")
    print(f"  Prompt: {result['prompt']}")
```

### 使用 LLM 进行复杂推断

当规则匹配失败时，系统会自动使用 LLM：

```python
# 规则匹配失败时，自动 fallback 到 LLM
result = prompter.infer("Complex text without clear pattern")

# 检查使用的方法
print(f"Method: {result['method']}")  # "llm_assisted"
```

### 缓存优化

```python
from src.core.inverse_prompt import InversePrompter

prompter = InversePrompter(use_cache=True)

# 第一次调用（缓存未命中）
result1 = prompter.infer("{'name': 'Alice'}")
print(prompter.get_cache_stats())  # misses: 1, hits: 0

# 第二次调用相同内容（缓存命中）
result2 = prompter.infer("{'name': 'Alice'}")
print(prompter.get_cache_stats())  # misses: 1, hits: 1
```

### 自定义置信度阈值

```python
prompter = InversePrompter(confidence_threshold=0.7)

results = [
    {"prompt": "A", "confidence": 0.9},
    {"prompt": "B", "confidence": 0.5},
]

# 只保留置信度 >= 0.7 的结果
filtered = prompter.filter_results(results)
```

## 故障排除

### 常见问题

#### 1. API 调用失败

```bash
# 检查环境变量
export OPENAI_API_KEY=your_key_here

# 使用本地模式（无 API）
python -m src.cli.main --output "..." --provider local
```

#### 2. 置信度太低

```bash
# 调整阈值
python -m src.cli.main --output "..." --confidence 0.3
```

#### 3. 模式未识别

某些复杂输出可能无法被规则匹配识别，系统会自动使用 LLM 进行推断。

### 性能优化

- 启用缓存（默认）：`--disable-cache` 禁用
- 使用本地模式进行测试：`--provider local`
- 批量处理时重用 InversePrompter 实例

## 示例项目

项目提供了多个示例脚本，位于 `examples/` 目录：

| 文件 | 说明 |
|------|------|
| `basic_usage.py` | 基础使用示例 |
| `pattern_detection.py` | 模式检测演示 |
| `confidence_filtering.py` | 置信度过滤演示 |
| `batch_processing.py` | 批量处理演示 |
| `cli_programmatic.py` | CLI 风格编程示例 |

### 运行示例

```bash
cd reverse-prompt-engineer
python examples/basic_usage.py
python examples/pattern_detection.py
python examples/confidence_filtering.py
python examples/batch_processing.py
```

### 示例：模式检测

```bash
python examples/pattern_detection.py
```

输出：
```
Pattern Detection Examples
================================================

[1] Output:
    {"name": "Alice", "age": 30}...
    JSON: {'is_json': True, 'json_type': 'object', ...}
```

### 示例：置信度过滤

```bash
python examples/confidence_filtering.py
```

输出：
```
Confidence Filtering Examples
============================================================

Output: {"key": "value"}...
  Prompt: Please output a valid JSON object...
  Confidence: 0.95
    [✓] Threshold 0.3: PASS
    [✓] Threshold 0.6: PASS
    [✓] Threshold 0.8: PASS
```

## API 参考

详见源码：
- `src/core/inverse_prompt.py` - 核心推理引擎
- `src/core/patterns.py` - 模式匹配模块
- `src/cli/main.py` - CLI 接口
- `src/core/providers.py` - LLM 提供商抽象

## 许可证

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
