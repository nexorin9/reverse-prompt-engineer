#!/bin/bash

# Run mypy type checking

echo "Running mypy type checks..."

if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

mypy src/ --ignore-missing-imports

echo "Type checking complete!"
