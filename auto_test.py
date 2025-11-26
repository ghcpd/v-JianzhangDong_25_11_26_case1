import os
import platform
import subprocess
import datetime


def run_command(cmd, shell=False):
    result = subprocess.run(cmd, shell=shell, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


if __name__ == "__main__":
    os.makedirs("logs", exist_ok=True)
    logfile = "logs/test_run.log"
    start_time = datetime.datetime.utcnow().isoformat() + "Z"
    with open(logfile, "a", encoding="utf-8") as f:
        f.write(f"[{start_time}] Starting auto_test on {platform.system()}\n")

    if platform.system() == "Windows":
        cmd = ["cmd", "/c", "run_test.bat"]
    else:
        cmd = ["bash", "run_test.sh"]

    code, output = run_command(cmd)
    timestamp = datetime.datetime.utcnow().isoformat() + "Z"
    with open(logfile, "a", encoding="utf-8") as f:
        f.write(output + "\n")
        if code == 0:
            f.write(f"[{timestamp}] TEST PASSED\n")
            print("TEST PASSED")
        else:
            f.write(f"[{timestamp}] TEST FAILED\n")
            print("TEST FAILED")

    exit(code)
