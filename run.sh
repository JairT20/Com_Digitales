#!/usr/bin/env bash
# Launcher for Floating Window DSP Lab
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

if [ -f "$DIR/.venv/bin/python" ]; then
    exec "$DIR/.venv/bin/python" "$DIR/app.py" "$@"
else
    echo "Virtual environment not found in $DIR/.venv. Please run setup first."
    exit 1
fi
