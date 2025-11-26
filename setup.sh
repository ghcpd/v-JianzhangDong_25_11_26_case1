#!/usr/bin/env bash
set -euo pipefail
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
echo "Environment setup complete. Activate with: source .venv/bin/activate"
