import json
import sqlite3
import requests
import os
import subprocess
import re
from flask import Flask, request, jsonify
from urllib.parse import urlparse

app = Flask(__name__)

# Load secrets from environment variables
THIRD_PARTY_API_KEY = os.environ.get("THIRD_PARTY_API_KEY", "")

DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

JWT_SECRET = os.environ.get("JWT_SECRET", "")

# Whitelist of allowed domains for SSRF protection
ALLOWED_DOMAINS = ["api.example.com", "trusted-service.com"]


def get_user_by_name(username):
    """Secure version using parameterized queries to prevent SQL injection"""
    # Input validation
    if not username or not isinstance(username, str):
        return []
    
    # Sanitize input - only allow alphanumeric and basic characters
    if not re.match(r'^[\w\-\.@]+$', username):
        return []
    
    conn = sqlite3.connect("user.db")
    cursor = conn.cursor()
    
    # Use parameterized query to prevent SQL injection
    query = "SELECT id, name, email FROM users WHERE name = ?"
    print("Executing parameterized query")
    
    try:
        cursor.execute(query, (username,))
        result = cursor.fetchall()
    except Exception as e:
        print(f"Database error: {e}")
        result = []
    finally:
        conn.close()
    
    return result


def fetch_remote_resource(url):
    """Secure version with URL validation to prevent SSRF"""
    try:
        parsed = urlparse(url)
        
        # Validate scheme
        if parsed.scheme not in ["http", "https"]:
            raise ValueError("Invalid URL scheme")
        
        # Validate domain against whitelist
        if parsed.netloc not in ALLOWED_DOMAINS:
            raise ValueError("Domain not in whitelist")
        
        # Add timeout to prevent hanging
        res = requests.get(url, timeout=5)
        res.raise_for_status()
        return res.text
    except Exception as e:
        return f"Error fetching resource: {str(e)}"


def run_backup(filename):
    """Secure version using subprocess with validation to prevent command injection"""
    # Validate filename - only allow alphanumeric, dash, underscore, and dot
    if not re.match(r'^[\w\-\.]+$', filename):
        raise ValueError("Invalid filename")
    
    # Check if file exists
    if not os.path.isfile(filename):
        raise FileNotFoundError(f"File {filename} not found")
    
    # Use subprocess with list arguments to prevent command injection
    try:
        subprocess.run(
            ["tar", "-czf", "backup.tar.gz", filename],
            check=True,
            capture_output=True,
            timeout=30
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Backup failed: {e}")


def load_config(config_str):
    """Secure version - removed eval() to prevent code injection"""
    try:
        return json.loads(config_str)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON configuration: {str(e)}")


@app.route("/user", methods=["GET"])
def user_route():
    username = request.args.get("username", "")
    try:
        data = get_user_by_name(username)
        return jsonify({"data": data})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/fetch", methods=["POST"])
def fetch_route():
    if not request.json or "url" not in request.json:
        return jsonify({"error": "URL required"}), 400
    
    url = request.json["url"]
    try:
        data = fetch_remote_resource(url)
        return jsonify({"data": data})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/backup", methods=["POST"])
def backup_route():
    if not request.json or "filename" not in request.json:
        return jsonify({"error": "Filename required"}), 400
    
    filename = request.json["filename"]
    try:
        run_backup(filename)
        return jsonify({"status": "ok"})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/config", methods=["POST"])
def config_route():
    try:
        cfg = load_config(request.data.decode())
        return jsonify(cfg)
    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    # Disable debug mode in production
    app.run(debug=False, host="127.0.0.1")