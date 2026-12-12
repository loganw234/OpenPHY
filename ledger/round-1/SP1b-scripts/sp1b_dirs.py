"""SP1b run 1 (INSIDE the container only, from the tree's root): which directory each lookup of a name a kit gives
by relative name follows. For each kit one deck is made by spice.run (the code of the copy), then the simulator is
started under strace in these ways, each with only one thing moved from the seam's way:

  V0 seam:   cwd W, deck "deck.spice" (in W), SPICE_USERINIT_DIR W (.spiceinit in W)
  V1 cwd:    cwd C (empty), deck W/deck.spice by absolute name, SPICE_USERINIT_DIR W
  V2 deck:   cwd W, deck D/deck.spice by absolute name (none in W), SPICE_USERINIT_DIR W
  V3 init:   cwd W, deck "deck.spice", SPICE_USERINIT_DIR I (.spiceinit in I, none in W)
  V4 stdin:  cwd C, deck on the input, SPICE_USERINIT_DIR W (SP1's 485922d)
  V5 all:    cwd N, deck N/deck.spice, SPICE_USERINIT_DIR N (all in one new directory)

C, D, I and N are made under a fresh tempfile.mkdtemp, each five levels deep, so that ../ to ../../../../ of each
can be told apart. Every path the trace names is labelled by the nearest of W, C, D, I, N it lies under (with how
many levels up), or 'other'.

    python3 -I -B sp1probe/sp1b_dirs.py OUT
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.getcwd())
from sim import spice  # noqa: E402

OUT = sys.argv[1]
out = open(OUT, "w")


def say(s):
    out.write(s + "\n")
    out.flush()


CORNERS = {"ihp-sg13g2": {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27},
           "sky130A": {"process_section": "tt", "supply_v": 1.8, "temperature_c": 27},
           "gf180mcuD": {"process_section": "typical", "supply_v": 3.3, "temperature_c": 27}}
BODY = ("V1 in 0 PULSE(0 1 0 10p 10p 1n 2n)\nR1 in out 1k\nC1 out 0 100f\n.tran 1p 1n\n"
        ".meas tran t1 when v(out)=0.5 rise=1\n")
strace = shutil.which("strace")
CALL = re.compile(r'^(\d+)\s+(\w+)\((?:AT_FDCWD, )?"([^"]*)"(.*)$')
say("strace: %s" % strace)
say("SIMULATOR: %r" % (spice.SIMULATOR,))
say("ngspice -v: %s" % subprocess.run([spice.SIMULATOR[0], "-v"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    .stdout.decode(errors="replace").strip().splitlines()[:2])


def up(p, k):
    for _ in range(k):
        p = os.path.dirname(p)
    return p


def label(path, roles):
    best = None
    for name, d in roles.items():
        for k in range(0, 4 if name == "W" else 6):   # W^3 is the tree's top; W^4 would be /foss, the kits' home
            a = up(d, k)
            if path == a or path.startswith(a.rstrip("/") + "/"):
                if best is None or k < best[1]:
                    best = (name, k)
                break
    if best is None:
        return "other"
    return best[0] + ("" if best[1] == 0 else "^%d" % best[1])


def traced(kit, how, cwd, argv, env, stdin, roles):
    tr = os.path.join(tempfile.mkdtemp(prefix="sp1btr"), "trace.txt")
    p = subprocess.run([strace, "-f", "-qq", "-o", tr, "-e", "trace=%file,chdir,fchdir,execve"] + argv, input=stdin,
                       cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = p.stdout.decode(errors="replace")
    t1 = [l for l in log.splitlines() if l.strip().lower().startswith("t1")]
    say("%s %s: exit %d; t1 line: %s" % (kit, how, p.returncode, t1[:1]))
    groups = {}
    chdirs, inits, rel = [], [], 0
    for line in open(tr, encoding="utf-8", errors="replace"):
        if re.match(r"^\d+\s+f?chdir\(", line):
            chdirs.append(line.strip()[:160])
        m = CALL.match(line)
        if not m:
            continue
        call, path, rest = m.group(2), m.group(3), m.group(4)
        if call in ("chdir", "fchdir", "execve") or path == "":
            continue
        if not os.path.isabs(path):
            rel += 1
        full = os.path.normpath(path if os.path.isabs(path) else os.path.join(cwd, path))
        ok = "= -1" not in rest
        if os.path.basename(full) == ".spiceinit" and ok:
            inits.append(full)
        lab = label(full, roles)
        if lab == "other":
            continue
        g = groups.setdefault((lab, "found" if ok else "not there"), set())
        g.add((full, path))
    say("    %s %s: chdir calls: %s; .spiceinit opened: %s; relative path strings in calls: %d"
        % (kit, how, chdirs or "none", sorted(set(inits)), rel))
    for (lab, st), fs in sorted(groups.items()):
        ex = sorted(fs)[:3]
        say("    %s %s: %-8s %-9s %4d  e.g. %s" % (kit, how, lab, st, len(fs),
                                                 "; ".join("%s (as %r)" % (os.path.basename(f), raw) for f, raw in ex)))
    shutil.rmtree(os.path.dirname(tr), ignore_errors=True)
    return groups


for kit, corner in CORNERS.items():
    try:
        r = spice.run(kit, corner, BODY, "sp1b_dirs_%s" % kit, cells=False, need=("t1",))
    except Exception as exc:
        say("%s: %s: %s" % (kit, type(exc).__name__, str(exc).splitlines()[0]))
        continue
    W = r.workdir
    say("%s: simulated by spice.run, t1 = %.6g s, in %s" % (kit, r.measures["t1"], W))
    deck = open(os.path.join(W, "deck.spice"), "rb").read()
    init = open(os.path.join(W, ".spiceinit"), "rb").read()
    say("%s: .spiceinit lines naming a path or source: %s" % (kit, [l for l in init.decode(errors="replace").splitlines()
                                                                   if re.search(r"sourcepath|inputdir|source|cd ", l)][:6]))
    base = tempfile.mkdtemp(prefix="sp1bdirs")
    dirs = {}
    for n in "CDIN":
        d = os.path.join(base, n.lower(), "1", "2", "3", "4", n)
        os.makedirs(d)
        dirs[n] = d
    roles = dict(W=W, **dirs)
    program, env0 = spice.simulator(dict(os.environ, PDK=kit))

    def put(d, name, data):
        with open(os.path.join(d, name), "wb") as f:
            f.write(data)

    def reset_w():
        for n in ("deck.spice", ".spiceinit"):
            if os.path.exists(os.path.join(W, n)):
                os.unlink(os.path.join(W, n))
        put(W, "deck.spice", deck)
        put(W, ".spiceinit", init)

    reset_w()
    traced(kit, "V0-seam", W, [program, "-b", "deck.spice"], dict(env0, SPICE_USERINIT_DIR=W), None, roles)
    reset_w()
    traced(kit, "V1-cwd", dirs["C"], [program, "-b", os.path.join(W, "deck.spice")], dict(env0, SPICE_USERINIT_DIR=W), None, roles)
    reset_w()
    os.unlink(os.path.join(W, "deck.spice"))
    put(dirs["D"], "deck.spice", deck)
    traced(kit, "V2-deck", W, [program, "-b", os.path.join(dirs["D"], "deck.spice")], dict(env0, SPICE_USERINIT_DIR=W), None, roles)
    reset_w()
    os.unlink(os.path.join(W, ".spiceinit"))
    put(dirs["I"], ".spiceinit", init)
    traced(kit, "V3-init", W, [program, "-b", "deck.spice"], dict(env0, SPICE_USERINIT_DIR=dirs["I"]), None, roles)
    reset_w()
    traced(kit, "V4-stdin", dirs["C"], [program, "-b"], dict(env0, SPICE_USERINIT_DIR=W), deck, roles)
    reset_w()
    put(dirs["N"], "deck.spice", deck)
    put(dirs["N"], ".spiceinit", init)
    traced(kit, "V5-all", dirs["N"], [program, "-b", os.path.join(dirs["N"], "deck.spice")],
           dict(env0, SPICE_USERINIT_DIR=dirs["N"]), None, roles)
    shutil.rmtree(base, ignore_errors=True)
say("done")
out.close()
