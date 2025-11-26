# Secure Audit for `input.py`

## Overview

| File | Purpose |
| --- | --- |
| `input_backup.py` | Original vulnerable source (backup) |
| `input.py` | Patched, secure implementation |
| `security_test.py` | Security regression tests (fail on original, pass on patched) |
| `report.json` | Structured vulnerability report |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Containerized test runner |
| `setup.sh` | Linux/macOS environment setup script |
| `run_test.sh` | Linux/macOS test runner |
| `run_test.bat` | Windows test runner |
| `auto_test.py` | Auto-detect OS and run tests; logs to `logs/test_run.log` |
| `logs/test_run.log` | Captured test output with status |

## Setup

### Linux/macOS
1. `chmod +x setup.sh run_test.sh`
2. `./setup.sh` (creates `.venv` and installs deps)

### Windows
1. `pip install -r requirements.txt`

### Docker
```bash
docker build -t input-audit .
docker run --rm input-audit
```

## Running Tests

- Linux/macOS: `./run_test.sh`
- Windows: `run_test.bat`
- Auto-detect (all platforms): `python auto_test.py`

> **Note:** Tests are designed to **fail** against `input_backup.py` (original vulnerabilities) and **pass** against `input.py` (patched).

## Logs

- Tests run via `auto_test.py` write to `logs/test_run.log`.
- The log includes a UTC timestamp and ends with either `TEST PASSED` or `TEST FAILED`.

## What Was Secured

- Removed hardcoded secrets; load from environment.
- Parameterized SQL queries to prevent injection.
- Added SSRF safeguards (URL validation and IP blocking).
- Replaced `os.system` backup with safe `tarfile` approach and path checks.
- Removed unsafe `eval`; use `json`/`ast.literal_eval`.
- Disabled Flask debug by default; controlled via `FLASK_DEBUG` env var.
