#!/usr/bin/env python3
"""Break the model on purpose, one change at a time, and show which of parcel M's tests catch it.

    python -I model/analysis/mutate.py [SCRATCH_DIR] [--only N,N] [--jobs J]

Each mutation is applied to a copy of model/ and spec/ under SCRATCH_DIR (a new temporary directory if none is
given), never to the tree. First the unbroken copy runs every test of model/tests; then, for each mutation, the
copy runs the test classes named with it, and the script prints how many ran, failed and errored, and the
failing tests' names. A mutation is "caught" only if at least one named test FAILS (an assertion, not a crash)
and the unbroken copy passes. A run that errors only, or that does not load (a module that fails to import
runs one test and errors), or that takes more than 30 minutes, counts as missed. The script compares no
counts of tests between the unbroken copy and a broken one.

At the end it prints each test of model/tests that no mutation made fail (with --only, of the mutations
run), and it exits 1 if any mutation was missed or, with every mutation run, any test was never made to fail.
"""
import argparse
import concurrent.futures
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
    # third round: the verifier WPM's three (its B1, B2, B3), then one for each part its finding 12 and the
    # lead's L6 and L7 found touched by no break
    ("WPM B1: fast path's proportional step at the last update", "model/loop.py",
     "first_upd[0] = 1.0", "first_upd[-1] = 1.0",
     ["ThePhaseIsWhatTheLoopCommanded"]),
    ("WPM B2: nonlinearity half its size", "model/loop.py",
     "0.5 * self.inl_pp_steps", "0.25 * self.inl_pp_steps",
     ["TheRotatorWorksAtTheOscillatorsFrequency"]),
    ("WPM B3: offset shift holds the block's first update", "model/loop.py",
     "prev_code = upd_codes[-1]", "prev_code = upd_codes[0]",
     ["ThePhaseIsWhatTheLoopCommanded", "TheRotatorWorksAtTheOscillatorsFrequency"]),
    ("nonlinearity's cycles a turn ignored", "model/loop.py",
     "np.sin(2 * np.pi * self.inl_cycles * frac)", "np.sin(2 * np.pi * frac)",
     ["TheRotatorWorksAtTheOscillatorsFrequency"]),
    ("phase wraps with the code (no turns counted)", "model/loop.py",
     "return code / self.S", "return (np.mod(code, self.steps_per_turn) if self.lane else code) / self.S",
     ["TheRotatorWorksAtTheOscillatorsFrequency", "ThePhaseIsWhatTheLoopCommanded"]),
    ("update_ui ignored (one update a word)", "model/loop.py",
     "U = W if U is None else int(U)", "U = W",
     ["TheSettingFollowsSpread", "ThePhaseIsWhatTheLoopCommanded"]),
    ("random draws not from the seed", "model/loop.py",
     "rng = np.random.default_rng(seed)", "rng = np.random.default_rng()",
     ["TheDraws"]),
    ("boxcar decimator averages", "model/loop.py",
     "return pd.reshape(words, W).sum(axis=1)", "return pd.reshape(words, W).mean(axis=1)",
     ["ThePhaseIsWhatTheLoopCommanded", "TheDecimatorsGain"]),
    ("gain decimator sums", "model/loop.py",
     'return dec["gain"] * pd.reshape(words, W).mean(axis=1)', 'return dec["gain"] * pd.reshape(words, W).sum(axis=1)',
     ["ThePhaseIsWhatTheLoopCommanded"]),
    ("setting's proportional gain past the step limit's reach", "model/setting.json",
     '"phase_gain": 0.02,', '"phase_gain": 0.03,',
     ["Saturation"]),
    ("refusal gone: steps per UI against the divider", "model/loop.py",
     "if abs(S - want) > 1e-9:", "if False:",
     ["TheRotatorWorksAtTheOscillatorsFrequency", "Refusals"]),
    ("refusal gone: steps per UI of 0 or less", "model/loop.py",
     "if not S > 0:", "if False:",
     ["Refusals"]),
    ("refusal gone: n_interleave under 1", "model/loop.py",
     "if n < 1:", "if False:",
     ["Refusals"]),
    ("refusal gone: a divider that does not divide the samplers", "model/loop.py",
     "if d < 1 or n % d:", "if False:",
     ["Refusals"]),
    ("refusal gone: nonlinearity cycles under 1", "model/loop.py",
     "if self.inl_cycles < 1:", "if False:",
     ["Refusals"]),
    ("refusal weakened: an offset of a whole period accepted (WPM-1's place)", "model/loop.py",
     "if not 0 <= self.offset_ui < self.period_ui:", "if not 0 <= self.offset_ui <= self.period_ui:",
     ["Refusals"]),
    ("refusal weakened: a negative offset accepted", "model/loop.py",
     "if not 0 <= self.offset_ui < self.period_ui:", "if not self.offset_ui < self.period_ui:",
     ["Refusals"]),
    ("refusal gone: spacing of other than one entry a sampler", "model/loop.py",
     "if len(sp) != n:", "if False:",
     ["Refusals"]),
    ("refusal gone: word or update under 1", "model/loop.py",
     "if W < 1 or U < 1:", "if False:",
     ["Refusals"]),
    ("update_ui 0 read as the word (the first round's reading)", "model/loop.py",
     "U = W if U is None else int(U)", "U = int(U or W)",
     ["Refusals"]),
    ("refusal gone: latency under 1", "model/loop.py",
     "if L < 1:", "if False:",
     ["Refusals"]),
    ("refusal gone: a step limit under 1", "model/loop.py",
     "if mstep is not None and mstep < 1:", "if False:",
     ["Refusals"]),
    ("refusal gone: a lane with no step limit", "model/loop.py",
     "if geo.lane and mstep is None:", "if False:",
     ["Refusals"]),
    ("refusal gone: a step limit of a whole turn", "model/loop.py",
     "if geo.lane and mstep is not None and mstep >= geo.steps_per_turn:", "if False:",
     ["Refusals"]),
    ("refusal gone: an update interval that does not divide the word", "model/loop.py",
     "if W % U:", "if False:",
     ["Refusals"]),
    ("refusal gone: an update off the oscillator's grid", "model/loop.py",
     "if U % geo.period_ui:", "if False:",
     ["TheRotatorWorksAtTheOscillatorsFrequency", "Refusals"]),
    ("refusal gone: a word not whole sampler cycles", "model/loop.py",
     "if W % geo.n_interleave:", "if False:",
     ["Refusals"]),
    ("refusal gone: a vote group under 1 or not dividing the word", "model/loop.py",
     'if dec["kind"] == "vote" and (int(dec["group_ui"]) < 1 or W % int(dec["group_ui"])):', "if False:",
     ["Refusals"]),
    ("refusal gone: an unknown detector kind", "model/loop.py",
     'if not bang and det["kind"] != "linear":', "if False:",
     ["Refusals"]),
    ("an unknown decimation kind taken as a boxcar", "model/loop.py",
     'raise ValueError("decimation kind not known: %r" % kind)', "return pd.reshape(words, W).sum(axis=1)",
     ["Refusals"]),
    ("refusal gone: an input of more than one dimension", "model/loop.py",
     "if x.ndim != 1:", "if False:",
     ["Refusals"]),
    ("bond wire's inductance a tenth of the targets file's", "model/link/pad.py",
     'pm["bond_inductance_nh"]["value"] * 1e-9', 'pm["bond_inductance_nh"]["value"] * 1e-10',
     ["Pad"]),
    ("waveform's samples not held a bit (tiled)", "model/link/transmitter.py",
     "return np.repeat(levels(bits, swing_v, deemphasis_db), os)", "return np.tile(levels(bits, swing_v, deemphasis_db), os)",
     ["Transmitter"]),
    ("PRBS7 of another polynomial of period 127 (x^7 + x^4 + 1)", "model/link/chain.py",
     "b = ((s >> 6) ^ (s >> 5)) & 1", "b = ((s >> 6) ^ (s >> 2)) & 1",
     ["Chain"]),
    # a break of the test file itself, for the one test that guards the tests: a group of refusal cases that
    # no test walks
    ("a group of refusal cases no test walks (the test file)", "model/tests/test_loop.py",
     '    "input": [', '    "unwalked": [],\n    "input": [',
     ["Refusals"]),
    # parts of loop.py that no break above touches, by a reading of the list above against loop.py
    ("offset shift holds the block's first register", "model/loop.py",
     "prev_freq = upd_freq[-1]", "prev_freq = upd_freq[0]",
     ["ThePhaseIsWhatTheLoopCommanded"]),
    ("the word's frequency step all at its first update", "model/loop.py",
     "ramp = np.full(M, 1.0 / M)", "ramp = first_upd.copy()",
     ["ThePhaseIsWhatTheLoopCommanded"]),
    ("linear detector's gain doubled", "model/loop.py",
     'pd = float(det["gain_per_ui"]) * err', 'pd = 2.0 * float(det["gain_per_ui"]) * err',
     ["ThePhaseIsWhatTheLoopCommanded"]),
    ("random jitter twice the size asked", "model/loop.py",
     "noise = rng.standard_normal(m) * sigma", "noise = rng.standard_normal(m) * (2 * sigma)",
     ["TheDecimatorsGain"]),
    ("transitions twice as dense as asked", "model/loop.py",
     "trans = rng.random(m) < dens", "trans = rng.random(m) < min(1.0, 2 * dens)",
     ["TheDecimatorsGain"]),
    # The pad's capacitance read one part in a million high: nothing but the relative check of q.c can see it
    # (the pole's 0.06 dB and the time domain's 1 percent are far wider).
    ("pad's capacitance one part in a million high", "model/link/pad.py",
     "return cls(c * 1e-12, ", "return cls(c * 1.000001e-12, ",
     ["Pad"]),
]

