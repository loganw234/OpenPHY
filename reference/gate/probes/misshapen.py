#!/usr/bin/env python3
"""S5 of gate R's second round: what the gate ends in when one of the lead's files (spec/reference.json, a manifest)
or its own authority.json is misshapen. The thirty kinds are the verifier WGR's (its scratch b3.py, f01 to f30), made
again here one at a time, each in a copy of the tree under /tmp, and the gate run on the passing stub with --only one
member (a part run: where a whole run prints its verdict, a part run prints 'part run (--only ...): no verdict').

    python -I env/run -- python3 -I -B reference/gate/probes/misshapen.py

For each kind it prints the exit code, how the run ended (the part run's last line, or a traceback), and the FAIL
lines. It changes nothing in the tree it is run from.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
AUTH = "reference/gate/authority.json"
REF = "spec/reference.json"


def edit_json(path, fn):
    with io.open(path, encoding="utf-8") as f:
        data = json.load(f)
    fn(data)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1)


def member(data, mid):
    return [m for m in data["members"] if m["id"] == mid][0]


def ej(path, fn):
    return lambda c: edit_json(os.path.join(c, path), fn)


def raw(path, old, new):
    def f(c):
        p = os.path.join(c, path)
        t = io.open(p, encoding="utf-8").read()
        assert old in t, (path, old)
        with io.open(p, "w", encoding="utf-8", newline="\n") as g:
            g.write(t.replace(old, new, 1))
    return f


def setline(mid, key, v):
    return ej(REF, lambda d: member(d, mid)["line"].__setitem__(key, v))


def remove_file(rel):
    return lambda c: os.remove(os.path.join(c, rel))


KINDS = [  # (tag, change, --only), the verifier's f01 to f30
    ("f01-auth-entry-removed", ej(AUTH, lambda a: a["members"].pop("sky-k-idp")), "sky-k-idn"),
    ("f02-auth-entry-extra", ej(AUTH, lambda a: a["members"].__setitem__("gf-k-wire", dict(a["members"]["sky-k-idn"]))), "sky-k-idn"),
    ("f03-line-kind-within", setline("sky-k-idn", "kind", "within"), "sky-k-idn"),
    ("f04-min-above-max", ej(REF, lambda d: member(d, "sky-k-idn")["line"].update({"min": 3.981, "max": 3.039})), "sky-k-idn"),
    ("f05-unit-kA", setline("sky-k-idn", "unit", "kA"), "sky-k-idn"),
    ("f06-min-NaN", raw(REF, '"min": 3.039', '"min": NaN'), "sky-k-idn"),
    ("f07-max-string", setline("sky-k-idn", "max", "3.981"), "sky-k-idn"),
    ("f08-tier-chip", ej(REF, lambda d: member(d, "sky-k-idn").__setitem__("tier", "chip")), "sky-k-idn"),
    ("f09-unknown-builder", ej(REF, lambda d: member(d, "gf-k-wire").__setitem__("built_by", "Q")), "sky-k-idn"),
    ("f10-words-not-in-field", ej(AUTH, lambda a: a["members"]["sky-k-idn"]["w_um"].__setitem__("words", "W 7.0 um")), "sky-k-idn"),
    ("f11-value-sign-turned", ej(AUTH, lambda a: a["members"]["sky-k-idn"]["vgs_v"].__setitem__("value", -1.8)), "sky-k-idn"),
    ("f12-value-substring", ej(AUTH, lambda a: a["members"]["sky-k-idn"]["vgs_v"].__setitem__("value", 8)), "sky-k-idn"),
    ("f13-unit-mA-removed", ej(AUTH, lambda a: a["units"].pop("mA")), "sky-k-idn"),
    ("f14-model-hash-changed", ej(AUTH, lambda a: a["kits"]["sky130A"]["model_files"][0].__setitem__("sha256", "0" * 64)), "sky-k-idn"),
    ("f15-model-file-unlisted", ej(AUTH, lambda a: a["kits"]["ihp-sg13g2"]["model_files"].pop()), "sky-k-idn"),
    ("f16-divide-by-width-false", ej(AUTH, lambda a: a["members"]["gf-k-idn"].__setitem__("divide_by_width", False)), "gf-k-idn"),
    ("f17-between-one-corner", ej(AUTH, lambda a: a["members"]["sky-s-idn"].__setitem__("corners", ["typical"])), "sky-s-idn"),
    ("f18-auth-not-json", raw(AUTH, "{", "{{"), "sky-k-idn"),
    ("f19-line-kinds-empty", ej(REF, lambda d: d.__setitem__("line_kinds", {})), "sky-k-idn"),
    ("f20-fixed-nf-2", ej(AUTH, lambda a: a["kits"]["sky130A"]["devices"]["nmos"]["fixed"].__setitem__("nf", 2)), "sky-k-idn"),
    ("f21-after-a-result-true", ej(REF, lambda d: member(d, "sky-k-idn").__setitem__("after_a_result", True)), "sky-k-idn"),
    ("f22-line-null-device", ej(REF, lambda d: member(d, "sky-k-idn").__setitem__("line", None)), "sky-k-idn"),
    ("f23-match-unit-V", setline("gf-s-match", "unit", "V"), "gf-s-match"),
    ("f24-reference-missing", remove_file(REF), "sky-k-idn"),
    ("f25-manifest-missing", remove_file("env/manifests/sky130A.txt"), "sky-k-idn"),
    ("f26-choice-entry-blank", ej(AUTH, lambda a: a["members"]["sky-k-rpoly"]["w_um"].__setitem__("choice", "")), "sky-k-rpoly"),
    ("f27-corners-typical-only-ring", ej(AUTH, lambda a: a["members"]["sg-s-ring"].__setitem__("corners", ["typical"])), "sg-s-ring"),
    ("f28-kit-quote-line-off", ej(AUTH, lambda a: a["kits"]["sky130A"]["devices"]["nmos"]["kit_quote"].__setitem__("line", 36)), "sky-k-idn"),
    ("f29-measured-negative", setline("sky-s-idn", "measured", -818.07), "sky-s-idn"),
    ("f30-ref-member-dropped", ej(REF, lambda d: d.__setitem__("members", [m for m in d["members"] if m["id"] != "sky-k-idp"])), "sky-k-idn"),
]


def one(kind, base, top):
    tag, change, only = kind
    c = os.path.join(top, tag)
    shutil.copytree(base, c, symlinks=True)
    change(c)
    t0 = time.monotonic()
    p = subprocess.run([sys.executable, "-I", "-B", "reference/gate/check.py", "--work", "reference/gate/stubs/pass_generator.py",
                        "--seed", "20261213", "--only", only], cwd=c, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=1200)
    text = p.stdout.decode("utf-8", "replace")
    lines = text.rstrip("\n").split("\n")
    fails = [x for x in lines if x.startswith("FAIL ")]
    tb = "Traceback (most recent call last)" in text
    if tb:
        err = [x for x in lines if re.match(r"^[A-Za-z_.]*(Error|Exception)\b", x)]
        end = "traceback: " + (err[-1] if err else lines[-1])
    else:
        end = lines[-1]
    kindof = ("a FAIL by name, then a traceback" if fails and tb else "a traceback alone" if tb else
              "a FAIL by name and the run's end" if fails else "no FAIL: the run's end")
    shutil.rmtree(c, ignore_errors=True)
    return tag, only, p.returncode, kindof, end, fails, round(time.monotonic() - t0)


def main():
    top = tempfile.mkdtemp(prefix="gateR-misshapen-")
    base = os.path.join(top, "base")
    shutil.copytree(ROOT, base, symlinks=True, ignore=shutil.ignore_patterns("build", "__pycache__", ".git"))
    try:
        with ThreadPoolExecutor(max_workers=3) as pool:
            out = list(pool.map(lambda k: one(k, base, top), KINDS))
    finally:
        shutil.rmtree(top, ignore_errors=True)
    for tag, only, rc, kindof, end, fails, secs in out:
        print("== %s (--only %s): exit %s, %s; %d s" % (tag, only, rc, kindof, secs))
        print("   ends: %s" % end)
        for f in fails:
            print("   %s" % f[:400])
    print("%d kinds" % len(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
