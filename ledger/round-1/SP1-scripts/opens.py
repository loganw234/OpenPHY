"""SP1 runs 6 to 8 (INSIDE the container only, from the tree's root): every file the simulator opens or starts, as
sim/spice.py starts it, and whether this user can write or make it. For each kit: one simulation by spice.run, then
the same deck again with the same program, directory, input and environment, under strace -f. Then (run 8) a file
is planted at every place, in the work directory or under build/, where the simulator as the seam (11cd438) starts
it looked for a name and found none, and both the mended and the seam's sim/spice.py simulate again: does the log
show the planted file read?

    python3 -I -B sp1probe/opens.py OUT
"""
import importlib.util
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.getcwd())
from sim import spice  # noqa: E402

spec = importlib.util.spec_from_file_location("spice_old", os.path.join("sp1probe", "spice_old.py"))
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

OUT = sys.argv[1]
out = open(OUT, "w")


def say(s):
    out.write(s + "\n")
    out.flush()
    print(s)
    sys.stdout.flush()


CORNERS = {"ihp-sg13g2": {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27},
           "sky130A": {"process_section": "tt", "supply_v": 1.8, "temperature_c": 27},
           "gf180mcuD": {"process_section": "typical", "supply_v": 3.3, "temperature_c": 27}}
BODY = ("V1 in 0 PULSE(0 1 0 10p 10p 1n 2n)\nR1 in out 1k\nC1 out 0 100f\n.tran 1p 1n\n"
        ".meas tran t1 when v(out)=0.5 rise=1\n")
MARK = "SP1PLANTEDFILEREAD"
strace = shutil.which("strace")
say("strace: %s" % strace)
say("SIMULATOR: %r" % (spice.SIMULATOR,))
SOURCE = open(spice.__file__, encoding="utf-8").read()
CALL = re.compile(r'^(\d+)\s+(open|openat|stat|newfstatat|lstat|access|faccessat2?|execve|readlink|statx)\((?:AT_FDCWD, )?"([^"]*)"(.*)$')
TREE = os.getcwd()
BUILD = os.path.join(TREE, "build")


def looked_at(kit, workdir, how):
    """strace the simulator started as `how` says ('mended': as sim/spice.py of this tree does; 'seam': in the work
    directory with deck.spice); returns {path: found} for each path this user can write or make."""
    program, env = spice.simulator(dict(os.environ, PDK=kit, SPICE_USERINIT_DIR=workdir))
    deck = open(os.path.join(workdir, "deck.spice"), "rb").read()
    if how == "mended" and "input=deck.encode" in SOURCE:
        cwd, argv, stdin = os.path.dirname(program), [program, "-b"], deck
    elif how == "mended" and "cwd=os.path.dirname(program)" in SOURCE:
        cwd, argv, stdin = os.path.dirname(program), [program, "-b", os.path.join(workdir, "deck.spice")], None
    else:
        cwd, argv, stdin = workdir, [program, "-b", "deck.spice"], None
    trace = "/tmp/sp1trace-%s-%s.txt" % (kit, how)
    p = subprocess.run([strace, "-f", "-qq", "-o", trace, "-e", "trace=%file,execve"] + argv, input=stdin,
                       cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    say("%s %s: started in %s as %s%s; exit %d; log has t1: %s" % (kit, how, cwd, argv[1:], " with the deck on its input" if stdin else "",
                                                                p.returncode, "t1" in p.stdout.decode(errors="replace")))
    seen = {}
    execs = set()
    for line in open(trace, encoding="utf-8", errors="replace"):
        m = CALL.match(line)
        if not m:
            continue
        call, path, rest = m.group(2), m.group(3), m.group(4)
        full = os.path.normpath(path if os.path.isabs(path) else os.path.join(cwd, path))
        if call == "execve":
            execs.add(full)
        seen[full] = seen.get(full, False) or ("= -1" not in rest)
    writable = {f: ok for f, ok in seen.items() if spice.writer_of(f) is not None}
    say("%s %s: %d distinct paths looked at; programs started: %s; %d this user can write or make"
        % (kit, how, len(seen), sorted(execs), len(writable)))
    return writable


def tally(kit, how, writable, workdir):
    groups = {}
    for f, ok in writable.items():
        if f == workdir or f.startswith(workdir + "/"):
            g = "the work directory"
        elif f.startswith(BUILD + "/"):
            g = "elsewhere under build/"
        elif f.startswith(TREE + "/"):
            g = "elsewhere in the tree (%s)" % "/".join(f[len(TREE) + 1:].split("/")[:1])
        else:
            g = os.path.dirname(f) if not f.startswith("/tmp/tmp") else "/tmp/tmp* (its own)"
        k = (g, "found" if ok else "not there")
        groups.setdefault(k, []).append(f)
    for (g, st), fs in sorted(groups.items()):
        say("    %s %s: %s, %s, %d: %s" % (kit, how, g, st, len(fs), ", ".join(sorted(os.path.basename(x) for x in fs)[:4]) + (" ..." if len(fs) > 4 else "")))


for kit, corner in CORNERS.items():
    try:
        r = spice.run(kit, corner, BODY, "sp1_opens_%s" % kit, cells=False, need=("t1",))
    except Exception as exc:
        say("%s: %s: %s" % (kit, type(exc).__name__, str(exc).splitlines()[0]))
        continue
    say("%s: simulated, t1 = %.6g s, in %s" % (kit, r.measures["t1"], r.workdir))
    if not strace:
        continue
    seam = looked_at(kit, r.workdir, "seam")
    tally(kit, "seam", seam, r.workdir)
    mended = looked_at(kit, r.workdir, "mended")
    tally(kit, "mended", mended, r.workdir)
    # plant a file at each place in the tree where the seam's way looked and found nothing
    planted, made = [], []
    for f, ok in sorted(seam.items()):
        if not ok and f.startswith(TREE + "/") and not f.endswith("/.spiceinit"):
            d = os.path.dirname(f)
            top = d
            while not os.path.exists(os.path.dirname(top)):
                top = os.path.dirname(top)
            if not os.path.exists(d):
                made.append(top if not os.path.exists(top) else d)
            os.makedirs(d, exist_ok=True)
            with open(f, "w") as fh:
                fh.write("* %s\n%s\n" % (MARK, MARK))
            planted.append(f)
    say("%s: planted %d files in the tree (each holds the line %s, which ngspice cannot parse), in %d directories"
        % (kit, len(planted), MARK, len(set(os.path.dirname(f) for f in planted))))
    for which, mod in (("mended", spice), ("seam-11cd438", old)):
        try:
            r2 = mod.run(kit, corner, BODY, "sp1_opens_%s" % kit, cells=False, need=("t1",))
            log = r2.log
            say("%s %s with the planted files: simulated, t1 = %.6g s; the planted text in the log: %s"
                % (kit, which, r2.measures["t1"], MARK.lower() in log.lower()))
        except Exception as exc:
            text = str(exc)
            say("%s %s with the planted files: %s: %s; the planted text in it: %s"
                % (kit, which, type(exc).__name__, text.splitlines()[0][:160], MARK.lower() in text.lower()))
            logf = os.path.join(r.workdir, "log.txt")
            if os.path.exists(logf):
                say("    log.txt holds the planted text: %s" % (MARK.lower() in open(logf, errors="replace").read().lower()))
    for f in planted:
        if os.path.exists(f):
            os.unlink(f)
    for d in made:
        shutil.rmtree(d, ignore_errors=True)
out.close()
