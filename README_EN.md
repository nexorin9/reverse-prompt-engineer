# Reverse Prompt Engineer

A reverse prompt engineering tool - automatically infers the most likely prompt given an LLM's output. Useful for education, debugging, and automated testing.

## Features

- Rule-based pattern matching (JSON, code blocks, Markdown)
- LLM-assisted inference for complex cases
- Confidence scoring system
- CLI tool and programming interface
- Batch processing support
- Multi-LLM provider support (OpenAI, Anthropic, local)

## Advanced Usage

### Environment Variable Configuration

Create a `.env` file:

```bash
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

### CLI Argument Description

| Parameter | Description |
|-----------|-------------|
| `--output/-o` | LLM output content (required) |
| `--model/-m` | Model name to use (default: gpt-4) |
| `--format/-f` | Output format: output/json/text (default: output) |
| `--confidence/-c` | Confidence threshold (0-1, default: 0.5) |
| `--provider` | LLM provider: openai/anthropic/local (default: openai) |
| `--show-confidence` | Display confidence score |
| `--show-cache-stats` | Display cache statistics |
| `--disable-cache` | Disable caching |

### Programming Interface

```python
from src.core.inverse_prompt import InversePrompter
from src.core.patterns import OutputPattern

# Create inference instance
prompter = InversePrompter(
    model_name="gpt-4",
    provider="openai",
    use_cache=True
)

# Infer prompt
result = prompter.infer("{'name': 'Alice'}", confidence_score=True)
print(f"Inferred prompt: {result['prompt']}")
print(f"Confidence: {result['confidence']}")

# Use pattern matcher
pattern = OutputPattern()
json_result = pattern.detect_json_pattern("{'name': 'Alice'}")
```

### Cache Management

```python
from src.core.inverse_prompt import InversePrompter

prompter = InversePrompter()

# Get cache statistics
stats = prompter.get_cache_stats()
print(f"Hit rate: {stats['hit_rate']:.2%}")

# Clear cache
prompter.clear_cache()
```

## API Documentation

### InversePrompter Class

| Method | Description |
|--------|-------------|
| `infer(output, confidence_score=False)` | Infer the most likely prompt |
| `_rule_based_inference(output)` | Rule-based inference |
| `_llm_assisted_inference(output)` | LLM-assisted inference |
| `_calculate_confidence(result, output)` | Calculate confidence score |
| `filter_results(results, confidence_threshold=None)` | Filter results |
| `get_cache_stats()` | Get cache statistics |
| `clear_cache()` | Clear cache |

### OutputPattern Class

| Method | Description |
|--------|-------------|
| `detect_json_pattern(output)` | Detect JSON pattern |
| `detect_code_pattern(output)` | Detect code pattern |
| `detect_markdown_pattern(output)` | Detect Markdown pattern |
| `extract_template_fragments(output)` | Extract template fragments |

## Configuration

## Installation

```bash
cd reverse-prompt-engineer
pip install -r requirements.txt
```

## Usage Examples

### CLI Usage

```bash
# Basic usage
python -m src.cli.main --output "{'name': 'Alice', 'age': 30}"

# Specify model and output format
python -m src.cli.main -o "Here is some code:" -m gpt-4 -f json

# Set confidence threshold
python -m src.cli.main --output "..." --confidence 0.7
```

### Programmatic Usage

```python
from src.core.inverse_prompt import InversePrompter

inverse_prompter = InversePrompter()
result = inverse_prompter.infer("{'name': 'Bob'}", confidence_score=True)
print(result['prompt'])
```

## Configuration

Copy `.env.example` to `.env` and fill in your API keys:

```
OPENAI_API_KEY=your_api_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
```

## Project Structure

```
reverse-prompt-engineer/
├── src/
│   ├── core/          # Core inference engine
│   │   ├── __init__.py
│   │   └── inverse_prompt.py
│   ├── cli/           # Command-line interface
│   │   ├── __init__.py
│   │   └── main.py
│   └── api/           # Web API (optional)
├── tests/
│   ├── test_core.py
│   ├── test_cli.py
│   └── test_patterns.py
├── data/
│   └── examples.json
├── templates/         # LLM prompt templates
├── examples/          # Usage examples
├── README.md
└── requirements.txt
```

## License

MIT License

---

## Support the Author

If you find this project helpful, welcome to support me with a donation!

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Coin | Address |
|------|---------|
| BTC | `bc1qc0f5tv577yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
