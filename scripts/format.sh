#!/bin/bash

# Format code using black

echo "Formatting code with black..."

if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

black src/
black tests/

echo "Done!"
