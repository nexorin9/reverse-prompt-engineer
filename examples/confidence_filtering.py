#!/usr/bin/env python3
"""
Confidence filtering example for Reverse Prompt Engineer
Demonstrates how to filter results by confidence threshold.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.inverse_prompt import InversePrompter


def main():
    prompter = InversePrompter()

    # Sample outputs with different complexity levels
    outputs = [
        '{"key": "value"}',  # Simple JSON - should have high confidence
        '# Markdown heading\nSome text here.',  # Markdown - medium confidence
        'Complex text without clear structure. Some random words going on here.',  # Complex text - lower confidence
        '- List item 1\n- List item 2',  # Simple list - high confidence
    ]

    print("Confidence Filtering Examples\n" + "=" * 60)

    for output in outputs:
        result = prompter.infer(output, confidence_score=True)
        confidence = result.get('confidence', 0)

        print(f"\nOutput: {output[:50]}...")
        print(f"  Prompt: {result['prompt']}")
        print(f"  Confidence: {confidence:.2f}")

        # Show filtered results at different thresholds
        for threshold in [0.3, 0.6, 0.8]:
            should_show = confidence >= threshold
            symbol = "✓" if should_show else " "
            print(f"    [{symbol}] Threshold {threshold}: {'PASS' if should_show else 'FAIL'}")


if __name__ == "__main__":
    main()
