"""
Command Line Interface - 命令行接口

支持多种参数和输出格式。
"""

import argparse
import json
import os
import sys
from typing import Optional, List

# 添加 src 目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.inverse_prompt import InversePrompter


def create_parser() -> argparse.ArgumentParser:
    """
    创建命令行参数解析器

    Returns:
        argparse.ArgumentParser 实例
    """
    parser = argparse.ArgumentParser(
        prog="reverse-prompt",
        description="Reverse Prompt Engineer - 给定 LLM 的输出，自动推测最可能的 prompt"
    )

    # 输出内容参数 - 批量模式时可选
    parser.add_argument(
        "--output", "-o",
        type=str,
        help="LLM 的输出内容（与 --batch 互斥）"
    )

    # 可选参数：模型名称
    parser.add_argument(
        "--model", "-m",
        type=str,
        default="gpt-4",
        help="使用的模型名称（默认: gpt-4）"
    )

    # 可选参数：输出格式
    parser.add_argument(
        "--format", "-f",
        type=str,
        choices=["output", "json", "text"],
        default="output",
        help="输出格式：output（默认）、json、text"
    )

    # 可选参数：置信度阈值
    parser.add_argument(
        "--confidence", "-c",
        type=float,
        default=0.5,
        help="置信度阈值（0-1，默认: 0.5）"
    )

    # 可选参数：是否返回置信度
    parser.add_argument(
        "--show-confidence",
        action="store_true",
        help="显示置信度分数"
    )

    # 可选参数：显示缓存统计
    parser.add_argument(
        "--show-cache-stats",
        action="store_true",
        help="显示缓存统计信息"
    )

    # 可选参数：API 提供商
    parser.add_argument(
        "--provider",
        type=str,
        choices=["openai", "anthropic", "local"],
        default="openai",
        help="LLM 提供商（默认: openai）"
    )

    # 可选参数：缓存开关
    parser.add_argument(
        "--disable-cache",
        action="store_true",
        help="禁用缓存"
    )

    # 批量处理参数
    parser.add_argument(
        "--batch", "-b",
        type=str,
        help="批量处理输入文件（JSON array）"
    )

    # 输出目录参数
    parser.add_argument(
        "--output-dir", "-d",
        type=str,
        help="输出目录（批量处理时使用）"
    )

    # 版本信息
    parser.add_argument(
        "--version", "-v",
        action="store_true",
        help="显示版本信息"
    )

    return parser


def print_version():
    """打印版本信息"""
    print("Reverse Prompt Engineer v1.0.0")


def process_single_output(prompter: InversePrompter, output: str, args) -> Optional[dict]:
    """
    处理单个输出

    Args:
        prompter: InversePrompter 实例
        output: 输出内容
        args: 命令行参数对象

    Returns:
        推断结果或 None（如果失败）
    """
    try:
        result = prompter.infer(output, confidence_score=args.show_confidence)
        return result
    except Exception as e:
        print(f"Error processing output '{output[:30]}...': {e}", file=sys.stderr)
        return None


