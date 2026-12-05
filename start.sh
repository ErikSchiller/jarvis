#!/usr/bin/env bash
# Start Jarvis on macOS / Linux. Run: ./start.sh
cd "$(dirname "$0")"
[ -x .venv/bin/python ] || { echo "Run ./install.sh first."; exit 1; }
exec .venv/bin/python -m jarvis
