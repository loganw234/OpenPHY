"""CT1's breaks: each claimed property of the generator broken on purpose, the test that holds it run, the file put back.

    python3 -I -B cells/txstage/tests/breaks.py --in-a-copy

It rewrites files of the tree it stands in, so it runs only in a copy of a commit (git archive's: no .git) and
refuses elsewhere. Each break replaces one text that stands once in one file, runs the one test named beside it,
and counts the break caught only when that test FAILs by its own assertion (an ERROR is not a catch); then it
writes the file back and checks its hash. Last, the whole suite runs on the restored tree. Prints one row a break,
the count caught of tried and the count not tried (a break whose text does not stand once). It exits 0 only when
every break listed was tried and caught and the restored tree's suite passed.
"""
import hashlib
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CELL))

# name | file under cells/txstage | text | its replacement | the test that must FAIL
BREAKS = [
    ("a blank at a resistor line's end", "txstage.py",
     '"R%d %s %s %.6g" % (self.n["r"], a, b, ohm)', '"R%d %s %s %.6g " % (self.n["r"], a, b, ohm)',
     "Generator.test_netlist_keeps_the_rules"),
    ("CR LF line endings", "generate.py",
     'encoding="utf-8", newline="\\n"', 'encoding="utf-8", newline="\\r\\n"',
     "Generator.test_netlist_keeps_the_rules"),
    ("the pins out of order", "txstage.py",
     '".subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss"',
     '".subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outn outp vdd vss"',
     "Generator.test_netlist_keeps_the_rules"),
    ("capacitors of up to 20 pF", "txstage.py",
     "CAP_MAX_F = 10e-12", "CAP_MAX_F = 20e-12", "Writer.test_large_capacitors_are_split_at_10_pF"),
    ("devices of up to 2 mm", "txstage.py",
     "DEVICE_UM = 1000.0 ", "DEVICE_UM = 2000.0 ", "Writer.test_wide_devices_are_split"),
    ("devices of up to 2 mm (the generator's netlist)", "txstage.py",
     "DEVICE_UM = 1000.0 ", "DEVICE_UM = 2000.0 ", "Generator.test_netlist_keeps_the_rules"),
    ("the screen's whole width unbounded", "tests/screen.py",
     "LV_W_UM = (0.15, 1000.0) ", "LV_W_UM = (0.15, 1e9) ", "Screen.test_low_voltage_whole_width"),
    ("fingers of up to 12 um", "txstage.py",
     "FINGER_UM = 5.0 ", "FINGER_UM = 12.0 ", "Writer.test_fingers"),
    ("a second file written", "generate.py",
     "            f.write(text)\n", "            f.write(text)\n        io.open(opts['out'] + '.log', 'w').write('x')\n",
     "Generator.test_runs_in_time_and_writes_only_its_netlist"),
    ("an unknown argument taken", "generate.py",
     'raise SystemExit("%s (not understood: %r)" % (USAGE, a))', "i += 1", "Generator.test_usage"),
    ("the 6 dB share from the 3.5 dB level", "sizing.py",
     'p_hi = (1.0 - 10 ** (-d["level_high_db"] / 20.0)) / 2.0',
     'p_hi = (1.0 - 10 ** (-d["level_low_db"] / 20.0)) / 2.0',
     "Sizing.test_shares_give_the_levels_and_the_swing"),
    ("a stage sized up to its own time constant", "sizing.py",
     "if tau <= own * 1.05:", "if tau <= own:", "Sizing.test_a_stage_is_refused_at_its_own_time_constant"),
    ("resistors down to 0.5 ohm taken", "sizing.py",
     "if not (1.0 <= x <= 1e6):", "if not (0.5 <= x <= 1e6):", "Sizing.test_the_resistance_range"),
    ("widths down to 0.1 um taken", "sizing.py",
     "        if not (math.isfinite(x) and x >= 0.15):", "        if not (math.isfinite(x) and x >= 0.1):",
     "Sizing.test_the_width_floor"),
    ("a figure without its source taken", "sizing.py",
     'for key in ("value", "unit", "source", "why"):', 'for key in ("value",):',
     "Sizing.test_every_figure_has_its_source"),
    ("a profile of another kit taken", "sizing.py",
     "    if prof.kit != d.get(\"_kit\"):\n", "    if False:\n", "Sizing.test_a_profile_of_another_kit_is_refused"),
    ("the swing's figure off the targets'", "data.json",
     '"value": 900.0', '"value": 950.0', "Sizing.test_the_targets_figures_are_the_targets"),
    ("the first predriver's time constant off the design's", "data.json",
     re.compile(r'("theta_p1": \{\s*"value": )([0-9.]+)'), lambda m: m.group(1) + "%.6g" % (1.1 * float(m.group(2))),
     "Sizing.test_the_method_gives_the_design_back"),
    ("the kit's drive held at this kit's", "sizing.py",
     "j = 4.0 * cin * (v / 2.0) / (t * wn)", "j = 4.0 * cin * (v / 2.0) / (111.6315e-12 * wn)",
     "Generator.test_a_slower_kit_moves_the_widths"),
    ("the kit's drive held at this kit's (the driver)", "sizing.py",
     "j = 4.0 * cin * (v / 2.0) / (t * wn)", "j = 4.0 * cin * (v / 2.0) / (111.6315e-12 * wn)",
     "Sizing.test_the_driver_follows_the_kits_drive"),
    ("the bit before's multiplexer not scaled", "txstage.py",
     'mux_q = scaled(s["mux"], f)', 'mux_q = scaled(s["mux"], 1.0)',
     "Writer.test_the_bit_befores_path_is_the_bits_scaled"),
    ("design-run options let through", "txstage.py",
     "if not design and design_only_keys(s):", "if False and design_only_keys(s):",
     "Writer.test_design_only_options_are_refused"),
    ("segment Bq not crossed", "txstage.py",
     '("bq", o["b_ma"], "g_bq", (qp, qn), ("outn", "outp"))', '("bq", o["b_ma"], "g_bq", (qp, qn), ("outp", "outn"))',
     "Writer.test_the_post_cursor_is_crossed"),
    ("the data pairs' inputs swapped", "txstage.py",
     "        dp, dn = data_of(k)\n", "        dn, dp = data_of(k)\n", "Held.test_polarity_and_the_held_levels"),
    ("segment Cq always on", "txstage.py",
     '("cq", o["c_ma"], "g_cq", (qp, qn), ("outn", "outp"))', '("cq", o["c_ma"], "nb", (qp, qn), ("outn", "outp"))',
     "Held.test_polarity_and_the_held_levels"),
    ("the screen's resistance floor at 0.5 ohm", "tests/screen.py",
     "R_RANGE = (1.0, 1e6)", "R_RANGE = (0.5, 1e6)", "Screen.test_resistance_range"),
    ("the screen reading 0.01f as 0.01 F", "tests/screen.py",
     "    m = NUM.match(text)\n    if not m and unit", "    m = None\n    if not m and unit",
     "Screen.test_capacitance_range"),
    # round 2
    ("the screen's finger up to 20 um", "tests/screen.py",
     "LV_FINGER_UM = (0.15, 10.0)", "LV_FINGER_UM = (0.15, 20.0)", "Screen.test_low_voltage_finger"),
    ("the screen's length down to 0.12 um", "tests/screen.py",
     "LV_L_UM = (0.13, 10.0)", "LV_L_UM = (0.12, 10.0)", "Screen.test_low_voltage_length"),
    ("the screen blind to a blank at a line's end", "tests/screen.py",
     "        if line != line.rstrip():\n", "        if False:\n", "Screen.test_line_form"),
    ("the screen taking a fraction for ng, m, b or mm_ok", "tests/screen.py",
     '                    if not re.match(r"^\\d+$", v):', "                    if False:",
     "Screen.test_whole_numbers"),
    ("the screen taking any mm_ok", "tests/screen.py",
     '                    elif k == "mm_ok" and v not in ("0", "1"):', "                    elif False:",
     "Screen.test_mm_ok_is_0_or_1"),
    ("the screen taking a name twice", "tests/screen.py",
     "        if w[0].lower() in names:", "        if False:",
     "Screen.test_names_nodes_continuations_and_parameters"),
    ("the screen not naming a continuation line", "tests/screen.py",
     '        if line.startswith("+"):', "        if False:",
     "Screen.test_names_nodes_continuations_and_parameters"),
    ("the screen not counting nodes", "tests/screen.py",
     "            if dev - 1 != nodes:", "            if False:",
     "Screen.test_names_nodes_continuations_and_parameters"),
    ("the screen taking a parameter twice", "tests/screen.py",
     "                if k in params:", "                if False:",
     "Screen.test_names_nodes_continuations_and_parameters"),
    ("the back termination at 60 ohm", "txstage.py",
     '    net.res(net.rail, "outp", o["back_ohm"])', '    net.res(net.rail, "outp", 60.0)',
     "Writer.test_the_back_termination_and_the_neutralising_capacitors"),
    ("the neutralising capacitors on the same side's output", "txstage.py",
     '            net.cap(dp, op, m["neut_f"])\n            net.cap(dn, on, m["neut_f"])',
     '            net.cap(dp, on, m["neut_f"])\n            net.cap(dn, op, m["neut_f"])',
     "Writer.test_the_back_termination_and_the_neutralising_capacitors"),
    ("check()'s widths without the predrivers", "sizing.py",
     '        for i, st in enumerate(s["chain_main"]):\n            out += [("%s\'s predriver %d pair"',
     '        for i, st in enumerate([]):\n            out += [("%s\'s predriver %d pair"',
     "Sizing.test_check_lists_every_element_written"),
    ("check()'s widths without the predrivers (the floor)", "sizing.py",
     '        for i, st in enumerate(s["chain_main"]):\n            out += [("%s\'s predriver %d pair"',
     '        for i, st in enumerate([]):\n            out += [("%s\'s predriver %d pair"',
     "Sizing.test_check_refuses_every_kind_out_of_range"),
    ("check() without the back termination", "sizing.py",
     '            ("data supply\'s low-pass", s["data_rail"]["ohm"]), ("the back termination", o["back_ohm"])]',
     '            ("data supply\'s low-pass", s["data_rail"]["ohm"])]',
     "Sizing.test_check_refuses_every_kind_out_of_range"),
    ("check() without the tails' length", "sizing.py",
     '    return [("l_um", s["l_um"]), ("l_tail_um", s["l_tail_um"])]', '    return [("l_um", s["l_um"])]',
     "Sizing.test_check_refuses_every_kind_out_of_range"),
    ("check() without the holds", "sizing.py",
     '            ("the bias\'s hold", s["bias"]["hold_f"], True), ("the data supply\'s hold", s["data_rail"]["hold_f"], True)]',
     "            ]", "Sizing.test_check_refuses_every_kind_out_of_range"),
    ("check()'s lists apart from the netlist (the holds)", "sizing.py",
     '            ("the bias\'s hold", s["bias"]["hold_f"], True), ("the data supply\'s hold", s["data_rail"]["hold_f"], True)]',
     "            ]", "Sizing.test_check_lists_every_element_written"),
    ("the writer's width floor at 0.015 um", "txstage.py",
     "            if not (math.isfinite(w_um) and w_um >= W_MIN_UM):",
     "            if not (math.isfinite(w_um) and w_um >= 0.015):",
     "Writer.test_the_writer_refuses_every_range"),
    ("the writer's lengths unbounded", "txstage.py",
     "            if not L_RANGE_UM[0] <= l_um <= L_RANGE_UM[1]:", "            if False:",
     "Writer.test_the_writer_refuses_every_range"),
    ("the writer's resistors unbounded", "txstage.py",
     "        if self.strict and not (math.isfinite(ohm) and R_RANGE[0] <= as_written(ohm) <= R_RANGE[1]):",
     "        if False:",
     "Writer.test_the_writer_refuses_every_range"),
    ("the writer's capacitors unbounded", "txstage.py",
     "        if self.strict and not (math.isfinite(farad) and C_RANGE[0] <= as_written(farad) <= C_RANGE[1]):",
     "        if False:",
     "Writer.test_the_writer_refuses_every_range"),
    ("the writer's ranges held only in design runs", "txstage.py",
     "    net = Net(kit, transistor_line, strict=not design)", "    net = Net(kit, transistor_line, strict=design)",
     "Writer.test_the_writer_refuses_every_range"),
    ("a design-run key at the table's top let through", "txstage.py",
     '"clkbuf", "comp", "vref", "data_buf", "data_rail", "bias", "_ends"},',
     '"clkbuf", "comp", "vref", "data_buf", "data_rail", "bias", "_ends", "supply_comp_f_per_um"},',
     "Writer.test_design_only_options_are_refused"),
    ("a design-run key in a stage let through", "txstage.py",
     'STAGE_KEYS = {"ma", "ohm", "pair_um", "tau_ps", "load_ff"}',
     'STAGE_KEYS = {"ma", "ohm", "pair_um", "tau_ps", "load_ff", "degen_ohm"}',
     "Writer.test_design_only_options_are_refused"),
    ("a design-run key in the driver let through", "txstage.py",
     '"out": {"pair_um_per_ma", "tail_um_per_ma", "a_ma", "b_ma", "c_ma", "back_ohm"},',
     '"out": {"pair_um_per_ma", "tail_um_per_ma", "a_ma", "b_ma", "c_ma", "back_ohm", "ideal_cd_f"},',
     "Writer.test_design_only_options_are_refused"),
    ("the bit before's widths not scaled", "txstage.py",
     '        if k.endswith("_um") or k == "ma" or k.endswith("_f"):',
     '        if k == "ma" or k.endswith("_f"):',
     "Writer.test_the_bit_befores_path_is_the_bits_scaled"),
    ("dem1 dem0 = 11 taken as 01 (B back on the bit)", "txstage.py",
     '    net.inv("dem1", "en_bm", u, pu, l)          # not dem1\n',
     '    net.fet("nmos", "en_bm", "dem1", "nand_x", u, l)\n    net.fet("nmos", "nand_x", "dem0b", "vss", u, l)\n'
     '    net.fet("pmos", "en_bm", "dem1", "vdd", pu, l)\n    net.fet("pmos", "en_bm", "dem0b", "vdd", pu, l)\n',
     "Held.test_polarity_and_the_held_levels"),
    ("a refusal ending in a traceback", "generate.py",
     "    except (sizing.SizingError, txstage.RangeError, profile_mod.ProfileError) as exc:",
     "    except ImportError as exc:",
     "Generator.test_a_slower_kit_moves_the_widths"),
    ("the generator opening another file of the tree", "generate.py",
     "        data = sizing.load_data()\n",
     "        data = sizing.load_data()\n        io.open(os.path.join(ROOT, 'PLAN.md')).close()\n",
     "Generator.test_opens_only_its_inputs_and_starts_nothing"),
    ("the generator starting a process", "generate.py",
     "        data = sizing.load_data()\n",
     "        data = sizing.load_data()\n        __import__('subprocess').run([sys.executable, '-c', 'pass'])\n",
     "Generator.test_opens_only_its_inputs_and_starts_nothing"),
    ("an old netlist left at --out after a refusal", "generate.py",
     '        if os.path.isfile(opts["out"]):\n            os.remove(opts["out"])\n', "",
     "Generator.test_a_slower_kit_moves_the_widths"),
    ("an option given twice taken", "generate.py",
     "            if a[2:] in opts:", "            if False:", "Generator.test_usage"),
    ("the method's fast edge unrefused", "sizing.py",
     "        if not (math.isfinite(x) and x >= 0.15):", "        if not (math.isfinite(x) and x >= 0.1):",
     "Generator.test_a_slower_kit_moves_the_widths"),
    # round 3
    ("a split's part held unrounded against 10 pF", "txstage.py",
     "        if self.strict and not (math.isfinite(farad) and C_RANGE[0] <= as_written(farad) <= C_RANGE[1]):",
     "        if self.strict and not (math.isfinite(farad) and C_RANGE[0] <= farad <= C_RANGE[1]):",
     "Writer.test_large_capacitors_are_split_at_10_pF"),
    ("the writer taking an infinite width", "txstage.py",
     "            if not (math.isfinite(w_um) and w_um >= W_MIN_UM):", "            if not w_um >= W_MIN_UM:",
     "Writer.test_the_writer_refuses_every_range"),
    ("the generator's refusals without the writer's", "generate.py",
     "    except (sizing.SizingError, txstage.RangeError, profile_mod.ProfileError) as exc:",
     "    except (sizing.SizingError, profile_mod.ProfileError) as exc:",
     "Generator.test_every_refusal_is_one_line"),
    ("the generator's refusals without the profile's", "generate.py",
     "    except (sizing.SizingError, txstage.RangeError, profile_mod.ProfileError) as exc:",
     "    except (sizing.SizingError, txstage.RangeError) as exc:",
     "Generator.test_every_refusal_is_one_line"),
    ("an option's value taken from the next option", "generate.py",
     '            if argv[i + 1].startswith("--"):', "            if False:", "Generator.test_usage"),
    ("widths() without the bias diode", "sizing.py",
     '    out = [("bias diode", s["bias"]["diode_um"])]', "    out = []",
     "Sizing.test_check_lists_every_element_written"),
    ("widths() without the multiplexers' upper switches", "sizing.py",
     'for k in ("bottom_um", "top_um", "data_um")]', 'for k in ("bottom_um", "data_um")]',
     "Sizing.test_check_lists_every_element_written"),
    ("resistors() without the data supply's low-pass", "sizing.py",
     '            ("data supply\'s low-pass", s["data_rail"]["ohm"]), ("the back termination", o["back_ohm"])]',
     '            ("the back termination", o["back_ohm"])]',
     "Sizing.test_check_lists_every_element_written"),
    ("check()'s width floor taking only widths above it", "sizing.py",
     "        if not (math.isfinite(x) and x >= 0.15):", "        if not (math.isfinite(x) and x > 0.15):",
     "Sizing.test_check_refuses_every_kind_out_of_range"),
    ("check()'s lengths taking only lengths above 0.13 um", "sizing.py",
     "        if not 0.13 <= x <= 10.0:", "        if not 0.13 < x <= 10.0:",
     "Sizing.test_check_refuses_every_kind_out_of_range"),
    ("check()'s holds held to 10 pF", "sizing.py",
     "(math.isfinite(c) and 0.01e-15 <= c and (parts or c <= 10e-12))",
     "(math.isfinite(c) and 0.01e-15 <= c and c <= 10e-12)",
     "Sizing.test_check_refuses_every_kind_out_of_range"),
    ("check() taking an infinite width", "sizing.py",
     "        if not (math.isfinite(x) and x >= 0.15):", "        if not x >= 0.15:",
     "Sizing.test_check_refuses_every_kind_out_of_range"),
    # round 4
    ("Net.caps taking a figure that is not finite", "txstage.py",
     "        if self.strict and not math.isfinite(farad):", "        if False:",
     "Writer.test_the_writer_refuses_every_range"),
    ("a split's parts unequal (their count and sum kept)", "txstage.py",
     "self.cap(a, b, farad / n)",
     "self.cap(a, b, farad / n * (1.0 - 1e-3 * (n - 1 - 2 * _) / max(1, n - 1)) if farad / n < 9.9e-12 "
     "else farad / n)",
     "Writer.test_large_capacitors_are_split_at_10_pF"),
    ("an option's value refused only when it is --profile", "generate.py",
     '            if argv[i + 1].startswith("--"):', '            if argv[i + 1] == "--profile":',
     "Generator.test_usage"),
    ("a refusal's message with its later lines unjoined", "generate.py",
     'str(exc).split("\\n")', 'str(exc).split("\\n", 1)', "Generator.test_every_refusal_is_one_line"),
    ("an --out that cannot be written ending in a traceback", "generate.py",
     "    except OSError as exc:", "    except ZeroDivisionError as exc:",
     "Generator.test_every_refusal_is_one_line"),
    ("a netlist that differs from run to run", "generate.py",
     '% (os.path.basename(opts["profile"]), prof.kit),',
     '% (os.path.basename(opts["profile"]), prof.kit) + " %d" % os.getpid(),',
     "Generator.test_netlist_keeps_the_rules"),
    ("check()'s widths gone over from the last (the bit before's refused for the bit's)", "sizing.py",
     "    for name, x in widths(s):", "    for name, x in reversed(widths(s)):",
     "Sizing.test_check_refuses_every_kind_out_of_range"),
]


