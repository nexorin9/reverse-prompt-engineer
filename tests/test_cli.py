#!/usr/bin/env python3
"""
Tests for CLI interface
"""

import sys
import os
from io import StringIO

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.cli.main import main


def test_cli_help():
    """Test CLI help output"""
    # Help should not raise an error
    try:
        sys.argv = ["test", "--help"]
        main(["--help"])
    except SystemExit as e:
        assert e.code == 0, "Help should exit with code 0"

    print("test_cli_help: PASSED")


def test_cli_version():
    """Test CLI version output"""
    try:
        main(["--version"])
    except SystemExit as e:
        assert e.code == 0, "Version should exit with code 0"

    print("test_cli_version: PASSED")


def test_cli_basic_output():
    """Test basic CLI functionality"""
    # Capture stdout
    old_stdout = sys.stdout
    sys.stdout = StringIO()

    try:
        main(["--output", '{"name": "Alice"}', "--format", "text"])
    except SystemExit as e:
        pass

    output = sys.stdout.getvalue()
    sys.stdout = old_stdout

    assert len(output) > 0, "Should produce some output"
    print("test_cli_basic_output: PASSED")


def test_cli_json_format():
    """Test JSON format output"""
    old_stdout = sys.stdout
    sys.stdout = StringIO()

    try:
        main(["--output", '{"name": "Alice"}', "--format", "json"])
    except SystemExit as e:
        pass

    output = sys.stdout.getvalue()
    sys.stdout = old_stdout

    assert '"prompt"' in output, "JSON output should contain prompt field"
    print("test_cli_json_format: PASSED")


def test_cli_confidence():
    """Test CLI with confidence flag"""
    old_stdout = sys.stdout
    sys.stdout = StringIO()

    try:
        main(["--output", '{"name": "Alice"}', "--show-confidence"])
    except SystemExit as e:
        pass

    output = sys.stdout.getvalue()
    sys.stdout = old_stdout

    # Confidence should be included in output
    assert len(output) > 0, "Should produce output with confidence"

    print("test_cli_confidence: PASSED")


def test_cli_missing_output():
    """Test CLI with missing output argument"""
    try:
        result = main([])
        # argparse exits with code 2 for errors
        assert result != 0, "Should fail without required argument"
    except SystemExit as e:
        assert e.code != 0, "Should fail without required argument"

    print("test_cli_missing_output: PASSED")


def run_all_tests():
    """Run all tests"""
    test_cli_help()
    test_cli_version()
    test_cli_basic_output()
    test_cli_json_format()
    test_cli_confidence()
    test_cli_missing_output()
    print("\nAll CLI tests passed!")


if __name__ == "__main__":
    run_all_tests()
