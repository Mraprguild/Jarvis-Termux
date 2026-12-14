#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if command -v pkg >/dev/null; then
  pkg install -y python python-pip termux-api
fi
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
if [ ! -e .env ]; then
  (umask 077; cp .example.env .env)
fi
echo "Edit .env and set GEMINI_API_KEY. Run bash start.sh."
