"""The runs gate F1 does not make, on the generator's own stage (inside the image; README.md, "What the gate cannot see").

    python3 -I -B cells/ring/cannot_see.py PART [--option core_regulated] [--jobs N]

PART is one of:
  startup   start-up from rest: no .ic and no .nodeset, the supply ramped from 0 V in 2 ns, the control ramped with it
            as the same share of the supply; at the slow and the fast corner, at the control's ends and middle; once
            with no noise at all and once with small seeded noise currents on the eight nodes; it prints whether the
            ring oscillates after the first half of the run, the eight phases' order, each phase's differential
            swing and common mode, and the largest common-mode swing against the differential one
  typical   the typical corner (the profile's tt section) at 27 C: the frequency at each end of the control, at the
            option's slow and fast supplies
  duty      each phase's duty cycle at 1.25, 1.5 and 1.62 GHz at the slow corner (the control tuned there), nominal
            and under the kit's mismatch (mm_ok=1 on every device line, 12 seeds)
  fine      the tuning curve at 49 points (four times the gate's 13) at the slow and the fast corner: every point's
            frequency, and any turn (the frequency not strictly monotonic) or hole (a point that does not oscillate
            inside the run of points that do)
  spacing   the eight phases' spacing under mismatch at the fast corner, and at 1.4 and 1.56 GHz at the slow corner
            (between the gate's three), 12 seeds each
  supply    the static supply sensitivity at the slow corner: the control tuned to 1.25 GHz, then held while the ring's
            supply moves 25, 50 and 100 mV either way; each run 40 ns, so that a ring slowed to 0.25 GHz still
            gives five cycles after the first 40 percent
  scaled    a profile's gate delays times k (--scales, default 1, 1.5 and 0.67), nothing else changed, as check 5c
            changes them: the generator's prediction, the method's tail current I_t, the resistor it writes, and the
            stage it writes simulated at the slow corner, loaded, at 13 points of the control: frequency, swing and
            the ring's supply current
  window    the control held (--vctl) at a ring supply (--supply-v), slow corner, in runs of --windows ns (default 8,
            16 and 40): phase 0's rising crossings over the run, after its first half, and in its last 4 ns; and in
            the longest run, how many rising crossings a 4 ns window holds as its start moves through the second half
Loads are four stage inputs a phase, the stage input measured at each corner as gate F1 measures it.
"""
import argparse
import io
import json
import math
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import ringsim    # noqa: E402
import generate   # noqa: E402
import ring       # noqa: E402
from spec import profile as profile_mod   # noqa: E402

PROFILES = {"ihp-sg13g2": "profiles/ihp-sg13g2.json", "sky130A": "profiles/sky130A.json"}
OPTIONS = {"ihp-sg13g2": {"core_regulated": (0.9, 1.0), "io_regulated": (1.2, 1.2)}, "sky130A": {"kit_corners": (1.6, 1.95)}}


def stage_text(kit, option):
    tmp = tempfile.mkdtemp()
    try:
        sup = os.path.join(tmp, "s.json")
        with io.open(sup, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"kit": kit, "options": {o: {"slow_v": s, "fast_v": fv} for o, (s, fv) in OPTIONS[kit].items()}}, f)
        files, pred = generate.build(os.path.join(ROOT, PROFILES[kit]), sup)
    finally:
        shutil.rmtree(tmp)
    return files["ring_stage.%s.spice" % option], pred


def corner(prof, name, v, temp=None, section=None):
    c = prof.corner(name)
    return {"process_section": section or c["process_section"], "supply_v": v,
            "temperature_c": c["temperature_c"] if temp is None else temp}


def with_mm(text, kit):
    return "\n".join(l + " mm_ok=1" if l.startswith("X") and kit == "ihp-sg13g2" else l for l in text.split("\n"))


