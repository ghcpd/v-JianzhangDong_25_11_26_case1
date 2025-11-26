FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY inputs.py .

# Set environment variables for secure version
ENV THIRD_PARTY_API_KEY="secure_key_from_env"
ENV DB_PASSWORD="secure_password_from_env"
ENV JWT_SECRET="secure_jwt_secret_from_env"

# Expose port
EXPOSE 5000

# Run the application
CMD ["python", "inputs.py"]
