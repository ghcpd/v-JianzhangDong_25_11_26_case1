@echo off
setlocal enabledelayedexpansion

echo ================================
echo Flask Security Test Suite
echo ================================
echo Timestamp: %date% %time%
echo.

REM Test file to use (can be overridden)
if "%~1"=="" (
    set TEST_FILE=inputs.py
) else (
    set TEST_FILE=%~1
)

echo Testing file: %TEST_FILE%
echo.

REM Initialize test results
set TESTS_PASSED=0
set TESTS_FAILED=0

REM Test 1: Check for hardcoded secrets
echo [TEST 1] Checking for hardcoded secrets...
findstr /R /C:"sk_live_" /C:"password123" /C:"my_jwt_secret_key" "%TEST_FILE%" >nul 2>&1
if !errorlevel! equ 0 (
    echo X FAILED: Hardcoded secrets found in %TEST_FILE%
    set /a TESTS_FAILED+=1
) else (
    echo + PASSED: No hardcoded secrets detected
    set /a TESTS_PASSED+=1
)
echo.

REM Test 2: Check for SQL injection vulnerability
echo [TEST 2] Checking for SQL injection vulnerabilities...
findstr /R /C:"f['\"]SELECT.*{" /C:"query.*=.*['\"].*username" "%TEST_FILE%" >nul 2>&1
if !errorlevel! equ 0 (
    echo X FAILED: Potential SQL injection vulnerability detected
    set /a TESTS_FAILED+=1
) else (
    echo + PASSED: No SQL injection patterns detected
    set /a TESTS_PASSED+=1
)
echo.

REM Test 3: Check for command injection
echo [TEST 3] Checking for command injection vulnerabilities...
findstr /R /C:"os\.system(f" "%TEST_FILE%" >nul 2>&1
if !errorlevel! equ 0 (
    echo X FAILED: Command injection vulnerability detected
    set /a TESTS_FAILED+=1
) else (
    echo + PASSED: No command injection via os.system detected
    set /a TESTS_PASSED+=1
)
echo.

REM Test 4: Check for eval usage
echo [TEST 4] Checking for code injection via eval...
findstr /R /C:"return.*eval(" /C:"^[ ]*eval(" "%TEST_FILE%" >nul 2>&1
if !errorlevel! equ 0 (
    echo X FAILED: Dangerous eval function found
    set /a TESTS_FAILED+=1
) else (
    echo + PASSED: No eval usage detected
    set /a TESTS_PASSED+=1
)
echo.

REM Test 5: Check for debug mode
echo [TEST 5] Checking for debug mode in production...
findstr /R /C:"debug.*=.*True" "%TEST_FILE%" >nul 2>&1
if !errorlevel! equ 0 (
    echo X FAILED: Debug mode is enabled
    set /a TESTS_FAILED+=1
) else (
    echo + PASSED: Debug mode is disabled
    set /a TESTS_PASSED+=1
)
echo.

REM Test 6: Check for parameterized queries
echo [TEST 6] Checking for parameterized SQL queries...
findstr /R /C:"execute.*," "%TEST_FILE%" | findstr "(" >nul 2>&1
if !errorlevel! equ 0 (
    echo + PASSED: Parameterized queries detected
    set /a TESTS_PASSED+=1
) else (
    echo X FAILED: No parameterized queries found
    set /a TESTS_FAILED+=1
)
echo.

REM Test 7: Check for environment variable usage
echo [TEST 7] Checking for environment variable usage...
findstr /R /C:"os\.environ\.get" "%TEST_FILE%" >nul 2>&1
if !errorlevel! equ 0 (
    echo + PASSED: Environment variables are used for secrets
    set /a TESTS_PASSED+=1
) else (
    echo X FAILED: Secrets not loaded from environment variables
    set /a TESTS_FAILED+=1
)
echo.

REM Summary
echo ================================
echo Test Summary
echo ================================
echo Tests Passed: !TESTS_PASSED!
echo Tests Failed: !TESTS_FAILED!
echo.

if !TESTS_FAILED! equ 0 (
    echo + TEST PASSED
    exit /b 0
) else (
    echo X TEST FAILED
    exit /b 1
)
