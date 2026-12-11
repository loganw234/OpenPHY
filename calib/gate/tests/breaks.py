"""Break gate X on purpose, one way at a time, and show which of its own tests catches each break.

    python -I env/run -- python3 -I -B calib/gate/tests/breaks.py                     every break; the kept files
    python -I env/run -- python3 -I -B calib/gate/tests/breaks.py --only a,b,c        the breaks named; no kept file
    ... --workers 2                                                                    two copies broken at once

It copies the tree (not build/, .git, __pycache__) to a scratch directory and works only there; the tree itself is
never changed, so a harness that dies leaves no broken gate behind. First it runs the gate's tests on the unchanged
copy, and stops with a named failure unless every test passes there. Then, for each break: the text to change must
be in its file exactly once (a break whose text is not found is counted as NOT CAUGHT, and the run fails); the
whole suite is run on the broken copy (without -f: GX7); the break is caught only when a test that passed on the
unchanged copy FAILS, by its own assertion. A test that ends in ERROR is not a catch (GX7, F3; WX6 finding 10): it has
not shown what it was written to show. For each break the harness prints the tests that failed and the tests that
errored, apart. The copy is put back after each break. One copy is broken at a time unless --workers 2 is given
(GX7: one busy process). A kept file of a break no longer listed is taken away (in the tree the run ran on; env/run
does not bring a removal back). What the tests printed on each break is kept in controls/breaks/<name>.txt, the
baseline in controls/breaks/baseline.txt, and what the harness printed in controls/breaks/result.txt, on a whole
run only (not with --only). No kept file is written unless the baseline passed: a failed baseline leaves every kept
file as it was (WX2, 2026-12-10, finding 3). The last line says how many breaks of how many were caught; the exit
code is 0 only if all were.
"""
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "calib", "gate", "controls", "breaks")
C, S = "calib/gate/check.py", "calib/gate/strict.py"
BREAKS = [
    # the gate-writer's first nine
    ("one_sided", C, "    return abs(got / want - 1.0) <= pct / 100.0", "    return got / want - 1.0 <= pct / 100.0"),
    ("say_unescaped", C, '    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))',
     '    return str(text)'),
    ("widened_plate_line", C, '    pl = lines("plate_within_percent")', '    pl = 2 * lines("plate_within_percent")'),
    ("widened_coupling_line", C, "        return self.t[key]\n", '        return 2 * self.t[key] if key == "coupling_within_percent" else self.t[key]\n'),
    ("main_unwrapped", C, "        return run(argv)\n    except SystemExit:\n        raise\n    except BaseException as exc:",
     "        return run(argv)\n    except SystemExit:\n        raise\n    except ArithmeticError as exc:"),
    ("skipped_resistance", C, "    good = within(rr, hr, rl)", "    good = True"),
    ("skipped_doubled_control", C, "            good = within(ratio, want, dl)", "            good = True"),
    ("reader_takes_dot_cards", S, '        if screen(path, n, raw) != "card":\n            continue\n        cards.append',
     '        if screen(path, n, raw) != "card" or (raw.startswith(".") and not raw.lower().startswith((".subckt", ".ends"))):\n'
     '            continue          # the break: unknown dot-cards passed over as if they were comments\n        cards.append'),
    ("passed_file_not_held", C, "        if k not in found:\n            bad += 1", "        if False:\n            bad += 1"),
    # WX's five that no test caught (finding 8), and the control's 'and' made 'or' (finding 1)
    ("misread_control_dropped", C, "            if bad_ok:\n                gate_fail += 1", "            if False:\n                gate_fail += 1"),
    ("expected_pairs_not_held", C, '        if ep["must_be_run"]:', "        if False:"),
    ("offers_twice_allowed", C, '        if k in seen:\n            raise strict.Refused("%s names %s on %s twice" % (path, k[0], k[1]))\n        seen.add(k)\n        offers[k]',
     "        seen.add(k)\n        offers[k]"),
    ("per_area_is_the_large_square_alone", C, "    return (c1 * s2 - c2 * s1) / (s1 * s1 * s2 - s2 * s2 * s1) * 1e18", "    return c1 / (s1 * s1) * 1e18"),
    ("wire_total_counts_ground_only", C, "    hits = [v for k, v in cs.items() if a in k and k[0] != k[1]]",
     '    hits = [v for k, v in cs.items() if k == tuple(sorted((a, "0")))]'),
    # WX's that were caught, kept so that they stay caught
    ("version_not_held", C, '        elif rec["version"] != found[k]["version"]:', "        elif False:"),
    ("no_record_not_held", C, "        if k not in have:\n            bad += 1", "        if False:\n            bad += 1"),
    ("guard_sees_nothing", C, "    changed = sorted(k for k in set(guard) | set(after) if guard.get(k) != after.get(k))", "    changed = []"),
    ("case_not_folded", S, "        a, b = t[1].lower(), t[2].lower()", "        a, b = t[1], t[2]"),
    ("protect_off", C, "    if libc.prctl(4, 0, 0, 0, 0) != 0:", "    if libc.prctl(4, 1, 0, 0, 0) != 0:"),
    # GX4's mends, each broken back
    ("factor_fixed_at_two", C, '    factors = draw_factors(rng, d["kinds"], lo, hi, *d["ratio_at_least"])',
     '    factors = dict.fromkeys(d["kinds"], 2.0)'),
    ("sizes_fixed", C, "            sizes[kit][name] = float(rng.randint(a, b))",
     '            sizes[kit][name] = float(auth["kits"][kit]["structures"][name].get("side_um") or auth["kits"][kit]["structures"][name]["length_um"])'),
    ("references_not_drawn", C, '    return {"r_ohm": ka["wire_r"]["inputs_as_read"]["rpsq_ohm"] * st["wire_r"]["length_um"] / w,',
     '    return {"r_ohm": ka["wire_r"]["hand_ohm"],'),
    ("control_wires_unheld", C, "            gate_fail += held(\"%s %.1f aF\" % (name, f2[key] * 1e18), fig[key], f2[key], want,",
     "            gate_fail += held(\"%s %.1f aF\" % (name, f2[key] * 1e18), fig[key], f2[key], f2[key] / fig[key],"),
    ("control_coupling_unheld", C, 'fig["pair"], f2["pair"], factors["sidewall"],', 'fig["pair"], f2["pair"], f2["pair"] / fig["pair"],'),
    ("resistance_may_follow", C, 'rr, f2["r"], 1.0, "the file', 'rr, f2["r"], f2["r"] / rr, "the file'),
    ("any_file_taken", C, "        if foreign:\n", "        if False:\n"),
    ("pinned_hash_not_rechecked", C, "            if now != want:", "            if False:"),
    ("unclaimed_refusal_fails", C, '            say(mark(False), "extract", "%s, %s%s: refused: %s"', '            say("FAIL", "extract", "%s, %s%s: refused: %s"'),
    ("unclaimed_missing_value_fails", C, '        say(mark(False), "extract", "%s%s: %s" % (who, tag, pq(exc, 400)))',
     '        say("FAIL", "extract", "%s%s: %s" % (who, tag, pq(exc, 400)))'),
    ("unclaimed_control_fails", C, "            say(mark(good), \"extract\", \"%s control%s: %s, %.3f times %s",
     "            say(\"PASS\" if good else \"FAIL\", \"extract\", \"%s control%s: %s, %.3f times %s"),
    ("ring_table_read_late", C, "    fit, net_sha = ring\n", '    fit, net_sha = measured_fit(auth), sha256(os.path.join(ROOT, ra["netlist"]["path"]))\n'),
    ("ring_table_not_guarded", C, '    guarded_files = ["third_party/MANIFEST.json", auth["ring"]["netlist"]["path"], auth["ring"]["measurements"]["path"]]',
     "    guarded_files = []"),
    ("pycache_not_guarded", C, "        for d, dirs, names in os.walk(os.path.join(ROOT, top)):\n",
     '        for d, dirs, names in os.walk(os.path.join(ROOT, top)):\n            dirs[:] = [x for x in dirs if x != "__pycache__"]\n'),
    ("output_file_allowed", C, "    as_files = output_files()", "    as_files = []"),
    ("name_with_a_newline", C, '    if not NAME.fullmatch(x) or ".." in x:', '    if not re.match(NAME.pattern + "$", x) or ".." in x:'),
    ("magic_continuation_taken", "calib/gate/doubling.py", '            if body.rstrip().endswith("\\\\"):', "            if False:"),
    # GX5's round (WX2's findings 3 and 4): a factor for each kind, each structure held to its own kinds
    ("one_factor_for_every_kind", C, '    factors = draw_factors(rng, d["kinds"], lo, hi, *d["ratio_at_least"])',
     '    factors = dict.fromkeys(d["kinds"], rng.randint(lo, hi) / 100.0)'),
    ("factors_not_apart", C, "        a = up(v)\n", "        a = v\n"),
    ("factors_not_shuffled", C, "    rng.shuffle(vals)\n", "    vals.sort()\n"),
    ("copy_one_kind_for_all", "calib/gate/doubling.py", "                    toks[i] = _fmt(fk[KIND_OF[words[0]]] * float(t))",
     '                    toks[i] = _fmt(fk["area"] * float(t))'),
    ("plate_held_to_sidewall", C, 'a, ad, factors["overlap"],', 'a, ad, factors["sidewall"],'),
    ("coupling_held_to_overlap", C, 'fig["pair"], f2["pair"], factors["sidewall"],', 'fig["pair"], f2["pair"], factors["overlap"],'),
    ("wire_ratio_unweighted", C, '    return (factors["area"] * a + factors["perimeter"] * p) / (a + p), a, p',
     '    return (factors["area"] + factors["perimeter"]) / 2, a, p'),
    ("wire_ratio_area_only", C, '    return (factors["area"] * a + factors["perimeter"] * p) / (a + p), a, p', '    return factors["area"], a, p'),
    # the lead's addition to round 5: files the gate reads and does not own, each case a FAIL by name
    ("manifest_read_plainly", C, '    m, why = read_not_owned_json("third_party/MANIFEST.json")',
     '    m, why = read_json(os.path.join(ROOT, "third_party/MANIFEST.json")), None'),
    ("manifest_form_unchecked", C, "    except (KeyError, TypeError) as exc:\n        return None, \"third_party/MANIFEST.json does not have the form",
     "    except ZeroDivisionError as exc:\n        return None, \"third_party/MANIFEST.json does not have the form"),
    ("manifest_entry_unchecked", C, "        elif rel not in listed:", "        elif False:"),
    ("ring_file_existence_unchecked", C, '        if not os.path.isfile(os.path.join(ROOT, rel)):\n            out.append("%s is absent" % rel)\n        elif why:',
     "        if why:"),
    ("ring_table_errors_unguarded", C, "        except (OSError, UnicodeDecodeError, KeyError, ValueError, ZeroDivisionError, csv.Error) as exc:",
     "        except ZeroDivisionError as exc:"),
    ("env_manifest_existence_unchecked", C, '    if not os.path.isfile(path):\n        return None, "%s is absent" % mrel',
     '    if False:\n        return None, "%s is absent" % mrel'),
    ("kit_figures_unguarded", C, "        except (OSError, UnicodeDecodeError, ValueError) as exc:\n            unread += 1",
     "        except ZeroDivisionError as exc:\n            unread += 1"),
    ("targets_read_plainly", C, '    targets, why = read_not_owned_json("spec/targets.json")',
     '    targets, why = read_json(os.path.join(ROOT, "spec/targets.json")), None'),
    # GX6's round (WX3's findings): every kind held, the ratio of 5/4, no count in the guard's line, every module
    # loaded inside the catch, and WX3's two breaks of round 5 that no test caught and whose code stays
    ("side_line_dropped", C, '        gate_fail += held("side, top-bot', '        0 and held("side, top-bot'),
    ("square_line_dropped", C, '        gate_fail += held("Metal1 square', '        0 and held("Metal1 square'),
    ("side_held_to_overlap", C, 'side_b, f2["side"], factors["sideoverlap"],', 'side_b, f2["side"], factors["overlap"],'),
    ("square_held_to_perimeter", C, 'sa, sd, factors["area"],', 'sa, sd, factors["perimeter"],'),
    ("side_against_the_first_extraction", C, 'side_b, f2["side"], factors["sideoverlap"],', 'fig["side"], f2["side"], factors["sideoverlap"],'),
    ("second_copy_as_the_first", C, 'copies, "changed_b", dict(factors, sideoverlap=1.0))', 'copies, "changed_b", factors)'),
    ("ratio_made_1_2", "calib/gate/authority.json", '"ratio_at_least": [5, 4],', '"ratio_at_least": [6, 5],'),
    ("range_high_end_moved", "calib/gate/authority.json", '"factor_hundredths": [225, 600],', '"factor_hundredths": [225, 590],'),
    ("range_low_end_moved", "calib/gate/authority.json", '"factor_hundredths": [225, 600],', '"factor_hundredths": [200, 600],'),
    ("count_back_in_the_guard_line", C, '        say("PASS", "guard", "the files the gate rests on (every file under %s; the ring\'s netlist and table, and third_party/MANIFEST.json%s) are as they were before the parcel\'s processes ran"\n            % (", ".join(GUARDED),',
     '        say("PASS", "guard", "the %d files the gate rests on (every file under %s; the ring\'s netlist and table, and third_party/MANIFEST.json%s) are as they were before the parcel\'s processes ran"\n            % (len(guard), ", ".join(GUARDED),'),
    ("doubling_imported_outside", C, 'doubling = _load("doubling", MODULES[0][2])', "import doubling"),
    ("fieldsolve_imported_outside", C, 'fieldsolve = _load("fieldsolve", MODULES[1][2])', "import fieldsolve"),
    ("layout_imported_outside", C, 'layout = _load("layout", MODULES[2][2])', "import layout"),
    ("strict_imported_outside", C, 'strict = _load("strict", MODULES[3][2])', "import strict"),
    ("extractors_imported_outside", C, 'extractors = _load("spec.extractors", MODULES[4][2])', "from spec import extractors"),
    ("load_failures_not_said", C, "        if LOAD_FAILS:\n", "        if False:\n"),
    ("magic_terms_not_read_again", C, '            take(["%s %s %s (Magic)" % (kit, word, mt["layer"])],', '            0 and take(["%s %s %s (Magic)" % (kit, word, mt["layer"])],'),
    ("wx3_two_files_one_name", C, "        if len(set(os.path.basename(x) for x in files)) != len(files):", "        if False:"),
    ("wx3_no_file_named_allowed", C, "        if not files:\n            raise Stops(", "        if False:\n            raise Stops("),
    ("harness_keeps_failed_baseline", "calib/gate/tests/breaks.py",
     '        if rc != 0 or failed or errored or not seen or not last.startswith("OK"):\n            say("baseline: FAILED',
     '        io.open(os.path.join(OUT, "baseline.txt"), "w", encoding="utf-8").write(out)\n'
     '        if rc != 0 or failed or errored or not seen or not last.startswith("OK"):\n            say("baseline: FAILED'),
    # GX7, F2: WX6's five breaks that no test caught (WX6 report, finding 3), on the code as it is now
    ("wx6_zero_before_passes", C, "                    return 1\n            ratio = after / before\n",
     "                    return 0 if which == \"before\" and v == 0 else 1\n            ratio = after / before if before else want\n"),
    ("wx6_squares_per_area_with_the_plates_sides", C, 'sd = per_area(f2["s1"], f2["s2"], ka, "sub_large", "sub_small")', 'sd = per_area(f2["s1"], f2["s2"], ka)'),
    ("wx6_perimeter_not_read_again", C, 'for word, fig in (("defaultareacap", "area_af_per_um2"), ("defaultperimeter", "perimeter_af_per_um")):',
     'for word, fig in (("defaultareacap", "area_af_per_um2"),):'),
    ("wx6_kinds_not_held_to_doubling", C, '    if tuple(d["kinds"]) != doubling.KINDS:', "    if False:"),
    ("wx6_guard_line_without_the_layouts", C, '''% (", ".join(GUARDED), "; the run's layouts" if "extract" in only else ""))''',
     '''% (", ".join(GUARDED), ""))'''),
    # GX7, F1: every error a reader can raise is its named refusal
    ("f1_json_float_unheld", S, "parse_float=_finite,", "parse_float=float,"),
    ("f1_json_recursion_unnamed", S, "except (ValueError, OSError, RecursionError, MemoryError) as exc:", "except (ValueError, OSError, MemoryError) as exc:"),
    ("f1_spice_value_by_power", S, 'v = float(m.group(1) + m.group(2) + ("e" + m.group(3) if m.group(3) else "")) * SUFFIX',
     "v = float(m.group(1) + m.group(2)) * 10.0 ** int(m.group(3) or 0) * SUFFIX"),
    ("f1_netlist_decode_unnamed", S, "    except (OSError, UnicodeDecodeError) as exc:\n", "    except OSError as exc:\n"),
    ("f1_offers_not_lists", C, 'or not isinstance(data["offers"], list) or not isinstance(data["not_offered"], list):', "or False:"),
    ("f1_ring_subckt_unnamed", S, '            if len(t) < 2:\n                raise Refused("%s line %d: a .subckt with no name"',
     '            if False:\n                raise Refused("%s line %d: a .subckt with no name"'),
    # GX7, F3: a catch is a FAIL
    # (each text split in two here, so that this list holds no second copy of it)
    ("f3_harness_counts_errors", "calib/gate/tests/breaks.py", "                hit = [b for b in failed" + " if b in seen and b not in by_code]",
     "                hit = [b for b in failed + errored if b in seen and b not in by_code]"),
    ("f3_harness_errors_not_said", "calib/gate/tests/breaks.py", '("; errored, not a catch: " + short(err))' + ' if err else ""', '""'),
    # GX7, F4: every number that can decide a verdict comes from authority.json 'numbers'
    ("f4_flow_timeout_typed", C, '        timeout = NUMBERS["flow_process_timeout_s"]', "        timeout = 1200"),
    ("f4_ring_timeout_typed", C, 'timeout=NUMBERS["ring_process_timeout_s"])', "timeout=600)"),
    ("f4_fastercap_timeout_typed", C, 'timeout=NUMBERS["fastercap_timeout_s"],', "timeout=900,"),
    ("f4_halfwidth_typed", C, 'return {"ground_y": s["ground_y_um"], "halfwidth": NUMBERS["field_solve_halfwidth_um"],',
     'return {"ground_y": s["ground_y_um"], "halfwidth": 30.0,'),
    ("f4_round_halfwidth_typed", C, 'fs_solve({"ground_y": 0.0, "halfwidth": NUMBERS["field_solve_halfwidth_um"],',
     'fs_solve({"ground_y": 0.0, "halfwidth": 30.0,'),
    ("f4_probe_timeout_typed", C, 'timeout=NUMBERS["tool_probe_timeout_s"])', "timeout=60)"),
    ("f4_figures_tolerance_typed", C, 'NUMBERS["figures_as_read_relative"] * max', "1e-12 * max"),
    ("f4_hand_tolerance_typed", C, '> NUMBERS["hand_arithmetic_relative"]]', "> 1e-4]"),
    ("f4_numbers_unknown_taken", C, "    if unknown:\n        raise NumbersRefused", "    if False:\n        raise NumbersRefused"),
    # GX7, F5: pass_lines.X read whole, before anything runs
    ("f5_unknown_line_taken", C, '        if unknown:\n            raise LinesRefused("spec/targets.json pass_lines.X holds',
     '        if False:\n            raise LinesRefused("spec/targets.json pass_lines.X holds'),
    ("f5_infinite_line_taken", C, "or not math.isfinite(v) or not 0 < v < 100:", "or not 0 < v:"),
    ("f5_plate_figure_unheld", C, "        if dec is None or abs(decimal.Decimal(text_of(hand)) - decimal.Decimal(text_of(fig))) > decimal.Decimal(5).scaleb(-dec - 1):", "        if False:"),
    ("f5_by_kit_absent_taken", C, '        if "wire_against_by_kit" not in self.t:', "        if False:"),
    # GX7, F6: a printed cause is the cause
    ("f6_flow_failure_called_the_gates", C, '        except (FlowError, strict.Refused) as exc:\n            raise Stops(',
     "        except strict.Refused as exc:\n            raise Stops("),
    ("f6_gate_error_a_report_when_unclaimed", C, 'say("FAIL", "extract", "%s control%s: an error the gate does not expect',
     'say(mark(False), "extract", "%s control%s: an error the gate does not expect'),
    # GX7, F7: a per area of zero or below is refused
    ("f7_per_area_not_refused", C, "        if not (v > 0 and math.isfinite(v)):\n            refused_area.add(key)",
     "        if False:\n            refused_area.add(key)"),
    ("f7_negative_after_taken", C, '                if not (v > 0 and math.isfinite(v)):\n                    say(mark(False), "extract", "%s control%s: %s: the figure',
     '                if v == 0:\n                    say(mark(False), "extract", "%s control%s: %s: the figure'),
    # GX7, F8: the README's counts over the draws are the arithmetic's
    ("f8_readme_count_misstated", "calib/gate/README.md", "(b) at 1305, (c) at", "(b) at 1306, (c) at"),
    # GX7, F9: a test leaves the tree as it found it
    ("f9_forged_runs_in_the_tree", "calib/gate/tests/test_gate.py", 'os.path.join(root, "calib", "gate", "check.py"), "--only", "ring",',
     'os.path.join(GATE, "check.py"), "--only", "ring",'),
    # GX8, A: nothing a parcel's process can write is on the gate's import path
    # the mend out: the old loader (the tree on sys.path, each module imported by its name), in either order
    ("a_path_back", C, "        m = None\n        for name, rel in LOAD_FROM[module]:\n            m = load_file(name, rel)\n        return m\n",
     "        sys.path[0:0] = [HERE, ROOT]\n        import importlib\n        return importlib.import_module(module)\n"),
    ("a_path_top_first", C, "        m = None\n        for name, rel in LOAD_FROM[module]:\n            m = load_file(name, rel)\n        return m\n",
     "        sys.path[0:0] = [ROOT, HERE]\n        import importlib\n        return importlib.import_module(module)\n"),
    ("a_tree_as_site", C, "HERE = os.path.dirname(os.path.abspath(__file__))\nROOT = os.path.dirname(os.path.dirname(HERE))\n", "HERE = os.path.dirname(os.path.abspath(__file__))\nROOT = os.path.dirname(os.path.dirname(HERE))\nimport site  # noqa\nsys.path[0:0] = [HERE, ROOT]\nsite.addsitedir(HERE)\nsite.addsitedir(ROOT)\n"
     "sys.modules.pop('sitecustomize', None)\ntry:\n    __import__('sitecustomize')\nexcept ImportError:\n    pass\n"),
    ("a_self_check_start_off", C, '        alien = self_check("at its start")\n', "        alien = []\n"),
    ("a_self_check_end_off", C, '    for why in self_check("before its last line"):\n        say("FAIL", "gate", why)\n', ""),
    ("a_foreign_modules_blind", C, "        if r in OWN_REAL or any(", "        if True or any("),
    # GX8, B: nothing of the parcel's outlives the gate; the header says only what is true
    ("b_group_not_ended", C, "    left = group_members(pgid)\n    if not left:\n        return 0\n", "    return 0\n"),
    ("b_flow_in_the_gates_group", C, "stderr=subprocess.STDOUT, start_new_session=True,", "stderr=subprocess.STDOUT,"),
    ("b_header_says_output_closed", C, "the gate's own process is %s to the parcel's processes", "the gate's output is %s to the parcel's processes"),
    # GX8, C: strict readers and bounds
    ("c_authority_read_plainly", C, '        auth = strict.load_json(os.path.join(HERE, "authority.json"))', '        auth = read_json(os.path.join(HERE, "authority.json"))'),
    ("c_decimals_by_repr", C, '    t = getattr(v, "text", None) or repr(float(v))', "    t = repr(float(v))"),
    ("c_numbers_range_unheld", C, "        if not lo <= v <= hi:", "        if False:"),
    ("c_numbers_entry_keys_unheld", C, "        if not isinstance(e, dict) or sorted(e) != sorted(NUMBER_ENTRY):", '        if not isinstance(e, dict) or "value" not in e:'),
    ("c_numbers_texts_unheld", C, "            if not isinstance(e[t], str) or not e[t].strip():", "            if not isinstance(e[t], str):"),
    # GX8, D: causes named truly
    ("d_subnormal_taken", S, "    if v != 0 and abs(v) < NORMAL_MIN:", "    if False:"),
    ("d_pivot_absolute", S, "        if not abs(g[piv][c]) >= PIVOT_RELATIVE * gmax:", "        if abs(g[piv][c]) < 1e-30:\n            return None\n        if False:"),
    ("d_result_unchecked", S, "    if not (math.isfinite(out) and out > 0):", "    if False:"),
    # GX8, E: sizes
    ("e_bytes_unheld", S, "        if max_bytes is not None and os.path.getsize(path) > max_bytes:", "        if False:"),
    ("e_lines_unheld", S, "                if max_lines is not None and n > max_lines:", "                if False:"),
    ("e_nodes_unheld", S, "    if max_nodes is not None and len(reach) > max_nodes:", "    if False:"),
    ("e_limits_not_given", C, ', PORTS[ka["structures"][cell]["kind"]],\n                                 max_bytes=NUMBERS["netlist_max_bytes"], max_lines=NUMBERS["netlist_max_lines"])',
     ', PORTS[ka["structures"][cell]["kind"]])'),
    ("e_nodes_not_given", C, 'strict.effective_r(got["wire_r"][1], "a", "b", max_nodes=NUMBERS["netlist_max_nodes"])', 'strict.effective_r(got["wire_r"][1], "a", "b")'),
    ("e_memory_unnamed", S, "    except MemoryError:\n        raise Refused(", "    except ZeroDivisionError:\n        raise Refused("),
    # GX8, F: WX7's breaks that no test caught
    ("f_numbers_bool_taken", C, "        ok = not isinstance(v, bool) and isinstance(v, (int, float))", "        ok = isinstance(v, (int, float))"),
    ("g_after_unclaimed_fails", C, '                    say(mark(False), "extract", "%s control%s: %s: the figure',
     '                    say("FAIL", "extract", "%s control%s: %s: the figure'),
    ("f_numbers_whole_taken", C, "            ok = isinstance(v, int)         # written whole", "            ok = True         # written whole"),
    ("f_not_offered_unheld", C, ' or not isinstance(data["not_offered"], list):', ":"),
    ("f_whole_bound_400", S, '    if len(text.lstrip("-")) > 308:', '    if len(text.lstrip("-")) > 400:'),
    ("f_plate_tolerance_06", C, "> decimal.Decimal(5).scaleb(-dec - 1):", "> decimal.Decimal(6).scaleb(-dec - 1):"),
    ("f_rests_on_extra_taken", C, "sorted(rests) != others", "not set(others) <= set(rests)"),
    ("f_rests_on_text_unheld", C, " or not all(isinstance(v, str) and v.strip() for v in rests.values()):", ":"),
    ("f_stage_value_error_unnamed", C, "        except ValueError as exc:            # figures() and cap()", "        except ZeroDivisionError as exc:            # figures() and cap()"),
    ("f_stage_oserror_words", C, '"%s: a file could not be read or written: %s: %s"', '"%s: the flow was refused: %s: %s"'),
    ("f_harness_failed_counts_errors", "calib/gate/tests/breaks.py", "FAILED = re.compile(r" + '"^FAIL: ', 'FAILED = re.compile(r"^(?:FAIL|ERROR): '),
    ("f_harness_only_error_not_said", "calib/gate/tests/breaks.py", 'verdict = "NOT CAUGHT: caught only' + ' by an error, a vanished test or a failure not a test\'s own"', 'verdict = "NOT CAUGHT"'),
    ("f_by_kit_shape_unheld", C, "        if not isinstance(by_kit, dict):\n            raise LinesRefused", "        if False:\n            raise LinesRefused"),
    # GX9, A: what a flow leaves behind (WX8 findings 2 and 3, and its table's rows)
    ("a9_members_session_dropped", C, "        mine = group == pgid or session == pgid", "        mine = group == pgid"),
    ("a9_members_group_dropped", C, "        mine = group == pgid or session == pgid", "        mine = session == pgid"),
    ("a9_zombies_counted", C, '        if state == "Z" or pid == below:', "        if pid == below:"),
    ("a9_no_kill_by_pid", C, "        for pid in group_members(pgid):\n            kill_pid(pid)\n", ""),
    ("a9_still_not_said", C, "    if still:\n        say(", "    if False:\n        say("),
    ("a9_closing_no_end_groups", C, '    its process holds, checked again (a FAIL by name for any from elsewhere)."""\n    end_groups()\n',
     '    its process holds, checked again (a FAIL by name for any from elsewhere)."""\n'),
    ("a9_signals_not_caught", C, "        catch_ending_signals()      # the gate's own", "        pass      # the gate's own"),
    ("a9_signal_no_end", C, "        sys.stdout.flush()\n        end_groups()\n        sys.stdout.flush()", "        sys.stdout.flush()"),
    ("a9_signal_exit_zero", C, "        os._exit(128 + signum)", "        os._exit(0)"),
    ("a9_named_half_dropped", C, " or _within(os.path.normpath(os.path.abspath(str(f))), d)", ""),
    ("a9_real_half_dropped", C, "any(_within(r, d) or _within(", "any(_within("),
    # GX9, B: WX8's breaks the suite let through, and the round's own
    ("f9_slack_negative", C, "> decimal.Decimal(5).scaleb(-dec - 1):", ">= decimal.Decimal(5).scaleb(-dec - 1):"),
    ("f9_slack_removed", C, "abs(decimal.Decimal(text_of(hand)) - decimal.Decimal(text_of(fig)))", "abs(hand - fig)"),
    ("f9_slack_widened", C, "> decimal.Decimal(5).scaleb(-dec - 1):", "> decimal.Decimal(5).scaleb(-dec - 1) * (1 + decimal.Decimal(1).scaleb(-6)):"),
    ("f9_normal_min_inclusive", S, "    if v != 0 and abs(v) < NORMAL_MIN:", "    if v != 0 and abs(v) <= NORMAL_MIN:"),
    ("f9_near_one_direction", S, "        near.setdefault(y, []).append(x)\n", ""),
    ("f9_pivot_1e100", S, "PIVOT_RELATIVE = 1e-12", "PIVOT_RELATIVE = 1e-100"),
    ("f9_pivot_1e3", S, "PIVOT_RELATIVE = 1e-12", "PIVOT_RELATIVE = 1e-3"),
    ("f9_kind_not_applied", C, "        out[k] = kind(v)", "        out[k] = v"),
    ("f9_int_key_float_taken", C, "            ok = isinstance(v, int)         # written whole", "            ok = v == int(v)         # written whole"),
    ("f9_harness_vanished_unflagged", "calib/gate/tests/breaks.py", "            elif err" + " or gone or coded", "            elif err or coded"),
    ("f9_harness_vanished_not_found", "calib/gate/tests/breaks.py", "gone = sorted(seen - set(" + "ran_ids))", "gone = []"),
    # GX9, C: programs found once, as absolute paths, in places this user cannot write
    ("c9_found_not_checked", C, "        w = writable_above(found)\n", "        w = None\n"),
    ("c9_not_stopped", C, "    if placed:\n        for why in placed:", "    if False:\n        for why in placed:"),
    ("c9_versions_by_name", C, "            cmd = [program_path(tool)] + opts", "            cmd = [tool] + opts"),
    ("c9_solve_by_name", "calib/gate/fieldsolve.py", '    args = [program, "cross.txt",', '    args = ["FasterCap", "cross.txt",'),
    ("c9_solve_path_unheld", "calib/gate/fieldsolve.py", "    if not (isinstance(program, str) and os.path.isabs(program)):", "    if False:"),
    ("c9_resolved_half_dropped", C, "    for start in (os.path.abspath(path), os.path.realpath(path)):", "    for start in (os.path.abspath(path),):"),
    ("c9_found_half_dropped", C, "    for start in (os.path.abspath(path), os.path.realpath(path)):", "    for start in (os.path.realpath(path),):"),
    # GX9, D: a signed value below a float's range
    ("d9_signed_underflow_taken", S, '    if v == 0 and re.search(r"[1-9]", m.group(2)):', "    if False:"),
    # GX10, A: every entry of PATH, the interpreter, the programs, closed before any start
    ("wx9_found_not_resolved", C, "        found = os.path.abspath(found)\n        w = writable_above(found)", "        found = os.path.realpath(found)\n        w = writable_above(found)"),
    ("wx9_versions_fall_back_to_name", C, "            cmd = [program_path(tool)] + opts", "            cmd = [PROGRAM_PATHS.get(tool, tool)] + opts"),
    ("wx9_only_own_files_count", C, "        return os.access(p, os.W_OK) or os.stat(p).st_uid == os.geteuid()", "        return os.access(p, os.W_OK) and os.stat(p).st_uid == os.geteuid()"),
    ("a10_owner_not_counted", C, "        return os.access(p, os.W_OK) or os.stat(p).st_uid == os.geteuid()", "        return os.access(p, os.W_OK)"),
    ("a10_root_not_looked_at", C, "            up = os.path.dirname(p)\n            if up == p:\n                break\n            p = up\n    return None\n\n\ndef path_faults",
     "            up = os.path.dirname(p)\n            if os.path.dirname(up) == up:\n                break\n            p = up\n    return None\n\n\ndef path_faults"),
    ("a10_entries_not_looked_at", C, "    placed = path_faults() + find_programs()", "    placed = find_programs()"),
    ("a10_entry_not_checked", C, "        w = writable_above(d)\n        if w is not None:", "        w = None\n        if w is not None:"),
    ("a10_relative_entry_taken", C, "        if not d or not os.path.isabs(d):", "        if not d:"),
    ("a10_empty_entry_taken", C, "        if not d or not os.path.isabs(d):", "        if d and not os.path.isabs(d):"),
    ("a10_interpreter_unchecked", C, "    w = writable_above(sys.executable)\n", "    w = None\n"),
    ("a10_fastercap_absent_taken", C, '            if name == "FasterCap":\n                fails.append(', '            if False:\n                fails.append('),
    ("a10_probes_before_the_check", C, "    placed = path_faults() + find_programs()     # before",
     "    find_programs()\n    for line in tool_versions():\n        print(line)\n    placed = path_faults() + find_programs()     # before"),
    ("a10_check_before_closing", C, "    try:\n        closed = protect()\n    except Unprotected as exc:",
     "    placed = path_faults() + find_programs()\n    if placed:\n        for why in placed:\n            say(\"FAIL\", \"gate\", why)\n"
     "        print(\"GATE X: NOT PASSED\")\n        return 1\n    try:\n        closed = protect()\n    except Unprotected as exc:"),
    # GX10, B: signals and what a flow leaves
    ("wx9_kill_pid_by_sigterm", C, "        os.kill(pid, 9)\n", "        os.kill(pid, 15)\n"),
    ("wx9_flow_keeps_the_mask", C, "                                 preexec_fn=unblock_ending_signals if masked else None)", "                                 preexec_fn=None)"),
    ("wx9_window_open", C, "        if masked:\n            signal.pthread_sigmask(signal.SIG_BLOCK, ENDING)\n", "        if masked:\n            pass\n"),
    ("wx9_signal_ends_last_group_only", C, "        sys.stdout.flush()\n        end_groups()\n        sys.stdout.flush()\n    finally:",
     "        sys.stdout.flush()\n        for pgid, what in GROUPS[-1:]:\n            end_group(pgid, what)\n        sys.stdout.flush()\n    finally:"),
    ("b10_gate_keeps_the_mask", C, "        finally:\n            if masked:\n                signal.pthread_sigmask(signal.SIG_UNBLOCK, ENDING)", "        finally:\n            if masked:\n                pass"),
    ("b10_flow_unblock_dropped", C, "    if hasattr(signal, \"pthread_sigmask\"):\n        signal.pthread_sigmask(signal.SIG_UNBLOCK, ENDING)", "    if False:\n        signal.pthread_sigmask(signal.SIG_UNBLOCK, ENDING)"),
    ("b10_quit_left_ignored", C, "    for s in DEFAULTED:\n        signal.signal(s, signal.SIG_DFL)\n", ""),
    ("b10_descent_not_looked_at", C, "            if parent == below:\n                mine = True", "            if False:\n                mine = True"),
    ("b10_not_a_subreaper", C, "    if libc.prctl(36, 1, 0, 0, 0) != 0:", "    if True:"),
    ("b10_below_not_ended", C, '    end_group(BELOW, "a process below the gate")\n', ""),
    ("b10_group_of_minus_one_killed", C, "    if pgid <= 0:\n        return\n    try:\n        os.killpg(pgid, 9)", "    if pgid == 0:\n        return\n    try:\n        os.killpg(pgid, 9)"),
    # GX10, C: the plate exactly, the readers' cases
    ("wx9_first_digit_only", S, '    if v == 0 and re.search(r"[1-9]", m.group(2)):', '    if v == 0 and re.search(r"[1-9]", m.group(2)[:1]):'),
    ("wx9_exponent_whole_taken", C, "            ok = isinstance(v, int)         # written whole",
     "            ok = isinstance(v, int) or (isinstance(v, float) and v.is_integer() and 'e' in (getattr(v, 'text', '') or ''))         # written whole"),
    ("wx9_pivot_1e7", S, "PIVOT_RELATIVE = 1e-12", "PIVOT_RELATIVE = 1e-7"),
    ("c10_hand_by_float", C, "    return getattr(v, \"text\", None) or repr(float(v))\n\n\nclass Lines", "    return repr(round(float(v), 6))\n\n\nclass Lines"),
    # GX10, D: the harness
    ("wx9_harness_new_failure_counts", "calib/gate/tests/breaks.py", "hit = [b for b in failed" + " if b in seen and b not in by_code]", "hit = [b for b in failed if b not in by_code]"),
    ("d10_harness_code_failure_counts", "calib/gate/tests/breaks.py", "hit = [b for b in failed if b in seen" + " and b not in by_code]", "hit = [b for b in failed if b in seen]"),
    ("d10_harness_no_compile_check", "calib/gate/tests/breaks.py", "                why = compiles(rel, text.replace(old, new))\n", "                why = None\n"),
    ("d10_harness_frame_anywhere", "calib/gate/tests/breaks.py", "def not_own(out):\n", "def not_own(out):\n    return set()\n"),
]

