"""
Security regression tests for input.py.
These tests fail against the original vulnerable code and pass against the patched code.
"""
from pathlib import Path
import sys
import traceback


def run_tests():
    results = []

    def record(name, func):
        try:
            func()
            results.append((name, True, ""))
            print(f"[PASS] {name}")
        except Exception as exc:
            tb = traceback.format_exc()
            results.append((name, False, f"{exc}\n{tb}"))
            print(f"[FAIL] {name}: {exc}")

    # Tests
    record("no_eval", assert_no_eval)
    record("no_hardcoded_secrets", assert_no_hardcoded_secrets)
    record("sql_parameterized", assert_sql_parameterized)
    record("no_os_system_in_backup", assert_no_os_system_in_backup)
    record("ssrf_protection", assert_ssrf_protection)
    record("debug_disabled_literal", assert_debug_disabled_literal)

    failed = [r for r in results if not r[1]]
    if failed:
        print("\nFAILED TESTS:")
        for name, _, msg in failed:
            print(f"- {name}: {msg}")
        return 1
    print("\nAll tests passed.")
    return 0


def assert_no_eval():
    import re
    content = Path("input.py").read_text()
    # Flag bare eval( but allow ast.literal_eval
    if re.search(r"(?<!literal_)eval\(", content):
        raise AssertionError("Found unsafe eval() usage")


def assert_no_hardcoded_secrets():
    content = Path("input.py").read_text()
    forbidden_tokens = [
        "sk_live_",
        "password123",
        "my_jwt_secret_key",
    ]
    for token in forbidden_tokens:
        if token in content:
            raise AssertionError(f"Hardcoded secret token '{token}' found")


def assert_sql_parameterized():
    import importlib
    import input as target

    class FakeCursor:
        def __init__(self):
            self.last_query = None
            self.last_params = None

        def execute(self, q, params=None):
            self.last_query = q
            self.last_params = params
            return []

        def fetchall(self):
            return []

    class FakeConn:
        def __init__(self):
            self.cursor_obj = FakeCursor()

        def cursor(self):
            return self.cursor_obj

        def close(self):
            pass

    last = {}

    def fake_connect(path):
        conn = FakeConn()
        last["conn"] = conn
        return conn

    orig_connect = target.sqlite3.connect
    try:
        target.sqlite3.connect = fake_connect
        username = "'; DROP TABLE users; --"
        target.get_user_by_name(username)
        cursor = last["conn"].cursor_obj
        if cursor.last_params is None:
            raise AssertionError("Query not parameterized (params is None)")
        if username in (cursor.last_query or ""):
            raise AssertionError("User input interpolated directly into query string")
    finally:
        target.sqlite3.connect = orig_connect


def assert_no_os_system_in_backup():
    import input as target
    import os as _os

    calls = {"count": 0}

    def fake_system(cmd):
        calls["count"] += 1
        return 0

    orig_system = _os.system
    _os.system = fake_system
    try:
        try:
            target.run_backup(__file__)
        except Exception:
            # Even if backup fails due to path, os.system should not be invoked
            pass
    finally:
        _os.system = orig_system

    if calls["count"]:
        raise AssertionError("run_backup uses os.system")


def assert_ssrf_protection():
    import input as target
    import types

    class DummyResp:
        text = "ok"

        def raise_for_status(self):
            return None

    called = {"url": None}

    # Patch requests.get used by input.py
    import requests as _req

    orig_get = _req.get

    def fake_get(url, timeout=None):
        called["url"] = url
        return DummyResp()

    _req.get = fake_get

    # Patch socket.getaddrinfo to avoid external DNS
    orig_getaddrinfo = target.socket.getaddrinfo

    def fake_getaddrinfo(host, port):
        if host == "127.0.0.1":
            return [(None, None, None, None, ("127.0.0.1", port))]
        if host == "example.com":
            return [(None, None, None, None, ("93.184.216.34", port))]
        return orig_getaddrinfo(host, port)

    target.socket.getaddrinfo = fake_getaddrinfo

    try:
        # Private/loopback should be blocked
        try:
            target.fetch_remote_resource("http://127.0.0.1")
        except Exception:
            pass
        else:
            raise AssertionError("fetch_remote_resource allowed private/loopback URL")

        # Public should be allowed
        target.fetch_remote_resource("http://example.com")
        if called["url"] != "http://example.com":
            raise AssertionError("requests.get was not called with expected URL")
    finally:
        _req.get = orig_get
        target.socket.getaddrinfo = orig_getaddrinfo


def assert_debug_disabled_literal():
    content = Path("input.py").read_text().replace(" ", "")
    if "debug=True" in content:
        raise AssertionError("Debug mode enabled explicitly")


if __name__ == "__main__":
    sys.exit(run_tests())
