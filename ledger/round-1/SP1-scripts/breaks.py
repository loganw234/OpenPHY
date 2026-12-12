"""SP1's breaks (run INSIDE the container only, from the tree's root): each break changes one condition of env/run,
env/inside.py or sim/spice.py in a copy of the tree under /tmp, runs the tests that hold it, and records how each
of those tests ended (ok, FAIL = its own assertion, ERROR = an error). The unbroken copy is run first.

    python3 -I -B sp1probe/breaks.py OUT
"""
import os
import re
import shutil
import subprocess
import sys
import time

OUT = sys.argv[1]
SRC = os.getcwd()
COPY = "/tmp/sp1breaks/tree"
ENV_T = ["tests.test_env.PinnedPath", "tests.test_env.OneCall.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends"]
INS_T = ["tests.test_env.InsideCheck", "tests.test_env.InsideCanWrite", "tests.test_env.PinnedPath.test_in_the_image_the_path_is_the_pinned_one_and_every_entry_passes_the_check"]
SIM_T = ["tests.test_sim.Simulator", "tests.test_sim.CanWrite"]

BREAKS = [
    ("E1 the container runs TIED without the pinned PATH", "env/run", '"-lc", script, "env-run"', '"-lc", TIED, "env-run"', ENV_T),
    ("E2 an entry need not be absolute", "env/run", 'not d.startswith("/") or ', '', ENV_T),
    ("E3 any character allowed in an entry", "env/run", ' or any(ch not in PATH_SAFE for ch in d)', '', ENV_T),
    ("E4 '..' allowed in an entry", "env/run", '\n                or ".." in d.split("/")):', '):', ENV_T),
    ("E5 an empty list allowed", "env/run", 'if not isinstance(path, list) or not path:', 'if not isinstance(path, list):', ENV_T),
    ("E6 an entry need not be a string", "env/run", 'not isinstance(d, str) or ', '', ENV_T),
    ("E8 a string or tuple taken for the list", "env/run", 'if not isinstance(path, list) or not path:', 'if not path:', ENV_T),
    ("E7 docker runs though no PATH is pinned", "env/run", '    if script is None:\n        print(', '    if False:\n        print(', ENV_T),
    ("I1 can_write without ownership", "env/inside.py", 'return os.access(path, os.W_OK) or os.stat(path).st_uid == os.geteuid()', 'return os.access(path, os.W_OK)', INS_T),
    ("I2 can_write without the access check", "env/inside.py", 'return os.access(path, os.W_OK) or os.stat(path).st_uid == os.geteuid()', 'return os.stat(path).st_uid == os.geteuid()', INS_T),
    ("I3 writer_of without the resolved path", "env/inside.py", 'for p in (os.path.abspath(path), os.path.realpath(path)):', 'for p in (os.path.abspath(path),):', INS_T),
    ("I4 writer_of without the directories above", "env/inside.py", '            if up == p:\n                break\n            p = up', '            break', INS_T),
    ("I5 a PATH entry that does not exist passes", "env/inside.py", '        elif not os.path.exists(d):\n            faults.append("PATH entry %s does not exist" % d)\n', '', INS_T),
    ("I6 a PATH entry that is not a directory passes", "env/inside.py", '        elif not os.path.isdir(d):\n            faults.append("PATH entry %s is not a directory" % d)\n', '', INS_T),
    ("I7 an empty or relative PATH entry passes", "env/inside.py", 'if not d or not os.path.isabs(d):', 'if False:', INS_T),
    ("I8 an empty PATH is not named", "env/inside.py", 'if not value:\n        return ["the PATH is empty"]', 'if False:\n        return ["the PATH is empty"]', INS_T),
    ("I9 a writable PATH entry passes", "env/inside.py", '            w = writer_of(d)\n            if w is not None:\n                faults.append', '            w = None\n            if w is not None:\n                faults.append', INS_T),
    ("I10 a writable tool passes", "env/inside.py", '            w = writer_of(f)\n            if w is not None:\n                return None, "is refused', '            w = None\n            if w is not None:\n                return None, "is refused', INS_T),
    ("I11 a non-runnable file of the tool's name is taken", "env/inside.py", 'if os.path.isfile(f) and os.access(f, os.X_OK):', 'if os.path.isfile(f):', INS_T),
    ("I12 the tool is started by name", "env/inside.py", '[path] + VERSION_COMMANDS[tool][1:]', 'VERSION_COMMANDS[tool]', INS_T),
    ("I13 the tools are looked at after a PATH fault", "env/inside.py", '    if faults:\n        print("ENVIRONMENT: NOT AS PINNED (%d): no tool was looked at" % (bad + len(faults)))\n        return 1\n', '', INS_T),
    ("S1 the simulator is started by name", "sim/spice.py", '[program, "-b", "deck.spice"]', '["ngspice", "-b", "deck.spice"]', SIM_T),
    ("S2 the entries ahead are not looked at", "sim/spice.py", '    for d in entries[:at]:', '    for d in entries[:0]:', SIM_T),
    ("S3 the simulator's file and directories are not looked at", "sim/spice.py", '    w = writer_of(real) or writer_of(os.path.join(entries[at], NAME))\n    if w is not None:', '    w = None\n    if w is not None:', SIM_T),
    ("S4 only the resolved file is looked at, not the path it was found by", "sim/spice.py", 'writer_of(real) or writer_of(os.path.join(entries[at], NAME))', 'writer_of(real)', SIM_T),
    ("S5 an entry ahead that is not absolute passes", "sim/spice.py", 'if not d or not os.path.isabs(d):\n        return "%r is not absolute" % d', 'if False:\n        return "%r is not absolute" % d', SIM_T),
    ("S6 an entry ahead that is not a directory or not there passes", "sim/spice.py", '    if not os.path.isdir(d):\n        return "%s %s"', '    if False:\n        return "%s %s"', SIM_T),
    ("S7 an entry ahead that is writable passes", "sim/spice.py", '    w = writer_of(d)\n    if w is not None:\n        return "%s can be written', '    w = None\n    if w is not None:\n        return "%s can be written', SIM_T),
    ("S8 LD_PRELOAD passes", "sim/spice.py", 'if environ.get("LD_PRELOAD"):', 'if False:', SIM_T),
    ("S9 a relative LD_LIBRARY_PATH entry passes", "sim/spice.py", '            raise SpiceError("LD_LIBRARY_PATH entry %r is not absolute" % d)', '            pass', SIM_T),
    ("S10 a writable LD_LIBRARY_PATH entry passes", "sim/spice.py", '        w = writer_of(d)\n        if w is not None:\n            raise SpiceError("LD_LIBRARY_PATH', '        w = None\n        if w is not None:\n            raise SpiceError("LD_LIBRARY_PATH', SIM_T),
    ("S11 the child's PATH is the gate's", "sim/spice.py", 'return real, dict(environ, PATH=os.pathsep.join(kept))', 'return real, dict(environ)', SIM_T),
    ("S12 the child's PATH keeps every entry", "sim/spice.py", 'kept = [d for d in entries if entry_fault(d) is None]', 'kept = entries', SIM_T),
    ("S13 no simulator is not refused", "sim/spice.py", 'if SIMULATOR is None:', 'if False:', SIM_T),
    ("S14 the start-up file is read at the run", "sim/spice.py", '    if init_path in INITS:', '    if False:', SIM_T),
    ("S15 the files are written through what is there", "sim/spice.py",
     '    if os.path.lexists(path):\n        os.unlink(path)\n    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0), 0o644)\n    with io.open(fd, "w", encoding="utf-8", newline="\\n") as f:',
     '    with io.open(path, "w", encoding="utf-8", newline="\\n") as f:', SIM_T),
    ("S16 a non-runnable file of the simulator's name is taken", "sim/spice.py", ' and os.path.isfile(f) and os.access(f, os.X_OK):', ' and os.path.isfile(f):', SIM_T),
    ("S21 a relative entry is searched", "sim/spice.py", '        if d and os.path.isabs(d) and os.path.isfile(f)', '        if os.path.isfile(f)', SIM_T),
    ("S17 can_write without ownership", "sim/spice.py", 'return os.access(path, os.W_OK) or os.stat(path).st_uid == os.geteuid()', 'return os.access(path, os.W_OK)', SIM_T),
    ("S18 can_write without the access check", "sim/spice.py", 'return os.access(path, os.W_OK) or os.stat(path).st_uid == os.geteuid()', 'return os.stat(path).st_uid == os.geteuid()', SIM_T),
    ("S19 writer_of without the resolved path", "sim/spice.py", 'for p in (os.path.abspath(path), os.path.realpath(path)):', 'for p in (os.path.abspath(path),):', SIM_T),
    ("S20 writer_of without the directories above", "sim/spice.py", '            if up == p:\n                break\n            p = up', '            break', SIM_T),
]