TEST = [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "calib/gate/tests", "-t", ".", "-v"]
ID = re.compile(r"^(test\w*) \(([\w.]+)\)")
FAILED = re.compile(r"^FAIL: (test\w*) \(([\w.]+)\)")       # a catch: a test that failed by its own assertion
ERRORED = re.compile(r"^ERROR: (test\w*) \(([\w.]+)\)")     # not a catch (GX7, F3)
FRAME = re.compile(r'^  File "([^"]+)", line \d+')                # a frame of a traceback


def not_own(out):
    """The ids of the tests that FAILED by an AssertionError raised outside the tests' own files: the last frame of
    its traceback is in the code under test (check.py may raise AssertionError itself), not in calib/gate/tests/
    (GX10, D.2). Such a failure is not a test's own assertion. A FAIL with no frame given is taken as the test's own."""
    out_ids, current, last = set(), None, None
    for line in out.split("\n"):
        m = FAILED.match(line) or ERRORED.match(line)
        if m or line.startswith("=" * 20) or line.startswith("Ran "):
            if current is not None and last is not None and "calib/gate/tests/" not in last.replace("\\", "/"):
                out_ids.add(current)
            current, last = (m.group(2) if m and line.startswith("FAIL: ") else None), None
            continue
        f = FRAME.match(line)
        if f and current is not None:
            last = f.group(1)
    if current is not None and last is not None and "calib/gate/tests/" not in last.replace("\\", "/"):
        out_ids.add(current)
    return out_ids


