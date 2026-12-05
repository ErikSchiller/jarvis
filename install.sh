#!/usr/bin/env bash
# Jarvis install for macOS / Linux. Run: ./install.sh
set -e
cd "$(dirname "$0")"
PY=$(command -v python3 || command -v python || true)
if [ -z "$PY" ] || ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)'; then
  echo "Python 3.11+ is needed: https://www.python.org/downloads/"; exit 1
fi
[ -x .venv/bin/python ] || "$PY" -m venv .venv
.venv/bin/python -m pip install --upgrade pip -q
.venv/bin/python -m pip install -e ".[dev]" -q
.venv/bin/python -m jarvis.setup_wizard
echo "Done! Start Jarvis with ./start.sh"