LINE = re.compile(r"^(test_\S+) \(([\w.]+)\)(?:\n.*?)? \.\.\. (ok|FAIL|ERROR|skipped.*)$", re.M)


def run_tests(ids):
    # under -I the working directory is not on the path: the copy's root is put there by hand
    runner = "import sys, unittest; sys.path.insert(0, '.'); unittest.main(module=None, argv=['breaks', '-v'] + sys.argv[1:])"
    p = subprocess.run([sys.executable, "-I", "-B", "-X", "pycache_prefix=/tmp/sp1breaks/pc", "-c", runner] + ids,
                       cwd=COPY, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
    text = p.stdout.decode("utf-8", "replace")
    got = {}
    for m in re.finditer(r"^(test_\w+) \(([\w.]+)\)", text, re.M):
        pass
    for line in text.splitlines():
        m = re.match(r"^(test_\w+) \(([\w.]+)\).*\.\.\. (ok|FAIL|ERROR|skipped.*)$", line)
        if m:
            got[m.group(2) + "." + m.group(1)] = m.group(3).split()[0]
    for m in re.finditer(r"^(FAIL|ERROR): (test_\w+) \(([\w.]+)\)", text, re.M):
        got[m.group(3) + "." + m.group(2)] = m.group(1)
    return p.returncode, got, text


def tail_of(text):
    return "\n".join("    " + l for l in text.rstrip("\n").splitlines()[-3:])


def main():
    shutil.rmtree("/tmp/sp1breaks", ignore_errors=True)
    shutil.copytree(SRC, COPY, ignore=shutil.ignore_patterns("build", ".git", "__pycache__"))
    out = open(OUT, "w")

    def say(s):
        out.write(s + "\n")
        out.flush()
        print(s)
        sys.stdout.flush()
    t0 = time.time()
    code, got, text = run_tests(ENV_T + INS_T + SIM_T)
    say("UNBROKEN exit %d: %s" % (code, " ".join("%s=%d" % (k, list(got.values()).count(k)) for k in ("ok", "FAIL", "ERROR", "skipped"))))
    say(tail_of(text))
    if code != 0:
        say(text)
        say("the unbroken copy does not pass: no break is run")
        out.close()
        return
    by_assert = by_error = missed = 0
    for name, rel, old, new, ids in BREAKS:
        path = os.path.join(COPY, rel)
        orig = open(os.path.join(SRC, rel), encoding="utf-8").read()
        n = orig.count(old)
        if n != 1:
            say("BREAK %s: the text to change is found %d times; not run" % (name, n))
            continue
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(orig.replace(old, new))
        try:
            code, got, text = run_tests(ids)
        finally:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(orig)
        fails = sorted(k for k, v in got.items() if v == "FAIL")
        errors = sorted(k for k, v in got.items() if v == "ERROR")
        kind = "ASSERTION" if fails else ("ERROR ONLY" if errors else "MISSED")
        by_assert += kind == "ASSERTION"
        by_error += kind == "ERROR ONLY"
        missed += kind == "MISSED"
        say("BREAK %s | %s | exit %d | FAIL %d: %s | ERROR %d: %s" % (name, kind, code, len(fails), ", ".join(f.split(".")[-1] for f in fails),
                                                                       len(errors), ", ".join(e.split(".")[-1] for e in errors)))
    say("BREAKS %d: caught by a test's own assertion %d, by an error only %d, missed %d; %.0f s"
        % (len(BREAKS), by_assert, by_error, missed, time.time() - t0))
    out.close()


main()
