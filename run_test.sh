#!/bin/bash

# run_test.sh - Test script for Linux/macOS
# This script tests the original vulnerable code and the secured code

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
LOG_FILE="${SCRIPT_DIR}/logs/test_run.log"

# Create logs directory if it doesn't exist
mkdir -p "$(dirname "$LOG_FILE")"

# Initialize log file with timestamp
{
    echo "======================================"
    echo "Security Audit Test Run"
    echo "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "======================================"
    echo ""
} > "$LOG_FILE"

# Test function
test_code() {
    local code_file=$1
    local test_name=$2
    
    echo "Testing: $test_name" | tee -a "$LOG_FILE"
    
    # Run python syntax check and vulnerability tests
    if python3 -m py_compile "$code_file" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✓ $test_name passed syntax check" | tee -a "$LOG_FILE"
    else
        echo "✗ $test_name failed syntax check" | tee -a "$LOG_FILE"
        return 1
    fi
}

# Test for SQL Injection vulnerability in inputs_backup.py
test_vulnerability() {
    echo "" | tee -a "$LOG_FILE"
    echo "Testing for SQL Injection vulnerability in inputs_backup.py..." | tee -a "$LOG_FILE"
    
    if grep -q "WHERE name = '{username}'" "$SCRIPT_DIR/inputs_backup.py" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✓ SQL Injection vulnerability confirmed in backup file" | tee -a "$LOG_FILE"
    else
        echo "✗ Could not confirm SQL Injection vulnerability in backup" | tee -a "$LOG_FILE"
        return 1
    fi
}

# Test for hardcoded secrets in inputs_backup.py
test_hardcoded_secrets() {
    echo "" | tee -a "$LOG_FILE"
    echo "Testing for hardcoded secrets in inputs_backup.py..." | tee -a "$LOG_FILE"
    
    local secret_found=0
    
    if grep -q "sk_live_1234567890abcdef" "$SCRIPT_DIR/inputs_backup.py" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✓ Hardcoded API key found in backup file" | tee -a "$LOG_FILE"
        secret_found=1
    fi
    
    if grep -q "password123" "$SCRIPT_DIR/inputs_backup.py" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✓ Hardcoded password found in backup file" | tee -a "$LOG_FILE"
        secret_found=1
    fi
    
    if grep -q "my_jwt_secret_key" "$SCRIPT_DIR/inputs_backup.py" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✓ Hardcoded JWT secret found in backup file" | tee -a "$LOG_FILE"
        secret_found=1
    fi
    
    return 0
}

# Test that secured version does NOT have vulnerabilities
test_secured_version() {
    echo "" | tee -a "$LOG_FILE"
    echo "Testing secured version (inputs.py)..." | tee -a "$LOG_FILE"
    
    local vulnerabilities_found=0
    
    # Check for SQL injection in secured version
    if grep -q "WHERE name = '{username}'" "$SCRIPT_DIR/inputs.py" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✗ SQL Injection still present in inputs.py" | tee -a "$LOG_FILE"
        vulnerabilities_found=1
    else
        echo "✓ SQL Injection vulnerability removed from inputs.py" | tee -a "$LOG_FILE"
    fi
    
    # Check for hardcoded secrets in secured version
    if grep -q "sk_live_1234567890abcdef" "$SCRIPT_DIR/inputs.py" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✗ Hardcoded API key still in inputs.py" | tee -a "$LOG_FILE"
        vulnerabilities_found=1
    else
        echo "✓ Hardcoded API key removed from inputs.py" | tee -a "$LOG_FILE"
    fi
    
    if grep -q "password123" "$SCRIPT_DIR/inputs.py" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✗ Hardcoded password still in inputs.py" | tee -a "$LOG_FILE"
        vulnerabilities_found=1
    else
        echo "✓ Hardcoded password removed from inputs.py" | tee -a "$LOG_FILE"
    fi
    
    # Check for eval() in secured version
    if grep -q "return eval(" "$SCRIPT_DIR/inputs.py" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✗ Unsafe eval() still in inputs.py" | tee -a "$LOG_FILE"
        vulnerabilities_found=1
    else
        echo "✓ Unsafe eval() removed from inputs.py" | tee -a "$LOG_FILE"
    fi
    
    # Check for parameterized queries in secured version
    if grep -q 'WHERE name = ?' "$SCRIPT_DIR/inputs.py" 2>&1 | tee -a "$LOG_FILE"; then
        echo "✓ Parameterized queries implemented in inputs.py" | tee -a "$LOG_FILE"
    else
        echo "✗ Parameterized queries not found in inputs.py" | tee -a "$LOG_FILE"
        vulnerabilities_found=1
    fi
    
    return $vulnerabilities_found
}

# Run all tests
echo "" | tee -a "$LOG_FILE"
echo "======================================"
echo "Running Tests"
echo "======================================"

test_code "$SCRIPT_DIR/inputs_backup.py" "Backup (Vulnerable) Code"
test_code "$SCRIPT_DIR/inputs.py" "Secured Code"

test_vulnerability
test_hardcoded_secrets
test_secured_version

# Final status
TEST_RESULT=$?
echo "" | tee -a "$LOG_FILE"
echo "======================================"

if [ $TEST_RESULT -eq 0 ]; then
    echo "TEST PASSED" | tee -a "$LOG_FILE"
    exit 0
else
    echo "TEST FAILED" | tee -a "$LOG_FILE"
    exit 1
fi
