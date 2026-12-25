"""Design run (CT1): several variants of one table of sizes, each on a few cases of CT1's own bench, in one call.

    python3 -I -B cells/txstage/design/run2.py OUTDIR BASE.json VARIANTS.json [CASESET]
    python3 -I -B cells/txstage/design/run2.py OUTDIR NETLIST.spice - CASESET [DRAINS_PF [EDGES_PS]]

VARIANTS.json: {"name": {"dotted.key": value, ...}, ...}; "base" with no changes is always run first.
CASESET: "tone" (default: clean 5 Gb/s 6 dB 1.016 pF with probes, the 1 MHz tone at 90 and 270 degrees, 2.5 GHz at
0 and 180, 5 Gb/s 3.5 dB 0.484 pF, 2.5 Gb/s 6 dB 1.016 pF and 3.5 dB 0.484 pF, the held operating point) or
"eye" (the clean cases and the operating point only), "pad", "padtone", "sup", or "final" (a netlist as written,
on every judged line's cases as CT1's bench has them); and, added in round 2:
  "follow"  the tones of the uncorrelated jitter at both rates, eight phases each, with the clocks on the gate's
            ideal source (fixed levels) and again with each clock's high level following v(vdd), tone and all;
  "corners" 5 Gb/s 6 dB at the top capacitance and 3.5 dB at the bottom, at the slow corner and at tt 1.2 V
            25 C, ss 1.32 V 125 C, tt 1.32 V 25 C and ff 1.32 V -40 C;
  "adm"     held still in bit 0's window: the operating point with the inputs' currents, the outputs' own
            admittance (no pad network), and the admittance of clock inputs 0, 1, 2, 3, of data inputs 0, 1, 2, 3
            and of the supply vdd (data inputs 1 to 3 and vdd added in round 3);
  "ideal"   no stage: the gate README's ideal source (as bench.ideal_lines writes it) with edges of 1, 30, 50 and
            70 ps (or EDGES_PS, comma-separated: round 3), alone and with each of DRAINS_PF (comma-separated, pF a
            side) on its outputs, at both rates, at the top capacitance, three times it, and three times the pad's
            plus the protection.
Each eye's row gives the slowest slew at a crossing (slew=) and, from round 3, the median (slew_med=).
Prints one row per variant and case, and each control's closure (the top capacitance's width less the larger
capacitance's); keeps each variant's netlist and waveforms under OUTDIR/<name>/.
"""
import re
import copy
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CELL))
sys.path.insert(0, ROOT)
sys.path.insert(0, CELL)
sys.path.insert(0, HERE)
import numpy as np                     # noqa: E402
from spec import profile as profile_mod  # noqa: E402
from sim import kits                   # noqa: E402
import txstage                         # noqa: E402
import bench                           # noqa: E402
from run1 import PROBES                # noqa: E402


def setp(d, path, value):
    keys = path.split(".")
    for k in keys[:-1]:
        d = d[int(k)] if isinstance(d, list) else d.setdefault(k, {})
    last = keys[-1]
    if isinstance(d, list):
        d[int(last)] = value
    elif value is None:
        d.pop(last, None)
    else:
        d[last] = value


CORNERS = [("tt120", {"process_section": "tt", "supply_v": 1.2, "temperature_c": 25.0}),
           ("ss132", {"process_section": "ss", "supply_v": 1.32, "temperature_c": 125.0}),
           ("tt132", {"process_section": "tt", "supply_v": 1.32, "temperature_c": 25.0}),
           ("ff132", {"process_section": "ff", "supply_v": 1.32, "temperature_c": -40.0})]
TONES = {5.0: ((1e6, "1m"), (1e7, "10m"), (1e8, "100m"), (2.5e9, "2g5")),
         2.5: ((1e6, "1m"), (1e7, "10m"), (1e8, "100m"), (1.25e9, "1g25"))}


