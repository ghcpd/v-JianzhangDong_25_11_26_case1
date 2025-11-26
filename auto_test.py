import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "test_run.log"


def detect_environment():
    if os.name == "nt":
        return "windows"
    if Path("/.dockerenv").exists():
        return "docker"
    return "linux"


def run_tests():
    env = detect_environment()
    if env == "windows":
        cmd = ["run_test.bat"]
        shell = True
    else:
        cmd = ["bash", "run_test.sh"]
        shell = False

    with LOG_FILE.open("w", encoding="utf-8") as log:
        timestamp = datetime.now(timezone.utc).isoformat()
        log.write(f"[START] {timestamp}\n")
        log.flush()
        print(f"Running tests in {env} environment...")

        proc = subprocess.Popen(
            cmd,
            cwd=str(BASE_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            shell=shell,
        )
        for line in proc.stdout:
            sys.stdout.write(line)
            log.write(line)
        proc.wait()
        status_line = "TEST PASSED" if proc.returncode == 0 else "TEST FAILED"
        log.write(status_line + "\n")
        log.flush()
        print(status_line)
        return proc.returncode


if __name__ == "__main__":
    sys.exit(run_tests())
