#!/usr/bin/env python3
"""
Basic usage example for Reverse Prompt Engineer
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.inverse_prompt import InversePrompter


def main():
    # Create a prompter instance
    prompter = InversePrompter()

    # Example outputs to analyze
    examples = [
        '{"name": "Bob", "age": 25}',
        "# Hello World\nThis is a heading.",
        "- Item 1\n- Item 2",
        "Question: What is AI?\nAnswer: Artificial Intelligence."
    ]

    for output in examples:
        print(f"\nAnalyzing: {output[:50]}...")
        result = prompter.infer(output, confidence_score=True)
        print(f"  Prompt: {result['prompt']}")
        print(f"  Method: {result['method']}")
        if 'confidence' in result:
            print(f"  Confidence: {result['confidence']}")


if __name__ == "__main__":
    main()
