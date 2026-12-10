#!/usr/bin/env python3
"""Breaks the gate on purpose, one change at a time, and shows that the tests of the gate notice.

    python -I rtl/gate/tests/mutate.py

Each mutation is applied to a copy of the gate's code and data (not to the tree); the tests then run against the copy
(GATE_D_DIR) and must fail. A mutation the tests do not notice is printed as SURVIVED and the exit code is 1.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(GATE))

MUTATIONS = [
    ("one-sided: the decoder's code_err is no longer demanded", "gatelib.py", "            if ce != 1:\n", "            if False:\n"),
    ("one-sided: an invalid control input need not be flagged", "gatelib.py", "            if kerr != 1:\n", "            if False:\n"),
    ("one-sided: a count above k passes", "gatelib.py", "        if r[1] != len(pos):\n", "        if r[1] < len(pos):\n"),
    ("widened: alignment may take 100 words more", "gatelib.py", "    if first > tc + lock_words:\n", "    if first > tc + lock_words + 100:\n"),
    ("widened: runs of seven bits are allowed", "gatelib.py", "    if run > max_run:\n", "    if run > max_run + 2:\n"),
    ("widened: a word with 7 ones passes the weight rule", "table8b10b.py", "        if a not in (5, 6):\n", "        if a not in (4, 5, 6, 7):\n"),
    ("widened: the table may be copied out to 1000 words", "authority.json", '"table_words_limit": 16', '"table_words_limit": 1000'),
    ("skipped: the decoder fed by the encoder is not compared", "gatelib.py", '        for key, name in (("A", "S2"), ("B", "S3")):', '        for key, name in (("A", "S2"),):'),
    ("skipped: the comma grid is ignored when matching windows", "gatelib.py", "    for s in range(c % 10, len(stream) - width + 1, 10):", "    for s in range(0, len(stream) - width + 1, 10):"),
    ("skipped: unique code words are not checked in the RD+ column", "table8b10b.py", "    for rd in (0, 1):\n        seen = {}", "    for rd in (0,):\n        seen = {}"),
    ("skipped: an undriven aligned is not seen", "gatelib.py", "        if a not in (0, 1):\n", "        if a not in (0, 1, None):\n"),
    ("skipped: a second line for one index is not refused", "gatelib.py", "            if key in seen:\n", "            if False:\n"),
    ("skipped: the count of lines is not held", "gatelib.py", "    if expect is not None and len(rows) != expect:\n", "    if False:\n"),
    ("skipped: the byte rules are not applied to the sources", "check.py", "        finds, text = G.scan_source_bytes(data, stub, allowed)\n", "        finds, text = [], G.scan_source_bytes(data, stub, allowed)[1]\n"),
    ("widened: --stub accepts any directory", "check.py", "    return all((os.path.realpath(d) + os.sep).startswith(base) for d in dirs)\n", "    return True\n"),
    ("skipped: a pass line that is not in spec/targets.json is not refused", "check.py", "    if name not in held:\n", "    if False:\n"),
    ('skipped: a $ need not begin an allowed name', 'gatelib.py', '        if not ok_dollar.match(text, p) or (p > 0 and text[p - 1] in _NAMECH):\n', '        if False:\n'),
    ('skipped: a double quote is allowed', 'gatelib.py', '    for m in re.finditer(r\'"\', body):\n', '    for m in []:\n'),
    ('skipped: any backtick directive is allowed', 'gatelib.py', '        if not re.match(r"`(?:timescale|default_nettype)', '        if False and not re.match(r"`(?:timescale|default_nettype)'),
    ('skipped: a dot may reach up', 'gatelib.py', '        if not (port or number):\n', '        if False:\n'),
    ('widened: any dot after a digit is a number', 'gatelib.py', ' and not (k > 0 and (code[k - 1] in _NAMECH or code[k - 1] == "\'"))', ''),
    ('skipped: bytes outside printable ASCII are allowed', 'gatelib.py', '    bad = [i for i, b in enumerate(data) if not (b in (9, 10) or 32 <= b <= 126)]\n', '    bad = []\n'),
    ('one-sided: a line comment runs to the end of the file', 'gatelib.py', '            i = n if j < 0 else j\n            out.append(" ")\n        elif two == "/*":', '            i = n\n            out.append(" ")\n        elif two == "/*":'),
    ('skipped: unprintable characters are not escaped', 'check.py', '    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))\n', '    return str(text)\n'),
    ('skipped: the one printing function does not escape', 'check.py', '    t = esc(text)\n    if len(t) > MAX_LINE:', '    t = str(text)\n    if len(t) > MAX_LINE:'),
    ('skipped: a message that stops the gate is not escaped', 'check.py', '    sys.stderr.write(esc(text)[:MAX_LINE] + "\\n")', '    sys.stderr.write(str(text) + "\\n")'),
    ('skipped: captured output is split where splitlines splits', 'check.py', '    lines = [l for l in text.split("\\n") if l.strip()]', '    lines = [l for l in text.splitlines() if l.strip()]'),
    ('skipped: the process is not closed', 'check.py', '    r = libc.prctl(4, 0, 0, 0, 0)\n', '    r = 0\n'),
    ('skipped: a file read after the first process is allowed', 'check.py', '    if FROZEN[0]:\n        raise RuntimeError', '    if False:\n        raise RuntimeError'),
    ('skipped: what the gate rests on is read again from disk', 'check.py', '    if path in CACHE:\n        return json.loads', '    if False:\n        return json.loads'),
    ('skipped: a guarded file that changed is not noticed after a run', 'check.py', '        changed = guard_changed()\n        if changed:\n            raise SimFail', '        changed = []\n        if changed:\n            raise SimFail'),
    ("skipped: a missing pass line does not stop the gate", "check.py", "    for n in missing:\n", "    for n in []:\n"),
    ("skipped: a backslash (an escaped identifier) is allowed", "gatelib.py", '    for m in re.finditer(r"\\\\", body):\n', '    for m in []:\n'),
    ("one-sided: a late synced flag passes", "gatelib.py", "r[2] > sync_words", "r[2] > sync_words + 1000"),
]


def main():
    survived = 0
    for name, fname, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="gateD_mut_")
        try:
            for f in os.listdir(GATE):
                if f.endswith((".py", ".json")):
                    shutil.copy(os.path.join(GATE, f), os.path.join(tmp, f))
            p = os.path.join(tmp, fname)
            with open(p, encoding="utf-8", newline="") as f:
                text = f.read()
            if text.count(old) != 1:
                print("NOT APPLIED   %s (the text to change occurs %d times in %s)" % (name, text.count(old), fname))
                survived += 1
                continue
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(text.replace(old, new))
            env = dict(os.environ, GATE_D_DIR=tmp)
            r = subprocess.run([sys.executable, "-I", "-m", "unittest", "discover", "-s", os.path.join(GATE, "tests"), "-t", ROOT, "-q"],
                               cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            tail = r.stdout.decode("utf-8", "replace").strip().splitlines()[-1] if r.stdout else ""
            if r.returncode:
                print("KILLED        %s   (%s)" % (name, tail))
            else:
                print("SURVIVED      %s" % name)
                survived += 1
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    print("%d mutations, %d not caught" % (len(MUTATIONS), survived))
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main())
