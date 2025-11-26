#!/bin/bash

# run_test.sh - Test script for Linux/macOS
# Tests vulnerability detection in original vs secure version

echo "========================================"
echo "Security Audit Test Suite"
echo "========================================"
echo ""

# Ensure we're in the correct directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Create logs directory
mkdir -p logs

# Initialize test results
TEST_PASSED=true

echo "[TEST 1] Checking for hardcoded secrets in inputs_backup.py (vulnerable version)..."
if grep -q "sk_live_1234567890abcdef" inputs_backup.py && \
   grep -q "password123" inputs_backup.py && \
   grep -q "my_jwt_secret_key" inputs_backup.py; then
    echo "✓ PASS: Hardcoded secrets detected in vulnerable version"
else
    echo "✗ FAIL: Could not detect hardcoded secrets in vulnerable version"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 2] Checking for SQL injection vulnerability in inputs_backup.py..."
if grep -q "SELECT id, name, email FROM users WHERE name = '{username}'" inputs_backup.py; then
    echo "✓ PASS: SQL injection vulnerability detected in vulnerable version"
else
    echo "✗ FAIL: SQL injection pattern not found in vulnerable version"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 3] Checking for command injection vulnerability in inputs_backup.py..."
if grep -q "os.system(f\"tar -czf backup.tar.gz {filename}\")" inputs_backup.py; then
    echo "✓ PASS: Command injection vulnerability detected in vulnerable version"
else
    echo "✗ FAIL: Command injection pattern not found in vulnerable version"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 4] Checking for eval() code injection in inputs_backup.py..."
if grep -q "return eval(config_str)" inputs_backup.py; then
    echo "✓ PASS: eval() code injection detected in vulnerable version"
else
    echo "✗ FAIL: eval() pattern not found in vulnerable version"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 5] Checking for debug mode enabled in inputs_backup.py..."
if grep -q "app.run(debug=True)" inputs_backup.py; then
    echo "✓ PASS: Debug mode detected in vulnerable version"
else
    echo "✗ FAIL: Debug mode pattern not found in vulnerable version"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 6] Verifying secrets removed from inputs.py (secure version)..."
if ! grep -q "sk_live_1234567890abcdef" inputs.py && \
   ! grep -q "password123" inputs.py && \
   ! grep -q "my_jwt_secret_key" inputs.py; then
    echo "✓ PASS: Hardcoded secrets removed from secure version"
else
    echo "✗ FAIL: Hardcoded secrets still present in secure version"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 7] Verifying parameterized queries in inputs.py..."
if grep -q "cursor.execute(query, (username,))" inputs.py; then
    echo "✓ PASS: Parameterized queries implemented in secure version"
else
    echo "✗ FAIL: Parameterized queries not found in secure version"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 8] Verifying subprocess.run() replaces os.system() in inputs.py..."
if grep -q "subprocess.run" inputs.py && ! grep -q "os.system" inputs.py; then
    echo "✓ PASS: subprocess.run() implemented, os.system() removed"
else
    echo "✗ FAIL: subprocess.run() not properly implemented"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 9] Verifying eval() removed from inputs.py..."
if ! grep -q "return eval(config_str)" inputs.py; then
    echo "✓ PASS: eval() removed from secure version"
else
    echo "✗ FAIL: eval() still present in secure version"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 10] Verifying debug mode disabled in inputs.py..."
if grep -q "app.run(debug=False" inputs.py; then
    echo "✓ PASS: Debug mode disabled in secure version"
else
    echo "✗ FAIL: Debug mode not properly disabled"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 11] Verifying environment variables used in inputs.py..."
if grep -q "os.environ.get(\"THIRD_PARTY_API_KEY\"" inputs.py && \
   grep -q "os.environ.get(\"DB_PASSWORD\"" inputs.py && \
   grep -q "os.environ.get(\"JWT_SECRET\"" inputs.py; then
    echo "✓ PASS: Environment variables properly used"
else
    echo "✗ FAIL: Environment variables not properly implemented"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 12] Verifying SSRF protection in inputs.py..."
if grep -q "ALLOWED_DOMAINS" inputs.py && grep -q "urlparse" inputs.py; then
    echo "✓ PASS: SSRF protection implemented"
else
    echo "✗ FAIL: SSRF protection not found"
    TEST_PASSED=false
fi
echo ""

echo "[TEST 13] Checking report.json exists..."
if [ -f "report.json" ]; then
    echo "✓ PASS: report.json exists"
    
    # Validate JSON format
    if python3 -m json.tool report.json > /dev/null 2>&1; then
        echo "✓ PASS: report.json is valid JSON"
    else
        echo "✗ FAIL: report.json is not valid JSON"
        TEST_PASSED=false
    fi
else
    echo "✗ FAIL: report.json not found"
    TEST_PASSED=false
fi
echo ""

echo "========================================"
if [ "$TEST_PASSED" = true ]; then
    echo "TEST RESULT: TEST PASSED"
    echo "All security fixes verified successfully!"
    exit 0
else
    echo "TEST RESULT: TEST FAILED"
    echo "Some tests failed. Please review the output above."
    exit 1
fi
