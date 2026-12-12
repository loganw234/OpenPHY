"""SP1d's breaks (INSIDE the container only, from the root of a clean extract of the commit): this round's (D for
part A, B for part B), SP1c's P1-P5 written again for the code as it now is, and SP1's E, I and S and SP1b's K
(each loaded from its own script; a text no longer found once is written again here, under the same name, and said
so). Each break changes a copy, runs the tests that hold it, and records how each ended (ok, FAIL = its own
assertion, ERROR = an error).

    python3 -I -B sp1probe/sp1d_breaks.py OUT PROBEDIR [NAME-PREFIX ...]
    python3 -I sp1probe/sp1d_breaks.py --count TREE PROBEDIR       (only: how often each break's text is found)
"""
import os
import re
import shutil
import subprocess
import sys
import time

COUNT = sys.argv[1] == "--count"
OUT = None if COUNT else sys.argv[1]
SRC = sys.argv[2] if COUNT else os.getcwd()
PROBE = sys.argv[3] if COUNT else sys.argv[2]
ONLY = sys.argv[3:] if not COUNT else []
COPY = "/tmp/sp1d-breaks/tree"
R, I, S, K = "env/run", "env/inside.py", "sim/spice.py", "env/kits.json"

ENV_T = ["tests.test_env.PinnedPath", "tests.test_env.Tied",
         "tests.test_env.OneCall.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends"]
INS_T = ["tests.test_env.InsideCheck", "tests.test_env.InsideCanWrite", "tests.test_env.InsidePython",
         "tests.test_env.PinnedPath.test_in_the_image_the_path_is_the_pinned_one_and_every_entry_passes_the_check",
         "tests.test_env.PinnedPath.test_in_the_image_python_is_the_pinned_one_and_passes_the_check"]
SIM_T = ["tests.test_sim.Simulator", "tests.test_sim.CanWrite", "tests.test_sim.Apart", "tests.test_sim.ApartInTheImage",
         "tests.test_refusals_spice"]

SCRIPT_RET = ('    return ("PATH=%s; export PATH; PYTHONPATH=%s; export PYTHONPATH; PYTHONNOUSERSITE=1; export PYTHONNOUSERSITE; "\n'
              '            "PYTHONDONTWRITEBYTECODE=1; export PYTHONDONTWRITEBYTECODE; unset PYTHONPYCACHEPREFIX; %s" % (p, pp, ENTRY))')
ARGS = '"-lc", script, "env-run", TIED] + inner'
OLD_TIED = ('exec 3<&0 0</dev/null; "$@" 3<&- & c=$!; '
            '(cat <&3; kill "$c"; sleep 5; kill -9 "$c") >/dev/null 2>&1 & w=$!; '
            'wait "$c"; r=$?; kill "$w" 2>/dev/null; exit "$r"')

