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
    ("widened: any system task is allowed in a source", "check.py", "            if m not in allowed:\n", "            if False:\n"),
    ("widened: --stub accepts any directory", "check.py", "    return all((os.path.realpath(d) + os.sep).startswith(base) for d in dirs)\n", "    return True\n"),
    ("skipped: spec/targets.json is not read first for a pass line", "check.py", "    if name in held:\n", "    if False:\n"),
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
