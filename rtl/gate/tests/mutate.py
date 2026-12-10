#!/usr/bin/env python3
"""Breaks the gate on purpose, one change at a time, and shows which test of the gate notices each.

    python -I -B rtl/gate/tests/mutate.py [--jobs 2]          (in the tool image: python -I env/run -- python3 -I -B ...)

For each break the gate is copied, with everything its tests read (rtl/gate whole: code, data, stubs, controls,
testbenches, vectors, tests; spec/; third_party/MANIFEST.json and third_party/8b10b/), into a tree of its own, and the
copy's own tests run there (tests/outcomes.py), so the copy is complete and nothing of this tree is read.

First the unchanged copy: every test must pass on it, or the run stops with BASELINE NOT CLEAN and the tests that did not
pass (exit 2). Then each break: it is caught only when a test (or a subTest) that passed on the unchanged copy does not
pass on the broken one, and the line names those tests. A break whose text does not occur exactly once is NOT APPLIED and
counts as not caught. The last line is `N of M breaks caught`; the exit code is 0 only when N is M.
"""
import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(GATE))
COPIED = [("rtl/gate", True), ("spec", True), ("third_party/MANIFEST.json", False), ("third_party/8b10b", True)]

# (name, file under rtl/gate, text that must occur once, its replacement). The tests are not broken, only the gate.
MUTATIONS = [
    ("one-sided: the decoder's code_err is no longer demanded", "gatelib.py", "            if (ce, de) != (1, 0):\n", "            if False:\n"),
    ("one-sided: a word in neither column may raise both flags (WD finding 8)", "gatelib.py", "            if (ce, de) != (1, 0):\n", "            if ce != 1:\n"),
    ("one-sided: an invalid control input need not be flagged", "gatelib.py", "            if kerr != 1:\n", "            if False:\n"),
    ("one-sided: a count above k passes (WD finding 1)", "gatelib.py", "        if r[1] != len(pos):\n", "        if r[1] < len(pos):\n"),
    ("one-sided: a count below k passes", "gatelib.py", "        if r[1] != len(pos):\n", "        if r[1] > len(pos):\n"),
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
    ("skipped: a $ need not begin an allowed name", "gatelib.py", "        if not ok_dollar.match(text, p) or (p > 0 and text[p - 1] in _NAMECH):\n", "        if False:\n"),
    ("skipped: a double quote is allowed", "gatelib.py", "    for m in re.finditer(r'\"', body):\n", "    for m in []:\n"),
    ("skipped: any backtick directive is allowed", "gatelib.py", '        if not re.match(r"`(?:timescale|default_nettype)', '        if False and not re.match(r"`(?:timescale|default_nettype)'),
    ("skipped: a dot may reach up", "gatelib.py", "        if not (port or number):\n", "        if False:\n"),
    ("widened: any dot after a digit is a number", "gatelib.py", " and not (k > 0 and (code[k - 1] in _NAMECH or code[k - 1] == \"'\"))", ""),
    ("skipped: bytes outside printable ASCII are allowed", "gatelib.py", "    bad = [i for i, b in enumerate(data) if not (b in (9, 10) or 32 <= b <= 126)]\n", "    bad = []\n"),
    ("one-sided: a line comment runs to the end of the file", "gatelib.py", '            i = n if j < 0 else j\n            out.append(" ")\n        elif two == "/*":', '            i = n\n            out.append(" ")\n        elif two == "/*":'),
    ("skipped: unprintable characters are not escaped", "check.py", '    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))\n', "    return str(text)\n"),
    ("skipped: the one printing function does not escape", "check.py", "    t = esc(text)\n    if len(t) > MAX_LINE:", "    t = str(text)\n    if len(t) > MAX_LINE:"),
    ("skipped: a message that stops the gate is not escaped", "check.py", '    sys.stderr.write(esc(text)[:MAX_LINE] + "\\n")', '    sys.stderr.write(str(text) + "\\n")'),
    ("skipped: captured output is split where splitlines splits", "check.py", '    lines = [l for l in text.split("\\n") if l.strip()]', "    lines = [l for l in text.splitlines() if l.strip()]"),
    ("skipped: the process is not closed (Linux only)", "check.py", "    r = libc.prctl(4, 0, 0, 0, 0)\n", "    r = 0\n"),
    ("skipped: a file read after the first process is allowed", "check.py", "    if FROZEN[0]:\n        raise RuntimeError", "    if False:\n        raise RuntimeError"),
    ("skipped: what the gate rests on is read again from disk", "check.py", "    if path in CACHE:\n        return json.loads", "    if False:\n        return json.loads"),
    ("skipped: a guarded file that changed is not noticed after a run", "check.py", "        changed = guard_changed()\n        if changed:\n            raise SimFail", "        changed = []\n        if changed:\n            raise SimFail"),
    ("skipped: a missing pass line does not stop the gate", "check.py", "    for n in missing:\n", "    for n in []:\n"),
    ("skipped: a backslash (an escaped identifier) is allowed", "gatelib.py", '    for m in re.finditer(r"\\\\", body):\n', "    for m in []:\n"),
    ("one-sided: a late synced flag passes", "gatelib.py", "r[2] > sync_words:", "r[2] > sync_words + 1000:"),
    # the verifier's breaks (WD-report.md, finding 3: WD1 to WD15 of its wd_mutate.py) and its findings 2 and 4
    ("WD1: aligned before the comma has arrived is allowed", "gatelib.py", "    if first < tc:\n", "    if False:\n"),
    ("WD2: D3 holds only disp_err", "gatelib.py", "if (data, k, ce, de) != (eb, ek, 0, 1):", "if de != 1:"),
    ("WD3: S1 ignores k_err", "gatelib.py", "if got != line[t] or kerr != 0:", "if got != line[t]:"),
    ("WD4: T7 compares only the RD- column", "table8b10b.py", "        for rd in (0, 1):\n            want = construct", "        for rd in (0,):\n            want = construct"),
    ("WD5: L2 ignores Yosys's latch message", "check.py", "latch = re.findall(", "latch = [] and re.findall("),
    ("WD6: S4's running-sum line widened by one", "gatelib.py", "    if peak > max_sum:\n", "    if peak > max_sum + 1:\n"),
    ("WD7: S4 allows a disparity of 3 after a word", "gatelib.py", "v not in (-1, 1)", "v not in (-3, -1, 1, 3)"),
    ("WD8 (as the scan is now): N1 counts only literals of 10 bits", "check.py", '            if m.group("size"):\n                v &=', '            if not m.group("size") or int(m.group("size")) != 10:\n                continue\n            if m.group("size"):\n                v &='),
    ("WD9: E2 lets a valid symbol be flagged", "gatelib.py", "            if kerr != 0:\n", "            if False:\n"),
    ("WD10: T9 one-sided on the run line", "check.py", "if max_run != run_line:", "if max_run > run_line:"),
    ("WD10b: T9 one-sided on the sum line", "check.py", "if max_sum != sum_line:", "if max_sum < sum_line:"),
    ("WD11: a boolean pass line is accepted", "check.py", "isinstance(held[n], bool) or ", ""),
    ("WD12: a line with extra fields is accepted", "gatelib.py", "if len(tok) != ncols:", "if len(tok) < ncols:"),
    ("WD13: aligned may fall after lock", "gatelib.py", "    drop = [t for t in range(first, n) if samples[t][0] != 1]", "    drop = []"),
    ("WD14: the PRBS words' bit order reversed", "gatelib.py", "v |= bits[t * width + j] << j", "v |= bits[t * width + j] << (width - 1 - j)"),
    ("WD15 and finding 2: L2 ignores a Yosys exit of 1", "check.py", "        elif r.returncode:\n", "        elif r.returncode > 1:\n"),
    ("finding 4: the sync line judged one word late", "gatelib.py", "r[2] > sync_words:", "r[2] > sync_words + 1:"),
    # this round's own mends
    ("finding 10: the table (and so L) is loaded only for some groups", "check.py", "    table = table_checks(auth, targets, args.table, rel_table)", '    table = table_checks(auth, targets, args.table, rel_table) if "T" in only or any(g in only for g in "NESADPR") else None'),
    ("finding 11: modules found only at the start of a line", "check.py", 'MODULE_DECL = re.compile(r"(?<![\\w$])(?:macro)?module\\s+([A-Za-z_][\\w$]*)")', 'MODULE_DECL = re.compile(r"^\\s*(?:macro)?module\\s+([A-Za-z_][\\w$]*)", re.M)'),
    ("finding 11: macromodule not read", "check.py", "(?:macro)?module", "module"),
    ("finding 12: codes and disparities not checked as pass lines", "check.py", 'PASS_LINES = ("codes", "disparities", ', "PASS_LINES = ("),
    ("finding 12: T8 reads codes outside pass_line", "check.py", 'codes, n1 = pass_line(targets, "codes")', 'codes, n1 = targets["pass_lines"]["D"]["codes"], ""'),
    ("finding 6: N1 ignores plain decimal literals", "check.py", '        else:\n            v = int(m.group("dec").replace("_", ""))\n', "        else:\n            continue\n"),
    ("finding 6: N1 ignores unsized literals", "check.py", '            if m.group("size"):\n                v &=', '            if not m.group("size"):\n                continue\n            if m.group("size"):\n                v &='),
    ("finding 6: N1 ignores real literals", "check.py", "            v = int(r + 0.5) if r < 2 ** 63 else None\n", "            v = None\n"),
    ("finding 6: N1 does not cut a literal to its size", "check.py", '                v &= (1 << int(m.group("size").replace("_", ""))) - 1\n', "                pass\n"),
    ("finding 6: N1 does not read white space between a base and its digits", "check.py", r"(?P<base>[bBoOdDhH])\s*(?P<digits>", "(?P<base>[bBoOdDhH])(?P<digits>"),
    ("finding 7: a testbench defines a task", "tb/tb_comb.v", "    integer i;\n", "    integer i;\n    task t; begin end endtask\n"),
]


