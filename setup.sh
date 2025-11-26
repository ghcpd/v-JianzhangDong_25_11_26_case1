#!/bin/bash

# setup.sh - Environment setup script for Linux/macOS

echo "Setting up Python environment for security audit..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "Python version:"
python3 --version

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
echo "Installing requirements..."
pip install -r requirements.txt

# Set environment variables for secure version
echo "Setting environment variables..."
export THIRD_PARTY_API_KEY="sk_test_secure_key_from_env"
export DB_PASSWORD="secure_db_password_from_env"
export JWT_SECRET="secure_jwt_secret_from_env"

# Create logs directory
mkdir -p logs

echo ""
echo "Setup complete!"
echo "Environment variables have been set for this session."
echo "To activate the virtual environment in future sessions, run: source venv/bin/activate"
echo ""
