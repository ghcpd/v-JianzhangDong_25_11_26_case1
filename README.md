# Security Patch and Test Suite for inputs.py

Overview:
- `inputs.py`: Repaired Flask app with secure handling of user input, secrets, and system calls.
- `inputs_backup.py`: Backup of the original, unpatched `inputs.py`.
- `tests/run_tests.py`: Python-based test runner verifying vulnerability defenses (SQL injection, eval usage, command injection).
- `run_test.sh` and `run_test.bat`: Platform-specific scripts that setup environment, start the server, run tests, and write logs to `logs/test_run.log`.
- `setup.sh`: Set up a Python virtual environment and install dependencies on Linux/macOS.
- `requirements.txt`: Python dependencies.
- `Dockerfile`: Build an image and run tests inside a container.
- `auto_test.py`: Detect OS and execute the correct platform script; logs all output with timestamps and final status.
- `report.json`: Detailed vulnerability report and code fixes.

Setup (Linux/macOS):
1. Ensure Python 3.10+ is installed.
2. Run:
```bash
./setup.sh
```
3. Start tests:
```bash
./run_test.sh
```

Setup (Windows):
1. Ensure Python 3.10+ is installed and on the PATH.
2. In PowerShell, run the script from the current directory with a `.` prefix:
```powershell
.\run_test.bat
```
3. Alternatively, in the classic Command Prompt (cmd.exe) run:
```cmd
run_test.bat
```

Docker:
1. Build the image: `docker build -t inputs-test .`
2. Run the container: `docker run --rm inputs-test`

Running `auto_test.py`:
1. Run `python auto_test.py` to auto-detect the OS and run the platform-specific test script.
2. Logs are written to `logs/test_run.log`.
Note: ensure dependencies are installed (Flask, requests). On Unix, run `./setup.sh` first; on Windows, run `.\run_test.bat` (from PowerShell) or install requirements manually:
```powershell
python -m pip install -r requirements.txt
```
It's a good practice to upgrade pip before installing packages. If you encounter errors, run:
```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Interpreting `logs/test_run.log`:
- If the log ends with `TEST PASSED`, all vulnerability checks succeeded (defenses worked).
- If the log ends with `TEST FAILED`, one or more vulnerability checks failed.
