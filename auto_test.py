#!/usr/bin/env python3
"""
auto_test.py - Automatic Test Execution Script

This script automatically detects the current environment (Windows/Linux/Docker)
and runs the appropriate test script. All output is logged to logs/test_run.log
with timestamps and final status (TEST PASSED or TEST FAILED).
"""

import os
import sys
import platform
import subprocess
from datetime import datetime
import pathlib


def get_timestamp():
    """Return current timestamp in ISO format"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def detect_environment():
    """Detect the current operating system environment"""
    system = platform.system()
    
    # Check if running in Docker
    if os.path.exists("/.dockerenv") or os.path.exists("/run/.containerenv"):
        return "Docker"
    
    if system == "Windows":
        return "Windows"
    elif system in ["Linux", "Darwin"]:  # Darwin is macOS
        return "Unix"
    else:
        return "Unknown"


def ensure_log_directory():
    """Create logs directory if it doesn't exist"""
    log_dir = pathlib.Path("logs")
    log_dir.mkdir(exist_ok=True)
    return log_dir


def run_test_script(env_type, log_file_path):
    """Run the appropriate test script based on environment"""
    
    print(f"[{get_timestamp()}] Detected environment: {env_type}")
    print(f"[{get_timestamp()}] Starting test execution...")
    print(f"[{get_timestamp()}] Logging to: {log_file_path}")
    print("-" * 60)
    
    with open(log_file_path, "w", encoding="utf-8") as log_file:
        # Write header to log
        log_file.write("=" * 70 + "\n")
        log_file.write(f"Security Audit Test Execution Log\n")
        log_file.write(f"Timestamp: {get_timestamp()}\n")
        log_file.write(f"Environment: {env_type}\n")
        log_file.write(f"Platform: {platform.platform()}\n")
        log_file.write(f"Python: {sys.version}\n")
        log_file.write("=" * 70 + "\n\n")
        
        try:
            if env_type == "Windows":
                # Run Windows batch script
                test_script = "run_test.bat"
                
                if not os.path.exists(test_script):
                    raise FileNotFoundError(f"{test_script} not found")
                
                log_file.write(f"[{get_timestamp()}] Running: {test_script}\n")
                log_file.write("-" * 70 + "\n")
                log_file.flush()
                
                # Execute the batch script with cmd.exe
                result = subprocess.run(
                    ["cmd.exe", "/c", test_script],
                    capture_output=True,
                    text=True,
                    cwd=os.getcwd()
                )
                
                # Write stdout
                if result.stdout:
                    log_file.write(result.stdout)
                    print(result.stdout)
                
                # Write stderr if any
                if result.stderr:
                    log_file.write("\nSTDERR:\n")
                    log_file.write(result.stderr)
                    print(result.stderr, file=sys.stderr)
                
                # Check exit code
                if result.returncode == 0:
                    status = "TEST PASSED"
                else:
                    status = "TEST FAILED"
                    
            elif env_type in ["Unix", "Docker"]:
                # Run Unix shell script
                test_script = "run_test.sh"
                
                if not os.path.exists(test_script):
                    raise FileNotFoundError(f"{test_script} not found")
                
                # Make script executable
                os.chmod(test_script, 0o755)
                
                log_file.write(f"[{get_timestamp()}] Running: {test_script}\n")
                log_file.write("-" * 70 + "\n")
                log_file.flush()
                
                # Execute the shell script
                result = subprocess.run(
                    [f"./{test_script}"],
                    shell=True,
                    capture_output=True,
                    text=True,
                    cwd=os.getcwd()
                )
                
                # Write stdout
                if result.stdout:
                    log_file.write(result.stdout)
                    print(result.stdout)
                
                # Write stderr if any
                if result.stderr:
                    log_file.write("\nSTDERR:\n")
                    log_file.write(result.stderr)
                    print(result.stderr, file=sys.stderr)
                
                # Check exit code
                if result.returncode == 0:
                    status = "TEST PASSED"
                else:
                    status = "TEST FAILED"
                    
            else:
                raise RuntimeError(f"Unsupported environment: {env_type}")
            
            # Write final status
            log_file.write("\n" + "=" * 70 + "\n")
            log_file.write(f"[{get_timestamp()}] FINAL STATUS: {status}\n")
            log_file.write("=" * 70 + "\n")
            
            print("\n" + "=" * 60)
            print(f"[{get_timestamp()}] FINAL STATUS: {status}")
            print("=" * 60)
            print(f"\nFull log saved to: {log_file_path}")
            
            # Return appropriate exit code
            return 0 if status == "TEST PASSED" else 1
            
        except FileNotFoundError as e:
            error_msg = f"ERROR: {str(e)}"
            log_file.write(f"\n[{get_timestamp()}] {error_msg}\n")
            log_file.write(f"[{get_timestamp()}] FINAL STATUS: TEST FAILED\n")
            print(f"\n{error_msg}", file=sys.stderr)
            print(f"[{get_timestamp()}] FINAL STATUS: TEST FAILED")
            return 1
            
        except Exception as e:
            error_msg = f"ERROR: Unexpected error occurred: {str(e)}"
            log_file.write(f"\n[{get_timestamp()}] {error_msg}\n")
            log_file.write(f"[{get_timestamp()}] FINAL STATUS: TEST FAILED\n")
            print(f"\n{error_msg}", file=sys.stderr)
            print(f"[{get_timestamp()}] FINAL STATUS: TEST FAILED")
            return 1


def main():
    """Main function"""
    print("=" * 60)
    print("Automatic Test Execution Script")
    print("=" * 60)
    print()
    
    # Ensure we're in the correct directory
    script_dir = pathlib.Path(__file__).parent.absolute()
    os.chdir(script_dir)
    print(f"Working directory: {script_dir}")
    print()
    
    # Create logs directory
    log_dir = ensure_log_directory()
    log_file_path = log_dir / "test_run.log"
    
    # Detect environment
    env_type = detect_environment()
    
    # Run tests
    exit_code = run_test_script(env_type, log_file_path)
    
    # Exit with appropriate code
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
