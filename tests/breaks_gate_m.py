#!/usr/bin/env python3
"""Deliberate breaks of gate M's checker, and whether tests/test_gate_m.py catches each.

    python -I tests/breaks_gate_m.py                  every break, six at a time
    python -I tests/breaks_gate_m.py --jobs 8         eight at a time
    python -I tests/breaks_gate_m.py --only "NAME" --only "NAME"
                                                      the breaks named, each by its whole name (a name may hold a
                                                      comma); a name that is no break's stops the harness
    python -I tests/breaks_gate_m.py --tree DIR       break the checker of another tree (a break whose text is not
                                                      in that checker is said so, and the run is then no success)
    python -I tests/breaks_gate_m.py --list           check that every break's text is found once, and stop
    python -I tests/breaks_gate_m.py --quick          run the fast tests first, and the slow ones (the whole-tree
                                                      test and check 3b's) only where no fast test catches the
                                                      break; a line then names the fast tests that catch it only
    python -I tests/breaks_gate_m.py --part 0:56      the breaks of the list from 0 up to 56
    python -I tests/breaks_gate_m.py --out FILE       each line also written to FILE (under build/ through env/run)

On the desktop it is not run: it is run in the image on aibox, at most two at a time (the lead, 2026-12-10):
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tests/breaks_gate_m.py --jobs 2 --quick --out build/breaks.txt

It is not a test that the one command runs (its name does not match test*.py): one pass takes about as long as
the test file takes, once for each break, and it is run by hand when the checker or its tests change.

Each break is an exact replacement of text that must be found once in model/gate/check.py, or, where the break
names another file, in that file (the harness's own breaks are of this file). For each, the files the tests need
(model/gate/, spec/, tests/__init__.py, tests/test_gate_m.py, tests/breaks_gate_m.py) are copied to a new
temporary folder, the break is made there, and tests/test_gate_m.py is run there. The tree's own files are never
changed. The files are copied once, when the run starts, so the tree may be edited while it runs.

The tests are first run on an unbroken copy. Every test must pass there (or be skipped), or no line below means
anything: the harness then names each test that did not pass, with the first line of what it reported, and
stops. A break is CAUGHT only when a test that passed on the unbroken copy fails or errs, by name, on the broken
one; the line names those tests and says of each whether it failed or erred. A broken copy whose tests stop
without naming such a test (the process ended, a test that was skipped unbroken now fails) is NOT CAUGHT.
A run in which no break was chosen, or one was not applied, is not a success. (Until 2026-12-10 any non-zero
exit counted as caught, --only split names at commas, and a choice of nothing ran nothing and exited 0: the
verifier WM3 found those, its finding 5.)

Every place in check.py that decides a verdict is meant to have a break here: each comparison against a line,
each figure taken from authority.json or spec/targets.json, each all() or any(), each slice that says which part
of a run counts, each guard that refuses. Where a clause cannot be broken without another clause catching the
same model (it is implied by another), that is said below, beside the break that would have been its own.
"""
import argparse
import concurrent.futures
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKER = "model/gate/check.py"
HARNESS = "tests/breaks_gate_m.py"
# The mark a test puts on a failure it made of an error it caught (tests/test_gate_m.py holds the same words): such a
# failure is told as "turned" and counted with the errors, never as a catch by the test's own assertion (GM9, the
# lead's section F, after the verifier WM8).
TURNED = "AN ERROR, TURNED INTO A FAILURE"

