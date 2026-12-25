#!/usr/bin/env python3
"""Parcel F2's breaks (CS1): each break copies the tree it is run in, but cells/sampler/gate/, .git and
__pycache__, into a new temporary directory, makes one
change there (a text that must occur exactly once, replaced), runs the tests the break names in that copy, and
says whether they failed by their own assertion (caught), passed (missed), or ended on an error (counted apart).
The tree it is run in is not changed. From the tree's root, in a copy of a commit:

    python3 -I -B cells/sampler/tests/breaks.py unit            the breaks of the unit tests
    python3 -I -B cells/sampler/tests/breaks.py image [N ...]    the breaks of the image tests, or those numbered N (in the image)

Last line: `CS1 breaks: C caught of T tried; M missed; E ended on an error`.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

G = "cells/sampler/generate.py"
C = "cells/sampler/circuit.py"
S = "cells/sampler/sizing.py"
F = "cells/sampler/figures.json"
B = "cells/sampler/tests/simbench.py"
K = "cells/sampler/kit_figures.py"
I = "cells/sampler/tests/test_in_image.py"

# every unit test of a refusal by the generator (README.md, "What the generator writes")
REFUSALS = ["test_generator.Profiles.test_a_profile_of_another_kit_is_refused_and_nothing_written",
            "test_generator.Profiles.test_a_profile_below_the_fits_range_is_refused_and_nothing_written",
            "test_generator.Profiles.test_a_range_for_the_slow_chain_delay_is_refused_and_nothing_written",
            "test_generator.Profiles.test_another_kits_figures_under_this_kits_name_are_refused",
            "test_generator.Profiles.test_a_profile_without_chain_delays_is_refused_and_nothing_written",
            "test_generator.Declaration.test_a_declared_range_outside_the_supply_is_refused_by_the_generator"]

# (name, file, old text, new text, tests): tests are unittest names under cells/sampler/tests/
UNIT = (
    ("a third file written", G, "    os.makedirs(out_dir, exist_ok=True)\n",
     "    os.makedirs(out_dir, exist_ok=True)\n    open(os.path.join(out_dir, \"extra.txt\"), \"w\").close()\n",
     ["test_generator.Files.test_writes_exactly_two_regular_files_and_exits_0"]),
    ("lines end on CR LF", C, "    return \"\\n\".join(lines) + \"\\n\"\n", "    return \"\\r\\n\".join(lines) + \"\\r\\n\"\n",
     ["test_generator.Files.test_text_is_printable_ascii_with_lf_only"]),
    ("the tail without mm_ok=1 under --mismatch", C, "1 if mismatch else 0))", "1 if (mismatch and dev != \"mt\") else 0))",
     ["test_generator.Mismatch.test_mismatch_is_the_same_circuit_with_mm_ok_1_on_every_transistor"]),
    ("widths rounded down to the grid", S, "    n = math.ceil(round(w_um / grid_um, GRID_DIGITS))\n",
     "    n = math.floor(round(w_um / grid_um, GRID_DIGITS))\n", ["test_generator.Method.test_on_grid_cases"]),
    ("widths not put on the grid", S, "    n = math.ceil(round(w_um / grid_um, GRID_DIGITS))\n    return max(round(n * grid_um, GRID_DIGITS), wmin_um)\n",
     "    return max(w_um, wmin_um)\n",
     ["test_generator.Netlist.test_sizes_are_on_the_grid_at_least_the_minimum_and_in_fingers_of_at_most_finger_um",
      "test_generator.Method.test_on_grid_cases"]),
    ("step 3's bound taken as reached", S, "    if room <= 4.0 * b / smax:\n", "    if room < 4.0 * b / smax:\n",
     ["test_generator.Method.test_step3_bound_and_each_side"]),
    ("tau from the gate delay", S, "    tau = prof.chain_delay_ps(\"slow\").value()\n", "    tau = prof.gate_delay_ps(\"slow\").value()\n",
     ["test_generator.Method.test_the_size_follows_the_chain_delay_and_not_the_gate_delay"]),
    ("S a constant", S, "    steps.append(text)\n    # Step 4\n", "    steps.append(text)\n    S = 3.0\n    # Step 4\n",
     ["test_generator.Profiles.test_doubled_delays_change_the_transistors_as_laid_out",
      "test_generator.Method.test_the_size_follows_the_chain_delay_and_not_the_gate_delay"]),
    ("the bound factor with n degrees of freedom", S, "    dof = n - 1\n", "    dof = n\n",
     ["test_generator.Method.test_the_bound_factor_for_40_instances"]),
    ("a common mode at 0 taken", G, "    if not 0.0 < lo <= hi < vmax:\n", "    if not 0.0 <= lo <= hi < vmax:\n",
     ["test_generator.Declaration.test_a_range_outside_the_supply_is_refused"]),
    ("a declaration entry more", G, "            \"note\": note}\n", "            \"note\": note, \"speed\": 1}\n",
     ["test_generator.Declaration.test_the_declaration"]),
    ("the generator reads the gate's README", G, "    prof = profile_mod.load(profile_path)\n",
     "    prof = profile_mod.load(profile_path)\n    try:\n        open(os.path.join(HERE, \"gate\", \"README.md\")).close()\n"
     "    except OSError:\n        pass\n",
     ["test_generator.Reads.test_the_generator_reads_nothing_under_the_gate_starts_nothing_and_writes_only_its_two_files"]),
    ("the generator starts a process", G, "    prof = profile_mod.load(profile_path)\n",
     "    prof = profile_mod.load(profile_path)\n    import subprocess\n    subprocess.run([sys.executable, \"-c\", \"pass\"])\n",
     ["test_generator.Reads.test_the_generator_reads_nothing_under_the_gate_starts_nothing_and_writes_only_its_two_files"]),
    ("a node named g_tail", C, "    (\"mt\", \"n\", \"tail\", \"clk\", \"vss\", \"vss\", \"tail\"),\n    (\"m1\", \"n\", \"dp\", \"inp\", \"tail\", \"vss\", \"input\"),\n    (\"m2\", \"n\", \"dn\", \"inn\", \"tail\", \"vss\", \"input\"),\n",
     "    (\"mt\", \"n\", \"g_tail\", \"clk\", \"vss\", \"vss\", \"tail\"),\n    (\"m1\", \"n\", \"dp\", \"inp\", \"g_tail\", \"vss\", \"input\"),\n    (\"m2\", \"n\", \"dn\", \"inn\", \"g_tail\", \"vss\", \"input\"),\n",
     ["test_generator.Netlist.test_every_line_is_inside_my_reading_of_the_allow_list"]),
    ("lengths 10 percent above the kit's least", S, "\"l_um\": lmin, \"ng\": n}", "\"l_um\": round(1.1 * lmin, 6), \"ng\": n}",
     ["test_generator.Netlist.test_sizes_are_on_the_grid_at_least_the_minimum_and_in_fingers_of_at_most_finger_um"]),
    ("no fingers", S, "        while wg / n > fu * (1.0 + 1e-9):\n            n += 1\n", "",
     ["test_generator.Netlist.test_sizes_are_on_the_grid_at_least_the_minimum_and_in_fingers_of_at_most_finger_um"]),
    ("another kit taken", S, "    if prof.kit != kit[\"kit\"][\"value\"]:\n", "    if False:\n",
     ["test_generator.Method.test_another_kit_is_refused"]),
    ("step 6 with the p transistor's A_vt", S, "    avt = kit[\"avt_n_mv_um\"][\"value\"]\n", "    avt = kit[\"avt_p_mv_um\"][\"value\"]\n",
     ["test_generator.Method.test_step6_the_width_the_offset_line_asks"]),
    ("S below S_min taken", S, "    if S < smin:\n", "    if False:\n",
     ["test_generator.Method.test_step3_bound_and_each_side",
      "test_generator.Profiles.test_a_profile_below_the_fits_range_is_refused_and_nothing_written"]),
    ("S at S_min refused", S, "    if S < smin:\n", "    if S <= smin:\n", ["test_generator.Method.test_step3_bound_and_each_side"]),
    ("tau from the typical chain delay", S, "    tau = prof.chain_delay_ps(\"slow\").value()\n",
     "    tau = prof.chain_delay_ps(\"typical\").value()\n",
     ["test_generator.Method.test_the_size_follows_the_slow_corners_chain_delay_alone"]),
    ("tau with a twentieth of the typical chain delay added", S, "    tau = prof.chain_delay_ps(\"slow\").value()\n",
     "    tau = prof.chain_delay_ps(\"slow\").value() + 0.05 * prof.chain_delay_ps(\"typical\").value()\n",
     ["test_generator.Method.test_the_size_follows_the_slow_corners_chain_delay_alone"]),
    ("step 4 skipped (the drivers not scaled)", S, "    w = {\"drive_p\": S * wp0, \"drive_n\": S * wn0}\n",
     "    w = {\"drive_p\": wp0, \"drive_n\": wn0}\n", ["test_generator.Method.test_steps_4_and_5_in_the_netlist"]),
    ("two connections changed (the pull-downs' gates swapped)", C,
     "    (\"pd_p\", \"n\", \"outp\", \"spb\", \"vss\", \"vss\", \"drive_n\"),\n    (\"pu_n\", \"p\", \"outn\", \"sp\", \"vdd\", \"vdd\", \"drive_p\"),\n    (\"pd_n\", \"n\", \"outn\", \"snb\", \"vss\", \"vss\", \"drive_n\"),\n",
     "    (\"pd_p\", \"n\", \"outp\", \"snb\", \"vss\", \"vss\", \"drive_n\"),\n    (\"pu_n\", \"p\", \"outn\", \"sp\", \"vdd\", \"vdd\", \"drive_p\"),\n    (\"pd_n\", \"n\", \"outn\", \"spb\", \"vss\", \"vss\", \"drive_n\"),\n",
     ["test_generator.Netlist.test_the_connections_are_the_circuit_readme_gives"]),
    ("a range of one point refused (lo <= hi made lo < hi)", G, "    if not 0.0 < lo <= hi < vmax:\n", "    if not 0.0 < lo < hi < vmax:\n",
     ["test_generator.Declaration.test_a_range_outside_the_supply_is_refused"]),
    ("the least width given only to a width of 0", S, "    return max(round(n * grid_um, GRID_DIGITS), wmin_um)\n",
     "    return round(n * grid_um, GRID_DIGITS) if n else wmin_um\n", ["test_generator.Method.test_on_grid_cases"]),
    ("a range's low end taken as the slow chain delay", S, "    tau = prof.chain_delay_ps(\"slow\").value()\n",
     "    tau = prof.chain_delay_ps(\"slow\").lo()\n",
     ["test_generator.Profiles.test_a_range_for_the_slow_chain_delay_is_refused_and_nothing_written"]),
    ("the reference cell not compared", S, "    if cell != kit[\"reference_inverter\"][\"cell\"][\"value\"]:\n", "    if False:\n",
     ["test_generator.Profiles.test_another_kits_figures_under_this_kits_name_are_refused"]),
    ("the models not compared", S, "        if model != kit[\"models\"][kind][\"value\"]:\n", "        if False:\n",
     ["test_generator.Profiles.test_another_kits_figures_under_this_kits_name_are_refused"]),
    ("b 0.45 in place of fit2's 0.5246", F, "\"t_load_tau\": {\n   \"value\": 0.5246,", "\"t_load_tau\": {\n   \"value\": 0.45,",
     ["test_generator.Method.test_the_design_figures_are_their_runs"]),
    ("a 1.45 in place of fit2's 1.6465", F, "\"t_self_tau\": {\n   \"value\": 1.6465,", "\"t_self_tau\": {\n   \"value\": 1.45,",
     ["test_generator.Method.test_the_design_figures_are_their_runs"]),
    ("r_keep_p times 10", F, "\"r_keep_p\": {\n   \"value\": 0.1,", "\"r_keep_p\": {\n   \"value\": 1.0,",
     ["test_generator.Method.test_the_design_figures_are_their_runs"]),
    ("r_reset_mid divided by 5", F, "\"r_reset_mid\": {\n   \"value\": 2.0,", "\"r_reset_mid\": {\n   \"value\": 0.4,",
     ["test_generator.Method.test_the_design_figures_are_their_runs"]),
    ("a refusal's exit 1 in place of 2", G, "        return 2\n", "        return 1\n", REFUSALS),
    ("only the profile loader's refusals caught (a ValueError ends in a traceback)", G,
     "    except (ValueError, profile_mod.ProfileError) as exc:\n", "    except profile_mod.ProfileError as exc:\n",
     ["test_generator.Profiles.test_a_profile_below_the_fits_range_is_refused_and_nothing_written",
      "test_generator.Declaration.test_a_declared_range_outside_the_supply_is_refused_by_the_generator"]),
    ("a reference cell taken when it begins with the kit's", S,
     "    if cell != kit[\"reference_inverter\"][\"cell\"][\"value\"]:\n",
     "    if not str(cell).startswith(kit[\"reference_inverter\"][\"cell\"][\"value\"]):\n",
     ["test_generator.Profiles.test_another_kits_figures_under_this_kits_name_are_refused"]),
    ("a reference cell taken when the kit's begins with it", S,
     "    if cell != kit[\"reference_inverter\"][\"cell\"][\"value\"]:\n",
     "    if not kit[\"reference_inverter\"][\"cell\"][\"value\"].startswith(str(cell)):\n",
     ["test_generator.Profiles.test_another_kits_figures_under_this_kits_name_are_refused"]),
    ("each model taken when it is either of the kit's two", S, "        if model != kit[\"models\"][kind][\"value\"]:\n",
     "        if model not in (kit[\"models\"][\"n\"][\"value\"], kit[\"models\"][\"p\"][\"value\"]):\n",
     ["test_generator.Profiles.test_another_kits_figures_under_this_kits_name_are_refused"]),
    ("margin 0.1 in place of 0.2", F, "\"margin\": {\n   \"value\": 0.2,", "\"margin\": {\n   \"value\": 0.1,",
     ["test_generator.Method.test_the_records_sizes_are_the_records"]),
    ("the reference inverter's n width 0.80 um in place of 0.74", F, "\"n_w_um\": {\n    \"value\": 0.74,",
     "\"n_w_um\": {\n    \"value\": 0.80,", ["test_generator.Method.test_the_records_sizes_are_the_records"]),
    ("a tau that is not a positive number taken", S, "    if not (math.isfinite(tau) and tau > 0.0):\n", "    if False:\n",
     ["test_generator.Method.test_step3_refuses_a_tau_that_is_not_a_positive_number"]),
)

ALL_RESOLVE = ["test_in_image.Corners", "test_in_image.Supply", "test_in_image.ClockEdge", "test_in_image.InputsBetween",
               "test_in_image.Patterns", "test_in_image.TonePhases", "test_in_image.CommonMode", "test_in_image.Wiring",
               "test_in_image.LineRate", "test_in_image.Kickback"]

IMAGE = (
    ("a kit figure not the kit's (A_vt n 3.8)", F, "\"value\": 3.9,", "\"value\": 3.8,", ["test_in_image.Kit"]),
    ("the outputs swapped", C, "\".subckt %s %s\" % (name, \" \".join(PINS))",
     "\".subckt %s %s\" % (name, \" \".join(PINS).replace(\"outp outn\", \"outn outp\"))", ["test_in_image.Corners"]),
    ("S at 1", S, "    steps.append(text)\n    # Step 4\n", "    steps.append(text)\n    S = 1.0\n    # Step 4\n", ALL_RESOLVE),
    # Patterns was named here too until b03, where it passed (README.md, "Breaks")
    ("the n keepers ten times as wide", F, "\"r_keep_n\": {\n   \"value\": 0.1,", "\"r_keep_n\": {\n   \"value\": 1.0,",
     ["test_in_image.Corners"]),
    ("the output resets a fifth as wide", F, "\"r_reset_out\": {\n   \"value\": 1.0,", "\"r_reset_out\": {\n   \"value\": 0.2,",
     ["test_in_image.Corners", "test_in_image.Patterns"]),
    ("the inputs through 20 kohm and 5 fF", C, "    lines.append(\".ends %s\" % name)\n",
     "    lines.append(\".ends %s\" % name)\n    lines = [l.replace(\" inp tail \", \" inpr tail \").replace(\" inn tail \", \" innr tail \") for l in lines]\n"
     "    lines[-1:-1] = [\"Rbi1 inp inpr 20k\", \"Rbi2 inn innr 20k\", \"Cbi1 inpr vss 5f\", \"Cbi2 innr vss 5f\"]\n",
     ["test_in_image.Response", "test_in_image.LineRate"]),
    ("the tail three times as wide", F, "\"r_tail\": {\n   \"value\": 14.0,", "\"r_tail\": {\n   \"value\": 42.0,", ["test_in_image.ClockLoadAndPower"]),
    ("the input pair at the width step 6 asks (r_input 0)", F, "\"r_input\": {\n   \"value\": 8.0,", "\"r_input\": {\n   \"value\": 0.0,",
     ["test_in_image.MismatchAtTheSmallestInput"]),
    ("200 fF from each input to its drain", C, "    lines.append(\".ends %s\" % name)\n",
     "    lines.append(\"Ckb1 inp dp 200f\")\n    lines.append(\"Ckb2 inn dn 200f\")\n    lines.append(\".ends %s\" % name)\n",
     ["test_in_image.Kickback"]),
    ("the bench's clocks to the corner's supply whatever clock_v asks", B,
     "            self.lines.append(clk.source(node) if self.clock_v is None else clk.source(node, \"%.6g\" % self.clock_v))\n",
     "            self.lines.append(clk.source(node))\n", ["test_in_image.Supply"]),
    ("the bench's corner kept at its own temperature", B, "        c[\"temperature_c\"] = float(temperature)\n", "        pass\n",
     ["test_in_image.Corners"]),
    ("a kit line dropped from kit_figures.py (the even-finger n width)", K,
     "    (\"an n transistor of even ng: its width is drawn (dw)\", MMOD, 91, r\"w='agauss\\(w, sg13g2_lv_nmos_dw_mm, \"),\n", "",
     ["test_in_image.Kit"]),
    ("every sampler of the load test on the deck's supply (its own supply source feeds nothing)", I,
     "\"clk%d\" % k, vdd=\"vdd%d\" % k))", "\"clk%d\" % k))", ["test_in_image.ClockLoadAndPower"]),
    ("the load test's falling window on the rising edge", I, "(\"f\", clk.at(n) + clk.high)", "(\"f\", clk.at(n))",
     ["test_in_image.ClockLoadAndPower"]),
    ("the load test's rising window on the falling edge", I, "((\"r\", clk.at(n)), ", "((\"r\", clk.at(n) + clk.high), ",
     ["test_in_image.ClockLoadAndPower"]),
)


def copy_tree(dst):
    # the copy leaves out cells/sampler/gate/ (nothing of mine reads under it) as well as .git and __pycache__
    gate = os.path.normcase(os.path.join(ROOT, "cells", "sampler"))

    def ignore(d, names):
        out = [n for n in names if n in (".git", "__pycache__")]
        if os.path.normcase(os.path.abspath(d)) == gate and "gate" in names:
            out.append("gate")
        return out
    shutil.copytree(ROOT, dst, ignore=ignore, symlinks=True)


def run_break(b, kind, top):
    name, rel, old, new, tests = b
    dst = os.path.join(top, re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_"))
    copy_tree(dst)
    p = os.path.join(dst, *rel.split("/"))
    with open(p, encoding="utf-8") as f:
        text = f.read()
    n = text.count(old)
    if n != 1:
        return name, "error", "the break's text occurs %d times in %s" % (n, rel), []
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace(old, new))
    rows = []
    verdict = "caught"
    for t in tests:
        cmd = [sys.executable, "-I", "-B", os.path.join(dst, "cells", "sampler", "tests", "run.py"), "names", t]
        t0 = time.monotonic()
        r = subprocess.run(cmd, cwd=dst, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=7200)
        out = r.stdout.decode("utf-8", "replace")
        tail = out.strip().splitlines()[-1] if out.strip() else ""
        m = re.search(r"FAILED \(([^)]*)\)", out)
        if r.returncode == 0:
            res = "missed"
        elif m and "errors=" not in m.group(1) and "failures=" in m.group(1):
            res = "caught"
        else:
            res = "error"
        for ln in out.splitlines():
            if ln.startswith("ROW") or ln.startswith("AssertionError") or ln.startswith("FAIL:") or ln.startswith("ERROR:"):
                rows.append("    " + ln)
        rows.append("    %s: %s (%s; %.0f s)" % (t, res, tail, time.monotonic() - t0))
        if res != "caught":
            verdict = res if verdict == "caught" else verdict
    shutil.rmtree(dst, ignore_errors=True)
    return name, verdict, "", rows


def main(argv):
    if not argv or argv[0] not in ("unit", "image"):
        print(__doc__)
        return 2
    # each break keeps its number in the whole list, a filtered run included
    breaks = list(enumerate(UNIT if argv[0] == "unit" else IMAGE, 1))
    if argv[0] == "image" and len(argv) > 1:
        want = set(argv[1:])
        breaks = [(i, b) for i, b in breaks if str(i) in want]
    top = tempfile.mkdtemp(prefix="cs1-breaks-")
    counts = {"caught": 0, "missed": 0, "error": 0}
    try:
        for i, b in breaks:
            name, verdict, why, rows = run_break(b, argv[0], top)
            counts[verdict] += 1
            print("BREAK %s %d %-48s %s%s" % (argv[0], i, name, verdict, (": " + why) if why else ""))
            for r in rows:
                print(r)
            sys.stdout.flush()
    finally:
        shutil.rmtree(top, ignore_errors=True)
    print("CS1 breaks: %d caught of %d tried; %d missed; %d ended on an error"
          % (counts["caught"], len(breaks), counts["missed"], counts["error"]))
    return 0 if counts["caught"] == len(breaks) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
