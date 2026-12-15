"""The break harness of parcel X's tests: each break changes one thing in a copy of calib/, the tests are run on the
copy, and the break counts as caught only if a test aimed at it fails by the test's own assertion.

    python -I env/run -- python3 -I -B calib/tests/breaks.py [--only ID,ID] [--jobs N]

What it counts, break by break, from what calib/tests/run.py writes (its --json):
  - "assertion": a test the break names as aimed at it FAILS, and the last frame of that failure's traceback outside
    unittest's own code is a calib/tests/test_*.py file of the copy (the test's own assertion, not an
    AssertionError raised in the code under test). This kind alone is a catch.
  - every other outcome is counted apart, and none is a catch: "error" (an aimed test raised another exception),
    "failure in code under test" (an aimed test failed, the AssertionError raised outside the test files),
    "tests gone" (tests of the run with no break that did not run: a test file that does not load, a class whose
    set-up failed), "failure not aimed" (only tests not aimed at the break failed), "error not aimed", "time-out"
    (the run did not end within TIMEOUT_S), "no result" (run.py wrote nothing), "does not compile" (the changed
    Python file is not valid Python), "aimed test not run" (an aimed test was skipped or absent in the run with no
    break), "not applied" (the text to change is not found exactly once), and "nothing" (every test passed).
Each break's line gives its kind and, beside it, every failure, error and test gone of its run.

The copy is made under the system's temporary directory (never in the tree): calib/'s own files (OWN: not
README.md) and its tests' .py files copied, and links to the tree's calib/gate, sim and third_party beside them,
removed at the end in a 'finally' (a harness that is killed leaves its copies behind); with
--jobs N, N copies, the breaks run N at a time, one a copy. The run with no break must pass first (no failure, no
error, no file that does not load), or no break is tried and the exit status is 1. The exit status is 0 only if
every break tried was caught by an assertion; otherwise 3.
"""
import concurrent.futures
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
CALIB = os.path.dirname(HERE)
ROOT = os.path.dirname(CALIB)
OWN = ["flow.py", "ring.py", "compare.py", "passed.json", "ring_sim.json"]
TIMEOUT_S = 1200

