import json
import sqlite3
import requests
import os
import re
import subprocess
from flask import Flask, request
from urllib.parse import urlparse

app = Flask(__name__)

# Load secrets from environment variables (never hardcode!)
THIRD_PARTY_API_KEY = os.environ.get("THIRD_PARTY_API_KEY", "")

DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

JWT_SECRET = os.environ.get("JWT_SECRET", "")

# Whitelist of allowed domains for SSRF protection
ALLOWED_DOMAINS = ["trusted-api.example.com", "safe-resource.com"]


def get_user_by_name(username):
    # Fixed: Use parameterized queries to prevent SQL injection
    conn = sqlite3.connect("user.db")
    cursor = conn.cursor()
    query = "SELECT id, name, email FROM users WHERE name = ?"
    print("Executing:", query, "with parameter:", username)

    cursor.execute(query, (username,))
    result = cursor.fetchall()
    conn.close()
    return result


def fetch_remote_resource(url):
    # Fixed: Validate URL to prevent SSRF attacks
    try:
        parsed = urlparse(url)
        
        # Only allow HTTPS protocol
        if parsed.scheme != "https":
            raise ValueError("Only HTTPS URLs are allowed")
        
        # Check if domain is in whitelist
        if parsed.hostname not in ALLOWED_DOMAINS:
            raise ValueError(f"Domain {parsed.hostname} is not whitelisted")
        
        # Set timeout and verify SSL certificates
        res = requests.get(url, timeout=5, verify=True)
        return res.text
    except Exception as e:
        return f"Error: {str(e)}"


def run_backup(filename):
    # Fixed: Use subprocess with proper validation instead of os.system
    # Validate filename to prevent command injection
    if not re.match(r'^[a-zA-Z0-9_\-\.]+$', filename):
        raise ValueError("Invalid filename: only alphanumeric, dash, underscore, and dot allowed")
    
    # Use subprocess.run with shell=False for safety
    try:
        subprocess.run(
            ["tar", "-czf", "backup.tar.gz", filename],
            check=True,
            shell=False,
            timeout=30
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError) as e:
        raise RuntimeError(f"Backup failed: {str(e)}")


def load_config(config_str):
    # Fixed: Remove eval() to prevent code injection
    try:
        return json.loads(config_str)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON configuration: {str(e)}")


@app.route("/user", methods=["GET"])
def user_route():
    username = request.args.get("username", "")
    try:
        return {"data": get_user_by_name(username)}
    except Exception as e:
        return {"error": str(e)}, 400


@app.route("/fetch", methods=["POST"])
def fetch_route():
    try:
        url = request.json["url"]
        return {"data": fetch_remote_resource(url)}
    except Exception as e:
        return {"error": str(e)}, 400


@app.route("/backup", methods=["POST"])
def backup_route():
    try:
        filename = request.json["filename"]
        run_backup(filename)
        return {"status": "ok"}
    except Exception as e:
        return {"error": str(e)}, 400


@app.route("/config", methods=["POST"])
def config_route():
    try:
        cfg = load_config(request.data.decode())
        return cfg
    except Exception as e:
        return {"error": str(e)}, 400


if __name__ == "__main__":
    # Fixed: Disable debug mode in production
    app.run(debug=False, host="127.0.0.1", port=5000)