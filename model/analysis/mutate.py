#!/usr/bin/env python3
"""Break the model on purpose, one change at a time, and show which of parcel M's tests catch it.

    python -I model/analysis/mutate.py [SCRATCH_DIR] [--only NAME,NAME]

Each mutation is applied to a copy of model/ and spec/ under SCRATCH_DIR (a new temporary directory if none is
given), never to the tree. For each it runs the tests named with it and prints how many ran, failed and
errored, and the failing tests' names. A mutation is "caught" only if at least one named test FAILS (an
assertion, not a crash) and the unbroken copy passes the same tests. The tree is not changed.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# name, file, text to find (must occur exactly once), replacement, the test classes that must catch it
MUTATIONS = [
    ("phase drifts from the code", "model/loop.py",
     '"phase_out_ui": phase[:n],', '"phase_out_ui": phase[:n] + 1e-7 * np.arange(n),',
     ["ThePhaseIsWhatTheLoopCommanded"]),
    ("frequency trace 5 percent high", "model/loop.py",
     '"freq_ppm": freq[:n] * (1e6 / (geo.S * W)),', '"freq_ppm": 1.05 * freq[:n] * (1e6 / (geo.S * W)),',
     ["ThePhaseIsWhatTheLoopCommanded"]),
    ("integral gain halved (fast path)", "model/loop.py",
     "fs = np.cumsum(np.concatenate([[f], kf * v]))[1:]", "fs = np.cumsum(np.concatenate([[f], 0.5 * kf * v]))[1:]",
     ["ThePhaseIsWhatTheLoopCommanded"]),
    ("proportional gain halved (both paths)", "model/loop.py",
     "kp = float(config[\"phase_gain\"])", "kp = 0.5 * float(config[\"phase_gain\"])",
     ["ThePhaseIsWhatTheLoopCommanded", "Latency"]),
    ("no saturation", "model/loop.py",
     "f = min(flim, max(-flim, f + kf * v[i]))", "f = f + kf * v[i]",
     ["ThePhaseIsWhatTheLoopCommanded", "Saturation"]),
    ("no saturation, either path", "model/loop.py",
     "if mstep is None and np.abs(fs).max() <= flim:", "if mstep is None:",
     ["ThePhaseIsWhatTheLoopCommanded", "Saturation"]),
    ("code changes one UI off the grid", "model/loop.py",
     "c_ui = np.repeat(upd_codes, U)", "c_ui = np.concatenate([[prev_code], np.repeat(upd_codes, U)[:-1]])",
     ["TheRotatorWorksAtTheOscillatorsFrequency", "ThePhaseIsWhatTheLoopCommanded"]),
    ("the grid is ignored (any update allowed)", "model/loop.py",
     "self.period_ui = int(turn_ui)", "self.period_ui = 1",
     ["TheRotatorWorksAtTheOscillatorsFrequency"]),
    ("one word more latency than asked", "model/loop.py",
     'L = int(config["latency_words"])', 'L = int(config["latency_words"]) + 1',
     ["Latency", "ThePhaseIsWhatTheLoopCommanded"]),
    ("nonlinearity repeats every UI, not every turn", "model/loop.py",
     "frac = np.mod(code, self.steps_per_turn) / float(self.steps_per_turn)", "frac = np.mod(code, self.S) / self.S",
     ["TheRotatorWorksAtTheOscillatorsFrequency"]),
    ("votes summed without their sign (a plain sum)", "model/loop.py",
     "return np.sign(pd.reshape(words, W // g, g).sum(axis=2)).sum(axis=1)", "return pd.reshape(words, W // g, g).sum(axis=2).sum(axis=1)",
     ["TheDecimatorsGain", "ThePhaseIsWhatTheLoopCommanded"]),
    ("largest step per update not enforced", "model/loop.py",
     "want = code + min(mstep, max(-mstep, want - code))", "want = want",
     ["ThePhaseIsWhatTheLoopCommanded", "Saturation"]),
    ("samplers' spacing errors ignored", "model/loop.py",
     "err = err - spacing", "err = err",
     ["ThePhaseIsWhatTheLoopCommanded"]),
    ("de-emphasis tap of the wrong sign", "model/link/transmitter.py",
     "return c0 * s - c1 * prev", "return c0 * s + c1 * prev",
     ["Transmitter", "Chain"]),
    ("channel pole at the bit rate, not half", "model/link/channel.py",
     "return 0.5 * rate_hz / math.sqrt(g2 - 1.0)", "return rate_hz / math.sqrt(g2 - 1.0)",
     ["Channel"]),
    ("pad capacitance doubled in the formula", "model/link/pad.py",
     "den = self.rs + self.rt + s * (self.l + self.rs * self.rt * self.c)", "den = self.rs + self.rt + s * (self.l + 2 * self.rs * self.rt * self.c)",
     ["Pad"]),
    ("bond wire left out of the time-domain pad", "model/link/pad.py",
     "if self.l == 0.0:", "if True:",
     ["Pad"]),
    ("chain drops the de-emphasis", "model/link/chain.py",
     "w = 2.0 * transmitter.waveform(bits, swing_v, deemphasis_db, os)", "w = 2.0 * transmitter.waveform(bits, swing_v, 0.0, os)",
     ["Chain"]),
]


def copy_tree(dst):
    for d in ("model", "spec"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(dst, d),
                        ignore=shutil.ignore_patterns("__pycache__", "controls", "stubs"))


def run_tests(root, classes):
    cmd = [sys.executable, "-I", "-m", "unittest", "discover", "-s", "model/tests", "-t", "."]
    for c in classes:
        cmd += ["-k", c]
    p = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    out = p.stdout + p.stderr
    ran = re.search(r"Ran (\d+) test", out)
    fails = re.findall(r"^FAIL: (\S+) \(([^)]*)\)", out, re.M)
    errs = re.findall(r"^ERROR: (\S+) \(([^)]*)\)", out, re.M)
    return (int(ran.group(1)) if ran else 0), fails, errs, p.returncode


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("scratch", nargs="?")
    ap.add_argument("--only", default=None)
    args = ap.parse_args(argv)
    base = args.scratch or tempfile.mkdtemp(prefix="m-mutate-")
    os.makedirs(base, exist_ok=True)
    clean = os.path.join(base, "clean")
    if os.path.exists(clean):
        shutil.rmtree(clean)
    copy_tree(clean)
    every = sorted({c for m in MUTATIONS for c in m[4]})
    n, fails, errs, code = run_tests(clean, every)
    print("unbroken copy: %d tests ran, %d failed, %d errors" % (n, len(fails), len(errs)))
    if fails or errs or not n:
        print("the unbroken copy does not pass; no mutation can be judged")
        return 1
    only = None if args.only is None else set(args.only.split(","))
    missed = 0
    for i, (name, path, old, new, classes) in enumerate(MUTATIONS):
        if only and str(i + 1) not in only:
            continue
        d = os.path.join(base, "m%02d" % (i + 1))
        if os.path.exists(d):
            shutil.rmtree(d)
        copy_tree(d)
        fp = os.path.join(d, path)
        with open(fp, encoding="utf-8") as f:
            text = f.read()
        if text.count(old) != 1:
            print("%2d %-45s NOT APPLIED: the text occurs %d times" % (i + 1, name, text.count(old)))
            missed += 1
            continue
        with open(fp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text.replace(old, new))
        n, fails, errs, code = run_tests(d, classes)
        caught = bool(fails)
        missed += 0 if caught else 1
        print("%2d %-45s %s: %d ran, %d failed, %d errors; failing: %s" % (
            i + 1, name, "CAUGHT" if caught else "MISSED", n, len(fails), len(errs),
            ", ".join(sorted({t for t, _ in fails})) or "-"))
        sys.stdout.flush()
    print("mutations missed: %d of %d" % (missed, len(MUTATIONS) if not only else len(only)))
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