class Ring(object):
    def __init__(self, kit, text, cor, v, ns=12.0):
        self.kit, self.text, self.cor, self.v, self.ns = kit, text, cor, v, ns
        self.cin = self.cin_at = None

    def measure_cin(self):
        grid = [round(self.v * k / 12.0, 6) for k in range(13)]
        for vc in reversed(grid):
            body, _ = ringsim.ring_body(self.text, ["ring_stage"] * 4, self.v, vc, 0.0, self.ns, 1.0, 5.0, "wave.txt", ammeters=True)
            tab, why = ringsim.run(self.kit, self.cor, body, "cs_cin")
            if tab is None:
                continue
            a = ringsim.analyse(tab, 0.4 * self.ns * 1e-9)
            if a.get("oscillates") and a.get("cycles", 0) >= 4 and min(a["swing_diff_v"]) >= 0.4 * self.v:
                self.cin, self.cin_at = ringsim.charge_cin(tab, 0.4 * self.ns * 1e-9), vc
                return self.cin
        raise SystemExit("the unloaded ring oscillates at no point of the control")

    def point(self, vc, text=None, seed=None, section=None, ns=None, **kw):
        ns = ns or self.ns
        cor = dict(self.cor)
        if section:
            cor["process_section"] = section
        body, _ = ringsim.ring_body(text or self.text, ["ring_stage"] * 4, self.v, vc, 4.0 * self.cin, ns, 1.0, 5.0, "wave.txt", **kw)
        tab, why = ringsim.run(self.kit, cor, body, "cs_pt", seed=seed)
        if tab is None:
            return {"oscillates": False, "why": why}
        a = ringsim.analyse(tab, 0.5 * ns * 1e-9 if kw.get("ramp_ns") else 0.4 * ns * 1e-9)
        a["ok"] = bool(a.get("oscillates") and a.get("cycles", 0) >= 4 and min(a["swing_diff_v"]) >= 0.4 * self.v and a.get("spread", 1) <= 0.02)
        return a


def fmt_point(vc, a):
    if not a.get("oscillates"):
        return "vctl %.4f: no oscillation (%s)" % (vc, a.get("why", "")[:100])
    return ("vctl %.4f: %.5g GHz, swing %.3f-%.3f V, common mode %.3f V, duty %.4f-%.4f, in order %s%s"
            % (vc, a["f_ghz"], min(a["swing_diff_v"]), max(a["swing_diff_v"]), sum(a["cm_mean_v"]) / 4,
               min(a["duty"]), max(a["duty"]), a["in_order"], "" if a["ok"] else "  (NOT counted: swing, cycles or spread)"))


def tune(r, target, pts, text=None):
    """The control for the frequency target by the sweep's points, then up to three secant steps (within 0.5 %)."""
    vc = None
    for (v1, f1), (v2, f2) in zip(pts, pts[1:]):
        if min(f1, f2) <= target <= max(f1, f2) and f1 != f2:
            vc = v1 + (v2 - v1) * (target - f1) / (f2 - f1)
    if vc is None:
        return None, None
    a = r.point(vc, text=text)
    prev = None
    for _ in range(3):
        if abs(a["f_ghz"] / target - 1) < 0.005:
            break
        if prev is None:
            near = sorted(pts, key=lambda p: abs(p[0] - vc))[:2]
            slope = (near[1][1] - near[0][1]) / (near[1][0] - near[0][0])
        else:
            slope = (a["f_ghz"] - prev[1]) / (vc - prev[0]) if vc != prev[0] else slope
        prev = (vc, a["f_ghz"])
        vc = vc + (target - a["f_ghz"]) / slope
        a = r.point(vc, text=text)
    return vc, a