def compiles(rel, text):
    """None if the broken file still compiles (a file that is not Python is not compiled), else why not (GX10, D.1):
    a break that leaves its file unparseable shows nothing of what it names, and is counted apart, not run."""
    if not rel.endswith(".py"):
        return None
    try:
        compile(text, rel, "exec")
    except (SyntaxError, ValueError) as exc:
        return "%s: %s" % (type(exc).__name__, exc)
    return None


def escaped(text):
    """Every line with what is not printable written as an escape (a break can let such text through)."""
    return "\n".join("".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in l)
                     for l in text.replace("\r\n", "\n").split("\n"))


def run_tests(copy):
    """The whole suite on a copy, without -f (with -f a test that errored first would hide a later FAIL). Returns
    (exit, output, the ids that ran, the ids that FAILED, the ids that ERRORED, the 'Ran' line)."""
    p = subprocess.run(TEST, cwd=copy, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1800)
    out = escaped(p.stdout.decode("utf-8", "replace"))
    lines = out.split("\n")
    seen = {m.group(2) for m in map(ID.match, lines) if m}
    failed = sorted({m.group(2) for m in map(FAILED.match, lines) if m})
    errored = sorted({m.group(2) for m in map(ERRORED.match, lines) if m})
    ran = [l for l in lines if l.startswith("Ran ")]
    return p.returncode, out, seen, failed, errored, (ran[-1] if ran else "Ran nothing")


