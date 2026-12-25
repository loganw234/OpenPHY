"""Each property test_ring.py holds, broken on purpose in a copy, to show that the tests catch it.

    python3 -I -B cells/ring/tests/breaks.py

For each break below: a fresh copy of spec/, profiles/ and cells/ring/ (without the gate's directory and the
exploration runs) in a temporary folder; the break's replacements, each of text that occurs exactly once in its
file; test_ring.py run on the copy. A break is caught when a named test fails (a FAIL or ERROR line), not on a
non-zero exit alone; each line says whether the test meant to catch it is among the failures. The copy with no
break must pass. The
tree itself is never changed. Prints one line a break and "caught N of M"; exit 0 only when every break is caught
and the copy with no break passes. README.md, "The tests", lists the breaks.
"""
import io
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RING = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(RING))

# (name, the test meant to catch it, [(file under cells/ring, old text, new text), ...])
BREAKS = [
    ("the method: rho no longer from the profile's gate delay", "Method",
     [("ring.py", "rho = 2.0 * v_g / tau_g", "rho = 2.0 * v_g / 96.6817e-12")]),
    ("the method: the node's four stage inputs counted as three", "Method.test_the_steps_by_hand",
     [("ring.py", "(4.0 + gamma)", "(3.0 + gamma)")]),
    ("the method: the resistor's length from R_top in place of R", "Method.test_a_slower_gate_scales_the_load_and_the_prediction",
     [("ring.py", "l_r = (r_load * w_r - r_end) / r_sq", "l_r = (r_top * w_r - r_end) / r_sq")]),
    ("the method: the chain delay in place of the gate delay", "Method.test_the_netlist_moves_with_the_gate_delay_and_not_with_the_chain_delay",
     [("ring.py", 'tau_g = profile.gate_delay_ps("slow").value()', 'tau_g = profile.chain_delay_ps("slow").value()')]),
    ("units: SG13G2 written without the u (metres read as micrometres)", "Units.test_sg13g2_in_metres",
     [("figures.json", '"unit": "u"', '"unit": ""')]),
    ("units: sky130A written with a u", "Units.test_sky130a_in_micrometres",
     [("figures.json", '"unit": "",', '"unit": "u",')]),
    ("units: sky130A written in metres (a slip of 1e6)", "Units.test_sky130a_in_micrometres",
     [("ring.py", 's = ("%.4f" % um).rstrip("0").rstrip(".")', 's = ("%.10f" % (um if unit else um * 1e-6)).rstrip("0").rstrip(".")')]),
    ("refusal: an unknown kit sized as SG13G2", "Refusals.test_an_unknown_kit",
     [("ring.py", "    if kit not in kits:\n        raise RingError(", "    if kit not in kits:\n        return kits[\"ihp-sg13g2\"]\n        raise RingError(")]),
    ("refusal: a profile that does not load replaced by the stock SG13G2 profile", "Refusals.test_a_missing_gate_delay",
     [("generate.py", '        raise ring.RingError("the profile %s does not load: %s" % (profile_path, exc))',
       '        prof = profile_mod.load(os.path.join(ROOT, "profiles", "ihp-sg13g2.json"))')]),
    ("refusal: a missing PMOS given a default model", "Refusals.test_a_missing_device",
     [("ring.py", 'pmos = profile.device("inverter_pmos")["model"]',
       'pmos = profile.data["devices"].get("inverter_pmos", {"model": "sg13_lv_pmos"})["model"]')]),
    ("refusal: a supply with no figures sized from the nearest one", "Refusals.test_an_option_it_cannot_size",
     [("ring.py", "- v_ring) <= 1e-3:", "- v_ring) <= 0.2:")]),
    ("refusal: no options read as core_regulated at 0.9 V", "Refusals.test_no_options",
     [("generate.py", '        raise ring.RingError("the supplies file names no options")',
       '        supplies = {"kit": kit, "options": {"core_regulated": {"slow_v": 0.9}}}')]),
    ("a bare environment: the generator reads PDK_ROOT", "Refusals.test_the_bare_run_writes_both_options",
     [("generate.py", '    figures = read_json(FIGURES, "the figures file")',
       '    figures = read_json(FIGURES, "the figures file")\n    os.path.join(os.environ["PDK_ROOT"], "x")')]),
    ("bound: a supply 2 mV from the figures' taken as theirs", "Bounds.test_the_supply_within_1_mv",
     [("ring.py", "- v_ring) <= 1e-3:", "- v_ring) <= 2.5e-3:")]),
    ("bound: the resistor's shortest length not checked", "Bounds.test_the_resistor_at_its_shortest",
     [("ring.py", "    if l_r < l_min_r:", "    if l_r < 0.9 * l_min_r:")]),
    ("bound: the narrowest finger not checked", "Bounds.test_the_narrowest_finger_of_every_device",
     [("ring.py", "        if w / (parts * fingers) < w_min:", "        if w / (parts * fingers) < 0.9 * w_min:")]),
    ("the prediction: f = 1000 / (7 t)", "Prediction.test_form_and_arithmetic",
     [("generate.py", "f = round(1000.0 / (8.0 * t), 4)", "f = round(1000.0 / (7.0 * t), 4)")]),
    ("the prediction: io_regulated claimed first", "Prediction.test_form_and_arithmetic",
     [("generate.py", 'CLAIM_ORDER = ("core_regulated", "io_regulated")', 'CLAIM_ORDER = ("io_regulated", "core_regulated")')]),
    ("the screen: mm_ok=1 on every transistor", "Screen",
     [("ring.py", '"X%s_%d %s %s %s %s %s w=%s l=%s %s=%d"', '"X%s_%d %s %s %s %s %s w=%s l=%s %s=%d mm_ok=1"')]),
    ("the screen: a .param line in the subcircuit", "Screen",
     [("ring.py", '    lines.append(".ends")', '    lines.append(".param x=1")\n    lines.append(".ends")')]),
    ("the screen: parentheses in a comment, and ring.py's own set widened to let them by", "Screen",
     [("ring.py", '"* predicted stage delay %.4f ps - %.4f GHz"', '"* predicted stage delay %.4f ps (%.4f GHz)"'),
      ("ring.py", '0123456789 _.=+-*\\n")', '0123456789 _.=+-*()\\n")')]),
    # round 2
    ("the netlist: the tail at the pair's width", "Connections",
     [("ring.py", 'sz["w_tail"], n, f)', 'sz["w_pair"], n, f)')]),
    ("the netlist: P1's gate on vss", "Connections",
     [("ring.py", 'mos("P1", sz["pmos"], "outp", "vctl",', 'mos("P1", sz["pmos"], "outp", "vss",')]),
    ("the netlist: L1 not cross-coupled (its gate on its own drain)", "Connections",
     [("ring.py", 'mos("L1", sz["nmos"], "outn", "outp",', 'mos("L1", sz["nmos"], "outn", "outn",')]),
    ("the netlist: each resistor instance at the whole width", "Connections",
     [("ring.py", 'w = snap(sz["w_r"] / parts)', 'w = snap(sz["w_r"])')]),
    ("the netlist: L3's gate on vdd", "Connections",
     [("ring.py", 'mos("L3", sz["nmos"], "ltail", "vctl",', 'mos("L3", sz["nmos"], "ltail", "vdd",')]),
    ("bound: a supply 1.9 mV from the figures' taken as theirs", "Bounds.test_the_supply_within_1_mv",
     [("ring.py", "- v_ring) <= 1e-3:", "- v_ring) <= 1.9e-3:")]),
    ("bound: sky130A's resistor length not checked", "Bounds.test_the_resistor_at_its_shortest",
     [("ring.py", "    if l_r < l_min_r:", '    if l_r < l_min_r and kit != "sky130A":')]),
    ("bound: the pair's fingers not checked (never the narrowest device)", "Bounds.test_the_narrowest_finger_of_every_device",
     [("ring.py", "        if w / (parts * fingers) < w_min:", '        if w / (parts * fingers) < w_min and name != "w_pair":')]),
    ("bound: sky130A's latch tail's fingers not checked", "Bounds.test_the_narrowest_finger_of_every_device",
     [("ring.py", "        if w / (parts * fingers) < w_min:",
       '        if w / (parts * fingers) < w_min and not (kit == "sky130A" and name == "w_ltail"):')]),
    ("the method: the resistor's instances moved with the gate delay", "Method.test_a_slower_gate_scales_the_load_and_the_prediction",
     [("ring.py", '        r_parts = whole(d, "resistor_instances", wd)',
       '        r_parts = whole(d, "resistor_instances", wd) * (2 if tau_g > 120e-12 else 1)')]),
    ("refusal message: the supply asked for, rounded to 10 mV", "Bounds.test_the_supply_within_1_mv",
     [("ring.py", '"this supply cannot be sized" % (kit, v_ring,', '"this supply cannot be sized" % (kit, round(v_ring, 2),')]),
    ("refusal message: the supplies measured not named", "Bounds.test_the_supply_within_1_mv",
     [("ring.py", '", ".join("%.4g" % number(e, "supply_v", key) for key, e in sorted(table.items()))', '"other supplies"')]),
    ("refusal message: the resistor's at the profile's slow supply, not the ring's", "Bounds.test_the_resistor_at_its_shortest",
     [("ring.py", "% (kit, v_ring, l_r, l_min_r))", "% (kit, v_g, l_r, l_min_r))")]),
    ("refusal message: the finger's bound given as the finger's width", "Bounds.test_the_narrowest_finger_of_every_device",
     [("ring.py", "parts, fingers, w_min))", "parts, fingers, w / (parts * fingers)))")]),
    ("refusal: --out naming a file left to os.makedirs (a traceback, exit 1)", "Refusals.test_out_naming_a_file",
     [("generate.py", "    if os.path.exists(a.out) and not os.path.isdir(a.out):", "    if False:"),
      ("generate.py", '    except OSError as exc:\n        sys.stderr.write("cells/ring/generate.py: refused: --out %s cannot be made',
       '    except ImportError as exc:\n        sys.stderr.write("cells/ring/generate.py: refused: --out %s cannot be made')]),
    ("refusal: a profile of other models sized with the measured figures", "Refusals.test_models_other_than_the_measured_ones",
     [("ring.py", '        if model != need(on, role, where + ".measured_on"):', "        if False:")]),
    ("refusal: a count of 2.5 cut to 2", "Refusals.test_a_count_that_is_not_whole",
     [("ring.py", "    if v != int(v):", "    if False:")]),
    # round 4
    ("refusal: an --out it cannot make left to os.makedirs (a traceback, exit 1)", "Refusals.test_out_that_cannot_be_made",
     [("generate.py", '    except OSError as exc:\n        sys.stderr.write("cells/ring/generate.py: refused: --out %s cannot be made',
       '    except ImportError as exc:\n        sys.stderr.write("cells/ring/generate.py: refused: --out %s cannot be made')]),
    ("refusal: a directory named like an output not checked before writing", "Refusals.test_out_holding_a_directory_named_like_an_output",
     [("generate.py", "        if os.path.lexists(place) and not os.path.isfile(place):", "        if False:")]),
    ("refusal: a key twice in the supplies file taken (the last one wins)", "Refusals.test_the_supplies_file",
     [("generate.py", "        if k in out:", "        if False:")]),
    ("refusal: supplies for another kit taken", "Refusals.test_the_supplies_file",
     [("generate.py", '    if supplies.get("kit") not in (None, kit):', "    if False:")]),
    ("refusal: any option name written as a file name", "Refusals.test_the_supplies_file",
     [("generate.py", 'set(name) - set("abcdefghijklmnopqrstuvwxyz0123456789_")', "set(name) - set(name)")]),
    ("refusal: two options neither claimed, the first by name claimed", "Refusals.test_the_supplies_file",
     [("generate.py", "    if len(options) == 1:\n        return next(iter(options))", "    if options:\n        return sorted(options)[0]")]),
    ("refusal: phi of 1 let through", "Refusals.test_figures_it_cannot_use",
     [("ring.py", "    if not phi < 1:", "    if not phi <= 1:")]),
    ("refusal: a count of 0 or less let through", "Refusals.test_a_count_that_is_not_whole",
     [("ring.py", "(positive and not v > 0)", "(positive and not v > -10)")]),
    ("refusal: the models compared without case", "Refusals.test_models_other_than_the_measured_ones",
     [("ring.py", '        if model != need(on, role, where + ".measured_on"):',
       '        if model.lower() != need(on, role, where + ".measured_on").lower():')]),
    ("refusal: the models compared by prefix", "Refusals.test_models_other_than_the_measured_ones",
     [("ring.py", '        if model != need(on, role, where + ".measured_on"):',
       '        if not model.startswith(need(on, role, where + ".measured_on")):')]),
    ("the screen: ring.py's own check of the characters removed", "Screen.test_a_character_the_screen_refuses",
     [("ring.py", "    if bad:\n", "    if False:\n")]),
    ("bound: the finger check in name order, not the narrowest first", "Order.test_the_narrowest_device_named_first",
     [("ring.py", "sorted(widths.items(), key=lambda x: (x[1], x[0]))", "sorted(widths.items())")]),
]


