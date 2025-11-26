import json
import sqlite3
import requests
from flask import Flask, request
from urllib.parse import urlparse
import os
import subprocess
from functools import wraps
import logging
import jwt
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Retrieve secrets from environment variables instead of hardcoding
THIRD_PARTY_API_KEY = os.getenv("THIRD_PARTY_API_KEY", "")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
JWT_SECRET = os.getenv("JWT_SECRET", "")

# Validate required secrets are set
if not all([THIRD_PARTY_API_KEY, DB_PASSWORD, JWT_SECRET]):
    raise ValueError("Required environment variables not set")

# Configure Flask to disable debug mode in production
app.config["DEBUG"] = os.getenv("FLASK_ENV", "production") == "development"

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_user_by_name(username):
    """
    Fetch user by name using parameterized queries to prevent SQL injection.
    """
    conn = sqlite3.connect("user.db")
    cursor = conn.cursor()
    
    # Use parameterized query with ? placeholder
    query = "SELECT id, name, email FROM users WHERE name = ?"
    logger.info("Executing query for username: %s", username)
    
    cursor.execute(query, (username,))
    result = cursor.fetchall()
    conn.close()
    return result


def fetch_remote_resource(url):
    """
    Fetch a remote resource with URL validation to prevent SSRF.
    """
    # Validate URL scheme
    parsed = urlparse(url)
    if parsed.scheme not in ["http", "https"]:
        raise ValueError("Invalid URL scheme. Only http/https allowed.")
    
    # Validate host to prevent SSRF attacks
    blocked_hosts = ["localhost", "127.0.0.1", "0.0.0.0"]
    if parsed.hostname in blocked_hosts:
        raise ValueError("Access to local resources is not allowed.")
    
    # Set timeout and verify SSL
    try:
        res = requests.get(url, timeout=10, verify=True)
        res.raise_for_status()  # Raise exception for bad status codes
        return res.text
    except requests.exceptions.RequestException as e:
        logger.error("Error fetching URL: %s", str(e))
        raise


def run_backup(filename):
    """
    Run backup using subprocess with proper argument escaping to prevent command injection.
    """
    # Validate filename to prevent path traversal and command injection
    if ".." in filename or filename.startswith("/"):
        raise ValueError("Invalid filename: path traversal detected.")
    
    # Allow only alphanumeric, underscore, dot, and hyphen
    if not all(c.isalnum() or c in "._-" for c in filename):
        raise ValueError("Invalid filename: special characters not allowed.")
    
    try:
        # Use subprocess.run with a list of arguments instead of string interpolation
        backup_name = f"backup_{filename}.tar.gz"
        subprocess.run(
            ["tar", "-czf", backup_name, filename],
            check=True,
            capture_output=True,
            timeout=30
        )
        logger.info("Backup created: %s", backup_name)
    except subprocess.CalledProcessError as e:
        logger.error("Backup failed: %s", str(e))
        raise ValueError("Backup operation failed")
    except FileNotFoundError:
        logger.error("tar command not found")
        raise ValueError("tar utility not available on this system")


def load_config(config_str):
    """
    Load configuration from JSON string safely without eval.
    """
    try:
        # Only use json.loads, never eval
        return json.loads(config_str)
    except json.JSONDecodeError as e:
        logger.error("Invalid JSON configuration: %s", str(e))
        raise ValueError("Invalid JSON configuration")


@app.route("/user", methods=["GET"])
def user_route():
    """
    Get user by name with input validation.
    """
    username = request.args.get("username", "")
    
    # Validate input
    if not username or len(username) > 255:
        return {"error": "Invalid username"}, 400
    
    try:
        return {"data": get_user_by_name(username)}
    except Exception as e:
        logger.error("Error fetching user: %s", str(e))
        return {"error": "Internal server error"}, 500


@app.route("/fetch", methods=["POST"])
def fetch_route():
    """
    Fetch remote resource with validation.
    """
    try:
        url = request.json.get("url", "")
        
        if not url:
            return {"error": "URL parameter required"}, 400
        
        return {"data": fetch_remote_resource(url)}
    except ValueError as e:
        return {"error": str(e)}, 400
    except Exception as e:
        logger.error("Error fetching remote resource: %s", str(e))
        return {"error": "Internal server error"}, 500


@app.route("/backup", methods=["POST"])
def backup_route():
    """
    Create backup with input validation.
    """
    try:
        filename = request.json.get("filename", "")
        
        if not filename:
            return {"error": "Filename parameter required"}, 400
        
        run_backup(filename)
        return {"status": "ok"}
    except ValueError as e:
        return {"error": str(e)}, 400
    except Exception as e:
        logger.error("Error in backup route: %s", str(e))
        return {"error": "Internal server error"}, 500


@app.route("/config", methods=["POST"])
def config_route():
    """
    Load configuration with validation.
    """
    try:
        config_data = request.data.decode("utf-8")
        cfg = load_config(config_data)
        return cfg
    except ValueError as e:
        return {"error": str(e)}, 400
    except Exception as e:
        logger.error("Error loading config: %s", str(e))
        return {"error": "Internal server error"}, 500


if __name__ == "__main__":
    # Disable debug mode in production
    app.run(debug=app.config["DEBUG"], host="127.0.0.1")