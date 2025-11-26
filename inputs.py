import ast
import json
import logging
import os
import re
import sqlite3
import socket
import subprocess
import ipaddress
from urllib.parse import urlparse

import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# Secrets are injected via environment variables rather than hard-coded values
THIRD_PARTY_API_KEY = os.getenv("THIRD_PARTY_API_KEY")
DB_PASSWORD = os.getenv("DB_PASSWORD")
JWT_SECRET = os.getenv("JWT_SECRET")

logging.basicConfig(level=logging.INFO)


def get_user_by_name(username):
    """Retrieve a user by exact username, using a parameterized query and basic input validation.

    Prevents SQL injection by using parameterized queries and rejecting invalid characters.
    """
    # Basic validation: allow alphanumeric and limited punctuation, max length 150
    if not username or not re.match(r"^[A-Za-z0-9_\-]{1,150}$", username):
        logging.warning("Invalid username provided: %s", username)
        return []

    conn = sqlite3.connect(os.path.join(os.getcwd(), "user.db"))
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, name, email FROM users WHERE name = ?", (username,))
        result = cursor.fetchall()
    except sqlite3.Error as e:
        logging.exception("Database error occurred")
        result = []
    finally:
        conn.close()
    return result


def fetch_remote_resource(url, timeout=5):
    """Safely fetch remote resources with URL validation and a timeout.

    To mitigate SSRF, this function forbids local addresses (localhost, 127.0.0.1) and private IP ranges.
    """
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            raise ValueError("Unsupported URL scheme")
        host = parsed.hostname
        if not host:
            raise ValueError("Invalid host in URL")
        # Resolve host to IP and check if it's private or localhost
        ip = socket.gethostbyname(host)
        ip_addr = ipaddress.ip_address(ip)
        if ip_addr.is_private or ip_addr.is_loopback:
            raise ValueError("Fetching local/private addresses is not allowed")
        res = requests.get(url, timeout=timeout, allow_redirects=True)
        res.raise_for_status()
        return res.text
    except Exception:
        logging.exception("Failed to fetch remote resource %s", url)
        return ""


def run_backup(filename):
    """Create a tar gz backup of a single file safely, preventing command injection.

    Only accept a basename (no directories) and run `tar` without shell to avoid injection.
    """
    # Disallow directory separators and absolute paths
    if os.path.basename(filename) != filename or os.path.sep in filename or filename == "":
        raise ValueError("Invalid filename")
    # Prevent suspicious characters like ';' or '&'
    if re.search(r"[;&|]", filename):
        raise ValueError("Invalid filename characters")
    # Ensure file exists
    if not os.path.exists(filename):
        raise FileNotFoundError("File not found")
    # Run tar safely without shell
    subprocess.run(["tar", "-czf", "backup.tar.gz", filename], check=True)


def load_config(config_str):
    """Load configuration from a JSON string. Fall back to ast.literal_eval if JSON parsing fails.

    Avoids using eval which can execute arbitrary code.
    """
    try:
        return json.loads(config_str)
    except json.JSONDecodeError:
        try:
            return ast.literal_eval(config_str)
        except Exception:
            logging.exception("Failed to parse configuration")
            return {}


@app.route("/user", methods=["GET"])
def user_route():
    username = request.args.get("username", "")
    data = get_user_by_name(username)
    return jsonify({"data": data})


@app.route("/fetch", methods=["POST"])
def fetch_route():
    json_payload = request.get_json(silent=True)
    if not json_payload or "url" not in json_payload:
        return jsonify({"error": "missing url"}), 400
    url = json_payload["url"]
    return jsonify({"data": fetch_remote_resource(url)})


@app.route("/backup", methods=["POST"])
def backup_route():
    json_payload = request.get_json(silent=True)
    if not json_payload or "filename" not in json_payload:
        return jsonify({"error": "missing filename"}), 400
    filename = json_payload["filename"]
    try:
        run_backup(filename)
        return jsonify({"status": "ok"})
    except Exception as e:
        logging.exception("Backup failed")
        return jsonify({"error": str(e)}), 400


@app.route("/config", methods=["POST"])
def config_route():
    cfg = load_config(request.data.decode())
    return jsonify(cfg)


if __name__ == "__main__":
    # Disable debug by default to avoid exposing Werkzeug debugger; controlled via env var
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(debug=debug_mode, host="127.0.0.1")