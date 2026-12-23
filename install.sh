#!/bin/sh
set -eu

cd "$(dirname "$0")"
if command -v uv >/dev/null 2>&1; then
    [ -x .venv/bin/python ] || uv venv .venv
    uv pip install --python .venv/bin/python -r requirements.txt
else
    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
fi

echo "Ready. Run ./send2wifi.py to share files."
