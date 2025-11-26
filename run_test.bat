@echo off
REM run_test.bat - Test script for Windows
REM This script tests the original vulnerable code and the secured code

setlocal enabledelayedexpansion

REM Get the current directory
set SCRIPT_DIR=%~dp0
set LOG_FILE=%SCRIPT_DIR%logs\test_run.log

REM Create logs directory if it doesn't exist
if not exist "%SCRIPT_DIR%logs" mkdir "%SCRIPT_DIR%logs"

REM Initialize log file with timestamp
(
    echo ======================================
    echo Security Audit Test Run
    for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c-%%a-%%b)
    for /f "tokens=1-2 delims=/:" %%a in ('time /t') do (set mytime=%%a:%%b)
    echo Timestamp: !mydate! !mytime!
    echo ======================================
    echo.
) > "%LOG_FILE%"

REM Test function for syntax
setlocal enabledelayedexpansion
python --version >> "%LOG_FILE%" 2>&1

REM Test for SQL Injection vulnerability in inputs_backup.py
echo. >> "%LOG_FILE%"
echo Testing for SQL Injection vulnerability in inputs_backup.py... >> "%LOG_FILE%"

findstr /C:"WHERE name = '{username}'" "%SCRIPT_DIR%inputs_backup.py" > nul 2>&1
if !errorlevel! equ 0 (
    echo ✓ SQL Injection vulnerability confirmed in backup file >> "%LOG_FILE%"
    echo ✓ SQL Injection vulnerability confirmed in backup file
) else (
    echo ✗ Could not confirm SQL Injection vulnerability in backup >> "%LOG_FILE%"
    echo ✗ Could not confirm SQL Injection vulnerability in backup
)

REM Test for hardcoded secrets in inputs_backup.py
echo. >> "%LOG_FILE%"
echo Testing for hardcoded secrets in inputs_backup.py... >> "%LOG_FILE%"

findstr /C:"sk_live_1234567890abcdef" "%SCRIPT_DIR%inputs_backup.py" > nul 2>&1
if !errorlevel! equ 0 (
    echo ✓ Hardcoded API key found in backup file >> "%LOG_FILE%"
    echo ✓ Hardcoded API key found in backup file
)

findstr /C:"password123" "%SCRIPT_DIR%inputs_backup.py" > nul 2>&1
if !errorlevel! equ 0 (
    echo ✓ Hardcoded password found in backup file >> "%LOG_FILE%"
    echo ✓ Hardcoded password found in backup file
)

findstr /C:"my_jwt_secret_key" "%SCRIPT_DIR%inputs_backup.py" > nul 2>&1
if !errorlevel! equ 0 (
    echo ✓ Hardcoded JWT secret found in backup file >> "%LOG_FILE%"
    echo ✓ Hardcoded JWT secret found in backup file
)

REM Test that secured version does NOT have vulnerabilities
echo. >> "%LOG_FILE%"
echo Testing secured version ^(inputs.py^)... >> "%LOG_FILE%"

setlocal enabledelayedexpansion
set vulnerabilities_found=0

findstr /C:"WHERE name = '{username}'" "%SCRIPT_DIR%inputs.py" > nul 2>&1
if !errorlevel! equ 0 (
    echo ✗ SQL Injection still present in inputs.py >> "%LOG_FILE%"
    echo ✗ SQL Injection still present in inputs.py
    set vulnerabilities_found=1
) else (
    echo ✓ SQL Injection vulnerability removed from inputs.py >> "%LOG_FILE%"
    echo ✓ SQL Injection vulnerability removed from inputs.py
)

findstr /C:"sk_live_1234567890abcdef" "%SCRIPT_DIR%inputs.py" > nul 2>&1
if !errorlevel! equ 0 (
    echo ✗ Hardcoded API key still in inputs.py >> "%LOG_FILE%"
    echo ✗ Hardcoded API key still in inputs.py
    set vulnerabilities_found=1
) else (
    echo ✓ Hardcoded API key removed from inputs.py >> "%LOG_FILE%"
    echo ✓ Hardcoded API key removed from inputs.py
)

findstr /C:"password123" "%SCRIPT_DIR%inputs.py" > nul 2>&1
if !errorlevel! equ 0 (
    echo ✗ Hardcoded password still in inputs.py >> "%LOG_FILE%"
    echo ✗ Hardcoded password still in inputs.py
    set vulnerabilities_found=1
) else (
    echo ✓ Hardcoded password removed from inputs.py >> "%LOG_FILE%"
    echo ✓ Hardcoded password removed from inputs.py
)

findstr /C:"return eval(" "%SCRIPT_DIR%inputs.py" > nul 2>&1
if !errorlevel! equ 0 (
    echo ✗ Unsafe eval^(^) still in inputs.py >> "%LOG_FILE%"
    echo ✗ Unsafe eval^(^) still in inputs.py
    set vulnerabilities_found=1
) else (
    echo ✓ Unsafe eval^(^) removed from inputs.py >> "%LOG_FILE%"
    echo ✓ Unsafe eval^(^) removed from inputs.py
)

findstr /C:"WHERE name = ?" "%SCRIPT_DIR%inputs.py" > nul 2>&1
if !errorlevel! equ 0 (
    echo ✓ Parameterized queries implemented in inputs.py >> "%LOG_FILE%"
    echo ✓ Parameterized queries implemented in inputs.py
) else (
    echo ✗ Parameterized queries not found in inputs.py >> "%LOG_FILE%"
    echo ✗ Parameterized queries not found in inputs.py
    set vulnerabilities_found=1
)

echo. >> "%LOG_FILE%"
echo ====================================== >> "%LOG_FILE%"

if !vulnerabilities_found! equ 0 (
    echo TEST PASSED >> "%LOG_FILE%"
    echo TEST PASSED
    exit /b 0
) else (
    echo TEST FAILED >> "%LOG_FILE%"
    echo TEST FAILED
    exit /b 1
)
