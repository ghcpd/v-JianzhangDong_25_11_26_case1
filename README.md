# Flask Security Audit and Remediation Project

## Overview

This project contains a comprehensive security audit and remediation of a Flask web application (`inputs.py`). The original application contained multiple critical security vulnerabilities that have been identified, documented, and fixed.

## Project Structure

### Generated Files

| File | Purpose |
|------|---------|
| `inputs.py` | **Secured version** of the Flask application with all vulnerabilities fixed |
| `inputs_backup.py` | **Original vulnerable version** preserved for reference and testing |
| `report.json` | Detailed security audit report with all vulnerabilities, severities, and fixes |
| `requirements.txt` | Python dependencies required to run the application |
| `Dockerfile` | Docker container configuration for isolated testing environment |
| `setup.sh` | Linux/macOS environment setup script |
| `run_test.sh` | Linux/macOS security test script |
| `run_test.bat` | Windows security test script |
| `auto_test.py` | Cross-platform automatic test execution script |
| `README.md` | This documentation file |
| `logs/test_run.log` | Test execution logs (created after running tests) |

## Vulnerabilities Identified

### Summary
- **Total Vulnerabilities**: 8
- **Critical**: 3 (SQL Injection, Command Injection, Code Injection)
- **High**: 3 (SSRF, Hardcoded Secrets)
- **Medium**: 1 (Debug Mode Enabled)
- **Low**: 1

### Detailed Vulnerabilities

1. **SQL Injection** (Line 20-21) - Critical
   - String concatenation in SQL queries allows arbitrary SQL execution
   - Fixed with parameterized queries

2. **Server-Side Request Forgery (SSRF)** (Line 26-27) - High
   - Unvalidated URL input allows internal network scanning
   - Fixed with URL validation, domain whitelist, and HTTPS enforcement

3. **Command Injection** (Line 32) - Critical
   - `os.system()` with user input allows arbitrary command execution
   - Fixed with `subprocess.run()` and input validation

4. **Code Injection via eval()** (Line 36-39) - Critical
   - `eval()` allows arbitrary Python code execution
   - Fixed by removing eval() and using only JSON parsing

5. **Hardcoded API Key** (Line 8) - High
   - API key exposed in source code
   - Fixed by loading from environment variables

6. **Hardcoded Database Password** (Line 10) - High
   - Database credentials in plain text
   - Fixed by loading from environment variables

7. **Hardcoded JWT Secret** (Line 12) - High
   - JWT signing key exposed in code
   - Fixed by loading from environment variables

8. **Debug Mode Enabled** (Line 66) - Medium
   - Flask debug mode exposes sensitive information
   - Fixed by disabling debug mode

## Environment Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Docker (optional, for containerized testing)

### Linux/macOS Setup

1. **Clone or navigate to the project directory**
```bash
cd /path/to/project
```

2. **Run the setup script**
```bash
chmod +x setup.sh
./setup.sh
```

3. **Activate the virtual environment**
```bash
source venv/bin/activate
```

4. **Set environment variables** (required for secure version)
```bash
export THIRD_PARTY_API_KEY="your_secure_api_key"
export DB_PASSWORD="your_secure_password"
export JWT_SECRET="your_secure_jwt_secret"
```

### Windows Setup

1. **Open PowerShell or Command Prompt**

2. **Create virtual environment**
```powershell
python -m venv venv
```

3. **Activate virtual environment**
```powershell
# PowerShell
.\venv\Scripts\Activate.ps1

# Command Prompt
.\venv\Scripts\activate.bat
```

4. **Install dependencies**
```powershell
pip install -r requirements.txt
```

5. **Set environment variables** (required for secure version)
```powershell
# PowerShell
$env:THIRD_PARTY_API_KEY="your_secure_api_key"
$env:DB_PASSWORD="your_secure_password"
$env:JWT_SECRET="your_secure_jwt_secret"

# Command Prompt
set THIRD_PARTY_API_KEY=your_secure_api_key
set DB_PASSWORD=your_secure_password
set JWT_SECRET=your_secure_jwt_secret
```

6. **Create logs directory**
```powershell
mkdir logs
```

### Docker Setup

1. **Build Docker image**
```bash
docker build -t flask-security-test .
```

2. **Run container**
```bash
docker run -p 5000:5000 flask-security-test
```

## Running Security Tests

### Testing the Original Vulnerable Version

**Linux/macOS:**
```bash
chmod +x run_test.sh
./run_test.sh inputs_backup.py
```

**Windows:**
```cmd
run_test.bat inputs_backup.py
```

**Expected Result:** `TEST FAILED` (vulnerabilities detected)

### Testing the Secured Version

**Linux/macOS:**
```bash
./run_test.sh inputs.py
```

**Windows:**
```cmd
run_test.bat inputs.py
```

**Expected Result:** `TEST PASSED` (no vulnerabilities detected)

## Automatic Testing with auto_test.py