TIMEOUT_S = 1800


def copy_tree(dst):
    for d in ("model", "spec"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(dst, d),
                        ignore=shutil.ignore_patterns("__pycache__", "controls", "stubs"))


def test_key(name, ident):
    """Class.test from unittest's "test_x (package.module.Class.test_x)" (or "(package.module.Class)")."""
    if ident.endswith("." + name):
        ident = ident[:-len(name) - 1]
    return "%s.%s" % (ident.rsplit(".", 1)[-1], name)


def run_tests(root, classes, verbose=False):
    cmd = [sys.executable, "-I", "-m", "unittest", "discover", "-s", "model/tests", "-t", "."]
    if verbose:
        cmd.append("-v")
    for c in classes:
        cmd += ["-k", c]
    try:
        p = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return 0, [], [], None, set()
    out = p.stdout + p.stderr
    ran = re.search(r"Ran (\d+) test", out)
    fails = re.findall(r"^FAIL: (\S+) \(([^)]*)\)", out, re.M)
    errs = re.findall(r"^ERROR: (\S+) \(([^)]*)\)", out, re.M)
    names = {test_key(t, i) for t, i in re.findall(r"^(test\w*) \(([^)]*)\)", out, re.M)}
    return (int(ran.group(1)) if ran else 0), fails, errs, p.returncode, names


