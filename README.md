# Reverse Prompt Engineer

一个反向提示工程工具 - 给定 LLM 的输出，自动推测最可能的 prompt。可用于教育、debug 和自动化测试。

## 功能特性

- 基于规则的模式匹配（JSON、代码块、Markdown）
- 使用 LLM 进行复杂情况推断
- 置信度评分系统
- CLI 工具和编程接口
- 批量处理支持
- 多 LLM 提供商支持（OpenAI、Anthropic、本地）

## 高级用法

### 环境变量配置

创建 `.env` 文件：

```bash
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

### CLI 参数说明

| 参数 | 说明 |
|------|------|
| `--output/-o` | LLM 的输出内容（必填） |
| `--model/-m` | 使用的模型名称（默认: gpt-4） |
| `--format/-f` | 输出格式：output/json/text（默认: output） |
| `--confidence/-c` | 置信度阈值（0-1，默认: 0.5） |
| `--provider` | LLM 提供商：openai/anthropic/local（默认: openai） |
| `--show-confidence` | 显示置信度分数 |
| `--show-cache-stats` | 显示缓存统计信息 |
| `--disable-cache` | 禁用缓存 |

### 编程接口

```python
from src.core.inverse_prompt import InversePrompter
from src.core.patterns import OutputPattern

# 创建推理器实例
prompter = InversePrompter(
    model_name="gpt-4",
    provider="openai",
    use_cache=True
)

# 推断 prompt
result = prompter.infer("{'name': 'Alice'}", confidence_score=True)
print(f"推断的 prompt: {result['prompt']}")
print(f"置信度: {result['confidence']}")

# 使用模式匹配器
pattern = OutputPattern()
json_result = pattern.detect_json_pattern("{'name': 'Alice'}")
```

### 缓存管理

```python
from src.core.inverse_prompt import InversePrompter

prompter = InversePrompter()

# 获取缓存统计
stats = prompter.get_cache_stats()
print(f"命中率: {stats['hit_rate']:.2%}")

# 清空缓存
prompter.clear_cache()
```

## API 文档

### InversePrompter 类

| 方法 | 说明 |
|------|------|
| `infer(output, confidence_score=False)` | 推断最可能的 prompt |
| `_rule_based_inference(output)` | 基于规则的推断 |
| `_llm_assisted_inference(output)` | 使用 LLM 的推断 |
| `_calculate_confidence(result, output)` | 计算置信度 |
| `filter_results(results, confidence_threshold=None)` | 过滤结果 |
| `get_cache_stats()` | 获取缓存统计 |
| `clear_cache()` | 清空缓存 |

### OutputPattern 类

| 方法 | 说明 |
|------|------|
| `detect_json_pattern(output)` | 检测 JSON 模式 |
| `detect_code_pattern(output)` | 检测代码模式 |
| `detect_markdown_pattern(output)` | 检测 Markdown 模式 |
| `extract_template_fragments(output)` | 提取模板片段 |

## 配置

## 安装

```bash
cd reverse-prompt-engineer
pip install -r requirements.txt
```

## 使用示例

### CLI 使用

```bash
# 基本用法
python -m src.cli.main --output "{'name': 'Alice', 'age': 30}"

# 指定模型和输出格式
python -m src.cli.main -o "Here is some code:" -m gpt-4 -f json

# 设置置信度阈值
python -m src.cli.main --output "..." --confidence 0.7
```

### 编程使用

```python
from src.core.inverse_prompt import InversePrompter

inverse_prompter = InversePrompter()
result = inverse_prompter.infer("{'name': 'Bob'}", confidence_score=True)
print(result['prompt'])
```

## 配置

复制 `.env.example` 到 `.env` 并填写你的 API key：

```
OPENAI_API_KEY=your_api_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
```

## 项目结构

```
reverse-prompt-engineer/
├── src/
│   ├── core/          # 核心推理引擎
│   │   ├── __init__.py
│   │   └── inverse_prompt.py
│   ├── cli/           # 命令行接口
│   │   ├── __init__.py
│   │   └── main.py
│   └── api/           # Web API（可选）
├── tests/
│   ├── test_core.py
│   ├── test_cli.py
│   └── test_patterns.py
├── data/
│   └── examples.json
├── templates/         # LLM prompt 模板
├── examples/          # 使用示例
├── README.md
└── requirements.txt
```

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