def digest(path):
    with io.open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def run_tests(pattern=None):
    cmd = [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "cells/txstage/tests", "-t", "."]
    if pattern:
        cmd += ["-k", pattern]
    r = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True,
                       timeout=1800)
    last = [l for l in r.stdout.strip().split("\n") if l.startswith(("OK", "FAILED"))]
    ran = re.findall(r"^Ran (\d+) test", r.stdout, re.M)
    return r.returncode, (last[-1] if last else "no verdict"), int(ran[-1]) if ran else 0, r.stdout


def main():
    if "--in-a-copy" not in sys.argv[1:] or os.path.exists(os.path.join(ROOT, ".git")):
        sys.exit("breaks.py rewrites the tree it stands in: run it only in a copy of a commit (no .git), with --in-a-copy")
    caught = tried = untried = 0
    for name, rel, old, new, test in BREAKS:
        path = os.path.join(CELL, rel)
        with io.open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        before = digest(path)
        if hasattr(old, "subn"):
            broken, n = old.subn(new, text, count=0)
        else:
            n = text.count(old)
            broken = text.replace(old, new)
        if n != 1:
            print("NOT TRIED | %s | %s: the text stands %d times, not once" % (name, rel, n))
            untried += 1
            continue
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(broken)
        try:
            code, verdict, ran, out = run_tests(test)
        finally:
            with io.open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)
        if digest(path) != before:
            sys.exit("could not put %s back" % rel)
        tried += 1
        by_assertion = verdict.startswith("FAILED") and "errors=" not in verdict and "skipped" not in verdict
        if by_assertion:
            caught += 1
            what = "caught"
        elif "skipped" in verdict:
            what = "NOT CAUGHT (skipped here)"
        else:
            what = "NOT CAUGHT"
        print("%s | %s | %s | %s | %s (%d run)" % (what, name, rel, test, verdict, ran))
    code, verdict, ran, _ = run_tests()
    print("caught %d of %d tried; %d of the %d listed not tried; the restored tree: %s (%d run)"
          % (caught, tried, untried, len(BREAKS), verdict, ran))
    return 0 if caught == tried and untried == 0 and code == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
