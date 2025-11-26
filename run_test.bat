@echo off
setlocal enabledelayedexpansion
REM run_test.bat - Test script for Windows
REM Tests vulnerability detection in original vs secure version

echo ========================================
echo Security Audit Test Suite
echo ========================================
echo.

REM Create logs directory
if not exist logs mkdir logs

REM Initialize test results
set TEST_PASSED=1

echo [TEST 1] Checking for hardcoded secrets in inputs_backup.py (vulnerable version)...
findstr /C:"sk_live_1234567890abcdef" inputs_backup.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    findstr /C:"password123" inputs_backup.py >nul 2>&1
    if !ERRORLEVEL! EQU 0 (
        findstr /C:"my_jwt_secret_key" inputs_backup.py >nul 2>&1
        if !ERRORLEVEL! EQU 0 (
            echo + PASS: Hardcoded secrets detected in vulnerable version
        ) else (
            echo x FAIL: Could not detect all hardcoded secrets
            set TEST_PASSED=0
        )
    ) else (
        echo x FAIL: Could not detect all hardcoded secrets
        set TEST_PASSED=0
    )
) else (
    echo x FAIL: Could not detect hardcoded secrets in vulnerable version
    set TEST_PASSED=0
)
echo.

echo [TEST 2] Checking for SQL injection vulnerability in inputs_backup.py...
findstr /C:"SELECT id, name, email FROM users WHERE name = '{username}'" inputs_backup.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo + PASS: SQL injection vulnerability detected in vulnerable version
) else (
    echo x FAIL: SQL injection pattern not found in vulnerable version
    set TEST_PASSED=0
)
echo.

echo [TEST 3] Checking for command injection vulnerability in inputs_backup.py...
findstr /C:"os.system" inputs_backup.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo + PASS: Command injection vulnerability detected in vulnerable version
) else (
    echo x FAIL: Command injection pattern not found in vulnerable version
    set TEST_PASSED=0
)
echo.

echo [TEST 4] Checking for eval^(^) code injection in inputs_backup.py...
findstr /C:"eval(config_str)" inputs_backup.py >nul 2>&1
if !ERRORLEVEL! EQU 0 (
    echo + PASS: eval^(^) code injection detected in vulnerable version
) else (
    echo x FAIL: eval^(^) pattern not found in vulnerable version
    set TEST_PASSED=0
)
echo.

echo [TEST 5] Checking for debug mode enabled in inputs_backup.py...
findstr /C:"app.run(debug=True)" inputs_backup.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo + PASS: Debug mode detected in vulnerable version
) else (
    echo x FAIL: Debug mode pattern not found in vulnerable version
    set TEST_PASSED=0
)
echo.

echo [TEST 6] Verifying secrets removed from inputs.py (secure version)...
findstr /C:"sk_live_1234567890abcdef" inputs.py >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    findstr /C:"password123" inputs.py >nul 2>&1
    if !ERRORLEVEL! NEQ 0 (
        findstr /C:"my_jwt_secret_key" inputs.py >nul 2>&1
        if !ERRORLEVEL! NEQ 0 (
            echo + PASS: Hardcoded secrets removed from secure version
        ) else (
            echo x FAIL: Some hardcoded secrets still present
            set TEST_PASSED=0
        )
    ) else (
        echo x FAIL: Some hardcoded secrets still present
        set TEST_PASSED=0
    )
) else (
    echo x FAIL: Hardcoded secrets still present in secure version
    set TEST_PASSED=0
)
echo.

echo [TEST 7] Verifying parameterized queries in inputs.py...
findstr /C:"cursor.execute(query, (username,))" inputs.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo + PASS: Parameterized queries implemented in secure version
) else (
    echo x FAIL: Parameterized queries not found in secure version
    set TEST_PASSED=0
)
echo.

echo [TEST 8] Verifying subprocess.run^(^) replaces os.system^(^) in inputs.py...
findstr /C:"subprocess.run" inputs.py >nul 2>&1
if !ERRORLEVEL! EQU 0 (
    echo + PASS: subprocess.run^(^) implemented
) else (
    echo x FAIL: subprocess.run^(^) not properly implemented
    set TEST_PASSED=0
)
echo.

echo [TEST 9] Verifying eval^(^) removed from inputs.py...
findstr /C:"eval(config_str)" inputs.py >nul 2>&1
if !ERRORLEVEL! NEQ 0 (
    echo + PASS: eval^(^) removed from secure version
) else (
    echo x FAIL: eval^(^) still present in secure version
    set TEST_PASSED=0
)
echo.

echo [TEST 10] Verifying debug mode disabled in inputs.py...
findstr /C:"app.run(debug=False" inputs.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo + PASS: Debug mode disabled in secure version
) else (
    echo x FAIL: Debug mode not properly disabled
    set TEST_PASSED=0
)
echo.

echo [TEST 11] Verifying environment variables used in inputs.py...
findstr /C:"os.environ.get" inputs.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo + PASS: Environment variables properly used
) else (
    echo x FAIL: Environment variables not properly implemented
    set TEST_PASSED=0
)
echo.

echo [TEST 12] Verifying SSRF protection in inputs.py...
findstr /C:"ALLOWED_DOMAINS" inputs.py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    findstr /C:"urlparse" inputs.py >nul 2>&1
    if !ERRORLEVEL! EQU 0 (
        echo + PASS: SSRF protection implemented
    ) else (
        echo x FAIL: SSRF protection incomplete
        set TEST_PASSED=0
    )
) else (
    echo x FAIL: SSRF protection not found
    set TEST_PASSED=0
)
echo.

echo [TEST 13] Checking report.json exists...
if exist report.json (
    echo + PASS: report.json exists
    
    REM Validate JSON format using Python
    python -m json.tool report.json >nul 2>&1
    if !ERRORLEVEL! EQU 0 (
        echo + PASS: report.json is valid JSON
    ) else (
        echo x FAIL: report.json is not valid JSON
        set TEST_PASSED=0
    )
) else (
    echo x FAIL: report.json not found
    set TEST_PASSED=0
)
echo.

echo ========================================
if %TEST_PASSED% EQU 1 (
    echo TEST RESULT: TEST PASSED
    echo All security fixes verified successfully!
    exit /b 0
) else (
    echo TEST RESULT: TEST FAILED
    echo Some tests failed. Please review the output above.
    exit /b 1
)
