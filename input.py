import ast
import ipaddress
import json
import os
import socket
import sqlite3
import tarfile
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import requests
from flask import Flask, request, jsonify
from werkzeug.exceptions import HTTPException

app = Flask(__name__)

# Secrets and configurable parameters should come from the environment
THIRD_PARTY_API_KEY = os.environ.get("THIRD_PARTY_API_KEY")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
JWT_SECRET = os.environ.get("JWT_SECRET")

DB_PATH = os.environ.get("DB_PATH", "user.db")
BACKUP_DIR = Path(os.environ.get("BACKUP_DIR", "backups")).resolve()
ALLOWED_FETCH_SCHEMES = {"http", "https"}


def _is_public_ip(ip_str: str) -> bool:
    ip = ipaddress.ip_address(ip_str)
    return not (
        ip.is_private
        or ip.is_loopback
        or ip.is_reserved
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_unspecified
    )


def _validate_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_FETCH_SCHEMES:
        raise ValueError("Unsupported URL scheme")
    hostname = parsed.hostname
    if not hostname:
        raise ValueError("Invalid URL")

    try:
        infos = socket.getaddrinfo(hostname, parsed.port or 80)
    except socket.gaierror as exc:
        raise ValueError("Could not resolve host") from exc

    for info in infos:
        ip = info[4][0]
        if not _is_public_ip(ip):
            raise ValueError("URL resolves to a private or restricted IP")
    return parsed.geturl()


def get_user_by_name(username: str):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        query = "SELECT id, name, email FROM users WHERE name = ?"
        cursor.execute(query, (username,))
        result = cursor.fetchall()
        return result
    finally:
        conn.close()


def fetch_remote_resource(url: str):
    safe_url = _validate_url(url)
    res = requests.get(safe_url, timeout=5)
    res.raise_for_status()
    return res.text


def run_backup(filename: str):
    filename_path = Path(filename).resolve()
    cwd = Path.cwd().resolve()
    if not str(filename_path).startswith(str(cwd)):
        raise ValueError("Invalid filename path")
    if not filename_path.exists() or not filename_path.is_file():
        raise FileNotFoundError(f"{filename} does not exist or is not a file")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    dest = BACKUP_DIR / f"backup_{timestamp}.tar.gz"
    with tarfile.open(dest, "w:gz") as tar:
        tar.add(filename_path, arcname=filename_path.name)
    return str(dest)


def load_config(config_str: str):
    try:
        return json.loads(config_str)
    except json.JSONDecodeError:
        try:
            return ast.literal_eval(config_str)
        except Exception as exc:
            raise ValueError("Invalid configuration format") from exc


@app.errorhandler(Exception)
def handle_exceptions(error):
    if isinstance(error, HTTPException):
        return jsonify(error=str(error)), error.code
    return jsonify(error="Internal server error"), 500


@app.route("/user", methods=["GET"])
def user_route():
    username = request.args.get("username", "")
    return jsonify({"data": get_user_by_name(username)})


@app.route("/fetch", methods=["POST"])
def fetch_route():
    payload = request.get_json(force=True, silent=False) or {}
    url = payload.get("url")
    if not url:
        return jsonify(error="Missing 'url'"), 400
    return jsonify({"data": fetch_remote_resource(url)})


@app.route("/backup", methods=["POST"])
def backup_route():
    payload = request.get_json(force=True, silent=False) or {}
    filename = payload.get("filename")
    if not filename:
        return jsonify(error="Missing 'filename'"), 400
    dest = run_backup(filename)
    return jsonify({"status": "ok", "backup": dest})


@app.route("/config", methods=["POST"])
def config_route():
    cfg = load_config(request.data.decode())
    return jsonify(cfg)


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG") == "1"
    app.run(debug=debug_mode)
