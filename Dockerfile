FROM python:3.11-slim

WORKDIR /app

# Copy requirements first for better layer caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY inputs.py .
COPY inputs_backup.py .

# Set environment variables (for demonstration - in production use secrets management)
ENV THIRD_PARTY_API_KEY="sk_test_secure_key_from_env"
ENV DB_PASSWORD="secure_db_password_from_env"
ENV JWT_SECRET="secure_jwt_secret_from_env"

# Create logs directory
RUN mkdir -p logs

# Expose port (if running as a service)
EXPOSE 5000

# Default command
CMD ["python", "inputs.py"]
