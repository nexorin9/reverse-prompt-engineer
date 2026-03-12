#!/usr/bin/env python3
"""
CLI-style usage example for Reverse Prompt Engineer
Demonstrates how to use the CLI features programmatically.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.inverse_prompt import InversePrompter
# Import format_output directly from main module
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.inverse_prompt import InversePrompter


def format_output(result: dict, output_format: str) -> str:
    """Format the result for CLI-style output."""
    if output_format == 'json':
        import json
        return json.dumps(result, indent=2, ensure_ascii=False)
    elif output_format == 'text':
        lines = [
            f"Prompt: {result.get('prompt', '')}",
            f"Method: {result.get('method', '')}",
            f"Confidence: {result.get('confidence', 0):.2f}",
        ]
        if 'details' in result:
            lines.append(f"Details: {result['details']}")
        return '\n'.join(lines)
    else:  # output
        return f"{result.get('prompt', '')}"


def main():
    # Create prompter with custom settings (equivalent to CLI flags)
    prompter = InversePrompter(
        model_name="gpt-4",
        provider="local",  # Using local mode for testing without API
        use_cache=True
    )

    outputs = [
        '{"status": "success", "code": 200}',
        "# README\n\nThis is a markdown document.",
    ]

    print("CLI-style Programmatic Usage\n" + "=" * 60)

    for output in outputs:
        result = prompter.infer(output, confidence_score=True)

        # Format like CLI with different output formats
        for fmt in ['output', 'json', 'text']:
            print(f"\n--- Format: {fmt} ---")
            formatted = format_output(result, fmt)
            print(formatted)


if __name__ == "__main__":
    main()
