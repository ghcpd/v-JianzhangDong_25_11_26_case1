#!/usr/bin/env python3
"""
Automatic Test Execution Script
Detects the environment and runs appropriate security tests
"""

import os
import sys
import platform
import subprocess
from datetime import datetime
from pathlib import Path


def ensure_log_directory():
    """Create logs directory if it doesn't exist"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    return log_dir


def detect_environment():
    """Detect the current operating system environment"""
    system = platform.system()
    
    # Check if running in Docker
    is_docker = os.path.exists('/.dockerenv') or os.path.exists('/run/.containerenv')
    
    if is_docker:
        return "Docker"
    elif system == "Linux":
        return "Linux"
    elif system == "Darwin":
        return "macOS"
    elif system == "Windows":
        return "Windows"
    else:
        return "Unknown"


def run_test_script(environment, test_file="inputs.py"):
    """Run the appropriate test script based on the environment"""
    
    print("=" * 50)
    print("Automatic Security Test Execution")
    print("=" * 50)
    print(f"Detected Environment: {environment}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Testing file: {test_file}")
    print("=" * 50)
    print()
    
    log_dir = ensure_log_directory()
    log_file = log_dir / "test_run.log"
    
    try:
        if environment in ["Linux", "macOS", "Docker"]:
            # Use bash script for Unix-like systems
            script_path = "./run_test.sh"
            
            # Make script executable
            if os.path.exists("run_test.sh"):
                os.chmod("run_test.sh", 0o755)
            else:
                raise FileNotFoundError("run_test.sh not found")
            
            # Run the test script
            result = subprocess.run(
                ["/bin/bash", script_path, test_file],
                capture_output=True,
                text=True,
                timeout=60
            )
            
        elif environment == "Windows":
            # Use batch script for Windows
            script_path = "run_test.bat"
            
            if not os.path.exists(script_path):
                raise FileNotFoundError("run_test.bat not found")
            
            # Run the test script
            result = subprocess.run(
                ["cmd.exe", "/c", script_path, test_file],
                capture_output=True,
                text=True,
                timeout=60
            )
            
        else:
            raise ValueError(f"Unsupported environment: {environment}")
        
        # Capture output
        output = result.stdout + result.stderr
        
        # Determine test status
        if result.returncode == 0:
            status = "TEST PASSED"
        else:
            status = "TEST FAILED"
        
        # Write to log file
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(f"Environment: {environment}\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Test File: {test_file}\n")
            f.write("=" * 70 + "\n\n")
            f.write(output)
            f.write("\n" + "=" * 70 + "\n")
            f.write(f"Final Status: {status}\n")
        
        # Print output to console
        print(output)
        print()
        print("=" * 50)
        print(f"Final Status: {status}")
        print("=" * 50)
        print(f"\nLogs saved to: {log_file.absolute()}")
        
        return result.returncode
        
    except subprocess.TimeoutExpired:
        error_msg = "ERROR: Test execution timed out after 60 seconds"
        print(error_msg)
        
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(f"Environment: {environment}\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Test File: {test_file}\n")
            f.write("=" * 70 + "\n\n")
            f.write(error_msg + "\n")
            f.write("=" * 70 + "\n")
            f.write("Final Status: TEST FAILED\n")
        
        return 1
        
    except Exception as e:
        error_msg = f"ERROR: {str(e)}"
        print(error_msg)
        
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(f"Environment: {environment}\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Test File: {test_file}\n")
            f.write("=" * 70 + "\n\n")
            f.write(error_msg + "\n")
            f.write("=" * 70 + "\n")
            f.write("Final Status: TEST FAILED\n")
        
        return 1


def main():
    """Main execution function"""
    
    # Get test file from command line arguments if provided
    test_file = sys.argv[1] if len(sys.argv) > 1 else "inputs.py"
    
    # Detect environment
    environment = detect_environment()
    
    # Run tests
    exit_code = run_test_script(environment, test_file)
    
    # Exit with the same code as the test script
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