D = [
    # part A: env/run
    ("D1 the PYTHONPATH pin taken out of the script", R, [("PYTHONPATH=%s; export PYTHONPATH; ", "")], ENV_T),
    ("D2 PYTHONNOUSERSITE not set", R, [("PYTHONNOUSERSITE=1; export PYTHONNOUSERSITE; ", "")], ENV_T),
    ("D3 PYTHONDONTWRITEBYTECODE not set", R, [("PYTHONDONTWRITEBYTECODE=1; export PYTHONDONTWRITEBYTECODE; ", "")], ENV_T),
    ("D4 PYTHONPYCACHEPREFIX not taken away", R, [("unset PYTHONPYCACHEPREFIX; ", "")], ENV_T),
    ("D5 docker runs though no PYTHONPATH can be used", R, [("    if script is None:\n", "    if False:\n")], ENV_T),
    ("D6 the pythonpath list not checked", R, [("    p, pp = pinned_list(path), pinned_list(pythonpath)",
                                                 "    p, pp = pinned_list(path), (\":\".join(map(str, pythonpath)) if pythonpath else \"\")")], ENV_T),
    # part A: env/inside.py
    ("D7 PYTHONPATH's entries not looked at", I, [('        faults += ["PYTHONPATH" + f[len("PATH"):]', '        faults += [] and ["PYTHONPATH" + f[len("PATH"):]')], INS_T),
    ("D8 PYTHONNOUSERSITE not looked at", I, [('    if environ.get("PYTHONNOUSERSITE") != "1":', '    if False:')], INS_T),
    ("D9 PYTHONDONTWRITEBYTECODE not looked at", I, [('    if environ.get("PYTHONDONTWRITEBYTECODE") != "1":', '    if False:')], INS_T),
    ("D10 PYTHONPYCACHEPREFIX not looked at", I, [('    if environ.get("PYTHONPYCACHEPREFIX"):', '    if False:')], INS_T),
    ("D11 the Python's user site not looked at", I, [('    if user_site:', '    if False:')], INS_T),
    ("D12 the Python's prefix not looked at", I, [('    if prefix:', '    if False:')], INS_T),
    ("D13 the Python's writing of compiled files not looked at", I, [('    if not no_write:', '    if False:')], INS_T),
    ("D14 a search path entry the user can write passes", I, [('        w = writer_of(entry)', '        w = None')], INS_T),
    ("D15 a relative search path entry that names a directory passes", I, [('            if os.path.lexists(os.path.join(cwd, entry)):', '            if False:')], INS_T),
    ("D16 the check does not count a fault of python or the loader", I, [('    bad += len(faults) + len(lfaults)', '    bad += 0')], INS_T),
    ("D17 LD_PRELOAD and LD_AUDIT pass", I, [('for k in ("LD_PRELOAD", "LD_AUDIT") if environ.get(k)]', 'for k in () if environ.get(k)]')], INS_T),
    ("D18 an empty or relative LD_LIBRARY_PATH entry passes", I, [('            faults.append("LD_LIBRARY_PATH entry %r is not absolute', '            0 and faults.append("LD_LIBRARY_PATH entry %r is not absolute')], INS_T),
    ("D19 a writable LD_LIBRARY_PATH entry passes", I, [('                faults.append("LD_LIBRARY_PATH entry %s can be written', '                0 and faults.append("LD_LIBRARY_PATH entry %s can be written')], INS_T),
    ("D20 the home's site directory put back in the pinned PYTHONPATH", K, [('"pythonpath": ["/usr/lib/python3.12", ', '"pythonpath": ["/headless/.local/lib/python3.12/site-packages", "/usr/lib/python3.12", ')], INS_T + ENV_T),
    # part B
    ("B1 a kit's start-up file not read at load is read at the run", S,
     [('    if init_path not in INITS:\n        raise SpiceError(', '    if False:\n        raise SpiceError('),
      ('    init = INITS[init_path]', '    init = INITS[init_path] if init_path in INITS else io.open(init_path, encoding="utf-8").read()')], SIM_T),
    ("B3a a start-up file changed during the run passes", S,
     [('        for rel, text in sorted(ours.items()):\n            if os.path.isfile(', '        for rel, text in sorted(ours.items())[1:]:\n            if os.path.isfile(')], SIM_T),
    ("B3b an empty LD_LIBRARY_PATH entry passes", S,
     [('        if not d or not os.path.isabs(d):\n            raise SpiceError("LD_LIBRARY_PATH', '        if d and not os.path.isabs(d):\n            raise SpiceError("LD_LIBRARY_PATH')], SIM_T),
    ("B3c a directory of the simulator's name is taken", S, [(' and os.path.isfile(f) and os.access(f, os.X_OK):', ' and os.path.exists(f) and os.access(f, os.X_OK):')], SIM_T),
    ("B3e a socket passes", S, [('            found.append((rel, kind))', '            if not stat.S_ISSOCK(mode):\n                found.append((rel, kind))')], SIM_T),
    ("B3f a device passes", S, [('            found.append((rel, kind))', '            if not (stat.S_ISCHR(mode) or stat.S_ISBLK(mode)):\n                found.append((rel, kind))')], SIM_T),
    ("B3g write is not a line that writes", S, [(r'(wrdata|write|wrs2p)\b', r'(wrdata|wrs2p)\b')], SIM_T),
    ("B3h wrs2p is not a line that writes", S, [(r'(wrdata|write|wrs2p)\b', r'(wrdata|write)\b')], SIM_T),
    ("B4 LD_AUDIT, GCONV_PATH, SPICE_ and NGSPICE_ pass", S,
     [('        if environ[k] and (k in ("LD_AUDIT", "GCONV_PATH")', '        if False and (k in ("LD_AUDIT", "GCONV_PATH")')], SIM_T),
    ("B5a no word boundary after the command (writer x is write)", S, [(r'(wrdata|write|wrs2p)\b', r'(wrdata|write|wrs2p)')], SIM_T),
    ("B5b the file's name may be on the next line", S, [(r'\b(?:[ \t]+(\S+))?', r'\b(?:\s+(\S+))?')], SIM_T),
    ("B10 copy_new writes through what is there", S,
     [('    if os.path.lexists(dst):\n        os.unlink(dst)\n    fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)',
       '    fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_TRUNC')], SIM_T),
    ("B8 a command ended by a signal gives exit code 1", R, [("sys.exit(128 - code if code < 0 else code)", "sys.exit(1 if code < 0 else code)")], ENV_T),
    ("B9 an empty command is not refused before the start", R, [('if not argv:\n    sys.stderr.write("env-run: no command was given', 'if False:\n    sys.stderr.write("env-run: no command was given')], ENV_T),
]

