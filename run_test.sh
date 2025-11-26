#!/bin/bash

echo "================================"
echo "Flask Security Test Suite"
echo "================================"
echo "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# Test file to use (can be overridden)
TEST_FILE="${1:-inputs.py}"

echo "Testing file: $TEST_FILE"
echo ""

# Initialize test results
TESTS_PASSED=0
TESTS_FAILED=0

# Test 1: Check for hardcoded secrets
echo "[TEST 1] Checking for hardcoded secrets..."
if grep -E '(sk_live_|password123|my_jwt_secret_key)' "$TEST_FILE" > /dev/null 2>&1; then
    echo "❌ FAILED: Hardcoded secrets found in $TEST_FILE"
    TESTS_FAILED=$((TESTS_FAILED + 1))
else
    echo "✓ PASSED: No hardcoded secrets detected"
    TESTS_PASSED=$((TESTS_PASSED + 1))
fi
echo ""

# Test 2: Check for SQL injection vulnerability (string formatting in queries)
echo "[TEST 2] Checking for SQL injection vulnerabilities..."
if grep -E "f['\"]SELECT.*{|query.*=.*['\"].*\+.*username|\.format\(username" "$TEST_FILE" > /dev/null 2>&1; then
    echo "❌ FAILED: Potential SQL injection vulnerability detected"
    TESTS_FAILED=$((TESTS_FAILED + 1))
else
    echo "✓ PASSED: No SQL injection patterns detected"
    TESTS_PASSED=$((TESTS_PASSED + 1))
fi
echo ""

# Test 3: Check for command injection (os.system usage)
echo "[TEST 3] Checking for command injection vulnerabilities..."
if grep -E 'os\.system\(f["\'].*{|os\.system\(.*\+' "$TEST_FILE" > /dev/null 2>&1; then
    echo "❌ FAILED: Command injection vulnerability detected (os.system with string formatting)"
    TESTS_FAILED=$((TESTS_FAILED + 1))
else
    echo "✓ PASSED: No command injection via os.system detected"
    TESTS_PASSED=$((TESTS_PASSED + 1))
fi
echo ""

# Test 4: Check for eval() usage
echo "[TEST 4] Checking for code injection via eval()..."
if grep -E '^\s*return\s+eval\(|^\s*eval\(' "$TEST_FILE" > /dev/null 2>&1; then
    echo "❌ FAILED: Dangerous eval() function found"
    TESTS_FAILED=$((TESTS_FAILED + 1))
else
    echo "✓ PASSED: No eval() usage detected"
    TESTS_PASSED=$((TESTS_PASSED + 1))
fi
echo ""

# Test 5: Check for debug mode
echo "[TEST 5] Checking for debug mode in production..."
if grep -E 'debug\s*=\s*True' "$TEST_FILE" > /dev/null 2>&1; then
    echo "❌ FAILED: Debug mode is enabled"
    TESTS_FAILED=$((TESTS_FAILED + 1))
else
    echo "✓ PASSED: Debug mode is disabled"
    TESTS_PASSED=$((TESTS_PASSED + 1))
fi
echo ""

# Test 6: Check for parameterized queries (positive check)
echo "[TEST 6] Checking for parameterized SQL queries..."
if grep -E 'execute\([^,]+,\s*\(' "$TEST_FILE" > /dev/null 2>&1; then
    echo "✓ PASSED: Parameterized queries detected"
    TESTS_PASSED=$((TESTS_PASSED + 1))
else
    echo "❌ FAILED: No parameterized queries found"
    TESTS_FAILED=$((TESTS_FAILED + 1))
fi
echo ""

# Test 7: Check for environment variable usage (positive check)
echo "[TEST 7] Checking for environment variable usage..."
if grep -E 'os\.environ\.get' "$TEST_FILE" > /dev/null 2>&1; then
    echo "✓ PASSED: Environment variables are used for secrets"
    TESTS_PASSED=$((TESTS_PASSED + 1))
else
    echo "❌ FAILED: Secrets not loaded from environment variables"
    TESTS_FAILED=$((TESTS_FAILED + 1))
fi
echo ""

# Summary
echo "================================"
echo "Test Summary"
echo "================================"
echo "Tests Passed: $TESTS_PASSED"
echo "Tests Failed: $TESTS_FAILED"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo "✓ TEST PASSED"
    exit 0
else
    echo "❌ TEST FAILED"
    exit 1
fi
