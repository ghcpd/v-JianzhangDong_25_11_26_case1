#!/bin/bash

# setup.sh - Setup script for Linux/macOS
# This script installs required dependencies and creates the environment

set -e  # Exit on error

echo "======================================"
echo "Security Audit Setup Script"
echo "======================================"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "Python version: $(python3 --version)"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
else
    echo "Virtual environment already exists."
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file for testing
echo "Creating .env file..."
cat > .env << EOF
THIRD_PARTY_API_KEY=sk_live_test_key_123
DB_PASSWORD=secure_password_123
JWT_SECRET=jwt_secret_test_key
FLASK_ENV=production
EOF

# Create logs directory
mkdir -p logs

echo "======================================"
echo "Setup completed successfully!"
echo "======================================"
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To run tests on Linux/macOS:"
echo "  bash run_test.sh"
echo ""
echo "Or use the automatic test runner:"
echo "  python auto_test.py"
