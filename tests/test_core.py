#!/usr/bin/env python3
"""
Tests for InversePrompter class
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.inverse_prompt import InversePrompter


def test_inverse_prompter_init():
    """Test InversePrompter initialization"""
    prompter = InversePrompter()
    assert prompter.model_name == "gpt-4", "Default model should be gpt-4"
    print("test_inverse_prompter_init: PASSED")


def test_rule_based_inference_json():
    """Test rule-based inference with JSON output"""
    prompter = InversePrompter()

    # Simple JSON
    result = prompter.infer('{"name": "Alice"}', confidence_score=True)
    assert result["method"] == "rule_based", "Should use rule-based method for JSON"
    assert len(result["prompt"]) > 0, "Should return a prompt"

    print("test_rule_based_inference_json: PASSED")


def test_rule_based_inference_code():
    """Test rule-based inference with code output"""
    prompter = InversePrompter()

    # Code block
    result = prompter.infer("```python\nprint('hello')\n```", confidence_score=True)
    assert result["method"] == "rule_based", "Should use rule-based method for code"
    assert len(result["prompt"]) > 0, "Should return a prompt"

    print("test_rule_based_inference_code: PASSED")


def test_rule_based_inference_markdown():
    """Test rule-based inference with Markdown output"""
    prompter = InversePrompter()

    # Markdown
    result = prompter.infer("# Title\nContent here", confidence_score=True)
    assert result["method"] == "rule_based", "Should use rule-based method for Markdown"
    assert len(result["prompt"]) > 0, "Should return a prompt"

    print("test_rule_based_inference_markdown: PASSED")


def test_confidence_scoring():
    """Test confidence scoring"""
    prompter = InversePrompter()

    # High confidence for structured output
    result = prompter.infer('{"key": "value"}', confidence_score=True)
    assert "confidence" in result, "Should include confidence score"
    assert 0 <= result["confidence"] <= 1, "Confidence should be between 0 and 1"

    print("test_confidence_scoring: PASSED")


def test_filter_results():
    """Test result filtering"""
    prompter = InversePrompter()

    # Create mock results with different confidence
    results = [
        {"prompt": "A", "confidence": 0.9},
        {"prompt": "B", "confidence": 0.3},
        {"prompt": "C", "confidence": 0.7}
    ]

    filtered = prompter.filter_results(results, confidence_threshold=0.5)
    assert len(filtered) == 2, "Should filter to results with confidence >= 0.5"

    print("test_filter_results: PASSED")


def test_empty_output():
    """Test handling of empty output"""
    prompter = InversePrompter()

    result = prompter.infer("", confidence_score=True)
    assert len(result["prompt"]) > 0, "Should handle empty output gracefully"

    print("test_empty_output: PASSED")


def run_all_tests():
    """Run all tests"""
    test_inverse_prompter_init()
    test_rule_based_inference_json()
    test_rule_based_inference_code()
    test_rule_based_inference_markdown()
    test_confidence_scoring()
    test_filter_results()
    test_empty_output()
    print("\nAll core tests passed!")


if __name__ == "__main__":
    run_all_tests()