def one(base, i):
    name, path, old, new, classes = MUTATIONS[i]
    d = os.path.join(base, "m%02d" % (i + 1))
    if os.path.exists(d):
        shutil.rmtree(d)
    copy_tree(d)
    fp = os.path.join(d, path)
    with open(fp, encoding="utf-8") as f:
        text = f.read()
    if text.count(old) != 1:
        return i, "NOT APPLIED: the text occurs %d times" % text.count(old), False, set()
    with open(fp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace(old, new))
    n, fails, errs, code, _ = run_tests(d, classes)
    if code is None:
        return i, "MISSED: TIMED OUT after %d s" % TIMEOUT_S, False, set()
    failed = {test_key(t, ident) for t, ident in fails}
    caught = bool(fails)
    line = "%s: %d ran, %d failing (%d failures, a subtest's counted apart), %d errors; failing: %s" % (
        "CAUGHT" if caught else "MISSED", n, len(failed), len(fails), len(errs), ", ".join(sorted(failed)) or "-")
    return i, line, caught, failed


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("scratch", nargs="?")
    ap.add_argument("--only", default=None, help="mutation numbers, comma-separated")
    ap.add_argument("--jobs", type=int, default=1)
    args = ap.parse_args(argv)
    base = args.scratch or tempfile.mkdtemp(prefix="m-mutate-")
    os.makedirs(base, exist_ok=True)
    clean = os.path.join(base, "clean")
    if os.path.exists(clean):
        shutil.rmtree(clean)
    copy_tree(clean)
    n, fails, errs, code, every_test = run_tests(clean, [], verbose=True)
    print("unbroken copy: %d tests ran, %d failed, %d errors (every test of model/tests)" % (n, len(fails), len(errs)))
    if fails or errs or not n or code is None:
        print("the unbroken copy does not pass; no mutation can be judged")
        return 1
    print("mutations: %d" % len(MUTATIONS))
    sys.stdout.flush()
    picked = range(len(MUTATIONS)) if args.only is None else [int(k) - 1 for k in args.only.split(",")]
    missed = 0
    made_to_fail = set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        for i, line, caught, failed in pool.map(lambda k: one(base, k), picked):
            missed += 0 if caught else 1
            made_to_fail |= failed
            print("%2d %-62s %s" % (i + 1, MUTATIONS[i][0], line))
            sys.stdout.flush()
    print("mutations missed: %d of %d" % (missed, len(picked)))
    never = sorted(every_test - made_to_fail)
    print("tests of model/tests that no mutation run here made fail: %d of %d%s" % (
        len(never), len(every_test), "" if args.only is None else " (only some mutations were run)"))
    for t in never:
        print("    " + t)
    return 1 if missed or (args.only is None and never) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
