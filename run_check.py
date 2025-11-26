#!/usr/bin/env python3
import re
import sys

FILE = 'inputs.py'
FAIL = False

print(f'Running security checks on {FILE}')
with open(FILE, 'r', encoding='utf-8') as f:
    s = f.read()

import re as _re
eval_pattern = _re.compile(r"(?<![A-Za-z0-9_])eval\(")
if eval_pattern.search(s):
    print('eval() usage found')
    FAIL = True
if re.search(r'sk_live_[A-Za-z0-9]+', s):
    print('Hardcoded third-party API key found')
    FAIL = True
if re.search(r"DB_PASSWORD\s*=\s*\"", s):
    print('Hardcoded DB_PASSWORD found')
    FAIL = True
if re.search(r"JWT_SECRET\s*=\s*\"", s):
    print('Hardcoded JWT_SECRET found')
    FAIL = True
if 'os.system(' in s:
    print('os.system() usage found')
    FAIL = True
if 'debug=True' in s:
    print('Flask debug=True found')
    FAIL = True
if "WHERE name = '" in s:
    print("Direct SQL string concatenation detected (possible SQL injection)")
    FAIL = True
for m in re.finditer(r"requests.get\((.+?)\)", s, flags=re.S):
    call = m.group(0)
    if 'timeout=' not in call:
        print('requests.get() usage without timeout detected')
        FAIL = True
        break

if FAIL:
    print('Security checks failed')
    sys.exit(2)
else:
    print('All checks passed')
    sys.exit(0)