def process_batch(prompter: InversePrompter, batch_file: str, args) -> List[dict]:
    """
    批量处理输入文件

    Args:
        prompter: InversePrompter 实例
        batch_file: 批量输入文件路径（JSON array）
        args: 命令行参数对象

    Returns:
        推断结果列表
    """
    results = []

    # 读取批量输入文件
    try:
        with open(batch_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: Batch file not found: {batch_file}", file=sys.stderr)
        return []
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in batch file: {e}", file=sys.stderr)
        return []

    # 确保是数组
    if not isinstance(data, list):
        print("Error: Batch file should contain a JSON array", file=sys.stderr)
        return []

    # 处理每个输出
    total = len(data)
    for i, item in enumerate(data):
        # 支持字符串或对象格式
        if isinstance(item, str):
            output = item
        elif isinstance(item, dict) and 'output' in item:
            output = item['output']
        else:
            print(f"Warning: Item {i+1} is not a valid format, skipping", file=sys.stderr)
            continue

        result = process_single_output(prompter, output, args)
        if result:
            results.append({
                "index": i,
                "input": output,
                "result": result
            })

    return results


def format_output(result: dict, output_format: str) -> str:
    """
    格式化输出结果

    Args:
        result: 推断结果
        output_format: 输出格式（output/json/text）

    Returns:
        格式化的字符串
    """
    if output_format == "json":
        return json.dumps(result, indent=2, ensure_ascii=False)

    if output_format == "text":
        lines = [
            f"Prompt: {result['prompt']}",
            f"Method: {result['method']}"
        ]
        if "confidence" in result:
            lines.append(f"Confidence: {result['confidence']}")
        if "details" in result:
            lines.append(f"Details: {json.dumps(result['details'], ensure_ascii=False)}")
        return "\n".join(lines)

    # default output format
    return result["prompt"]


def main(args: Optional[list] = None) -> int:
    """
    主函数

    Args:
        args: 命令行参数列表（如果为 None，从 sys.argv 读取）

    Returns:
        退出状态码（0 表示成功）
    """
    parser = create_parser()

    try:
        parsed_args = parser.parse_args(args)

        # 处理版本信息
        if parsed_args.version:
            print_version()
            return 0

        # 验证：Either --output or --batch must be provided, but not both
        has_output = parsed_args.output is not None
        has_batch = parsed_args.batch is not None

        if has_output and has_batch:
            print("Error: Cannot use --output and --batch simultaneously", file=sys.stderr)
            return 1

        if not has_output and not has_batch:
            print("Error: Must provide either --output or --batch", file=sys.stderr)
            return 1

        # 批量处理模式
        if has_batch:
            return run_batch_mode(parsed_args)

        # 单个输出模式
        return run_single_mode(parsed_args)

    except argparse.ArgumentError as e:
        print(f"Argument error: {e}", file=sys.stderr)
        parser.print_help()
        return 1
    except SystemExit:
        # argparse 的 help 和 version 会触发 SystemExit
        # argparse 默认使用 exit(2) 表示错误，exit(0) 表示成功
        return 1 if sys.exc_info()[1].code != 0 else 0


def run_single_mode(args) -> int:
    """
    运行单个输出模式

    Args:
        args: 命令行参数对象

    Returns:
        退出状态码
    """
    # 验证输出内容不为空（main() 已验证 output 不为 None）
    output = args.output.strip()
    if not output:
        print("Error: Output content cannot be empty", file=sys.stderr)
        return 1

    # 初始化 InversePrompter
    try:
        prompter = InversePrompter(
            model_name=args.model,
            provider=args.provider,
            use_cache=not args.disable_cache
        )
    except Exception as e:
        print(f"Error initializing InversePrompter: {e}", file=sys.stderr)
        return 1

    # 执行推断
    try:
        result = prompter.infer(output, confidence_score=args.show_confidence)

        # 格式化输出
        formatted_output = format_output(result, args.format)

        if args.format == "json":
            print(formatted_output)
        else:
            print(formatted_output)

        # 显示缓存统计信息（如果启用）
        if args.show_cache_stats:
            cache_stats = prompter.get_cache_stats()
            print(f"\n# Cache Statistics", file=sys.stderr)
            print(f"# Hits: {cache_stats['hits']}, Misses: {cache_stats['misses']}", file=sys.stderr)
            print(f"# Hit Rate: {cache_stats['hit_rate']:.2%}", file=sys.stderr)

        return 0

    except Exception as e:
        print(f"Error during inference: {e}", file=sys.stderr)
        return 1


def run_batch_mode(args) -> int:
    """
    运行批量处理模式

    Args:
        args: 命令行参数对象

    Returns:
        退出状态码
    """
    import os

    # 初始化 InversePrompter（批处理时禁用缓存以避免过大）
    try:
        prompter = InversePrompter(
            model_name=args.model,
            provider=args.provider,
            use_cache=False  # 批处理时不使用缓存，防止内存占用
        )
    except Exception as e:
        print(f"Error initializing InversePrompter: {e}", file=sys.stderr)
        return 1

    # 处理批量输出
    results = process_batch(prompter, args.batch, args)

    if not results:
        print("Error: No valid results from batch processing", file=sys.stderr)
        return 1

    # 输出结果
    output_dir = args.output_dir
    if output_dir:
        # 输出到目录
        os.makedirs(output_dir, exist_ok=True)
        for item in results:
            idx = item["index"]
            result = item["result"]
            output_file = os.path.join(output_dir, f"result_{idx}.json")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"Processed {len(results)} outputs, saved to: {output_dir}")
    else:
        # 默认输出到标准输出
        if args.format == "json":
            # 输出为 JSON array
            output_results = [item["result"] for item in results]
            print(json.dumps(output_results, indent=2, ensure_ascii=False))
        elif args.format == "text":
            for item in results:
                idx = item["index"]
                result = item["result"]
                print(f"\n--- Output {idx} ---")
                print(format_output(result, "text"))
        else:  # output
            for item in results:
                idx = item["index"]
                result = item["result"]
                print(f"[{idx}] {format_output(result, 'output')}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
