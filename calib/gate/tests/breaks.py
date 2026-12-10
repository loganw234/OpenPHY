"""Break gate X on purpose, one way at a time, and show which of its own tests catches each break.

    python -I env/run -- python3 -I calib/gate/tests/breaks.py

It copies the tree (not build/, .git, __pycache__) to a scratch directory and works only there; the tree itself is
never changed, so a harness that dies leaves no broken gate behind. First it runs the gate's tests on the unchanged
copy, and stops with a named failure unless every test passes there. Then, for each break: the text to change must
be in its file exactly once (a break whose text is not found is counted as NOT CAUGHT, and the run fails); the
tests are run on the broken copy; the break is caught only when a test that passed on the unchanged copy fails, and
the harness names those tests. The copy is put back after each break. What the tests printed on each break is kept
in controls/breaks/<name>.txt, the baseline in controls/breaks/baseline.txt, and what the harness printed in
controls/breaks/result.txt. No kept file is written unless the baseline passed: a failed baseline leaves every kept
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
    ("main_unwrapped", C, "    try:\n        return run(argv)\n    except SystemExit:\n        raise\n    except BaseException as exc:",
     "    try:\n        return run(argv)\n    except SystemExit:\n        raise\n    except ArithmeticError as exc:"),
    ("skipped_resistance", C, "    good = within(rr, hr, rl)", "    good = True"),
    ("skipped_doubled_control", C, "        good = moved and fails", "        good = True"),
    ("reader_takes_dot_cards", S, '            if screen(path, n, raw) != "card":\n                continue',
     '            if screen(path, n, raw) != "card" or (raw.startswith(".") and not raw.lower().startswith((".subckt", ".ends"))):\n'
     '                continue          # the break: unknown dot-cards passed over as if they were comments'),
    ("passed_file_not_held", C, "        if k not in found:\n            bad += 1", "        if False:\n            bad += 1"),
    # WX's five that no test caught (finding 8), and the control's 'and' made 'or' (finding 1)
    ("misread_control_dropped", C, "            if bad_ok:\n                gate_fail += 1", "            if False:\n                gate_fail += 1"),
    ("expected_pairs_not_held", C, '        if ep["must_be_run"]:', "        if False:"),
    ("offers_twice_allowed", C, '        if k in seen:\n            raise strict.Refused("%s names %s on %s twice" % (path, k[0], k[1]))\n        seen.add(k)\n        offers[k]',
     "        seen.add(k)\n        offers[k]"),
    ("per_area_is_the_large_square_alone", C, "    return (c1 * s2 - c2 * s1) / (s1 * s1 * s2 - s2 * s2 * s1) * 1e18", "    return c1 / (s1 * s1) * 1e18"),
    ("wire_total_counts_ground_only", C, "    hits = [v for k, v in cs.items() if a in k and k[0] != k[1]]",
     '    hits = [v for k, v in cs.items() if k == tuple(sorted((a, "0")))]'),
    ("doubled_and_made_or", C, "        good = moved and fails", "        good = moved or fails"),
    # WX's that were caught, kept so that they stay caught
    ("version_not_held", C, '        elif rec["version"] != found[k]["version"]:', "        elif False:"),
    ("no_record_not_held", C, "        if k not in have:\n            bad += 1", "        if False:\n            bad += 1"),
    ("guard_sees_nothing", C, "    changed = sorted(k for k in set(guard) | set(after) if guard.get(k) != after.get(k))", "    changed = []"),
    ("case_not_folded", S, "        a, b = t[1].lower(), t[2].lower()", "        a, b = t[1], t[2]"),
    ("protect_off", C, "    if libc.prctl(4, 0, 0, 0, 0) != 0:", "    if libc.prctl(4, 1, 0, 0, 0) != 0:"),
    # GX4's mends, each broken back
    ("factor_fixed_at_two", C, '    factors = draw_factors(rng, d["kinds"], lo, hi, d["apart_hundredths"])',
     '    factors = dict.fromkeys(d["kinds"], 2.0)'),
    ("sizes_fixed", C, "            sizes[kit][name] = float(rng.randint(a, b))",
     '            sizes[kit][name] = float(auth["kits"][kit]["structures"][name].get("side_um") or auth["kits"][kit]["structures"][name]["length_um"])'),
    ("references_not_drawn", C, '    return {"r_ohm": ka["wire_r"]["inputs_as_read"]["rpsq_ohm"] * st["wire_r"]["length_um"] / w,',
     '    return {"r_ohm": ka["wire_r"]["hand_ohm"],'),
    ("control_wires_unheld", C, "                good = within(ratio, want, dl)", "                good = True"),
    ("control_coupling_unheld", C, "            good = within(ratio, fs, dl)", "            good = True"),
    ("resistance_may_follow", C, '        good = within(f2["r"] / rr, 1.0, dl)', "        good = True"),
    ("any_file_taken", C, "        if foreign:\n", "        if False:\n"),
    ("pinned_hash_not_rechecked", C, "            elif sha256(src) != want:", "            elif False:"),
    ("unclaimed_refusal_fails", C, '            say(mark(False), "extract", "%s, %s%s: refused: %s"', '            say("FAIL", "extract", "%s, %s%s: refused: %s"'),
    ("unclaimed_missing_value_fails", C, '        say(mark(False), "extract", "%s%s: %s" % (who, tag, pq(exc, 400)))',
     '        say("FAIL", "extract", "%s%s: %s" % (who, tag, pq(exc, 400)))'),
    ("unclaimed_control_fails", C, "        say(mark(good), \"extract\", \"%s control%s: plate per area",
     "        say(\"PASS\" if good else \"FAIL\", \"extract\", \"%s control%s: plate per area"),
    ("ring_table_read_late", C, "    fit, net_sha = ring\n", '    fit, net_sha = measured_fit(auth), sha256(os.path.join(ROOT, ra["netlist"]["path"]))\n'),
    ("ring_table_not_guarded", C, '    guarded_files = ["third_party/MANIFEST.json", auth["ring"]["netlist"]["path"], auth["ring"]["measurements"]["path"]]',
     "    guarded_files = []"),
    ("pycache_not_guarded", C, "        for d, dirs, names in os.walk(os.path.join(ROOT, top)):\n",
     '        for d, dirs, names in os.walk(os.path.join(ROOT, top)):\n            dirs[:] = [x for x in dirs if x != "__pycache__"]\n'),
    ("output_file_allowed", C, "    as_files = output_files()", "    as_files = []"),
    ("name_with_a_newline", C, '    if not NAME.fullmatch(x) or ".." in x:', '    if not re.match(NAME.pattern + "$", x) or ".." in x:'),
    ("magic_continuation_taken", "calib/gate/doubling.py", '            if body.rstrip().endswith("\\\\"):', "            if False:"),
    # GX5's round (WX2's findings 3 and 4): a factor for each kind, each structure held to its own kinds
    ("one_factor_for_every_kind", C, '    factors = draw_factors(rng, d["kinds"], lo, hi, d["apart_hundredths"])',
     '    factors = dict.fromkeys(d["kinds"], rng.randint(lo, hi) / 100.0)'),
    ("factors_not_apart", C, "    vals = [lo + o + i * apart for i, o in enumerate(offs)]", "    vals = [rng.randint(lo, hi) for o in offs]"),
    ("factors_not_shuffled", C, "    rng.shuffle(vals)\n", "    vals.sort()\n"),
    ("copy_one_kind_for_all", "calib/gate/doubling.py", "                    toks[i] = _fmt(fk[KIND_OF[words[0]]] * float(t))",
     '                    toks[i] = _fmt(fk["area"] * float(t))'),
    ("plate_held_to_sidewall", C, '        fo = factors["overlap"]', '        fo = factors["sidewall"]'),
    ("coupling_held_to_overlap", C, '        fs = factors["sidewall"]', '        fs = factors["overlap"]'),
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
    ("harness_keeps_failed_baseline", "calib/gate/tests/breaks.py",
     '        if rc != 0 or bad or not seen or not last.startswith("OK"):\n            say("baseline: FAILED',
     '        io.open(os.path.join(OUT, "baseline.txt"), "w", encoding="utf-8").write(out)\n'
     '        if rc != 0 or bad or not seen or not last.startswith("OK"):\n            say("baseline: FAILED'),
]

TEST = [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "calib/gate/tests", "-t", ".", "-v"]
ID = re.compile(r"^(test\w*) \(([\w.]+)\)")
BAD = re.compile(r"^(FAIL|ERROR): (test\w*) \(([\w.]+)\)")


def escaped(text):
    """Every line with what is not printable written as an escape (a break can let such text through)."""
    return "\n".join("".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in l)
                     for l in text.replace("\r\n", "\n").split("\n"))


def run_tests(copy):
    p = subprocess.run(TEST, cwd=copy, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1800)
    out = escaped(p.stdout.decode("utf-8", "replace"))
    seen = {m.group(2) for m in map(ID.match, out.split("\n")) if m}
    bad = sorted({m.group(3) for m in map(BAD.match, out.split("\n")) if m})
    ran = [l for l in out.split("\n") if l.startswith("Ran ")]
    return p.returncode, out, seen, bad, (ran[-1] if ran else "Ran nothing")


def main():
    said = []

    def say(line):
        said.append(line)
        print(line)
        sys.stdout.flush()

    scratch = tempfile.mkdtemp(prefix="gx_breaks_")
    copy = os.path.join(scratch, "tree")
    try:
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("build", ".git", "__pycache__", "*.pyc"))
        rc, out, seen, bad, ran = run_tests(copy)
        last = out.rstrip("\n").split("\n")[-1]
        if rc != 0 or bad or not seen or not last.startswith("OK"):
            say("baseline: FAILED on the unchanged copy (exit %d; %s; failing: %s); no break was run, and no kept file "
                "was written" % (rc, ran, ", ".join(bad) or "none named"))
            say("breaks: 0 of %d caught (no baseline)" % len(BREAKS))
            return 1
        os.makedirs(OUT, exist_ok=True)
        with io.open(os.path.join(OUT, "baseline.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("the unchanged copy\ntests exit %d; %s; %s\n\n%s" % (rc, ran, last, out))
        say("baseline: %d tests, every one passed on the unchanged copy (%s; %s)" % (len(seen), ran, last))
        caught = 0
        for name, rel, old, new in BREAKS:
            path = os.path.join(copy, rel)
            with io.open(path, encoding="utf-8") as f:
                text = f.read()
            if text.count(old) != 1:
                say("%-36s NOT CAUGHT: the text to break is in %s %d times" % (name, rel, text.count(old)))
                continue
            try:
                with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text.replace(old, new))
                rc, out, _, bad, ran = run_tests(copy)
            finally:
                with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
                for d, dirs, names in os.walk(copy):
                    if "__pycache__" in dirs:
                        shutil.rmtree(os.path.join(d, "__pycache__"))
                        dirs.remove("__pycache__")
            hit = [b for b in bad if b in seen]
            head = "break: %s\nfile: %s\nreplaced: %r\nwith:     %r\ntests exit %d; %s; caught by: %s\n\n" % (
                name, rel, old, new, rc, ran, "; ".join(hit) or "NOTHING")
            with io.open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write(head + out)
            if hit:
                caught += 1
            say("%-36s %s" % (name, ("caught by " + ", ".join(h.rsplit(".", 2)[-2] + "." + h.rsplit(".", 1)[-1] for h in hit)) if hit else "NOT CAUGHT"))
        say("breaks: %d of %d caught" % (caught, len(BREAKS)))
        with io.open(os.path.join(OUT, "result.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(said) + "\n")
        return 0 if caught == len(BREAKS) else 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