def cases_of(which, tg, name, drains=(), edges=(1.0, 30.0, 50.0, 70.0)):
    caps = tg["pad_model"]["total_capacitance_pf"]
    top, bot = max(caps), min(caps)
    prot = tg["pad_model"]["protection_capacitance_pf"]["value"]
    pad3 = 3 * (top - prot) + prot
    if which == "follow":
        out = []
        for r, rk in ((5.0, "5g"), (2.5, "2g5")):
            out.append(bench.Case(r, 6.0, top, key=name + "/%s_6db_top" % rk))
            for follow in (False, True):
                for f_hz, fk in TONES[r]:
                    for ph in range(0, 360, 45):
                        out.append(bench.Case(r, 6.0, top, tone=(f_hz, float(ph)), clocks_follow_vdd=follow,
                                              key=name + "/%s_tone%s%s_%d" % (rk, fk, "_f" if follow else "", ph)))
        out.append(bench.Case(5.0, 6.0, top, still="noise", key=name + "/noise"))
        return out
    if which == "corners":
        out = []
        for ck, c in [("slow", None)] + CORNERS:
            out.append(bench.Case(5.0, 6.0, top, corner=c, key=name + "/5g_6db_top_%s" % ck))
            out.append(bench.Case(5.0, 3.5, bot, corner=c, key=name + "/5g_3db_bot_%s" % ck))
        return out
    if which == "adm":
        out = [bench.Case(5.0, 6.0, top, still="op", currents=True, key=name + "/op"),
               bench.Case(5.0, 6.0, top, still="adm", adm="out", key=name + "/adm_out")]
        out += [bench.Case(5.0, 6.0, top, still="adm", adm=a, key=name + "/adm_" + a)
                for a in ("vph0", "vph2", "vph4", "vph6", "vd0", "vd1", "vd2", "vd3", "vdd")]
        return out
    if which == "ideal":
        out = []
        for r, rk in ((5.0, "5g"), (2.5, "2g5")):
            for edge in edges:
                for cd in (0.0,) + tuple(drains):
                    for c, ck in ((top, "top"), (3 * top, "3x"), (pad3, "3pad")):
                        out.append(bench.Case(r, 6.0, c, ideal={"edge_ps": edge, "cd_pf": cd},
                                              key=name + "/%s_6db_%s@e%g_cd%g" % (rk, ck, edge, cd)))
        return out
    out = [bench.Case(5.0, 6.0, top, key=name + "/5g_6db_top", probes=PROBES),
           bench.Case(5.0, 3.5, bot, key=name + "/5g_3db_bot"),
           bench.Case(2.5, 6.0, top, key=name + "/2g5_6db_top"),
           bench.Case(2.5, 3.5, bot, key=name + "/2g5_3db_bot"),
           bench.Case(5.0, 6.0, top, still="op", key=name + "/op", probes=PROBES),
           bench.Case(5.0, 6.0, top, still="noise", key=name + "/noise")]
    if which == "final":
        # the generator's netlist on the judged lines' cases as CT1's bench has them: the eight eyes, the clock
        # errors, the tones at eight phases, the random part, the polarity, and the control at both rates
        out = [out[0]] + [bench.Case(r, lv, c, key=name + "/%s_%s_%s" % (rk, lk, ck))
                          for r, rk in ((5.0, "5g"), (2.5, "2g5")) for lv, lk in ((3.5, "3db"), (6.0, "6db"))
                          for c, ck in ((bot, "bot"), (top, "top")) if not (r == 5.0 and lv == 6.0 and c == top)]
        out += [bench.Case(5.0, 6.0, top, still="op", key=name + "/op", probes=PROBES),
                bench.Case(5.0, 6.0, top, still="noise", key=name + "/noise")]
        for r, rk in ((5.0, "5g"), (2.5, "2g5")):
            out.append(bench.Case(r, 6.0, 3 * top, key=name + "/%s_6db_3x" % rk))
            out.append(bench.Case(r, 6.0, 3 * (top - prot) + prot, key=name + "/%s_6db_3pad" % rk))
        for f_hz, fk in ((1e6, "1m"), (1e7, "10m"), (1e8, "100m"), (2.5e9, "2g5")):
            for ph in range(0, 360, 45):
                out.append(bench.Case(5.0, 6.0, top, tone=(f_hz, float(ph)), key=name + "/5g_tone%s_%d" % (fk, ph)))
        u = 0.025
        out.append(bench.Case(5.0, 6.0, top, p=(u, -u, u, -u), key=name + "/5g_p+-+-"))
        out.append(bench.Case(5.0, 6.0, top, p=(u, u, -u, -u), key=name + "/5g_p++--"))
        out.append(bench.Case(5.0, 6.0, top, p=(-u, u, u, -u), d=(0.01, -0.01, 0.01, -0.01), key=name + "/5g_p-++-d"))
        return out
    if which == "pad2":
        # the control at both rates (the top capacitance and three times the pad's plus the protection), and the
        # 2.5 GHz tone at four phases at 5 Gb/s
        out = [out[0], out[2]]
        for r, rk in ((5.0, "5g"), (2.5, "2g5")):
            out.append(bench.Case(r, 6.0, 3 * (top - prot) + prot, key=name + "/%s_6db_3pad" % rk))
        for ph in (0.0, 90.0, 180.0, 270.0):
            out.append(bench.Case(5.0, 6.0, top, tone=(2.5e9, ph), key=name + "/5g_tone2g5_%d" % ph))
        return out
    if which == "pad":
        return [out[0], out[1], out[4],
                bench.Case(5.0, 6.0, 3 * top, key=name + "/5g_6db_3x", probes=PROBES),
                bench.Case(5.0, 6.0, 3 * (top - prot) + prot, key=name + "/5g_6db_3pad")]
    if which == "padtone":
        out = [out[0], out[1],
               bench.Case(5.0, 6.0, 3 * top, key=name + "/5g_6db_3x"),
               bench.Case(5.0, 6.0, 3 * (top - prot) + prot, key=name + "/5g_6db_3pad")]
        for ph in (0.0, 90.0, 180.0, 270.0):
            out.append(bench.Case(5.0, 6.0, top, tone=(2.5e9, ph), key=name + "/5g_tone2g5_%d" % ph))
        return out
    if which == "sup":
        out = [out[0]]
        for ph in (0.0, 90.0, 180.0, 270.0):
            out.append(bench.Case(5.0, 6.0, top, tone=(2.5e9, ph), key=name + "/5g_tone2g5_%d" % ph, probes=PROBES))
        return out
    if which == "tone":
        for ph in (90.0, 270.0):
            out.append(bench.Case(5.0, 6.0, top, tone=(1e6, ph), key=name + "/5g_tone1m_%d" % ph, probes=PROBES))
        for ph in (0.0, 180.0):
            out.append(bench.Case(5.0, 6.0, top, tone=(1e8, ph), key=name + "/5g_tone100m_%d" % ph))
        for ph in (0.0, 90.0, 180.0, 270.0):
            out.append(bench.Case(5.0, 6.0, top, tone=(2.5e9, ph), key=name + "/5g_tone2g5_%d" % ph, probes=PROBES))
    if which in ("tone", "full"):
        out.append(bench.Case(5.0, 6.0, 3 * top, key=name + "/5g_6db_3x"))
        u = 0.025
        out.append(bench.Case(5.0, 6.0, top, p=(u, -u, u, -u), key=name + "/5g_p+-+-"))
        out.append(bench.Case(5.0, 6.0, top, p=(u, u, -u, -u), key=name + "/5g_p++--"))
        out.append(bench.Case(5.0, 6.0, top, p=(-u, u, u, -u), d=(0.01, -0.01, 0.01, -0.01), key=name + "/5g_p-++-d"))
    return out


