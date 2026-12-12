"""SP1b B.1 and B.2 (INSIDE the container only, from the tree's root of a copy).

    python3 -I -B sp1probe/sp1b_plants.py trace OUT        B.1: every lookup of the mended run(), 3 RC decks + 3 cell decks
    python3 -I -B sp1probe/sp1b_plants.py list OUT         the places the seam's way looks (11cd438's run), saved to LIST
    python3 -I -B sp1probe/sp1b_plants.py before OUT       plant at those places, THEN load sim.spice; mended and seam
    python3 -I -B sp1probe/sp1b_plants.py after OUT        load sim.spice, THEN plant; mended and seam
    python3 -I -B sp1probe/sp1b_plants.py tmphome OUT      plant the same relative names below /tmp and the home; mended

A planted file holds a marked comment, a capacitor of 10 pF on the RC deck's node `out` (which moves t1) and a
.meas whose name carries the mark (so a log that read it holds the mark).
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

MODE, OUT = sys.argv[1], sys.argv[2]
TREE = os.getcwd()
LIST = os.path.join(TREE, "build", "sp1b", "plantlist.json")
HOME = os.path.expanduser("~")
out = open(OUT, "a")


def say(s):
    out.write(s + "\n")
    out.flush()


CORNERS = {"ihp-sg13g2": {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27},
           "sky130A": {"process_section": "tt", "supply_v": 1.8, "temperature_c": 27},
           "gf180mcuD": {"process_section": "typical", "supply_v": 3.3, "temperature_c": 27}}
BODY = ("V1 in 0 PULSE(0 1 0 10p 10p 1n 2n)\nR1 in out 1k\nC1 out 0 100f\n.tran 1p 1n\n"
        ".meas tran t1 when v(out)=0.5 rise=1\n")
MARK = "sp1bmark"
CALL = re.compile(r'^(\d+)\s+(\w+)\((?:AT_FDCWD, )?"([^"]*)"(.*)$')
strace = shutil.which("strace")


def content(i):
    return "* %s planted %d\nCsp1b%d out 0 10p\n.meas tran %s%d param='1'\n" % (MARK, i, i, MARK, i)


def old_module():
    spec = importlib.util.spec_from_file_location("spice_old", os.path.join(TREE, "sp1probe", "spice_old.py"))
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, TREE)
    spec.loader.exec_module(m)
    return m


def load_mended():
    sys.path.insert(0, TREE)
    from sim import spice
    return spice


def traced_calls(trace, cwd):
    """[(call, full path, raw path, found)] from an strace file."""
    got = []
    for line in open(trace, encoding="utf-8", errors="replace"):
        m = CALL.match(line)
        if not m or m.group(3) == "":
            continue
        raw = m.group(3)
        full = os.path.normpath(raw if os.path.isabs(raw) else os.path.join(cwd, raw))
        got.append((m.group(2), full, raw, "= -1" not in m.group(4)))
    return got


def figure(mod, kit, label):
    """One run of the RC deck: (t1 or None, mark in log, first line of an error)."""
    try:
        r = mod.run(kit, CORNERS[kit], BODY, "sp1b_plants_%s" % kit, cells=False, need=("t1",))
        return r.measures["t1"], MARK in r.log.lower(), ""
    except Exception as exc:
        text = str(exc)
        logs = [os.path.join(TREE, "build", "sim", d, "log.txt") for d in os.listdir(os.path.join(TREE, "build", "sim"))
                if d.startswith("sp1b_plants_%s-" % kit)]
        inlog = any(MARK in open(f, errors="replace").read().lower() for f in logs if os.path.isfile(f))
        return None, MARK in text.lower() or inlog, "%s: %s" % (type(exc).__name__, text.splitlines()[0][:200])


def plant(paths):
    made_dirs, files = [], []
    for i, p in enumerate(paths):
        d = os.path.dirname(p)
        chain = []
        while not os.path.lexists(d):
            chain.append(d)
            d = os.path.dirname(d)
        for c in reversed(chain):
            os.mkdir(c)
            made_dirs.append(c)
        if os.path.lexists(p):
            continue
        with open(p, "w") as f:
            f.write(content(i))
        files.append(p)
    return made_dirs, files


def unplant(made):
    made_dirs, files = made
    for f in files:
        if os.path.lexists(f):
            os.unlink(f)
    for d in reversed(made_dirs):
        shutil.rmtree(d, ignore_errors=True)


def do_trace():
    spice = load_mended()
    sys.path.insert(0, os.path.join(TREE, "sim"))
    from sim import smoke
    decks = [(k, CORNERS[k], BODY, False, ("t1",), "rc") for k in CORNERS]
    decks += [(k, c, smoke.fo4_body(k, 4000 if k != "gf180mcuD" else 16000), True, ("t_fall", "t_rise"), "fo4 cells")
              for k, c, _ in smoke.CASES]
    real_run = subprocess.run
    trdir = "/tmp/sp1b-traces"
    shutil.rmtree(trdir, ignore_errors=True)
    os.makedirs(trdir)
    say("rule: a path is 'writable' when spice.writer_of(path) is not None: the path, or a directory above it as written "
        "or as resolved, exists and this user can write it (os.access W_OK) or owns it; for a path that is not there "
        "that says it can be made")
    for kit, corner, body, cells, need, what in decks:
        seen = {}

        def wrapped(argv, **kw):
            tr = os.path.join(trdir, "t-%s-%s.txt" % (kit, what.split()[0]))
            seen["tr"], seen["cwd"] = tr, kw["cwd"]
            return real_run([strace, "-f", "-qq", "-o", tr, "-e", "trace=%file,execve"] + argv, **kw)
        spice.subprocess.run = wrapped
        try:
            r = spice.run(kit, corner, body, "sp1b_trace_%s_%s" % (kit, what.split()[0]), cells=cells, need=need)
            res = "measures %s" % ", ".join("%s = %.6g" % (n, r.measures[n]) for n in need)
        except Exception as exc:
            res = "%s: %s" % (type(exc).__name__, str(exc).splitlines()[0][:200])
        finally:
            spice.subprocess.run = real_run
        cwd = seen["cwd"]
        top = cwd
        for _ in range(spice.DEPTH):
            top = os.path.dirname(top)
        calls = traced_calls(seen["tr"], cwd)
        paths = {}
        for call, full, raw, found in calls:
            paths[full] = paths.get(full, False) or found
        new = [p for p in paths if p == top or p.startswith(top + "/")]
        rest = [p for p in paths if p not in new]
        writable = sorted(p for p in rest if spice.writer_of(p) is not None)
        places = {}
        for p in rest:
            if p in writable:
                continue
            parts = p.split("/")
            key = "/".join(parts[:3]) if len(parts) > 3 else p
            places[key] = places.get(key, 0) + 1
        intree = [p for p in paths if p == TREE or p.startswith(TREE + "/")]
        deepest = max([len([x for x in raw.split("/") if x == ".."]) for c, f, raw, ok in calls] or [0])
        say("B1 %s %s: %s; run directory %d levels below %s; %d distinct paths; under the new directory %d; elsewhere %d; "
            "writable elsewhere %d; under the tree %d; deepest '..' run in one name %d"
            % (kit, what, res, spice.DEPTH, top, len(paths), len(new), len(rest), len(writable), len(intree), deepest))
        say("    %s %s elsewhere by place: %s" % (kit, what, ", ".join("%s %d" % kv for kv in sorted(places.items()))))
        for p in writable:
            say("    %s %s WRITABLE: %s (%s; writer %s)" % (kit, what, p, "found" if paths[p] else "not there", spice.writer_of(p)))
        say("    %s %s top exists after the run: %s" % (kit, what, os.path.lexists(top)))


def do_list():
    old = old_module()
    spice = load_mended()
    lists = {}
    for kit in CORNERS:
        t1, mark, err = figure(spice, kit, "clean")
        say("LIST %s clean tree, mended run(): t1 = %s %s" % (kit, t1, err))
        t1o, marko, erro = figure(old, kit, "clean")
        say("LIST %s clean tree, seam run(): t1 = %s %s" % (kit, t1o, erro))
        W = os.path.join(TREE, "build", "sim", [d for d in os.listdir(os.path.join(TREE, "build", "sim")) if d.startswith("sp1b_plants_%s-" % kit)][0])
        program, env = spice.simulator(dict(os.environ, PDK=kit, SPICE_USERINIT_DIR=W))
        tr = "/tmp/sp1b-list-%s.txt" % kit
        subprocess.run([strace, "-f", "-qq", "-o", tr, "-e", "trace=%file,execve", program, "-b", "deck.spice"],
                       cwd=W, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        calls = traced_calls(tr, W)
        found = {}
        for call, full, raw, ok in calls:
            found[full] = found.get(full, False) or ok
        tree = sorted(p for p, ok in found.items() if not ok and p.startswith(TREE + "/") and spice.writer_of(p) is not None)
        groups = {"the run's directory": 0, "elsewhere under build/": 0, "the tree's top (libs.ref, libs.tech, other)": 0}
        for p in tree:
            if p.startswith(W + "/"):
                groups["the run's directory"] += 1
            elif p.startswith(os.path.join(TREE, "build") + "/"):
                groups["elsewhere under build/"] += 1
            else:
                groups["the tree's top (libs.ref, libs.tech, other)"] += 1
        rels = sorted(set(os.path.relpath(p, W) for p in tree))
        tmp = sorted(set(p for p in (os.path.normpath(os.path.join("/tmp", r)) for r in rels)
                         if spice.writer_of(p) is not None and not os.path.lexists(p)))
        home = sorted(set(p for p in (os.path.normpath(os.path.join(HOME, r)) for r in rels)
                          if spice.writer_of(p) is not None and not os.path.lexists(p)))
        lists[kit] = {"tree": tree, "tmp": tmp, "home": home, "clean_mended": t1, "clean_seam": t1o}
        say("LIST %s the seam's way looked for %d names at places in the tree that are not there and can be made: %s; "
            "the same names below /tmp: %d, below the home %s: %d"
            % (kit, len(tree), ", ".join("%s %d" % kv for kv in groups.items()), len(tmp), HOME, len(home)))
    os.makedirs(os.path.dirname(LIST), exist_ok=True)
    with open(LIST, "w") as f:
        json.dump(lists, f)


def runs(spice, old, lists, which, made_before=None):
    for kit in CORNERS:
        L = lists[kit]
        for name, mod in (("mended", spice), ("seam-11cd438", old)):
            if mod is None:
                continue
            want = L[which] if which != "tmphome" else L["tmp"] + L["home"]
            fresh = plant(want)
            there = sum(1 for p in want if os.path.isfile(p))
            t1, mark, err = figure(mod, kit, name)
            ref = L["clean_mended"] if name == "mended" else L["clean_seam"]
            say("PLANT %s %s %s: %d planted files in place at the start; t1 = %s (clean %s; same: %s); mark in the log or error: %s %s"
                % (MODE, kit, name, there, t1, ref, t1 == ref, mark, err))
            unplant(fresh)


def do_plants():
    lists = json.load(open(LIST))
    if MODE == "before":
        held = [plant(lists[k]["tree"]) for k in CORNERS]
        say("PLANT before: %d files planted before sim.spice is loaded" % sum(len(h[1]) for h in held))
        spice = load_mended()
        old = old_module()
        runs(spice, old, lists, "tree")              # plant() puts back what a run removed (the mended copy-back)
        for h in held:
            unplant(h)
    elif MODE == "after":
        spice = load_mended()
        old = old_module()
        runs(spice, old, lists, "tree")
    elif MODE == "tmphome":
        spice = load_mended()
        runs(spice, None, lists, "tmphome")


if MODE == "trace":
    do_trace()
elif MODE == "list":
    do_list()
else:
    do_plants()
out.close()