The `auto_test.py` script automatically detects your environment (Windows/Linux/macOS/Docker) and runs the appropriate test script.

### Usage

**Test the secure version:**
```bash
python auto_test.py
# or
python auto_test.py inputs.py
```

**Test the vulnerable version:**
```bash
python auto_test.py inputs_backup.py
```

### Features
- Automatic environment detection
- Cross-platform compatibility
- Comprehensive logging to `logs/test_run.log`
- Clear pass/fail status
- Timestamp tracking

## Viewing Test Logs

Test execution logs are saved to `logs/test_run.log` and include:
- Environment information
- Timestamp
- Test file being analyzed
- Detailed test results for each security check
- Final status: `TEST PASSED` or `TEST FAILED`

**View logs:**

**Linux/macOS:**
```bash
cat logs/test_run.log
```

**Windows:**
```cmd
type logs\test_run.log
```

## Test Criteria

The security tests check for:

1. ✓ No hardcoded secrets (API keys, passwords, JWT secrets)
2. ✓ No SQL injection vulnerabilities (parameterized queries used)
3. ✓ No command injection vulnerabilities (no dangerous os.system usage)
4. ✓ No code injection vulnerabilities (no eval() usage)
5. ✓ Debug mode disabled in production
6. ✓ Proper parameterized SQL query implementation
7. ✓ Secrets loaded from environment variables

## Security Best Practices Implemented

### 1. Input Validation
- SQL: Parameterized queries with `?` placeholders
- Commands: Regex validation + subprocess with `shell=False`
- URLs: Scheme validation, domain whitelist, SSL verification

### 2. Secret Management
- All secrets moved to environment variables
- No hardcoded credentials in source code
- Proper separation of configuration from code

### 3. Defense in Depth
- Multiple layers of validation
- Timeouts on external operations
- Error handling without information disclosure
- Least privilege principle

### 4. Production Hardening
- Debug mode disabled
- Localhost binding during development
- Production-ready error responses

## Running the Application

### Development Mode (Secure Version)

**Set environment variables first:**

**Linux/macOS:**
```bash
export THIRD_PARTY_API_KEY="your_key_here"
export DB_PASSWORD="your_password_here"
export JWT_SECRET="your_secret_here"
python inputs.py
```

**Windows:**
```powershell
$env:THIRD_PARTY_API_KEY="your_key_here"
$env:DB_PASSWORD="your_password_here"
$env:JWT_SECRET="your_secret_here"
python inputs.py
```

### Production Deployment

For production, use a WSGI server like Gunicorn or uWSGI:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 inputs:app
```

## Viewing the Security Report

The detailed security audit report is available in JSON format:

```bash
cat report.json
# or
python -m json.tool report.json
```

The report includes:
- Vulnerability summary with severity counts
- Detailed information for each vulnerability
- Line numbers affected
- Explanation of fixes
- Secure code snippets

## Testing Verification

### Expected Test Results

| File | Test Result | Reason |
|------|------------|--------|
| `inputs_backup.py` | **TEST FAILED** | Contains all 8 vulnerabilities |
| `inputs.py` | **TEST PASSED** | All vulnerabilities fixed |

### Manual Verification

You can manually verify the fixes by comparing:

```bash
# View differences
diff inputs_backup.py inputs.py

# Or use a visual diff tool
code --diff inputs_backup.py inputs.py
```

## Troubleshooting

### Common Issues

**Issue**: `Permission denied` when running `.sh` scripts
```bash
chmod +x setup.sh run_test.sh
```

**Issue**: Python module not found
```bash
pip install -r requirements.txt
```

**Issue**: Environment variables not set
- Ensure you export/set environment variables before running the application
- Check your shell's environment: `env | grep API_KEY`

**Issue**: Tests fail on Windows with encoding errors
- Ensure files are saved with UTF-8 encoding
- Run scripts in PowerShell or Command Prompt with UTF-8 support

## Additional Resources

### Further Security Enhancements

Consider implementing:
1. **Rate Limiting**: Prevent brute force attacks
2. **Authentication**: Add JWT token validation
3. **Input Sanitization**: Additional validation layers
4. **Logging**: Comprehensive security event logging
5. **WAF**: Web Application Firewall integration
6. **HTTPS**: SSL/TLS certificates for encrypted communication
7. **CSRF Protection**: Cross-Site Request Forgery tokens
8. **CSP Headers**: Content Security Policy implementation

### Security Testing Tools

- **Static Analysis**: Bandit, Semgrep
- **Dynamic Analysis**: OWASP ZAP, Burp Suite
- **Dependency Scanning**: Safety, Snyk
- **Secret Scanning**: GitGuardian, TruffleHog

## License

This is a security demonstration project for educational purposes.

## Contact

For questions or issues, please refer to the security audit report (`report.json`) for detailed vulnerability information and remediation steps.

---

**Last Updated**: November 26, 2025
**Status**: All vulnerabilities remediated ✓