def main():
    outdir, base_path, var_path = sys.argv[1], sys.argv[2], sys.argv[3]
    which = sys.argv[4] if len(sys.argv) > 4 else "tone"
    drains = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else []
    edges = tuple(float(x) for x in sys.argv[6].split(",")) if len(sys.argv) > 6 else (1.0, 30.0, 50.0, 70.0)
    netlists, cases = {}, []
    if base_path.endswith(".spice"):
        # a netlist as written (the generator's): run as it is, under the name "gen"; no variants
        with io.open(base_path, encoding="utf-8") as f:
            netlists["gen"] = f.read()
        base, variants, order = None, {}, ["gen"]
    else:
        with io.open(base_path, encoding="utf-8") as f:
            base = json.load(f)
        with io.open(var_path, encoding="utf-8") as f:
            variants = json.load(f)
        order = ["base"] + [k for k in variants if k != "base"]
    prof = profile_mod.load(os.path.join(ROOT, "profiles", "ihp-sg13g2.json"))
    corner = prof.corner("slow")
    tg = bench.targets()
    for name in order:
        if name in netlists:
            os.makedirs(os.path.join(outdir, name), exist_ok=True)
            cases += [(name, c) for c in cases_of(which, tg, name, drains, edges)]
            continue
        s = copy.deepcopy(base)
        for path, value in variants.get(name, {}).items():
            setp(s, path, value)
        text, counts = txstage.build(copy.deepcopy(s), prof.kit, kits.transistor, design=True)
        os.makedirs(os.path.join(outdir, name), exist_ok=True)
        with io.open(os.path.join(outdir, name, "netlist.spice"), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        with io.open(os.path.join(outdir, name, "sizes.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(s, f, indent=1)
        netlists[name] = text
        cases += [(name, c) for c in cases_of(which, tg, name, drains, edges)]
    import multiprocessing
    res = {}
    if which == "adm":
        # the outputs' admittance is taken about the held operating point: that run first
        first = [(c, netlists[name], corner, tg) for name, c in cases if c.still == "op"]
        with multiprocessing.get_context("fork").Pool(3) as pool:
            res.update({k: (v, e) for k, v, e in pool.map(bench.simulate, first)})
        for name, c in cases:
            if c.adm == "out":
                val, err = res[name + "/op"]
                if err:
                    sys.exit("the operating point failed: " + err[-800:])
                c.op = op_row(val[0], [], True)[0][2:4]
    # one pool over every variant's cases (the rest)
    work = [(c, netlists[name], corner, tg) for name, c in cases if c.key not in res]
    with multiprocessing.get_context("fork").Pool(3) as pool:
        res.update({k: (v, e) for k, v, e in pool.map(bench.simulate, work)})
    summary = {}
    for name in order:
        eyes, rows = {}, {}
        for nm, c in cases:
            if nm != name:
                continue
            val, err = res[c.key]
            short = c.key.split("/", 1)[1]
            if err:
                rows[short] = {"error": err[-800:]}
                print(name, short, "ERROR", err[-800:])
                continue
            data, t0 = val
            np.save(os.path.join(outdir, name, short + ".npy"), data.astype(np.float32))
            if c.still == "noise":
                rows[short] = {"mv_rms": 1e3 * bench.noise_rms(data)}
                print(name, "noise", json.dumps(rows[short]))
                continue
            if c.still == "op":
                volts, amps = op_row(data, c.probes, c.currents)
                row = dict(zip(["fp", "fn", "outp", "outn"] + list(c.probes), volts))
                row["vdiff_mv"] = 1e3 * (row["fp"] - row["fn"])
                row.update(("i_%s_ma" % k, 1e3 * v) for k, v in zip(bench.CURRENTS, amps))
                rows[short] = row
                print(name, "op", json.dumps({k: round(v, 4) for k, v in row.items()}))
                continue
            if c.still == "adm":
                f, y = data[:, 0], data[:, 1] + 1j * data[:, 2]
                rows[short] = {"f_ghz": [round(x / 1e9, 4) for x in f], "g_ms": [round(1e3 * x, 4) for x in y.real],
                               "c_ff": [round(1e15 * x.imag / (2 * np.pi * fx), 4) for x, fx in zip(y, f)]}
                print(name, short, json.dumps(rows[short]))
                continue
            ui = 1000.0 / c.rate
            ref = eyes.get(short.split("_tone")[0] + "_6db_top") if "_tone" in short else None
            e = bench.eye(data, t0, ui, c.pattern, s0=ref["s0"] if ref and ref.get("open") else None)
            eyes[short] = e
            row = {k: e.get(k) for k in ("open", "why", "width_ui", "height_mv", "swing_mv", "deemph_db", "slew_min",
                                           "slew_med", "cm_mv", "cm_pp_mv", "idd_ma")}
            if ref and ref.get("open") and e.get("open") and set(e["cross"]) == set(ref["cross"]):
                dsp = [e["cross"][i] - ref["cross"][i] for i in sorted(ref["cross"])]
                row["disp_ps"] = [round(min(dsp), 3), round(max(dsp), 3)]
            rows[short] = row
            print(name, short, "open=%s w=%.4f h=%.1f sw=%.1f de=%.2f slew=%.2f slew_med=%.2f cm=%.0f idd=%.1f %s" % (
                e.get("open"), e.get("width_ui", 0), e.get("height_mv", 0), e.get("swing_mv", 0), e.get("deemph_db", 0),
                1e3 * e.get("slew_min", 0), 1e3 * e.get("slew_med", 0), e.get("cm_mv", 0), e.get("idd_ma", 0),
                row.get("disp_ps", "")))
        tone = {}
        for short, row in rows.items():
            if "disp_ps" in row:
                fk = short.rsplit("_", 1)[0]
                lo, hi = tone.get(fk, (1e9, -1e9))
                tone[fk] = (min(lo, row["disp_ps"][0]), max(hi, row["disp_ps"][1]))
        if tone:
            print(name, "tone_pp_ps", json.dumps({k: round(b - a, 3) for k, (a, b) in tone.items()}))
        if "noise" in rows:
            q = tg["frame"]["q"]
            groups = {}
            for fk, (a, b) in tone.items():
                rk = fk.split("_tone")[0]
                g = groups.setdefault((rk, fk.endswith("_f")), [])
                g.append(b - a)
            for (rk, follow), spans in sorted(groups.items()) or [(("5g", False), [0.0])]:
                ref = eyes.get(rk + "_6db_top", {})
                if not ref.get("open"):
                    continue
                ui = 200.0 if rk == "5g" else 400.0
                rnd = 2 * q * rows["noise"]["mv_rms"] * 1e-3 / ref["slew_min"]
                worst = max(spans)
                print(name, "jitter %s%s: random %.3f ps (the 5 Gb/s noise, this rate's slew), worst tone %.3f ps, "
                      "total %.4f UI" % (rk, ", clocks following vdd" if follow else "", rnd, worst,
                                        (rnd + worst) / ui))
        closures = {}
        for short, row in rows.items():
            m = re.match(r"^(\w+?_6db)_(3x|3pad)(@.*)?$", short)
            top_row = rows.get("%s_top%s" % (m.group(1), m.group(3) or "")) if m else None
            if m and top_row and row.get("open") and top_row.get("open"):
                closures[short] = round(top_row["width_ui"] - row["width_ui"], 4)
        for short in sorted(closures):
            print(name, "closure", short, "%.4f UI" % closures[short])
        rows["_closures"] = closures
        summary[name] = rows
    with io.open(os.path.join(outdir, "summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1)


def op_row(data, probes, currents):
    """An operating point's voltages (fp, fn, outp, outn, the probes) and, with currents, bench.CURRENTS'."""
    n_i = len(bench.CURRENTS) if currents else 0
    vals = [float(x) for x in data[0][-(4 + len(probes) + n_i):]]
    return vals[:4 + len(probes)], [-x for x in vals[4 + len(probes):]]   # the currents out of each source's + node


if __name__ == "__main__":
    main()