# (name, text found once in the file, what it becomes[, the file, from the tree's root, if not the checker])
BREAKS = [
    # --- the gate's own rules: one escaping printer, everything read before the model, a verdict from the count
    ("say: lines not escaped",
     '''    print(shown(line))''', '''    print(line)'''),
    ("say: results not counted",
     '''        LINES.append((mark, name))''', '''        pass'''),
    ("model said: printed past say",
     '''            say(None, None, "        model said: %s" % line)''', '''            print("        model said: %s" % line)'''),
    ("head line printed past say",
     '''    say(None, None, "gate M  model: %s"''', '''    print("gate M  model: %s"'''),
    ("unexpected error not caught in the gate's words",
     '''    except Exception as exc:''', '''    except ZeroDivisionError as exc:'''),
    ("process not closed before the model",
     '''    keep_out()               # before''', '''    pass                     # before'''),
    ("readings read after the model exists",
     '''            for name in auth["jitter_tolerance"]["readings"]:''', '''            for name in []:'''),
    ("setting read again after the model exists",
     '''            heard_in("3b", check_3b, model, auth, lines, targets, setting, widths)''', '''            heard_in("3b", check_3b, model, auth, lines, targets, read_json(setting_path), widths)'''),
    ("a result with no key is not refused",
     '''            if key not in out:''', '''            if False:'''),
    ("a result of the wrong length is not refused",
     '''            if arr.shape != phase_in.shape:''', '''            if False:'''),
    ("a result that is not finite is not refused",
     '''            if not np.all(np.isfinite(arr)):''', '''            if False:'''),
    ("a model's error is not the gate's stop",
     '''        if not head["ok"]:
            self.close()
            raise SystemExit("the model raised %s" % told(head))''', '''        if False:
            pass'''),
    ("failures not counted",
     '''    fails = sum(1 for m, _ in LINES if m == "FAIL")''', '''    fails = 0'''),
    ("no pass ignored",
     '''    if fails or nopass:''', '''    if fails:'''),
    ("a part run given a pass",
     '''    if only != ORDER:''', '''    if False:'''),
    ("a setting named that is not the paper's is taken",
     '''    if len(found) != 1:''', '''    if False:'''),
    # --- 1a and 1c
    ("1a: crossing at -6 dB (VD)",
     '''        if db[j] >= -3.0103 > db[j + 1]:
            t = (db[j] + 3.0103) / (db[j] - db[j + 1])''', '''        if db[j] >= -6.0206 > db[j + 1]:
            t = (db[j] + 6.0206) / (db[j] - db[j + 1])'''),
    ("1a: no inverted run (VD)",
     '''    return abs(np.dot((yp - ym)[settle:], w)) / abs(np.dot(2 * x[settle:], w))''',
     '''    return abs(np.dot(yp[settle:], w)) / abs(np.dot(x[settle:], w))'''),
    ("1a: peaking without the parabola (VD)",
     '''        peak = b - 0.25 * (a - c) * off''', '''        peak = b'''),
    ("1a: tone counted from its start",
     '''ch["ui_a_run"], seed + i, ch["settle_ui"]) for i, f in enumerate(freqs)])''', '''ch["ui_a_run"], seed + i, 0) for i, f in enumerate(freqs)])'''),
    ("1a: tone ten times the authority's",
     '''gain_at(model, config, f, ui_s, ch["tone_ui_peak"],''', '''gain_at(model, config, f, ui_s, 10 * ch["tone_ui_peak"],'''),
    ("1a: one seed for every point",
     '''ch["ui_a_run"], seed + i, ch["settle_ui"])''', '''ch["ui_a_run"], seed, ch["settle_ui"])'''),
    ("1a: bandwidth not held",
     '''        good = abs(d_db) <= lines["transfer_peaking_within_db"] and abs(d_bw) <= lines["transfer_bandwidth_within_percent"]''',
     '''        good = abs(d_db) <= lines["transfer_peaking_within_db"]'''),
    ("1a: peaking line doubled",
     '''        good = abs(d_db) <= lines["transfer_peaking_within_db"] and''', '''        good = abs(d_db) <= 2 * lines["transfer_peaking_within_db"] and'''),
    ("1a: two settings of three",
     '''    for i, st in enumerate(loop["settings"]):''', '''    for i, st in enumerate(loop["settings"][:2]):'''),
    ("1a: one seed for every setting",
     '''ch["seed_1a"]["first"] + ch["seed_1a"]["per_setting"] * i''', '''ch["seed_1a"]["first"]'''),
    ("1c: latency not changed",
     '''latency_words=own["latency_times"] * loop["config"]["latency_words"])''', '''latency_words=loop["config"]["latency_words"])'''),
    ("1c: the middle setting written in",
     '''    st = setting_named(auth, own["setting"])''', '''    st = loop["settings"][1]'''),
    # (GM5: as first written, this break only added "or math.isnan(bw)", which unread() makes unreachable, and no
    # test could catch it; the run of 2026-12-10 10:20 said NOT CAUGHT. It now makes 1c as it was before GM5 whole:
    # the bandwidth not tested for being finite, and a bandwidth that is not a number taken for a miss.)
    ("1c: no crossing taken for a miss (as before GM5)",
     '''[("the peaking", pk), ("the bandwidth", bw)]):
        return
    d_db = pk - st["peaking_db"]
    d_bw = 100.0 * (bw / 1e6 / st["bandwidth_mhz"] - 1.0)
    missed = abs(d_db) > lines["transfer_peaking_within_db"] or abs(d_bw) > lines["transfer_bandwidth_within_percent"]
''', '''[("the peaking", pk)]):
        return
    d_db = pk - st["peaking_db"]
    d_bw = 100.0 * (bw / 1e6 / st["bandwidth_mhz"] - 1.0)
    missed = abs(d_db) > lines["transfer_peaking_within_db"] or abs(d_bw) > lines["transfer_bandwidth_within_percent"] or math.isnan(bw)
'''),
    # --- 1b
    ("1b: Gaussian at twice the jitter (VD)",
     '''    sigma, dens = config["random_jitter_ui_rms"], config["transition_density"]''',
     '''    sigma, dens = 2 * config["random_jitter_ui_rms"], config["transition_density"]'''),
    ("1b: every bit time a transition",
     '''    sigma, dens = config["random_jitter_ui_rms"], config["transition_density"]''',
     '''    sigma, dens = config["random_jitter_ui_rms"], 1.0'''),
    ("1b: sampler at 0.4 UI from the edge",
     '''            tot += n * (0.5 * math.erfc((0.5 - e) / sigma / r2) + 0.5 * math.erfc((0.5 + e) / sigma / r2))''',
     '''            tot += n * (0.5 * math.erfc((0.4 - e) / sigma / r2) + 0.5 * math.erfc((0.4 + e) / sigma / r2))'''),
    ("1b: the search turned the wrong way",
     '''        if bad(mid):
            hi = mid
        else:
            lo = mid''', '''        if bad(mid):
            lo = mid
        else:
            hi = mid'''),
    ("1b: counted from the tone's start",
     '''        return ber_of((x - y)[settle:], sigma''', '''        return ber_of((x - y), sigma'''),
    ("1b: tone at full size from the start",
     '''    rise = np.where(k < settle, 0.5 - 0.5 * np.cos(np.pi * k / settle), 1.0)''', '''    rise = np.ones(n)'''),
    ("1b: settling one period",
     '''math.ceil(ch["settle_periods"] * per)''', '''math.ceil(per)'''),
    ("1b: a figure at the search's edge taken",
     '''            if mine in edges:''', '''            if False:'''),
    ("1b: readings a factor apart still gated",
     '''            if spread_r > factor:''', '''            if False:'''),
    ("1b: inside the factor of one reading enough",
     '''            elif all(1.0 / factor <= r <= factor for r in ratios):''', '''            elif any(1.0 / factor <= r <= factor for r in ratios):'''),
    ("1b: no lower bound",
     '''            elif all(1.0 / factor <= r <= factor for r in ratios):''', '''            elif all(0.0 <= r <= factor for r in ratios):'''),
    ("1b: only points above twice the bandwidth gated",
     '''            if f_khz * 1e-3 <= st["bandwidth_mhz"]:''', '''            if f_khz * 1e-3 <= 2 * st["bandwidth_mhz"]:'''),
    ("1b: readings of unequal length taken",
     '''        if any(len(p) != n for p in pts):''', '''        if False:'''),
    ("1b: error ratio of 1e-6",
     '''            mine = tolerance(model, cfg, f_khz * 1e3, ui_s, jt["bit_error_ratio"], ch)''', '''            mine = tolerance(model, cfg, f_khz * 1e3, ui_s, 1e-6, ch)'''),
    # --- 2 (a clause not broken here is implied by another: below the limit the slope's own line by the
    # held-lock line, since a slope 1 percent off moves the error 6.75 UI over the half counted; the trace's
    # sign, past the limit, by the window line; and loss of lock at 3000 ppm by the slope's band)
    ("2: counted from the run's start",
     '''    half = counted_from(n, auth)''', '''    half = 0'''),
    ("2: window line doubled",
     '''        tied = float(np.abs(gap).max()) <= reach + slack''', '''        tied = float(np.abs(gap).max()) <= 2 * (reach + slack)'''),
    ("2: trace never past the limit not held",
     '''        capped = top <= limit * (1.0 + tol)''', '''        capped = True'''),
    ("2: trace below the limit not held to the offset",
     '''abs(slope / ppm - 1) <= tol and abs(trace / ppm - 1) <= tol and tied and capped''', '''abs(slope / ppm - 1) <= tol and tied and capped'''),
    ("2: trace past the limit not held to it",
     '''abs(slope / ppm - 1) <= tol and abs(abs(trace) / limit - 1) <= tol and trace * ppm > 0 and tied''', '''abs(slope / ppm - 1) <= tol and trace * ppm > 0 and tied'''),
    ("2: steady error's sign not held",
     '''                    and capped and mean * ppm > 0 and abs(off)''', '''                    and capped and abs(off)'''),
    ("2: steady error line doubled",
     '''abs(off) <= lines["steady_error_within_percent"])''', '''abs(off) <= 2 * lines["steady_error_within_percent"])'''),
    ("2: lost lock without the trace at the limit",
     '''            good = (worst > lost_over and abs(top / limit - 1) <= tol and tied''', '''            good = (worst > lost_over and tied'''),
    ("2: lost lock with no upper bound on the slope",
     '''limit - reach - slack <= abs(slope) <= limit + reach + slack)''', '''limit - reach - slack <= abs(slope))'''),
    ("2: lost lock with no lower bound on the slope",
     '''limit - reach - slack <= abs(slope) <= limit + reach + slack)''', '''abs(slope) <= limit + reach + slack)'''),
    ("2: no regime for the proportional path",
     '''        elif abs(ppm) < limit + reach:''', '''        elif abs(ppm) < limit:'''),
    ("2: two offsets of four",
     '''    for ppm in ch["offsets_ppm"]:''', '''    for ppm in ch["offsets_ppm"][:2]:'''),
    ("2: one window over the whole half",
     '''    win = ch["check_2"]["window_words"] * W''', '''    win = (n - half) // 1'''),
    ("2: the proportional path's reach doubled",
     '''    reach = cfg["phase_gain"] * votes / (S * W) * 1e6''', '''    reach = 2 * cfg["phase_gain"] * votes / (S * W) * 1e6'''),
    ("2: the middle setting written in",
     '''setting_named(auth, ch["check_2"]["setting"])["freq_gain"]''', '''loop["settings"][1]["freq_gain"]'''),
    ("2: vote counted without the jitter's spread",
     '''    p = 0.5 * math.erfc(-err_ui / sigma / math.sqrt(2.0))''', '''    p = 0.5 * math.erfc(-err_ui / sigma)'''),
    ("2: a tie in the vote counted as a vote",
     '''    return sum(pr * (1 if s > 0 else -1 if s < 0 else 0) for s, pr in dist.items())''', '''    return sum(pr * (1 if s >= 0 else -1) for s, pr in dist.items())'''),
    # --- 3a
    ("3a: counted from the run's start",
     '''        got = float((x - y)[counted_from(n, auth):].mean())''', '''        got = float((x - y).mean())'''),
    ("3a: closed form without one word",
     '''    want = a_ui * W * W / (K * st["freq_gain"])
        off = ''', '''    want = a_ui * W / (K * st["freq_gain"])
        off = '''),
    ("3a: ramp twice as steep",
     '''    x = 0.5 * a_ui * k * k''', '''    x = a_ui * k * k'''),
    ("3a: ramp written in",
     '''    slope_ppm_us = auth["gate_choices"]["ramp_ppm_per_us"]''', '''    slope_ppm_us = 100.0'''),
    ("3a: line doubled",
     '''        good = abs(off) <= lines["ramp_error_within_percent"]''', '''        good = abs(off) <= 2 * lines["ramp_error_within_percent"]'''),
    ("3a: the paper's decimation, not the linear model's",
     '''detector=loop["linear"]["detector"], decimation=loop["linear"]["decimation"])''', '''detector=loop["linear"]["detector"], decimation=loop["config"]["decimation"])'''),
    ("3a: two settings of three",
     '''        if st["name"] not in ch["settings"]:''', '''        if st["name"] not in ch["settings"][1:]:'''),
    # --- 3b
    ("3b: counted from UI 0 (VD)",
     '''    k0 = int(k0)''', '''    k0 = 0'''),
    ("3b: skip not given by the authority",
     '''        ons.append(follow(x, y, ui_s, rate, ch["skip_periods"], ch["bins"]))''', '''        ons.append(follow(x, y, ui_s, rate, 0, ch["bins"]))'''),
    ("3b: tracking lines held on any seed",
     '''        say(mark(all(flags)), "3b", "%s, %s, %s: repeating''', '''        say(mark(any(flags)), "3b", "%s, %s, %s: repeating'''),
    ("3b: spread-off line held on any seed",
     '''    say(mark(all(flags)), "3b", "%s, spread off''', '''    say(mark(any(flags)), "3b", "%s, spread off'''),
    ("3b: control held on any seed",
     '''        say(mark(all(flags)), "3b", "control, %s''', '''        say(mark(any(flags)), "3b", "control, %s'''),
    ("3b: repeating error not held",
     '''            flags = [o["systematic"] <= line_sys and o["worst"] <= line_worst and readable(o) for o in ons]''', '''            flags = [o["worst"] <= line_worst and readable(o) for o in ons]'''),
    ("3b: worst-error line doubled",
     '''    line_worst = 0.5 * (step''', '''    line_worst = 1.0 * (step'''),
    ("3b: spread-off line with two rotator steps",
     '''    line_off = step + lines["loop_dither_ui_pp"]''', '''    line_off = 2 * step + lines["loop_dither_ui_pp"]'''),
    ("3b: control not held",
     '''            flags = [f["worst"] < o["worst"] and readable(o) and readable(f) for o, f in zip(ons, offs)]''', '''            flags = [True for o, f in zip(ons, offs)]'''),
    ("3b: the budget's level only reported",
     '''        (assumed, "incoming jitter and the receiver's own, %.4f UI rms" % assumed, True),''',
     '''        (assumed, "incoming jitter and the receiver's own, %.4f UI rms" % assumed, False),'''),
    ("3b: the paper's level held",
     '''% (paper, paper / assumed), False),''', '''% (paper, paper / assumed), True),'''),
    ("3b: receiver's jitter added, not in quadrature",
     '''    assumed = math.hypot(incoming, r5["random_ui_rms"])''', '''    assumed = incoming + r5["random_ui_rms"]'''),
    ("3b: incoming jitter over a nanosecond, not a bit time",
     '''    incoming = targets["read"]["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps''', '''    incoming = targets["read"]["usb_rx_random_jitter_ps_rms"]["value"] / 1000.0'''),
    ("3b: one seed of eight",
     '''    seeds = list(ch["seeds"])''', '''    seeds = list(ch["seeds"])[:1]'''),
    ("3b: a shorter run",
     '''    n = ch["ui_a_run"]
    seeds = ''', '''    n = ch["ui_a_run"] // 2
    seeds = '''),
    ("3b: spread at half its depth",
     '''np.cumsum(spread_ppm(n, ui_s, sp["depth_ppm"], hi_rate, sp["max_slope_ppm_per_us"]))''',
     '''np.cumsum(spread_ppm(n, ui_s, 0.5 * sp["depth_ppm"], hi_rate, sp["max_slope_ppm_per_us"]))'''),
    ("3b: ramps at half the slope limit",
     '''sp["depth_ppm"], hi_rate, sp["max_slope_ppm_per_us"]))''', '''sp["depth_ppm"], hi_rate, 0.5 * sp["max_slope_ppm_per_us"]))'''),
    ("3b: triangle at the top rate",
     '''np.cumsum(spread_ppm(n, ui_s, sp["depth_ppm"], lo_rate)) * 1e-6, lo_rate),''', '''np.cumsum(spread_ppm(n, ui_s, sp["depth_ppm"], hi_rate)) * 1e-6, lo_rate),'''),
    ("3b: still phase on a code",
     '''    still = np.full(n, ch["still_phase_steps"] / setting["dpc_steps_per_ui"])''', '''    still = np.zeros(n)'''),
    ("3b: density written in",
     '''        cfg = dict(setting, random_jitter_ui_rms=sigma, transition_density=auth["gate_choices"]["transition_density"])''',
     '''        cfg = dict(setting, random_jitter_ui_rms=sigma, transition_density=0.5)'''),
    ("3b: a refused setting run anyway",
     '''    if refusals:
        return''', '''    if False:
        return'''),
    ("3b: a rotator finer than the lane's taken",
     '''    if setting["dpc_steps_per_ui"] > finest:''', '''    if setting["dpc_steps_per_ui"] > 2 * finest:'''),
    ("3b: any word taken",
     '''    if setting["word_ui"] not in widths:''', '''    if False:'''),
    ("3b: any update rate taken",
     '''    if upd % frame["n_interleave"]:''', '''    if False:'''),
    ("3b: no latency taken",
     '''lambda v: whole(v, 1)),''', '''lambda v: whole(v, 0)),'''),
    ("3b: a linear detector taken",
     '''    if setting["detector"].get("kind") != "bang-bang":''', '''    if False:'''),
    ("3b: a setting with no phase gain taken",
     '''    "phase_gain": ("a number above 0", lambda v: number(v)),
''', ''''''),
    # --- the step limit (3b and 3c)
    ("step limit: not held",
     '''    good = moved <= limit + slack''', '''    good = True'''),
    ("step limit: half a step of slack",
     '''    slack = auth["gate_choices"]["step_limit_slack_steps"]''', '''    slack = 0.5'''),
    ("step limit: read from one bit time to the next",
     '''    for k in range(1, upd):''', '''    for k in range(1, 1):'''),
    ("step limit: read in UI, not steps",
     '''    return float(span.max()) * steps_per_ui''', '''    return float(span.max())'''),
    # --- the step limit holds the sum of the moves (2026-12-10, GM4, after WM3's finding 4)
    ("step limit: the net move again (WM3)",
     '''    d = np.abs(np.diff(y))
    m = d.size - upd + 1                     # the spans of upd moves
    span = d[0:m].copy()
    for k in range(1, upd):
        span += d[k:k + m]
    return float(span.max()) * steps_per_ui''', '''    return float(np.abs(y[upd:] - y[:-upd]).max()) * steps_per_ui'''),
    ("step limit: the sum over a span one UI short",
     '''    for k in range(1, upd):''', '''    for k in range(1, upd - 1):'''),
    ("step limit: the sum over a span one UI long",
     '''    m = d.size - upd + 1                     # the spans of upd moves
    span = d[0:m].copy()
    for k in range(1, upd):''', '''    m = d.size - upd
    span = d[0:m].copy()
    for k in range(1, upd + 1):'''),
    ("step limit: the absolute value dropped",
     '''    d = np.abs(np.diff(y))''', '''    d = np.diff(y)'''),
    ("step limit: the slack doubled",
     '''    good = moved <= limit + slack''', '''    good = moved <= limit + 2 * slack'''),
    ("step limit: the slack written in",
     '''    slack = auth["gate_choices"]["step_limit_slack_steps"]''', '''    slack = 1e-6'''),
    ("step limit: 3b's spread-off runs not read",
     '''            moved, runs = float(np.maximum(moved, steps_moved(y0, upd, steps))), runs + 1''', '''            runs = runs + 1'''),
    ("step limit: 3b's spread-on runs not read",
     '''                moved, runs = float(np.maximum(moved, steps_moved(y, upd, steps))), runs + 1''', '''                runs = runs + 1'''),
    ("step limit: 3b's limit taken as twice the setting's",
     '''step_line(moved, setting["max_steps_per_update"], upd''', '''step_line(moved, 2 * setting["max_steps_per_update"], upd'''),
    ("step limit: 3c's runs not read",
     '''        moved = float(np.maximum(moved, steps_moved(y, cfg["update_ui"], cfg["dpc_steps_per_ui"])))''', '''        pass'''),
    ("step limit: 3c's one step taken as two",
     '''"max_steps_per_update": 1,''', '''"max_steps_per_update": 2,'''),
    # --- 3c
    ("3c: counted from the run's start",
     '''        worst = float(np.abs((x - y)[counted_from(n, auth):]).max())''', '''        worst = float(np.abs(x - y).max())'''),
    ("3c: held line doubled",
     '''        held = worst < auth["gate_choices"]["held_if_worst_error_under_ui"]''', '''        held = worst < 2 * auth["gate_choices"]["held_if_worst_error_under_ui"]'''),
    ("3c: lost line halved",
     '''        lost = worst > auth["gate_choices"]["lost_if_worst_error_over_ui"]''', '''        lost = worst > 0.5 * auth["gate_choices"]["lost_if_worst_error_over_ui"]'''),
    ("3c: either state enough",
     '''        good = held if must_hold else lost''', '''        good = held or lost'''),
    ("3c: density written in",
     '''"transition_density": auth["gate_choices"]["transition_density"]}''', '''"transition_density": 0.5}'''),
    ("3c: the paper's jitter not given",
     '''           "random_jitter_ui_rms": auth["paper_loop"]["config"]["random_jitter_ui_rms"], "transition_density"''',
     '''           "random_jitter_ui_rms": 0.01, "transition_density"'''),
    # --- the counted share and the setting names (F6: figures moved from check.py to authority.json)
    ("counted share written in",
     '''    return int(n * auth["gate_choices"]["counted_from_share_of_run"])''', '''    return n // 2'''),
    # --- figures written in again (2026-12-10, GM4, after WM3's finding 6: the first four were let through)
    ("2: the half written in (WM3)",
     '''    half = counted_from(n, auth)''', '''    half = n // 2'''),
    ("3a: the half written in (WM3)",
     '''        got = float((x - y)[counted_from(n, auth):].mean())''', '''        got = float((x - y)[n // 2:].mean())'''),
    ("3c: the half written in (WM3)",
     '''        worst = float(np.abs((x - y)[counted_from(n, auth):]).max())''', '''        worst = float(np.abs((x - y)[n // 2:]).max())'''),
    ("3c: the detector written in",
     '''"detector": own["detector"],''', '''"detector": {"kind": "bang-bang"},'''),
    ("3c: the decimator written in",
     '''"decimation": own["decimation"],''', '''"decimation": {"kind": "boxcar"},'''),
    ("3c: the frequency register's limit written in",
     '''"freq_limit_steps_per_word": own["freq_limit_steps_per_word"],''', '''"freq_limit_steps_per_word": None,'''),
    ("3b: the rate written in",
     '''    rate = targets["rates"][ch["rate"]]''', '''    rate = targets["rates"]["5g0"]'''),
    ("1a: crossing at -4 dB (WM3)",
     '''        if db[j] >= -3.0103 > db[j + 1]:
            t = (db[j] + 3.0103) / (db[j] - db[j + 1])''', '''        if db[j] >= -4.0 > db[j + 1]:
            t = (db[j] + 4.0) / (db[j] - db[j + 1])'''),
    # --- no line past the one printer: a warning (2026-12-10, GM4, after WM3's finding 7)
    ("a warning in a check let through",
     '''    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")''', '''    seen = []
    if True:'''),
    ("a warning of the arithmetic only reported",
     '''        if arithmetic:''', '''        if False:'''),
    ("a warning outside a check printed past say",
     '''    warnings.showwarning = warned''', '''    pass'''),
    ("warnings not heard in the gate",
     '''def main(argv):
    hear_warnings()''', '''def main(argv):
    pass'''),
    # --- the harness itself (2026-12-10, GM4, after WM3's finding 5). Each text is split in two below (two
    # literals side by side), so that it is found once in this file: in the code, and not in this list.
    ("harness: the unbroken copy's failing tests not named",
     '''        for i, s, f in''' ''' bad:''', '''        for i, s, f in bad[:0]:''', HARNESS),
    ("harness: --only split at commas",
     '''    wanted = ''' '''list(only)''', '''    wanted = [p for w in only for p in w.split(",")]''', HARNESS),
    ("harness: a name that is no break's chooses nothing",
     '''    if ''' '''unknown:''', '''    if False:''', HARNESS),
    ("harness: a test that did not pass unbroken counted",
     '''for i in ''' '''sorted(passed) if''', '''for i in sorted(told) if''', HARNESS),
    ("harness: a run that names no test counted caught",
     '''        if ''' '''r["caught"]:''', '''        if r["caught"] or r["code"]:''', HARNESS),
    ("harness: an error told as a failure",
     '''            told[test.id()] = ("''' '''errored", first(err))''', '''            told[test.id()] = ("failed", first(err))''', HARNESS),
    ("harness: no break chosen counted a success",
     '''    if not ''' '''chosen:''', '''    if False:''', HARNESS),
    ("harness: a break not applied counted a success (WM3)",
     '''0 if caught_n == applied ''' '''== len(chosen) else 1''', '''0 if caught_n == applied else 1''', HARNESS),
    # --- the verifier WM5's breaks of the fifth round's code (2026-12-10), with this tree's texts (GM6)
    ("WM5-1: a gain decimator with no gain taken",
     '''        return number(v.get("gain"))''', '''        return True'''),
    ("WM5-2: unread tests only the first entry of an array",
     '''    bad = [n for n, v in figures if not np.all(np.isfinite(v))]''', '''    bad = [n for n, v in figures if not np.all(np.isfinite(np.ravel(v)[:1]))]'''),
    ("WM5-3: a latency of a fraction of a word taken",
     '''lambda v: whole(v, 1)),''', '''lambda v: number(v, 1.0, False)),'''),
    ("WM5-4: readable tests only the worst error",
     '''    return all(math.isfinite(v) for v in figures.values())''', '''    return math.isfinite(figures["worst"])'''),
    ("WM5-5: 3b's unread runs told only past 18",
     '''    if unreadable:''', '''    if len(unreadable) > 18:'''),
    ("WM5-6: 1c's peaking not tested",
     '''    if unread("1c", "control, %s" % st["name"], [("the peaking", pk), ("the bandwidth", bw)]):''',
     '''    if unread("1c", "control, %s" % st["name"], [("the bandwidth", bw)]):'''),
    ("WM5-7: Python's max for 3b's spread-off step sums",
     '''            moved, runs = float(np.maximum(moved, steps_moved(y0, upd, steps))), runs + 1''',
     '''            moved, runs = max(moved, steps_moved(y0, upd, steps)), runs + 1'''),
    ("WM5-8: 2's phase against the trace not tested",
     '''("its largest", top), ("the phase against the trace", gap), ("the mean error", err.mean())]):''',
     '''("its largest", top), ("the mean error", err.mean())]):'''),
    # --- GM6 (2026-12-10): one or more breaks for each of the lead's decisions E1 to E8
    ("GM6 E1: 1a's bandwidth not tested",
     '''        if unread("1a", st["name"], [("the peaking", pk), ("the bandwidth", bw)]):''',
     '''        if unread("1a", st["name"], [("the peaking", pk)]):'''),
    ("GM6 E1: 3a's settled error not tested",
     '''[("the settled error", got)]):''', '''[]):'''),
    ("GM6 E2: pass_lines.M not read",
     '''            lines_bad = check_lines(lines)''', '''            lines_bad = []'''),
    ("GM6 E2: a pass line the gate does not know taken",
     '''    for key in sorted(set(lines) - set(LINE_KEYS)):''', '''    for key in ():'''),
    ("GM6 E2: a pass line of inf taken",
     '''def lines_number(v, least=0.0, above=True, most=None):
    return number(v, least, above) and''', '''def lines_number(v, least=0.0, above=True, most=None):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and'''),
    ("GM6 E2: the control's offsets not compared",
     '''        if not bad and not c["must_lose_ppm"] > c["must_hold_ppm"]:''', '''        if False:'''),
    ("GM6 E3: a setting of null read as no setting",
     '''    if not isinstance(value, dict):
        return None, "it holds''', '''    if value is not None and not isinstance(value, dict):
        return None, "it holds'''),
    ("GM6 E3: a gate file's fault not named",
     '''            faults.append(("M", "the gate's file %s cannot be used: %s" % (named(path), why)))''',
     '''            faults.append(("M", "the gate's file cannot be used"))'''),
    ("GM6 E3: a number of 400 digits tested as a float",
     '''    if isinstance(v, int) and abs(v) > BIGGEST:
        return False
    return math.isfinite(v)''', '''    if isinstance(v, int) and abs(v) > BIGGEST:
        return True
    return math.isfinite(v)'''),
    ("GM6 E4: a result of another kind cast, in Model",
     '''        why = refusal(key, out[key])''', '''        why = None'''),
    ("GM6 E4: a result of another kind cast, in the child",
     '''                if got.dtype.kind in REFUSED_KINDS:''', '''                if False:''', "model/gate/child.py"),
    ("GM6 E5a: the report says the declared steps were kept whatever was measured",
     '''    kept = unstepped <= tol''', '''    kept = True'''),
    ("GM6 E5a: the report's measured change taken from the codes again",
     '''            d = np.diff(y) * steps''', '''            d = np.diff(np.round(y * steps))'''),
    ("GM6 E5b: more than a UI at one change taken",
     '''    if setting["max_steps_per_update"] > setting["dpc_steps_per_ui"]:''', '''    if False:'''),
    ("GM6 E5b: an update that does not divide the word taken",
     '''    if setting["word_ui"] % upd0:''', '''    if False:'''),
    ("GM6 E5b: a vote that does not divide the word taken",
     '''    if setting["decimation"]["kind"] == "vote" and setting["word_ui"] % setting["decimation"]["group_ui"]:''', '''    if False:'''),
    ("GM6 E5b: a rotator of fractional steps taken",
     '''lambda v: whole(v, 2)),''', '''lambda v: number(v, 1.0)),'''),
    ("GM6 E5c: the README's limit on the declared rotator taken out",
     '''- The rotator the setting declares. The gate does not hold the model to it''', '''- The rotator.''', "model/gate/README.md"),
    ("GM6 E6: 1c's bandwidth above the sweep told as unread",
     '''    if above_sweep("1c",''', '''    if False and above_sweep("1c",'''),
    ("GM6 E6: the README's limit on a bandwidth above the sweep taken out",
     '''- A bandwidth above the sweep, in 1c.''', '''- Bandwidth.''', "model/gate/README.md"),
    ("GM6 E7: the README's limit on a closed form taken out",
     '''- A closed form, from a time-step model.''', '''- Form.''', "model/gate/README.md"),
    ("GM6 E7: the README's may-not list without the latency",
     '''have a latency under one word;''', ''';''', "model/gate/README.md"),
    ("GM6 E8: a test's subprocess without -B",
     '''
            p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--model", path, "--only", "3c"],''',
     '''
            p = subprocess.run([sys.executable, "-I", os.path.join(GATE, "check.py"), "--model", path, "--only", "3c"],''', "tests/test_gate_m.py"),
    # --- WM4's six (2026-12-10), with the texts of this tree
    ("WM4: overflow not heard",
     '''over="warn", invalid="warn"''', '''over="ignore", invalid="warn"'''),
    ("WM4: the last span of a trace not read",
     '''    m = d.size - upd + 1                     # the spans of upd moves''', '''    m = d.size - upd                         # the spans of upd moves'''),
    ("WM4: the first spans of a trace not read",
     '''    return float(span.max()) * steps_per_ui''', '''    return float(span[upd:].max()) * steps_per_ui'''),
    ("WM4: 3b's step limit over a word and not an update",
     '''    upd = int(setting.get("update_ui") or setting["word_ui"])''', '''    upd = int(setting["word_ui"])'''),
    ("WM4: 1c's bandwidth miss not counted",
     '''missed = abs(d_db) > lines["transfer_peaking_within_db"] or abs(d_bw) > lines["transfer_bandwidth_within_percent"]''',
     '''missed = abs(d_db) > lines["transfer_peaking_within_db"]'''),
    ("WM4: 2's lost lock read at the held line",
     '''good = (worst > lost_over and''', '''good = (worst > held_under and'''),
    # --- GM5 (2026-12-10): warnings, figures not finite, the setting's keys
    ("GM5: a division by zero not heard",
     '''divide="warn", over="warn"''', '''divide="ignore", over="warn"'''),
    ("GM5: an invalid value not heard",
     '''invalid="warn", under="ignore"''', '''invalid="ignore", under="ignore"'''),
    ("GM5: an infinity read as finite",
     '''    bad = [n for n, v in figures if not np.all(np.isfinite(v))]''', '''    bad = [n for n, v in figures if np.any(np.isnan(v))]'''),
    ("GM5: 1a's figures not tested",
     '''        if unread("1a",''', '''        if False and unread("1a",'''),
    ("GM5: 1b's figure not tested",
     '''            if unread("1b",''', '''            if False and unread("1b",'''),
    ("GM5: 1c's figures not tested",
     '''    if unread("1c",''', '''    if False and unread("1c",'''),
    ("GM5: 2's figures not tested",
     '''        if unread("2",''', '''        if False and unread("2",'''),
    ("GM5: 3a's figure not tested",
     '''        if unread("3a",''', '''        if False and unread("3a",'''),
    ("GM5: 3c's figure not tested",
     '''        if unread("3c",''', '''        if False and unread("3c",'''),
    ("GM5: 3b's figures not tested",
     '''    return all(math.isfinite(v) for v in figures.values())''', '''    return True'''),
    ("GM5: 3b's unread runs not told",
     '''    if unreadable:''', '''    if False:'''),
    ("GM5: Python's max, which drops a not-a-number, for the step sum",
     '''        moved = float(np.maximum(moved, steps_moved(y, cfg["update_ui"], cfg["dpc_steps_per_ui"])))''',
     '''        moved = max(moved, steps_moved(y, cfg["update_ui"], cfg["dpc_steps_per_ui"]))'''),
    ("GM5: a key left out not refused",
     '''    for key in SETTING_KEYS:
        if key not in setting:''', '''    for key in ():
        if key not in setting:'''),
    ("GM5: a null step limit taken",
     '''("a whole number of steps, at least 1", lambda v: whole(v)),''', '''("a whole number of steps, at least 1", lambda v: v is None or whole(v)),'''),
    ("GM5: true taken for a whole number",
     '''    return isinstance(v, int) and not isinstance(v, bool) and least <= v <= most''', '''    return isinstance(v, int) and least <= v <= most'''),
    ("GM5: an infinite gain taken",
     '''    return math.isfinite(v) and (v > least if above else v >= least)''',
     '''    return (v > least if above else v >= least)'''),
    ("GM5: a vote of no group taken",
     '''        return whole(v.get("group_ui"))''', '''        return True'''),
    ("GM5: the frequency limit not required",
     '''    "freq_limit_steps_per_word": ("null or a number above 0", lambda v: v is None or number(v)),
''', ''''''),
    # --- the verifier WM6's breaks of the sixth round's code (2026-12-10) that no test caught, with this tree's texts (GM7)
    ("WM6-4: 2's phase against the trace zeroed before unread",
     '''        gap = (ys[:, -1] - ys[:, 0]) / (win - 1) * 1e6 - fs.mean(axis=1)
''', '''        gap = (ys[:, -1] - ys[:, 0]) / (win - 1) * 1e6 - fs.mean(axis=1)
        gap = np.nan_to_num(gap, nan=0.0, posinf=0.0, neginf=0.0)
'''),
    ("WM6-5: the F4 report's tolerance typed in the code",
     '''    tol = auth["gate_choices"]["declared_steps_tolerance_steps"]''', '''    tol = 1e-06'''),
    ("WM6-7: a reading's fault not a fault",
     '''                    faults.append(("M", "the gate's file %s cannot be used: %s" % (named(os.path.join(HERE, name)), why)))''',
     '''                    pass'''),
    ("WM6-8: the biggest whole number 2^63",
     '''BIGGEST = 2 ** 53 ''', '''BIGGEST = 2 ** 63 '''),
    # --- GM7 (2026-12-10): the lead's sections A to E
    ("GM7 A: a gain under -3 dB everywhere told as a bandwidth above the sweep",
     '''NoCrossing("under" if db.max() < -3.0103 else "above",''', '''NoCrossing("above",'''),
    ("GM7 A: a gain that never falls told as one under -3 dB everywhere",
     '''NoCrossing("under" if db.max() < -3.0103 else "above",''', '''NoCrossing("under",'''),
    ("GM7 B: authority.json not read",
     '''        auth_bad = check_authority(auth, targets)''', '''        auth_bad = []'''),
    ("GM7 B: an empty list taken in authority.json",
     '''    return lambda v: isinstance(v, list) and len(v) >= 1 and all(item(x) for x in v)''',
     '''    return lambda v: isinstance(v, list) and all(item(x) for x in v)'''),
    ("GM7 B: true taken for a number in authority.json",
     '''def share(v):
    return number(v, 0.0, above=False) and v < 1''', '''def share(v):
    return isinstance(v, (int, float)) and 0 <= v < 1'''),
    ("GM7 B: a part of a path that is not an object told as missing",
     '''            if not_object:''', '''            if False:'''),
    ("GM7 B: the settings the gate names not held to the paper's",
     '''        if walk(auth, path)[0] not in names:''', '''        if False:'''),
    ("GM7 B: a reading not read",
     '''                    faults += [("M", r) for r in check_reading(value, name, auth)]''', '''                    pass'''),
    ("GM7 B: a check that judged nothing not failed",
     '''    if not any(n == name and m in ("PASS", "FAIL", "NO PASS") for m, n in LINES[start:]):''', '''    if False:'''),
    ("GM7 B: the README without the rule that every check must speak",
     '''the gate knows which checks must speak because every''', '''every''', "model/gate/README.md"),
    ("GM7 C: the kind b taken, in Model",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "cmMOSUVT"'''),
    ("GM7 C: the kind b taken, in the child",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "cmMOSUVT"''', "model/gate/child.py"),
    ("GM7 C: the kind c taken, in Model",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bmMOSUVT"'''),
    ("GM7 C: the kind c taken, in the child",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bmMOSUVT"''', "model/gate/child.py"),
    ("GM7 C: the kind m taken, in Model",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcMOSUVT"'''),
    ("GM7 C: the kind m taken, in the child",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcMOSUVT"''', "model/gate/child.py"),
    ("GM7 C: the kind M taken, in Model",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmOSUVT"'''),
    ("GM7 C: the kind M taken, in the child",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmOSUVT"''', "model/gate/child.py"),
    ("GM7 C: the kind O taken, in Model",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMSUVT"'''),
    ("GM7 C: the kind O taken, in the child",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMSUVT"''', "model/gate/child.py"),
    ("GM7 C: the kind S taken, in Model",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMOUVT"'''),
    ("GM7 C: the kind S taken, in the child",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMOUVT"''', "model/gate/child.py"),
    ("GM7 C: the kind U taken, in Model",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMOSVT"'''),
    ("GM7 C: the kind U taken, in the child",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMOSVT"''', "model/gate/child.py"),
    ("GM7 C: the kind V taken, in Model",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMOSUT"'''),
    ("GM7 C: the kind V taken, in the child",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMOSUT"''', "model/gate/child.py"),
    ("GM7 C: the kind T taken, in Model",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMOSUV"'''),
    ("GM7 C: the kind T taken, in the child",
     '''REFUSED_KINDS = "bcmMOSUVT"''', '''REFUSED_KINDS = "bcmMOSUV"''', "model/gate/child.py"),
    ("GM7 C: a masked array taken, in Model",
     '''    if isinstance(got, np.ma.MaskedArray):
        return''', '''    if False:
        return'''),
    ("GM7 C: a masked array taken, in the child",
     '''                if isinstance(out[key], np.ma.MaskedArray):''', '''                if False:''', "model/gate/child.py"),
    ("GM7 C: a whole number past 2^53 rounded, in Model",
     '''    if got.dtype.kind in "iu" and got.size and (int(got.max()) > 2 ** 53 or int(got.min()) < -2 ** 53):
        return''', '''    if False:
        return'''),
    ("GM7 C: a whole number past 2^53 rounded, in the child",
     '''                if got.dtype.kind in "iu" and got.size and (int(got.max()) > 2 ** 53 or int(got.min()) < -2 ** 53):''',
     '''                if False:''', "model/gate/child.py"),
    ("GM7 D: the report to F4 reads the spread-off runs no more",
     '''            measured(y0)
''', ''''''),
    ("GM7 D: the report to F4 reads only the start of each update again",
     '''            d = np.diff(y) * steps''', '''            d = np.diff(y[::upd]) * steps'''),
    ("GM7 D: the README's limit on a phase off the grid by a constant taken out",
     '''- A phase that stands off the code grid by the same fraction at every bit time, in the report to F4.''', '''- Grid.''', "model/gate/README.md"),
    ("GM7 E: a pass_lines list told as absent",
     '''        elif not isinstance(pl, dict):
            faults.append(("M", "spec/targets.json's pass_lines is %s, not an object" % shown(json.dumps(pl))[:40]))''',
     '''        elif not isinstance(pl, dict):
            faults.append(("M", "spec/targets.json has no pass_lines.M"))'''),
    ("GM7 E: the harness's child without -B",
     '''    p = subprocess.run([sys.executable, "-I", "-B", ''' '''os.path.abspath(__file__), "--run-set"''',
     '''    p = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "--run-set"''', "tests/breaks_gate_m.py"),
    ("GM7 E: the gate's child without -B",
     '''        self.proc = subprocess.Popen([sys.executable, "-I", "-B", os.path.join(HERE, "child.py")''',
     '''        self.proc = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "child.py")'''),
    ("GM7 E: the README's 'nothing is cast' made inexact again",
     '''a long double's extra digits
are rounded to a double's.''', '''nothing is rounded.''', "model/gate/README.md"),
    # --- GM8 (2026-12-10): the lead's sections A to F, and the verifier WM7's breaks of the seventh round's reading
    ("GM8 A: the cause read from the sweep's first point",
     '''NoCrossing("under" if db.max() < -3.0103 else "above",''', '''NoCrossing("under" if db[0] < -3.0103 else "above",'''),
    ("WM7-2: check_1c.setting not held to the paper's settings",
     '''    for path in ("gate_choices.check_1c.setting", "gate_choices.check_2.setting"):''', '''    for path in ("gate_choices.check_2.setting",):'''),
    ("WM7-3: a whole number under -2^53 taken, in Model",
     '''    if got.dtype.kind in "iu" and got.size and (int(got.max()) > 2 ** 53 or int(got.min()) < -2 ** 53):
        return''', '''    if got.dtype.kind in "iu" and got.size and (int(got.max()) > 2 ** 53):
        return'''),
    ("GM8 B: a whole number under -2^53 taken, in the child",
     '''                if got.dtype.kind in "iu" and got.size and (int(got.max()) > 2 ** 53 or int(got.min()) < -2 ** 53):''',
     '''                if got.dtype.kind in "iu" and got.size and (int(got.max()) > 2 ** 53):''', "model/gate/child.py"),
    ("WM7-5: a setting named twice taken",
     '''    if len(set(names)) != len(names):''', '''    if False:'''),
    ("WM7-6: to_hz not held above from_hz",
     '''    if not g["transfer"]["to_hz"] > g["transfer"]["from_hz"]:''', '''    if False:'''),
    ("WM7-7: settle_ui not held under ui_a_run",
     '''    if not tr["settle_ui"] < tr["ui_a_run"]:''', '''    if False:'''),
    ("WM7-8: a vote's group that does not divide the word taken",
     '''    if word % loop["config"]["decimation"]["group_ui"]:''', '''    if False:'''),
    ("WM7-9: check_3a.settings not held to the paper's settings",
     '''        if name not in names:''', '''        if False:'''),
    ("WM7-10: a seed under 0 taken",
     '''SEED = ("a whole number, at least 0", lambda v: whole(v, 0))''', '''SEED = ("a whole number, at least 0", lambda v: whole(v, -1))'''),
    ("WM7-12: a density over 1 taken",
     '''DENSITY = ("a number above 0 and at most 1", lambda v: number(v) and v <= 1)''', '''DENSITY = ("a number above 0 and at most 1", lambda v: number(v) and v <= 2)'''),
    ("WM7-13: 0 or less taken where a number above 0 is needed",
     '''ABOVE_0 = ("a finite number above 0", lambda v: number(v))''', '''ABOVE_0 = ("a finite number above 0", lambda v: number(v, -1.0))'''),
    ("GM8 B: a run longer than MOST_UI taken",
     '''lambda v: whole(v, 1, MOST_UI))
SETTLE''', '''lambda v: whole(v, 1))
SETTLE'''),
    ("GM8 C: check 3b's skipped periods past its runs taken",
     '''        if longest is not None and b["skip_periods"] * longest >= b["ui_a_run"]:''', '''        if False:'''),
    ("GM8 C: a sweep with no whole period of its lowest tone taken",
     '''    elif whole_periods(tr["ui_a_run"], tr["settle_ui"], tr["from_hz"], ui_s) < 1:''', '''    elif False:'''),
    ("GM8 C: a key outside the rows handed to the model",
     '''    for key in sorted(set(loop["config"]) - set(CONFIG_ROWS)):''', '''    for key in []:'''),
    ("GM8 C: a linear vote that does not divide the word taken",
     '''    if lin["kind"] == "vote" and word % lin["group_ui"]:''', '''    if False:'''),
    ("GM8 C: check 2's window of one bit time taken",
     '''    if g["check_2"]["window_words"] * word < 2:''', '''    if False:'''),
    ("GM8 C: check 3c's run with no whole span taken",
     '''    if g["check_3c"]["ui_a_run"] <= c["word_ui"]:''', '''    if False:'''),
    ("GM8 C: the control loop's vote not held to check 3c's word",
     '''    if dec["kind"] == "vote" and c["word_ui"] % dec["group_ui"]:''', '''    if False:'''),
    ("GM8 C: the files read together not read",
     '''            faults += [("M", r) for r in check_together(auth, lines, targets)]''', '''            pass'''),
    ("GM8 C: a reading's point past MOST_UI for 1b taken",
     '''            elif not tolerance_run(p["f_khz"] * 1e3, ui_s, ch) <= MOST_UI:''', '''            elif False:'''),
    ("GM8 C: check 3b's runs with no whole span of the setting's update taken",
     '''    if run is not None and run <= upd0:''', '''    if False:'''),
    ("GM8 C: a detector with a key the call does not name taken",
     '''        return set(v) == {"kind"}
    if v.get("kind") == "linear":''', '''        return True
    if v.get("kind") == "linear":'''),
    ("GM8 C: the README's limit on a trace of one update or less taken out",
     '''- A trace of one update or less, with the step limit: it has no whole span,''', '''- Short,''', "model/gate/README.md"),
    ("GM8 D: one reading taken",
     '''    return (isinstance(v, list) and len(v) == 2 and''', '''    return (isinstance(v, list) and 1 <= len(v) <= 2 and'''),
    ("GM8 D: the same reading twice taken",
     '''            and v[0].casefold() != v[1].casefold())''', '''            )'''),
    ("GM8 E: None told as a raise, in the child",
     '''            if not isinstance(out, dict):      # (GM8''', '''            if False:      # (GM8''', "model/gate/child.py"),
    ("GM8 E: None told as a raise, in Model",
     '''        if not isinstance(out, dict):
            raise SystemExit(returned(type(out).__name__))''', '''        if False:
            raise SystemExit(returned(type(out).__name__))'''),
    ("GM8 E: something that is not an answer an error the gate did not expect",
     '''        except ValueError as e:
            self.close()
            raise SystemExit(NOT_AN_ANSWER''', '''        except KeyError as e:
            self.close()
            raise SystemExit(NOT_AN_ANSWER'''),
    ("GM8 F: an import after the first child",
     '''    def answer(self):
        size = ''', '''    def answer(self):
        import colorsys
        size = '''),
    ("GM8 F: the model's group not killed",
     '''                os.killpg(self.proc.pid, 9)''', '''                pass'''),
    ("GM8 F: the README describes what runs above the gate again",
     '''What runs above the gate, and where its output goes, is the one command's to state, not this file's.''',
     '''`env/run` starts the one command as the first process of a container.''', "model/gate/README.md"),
    ("GM8 G: the fast tests' errors dropped when the slow ones are run",
     '''                told = dict(told, ''' '''**slow_told)''', '''                told = slow_told''', HARNESS),
    # --- GM8b: the figures the checks' arithmetic needs, and the answer's head
    ("GM8b: a tone at half the bit rate taken",
     '''    if not tr["to_hz"] * ui_s < 0.5:''', '''    if False:'''),
    ("GM8b: a tone too small or too large for 1a's sum taken",
     '''    if not (amp >= SMALLEST and math.isfinite(2.0 * amp * tr["ui_a_run"])):''', '''    if False:'''),
    ("GM8b: a search whose product is not finite taken",
     '''    if not (math.isfinite(lo * hi) and lo * hi > 0):''', '''    if False:'''),
    ("GM8b: an offset whose phase is not finite taken",
     '''        if not math.isfinite(abs(ppm) * 1e-6 * n2):''', '''        if False:'''),
    ("GM8b: a ramp whose phase is not finite taken",
     '''    if not math.isfinite(0.5 * a_ui * n3 * n3):''', '''    if False:'''),
    ("GM8b: a ramp whose closed form is 0 taken",
     '''            if not (math.isfinite(want) and want > 0):''', '''            if False:'''),
    ("GM8b: the arithmetic's rules not read",
     '''    return bad + check_arithmetic(auth, where)''', '''    return bad'''),
    ("GM8b: whole_periods past half a cycle a UI",
     '''if 0 < rate < 0.5 else 0''', '''if rate > 0 else 0'''),
    ("GM8b: check 3c's offsets not held finite",
     '''        if not math.isfinite(abs(c[key]) * 1e-6 * g["check_3c"]["ui_a_run"]):''', '''        if False:'''),
    ("GM8b: a reading's point at half the bit rate taken",
     '''            if not p["f_khz"] * 1e3 * ui_s < 0.5:          # (GM8b)''', '''            if False:          # (GM8b)'''),
    ("GM8b: a head over 1 MiB read",
     '''        if size > self.LONGEST:''', '''        if False:'''),
    ("GM8b: a head that is not an object taken",
     '''    if not isinstance(head, dict):
        return "a head that is not an object"''', '''    if False:          # (GM9: the rule is in head_fault() since the ninth round)
        return "a head that is not an object"'''),
    ("GM8b: the README without the arithmetic's rules",
     '''it also refuses each figure where a check divides by what it makes''', '''it also refuses a few figures''', "model/gate/README.md"),
    ("GM8 F: the README without the process group",
     '''The model's process leads a process group of its own''', '''The model's process runs on its own''', "model/gate/README.md"),
    # --- GM9 A: every way out of the gate ends the model's group (each break takes the ending out of one way)
    ("GM9 A: the group not ended at the verdict",
     '''        end_groups()''', '''        if way is not None:
            end_groups()'''),
    ("GM9 A: the group not ended at a stop by name",
     '''        end_groups()''', '''        if not isinstance(way, SystemExit):
            end_groups()'''),
    ("GM9 A: the group not ended on an error",
     '''        end_groups()''', '''        if not isinstance(way, Exception):
            end_groups()'''),
    ("GM9 A: the group not ended on an interruption",
     '''        end_groups()''', '''        if not isinstance(way, KeyboardInterrupt):
            end_groups()'''),
    ("GM9 A: the group not ended on a signal",
     '''        end_groups()''', '''        if not isinstance(way, Stopped):
            end_groups()'''),
    ("GM9 A: the group not ended on any other exception",
     '''        end_groups()''', '''        if not isinstance(way, GeneratorExit):
            end_groups()'''),
    ("GM9 A: SIGTERM not caught",
     '''CAUGHT_NAMES = ("SIGHUP", "SIGINT", "SIGQUIT", "SIGTRAP", "SIGABRT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGTERM", "SIGSTKFLT",''',
     '''CAUGHT_NAMES = ("SIGHUP", "SIGINT", "SIGQUIT", "SIGTRAP", "SIGABRT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGSTKFLT",'''),
    ("GM9 A: the README without the ways left",
     '''a signal that cannot be caught''', '''a signal''', "model/gate/README.md"),
    # --- GM9 B: what the model sends is told as what it is
    ("GM9 B: a nested head not caught",
     '''        except RecursionError:''', '''        except ZeroDivisionError:'''),
    ("GM9 B: a head's form not read",
     '''        why = head_fault(head)''', '''        why = None if isinstance(head, dict) else head_fault(head)'''),
    ("GM9 B: a head with no cause taken",
     '''    if len(causes) != 1:''', '''    if len(causes) > 1:'''),
    ("GM9 B: a cause that is not text taken",
     '''    if not isinstance(head[causes[0]], str):''', '''    if False:'''),
    ("GM9 B: a shape's count not bounded",
     '''    if count > 2 * MOST_UI:''', '''    if False:'''),
    ("GM9 B: an error's text not cut in the child",
     '''    return ("%s: %s" % (type(e).__name__[:200], text))[:LONGEST_TEXT]''', '''    return "%s: %s" % (type(e).__name__[:200], text)''',
     "model/gate/child.py"),
    ("GM9 B: an error whose text raises not caught in the child",
     '''        text = "(its text could not be read: %s)" % type(inner).__name__''', '''        raise''', "model/gate/child.py"),
    ("GM9 B: numpy's conversion told as the model's error",
     '''                    if hasattr(type(value), "__array__"):''', '''                    if True:''', "model/gate/child.py"),
    ("GM9 B: a closed answer pipe told as an end",
     '''            return "the model's process closed the gate's pipe for answers before it answered, and did not end"''',
     '''            return "the model's process ended before it answered (it exited, or it crashed)"'''),
    ("GM9 B: an answer pipe held open read past the model's end",
     '''                    if self.proc.poll() is not None:
                        break''', '''                    if False:
                        break'''),
    # --- GM9 C: the reading's own arithmetic, and spec/targets.json
    ("GM9 C: a loop gain times a freq_gain that underflows taken",
     '''            if not (math.isfinite(den) and den > 0):''', '''            if not math.isfinite(den):'''),
    ("GM9 C: spec/targets.json's figures not read",
     '''        spread_bad = check_targets(targets, g["check_3b"]["rate"], g["check_3b"]["ui_a_run"])''', '''        spread_bad = []'''),
    ("GM9 C: a spread's rate of 0 taken",
     '''("a list of two numbers above 0", lambda v: isinstance(v, list) and len(v) == 2 and all(number(x) for x in v))''',
     '''("a list of two numbers above 0", lambda v: isinstance(v, list) and len(v) == 2 and all(finite_number(x) for x in v))'''),
    ("GM9 C: a spread with no finite period taken",
     '''        elif not (cycles > 0 and math.isfinite(1.0 / cycles)):''', '''        elif False:'''),
    ("GM9 C: a ramp of half a period or more taken",
     '''    if not 0 < ramp < 0.5:''', '''    if not 0 < ramp:'''),
    ("GM9 C: a spread whose phase is not finite taken",
     '''    if not math.isfinite(sp["depth_ppm"] * run):''', '''    if False:'''),
    ("GM9 C: a jitter of 0 taken",
     '''    if not (math.isfinite(assumed) and assumed > 0):''', '''    if not math.isfinite(assumed):'''),
    ("GM9 C: 3b's line not held finite",
     '''        if not math.isfinite(worst):''', '''        if False:'''),
    ("GM9 C: follow() on nothing left",
     '''    if not (math.isfinite(k0) and int(k0) < x.size):''', '''    if not math.isfinite(k0):'''),
    # --- GM9 D: the longest period of the spread
    ("GM9 D: the spread's shorter period taken",
     '''    return max(1.0 / r if r > 0 else math.inf for r in rates)''', '''    return min(1.0 / r if r > 0 else math.inf for r in rates)'''),
    ("GM9 D: a skip exactly as long as the run taken",
     '''        if longest is not None and b["skip_periods"] * longest >= b["ui_a_run"]:''',
     '''        if longest is not None and b["skip_periods"] * longest > b["ui_a_run"]:'''),
    # --- GM9 E: the edges WM8 broke
    ("GM9 E: a reading's run of exactly MOST_UI refused",
     '''            elif not tolerance_run(p["f_khz"] * 1e3, ui_s, ch) <= MOST_UI:''', '''            elif not tolerance_run(p["f_khz"] * 1e3, ui_s, ch) < MOST_UI:'''),
    ("GM9 E: whole_periods at exactly half a cycle a UI",
     '''if 0 < rate < 0.5 else 0''', '''if 0 < rate <= 0.5 else 0'''),
    ("GM9 E: returned() cuts at 4000",
     '''"a %s" % shown(str(got))[:40]))''', '''"a %s" % shown(str(got))[:4000]))'''),
    ("GM9 E: a head of exactly 1 MiB refused",
     '''        if size > self.LONGEST:''', '''        if size >= self.LONGEST:'''),
    ("GM9 E: a shape's side of ten times MOST_UI taken",
     '''and 0 <= s <= 2 * MOST_UI for s in shape)):''', '''and 0 <= s <= 20 * MOST_UI for s in shape)):'''),
    ("GM9 E: a shape's negative side taken",
     '''and 0 <= s <= 2 * MOST_UI for s in shape)):''', '''and -10 <= s <= 2 * MOST_UI for s in shape)):'''),
    ("GM9 E: a shape's side of True taken",
     '''all(isinstance(s, int) and not isinstance(s, bool) and 0 <= s''', '''all(isinstance(s, int) and 0 <= s'''),
    ("GM9 E: '..' taken as a reading",
     '''x not in (".", "..") for x in v)''', '''x not in (".",) for x in v)'''),
    ("GM9 E: more than two readings taken",
     '''    return (isinstance(v, list) and len(v) == 2 and''', '''    return (isinstance(v, list) and len(v) >= 2 and'''),
    ("GM9 E: a crossing that starts on the line not taken",
     '''        if db[j] >= -3.0103 > db[j + 1]:''', '''        if db[j] > -3.0103 > db[j + 1]:'''),
    ("GM9 E: a crossing that ends on the line taken",
     '''        if db[j] >= -3.0103 > db[j + 1]:''', '''        if db[j] >= -3.0103 >= db[j + 1]:'''),
    ("GM9 E: a sweep exactly on the line told as under it",
     '''"under" if db.max() < -3.0103 else "above"''', '''"under" if db.max() <= -3.0103 else "above"'''),
    ("GM9 E: the model's group ended by SIGTERM, not SIGKILL",       # (WM8-9: the sleepers of NinthRound ignore SIGTERM)
     '''os.killpg(self.proc.pid, 9)        # (SIGKILL)''', '''os.killpg(self.proc.pid, 15)       # (SIGKILL)'''),
    # --- GM9 F: a catch is the test's own assertion
    ("GM9 F: a failure made of an error counted as a catch",
     '''    return "turned" if TURNED in text ''' '''else "failed"''', '''    return "failed"''', HARNESS),
    # --- GM9 G: the text
    ("GM9 G: the README without the terminal and the file",
     '''model run by a person at a terminal can write to that terminal''', '''model run by a person at a terminal cannot write to that terminal''',
     "model/gate/README.md"),
]

COPIED = (os.path.join("model", "gate"), "spec")
TESTS = ("__init__.py", "test_gate_m.py", "breaks_gate_m.py")
OUT = None


def say(line):
    print(line)
    sys.stdout.flush()
    if OUT is not None:
        OUT.write(line + "\n")
        OUT.flush()


def target(brk):
    """The file a break is made in, from the tree's root."""
    return brk[3] if len(brk) > 3 else CHECKER


def copy_tree(src, dst):
    for rel in COPIED:
        shutil.copytree(os.path.join(src, rel), os.path.join(dst, rel), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    os.makedirs(os.path.join(dst, "tests"))
    for name in TESTS:
        if os.path.isfile(os.path.join(src, "tests", name)):
            shutil.copy(os.path.join(src, "tests", name), os.path.join(dst, "tests", name))


SLOW = ("test_a_model_cannot_change_a_file_the_checker_has_still_to_read", "test_a_model_that_ends_its_process_is_no_verdict",
        # (GM8: the tests that run the gate's own command on a model)
        "test_a_high_pass_model_through_the_gates_own_command_is_told_its_true_cause",
        "test_nothing_is_imported_after_the_gates_head_but_ctypes_and_planted_names_are_not_loaded",
        # (GM9: the tests that run the gate's own command, each many times)
        "test_the_verdict_ends_the_models_group", "test_each_stop_by_name_ends_the_models_group",
        "test_an_error_of_any_kind_from_inside_the_gate_ends_the_models_group", "test_each_signal_the_gate_catches_ends_the_models_group",
        "test_what_the_model_sends_is_told_as_what_it_is_through_the_gates_command",
        "test_the_products_and_figures_that_stopped_the_reading_are_each_a_fail_line_through_the_gates_command",
        "test_a_skip_that_leaves_nothing_is_told_in_3bs_words_if_ever_reached")


def slow(test_id):
    """The tests that take most of the file's time: the one that runs the gate on a whole tree, and check 3b's."""
    name = test_id.rsplit(".", 1)[-1]
    return name in SLOW or ".OwnChecks.test_3b_" in test_id


def one_line(text):
    """A text on one line, as the harness writes it: what is not printable written out as an escape, and cut."""
    text = "".join(c if c.isprintable() and c != "\t" else c.encode("unicode_escape").decode("ascii") for c in str(text))
    return text[:300]


def first(err):
    """The first line of what a test reported: the exception's own first line."""
    import traceback
    lines = "".join(traceback.format_exception_only(err[0], err[1])).splitlines()
    return one_line(lines[0] if lines else err[0].__name__)


def failed_or_turned(err):
    """A failure by a test's own assertion ("failed"), or one the test made of an error it caught ("turned")."""
    try:
        text = str(err[1])
    except Exception:
        text = ""
    return "turned" if TURNED in text else "failed"


def run_set(which, outcomes):
    """Run the tests of tests/test_gate_m.py under the current folder: 'fast', 'slow' or 'all', and write each test's
    outcome to the file outcomes, one line each: state, the test's id and the first line it reported, between
    tabs. The state is passed, failed, errored, skipped or not run. (Started by run_tests.)"""
    import unittest
    sys.path.insert(0, os.getcwd())
    suite = unittest.defaultTestLoader.discover("tests", pattern="test_gate_m.py", top_level_dir=".")

    def flat(s):
        for t in s:
            if isinstance(t, unittest.TestSuite):
                for u in flat(t):
                    yield u
            else:
                yield t
    keep = [t for t in flat(suite) if which == "all" or (slow(t.id()) == (which == "slow"))]
    told = {}
    held = []          # errors of a class's or a module's setting up, which stop its tests before they run

    class Result(unittest.TextTestResult):
        def addSuccess(self, test):
            super().addSuccess(test)
            told.setdefault(test.id(), ("passed", ""))

        def addFailure(self, test, err):
            super().addFailure(test, err)
            told[test.id()] = (failed_or_turned(err), first(err))

        def addError(self, test, err):
            super().addError(test, err)
            if not hasattr(test, "_testMethodName"):
                held.append((test.id(), first(err)))
                return
            told[test.id()] = ("errored", first(err))

        def addSkip(self, test, reason):
            super().addSkip(test, reason)
            told[test.id()] = ("skipped", one_line(reason))

        def addSubTest(self, test, subtest, err):
            super().addSubTest(test, subtest, err)
            if err is not None:
                state = failed_or_turned(err) if issubclass(err[0], test.failureException) else "errored"
                told[test.id()] = (state, first(err))

        def addUnexpectedSuccess(self, test):
            super().addUnexpectedSuccess(test)
            told[test.id()] = ("failed", "an unexpected success")

    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=1, resultclass=Result).run(unittest.TestSuite(keep))
    for t in keep:
        tid = t.id()
        if tid in told:
            continue
        where = tid.rsplit(".", 1)[0]
        stop = [(h, f) for h, f in held if h.endswith("(%s)" % where) or h.endswith("(%s)" % where.rsplit(".", 1)[0])]
        told[tid] = ("errored", one_line("%s: %s" % stop[0])) if stop else ("not run", "")
    with io.open(outcomes, "w", encoding="utf-8", newline="\n") as f:
        for tid in sorted(told):
            f.write("%s\t%s\t%s\n" % (told[tid][0], tid, told[tid][1]))
        for h, why in held:
            f.write("held\t%s\t%s\n" % (one_line(h), why))
    return 0 if result.wasSuccessful() else 1


def run_tests(tree, which="all"):
    """Run the tests of the tree's tests/test_gate_m.py. Returns the exit code, each test's (state, first line) by
    its id, and what was printed."""
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    outcomes = os.path.join(tree, "harness-outcomes-%s.txt" % which)
    if os.path.exists(outcomes):
        os.remove(outcomes)
    p = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), "--run-set", which, "--outcomes", outcomes],
                       cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    out = p.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    told = {}
    if os.path.isfile(outcomes):
        with io.open(outcomes, encoding="utf-8") as f:
            for line in f.read().splitlines():
                state, tid, what = line.split("\t", 2)
                if state != "held":
                    told[tid] = (state, what)
    return p.returncode, told, out


def short(tid):
    return tid.rsplit(".", 1)[-1]


def by_failure(caught):
    """The tests among caught that failed by their own assertion. A break caught only by tests that errored is
    told apart (GM8, the lead's added point: an error can come from anything)."""
    return [c for c in caught if c[1] == "failed"]


def caught_in(told, passed):
    """The tests that passed on the unbroken copy and fail or err here, by name: (id, state, first line)."""
    return [(i,) + told[i] for i in sorted(passed) if i in told and told[i][0] in ("failed", "errored", "turned")]


def one(src, brk, quick=False, passed=()):
    """Make one break on a copy and run the tests there. brk None: the unbroken copy. Returns a dict: applied, why
    (if not applied), code, told (each test's outcome), caught (the tests that passed unbroken and fail or err here,
    as (id, state, first line)), how (the time taken, or the end of what was printed if nothing was caught)."""
    work = tempfile.mkdtemp(prefix="openphy-break-")
    try:
        copy_tree(src, work)
        if brk is not None:
            path = os.path.join(work, *target(brk).split("/"))
            text = ""
            if os.path.isfile(path):
                with io.open(path, encoding="utf-8") as f:
                    text = f.read()
            if text.count(brk[1]) != 1:
                return {"applied": False, "why": "its text is found %d times in %s" % (text.count(brk[1]), target(brk)), "code": None,
                        "told": {}, "caught": [], "how": ""}
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text.replace(brk[1], brk[2]))
        t0 = time.time()
        note = ""
        if quick and brk is not None:
            code, told, out = run_tests(work, "fast")
            caught = caught_in(told, passed)
            if by_failure(caught):            # (only an error among the fast tests: the slow ones are run too)
                note = " (the slow tests not run)"
            else:
                slow_code, slow_told, slow_out = run_tests(work, "slow")
                told = dict(told, **slow_told)                 # (the fast tests' errors are kept: GM8)
                code, out = code or slow_code, out + slow_out
        else:
            code, told, out = run_tests(work)
        caught = caught_in(told, passed)
        how = "%.0f s%s" % (time.time() - t0, note)
        if brk is not None and not caught and code != 0:
            how += "; the tests did not pass, and named no test that passed unbroken:\n" + out[-2000:]
        return {"applied": True, "why": "", "code": code, "told": told, "caught": caught, "how": how, "out": out}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def choose(only):
    """The breaks named, each by its whole name. A name that is no break's stops the harness."""
    if only is None:
        return list(BREAKS)
    wanted = list(only)
    names = set(b[0] for b in BREAKS)
    unknown = [w for w in wanted if w not in names]
    if unknown:
        raise SystemExit("no break is named %s (--only takes one whole name each time; --list shows them)" % ", ".join(repr(w) for w in unknown))
    return [b for b in BREAKS if b[0] in wanted]


def main(argv):
    ap = argparse.ArgumentParser(description="Deliberate breaks of gate M's checker.")
    ap.add_argument("--tree", default=ROOT, help="the tree whose checker is broken and whose tests are run (default: this one)")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--only", action="append", default=None, help="a break, by its whole name; give it once for each break")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--quick", action="store_true", help="run the fast tests first, and the slow ones only if no fast test catches the break")
    ap.add_argument("--part", default=None, help="FROM:TO, the breaks of the list from FROM up to TO (counted from 0)")
    ap.add_argument("--out", default=None, help="also write each line to this file")
    ap.add_argument("--run-set", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--outcomes", default=None, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.run_set:
        return run_set(args.run_set, args.outcomes)
    names = [b[0] for b in BREAKS]
    if len(set(names)) != len(names):
        raise SystemExit("two breaks have the same name")
    chosen = choose(args.only)
    if args.part:
        a, b = args.part.split(":")
        chosen = chosen[int(a or 0):int(b) if b else None]
    src = os.path.abspath(args.tree)
    if args.list:
        bad = []
        for brk in chosen:
            path = os.path.join(src, *target(brk).split("/"))
            with io.open(path, encoding="utf-8") as f:
                count = f.read().count(brk[1])
            if count != 1:
                bad.append((brk[0], count))
        for n, c in bad:
            print("NOT ONCE  %s (found %d times)" % (n, c))
        print("%d breaks, %d whose text is not found once" % (len(chosen), len(bad)))
        return 1 if bad or not chosen else 0
    if args.out:
        global OUT
        if os.path.dirname(args.out):
            os.makedirs(os.path.dirname(args.out), exist_ok=True)
        OUT = io.open(args.out, "w", encoding="utf-8", newline="\n")
    say("tree: %s; %d breaks, %d at a time%s" % (src, len(chosen), args.jobs, "; the slow tests only where no fast one catches" if args.quick else ""))
    snap = tempfile.mkdtemp(prefix="openphy-breaks-from-")      # the tree as it is now: editing it during the run changes nothing
    try:
        copy_tree(src, snap)
        return run_all(snap, chosen, args.jobs, args.quick)
    finally:
        shutil.rmtree(snap, ignore_errors=True)


def run_all(src, chosen, jobs, quick):
    """Returns 0 only if at least one break was chosen, every break was applied, and every one was caught; 2 if the
    tests do not pass on the unbroken copy or nothing was chosen; 1 otherwise."""
    if not chosen:
        say("no break was chosen, so nothing was tried: that is not a success")
        return 2
    t0 = time.time()
    base = one(src, None)
    told = base["told"]
    bad = sorted((i, s, f) for i, (s, f) in told.items() if s not in ("passed", "skipped"))
    passed = set(i for i, (s, _) in told.items() if s == "passed")
    if base["code"] != 0 or bad or not passed:
        say("the tests do not pass on the unbroken checker, so no break means anything. The tests that did not pass (%s):" % base["how"])
        for i, s, f in bad:
            say("  %s  %s: %s" % (s, short(i), f))
        if not bad:
            say("  (no test is named: the end of what was printed follows)\n" + base.get("out", "")[-2000:])
        return 2
    say("unbroken: %d tests pass, %d skipped (%s)" % (len(passed), sum(1 for s, _ in told.values() if s == "skipped"), base["how"]))
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {pool.submit(one, src, b, quick, passed): b[0] for b in chosen}
        for fu in concurrent.futures.as_completed(futures):
            name = futures[fu]
            r = fu.result()
            results[name] = r
            say("  done %d of %d (%s, %s)" % (len(results), len(chosen), name, r["how"].split("\n")[0] if r["applied"] else "not applied"))
    applied = caught_n = only_error = 0
    for name in [b[0] for b in chosen]:
        r = results[name]
        if not r["applied"]:
            say("NOT APPLIED  %s: %s" % (name, r["why"]))
            continue
        applied += 1
        if r["caught"]:
            caught_n += 1
            only_error += 0 if by_failure(r["caught"]) else 1
            say("%s %s: by %s%s" % ("CAUGHT      " if by_failure(r["caught"]) else "CAUGHT ONLY BY AN ERROR", name, ", ".join("%s (%s)" % (short(i), s) for i, s, _ in r["caught"]),
                                             " (the slow tests not run)" if "(the slow tests not run)" in r["how"] else ""))
        else:
            say("NOT CAUGHT   %s%s" % (name, "" if r["code"] == 0 else ": " + r["how"].split("; ", 1)[-1]))
    say("%d of %d breaks caught, %d of them only by an error%s; %.0f s" % (caught_n, applied, only_error,
                                                                         "" if applied == len(chosen) else " (%d not applied to this tree)" % (len(chosen) - applied), time.time() - t0))
    if only_error:
        return 1              # (a break caught only by an error is not caught by a test's own assertion)
    return 0 if caught_n == applied == len(chosen) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
