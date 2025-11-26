FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tar \
    gzip \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create .env file for testing (in real scenario, use docker secrets or environment)
RUN echo "THIRD_PARTY_API_KEY=sk_live_test_key_123" > .env && \
    echo "DB_PASSWORD=secure_password_123" >> .env && \
    echo "JWT_SECRET=jwt_secret_test_key" >> .env && \
    echo "FLASK_ENV=production" >> .env

# Copy application code
COPY inputs_backup.py .
COPY inputs.py .

# Create logs directory
RUN mkdir -p logs

# Expose port
EXPOSE 5000

# Run tests
CMD ["python", "auto_test.py"]