def copy_tree(dst):
    for rel, is_dir in COPIED:
        src = os.path.join(ROOT, rel)
        out = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if is_dir:
            shutil.copytree(src, out, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy(src, out)


def outcomes(root):
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(root, "rtl", "gate", "tests", "outcomes.py")],
                       cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    text = r.stdout.decode("utf-8", "replace")
    last = [l for l in text.splitlines() if l.startswith("OUTCOMES ")]
    if not last:
        return None, text
    return json.loads(last[-1][len("OUTCOMES "):]), text


def run_one(m, base_pass):
    name, fname, old, new = m
    tmp = tempfile.mkdtemp(prefix="gateD_mut_")
    try:
        copy_tree(tmp)
        p = os.path.join(tmp, "rtl", "gate", fname)
        with open(p, encoding="utf-8", newline="") as f:
            text = f.read()
        if fname.startswith("tests"):
            return "NOT APPLIED   %s (a break of the tests themselves is not a break of the gate): not caught" % name, False
        if text.count(old) != 1:
            return "NOT APPLIED   %s (the text to change occurs %d times in %s): not caught" % (name, text.count(old), fname), False
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(text.replace(old, new))
        got, raw = outcomes(tmp)
        if got is None:
            return "CAUGHT        %s   (the tests did not run to the end: %s)" % (name, raw.strip().splitlines()[-1][:120] if raw.strip() else "no output"), True
        lost = sorted(t for t in base_pass if got.get(t) != "pass")
        if lost:
            short = [t.replace("rtl.gate.tests.test_gate.", "") for t in lost]
            return "CAUGHT        %s   (by %d: %s%s)" % (name, len(short), "; ".join(short[:3]), " ..." if len(short) > 3 else ""), True
        return "NOT CAUGHT    %s   (every test that passed on the unchanged copy passes)" % name, False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv):
    ap = argparse.ArgumentParser(description="Deliberate breaks of gate D, each run against the gate's tests.")
    ap.add_argument("--jobs", type=int, default=2, help="breaks run at once (default 2)")
    args = ap.parse_args(argv)
    tmp = tempfile.mkdtemp(prefix="gateD_base_")
    try:
        copy_tree(tmp)
        base, raw = outcomes(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if base is None:
        print("BASELINE NOT CLEAN: the tests did not run to the end on the unchanged copy")
        print(raw[-2000:])
        return 2
    bad = sorted(t for t, v in base.items() if v in ("fail", "error"))
    skipped = sorted(t for t, v in base.items() if v == "skip")
    base_pass = sorted(t for t, v in base.items() if v == "pass")
    if bad:
        print("BASELINE NOT CLEAN: %d tests do not pass on the unchanged copy: %s" % (len(bad), "; ".join(bad[:10])))
        return 2
    print("baseline: %d tests and subtests pass on the unchanged copy, 0 fail, %d skipped%s" % (
        len(base_pass), len(skipped), (" (" + "; ".join(skipped) + ")") if skipped else ""))
    sys.stdout.flush()
    caught = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        for line, ok in ex.map(lambda m: run_one(m, base_pass), MUTATIONS):
            print(line)
            sys.stdout.flush()
            caught += ok
    print("%d of %d breaks caught" % (caught, len(MUTATIONS)))
    return 0 if caught == len(MUTATIONS) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
