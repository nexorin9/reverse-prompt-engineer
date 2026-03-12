#!/usr/bin/env python3
"""
Pattern detection example for Reverse Prompt Engineer
Demonstrates the OutputPattern class for detecting output structures.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.patterns import OutputPattern


def main():
    pattern = OutputPattern()

    # Test various outputs
    test_cases = [
        '{"name": "Alice", "age": 30}',
        '# Title\n## Section\n- Item 1',
        '```python\nprint("hello")\n```',
        '- List item 1\n- List item 2\n- List item 3',
        '| Header 1 | Header 2 |\n|----------|----------|\n| Value 1  | Value 2  |',
        'Q: What is this?\nA: This is that.',
    ]

    print("Pattern Detection Examples\n" + "=" * 50)

    for i, output in enumerate(test_cases, 1):
        print(f"\n[{i}] Output:")
        print(f"    {output[:60]}...")

        # Detect JSON
        json_result = pattern.detect_json_pattern(output)
        if json_result:
            print(f"    JSON: {json_result}")

        # Detect Markdown
        md_result = pattern.detect_markdown_pattern(output)
        if md_result:
            print(f"    Markdown: {md_result}")

        # Detect Code
        code_result = pattern.detect_code_pattern(output)
        if code_result:
            print(f"    Code: {code_result}")


if __name__ == "__main__":
    main()
