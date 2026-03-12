#!/bin/bash

# Run tests for Reverse Prompt Engineer

set -e

echo "Running tests..."

# Activate virtual environment
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

# Run pytest with verbose output
pytest tests/ -v --tb=short

echo ""
echo "All tests passed!"