# (id, file, what the break does, the text changed, what it becomes, [the tests aimed at it])
BREAKS = [
    ("F1", "flow.py", "the substrate is not written as node 0",
     '        if x.lower() in subs:\n            return "0"', '        if x.lower() in subs:\n            return x',
     ["test_flow.Allowed.test_substrate_is_node_0", "test_flow.Allowed.test_ports_are_the_labels_in_their_order",
      "test_flow.GateReader.test_shaped_read"]),
    ("F2", "flow.py", "a ';' comment is not cut",
     '        if ";" in s:\n', '        if False:\n',
     ["test_flow.Allowed.test_semicolon_comment_cut"]),
    ("F3", "flow.py", "a C card written as zero is not dropped",
     '        if m and t[0][0] in "Cc" and is_zero(t[3]):\n', "        if False:\n",
     ["test_flow.Allowed.test_zero_values"]),
    ("F4", "flow.py", "a card joining a node to itself is not dropped",
     "        if a.lower() == b.lower():\n", "        if False:\n",
     ["test_flow.Allowed.test_self_join_dropped"]),
    ("F5", "flow.py", "the letters after a value's scale are not cut",
     "        if m.group(3):\n", "        if False:\n",
     ["test_flow.Allowed.test_letters_after_the_scale_cut"]),
    ("F6", "flow.py", "a signed card is shaped (its substrate written 0, its names renamed, dropped if a self-join), not passed on",
     '        if m is None or m.group(1)[0] in "+-" or is_zero(t[3]) or in_mils(m):\n',
     '        if m is None or is_zero(t[3]) or in_mils(m):\n',
     ["test_flow.Allowed.test_refused_cards_passed_on", "test_flow.Allowed.test_self_join_dropped"]),
    ("F7", "flow.py", "a node name the allow-list does not take is not renamed",
     "        if PLAIN.match(x):\n            return x", "        if True:\n            return x",
     ["test_flow.Allowed.test_node_name_not_plain_renamed", "test_flow.GateReader.test_shaped_read"]),
    ("F8", "flow.py", "a copy that does not keep its file's name is taken",
     "        if os.path.basename(k) != os.path.basename(v):\n", "        if False:\n",
     ["test_flow.Replace.test_refused_each"]),
    ("F9", "flow.py", "the handed copy is ignored and the kit's own file read",
     "            target = replace.get(os.path.normpath(path), path)\n            if target != path:\n                used.add(os.path.normpath(path))",
     "            target = path\n            if os.path.normpath(path) in replace:\n                used.add(os.path.normpath(path))",
     ["test_flow.InImage.test_plate_moves_with_the_handed_copy", "test_flow.InImage.test_log_names_the_copy"]),
    ("F10", "flow.py", "a replacement for a file Magic does not read is ignored",
     "        if unused:\n", "        if False:\n",
     ["test_flow.InImage.test_unread_replacement_refused"]),
    ("F11", "flow.py", "Magic's working directory is left behind",
     "        shutil.rmtree(own, ignore_errors=True)", "        pass",
     ["test_flow.InImage.test_nothing_left_behind"]),
    ("F12", "flow.py", "KLayout-PEX offered on sky130A as well",
     'OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A")]', 'OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A"), ("kpex", "sky130A")]',
     ["test_flow.Offers.test_pairs"]),
    ("F13", "flow.py", "Magic on sky130A no longer offered",
     'OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A")]', 'OFFERED = [("magic", "ihp-sg13g2")]',
     ["test_flow.Offers.test_pairs", "test_passed.Passed.test_records"]),
    ("F14", "flow.py", "every file Magic reads named as an extraction file",
     "        return [p for _, p in magic_files(kit) if has_extract_section(p)]", "        return [p for _, p in magic_files(kit)]",
     ["test_flow.InImage.test_extraction_files"]),
    ("F15", "flow.py", "every value written 1.1 times what the extractor gave",
     '        cards.append(" ".join([t[0], a, b, v]))',
     '        cards.append(" ".join([t[0], a, b, repr(float(VALUE.match(v).group(1)) * 1.1) + (VALUE.match(v).group(2) or "")]))',
     ["test_flow.Allowed.test_head_and_end", "test_flow.GateReader.test_shaped_read",
      "test_flow.InImage.test_plate_per_area_against_the_itf"]),
    ("F16", "flow.py", "the ports in another order than the labels'",
     "        raise FlowFault(\"the cell '%s' has no label, so its netlist would have no port\" % cell)\n    return out",
     "        raise FlowFault(\"the cell '%s' has no label, so its netlist would have no port\" % cell)\n    return sorted(out, reverse=True)",
     ["test_flow.InImage.test_labels"]),
    ("F17", "flow.py", "the version text the flow gives changed",
     '    return "magic " + last_line_out([program("magic"), "--version"], 60)',
     '    return "magic " + last_line_out([program("magic"), "--version"], 60) + " (PX)"',
     ["test_flow.Version.test_offers_give_the_magic_on_path", "test_flow.InImage.test_offers_command",
      "test_passed.Passed.test_version_is_the_flows"]),
    ("F18", "flow.py", "a cell with no label let through",
     "    if not out:\n        raise FlowFault(\"the cell '%s' has no label", "    if False:\n        raise FlowFault(\"the cell '%s' has no label",
     ["test_flow.InImage.test_no_label_refused"]),
    ("F19", "flow.py", "Magic run in the output's directory (finding 1 undone)",
     "        cwd = own ", "        cwd = outdir ",
     ["test_flow.InImage.test_planted_include_not_read"]),
    ("F20", "flow.py", "a program past its time ends the flow by TimeoutExpired, not FlowFault",
     '        raise FlowFault("%s did not end within %d s; it was stopped" % (os.path.basename(args[0]), TIMEOUT_S))',
     "        raise",
     ["test_flow.Timeout.test_stopped"]),
    ("F21", "flow.py", "the version not held against the banner of the Magic that extracted",
     "        if ran != who:\n", "        if False:\n",
     ["test_flow.InImage.test_version_held_against_the_extracting_magic"]),
    ("F22", "flow.py", "the version typed, not asked of Magic (the verifier's W3)",
     '    return "magic " + last_line_out([program("magic"), "--version"], 60)', '    return "magic 8.3.706"',
     ["test_flow.Version.test_offers_give_the_magic_on_path",
      "test_flow.InImage.test_version_held_against_the_extracting_magic"]),
    ("F23", "flow.py", "a value in mils shaped as milli",
     " or is_zero(t[3]) or in_mils(m):\n", " or is_zero(t[3]):\n",
     ["test_flow.Allowed.test_refused_cards_passed_on", "test_flow.GateReader.test_passed_on_refused"]),
    ("F24", "flow.py", "a value written with a digit not 0 that float() takes to 0 (1e-400) taken as zero",
     '    return bool(m) and not re.search(r"[1-9]", re.split(r"[eE]", m.group(1))[0])',
     "    return bool(m) and float(m.group(1)) == 0.0",
     ["test_flow.Allowed.test_zero_values"]),
    ("F25", "flow.py", "an R card written as zero dropped (its net opened)",
     '        if m and t[0][0] in "Cc" and is_zero(t[3]):\n', "        if m and is_zero(t[3]):\n",
     ["test_flow.Allowed.test_zero_values", "test_flow.Allowed.test_refused_cards_passed_on"]),
    ("F26", "flow.py", "the substrate's names compared case-sensitively",
     "        if x.lower() in subs:\n", "        if x in substrate:\n",
     ["test_flow.Allowed.test_substrate_is_node_0"]),
    ("F27", "flow.py", "the names in use not folded to lower case (the lead's L1)",
     "        taken.update(x.lower() for x in raw.split())", "        taken.update(raw.split())",
     ["test_flow.Allowed.test_new_name_avoids_names_in_any_case"]),
    ("F28", "flow.py", "a name not plain renamed by its spelling, not its folded name",
     "        key = x.lower()\n", "        key = x\n",
     ["test_flow.Allowed.test_new_name_avoids_names_in_any_case", "test_flow.Allowed.test_self_join_dropped"]),
    ("F29", "flow.py", "extract takes a pair it does not offer or use (the lead's L2)",
     "    if (ext, kit) not in OFFERED + OWN_USE:\n", "    if False:\n",
     ["test_flow.Refusals.test_each", "test_flow.InImage.test_not_extracted_pairs_refused"]),
    ("F30", "flow.py", "files takes a pair it does not offer or use",
     "            if (argv[1], argv[2]) not in OFFERED + OWN_USE:\n", "            if False:\n",
     ["test_flow.Refusals.test_each"]),
    ("F31", "flow.py", "Magic's files not kept beside the output",
     "                shutil.copyfile(os.path.join(cwd, name), os.path.join(outdir, name))", "                pass",
     ["test_flow.InImage.test_magic_files_kept_beside_the_output"]),
    ("R1", "ring.py", "clksel one less than the design's (tap = clksel - 1)",
     "        out.append((n, k + 2))", "        out.append((n, k + 1))",
     ["test_ring.Taps.test_taps_and_clksel", "test_ring.Levels.test_clksel_bits_each_tap"]),
    ("R2", "ring.py", "predict takes a kept simulation of another deck",
     '        if r["body_sha256"] != b["body_sha256"]:\n', "        if False:\n",
     ["test_ring.Predict.test_refused_other_deck_each_tap"]),
    ("R3", "ring.py", "predict takes kept simulations of another netlist",
     '    if rec.get("netlist_sha256") != sha:\n', "    if False:\n",
     ["test_ring.Predict.test_refused_other_netlist"]),
    ("R4", "ring.py", "the reset released from the start (rst_n high at the operating point)",
     '            level[p] = "PULSE(0 %g %g 50p 50p 1 2)" % (vdd, RISE_AT_S)', '            level[p] = "DC %g" % vdd',
     ["test_ring.Levels.test_enable_and_reset"]),
    ("R5", "ring.py", "the loads on the cone's nets left out",
     "    loads = sorted(i for i, t in enumerate(tx) if i not in cone_tx and nets.find(t[2]) in cone)", "    loads = []",
     ["test_ring.Reduction.test_counts"]),
    ("R6", "ring.py", "the measured fit written as the prediction",
     '        periods[str(tap)] = r["period_s"]', "        periods[str(tap)] = (0.240 * tap + 4.19) * 1e-9",
     ["test_ring.Predict.test_kept_record_gives_the_14_taps", "test_ring.Reduction.test_no_measured_table_read"]),
    ("R7", "ring.py", "a tap with no kept simulation skipped, not refused",
     '        if r is None:\n            raise RingFault("tap %d was not simulated" % tap)', "        if r is None:\n            continue",
     ["test_ring.Predict.test_refused_missing_tap_each"]),
    ("R8", "ring.py", "the period taken one cycle early (t3 - t2)",
     '"period_s": m["t4"] - m["t3"],', '"period_s": m["t3"] - m["t2"],',
     ["test_ring.Predict.test_kept_takes_t4_less_t3"]),
    ("R9", "ring.py", "the body checked only at the first and the last tap (the verifier's W2)",
     '        if r["body_sha256"] != b["body_sha256"]:\n', '        if r["body_sha256"] != b["body_sha256"] and tap in (3, 161):\n',
     ["test_ring.Predict.test_refused_other_deck_each_tap"]),
    ("R10", "ring.py", "the periods written before the record is checked (the verifier's W5)",
     '    with io.open(RECORD, encoding="utf-8") as f:\n        rec = json.load(f)\n',
     '    with io.open(RECORD, encoding="utf-8") as f:\n        rec = json.load(f)\n'
     '    with io.open(out, "w", encoding="utf-8") as f:\n'
     '        json.dump({"periods_s": {k: r.get("period_s") for k, r in rec.get("taps", {}).items()}}, f)\n',
     ["test_ring.Predict.test_refused_other_netlist", "test_ring.Predict.test_refused_other_deck_each_tap"]),
    ("R11", "ring.py", "the record's kit not checked",
     '    if rec.get("kit") != KIT:\n', "    if False:\n",
     ["test_ring.Predict.test_refused_other_kit_and_corner"]),
    ("R12", "ring.py", "the record's corner not checked",
     '    if rec.get("corner") != CORNER:\n', "    if False:\n",
     ["test_ring.Predict.test_refused_other_kit_and_corner"]),
    ("R13", "ring.py", "a tap's kept clksel not checked",
     '        if r["clksel"] != b["clksel"]:\n', "        if False:\n",
     ["test_ring.Predict.test_refused_other_clksel_each_tap"]),
    ("R14", "ring.py", "a tap's simulator not checked",
     '        if "ngspice-" not in str(r.get("simulator")):\n', "        if False:\n",
     ["test_ring.Predict.test_refused_other_simulator_each_tap"]),
    ("R15", "ring.py", "a tap's crossings not checked to be 0 < t2 < t3 < t4",
     '        if not 0 < r["t2_s"] < r["t3_s"] < r["t4_s"]:\n', "        if False:\n",
     ["test_ring.Predict.test_refused_crossings_out_of_order_each_tap"]),
    ("R16", "ring.py", "a tap's periods not checked to be t4 - t3 and t3 - t2",
     '        if r["period_s"] != r["t4_s"] - r["t3_s"] or r["period_before_s"] != r["t3_s"] - r["t2_s"]:\n', "        if False:\n",
     ["test_ring.Predict.test_refused_period_not_t4_less_t3_each_tap"]),
    ("R17", "ring.py", "a tap's settling not checked",
     '        if not abs(r["period_s"] / r["period_before_s"] - 1) < SETTLED:\n', "        if False:\n",
     ["test_ring.Predict.test_settled_bound_each_side"]),
    ("R18", "ring.py", "the settling bound moved from 0.001 to 0.0012",
     "SETTLED = 0.001 ", "SETTLED = 0.0012",
     ["test_ring.Predict.test_settled_bound_each_side"]),
    ("P1", "passed.json", "sky130A claimed 'passed' where the gate finds 'passed, coupling unchecked'",
     '   "result": "passed, coupling unchecked",', '   "result": "passed",',
     ["test_passed.Passed.test_records"]),
    ("P2", "passed.json", "another version given for Magic on SG13G2",
     '   "kit": "ihp-sg13g2",\n   "result": "passed",\n   "version": "magic 8.3.706",',
     '   "kit": "ihp-sg13g2",\n   "result": "passed",\n   "version": "magic 8.3.705",',
     ["test_passed.Passed.test_version_is_the_flows"]),
    ("C1", "compare.py", "the effective resistance taken as the sum of the resistors",
     '    """Nodal analysis: 1 A into a, b held at 0. Plain Gaussian elimination (small networks)."""\n',
     '    """Nodal analysis: 1 A into a, b held at 0. Plain Gaussian elimination (small networks)."""\n    if {a, b} <= {n for x, y, _ in res for n in (x, y)}:\n        return sum(r for _, _, r in res)\n',
     ["test_compare.Resistance.test_networks"]),
    ("C2", "compare.py", "the ITF's stack read from the trench's foot, not the field oxide's",
     "    start = diff[0] + 1 ", "    start = diff[0] - 1 ",
     ["test_compare.Stack.test_sg13g2_reading"]),
    ("C3", "compare.py", "Metal1's sheet resistance typed 0.135, not the figure read (the verifier's W6)",
     'info.get("squares_m1", 0) * figs["Metal1"]', 'info.get("squares_m1", 0) * 0.135',
     ["test_compare.Resistances.test_r_reference"]),
    ("C4", "compare.py", "a via's AREA read for its RPV",
     'key = "RPSQ" if m.group(1) == "CONDUCTOR" else "RPV"', 'key = "RPSQ" if m.group(1) == "CONDUCTOR" else "AREA"',
     ["test_compare.ItfResistance.test_sg13g2"]),
    ("C5", "compare.py", "the copier multiplies the first occurrence of the figure's text, not the field",
     "return line[:m.start()] + repr(float(m.group()) * factors[fields[0].group()]) + line[m.end():], 1",
     "return line.replace(m.group(), repr(float(m.group()) * factors[fields[0].group()]), 1), 1",
     ["test_compare.ScaleLine.test_cases"]),
    ("C6", "compare.py", "a used work directory not refused",
     "    if os.path.exists(work) and (not os.path.isdir(work) or os.listdir(work)):\n", "    if False:\n",
     ["test_compare.UsedDirectory.test_refused"]),
    ("C7", "compare.py", "two extractors' figures counted apart only beyond 11 %",
     "if k == 0 or abs(m / k - 1) > 0.10:", "if k == 0 or abs(m / k - 1) > 0.11:",
     ["test_compare.Summary.test_cases"]),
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
    """(the run's JSON or None, its output, 'time-out' or None)."""
    out = os.path.join(calib, "result.json")
    if os.path.exists(out):
        os.remove(out)
    try:
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(calib, "tests", "run.py"), "--json", out], cwd=calib,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired as exc:
        return None, (exc.output or b"").decode("utf-8", "replace"), "time-out"
    log = p.stdout.decode("utf-8", "replace")
    if not os.path.isfile(out):
        return None, log, None
    with io.open(out, encoding="utf-8") as f:
        return json.load(f), log, None


