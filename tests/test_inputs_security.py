import ast
import re


def read_file():
    with open("inputs.py", "r", encoding="utf-8") as f:
        return f.read()


def test_no_hardcoded_secrets():
    s = read_file()
    assert not re.search(r"sk_live_[A-Za-z0-9]+", s), "Hardcoded third-party API key found"
    assert not re.search(r"DB_PASSWORD\s*=\s*\"", s), "Hardcoded DB_PASSWORD found"
    assert not re.search(r"JWT_SECRET\s*=\s*\"", s), "Hardcoded JWT_SECRET found"


def test_no_eval_usage():
    s = read_file()
    # Detect literal 'eval(' but ignore 'literal_eval(' from ast
    import re
    assert not re.search(r'(?<![A-Za-z0-9_])eval\(', s), "eval() usage found"


def test_no_os_system_usage():
    s = read_file()
    assert "os.system(" not in s, "os.system() usage found"


def test_no_debug_true():
    s = read_file()
    assert "debug=True" not in s, "Flask debug=True found"


def test_sql_parameterization():
    s = read_file()
    # Disallow "WHERE name = '..." concatenation pattern used in SQL injection
    assert "WHERE name = '" not in s, "Direct SQL string concatenation detected"


def test_requests_timeout_usage():
    s = read_file()
    # Ensure requests.get() calls include timeout parameter
    for m in re.finditer(r"requests.get\((.+?)\)", s, flags=re.S):
        call = m.group(0)
        assert "timeout=" in call, f"requests.get missing timeout in call: {call}"


def test_require_api_key_present():
    s = read_file()
    assert "require_api_key" in s, "API key requirement decorator missing"
    # check decorators applied to routes
    assert "@require_api_key" in s, "Routes are missing API key decorator"
