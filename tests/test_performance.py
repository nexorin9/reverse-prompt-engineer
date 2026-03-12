#!/usr/bin/env python
"""
性能测试 - Performance Tests

测试不同输入长度下的响应时间，验证缓存机制的效果。
"""

import os
import sys
import time

# 添加 src 目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.inverse_prompt import InversePrompter


def test_rule_based_inference_time():
    """测试规则匹配推断的响应时间"""
    prompter = InversePrompter(use_cache=False)

    # 短输出（< 100 字符）
    short_output = '{"name": "test"}'
    start = time.perf_counter()
    result = prompter.infer(short_output)
    elapsed_short = time.perf_counter() - start

    assert result["method"] == "rule_based"
    assert elapsed_short < 0.1, f"Short inference too slow: {elapsed_short}s"

    # 中等输出（~200 字符）
    medium_output = '{"result": "success", "data": [1, 2, 3], "message": "OK"}'
    start = time.perf_counter()
    result = prompter.infer(medium_output)
    elapsed_medium = time.perf_counter() - start

    assert result["method"] == "rule_based"
    assert elapsed_medium < 0.1, f"Medium inference too slow: {elapsed_medium}s"

    # 长输出（> 500 字符）
    long_output = '{"result": "success", ' + '"data": ' * 20 + '}'
    start = time.perf_counter()
    result = prompter.infer(long_output)
    elapsed_long = time.perf_counter() - start

    assert result["method"] == "rule_based"
    assert elapsed_long < 0.2, f"Long inference too slow: {elapsed_long}s"

    print("PASS: test_rule_based_inference_time")


def test_cache_hit_performance():
    """测试缓存命中时的性能"""
    prompter = InversePrompter(use_cache=True)

    test_output = '{"key": "value", "number": 123}'

    # 第一次调用（miss）
    start = time.perf_counter()
    result1 = prompter.infer(test_output)
    elapsed_first = time.perf_counter() - start

    assert result1["method"] == "rule_based"

    # 第二次调用（hit，应该更快）
    start = time.perf_counter()
    result2 = prompter.infer(test_output)
    elapsed_second = time.perf_counter() - start

    assert result2["method"] == "rule_based"
    assert result1["prompt"] == result2["prompt"]

    # 缓存命中应该更快（允许一定的波动）
    assert elapsed_second < elapsed_first * 2, \
        f"Cache not effective: first={elapsed_first}s, second={elapsed_second}s"

    # 验证缓存统计
    stats = prompter.get_cache_stats()
    assert stats["hits"] >= 1, "Expected at least one cache hit"
    assert stats["misses"] == 1, "Expected exactly one cache miss initially"

    print("PASS: test_cache_hit_performance")


def test_different_input_lengths():
    """测试不同长度输入的性能"""
    prompter = InversePrompter(use_cache=False)

    lengths = [50, 100, 200, 500, 1000]
    max_times = [0.05, 0.08, 0.1, 0.15, 0.3]  # 预期的最大响应时间（秒）

    for length, max_time in zip(lengths, max_times):
        output = '{"data": "' + 'x' * (length - 20) + '"}'
        start = time.perf_counter()
        result = prompter.infer(output)
        elapsed = time.perf_counter() - start

        assert result["method"] == "rule_based", f"Expected rule_based for length {length}"
        assert elapsed < max_time, \
            f"Inference too slow for length {length}: {elapsed}s > {max_time}s"

    print("PASS: test_different_input_lengths")


def test_cache_clear():
    """测试缓存清空功能"""
    prompter = InversePrompter(use_cache=True)

    # 填充缓存
    for i in range(5):
        prompter.infer(f'{{"id": {i}}}')

    assert len(prompter._rule_cache) == 5

    # 清空缓存
    prompter.clear_cache()

    assert len(prompter._rule_cache) == 0
    assert prompter.cache_stats["hits"] == 0
    assert prompter.cache_stats["misses"] == 0

    print("PASS: test_cache_clear")


def test_large_output_handling():
    """测试大输出的处理"""
    prompter = InversePrompter(use_cache=False)

    # 生成大输出（10KB）
    large_output = '{"data": "' + 'x' * 10000 + '"}'

    start = time.perf_counter()
    result = prompter.infer(large_output)
    elapsed = time.perf_counter() - start

    assert result["method"] == "rule_based"
    assert elapsed < 0.5, f"Large output inference too slow: {elapsed}s"

    print("PASS: test_large_output_handling")


def run_all_performance_tests():
    """运行所有性能测试"""
    tests = [
        test_rule_based_inference_time,
        test_cache_hit_performance,
        test_different_input_lengths,
        test_cache_clear,
        test_large_output_handling,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"FAIL: {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"ERROR: {test.__name__}: {type(e).__name__}: {e}")
            failed += 1

    print(f"\n{'='*50}")
    print(f"Performance Tests: {passed} passed, {failed} failed")
    print('='*50)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(run_all_performance_tests())
