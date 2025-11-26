#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$ROOT_DIR"

LOGDIR="$ROOT_DIR/logs"
mkdir -p "$LOGDIR"
export PYTHONPATH="$ROOT_DIR"

echo "Setting up virtual environment..." | tee "$LOGDIR/test_run.log"
if [ ! -d "$ROOT_DIR/venv" ]; then
  python3 -m venv "$ROOT_DIR/venv"
fi
source "$ROOT_DIR/venv/bin/activate"
python -m pip install --upgrade pip >> "$LOGDIR/test_run.log" 2>&1 || true
python -m pip install -r requirements.txt >> "$LOGDIR/test_run.log" 2>&1

echo "Preparing database and environment" | tee -a "$LOGDIR/test_run.log"
echo "Current Dir: $(pwd)" >> "$LOGDIR/test_run.log"
python --version >> "$LOGDIR/test_run.log" 2>&1
which python >> "$LOGDIR/test_run.log" 2>&1
python scripts/setup_db.py >> "$LOGDIR/test_run.log" 2>&1

echo "Starting server" | tee -a "$LOGDIR/test_run.log"
python inputs.py &
PID=$!
trap "kill $PID || true" EXIT

echo "Waiting for server to become ready" | tee -a "$LOGDIR/test_run.log"
RETRIES=0
until curl -sS http://127.0.0.1:5000/user?username=alice > /dev/null 2>&1; do
  sleep 0.5
  RETRIES=$((RETRIES+1))
  if [ "$RETRIES" -gt 30 ]; then
    echo "Server failed to start" | tee -a "$LOGDIR/test_run.log"
    exit 2
  fi
done

echo "Running tests" | tee -a "$LOGDIR/test_run.log"
python tests/run_tests.py >> "$LOGDIR/test_run.log" 2>&1 || TEST_FAIL=1

if [ "${TEST_FAIL:-0}" -eq 0 ]; then
  echo "TEST PASSED" | tee -a "$LOGDIR/test_run.log"
  exit 0
else
  echo "TEST FAILED" | tee -a "$LOGDIR/test_run.log"
  exit 1
fi
