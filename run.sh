#!/usr/bin/env bash
# Quick launcher for GearCraft
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="$(dirname "$DIR"):$PYTHONPATH"

# Prefer virtual environment if available, otherwise fallback to system python3
if [ -f "$DIR/../gear_env314/bin/python" ]; then
    PYTHON_BIN="$DIR/../gear_env314/bin/python"
elif [ -f "$DIR/../gear_env/bin/python" ]; then
    PYTHON_BIN="$DIR/../gear_env/bin/python"
else
    PYTHON_BIN="$(which python3)"
fi

exec "$PYTHON_BIN" "$DIR/run.py" "$@"