def copy_tree(dst):
    for sub in ("spec", "profiles"):
        shutil.copytree(os.path.join(ROOT, sub), os.path.join(dst, sub))
    shutil.copytree(RING, os.path.join(dst, "cells", "ring"),
                    ignore=lambda d, names: [n for n in names if (d == RING and n in ("gate", "runs")) or n == "__pycache__"])


def apply(dst, edits):
    for name, old, new in edits:
        p = os.path.join(dst, "cells", "ring", name)
        with io.open(p, encoding="utf-8") as f:
            text = f.read()
        n = text.count(old)
        if n != 1:
            raise SystemExit("break text found %d times in %s, not once: %r" % (n, name, old))
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text.replace(old, new))


def run_tests(dst):
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(dst, "cells", "ring", "tests", "test_ring.py")],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    out = p.stdout.decode("utf-8", "replace")
    failed = sorted(set(line.split("(")[1].split(")")[0].replace("__main__.", "")
                        for line in out.split("\n") if line.startswith(("FAIL:", "ERROR:")) and "(" in line))
    return p.returncode, failed, out


def main():
    caught = 0
    work = tempfile.mkdtemp()
    try:
        base = os.path.join(work, "none")
        copy_tree(base)
        code, failed, out = run_tests(base)
        print("no break: tests exit %d%s" % (code, (", failing " + ", ".join(failed)) if failed else ""))
        if code != 0:
            print(out)
            return 1
        for k, (name, meant, edits) in enumerate(BREAKS, 1):
            dst = os.path.join(work, "b%02d" % k)
            copy_tree(dst)
            apply(dst, edits)
            code, failed, _ = run_tests(dst)
            hit = code != 0 and bool(failed)
            by_meant = any(f == meant or f.startswith(meant + ".") for f in failed)
            caught += hit
            print("break %2d  %-8s  %s; meant for %s%s; failing: %s" % (
                k, "CAUGHT" if hit else "MISSED", name, meant, "" if by_meant or not hit else " (NOT among the failures)",
                ", ".join(failed) or "none"))
            shutil.rmtree(dst)
    finally:
        shutil.rmtree(work)
    print("caught %d of %d" % (caught, len(BREAKS)))
    return 0 if caught == len(BREAKS) else 1


if __name__ == "__main__":
    sys.exit(main())
