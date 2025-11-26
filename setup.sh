#!/bin/bash

echo "================================"
echo "Setting up Flask Security Test Environment"
echo "================================"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "Python version: $(python3 --version)"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Set environment variables for secure version
export THIRD_PARTY_API_KEY="secure_key_from_env"
export DB_PASSWORD="secure_password_from_env"
export JWT_SECRET="secure_jwt_secret_from_env"

# Create logs directory
mkdir -p logs

echo "================================"
echo "Setup complete!"
echo "================================"
echo "To activate the environment, run: source venv/bin/activate"
echo "To run tests, execute: ./run_test.sh"
