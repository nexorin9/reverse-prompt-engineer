#!/usr/bin/env python3
"""
Tests for OutputPattern class
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.patterns import OutputPattern


def test_detect_json_pattern():
    """Test JSON pattern detection"""
    detector = OutputPattern()

    # Simple JSON object
    result = detector.detect_json_pattern('{"name": "Alice", "age": 30}')
    assert result is not None, "Should detect simple JSON"
    assert result["is_json"] == True
    assert result["json_type"] == "object"

    # JSON array
    result = detector.detect_json_pattern('[1, 2, 3]')
    assert result is not None, "Should detect JSON array"
    assert result["json_type"] == "array"

    # Nested JSON
    result = detector.detect_json_pattern('{"users": [{"name": "Alice"}]}')
    assert result is not None, "Should detect nested JSON"

    print("test_detect_json_pattern: PASSED")


def test_detect_code_pattern():
    """Test code pattern detection"""
    detector = OutputPattern()

    # Code block
    output = "```python\ndef hello():\n    pass\n```"
    result = detector.detect_code_pattern(output)
    assert result is not None, "Should detect code block"
    assert result["is_code"] == True
    assert result["language"] == "python"

    # Python import pattern
    output = "import numpy as np\nprint(numpy.array([1, 2, 3]))"
    result = detector.detect_code_pattern(output)
    assert result is not None, "Should detect Python code"
    assert result["is_code"] == True

    print("test_detect_code_pattern: PASSED")


def test_detect_markdown_pattern():
    """Test Markdown pattern detection"""
    detector = OutputPattern()

    # With headings
    output = "# Title\n## Section\nContent here"
    result = detector.detect_markdown_pattern(output)
    assert result is not None, "Should detect Markdown with headings"
    assert result["has_headings"] == True

    # With list
    output = "- Item 1\n- Item 2"
    result = detector.detect_markdown_pattern(output)
    assert result is not None, "Should detect Markdown with lists"
    assert result["has_lists"] == True

    print("test_detect_markdown_pattern: PASSED")


def test_extract_template_fragments():
    """Test template fragment extraction"""
    detector = OutputPattern()

    # Extract from JSON
    output = '{"name": "Alice", "age": 30}'
    fragments = detector.extract_template_fragments(output)
    assert len(fragments) > 0, "Should extract at least one fragment"

    # Extract from code block
    output = "```python\nprint('hello')\n```"
    fragments = detector.extract_template_fragments(output)
    assert len(fragments) > 0, "Should extract code fragment"

    print("test_extract_template_fragments: PASSED")


def test_edge_cases():
    """Test edge cases"""
    detector = OutputPattern()

    # Empty string
    result = detector.detect_json_pattern("")
    assert result is None, "Empty string should not match any pattern"

    # Invalid JSON
    result = detector.detect_json_pattern("{invalid json")
    assert result is None, "Invalid JSON should not be detected"

    print("test_edge_cases: PASSED")


def run_all_tests():
    """Run all tests"""
    test_detect_json_pattern()
    test_detect_code_pattern()
    test_detect_markdown_pattern()
    test_extract_template_fragments()
    test_edge_cases()
    print("\nAll pattern tests passed!")


if __name__ == "__main__":
    run_all_tests()
