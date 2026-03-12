#!/usr/bin/env python3
"""
Batch processing example for Reverse Prompt Engineer
Demonstrates how to process multiple outputs efficiently.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.inverse_prompt import InversePrompter


def main():
    prompter = InversePrompter(use_cache=True)

    # Batch of outputs to process
    batch_outputs = [
        '{"name": "Alice", "age": 30}',
        '{"name": "Bob", "age": 25}',
        '{"name": "Charlie", "age": 35}',
        '# Python Code\n\nprint("hello world")',
        '- Task 1\n- Task 2\n- Task 3',
    ]

    print("Batch Processing Example\n" + "=" * 60)

    results = []
    for i, output in enumerate(batch_outputs, 1):
        result = prompter.infer(output, confidence_score=True)
        results.append(result)
        print(f"[{i}/{len(batch_outputs)}] Output: {output[:40]}...")
        print(f"       Prompt: {result['prompt'][:60]}...")

    # Show cache stats after processing
    print("\n" + "=" * 60)
    cache_stats = prompter.get_cache_stats()
    print(f"Cache Statistics:")
    print(f"  Cache size: {cache_stats['cache_size']}")
    print(f"  Hits: {cache_stats['hits']}")
    print(f"  Misses: {cache_stats['misses']}")
    total = cache_stats['hits'] + cache_stats['misses']
    if total > 0:
        print(f"  Hit rate: {cache_stats['hit_rate']:.2%}")


if __name__ == "__main__":
    main()
