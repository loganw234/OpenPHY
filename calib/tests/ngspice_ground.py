"""Which node names the image's ngspice reads as its ground, node 0: the run behind the label check's refusal of a
label gnd (calib/flow.py's docstring; calib/README.md, the label check). Written by PX5 (round 5), for the names the
lead's brief of round 5 asks after.

    python -I env/run -- python3 -I -B calib/tests/ngspice_ground.py

For each name of NAMES it writes two decks into a directory of its own under the system's temporary directory and
runs `ngspice -b` on each there (SPICE_USERINIT_DIR set to that directory, which holds no .spiceinit):

    top:   V1 a <name> 1, R1 a 0 1k, .op
           <name> read as the ground gives v(a) 1; a node of its own gives v(a) 0 (and v(<name>) -1)
    port:  .subckt t <name> b, R1 <name> b 1k, .ends; X1 n1 n2 t, V1 n2 0 1, R2 n1 0 1k, .op
           <name> read as the ground inside the subcircuit gives v(n1) 0; a port of its own gives v(n1) 0.5

It prints ngspice's version, each deck, ngspice's exit status, every line of its output that gives a node's voltage
or a source's current, and a verdict for each deck: "ground", "a node of its own" (top) or "a port of its own"
(port), or "neither" when the voltage is none of those within 1e-9 V or not printed. The last line names the names
read as the ground in both decks. The exit status is 0 when every deck had a verdict but "neither", 1 otherwise.
InImage.test_ngspice_ground_names in test_flow.py holds the verdicts.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

NAMES = ["0", "gnd", "GND", "00", "0.0", "ground"]
DECKS = {
    "top": "* is %(n)s the ground? (PX5)\nV1 a %(n)s 1\nR1 a 0 1k\n.op\n.end\n",
    "port": ("* is %(n)s the ground inside a subcircuit? (PX5)\n.subckt t %(n)s b\nR1 %(n)s b 1k\n.ends\n"
             "X1 n1 n2 t\nV1 n2 0 1\nR2 n1 0 1k\n.op\n.end\n"),
}
# (the node read, its voltage when the name is the ground, its voltage when it is not, what the second is called)
READ = {"top": ("a", 1.0, 0.0, "a node of its own"), "port": ("n1", 0.0, 0.5, "a port of its own")}
LINE = re.compile(r"^\s*(\S+)\s+([-+]?[0-9]+\.[0-9]+e[-+][0-9]+)\s*$")    # as `.op` prints a value: 1.000000e+00


def ngspice():
    p = shutil.which("ngspice")
    if not p:
        raise SystemExit("ngspice is not on PATH: this runs in the tool image")
    return os.path.abspath(p)


def version():
    p = subprocess.run([ngspice(), "-v"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       timeout=60)
    return [l.strip() for l in p.stdout.decode("utf-8", "replace").split("\n") if "ngspice" in l.lower()]


def run_deck(text, work):
    with open(os.path.join(work, "deck.spice"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    p = subprocess.run([ngspice(), "-b", "deck.spice"], cwd=work, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=60, env=dict(os.environ, SPICE_USERINIT_DIR=work))
    out = p.stdout.decode("utf-8", "replace").split("\n")
    lines = [l.strip() for l in out if LINE.match(l)]
    values = {LINE.match(l).group(1).lower(): float(LINE.match(l).group(2)) for l in lines}
    return p.returncode, lines, values


def verdict(kind, values):
    node, if_ground, if_not, called = READ[kind]
    v = values.get(node)
    if v is not None and abs(v - if_ground) < 1e-9:
        return "ground"
    if v is not None and abs(v - if_not) < 1e-9:
        return called
    return "neither"


def read_names(names):
    """{name: {kind: (verdict, ngspice's exit status, its lines of values, the deck)}}."""
    out = {}
    for name in names:
        out[name] = {}
        for kind in ("top", "port"):
            work = tempfile.mkdtemp(prefix="pxngspice-")
            try:
                deck = DECKS[kind] % {"n": name}
                code, lines, values = run_deck(deck, work)
            finally:
                shutil.rmtree(work, ignore_errors=True)
            out[name][kind] = (verdict(kind, values), code, lines, deck)
    return out


def main():
    print("ngspice -v: %s" % " | ".join(version()))
    got = read_names(NAMES)
    for name in NAMES:
        for kind in ("top", "port"):
            v, code, lines, deck = got[name][kind]
            print("--- name %r, deck %s:" % (name, kind))
            for l in deck.strip().split("\n"):
                print("    deck| %s" % l)
            print("    ngspice exit %d" % code)
            for l in lines:
                print("    value| %s" % l)
            print("    verdict: %r %s: %s" % (name, kind, v))
    both = [n for n in NAMES if all(got[n][k][0] == "ground" for k in ("top", "port"))]
    print("ground names: read as the ground in both decks: %s; the others: %s"
          % (", ".join(both) or "none", ", ".join(n for n in NAMES if n not in both) or "none"))
    return 0 if all(got[n][k][0] != "neither" for n in NAMES for k in ("top", "port")) else 1


if __name__ == "__main__":
    sys.exit(main())