P = [
    ("P1 the PATH pin taken out of the script", R, [("PATH=%s; export PATH; PYTHONPATH", "PYTHONPATH"), ("% (p, pp, ENTRY))", "% (pp, ENTRY))")], ENV_T),
    ("P2 the pin put after the exec", R, [(SCRIPT_RET, '    return "%s; PATH=%s; export PATH; PYTHONPATH=%s; export PYTHONPATH; PYTHONNOUSERSITE=1; export PYTHONNOUSERSITE; PYTHONDONTWRITEBYTECODE=1; export PYTHONDONTWRITEBYTECODE; unset PYTHONPYCACHEPREFIX" % (ENTRY, p, pp)')], ENV_T),
    ("P3 ENTRY without the pin in the docker arguments", R, [(ARGS, '"-lc", ENTRY, "env-run", TIED] + inner')], ENV_T),
    ("P4 the shell TIED put back", R, [("unset PYTHONPYCACHEPREFIX; %s\" % (p, pp, ENTRY))", "unset PYTHONPYCACHEPREFIX; %%s\" %% (p, pp, %r))" % OLD_TIED),
                                       (ARGS, '"-lc", script, "env-run"] + inner')], ENV_T),
    ("P5 the refusal of a bad list taken out", R,
     [('    if not isinstance(value, list) or not value:\n        return None', '    if not isinstance(value, list) or not value:\n        value = []'),
      ('                or ".." in d.split("/")):\n            return None', '                or ".." in d.split("/")):\n            pass')], ENV_T),
]

# SP1's E (env/run) and S (sim/spice.py) and I (env/inside.py), and SP1b's K: texts that changed this round
ADAPT = {
    "E5 an empty list allowed": [('if not isinstance(value, list) or not value:', 'if not isinstance(value, list):')],
    "E8 a string or tuple taken for the list": [('if not isinstance(value, list) or not value:', 'if not value:')],
    "E7 docker runs though no PATH is pinned": [('    if pinned_list(image.get("path")) is None:\n        print(', '    if False:\n        print(')],
    "E1 the container runs TIED without the pinned PATH": [('"-lc", script, "env-run"', '"-lc", TIED, "env-run"')],
    "I7 an empty or relative PATH entry passes": [('    for d in value.split(os.pathsep):\n        if not d or not os.path.isabs(d):',
                                                   '    for d in value.split(os.pathsep):\n        if False:')],
    "I9 a writable PATH entry passes": [('                faults.append("PATH entry %s can be written by this user',
                                         '                0 and faults.append("PATH entry %s can be written by this user')],
    "S14 the start-up file is read at the run": [('    init = INITS[init_path]', '    init = io.open(init_path, encoding="utf-8").read()')],
}


