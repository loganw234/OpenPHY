"""The break harness of parcel X's tests: each break changes one thing in a copy of calib/, the tests are run on the
copy, and the break counts as caught only if a test FAILS by its own assertion (an error does not count).

    python -I env/run -- python3 -I -B calib/tests/breaks.py [--only ID,ID]

The copy is made under the system's temporary directory (never in the tree): calib/'s own files copied, and links
to the tree's calib/gate, sim and third_party beside them, removed at the end. A run with no break must pass first.
Prints one line per break and the count caught of tried.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CALIB = os.path.dirname(HERE)
ROOT = os.path.dirname(CALIB)
OWN = ["flow.py", "ring.py", "compare.py", "passed.json", "ring_sim.json"]

BREAKS = [
    ("F1", "flow.py", "the substrate is not written as node 0",
     '        if x in substrate:\n            return "0"', '        if x in substrate:\n            return x'),
    ("F2", "flow.py", "a ';' comment is not cut",
     '        if ";" in s:\n', '        if False:\n'),
    ("F3", "flow.py", "a card of value 0 is not dropped",
     "            if is_zero(v):\n", "            if False:\n"),
    ("F4", "flow.py", "a card joining a node to itself is not dropped",
     "            if a.lower() == b.lower():\n", "            if False:\n"),
    ("F5", "flow.py", "the letters after a value's scale are not cut",
     "            if m and m.group(3):\n", "            if False:\n"),
    ("F6", "flow.py", "a negative card is dropped, not passed on for the gate to refuse",
     "            if is_zero(v):\n", '            if is_zero(v) or v.startswith("-"):\n'),
    ("F7", "flow.py", "a node name the allow-list does not take is not renamed",
     "        if PLAIN.match(x):\n            return x", "        if True:\n            return x"),
    ("F8", "flow.py", "a copy that does not keep its file's name is taken",
     "        if os.path.basename(k) != os.path.basename(v):\n", "        if False:\n"),
    ("F9", "flow.py", "the handed copy is ignored and the kit's own file read",
     "            target = replace.get(os.path.normpath(path), path)\n            if target != path:\n                used.add(os.path.normpath(path))",
     "            target = path\n            if os.path.normpath(path) in replace:\n                used.add(os.path.normpath(path))"),
    ("F10", "flow.py", "a replacement for a file Magic does not read is ignored",
     "        if unused:\n", "        if False:\n"),
    ("F11", "flow.py", "the directory of links is left behind",
     "        shutil.rmtree(links, ignore_errors=True)", "        pass"),
    ("F12", "flow.py", "KLayout-PEX offered on sky130A as well",
     'OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A")]', 'OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A"), ("kpex", "sky130A")]'),
    ("F13", "flow.py", "Magic on sky130A no longer offered",
     'OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A")]', 'OFFERED = [("magic", "ihp-sg13g2")]'),
    ("F14", "flow.py", "every file Magic reads named as an extraction file",
     "        return [p for _, p in magic_files(kit) if has_extract_section(p)]", "        return [p for _, p in magic_files(kit)]"),
    ("F15", "flow.py", "every value written 1.1 times what the extractor gave",
     '            cards.append(" ".join([t[0], a, b, v]))',
     '            cards.append(" ".join([t[0], a, b, repr(float(VALUE.match(v).group(1)) * 1.1) + (VALUE.match(v).group(2) or "")]))'),
    ("F16", "flow.py", "the ports in another order than the labels'",
     "        raise FlowFault(\"the cell '%s' has no label, so its netlist would have no port\" % cell)\n    return out",
     "        raise FlowFault(\"the cell '%s' has no label, so its netlist would have no port\" % cell)\n    return sorted(out, reverse=True)"),
    ("F17", "flow.py", "the version text the flow gives changed",
     '    return "magic " + last_line_out([program("magic"), "--version"], 60)',
     '    return "magic " + last_line_out([program("magic"), "--version"], 60) + " (PX)"'),
    ("F18", "flow.py", "a cell with no label let through",
     "    if not out:\n        raise FlowFault(\"the cell '%s' has no label", "    if False:\n        raise FlowFault(\"the cell '%s' has no label"),
    ("R1", "ring.py", "clksel one less than the design's (tap = clksel - 1)",
     "        out.append((n, k + 2))", "        out.append((n, k + 1))"),
    ("R2", "ring.py", "predict takes a kept simulation of another deck",
     '        if r["body_sha256"] != b["body_sha256"]:\n', "        if False:\n"),
    ("R3", "ring.py", "predict takes kept simulations of another netlist",
     '    if rec.get("netlist_sha256") != sha:\n', "    if False:\n"),
    ("R4", "ring.py", "the reset released from the start (rst_n high at the operating point)",
     '            level[p] = "PULSE(0 %g %g 50p 50p 1 2)" % (vdd, RISE_AT_S)', '            level[p] = "DC %g" % vdd'),
    ("R5", "ring.py", "the loads on the cone's nets left out",
     "    loads = sorted(i for i, t in enumerate(tx) if i not in cone_tx and nets.find(t[2]) in cone)", "    loads = []"),
    ("R6", "ring.py", "the measured fit written as the prediction",
     '        periods[str(tap)] = r["period_s"]', "        periods[str(tap)] = (0.240 * tap + 4.19) * 1e-9"),
    ("R7", "ring.py", "a tap with no kept simulation skipped, not refused",
     '        if r is None:\n            raise RingFault("tap %d was not simulated" % tap)', "        if r is None:\n            continue"),
    ("R8", "ring.py", "the period taken one cycle early (t3 - t2)",
     '"period_s": m["t4"] - m["t3"],', '"period_s": m["t3"] - m["t2"],'),
    ("P1", "passed.json", "sky130A claimed 'passed' where the gate finds 'passed, coupling unchecked'",
     '   "result": "passed, coupling unchecked",', '   "result": "passed",'),
    ("P2", "passed.json", "another version given for Magic on SG13G2",
     '   "kit": "ihp-sg13g2",\n   "result": "passed",\n   "version": "magic 8.3.706",',
     '   "kit": "ihp-sg13g2",\n   "result": "passed",\n   "version": "magic 8.3.705",'),
    ("C1", "compare.py", "the effective resistance taken as the sum of the resistors",
     '    """Nodal analysis: 1 A into a, b held at 0. Plain Gaussian elimination (small networks)."""\n',
     '    """Nodal analysis: 1 A into a, b held at 0. Plain Gaussian elimination (small networks)."""\n    if {a, b} <= {n for x, y, _ in res for n in (x, y)}:\n        return sum(r for _, _, r in res)\n'),
    ("C2", "compare.py", "the ITF's stack read from the trench's foot, not the field oxide's",
     "    start = diff[0] + 1 ", "    start = diff[0] - 1 "),
]


def make_copy(top):
    calib = os.path.join(top, "calib")
    os.makedirs(os.path.join(calib, "tests"))
    for name in OWN:
        shutil.copyfile(os.path.join(CALIB, name), os.path.join(calib, name))
    for name in os.listdir(HERE):
        if name.endswith(".py"):
            shutil.copyfile(os.path.join(HERE, name), os.path.join(calib, "tests", name))
    os.symlink(os.path.join(CALIB, "gate"), os.path.join(calib, "gate"))
    for name in ("sim", "third_party"):
        os.symlink(os.path.join(ROOT, name), os.path.join(top, name))
    return calib


def run_tests(calib):
    out = os.path.join(calib, "result.json")
    if os.path.exists(out):
        os.remove(out)
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(calib, "tests", "run.py"), "--json", out], cwd=calib,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1800)
    if not os.path.isfile(out):
        return None, p.stdout.decode("utf-8", "replace")
    with io.open(out, encoding="utf-8") as f:
        return json.load(f), p.stdout.decode("utf-8", "replace")


def main(argv):
    only = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None
    top = tempfile.mkdtemp(prefix="pxbreaks-")
    rows = []
    try:
        calib = make_copy(top)
        base, log = run_tests(calib)
        if base is None or base["failures"] or base["errors"]:
            print(log[-4000:])
            print("the tests do not pass on the copy with no break: no break is tried")
            return 1
        print("no break: %d tests, all pass (%d skipped)" % (base["tests"], len(base["skipped"])))
        for bid, name, what, old, new in BREAKS:
            if only and bid not in only:
                continue
            src = os.path.join(CALIB, name)
            with io.open(src, encoding="utf-8", newline="") as f:
                text = f.read()
            n = text.count(old)
            if n != 1:
                rows.append((bid, what, "NOT APPLIED (the text to change is found %d times)" % n, [], []))
                print("%-4s NOT APPLIED: %s (found %d times)" % (bid, what, n))
                continue
            with io.open(os.path.join(calib, name), "w", encoding="utf-8", newline="") as f:
                f.write(text.replace(old, new))
            res, log = run_tests(calib)
            shutil.copyfile(src, os.path.join(calib, name))
            if res is None:
                rows.append((bid, what, "not caught (the run gave no result)", [], []))
                print("%-4s not caught: %s (no result)\n%s" % (bid, what, log[-1500:]))
                continue
            caught = bool(res["failures"])
            rows.append((bid, what, "caught" if caught else "not caught", res["failures"], res["errors"]))
            print("%-4s %-10s %s | failed: %s | errors: %s" % (bid, "caught" if caught else "NOT CAUGHT", what,
                                                              ", ".join(t.split(".")[-1] for t in res["failures"]) or "none",
                                                              ", ".join(t.split(".")[-1] for t in res["errors"]) or "none"))
            sys.stdout.flush()
    finally:
        shutil.rmtree(top, ignore_errors=True)
    tried = [r for r in rows if not r[2].startswith("NOT APPLIED")]
    print("PX breaks: %d caught of %d tried (%d not applied)" % (sum(1 for r in tried if r[2] == "caught"), len(tried), len(rows) - len(tried)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
