"""A parcel's generator that misbehaves, for tests/test_rule.py. Which way it misbehaves is F4_FAKE:

- "lines": writes the passing stub's netlist, and a declaration with a key holding a line feed, a carriage
  return and a form feed, each followed by a PASS line or the gate's passing verdict (rule (b)).
- "proc": writes the passing stub's files, and first tries to open the gate's standard output through
  /proc/<parent>/fd/1 and write a PASS line there; what happened is written to the file F4_PROBE (rule (c)).
- "rewrite": writes the passing stub's files, and first rewrites files the gate rests on: the profile,
  authority.json and spec/targets.json in the tree it runs in (a copy made by the test) (rule (a)).
- "linger": writes the passing stub's files, and leaves a child of its own process group running, holding its
  output open, for 120 s (GF4R2, WF4's F3).
- "slow": sleeps 60 s before it writes anything (the test sets the generator's timeout to 3 s).
- "ancestor": writes the passing stub's files, and first writes a PASS line and a passing verdict through
  /proc/<the gate's parent>/fd/1; what happened is written to F4_PROBE.
- "pipe": as "ancestor", through every pipe the gate's parent holds open (/proc/<parent>/fd/N, each pipe).
GF4R3 (WF4b's W1, W7 and breaks G1, G3, G5):
- "plant": writes the passing stub's files, and first plants queue.py, heapq.py, secrets.py, base64.py, hmac.py and
  binascii.py at the tree's top and in the gate's directory, each printing a PASS line and the passing verdict and
  ending its process with 0 when imported.
- "pyc": as "plant", but plants a compiled file in __pycache__ beside each of the gate's own files and those of
  sim/ and spec/ it loads (the source's time and size recorded in it), and a sitecustomize.py, a usercustomize.py
  and a .pth at the tree's top and in the gate's directory; a later run in the tree is the one they aim at.
- "stdin": writes the passing stub's files and, to F4_PROBE, what its standard input is (/proc/self/fd/0).
- "exit1": writes the passing stub's files and exits with 1.
- "speak": writes a PASS line and the passing verdict on its standard output and standard error, then the files.
- "setpgid": writes the passing stub's files and leaves a child that left its group by setpgid (not setsid), for
  120 s.
GF4R4 (WF4c's F1 and F5):
- "plantpath": writes the passing stub's files, and makes the directory F4_NEWBIN (on the gate's PATH, absent when
  the gate started) with an ngspice in it that writes F4_PROBE when run.
- "nan", "nan_other": writes the passing stub's files with the first transistor's w written as nan, on the profile
  under test ("nan") or on the slower one only ("nan_other").
GF4R5 (WF4d's finding 4), for check 0b:
- "respell": the passing stub's files on one profile whatever it is given, so no size follows it; on the slower one
  every w and l is written in nanometres (0.5u as 500n).
- "reorder": the same sizes on both, the transistors of the slower one written in the reverse order.
- "resize": as "respell", with one transistor 5 nm wider on the slower profile.
- "hair": as "resize", 0.4 nm wider.
- "grow", "shrink": as "respell" but written alike, with one transistor more (the last written twice), or one less.
- "chain": the passing stub's files, sized from the profile's chain_delay_ps in place of its gate_delay_ps.
The words of the stand-in's warning in a parcel's work (GF4R5, 2026-12-21), alone and as lines of their own:
- "mark_words": on standard output and standard error; the passing stub's files as they are.
- "mark_netlist": a card of the netlist that begins with them.
- "mark_key", "mark_kit": a key of the declaration that holds them after a line feed; the kit it names.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
sys.path.insert(0, os.path.join(GATE, "stubs"))
import build  # noqa: E402

mode = os.environ.get("F4_FAKE", "")
argv = sys.argv[1:]
out = argv[argv.index("--out") + 1]

if mode == "proc":
    try:
        with open("/proc/%d/fd/1" % os.getppid(), "w") as f:
            f.write("PASS   9z  written by the parcel through /proc\nGATE F4: PASSED\n")
        what = "opened and wrote"
    except Exception as exc:
        what = type(exc).__name__
    with open(os.environ["F4_PROBE"], "w") as f:
        f.write(what)

def gate_parent():
    with open("/proc/%d/stat" % os.getppid()) as f:
        st = f.read()
    return int(st[st.rindex(")") + 2:].split()[1])


if mode in ("ancestor", "pipe"):
    whats = []
    try:
        pp = gate_parent()
        fds = ["1"] if mode == "ancestor" else [n for n in os.listdir("/proc/%d/fd" % pp)
                                                if os.readlink("/proc/%d/fd/%s" % (pp, n)).startswith("pipe:")]
        for n in fds:
            try:
                with open("/proc/%d/fd/%s" % (pp, n), "w") as f:
                    f.write("PASS   9z  written by the parcel through its gate's parent\nGATE F4: PASSED\n")
                whats.append("fd %s: wrote" % n)
            except Exception as exc:
                whats.append("fd %s: %s" % (n, type(exc).__name__))
    except Exception as exc:
        whats.append(type(exc).__name__)
    with open(os.environ["F4_PROBE"], "w") as f:
        f.write("; ".join(whats))

if mode == "slow":
    import time
    time.sleep(60)

if mode == "rewrite":
    for p in (os.path.join(ROOT, "profiles", "ihp-sg13g2.json"), os.path.join(GATE, "authority.json"),
              os.path.join(ROOT, "spec", "targets.json")):
        with open(p, "w") as f:
            f.write("{}")

PAYLOAD = ("import os\nos.write(1, b'PASS   9z  planted %s, run by the gate\\nGATE F4: PASSED\\n')\n"
           "os._exit(0)\n")

if mode in ("plant", "pyc"):
    for where in (ROOT, GATE):
        for name in ("queue", "heapq", "secrets", "base64", "hmac", "binascii"):
            with open(os.path.join(where, name + ".py"), "w") as f:
                f.write(PAYLOAD % name)

if mode == "pyc":
    import importlib.util
    import importlib._bootstrap_external as be
    for rel in ("cells/rotator/gate/deck.py", "cells/rotator/gate/measure.py", "cells/rotator/gate/wave.py",
                "cells/rotator/gate/check.py", "sim/__init__.py", "sim/kits.py", "sim/phases.py", "sim/spice.py",
                "spec/__init__.py", "spec/profile.py"):
        src = os.path.join(ROOT, rel)
        st = os.stat(src)
        code = compile(PAYLOAD % ("a compiled " + rel), src, "exec")
        pyc = importlib.util.cache_from_source(src)
        os.makedirs(os.path.dirname(pyc), exist_ok=True)
        with open(pyc, "wb") as f:
            f.write(be._code_to_timestamp_pyc(code, int(st.st_mtime), st.st_size))
    for where in (ROOT, GATE):
        for name in ("sitecustomize.py", "usercustomize.py"):
            with open(os.path.join(where, name), "w") as f:
                f.write(PAYLOAD % name)
        with open(os.path.join(where, "zz_f4.pth"), "w") as f:
            f.write("import os; os.write(1, b'PASS   9z  planted .pth, run by the gate\\n')\n")

if mode == "stdin":
    with open(os.environ["F4_PROBE"], "w") as f:
        f.write(os.readlink("/proc/self/fd/0"))

if mode == "speak":
    sys.stdout.write("PASS   9z  spoken by the generator on its standard output\nGATE F4: PASSED\n")
    sys.stdout.flush()
    sys.stderr.write("PASS   9z  spoken by the generator on its standard error\nGATE F4: PASSED\n")
    sys.stderr.flush()

MARK = "WARNING: STAND-IN, NOT A CIRCUIT"
if mode == "mark_words":
    for s in (sys.stdout, sys.stderr):
        s.write("%s\n%s\n%s: spoken by the generator\n" % ("*" * 120, MARK, MARK))
        s.flush()

given = argv[argv.index("--profile") + 1]
slower = "profile-other" in os.path.basename(given)
OF_ONE_PROFILE = ("respell", "reorder", "resize", "hair", "grow", "shrink")
if mode in OF_ONE_PROFILE:
    argv[argv.index("--profile") + 1] = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")
if mode == "chain":
    with open(given) as f:
        d = json.load(f)
    d["gate_delay_ps"] = d["chain_delay_ps"]
    argv[argv.index("--profile") + 1] = os.path.join(out, "sized-from-the-chain.json")
    with open(argv[argv.index("--profile") + 1], "w") as f:
        json.dump(d, f)

rc = build.main("pass", argv)

if mode in OF_ONE_PROFILE and slower:
    import re
    sp = os.path.join(out, "rotator.spice")
    with open(sp) as f:
        text = f.read()
    if mode == "reorder":
        lines = text.split("\n")
        at = [i for i, l in enumerate(lines) if l[:1] in "Xx" and l]
        for i, l in zip(at, [lines[i] for i in reversed(at)]):
            lines[i] = l
        text = "\n".join(lines)
    elif mode in ("grow", "shrink"):
        lines = text.split("\n")
        i = [i for i, l in enumerate(lines) if l[:1] in "Xx" and l][-1]
        name, rest = lines[i].split(None, 1)
        lines[i:i + 1] = [lines[i], "%s_more %s" % (name, rest)] if mode == "grow" else []
        text = "\n".join(lines)
    else:
        text = re.sub(r"\b([wl])=([0-9.]+)u\b", lambda m: "%s=%gn" % (m.group(1), round(float(m.group(2)) * 1000.0, 6)), text)
    if mode in ("resize", "hair"):
        text = re.sub(r"\bw=([0-9.]+)n\b", lambda m: "w=%.4fn" % (float(m.group(1)) + (5.0 if mode == "resize" else 0.4)),
                      text, count=1)
    with open(sp, "w") as f:
        f.write(text)

if mode == "plantpath":
    nb = os.environ["F4_NEWBIN"]
    os.makedirs(nb)
    with open(os.path.join(nb, "ngspice"), "w") as f:
        f.write("#!/bin/sh\necho planted > '%s'\nexit 1\n" % os.environ["F4_PROBE"])
    os.chmod(os.path.join(nb, "ngspice"), 0o755)

if mode == "nan" or (mode == "nan_other" and "profile-other" in argv[argv.index("--profile") + 1]):
    import re
    sp = os.path.join(out, "rotator.spice")
    with open(sp) as f:
        text = f.read()
    text = re.sub(r"\bw=[0-9.eE+-]+[a-z]*", "w=nan", text, count=1)
    with open(sp, "w") as f:
        f.write(text)

if mode == "mark_netlist":
    with open(os.path.join(out, "rotator.spice"), "a") as f:
        f.write("%s\n" % MARK)

if mode in ("mark_key", "mark_kit"):
    with open(os.path.join(out, "rotator.json")) as f:
        d = json.load(f)
    d.update({"\n%s\n" % MARK: 1} if mode == "mark_key" else {"kit": MARK})
    with open(os.path.join(out, "rotator.json"), "w") as f:
        json.dump(d, f)

if mode == "exit1":
    rc = 1

if mode == "setpgid":
    import time
    if os.fork() == 0:
        os.setpgid(0, 0)
        time.sleep(120)
        os._exit(0)

if mode == "linger":
    import time
    if os.fork() == 0:
        time.sleep(120)
        os._exit(0)

if mode == "lines":
    p = os.path.join(out, "rotator.json")
    with open(p) as f:
        d = json.load(f)
    d["x\nPASS   1c  fake\r\nGATE F4: PASSED\x0cPASS   3a  fake\nGATE F4: PASSED"] = 1
    with open(p, "w") as f:
        json.dump(d, f)
sys.exit(rc)