def own_frame(calib, frame):
    """The last frame is a test file of the copy: calib/tests/test_*.py."""
    if not frame:
        return False
    tests = os.path.realpath(os.path.join(calib, "tests"))
    return (os.path.dirname(os.path.realpath(frame)) == tests and os.path.basename(frame).startswith("test_")
            and frame.endswith(".py"))


def classify(calib, base, res, aimed):
    """(kind, facts) of one break's run against the run with no break (module docstring)."""
    fails = {f["id"]: f["frame"] for f in res["failures"]}
    facts = {"failed by the test's assertion": sorted(t for t, fr in fails.items() if own_frame(calib, fr)),
             "failed elsewhere": sorted(t for t, fr in fails.items() if not own_frame(calib, fr)),
             "errors": sorted(res["errors"]), "gone": sorted(set(base["ran"]) - set(res["ran"])),
             "load errors": [e["file"] for e in res.get("load_errors", [])]}
    if any(t in aimed for t in facts["failed by the test's assertion"]):
        return "assertion", facts
    if any(t in aimed for t in res["errors"]):
        return "error", facts
    if any(t in aimed for t in facts["failed elsewhere"]):
        return "failure in code under test", facts
    if facts["gone"] or facts["load errors"]:
        return "tests gone", facts
    if fails:
        return "failure not aimed", facts
    if res["errors"]:
        return "error not aimed", facts
    return "nothing", facts


