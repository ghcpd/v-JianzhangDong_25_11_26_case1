#!/usr/bin/env python3
"""
auto_test.py - Automatic Test Execution Script

This script detects the current environment (Windows/Linux/Docker) and runs
the corresponding test script. All output is logged to logs/test_run.log with
a timestamp and final status.
"""

import os
import subprocess
import sys
import platform
import logging
from datetime import datetime
from pathlib import Path

# Setup logging
log_dir = Path(__file__).parent / "logs"
log_dir.mkdir(exist_ok=True)

log_file = log_dir / "test_run.log"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def detect_environment():
    """Detect the current environment."""
    system = platform.system()
    
    # Check if running in Docker
    in_docker = False
    if os.path.exists("/.dockerenv"):
        in_docker = True
        logger.info("Detected environment: Docker")
        return "docker", system
    
    if system == "Windows":
        logger.info("Detected environment: Windows")
        return "windows", system
    elif system in ["Linux", "Darwin"]:  # Darwin is macOS
        logger.info("Detected environment: %s", system)
        return "unix", system
    else:
        logger.warning("Unknown OS: %s", system)
        return "unknown", system


def run_windows_tests():
    """Run tests on Windows using run_test.bat."""
    logger.info("Running Windows test script: run_test.bat")
    
    try:
        result = subprocess.run(
            ["cmd", "/c", "run_test.bat"],
            cwd=Path(__file__).parent,
            capture_output=False,
            text=True
        )
        return result.returncode
    except FileNotFoundError:
        logger.error("run_test.bat not found")
        return 1
    except Exception as e:
        logger.error("Error running Windows tests: %s", str(e))
        return 1


def run_unix_tests():
    """Run tests on Linux/macOS using run_test.sh."""
    logger.info("Running Unix test script: run_test.sh")
    
    try:
        # Make the script executable
        script_path = Path(__file__).parent / "run_test.sh"
        script_path.chmod(0o755)
        
        result = subprocess.run(
            ["bash", "run_test.sh"],
            cwd=Path(__file__).parent,
            capture_output=False,
            text=True
        )
        return result.returncode
    except FileNotFoundError:
        logger.error("run_test.sh not found")
        return 1
    except Exception as e:
        logger.error("Error running Unix tests: %s", str(e))
        return 1


def run_docker_tests():
    """Run tests in Docker."""
    logger.info("Running tests in Docker environment")
    
    try:
        # In Docker, we can run either bash or batch depending on what's available
        # Since Docker container typically has bash, try bash first
        script_path = Path(__file__).parent / "run_test.sh"
        script_path.chmod(0o755)
        
        result = subprocess.run(
            ["bash", "run_test.sh"],
            cwd=Path(__file__).parent,
            capture_output=False,
            text=True
        )
        return result.returncode
    except Exception as e:
        logger.error("Error running Docker tests: %s", str(e))
        return 1


def main():
    """Main entry point."""
    # Log header
    logger.info("=" * 60)
    logger.info("Security Audit - Automatic Test Execution")
    logger.info("Timestamp: %s", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    logger.info("=" * 60)
    
    # Detect environment
    env, os_type = detect_environment()
    
    # Run appropriate test script
    if env == "windows":
        returncode = run_windows_tests()
    elif env == "docker":
        returncode = run_docker_tests()
    elif env == "unix":
        returncode = run_unix_tests()
    else:
        logger.error("Unable to determine test execution strategy")
        returncode = 1
    
    # Log final status
    logger.info("=" * 60)
    if returncode == 0:
        logger.info("TEST PASSED")
        print("\n✓ TEST PASSED")
    else:
        logger.error("TEST FAILED")
        print("\n✗ TEST FAILED")
    logger.info("=" * 60)
    logger.info("Log saved to: %s", log_file)
    
    return returncode


if __name__ == "__main__":
    sys.exit(main())
