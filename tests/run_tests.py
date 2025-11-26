import json
import os
import sqlite3
import subprocess
import time
from urllib.parse import quote_plus

import requests

SERVER_URL = os.getenv("TEST_SERVER_URL", "http://127.0.0.1:5000")


def setup_db():
    conn = sqlite3.connect("user.db")
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS users")
    cur.execute("CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT)")
    cur.execute("INSERT INTO users (name, email) VALUES (?, ?)", ("alice", "alice@example.com"))
    cur.execute("INSERT INTO users (name, email) VALUES (?, ?)", ("bob", "bob@example.com"))
    conn.commit()
    conn.close()


def wait_server():
    t0 = time.time()
    while time.time() - t0 < 15:
        try:
            r = requests.get(SERVER_URL + "/user?username=alice", timeout=1)
            if r.status_code == 200:
                return True
        except Exception:
            time.sleep(0.5)
    return False


def test_sql_injection():
    # Try to inject ' OR '1'='1 to retrieve all users; secure implementation should return only matching user
    payload = quote_plus("alice' OR '1'='1")
    r = requests.get(SERVER_URL + f"/user?username={payload}")
    data = r.json().get("data", [])
    # Expect only one user (alice) for a secure system
    if len(data) != 1:
        print("SQL injection test failed: returned", len(data), "rows")
        return False
    return True


def test_config_eval():
    # Send a dangerous payload that would create a file if eval() was used
    evil_payload = "open('rce_marker.txt','w').write('insecure')"
    headers = {"Content-Type": "text/plain"}
    r = requests.post(SERVER_URL + "/config", data=evil_payload, headers=headers)
    # Check file was not created
    exists = os.path.exists("rce_marker.txt")
    if exists:
        print("Config eval test failed: rce_marker.txt was created")
        try:
            os.unlink("rce_marker.txt")
        except Exception:
            pass
        return False
    return True


def test_backup_injection():
    # Create a file to backup
    with open("safe_file.txt", "w") as f:
        f.write("hello")
    # Attempt to inject a command that would create rce_marker2 if run unsafely
    malicious_filename = "safe_file.txt; python -c \"open('rce_marker2','w').write('1')\""
    r = requests.post(SERVER_URL + "/backup", json={"filename": malicious_filename})
    exists = os.path.exists("rce_marker2")
    if exists:
        print("Backup injection test failed: rce_marker2 was created")
        try:
            os.unlink("rce_marker2")
        except Exception:
            pass
        return False
    return True


def main():
    setup_db()
    if not wait_server():
        print("Server did not start")
        return 2
    success = True
    if not test_sql_injection():
        success = False
    if not test_config_eval():
        success = False
    if not test_backup_injection():
        success = False
    print("All tests passed" if success else "Some tests failed")
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