def sweep(r, n, jobs):
    grid = [round(r.v * k / (n - 1.0), 6) for k in range(n)]
    res = ringsim.pmap(lambda vc: r.point(vc), grid, jobs)
    return grid, res


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("startup", "typical", "duty", "fine", "spacing", "supply", "scaled", "window"))
    ap.add_argument("--kit", default="ihp-sg13g2")
    ap.add_argument("--option", default="core_regulated")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--seeds", type=int, default=12)
    ap.add_argument("--ns", type=float, default=20.0, help="startup: the run's length")
    ap.add_argument("--vctl-shares", default="0,0.5,1", help="startup: the control's points, as shares of the supply")
    ap.add_argument("--scales", default="1,1.5,0.67", help="scaled: the factors on the profile's gate delays")
    ap.add_argument("--supply-v", type=float, default=None, help="window: the ring's supply (default the slow one)")
    ap.add_argument("--vctl", type=float, default=None, help="window: the control, held")
    ap.add_argument("--windows", default="8,16,40", help="window: the runs' lengths, ns")
    a = ap.parse_args(argv)
    t0 = time.time()
    prof = profile_mod.load(os.path.join(ROOT, PROFILES[a.kit]))
    text, pred = stage_text(a.kit, a.option)
    v_slow, v_fast = OPTIONS[a.kit][a.option]
    print("kit %s, option %s (%g V slow, %g V fast); predicted %s" % (a.kit, a.option, v_slow, v_fast, json.dumps(pred["options"][a.option])))

    if a.part == "startup":
        for cname, v in (("slow", v_slow), ("fast", v_fast)):
            r = Ring(a.kit, text, corner(prof, cname, v), v, ns=a.ns)
            r.measure_cin()
            print("%s corner, %g V: stage input %.2f fF (at vctl %g); runs of %g ns" % (cname, v, r.cin * 1e15, r.cin_at, a.ns))
            jobs = []
            for vc in [round(v * float(x), 6) for x in a.vctl_shares.split(",")]:
                for noise in (None, (7, 1e-24, 5.0)):
                    jobs.append((vc, noise))
            res = ringsim.pmap(lambda j: (j, r.point(j[0], kick=False, ramp_ns=2.0, ctl_follows=True, noise=j[1], ns=a.ns)), jobs, a.jobs)
            for (vc, noise), x in res:
                tag = "no noise" if noise is None else "noise currents %g A2/Hz (seed %d)" % (noise[1], noise[0])
                line = fmt_point(vc, x)
                if x.get("oscillates"):
                    cm_pp = max(x["cm_pp_v"])
                    line += "; common-mode swing at most %.4f V against differential %.3f V; period spread %.4f over %s cycles; positions %s" % (
                        cm_pp, min(x["swing_diff_v"]), x.get("spread", float("nan")), x.get("cycles"), " ".join("%.4f" % p for p in x["positions_turn"]))
                print("  start from rest, %s: %s" % (tag, line))

    elif a.part == "typical":
        for v in sorted(set((v_slow, v_fast))):
            r = Ring(a.kit, text, corner(prof, "typical", v, temp=27.0), v)
            r.measure_cin()
            print("typical corner (section %s), 27 C, %g V: stage input %.2f fF (at vctl %g)" % (r.cor["process_section"], v, r.cin * 1e15, r.cin_at))
            for vc, x in zip((0.0, v), ringsim.pmap(lambda vc: r.point(vc), [0.0, v], 2)):
                print("  " + fmt_point(vc, x))

    elif a.part in ("duty", "spacing"):
        todo = [("slow", v_slow, (1.25, 1.5, 1.62))] if a.part == "duty" else [("fast", v_fast, (1.25, 1.62)), ("slow", v_slow, (1.4, 1.56))]
        for cname, v, freqs in todo:
            r = Ring(a.kit, text, corner(prof, cname, v), v)
            r.measure_cin()
            grid, res = sweep(r, 13, a.jobs)
            pts = [(vc, x["f_ghz"]) for vc, x in zip(grid, res) if x.get("ok")]
            print("%s corner, %g V: stage input %.2f fF; sweep %s" % (cname, v, r.cin * 1e15, "; ".join("%.3f %.4g" % p for p in pts)))
            mm = with_mm(text, a.kit)
            sect = prof.corner(cname)["process_section"] + "_mismatch"
            for fs in freqs:
                vc, nom = tune(r, fs, pts)
                if vc is None:
                    print("  %.3g GHz: not in the sweep" % fs)
                    continue
                runs = ringsim.pmap(lambda s: r.point(vc, text=mm, seed=s, section=sect), list(range(1, a.seeds + 1)), a.jobs)
                good = [x for x in runs if x.get("oscillates") and "positions_turn" in x]
                print("  %.3g GHz: nominal %s" % (fs, fmt_point(vc, nom)))
                print("    nominal duty by phase %s" % " ".join("%.4f" % d for d in nom["duty"]))
                if good:
                    duty = [d for x in good for d in x["duty"]]
                    npos = [p - sum(nom["positions_turn"]) / 8 for p in nom["positions_turn"]]
                    devs = [[p - sum(x["positions_turn"]) / 8 - c for p, c in zip(x["positions_turn"], npos)] for x in good]
                    sd = math.sqrt(sum(d * d for dv in devs for d in dv) / (8.0 * len(devs)))
                    err = [p - k / 8.0 for k, p in enumerate(nom["positions_turn"])]
                    print("    under mismatch (%s, %d seeds of %d): duty %.4f to %.4f; pooled sd of the positions %.5f turn (%.3f ps); "
                          "nominal spread %.5f; nominal spread + 6 sd %.5f turn"
                          % (sect, len(good), len(runs), min(duty), max(duty), sd, sd / (nom["f_ghz"] * 1e9) * 1e12,
                             max(err) - min(err), max(err) - min(err) + 6 * sd))

    elif a.part == "supply":
        r = Ring(a.kit, text, corner(prof, "slow", v_slow), v_slow)
        r.measure_cin()
        grid, res = sweep(r, 13, a.jobs)
        pts = [(vc, x["f_ghz"]) for vc, x in zip(grid, res) if x.get("ok")]
        vc, nom = tune(r, 1.25, pts)
        print("slow corner, %g V: stage input %.2f fF; the control for 1.25 GHz %.4f V: %s" % (v_slow, r.cin * 1e15, vc, fmt_point(vc, nom)))
        steps = (-0.1, -0.05, -0.025, 0.025, 0.05, 0.1)

        def at(dv):
            q = Ring(a.kit, text, corner(prof, "slow", v_slow + dv), v_slow + dv, ns=40.0)
            q.cin = r.cin
            return q.point(vc)
        for dv, x in zip(steps, ringsim.pmap(at, steps, a.jobs)):
            extra = ""
            if x.get("oscillates"):
                extra = "; %+.1f%% per 100 mV" % ((x["f_ghz"] / nom["f_ghz"] - 1) / dv * 0.1 * 100)
            print("  supply %+.3f V (%.3f V), vctl held: %s%s" % (dv, v_slow + dv, fmt_point(vc, x), extra))

    elif a.part == "scaled":
        figs = generate.read_json(generate.FIGURES, "the figures file")
        base_cin = None
        for k in [float(x) for x in a.scales.split(",")]:
            tmp = tempfile.mkdtemp()
            try:
                with io.open(os.path.join(ROOT, PROFILES[a.kit]), encoding="utf-8") as f:
                    data = json.load(f)
                for c in data["gate_delay_ps"].values():
                    c["value"] = c["value"] * k
                pp, sup = os.path.join(tmp, "p.json"), os.path.join(tmp, "s.json")
                with io.open(pp, "w", encoding="utf-8", newline="\n") as f:
                    json.dump(data, f)
                with io.open(sup, "w", encoding="utf-8", newline="\n") as f:
                    json.dump({"kit": a.kit, "options": {o: {"slow_v": s, "fast_v": fv} for o, (s, fv) in OPTIONS[a.kit].items()}}, f)
                try:
                    files, pk = generate.build(pp, sup)
                    sz = ring.size(profile_mod.load(pp), figs, v_slow)
                except ring.RingError as exc:
                    print("gate delays times %g: the generator refused: %s" % (k, exc))
                    continue
            finally:
                shutil.rmtree(tmp)
            tk = files["ring_stage.%s.spice" % a.option]
            rline = [l for l in tk.split("\n") if l.startswith("XR1_0 ")][0]
            print("gate delays times %g: predicted %s; the method's I_t %.3f mA a stage, %.2f mA for the four stages; "
                  "R %.2f ohm; the resistor line %s" % (k, json.dumps(pk["options"][a.option]), sz["steps"]["i_t_ma"],
                                                     4 * sz["steps"]["i_t_ma"], sz["steps"]["r_ohm"], rline))
            r = Ring(a.kit, tk, corner(prof, "slow", v_slow), v_slow)
            try:
                r.measure_cin()
                note = "measured on this stage in the unloaded ring at vctl %g" % r.cin_at
                if base_cin is None:
                    base_cin = r.cin
            except SystemExit:
                if base_cin is None:
                    print("  the unloaded ring oscillates at no point of the control, and no other stage input is at hand")
                    continue
                r.cin = base_cin
                note = "this stage's unloaded ring oscillates at no point of the control, so the first stage's input is used"
            grid, res = sweep(r, 13, a.jobs)
            print("  slow corner, %g V: stage input %.2f fF (%s); the load on each phase 4 of them" % (v_slow, r.cin * 1e15, note))
            for vc, x in zip(grid, res):
                line = fmt_point(vc, x)
                if "swing_diff_v" in x and not x.get("oscillates"):
                    line += "; smallest differential swing %.4f V" % min(x["swing_diff_v"])
                if "i_supply_a" in x:
                    line += "; supply current %.2f mA" % (x["i_supply_a"] * 1e3)
                print("    " + line)

    elif a.part == "window":
        r = Ring(a.kit, text, corner(prof, "slow", v_slow), v_slow)
        r.measure_cin()
        v = v_slow if a.supply_v is None else a.supply_v
        if a.vctl is None:
            raise SystemExit("window: give --vctl")
        print("slow corner: stage input %.2f fF (measured at %g V, vctl %g); the ring at %g V, vctl held at %g V"
              % (r.cin * 1e15, v_slow, r.cin_at, v, a.vctl))
        cor = corner(prof, "slow", v)

        def run_ns(ns):
            body, _ = ringsim.ring_body(text, ["ring_stage"] * 4, v, a.vctl, 4.0 * r.cin, ns, 1.0, 5.0, "wave.txt")
            tab, why = ringsim.run(a.kit, cor, body, "cs_win")
            return ns, tab, why
        longest = None
        for ns, tab, why in ringsim.pmap(run_ns, [float(x) for x in a.windows.split(",")], a.jobs):
            if tab is None:
                print("  %g ns: the run failed (%s)" % (ns, why[:100]))
                continue
            t = tab["time"]
            d0 = [p - n for p, n in zip(tab["v(p0)"], tab["v(n0)"])]
            rise = ringsim.crossings(t, d0, True)
            half = [c for c in rise if c >= 0.5 * ns * 1e-9]
            last4 = [c for c in rise if c >= (ns - 4.0) * 1e-9]
            x = ringsim.analyse(tab, 0.5 * ns * 1e-9)
            print("  %g ns: %d rising crossings of phase 0 over the run, %d after its first half, %d in its last 4 ns; "
                  "second half: %s" % (ns, len(rise), len(half), len(last4), fmt_point(a.vctl, dict(x, ok=x.get("oscillates", False)))
                                       if x.get("oscillates") else "no oscillation (%s)" % x.get("why")))
            if longest is None or ns > longest[0]:
                longest = (ns, rise)
        if longest:
            ns, rise = longest
            counts = {}
            for j in range(int((0.5 * ns - 4.0) * 100) + 1):
                t0_ = 0.5 * ns * 1e-9 + j * 1e-11
                n = sum(1 for c in rise if t0_ <= c < t0_ + 4e-9)
                counts[n] = counts.get(n, 0) + 1
            print("  in the %g ns run, a 4 ns window starting every 10 ps from %g to %g ns holds: %s rising crossings"
                  % (ns, 0.5 * ns, ns - 4.0, ", ".join("%d in %d windows" % (n, c) for n, c in sorted(counts.items()))))

    elif a.part == "fine":
        for cname, v in (("slow", v_slow), ("fast", v_fast)):
            r = Ring(a.kit, text, corner(prof, cname, v), v)
            r.measure_cin()
            grid, res = sweep(r, 49, a.jobs)
            print("%s corner, %g V: stage input %.2f fF (at vctl %g); 49 points" % (cname, v, r.cin * 1e15, r.cin_at))
            for vc, x in zip(grid, res):
                print("  " + fmt_point(vc, x))
            ok = [k for k, x in enumerate(res) if x.get("ok")]
            fs = [res[k]["f_ghz"] for k in ok]
            run_ = bool(ok) and ok == list(range(ok[0], ok[-1] + 1))
            down = all(b < a_ for a_, b in zip(fs, fs[1:]))
            up = all(b > a_ for a_, b in zip(fs, fs[1:]))
            turns = [grid[ok[k + 1]] for k in range(len(fs) - 2) if (fs[k + 1] - fs[k]) * (fs[k + 2] - fs[k + 1]) <= 0]
            print("  => %d of 49 points count; one unbroken run: %s; strictly %s; turns at %s; %.4g to %.4g GHz"
                  % (len(ok), run_, "falling" if down else ("rising" if up else "NEITHER"), turns or "none",
                     min(fs) if fs else float("nan"), max(fs) if fs else float("nan")))
    print("time %.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