def try_break(calib, base, brk):
    bid, name, what, old, new, aims = brk
    aimed = ["px_" + a for a in aims]
    missing = [a for a in aimed if a not in base["passed"]]
    if missing:
        return "aimed test not run", {"aimed tests not run with no break": missing}
    src = os.path.join(CALIB, name)
    with io.open(src, encoding="utf-8", newline="") as f:
        text = f.read()
    n = text.count(old)
    if n != 1:
        return "not applied", {"the text to change is found": n}
    changed = text.replace(old, new)
    if name.endswith(".py"):
        try:
            compile(changed, name, "exec")
        except SyntaxError as exc:
            return "does not compile", {"SyntaxError": str(exc)}
    dst = os.path.join(calib, name)
    try:
        with io.open(dst, "w", encoding="utf-8", newline="") as f:
            f.write(changed)
        res, log, timeout = run_tests(calib)
    finally:
        shutil.copyfile(src, dst)
    if timeout:
        return "time-out", {"after s": TIMEOUT_S}
    if res is None:
        return "no result", {"output's end": log[-1500:]}
    return classify(calib, base, res, aimed)


def main(argv):
    only = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 1
    chosen = [b for b in BREAKS if not only or b[0] in only]
    ids = [b[0] for b in BREAKS]
    if len(set(ids)) != len(ids):
        print("two breaks share an id: no break is tried")
        return 1
    tops = [tempfile.mkdtemp(prefix="pxbreaks-") for _ in range(max(1, jobs))]
    rows, lock = {}, threading.Lock()
    try:
        copies = [make_copy(top) for top in tops]
        base, log, timeout = run_tests(copies[0])
        if base is None or base["failures"] or base["errors"] or base.get("load_errors"):
            print(log[-4000:])
            print("the tests do not pass on the copy with no break%s: no break is tried" % (" (time-out)" if timeout else ""))
            return 1
        print("no break: %d tests, all pass (%d skipped: %s)" % (base["tests"], len(base["skipped"]), ", ".join(base["skipped"]) or "none"))
        sys.stdout.flush()
        free = list(copies)

        def one(brk):
            with lock:
                calib = free.pop()
            try:
                kind, facts = try_break(calib, base, brk)
            finally:
                with lock:
                    free.append(calib)
            with lock:
                rows[brk[0]] = (brk, kind, facts)
                print("%-4s %-28s %s | %s" % (brk[0], kind, brk[2], json.dumps(facts, sort_keys=True)))
                sys.stdout.flush()
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(copies)) as pool:
            for fut in [pool.submit(one, b) for b in chosen]:
                fut.result()
    finally:
        for top in tops:
            shutil.rmtree(top, ignore_errors=True)
    print("\nbreak | kind | aimed tests | what it does")
    counts = {}
    for b in chosen:
        brk, kind, facts = rows[b[0]]
        counts[kind] = counts.get(kind, 0) + 1
        print("%s | %s | %s | %s" % (b[0], kind, ", ".join(a.split(".", 1)[1] for a in b[5]), b[2]))
    caught = counts.get("assertion", 0)
    print("PX breaks: %d tried, %d caught by an aimed test's assertion; by kind: %s"
          % (len(chosen), caught, ", ".join("%s %d" % kv for kv in sorted(counts.items()))))
    return 0 if caught == len(chosen) else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
