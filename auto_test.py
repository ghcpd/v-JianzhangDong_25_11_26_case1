import os
import platform
import subprocess
import sys
from datetime import datetime, timezone

LOGDIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(LOGDIR, exist_ok=True)
LOGFILE = os.path.join(LOGDIR, "test_run.log")


def append_log(line):
    with open(LOGFILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def run_script(cmd, shell=False):
    append_log(f"[{datetime.now(timezone.utc).isoformat()}] Running: {cmd}")
    process = subprocess.run(cmd, shell=shell)
    return process.returncode == 0


def ensure_requirements_installed():
    """Try to install requirements using the currently running Python if requests or flask are missing.

    This function will not fail tests if installation fails; instead it logs and recommends running `setup.sh`.
    """
    try:
        import requests  # noqa: F401
        import flask  # noqa: F401
        return True
    except Exception:
        append_log(f"[{datetime.now(timezone.utc).isoformat()}] Missing dependencies. Attempting to install from requirements.txt...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            append_log(f"[{datetime.now(timezone.utc).isoformat()}] Successfully installed requirements")
            return True
        except Exception as e:
            append_log(f"[{datetime.now(timezone.utc).isoformat()}] Failed to install requirements: {e}")
            append_log("Please run './setup.sh' on Unix or 'run_test.bat' on Windows to create and install in a virtual environment.")
            return False


def main():
    append_log(f"[{datetime.now(timezone.utc).isoformat()}] Starting auto_test")
    sys_plat = platform.system().lower()
    success = False
    # Ensure requirements are installed, if possible
    if not ensure_requirements_installed():
        append_log(f"[{datetime.now(timezone.utc).isoformat()}] Missing dependencies not installed. Aborting tests.")
        append_log(f"[{datetime.now(timezone.utc).isoformat()}] TEST FAILED")
        return 1
    try:
        if sys_plat == "windows":
            success = run_script(["cmd", "/c", "run_test.bat"]) 
        else:
            success = run_script(["/bin/bash", "run_test.sh"]) 
    except Exception as e:
        append_log(f"[{datetime.now(timezone.utc).isoformat()}] Error: {e}")
        success = False
    append_log(f"[{datetime.now(timezone.utc).isoformat()}] TEST {'PASSED' if success else 'FAILED'}")
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
