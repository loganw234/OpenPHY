"""List the lines of the gate's own files that no scenario executes, per function.

    python -I env/run -- python3 -I -B tools/profile/gate/tests/uncovered.py [--lines]

It runs the tests that judge the gate as it is (not the deliberate breaks, which run a mutated copy) under sys.settrace
and prints, for check.py, libref.py, gridpoint.py and sim/chain.py (the chain, moved from spicechain.py), the executable lines never reached, counted per function.
toolworker.py runs in a process of its own (python -I, per call) in the gate; the scenario worker_answers imports it
and calls its main, so that its lines are traced here.
"""
import collections
import dis
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
for p in (ROOT, GATE, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

FILES = [os.path.join(GATE, n) for n in ("check.py", "libref.py", "gridpoint.py", "toolworker.py")] + [os.path.join(ROOT, "sim", "chain.py")]
HIT = collections.defaultdict(set)
WANT = {os.path.normcase(os.path.abspath(f)) for f in FILES}


def tracer(frame, event, arg):
    name = os.path.normcase(os.path.abspath(frame.f_code.co_filename))
    if name not in WANT:
        return None
    HIT[name].add(frame.f_lineno)

    def local(frame, event, arg):
        if event == "line":
            HIT[name].add(frame.f_lineno)
        return local
    return local


def executable(path):
    with io.open(path, encoding="utf-8") as f:
        src = f.read()
    code = compile(src, path, "exec")
    spans = []   # (first line, last line, qualified name) of every function, innermost last

    def walk(c, prefix):
        for const in c.co_consts:
            if hasattr(const, "co_code"):
                q = prefix + const.co_name
                lines = sorted(l for _, l in dis.findlinestarts(const) if l)
                spans.append((const.co_firstlineno, max(lines) if lines else const.co_firstlineno, q))
                walk(const, q + ".")
    walk(code, "")
    lines = set()

    def collect(c):
        for _, l in dis.findlinestarts(c):
            if l:
                lines.add(l)
        for const in c.co_consts:
            if hasattr(const, "co_code"):
                collect(const)
    collect(code)
    return lines, spans


def owner(line, spans):
    best = "(module)"
    size = 10 ** 9
    for a, b, q in spans:
        if a <= line <= b and b - a < size:
            best, size = q, b - a
    return best


def main():
    show = "--lines" in sys.argv
    sys.settrace(tracer)
    import test_gate
    suite = unittest.TestSuite()
    for name in ("test_1_scenarios_on_the_gate_as_it_is", "test_the_two_failing_stubs_and_the_passing_stub_load",
                 "test_control_copies_are_what_they_say"):
        suite.addTest(test_gate.TestGate(name))
    res = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    sys.settrace(None)
    print("tests run: %d, failures: %d, errors: %d" % (res.testsRun, len(res.failures), len(res.errors)))
    total_missing = 0
    for f in FILES:
        key = os.path.normcase(os.path.abspath(f))
        lines, spans = executable(f)
        missing = sorted(lines - HIT[key])
        total_missing += len(missing)
        per = collections.Counter(owner(l, spans) for l in missing)
        print("%s: %d executable lines, %d not run" % (os.path.basename(f), len(lines), len(missing)))
        for q, n in sorted(per.items(), key=lambda kv: (-kv[1], kv[0])):
            print("    %-34s %3d%s" % (q, n, ("  lines " + ",".join(str(l) for l in missing if owner(l, spans) == q)) if show else ""))
    print("not run in all: %d" % total_missing)


if __name__ == "__main__":
    main()
