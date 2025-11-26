# Security Audit and Fix for inputs.py

## Overview
This repository contains a security audit and hardening for the `inputs.py` file. The following files were generated or modified:

- `input_backup.py` - Backup of the original (unsafe) file.
- `inputs_backup.py` - Another backup of the original file.
- `inputs.py` - Secured version of the file (primary working file).
- `report.json` - JSON report summarizing identified vulnerabilities and their fixes.
- `requirements.txt` - Python dependencies.
- `Dockerfile` - Docker image to run the application.
- `setup.sh` - Setup script for Linux/macOS to install dependencies and create a venv.
- `run_test.sh` - Test script (Linux/macOS). Fails if insecure patterns present.
- `run_test.bat` - Equivalent test script for Windows.
- `auto_test.py` - Detects the environment and runs the correct tests, logs to `logs/test_run.log`.
- `tests/test_inputs_security.py` - pytest tests confirming fixes.

## Summary of Fixes
See `report.json` for detailed findings and mitigations for each vulnerability discovered in the original `inputs.py`.

## Setup (Linux/macOS)
1. Ensure Python 3.10+ is installed.
2. Run:

```bash
chmod +x setup.sh
./setup.sh
```
3. Set the required environment variables before running the application or tests:

```bash
export API_KEY="your-api-key"
export THIRD_PARTY_API_KEY="(set in secrets manager)"
export DB_PASSWORD="(set in secure env)"
export JWT_SECRET="(set in secure env)"
```

## Running Tests (Linux/macOS)

```bash
chmod +x run_test.sh
./run_test.sh
```
This script will fail (non-zero exit) if any insecure patterns are present in `inputs.py`.

## Running Tests (Windows)

Run the following from Command Prompt:

```
run_test.bat
```

## Using auto_test.py

`auto_test.py` runs the correct test script for the current environment and writes logs to `logs/test_run.log`.

```bash
python auto_test.py
```

After running, inspect `logs/test_run.log`. The last status line will be `TEST PASSED` or `TEST FAILED`.

## Docker

Build and run:

```bash
docker build -t secure-inputs .
# Run with environment variables
docker run -e API_KEY=... -e THIRD_PARTY_API_KEY=... -e DB_PASSWORD=... -e JWT_SECRET=... -p 5000:5000 secure-inputs
```

## Notes
- The secure patterns used are conservative: secrets are taken from environment variables, SQL queries are parameterized, remote fetches are validated and proxied, `eval()` is removed, and backup uses `tarfile` rather than `os.system`.
- For production, integrate with a secrets management service (e.g., AWS Secrets Manager, HashiCorp Vault) instead of environment variables when possible.
- Consider adding proper authentication and rate limits for endpoints, and monitoring/auditing.

## Running pytest

```bash
pytest -q
```

The test suite checks for insecure constructs in `inputs.py` and fails if any are present.
