#!/usr/bin/env python
"""
性能基准测试脚本

用于测试不同输入长度下的响应时间，并验证缓存机制的效果。
"""

import os
import sys
import time
import random
import string

# 添加 src 目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.inverse_prompt import InversePrompter


def generate_test_output(length: int) -> str:
    """生成指定长度的测试输出"""
    return ''.join(random.choices(string.ascii_letters + string.digits + ' ', k=length))


def test_rule_based_performance(prompter: InversePrompter, output_lengths: list = None) -> dict:
    """
    测试规则匹配性能（不涉及 LLM 调用）

    Args:
        prompter: InversePrompter 实例
        output_lengths: 输出长度列表

    Returns:
        dict 包含性能统计
    """
    if output_lengths is None:
        output_lengths = [10, 50, 100, 200, 500, 1000]

    results = []

    for length in output_lengths:
        outputs = [
            # JSON 输出
            '{"name": "test", "value": ' + str(length) + '}',
            # Python 代码块
            'def func():\n    return ' + 'x' * (length - 20),
            # 简单文本
            generate_test_output(length),
        ]

        for output in outputs:
            start_time = time.perf_counter()
            result = prompter.infer(output, confidence_score=True)
            elapsed = time.perf_counter() - start_time

            results.append({
                "length": len(output),
                "method": result["method"],
                "time_ms": elapsed * 1000,
                "prompt_length": len(result["prompt"])
            })

    # 计算统计
    times = [r["time_ms"] for r in results]
    avg_time = sum(times) / len(times) if times else 0
    max_time = max(times) if times else 0
    min_time = min(times) if times else 0

    return {
        "total_samples": len(results),
        "avg_time_ms": round(avg_time, 2),
        "max_time_ms": round(max_time, 2),
        "min_time_ms": round(min_time, 2),
        "results": results
    }


def test_cache_performance(prompter: InversePrompter, test_output: str = None, iterations: int = 5) -> dict:
    """
    测试缓存性能

    Args:
        prompter: InversePrompter 实例
        test_output: 测试输出（默认为 JSON 格式）
        iterations: 每个测试的重复次数

    Returns:
        dict 包含缓存统计
    """
    if test_output is None:
        test_output = '{"result": "success", "data": [1, 2, 3]}'

    times_with_cache = []
    times_without_cache = []

    # 测试有缓存的情况
    for _ in range(iterations):
        start_time = time.perf_counter()
        prompter.infer(test_output)
        times_with_cache.append(time.perf_counter() - start_time)

    # 测试无缓存的情况（创建新实例）
    prompter_no_cache = InversePrompter(use_cache=False)
    for _ in range(iterations):
        start_time = time.perf_counter()
        prompter_no_cache.infer(test_output)
        times_without_cache.append(time.perf_counter() - start_time)

    avg_with_cache = sum(times_with_cache) / len(times_with_cache) * 1000
    avg_without_cache = sum(times_without_cache) / len(times_without_cache) * 1000

    return {
        "avg_with_cache_ms": round(avg_with_cache, 2),
        "avg_without_cache_ms": round(avg_without_cache, 2),
        "speedup_factor": round(avg_without_cache / avg_with_cache if avg_with_cache > 0 else 1, 2),
        "cache_hits": prompter.cache_stats["hits"],
        "cache_misses": prompter.cache_stats["misses"]
    }


def print_results(title: str, results: dict):
    """格式化打印结果"""
    print(f"\n{'='*50}")
    print(f"{title}")
    print('='*50)

    if isinstance(results, dict):
        for key, value in results.items():
            if isinstance(value, (dict, list)):
                continue
            print(f"  {key}: {value}")

        # 打印详细结果
        if "results" in results:
            print("\n  Detailed Results:")
            for r in results["results"][:10]:  # 只显示前10个
                print(f"    Length {r['length']:4d}: {r['time_ms']:6.2f}ms ({r['method']})")
    else:
        print(results)


def main():
    """主函数"""
    print("Reverse Prompt Engineer - Performance Benchmark")
    print("="*50)

    # 初始化 prompter（启用缓存）
    prompter = InversePrompter(use_cache=True)

    # 测试 1: 规则匹配性能
    print("\n[TEST 1] Rule-based Performance (various input lengths)")
    rule_results = test_rule_based_performance(prompter)
    print_results("Rule-based Performance", rule_results)

    # 测试 2: 缓存性能
    print("\n[TEST 2] Cache Performance")
    cache_results = test_cache_performance(prompter, iterations=3)
    print_results("Cache Performance", cache_results)

    # 显示缓存统计
    print("\n[INFO] Cache Statistics:")
    stats = prompter.get_cache_stats()
    print(f"  Cache size: {stats['cache_size']}")
    print(f"  Hits: {stats['hits']}")
    print(f"  Misses: {stats['misses']}")
    print(f"  Hit rate: {stats['hit_rate']:.2%}")

    # 测试 3: 缓存清空后的行为
    prompter.clear_cache()
    prompter.infer('{"test": "data"}')
    stats_after_clear = prompter.get_cache_stats()

    print("\n[TEST 3] Cache Clear Test")
    print_results("After Cache Clear", {
        "cache_size": stats_after_clear["cache_size"],
        "hits": stats_after_clear["hits"],
        "misses": stats_after_clear["misses"]
    })

    # 总结
    print("\n" + "="*50)
    print("BENCHMARK COMPLETE")
    print("="*50)

    return 0


if __name__ == "__main__":
    sys.exit(main())