def short(ids):
    """A test id written as Class.test_name."""
    return ", ".join(h.rsplit(".", 2)[-2] + "." + h.rsplit(".", 1)[-1] for h in ids)


def main(argv=()):
    said = []
    argv = list(argv)
    only, workers = None, 1
    while argv:
        a = argv.pop(0)
        if a == "--only" and argv:
            only = argv.pop(0).split(",")
        elif a == "--workers" and argv and argv[0] in ("1", "2"):
            workers = int(argv.pop(0))
        else:
            print("breaks.py: unknown argument %r (--only a,b,c; --workers 1 or 2)" % a)
            return 2
    breaks = list(BREAKS)
    if only is not None:
        unknown = [n for n in only if n not in {b[0] for b in BREAKS}]
        if unknown:
            print("breaks.py: no break named %s" % ", ".join(unknown))
            return 2
        breaks = [b for b in BREAKS if b[0] in only]

    def say(line):
        said.append(line)
        print(line)
        sys.stdout.flush()

    scratch = tempfile.mkdtemp(prefix="gx_breaks_")
    copy = os.path.join(scratch, "tree")
    try:
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("build", ".git", "__pycache__", "*.pyc"))
        rc, out, seen, failed, errored, ran = run_tests(copy)
        last = out.rstrip("\n").split("\n")[-1]
        if rc != 0 or failed or errored or not seen or not last.startswith("OK"):
            say("baseline: FAILED on the unchanged copy (exit %d; %s; failing: %s; erroring: %s); no break was run, and no kept "
                "file was written" % (rc, ran, ", ".join(failed) or "none named", ", ".join(errored) or "none named"))
            say("breaks: 0 of %d caught (no baseline)" % len(breaks))
            return 1
        keep_files = only is None
        if keep_files:
            os.makedirs(OUT, exist_ok=True)
            # a kept file of a break that is no longer in the list is taken away, so that none stays to be read as this
            # run's (WX3, 2026-12-10)
            keep = set(n + ".txt" for n, _, _, _ in BREAKS) | {"baseline.txt", "result.txt"}
            for old_file in sorted(os.listdir(OUT)):
                if old_file.endswith(".txt") and old_file not in keep:
                    os.remove(os.path.join(OUT, old_file))
            with io.open(os.path.join(OUT, "baseline.txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write("the unchanged copy\ntests exit %d; %s; %s\n\n%s" % (rc, ran, last, out))
        say("baseline: %d tests, every one passed on the unchanged copy (%s; %s)" % (len(seen), ran, last))
        copies = [copy] + [os.path.join(scratch, "tree%d" % i) for i in range(2, workers + 1)]
        for c in copies[1:]:
            shutil.copytree(copy, c)
        todo, results, lock = list(breaks), {}, threading.Lock()

        def worker(tree):
            while True:
                with lock:
                    if not todo:
                        return
                    name, rel, old, new = todo.pop(0)
                path = os.path.join(tree, rel)
                with io.open(path, encoding="utf-8") as f:
                    text = f.read()
                if text.count(old) != 1:
                    results[name] = (None, None, None, text.count(old))
                    continue
                why = compiles(rel, text.replace(old, new))
                if why is not None:
                    results[name] = ("no compile", None, None, why)
                    continue
                try:
                    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                        f.write(text.replace(old, new))
                    rc, out, ran_ids, failed, errored, ran = run_tests(tree)
                finally:
                    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                        f.write(text)
                    for d, dirs, names in os.walk(tree):
                        if "__pycache__" in dirs:
                            shutil.rmtree(os.path.join(d, "__pycache__"))
                            dirs.remove("__pycache__")
                # GX10, D.2: a catch is a FAIL of a test of the baseline by an AssertionError raised in the tests' own
                # files; a FAIL raised in the code under test, and a FAIL of a test not in the baseline, are no catch
                by_code = not_own(out)
                hit = [b for b in failed if b in seen and b not in by_code]
                coded = [b for b in failed if b in seen and b in by_code]
                new_fail = [b for b in failed if b not in seen]
                err = [b for b in errored if b in seen]
                # GX9, B: a test of the baseline that did not run under the break (vanished) is no catch either
                gone = sorted(seen - set(ran_ids))
                head = ("break: %s\nfile: %s\nreplaced: %r\nwith:     %r\ntests exit %d; %s; caught by (FAIL): %s; errored (not a "
                        "catch): %s; vanished (not a catch): %s; failed in the code under test (not a catch): %s; failed, not "
                        "in the baseline (not a catch): %s\n\n" % (
                            name, rel, old, new, rc, ran, "; ".join(hit) or "NOTHING", "; ".join(err) or "none",
                            "; ".join(gone) or "none", "; ".join(coded) or "none", "; ".join(new_fail) or "none"))
                results[name] = (hit, (err, coded, new_fail), gone, head + out)
        threads = [threading.Thread(target=worker, args=(t,)) for t in copies]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        caught, only_error, unbuilt, missed = 0, 0, 0, 0
        for name, rel, old, new in breaks:
            hit, err, gone, text = results[name]
            if hit is None:
                missed += 1
                say("%-36s NOT CAUGHT: the text to break is in %s %d times" % (name, rel, text))
                continue
            if hit == "no compile":
                unbuilt += 1
                say("%-36s NOT RUN: the broken %s does not compile (%s)" % (name, rel, text))
                continue
            err, coded, new_fail = err
            if keep_files:
                with io.open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
            # three ways (GX8, F; GX9, B): caught by a test's own assertion; only by an error or a test that vanished
            # (neither is a catch); missed. Said per break and counted apart in the last line
            if hit:
                caught += 1
                verdict = "caught by a failure: " + short(hit)
            elif err or gone or coded or new_fail:
                only_error += 1
                verdict = "NOT CAUGHT: caught only by an error, a vanished test or a failure not a test's own"
            else:
                missed += 1
                verdict = "NOT CAUGHT"
            say("%-36s %s%s%s%s%s" % (name, verdict, ("; errored, not a catch: " + short(err)) if err else "",
                                      ("; vanished, not a catch: " + short(gone)) if gone else "",
                                      ("; failed in the code under test, not a catch: " + short(coded)) if coded else "",
                                      ("; failed, not in the baseline, not a catch: " + short(new_fail)) if new_fail else ""))
        say("breaks: %d of %d caught by a test's own assertion; %d only by an error, a vanished test or a failure not a "
            "test's own; %d do not compile; %d missed%s" % (
                caught, len(breaks), only_error, unbuilt, missed,
                "" if only is None else " (the breaks named with --only; no kept file written)"))
        if keep_files:
            with io.open(os.path.join(OUT, "result.txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(said) + "\n")
        return 0 if caught == len(breaks) else 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