def load(name):
    src = open(os.path.join(PROBE, name), encoding="utf-8").read().replace("\nmain()\n", "\n")
    g = {"__name__": "breaks_list", "__file__": os.path.join(PROBE, name)}
    argv = sys.argv
    sys.argv = ["x", "/dev/null"]
    try:
        exec(compile(src, name, "exec"), g)
    finally:
        sys.argv = argv
    return g["BREAKS"]


OLD = []
for b in load("breaks.py"):
    tests = {R: ENV_T, I: INS_T, S: SIM_T}[b[1]]
    OLD.append((b[0], b[1], ADAPT.get(b[0], [(b[2], b[3])]), tests, b[0] in ADAPT))
for b in load("sp1b_breaks.py"):
    OLD.append((b[0], b[1], ADAPT.get(b[0], [(b[2], b[3])]), SIM_T, b[0] in ADAPT))
ALL = [(n, f, r, t, False) for n, f, r, t in D + P] + OLD
if ONLY:
    ALL = [a for a in ALL if any(a[0].startswith(o) for o in ONLY)]


def run_tests(ids):
    runner = "import sys, unittest; sys.path.insert(0, '.'); unittest.main(module=None, argv=['breaks', '-v'] + sys.argv[1:])"
    p = subprocess.run([sys.executable, "-I", "-B", "-c", runner] + ids, cwd=COPY, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=900)
    text = p.stdout.decode("utf-8", "replace")
    got = {}
    for line in text.splitlines():
        m = re.match(r"^(test_\w+) \(([\w.]+)\).*\.\.\. (ok|FAIL|ERROR|skipped.*)$", line)
        if m:
            got[m.group(2) + "." + m.group(1)] = m.group(3).split()[0]
    for m in re.finditer(r"^(FAIL|ERROR): (test_\w+) \(([\w.]+)\)", text, re.M):
        got[m.group(3) + "." + m.group(2)] = m.group(1)
    return p.returncode, got, text


def counts():
    bad = 0
    for name, rel, reps, ids, adapted in ALL:
        orig = open(os.path.join(SRC, rel), encoding="utf-8").read()
        c = [orig.count(old) for old, _ in reps]
        if c != [1] * len(c):
            bad += 1
            print("NOT ONCE %s %s" % (name, c))
    print("%d breaks, %d not found once" % (len(ALL), bad))


def main():
    shutil.rmtree("/tmp/sp1d-breaks", ignore_errors=True)
    shutil.copytree(SRC, COPY, ignore=shutil.ignore_patterns("build", ".git", "__pycache__", "sp1probe"))
    out = open(OUT, "w")

    def say(s):
        out.write(s + "\n")
        out.flush()
    t0 = time.time()
    every = sorted(set(ENV_T + INS_T + SIM_T))
    code, got, text = run_tests(every)
    say("UNBROKEN exit %d: %s" % (code, " ".join("%s=%d" % (k, list(got.values()).count(k)) for k in ("ok", "FAIL", "ERROR", "skipped"))))
    if code != 0:
        say(text)
        say("the unbroken copy does not pass: no break is run")
        out.close()
        return
    by_assert = by_error = missed = notrun = 0
    for name, rel, reps, ids, adapted in ALL:
        path = os.path.join(COPY, rel)
        orig = open(os.path.join(SRC, rel), encoding="utf-8").read()
        new = orig
        bad = [old for old, _ in reps if orig.count(old) != 1]
        if bad:
            say("BREAK %s: the text to change is found %s times; not run" % (name, [orig.count(o) for o in bad]))
            notrun += 1
            continue
        for old, rep in reps:
            new = new.replace(old, rep)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(new)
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
        say("BREAK %s%s | %s | exit %d | FAIL %d: %s | ERROR %d: %s" % (name, " (text written again)" if adapted else "", kind, code, len(fails),
                                                                         ", ".join(f.split(".")[-1] for f in fails), len(errors),
                                                                         ", ".join(e.split(".")[-1] for e in errors)))
    say("BREAKS %d: caught by a test's own assertion %d, by an error only %d, missed %d, not run %d; %.0f s"
        % (len(ALL), by_assert, by_error, missed, notrun, time.time() - t0))
    out.close()


if COUNT:
    counts()
else:
    main()
