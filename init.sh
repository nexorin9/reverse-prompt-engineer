#!/bin/bash

# Reverse Prompt Engineer - Initialization Script (Linux/Mac)

set -e  # Exit on error

echo "Initializing Reverse Prompt Engineer..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "Python version:"
python3 --version

# Change to script directory
cd "$(dirname "$0")"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Install development dependencies
echo "Installing development dependencies..."
pip install pytest black mypy

echo ""
echo "Initialization complete!"
echo ""
echo "To use the project:"
echo "  source venv/bin/activate"
echo "  python -m src.cli.main --output '{\"test\": \"value\"}'"
