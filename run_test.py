#!/usr/bin/env python3
import subprocess
import sys


def main():
    # Thin wrapper that runs run_check.py - kept as run_test.py per project conventions
    try:
        ret = subprocess.run([sys.executable, 'run_check.py'])
        return ret.returncode
    except Exception as e:
        print('Error running run_check.py:', e)
        return 1


if __name__ == '__main__':
    sys.exit(main())
