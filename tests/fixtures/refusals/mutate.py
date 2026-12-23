"""The removal harness: list every refusal in the files of FILES (nine: spec/profile.py, spec/extractors.py,
gates/run, sim/spice.py, env/run, spec/budget.py, spec/pad.py, since TR8 env/inside.py and, since OC10, gates/parts),
and remove each one in turn.

    python -I -B tests/fixtures/refusals/mutate.py list       # the list, with counts, the cross-check (printed, never refused: README 25), and what is refused
    python -I -B tests/fixtures/refusals/mutate.py run  --tests existing|all|new [--workers 3] [--only SUBSTRING or ID]
                       [--ids ID,ID,...] [--file spec/budget.py] [--names T,T,... | --names-for FILE] [--out FILE]
                       [--prior FILE] [--survivors-of FILE] [--weaken W1-...,W2-...] [--timeout SECONDS] [--with-gates-run]

Run it from the root of the tree. On aibox: OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tests/fixtures/refusals/mutate.py run ...
(env/run does not send build/, so give --out a path that env/run brings back, under build/, and read files such as --prior from the tree.)
--only S         the removals whose id is S or whose name holds S
--ids A,B,...    the removals with exactly these ids (an id that is no removal's is refused)
--file F         only the removals in the file F
--names T,T,...  run only these tests (test ids, as module.Class.test_name), on the unbroken tree and on each removal:
                 a part run, to show what given tests catch in seconds where the whole modules take minutes a removal;
                 its record says so on its second line, and a removal no test named catches is SURVIVED in it only
--names-for FILE a JSON object {removal's name: {"sha256": its signature, "tests": [test, ...]}}: each removal is
                 run on its own tests only, the unbroken tree on all of them; a part run, as --names. Without --ids,
                 --only or --file the map's removals are the ones run; every removal chosen must have its entry. A
                 map that cannot be read, a duplicate key, a name of no removal, a signature that is not the
                 removal's (a map made for another list or text), a test that is no test of tests/: refused by name,
                 exit 2, before anything runs (names_for_map). Not with --names. The map is not in the tree hash; its
                 own sha256 is on the record's second line.
--prior FILE     an earlier --out file of this same tree: a removal it shows SURVIVED runs the new tests first
--survivors-of FILE  only the removals FILE shows SURVIVED; FILE must be of this same tree
--weaken ...     spoil the new tests in the copy (see WEAK) to show that the removal run notices tests that test nothing
--with-gates-run a run that would start gates/run's tests (minutes each) is refused without it

What is listed. A refusal is found by reading the syntax tree, not by text search:
  fail(...)           a call of the name fail                (gates/run)
  raise ...           any raise                              (every file)
  errors.append(...)  the loader's list of what is wrong     (spec/profile.py)
  return N, N > 0     an exit code that refuses, and return UNREACHED, in a function whose result is the exit code
                      (EXIT_CODE_FUNCTIONS: gates/run's main; env/run's main, on_host and docker; spec/budget.py's
                      main, whose --check returns 1; since TR8 env/inside.py's main, whose check returns 1 when
                      the image is not as pinned); a `return N` in any other function is not taken (README
                      item 21 lists those returns, each with its reason)
and then the ones that are not a call, a raise or an exit code, written out by hand in MANUAL below: a condition of
a verdict, a branch that withholds an ok, a check that must come before what it guards, a figure. Beside MANUAL,
NOT_LISTED says, for each place a reader may take for a refusal and that is not listed, why it is not one.
NOT_REFUSALS names the removals the lister makes that cannot be caught (a refusal that cannot be reached), each with
its reason: `list` prints them and their count, and a run prints them and leaves them out of what it chose, so its
last line can read "N of N".

Removing a refusal: the statement is replaced by `pass` (an exit code by `return 0`; and, when the next statement is
`bad += 1`, that goes too, so the check's own count does not remember what was removed). A hand-written removal
replaces one text that occurs exactly once. Two removals whose texts are the same (by hand or automatic), or a
removal that changes nothing, are refused by `list` and by `run`, both named: a run would count one thing twice.

What a run does. The unbroken tree is run first, twice, the same way every removal is (below), on the tests of every
file that has a removal in the run and on tests/test_refusals_harness.py; every test must pass both times, the two
runs must name the same tests (a name that changes between runs, such as a temporary path in a subtest's name,
would read as a catch under every removal), and the names of the tests that passed are kept; the tests LIMITED names
for a removal of the run are run there in every mode, and they and the tests CENTRAL names that the run runs must
be among those that passed, or the run stops. Then each worker makes one copy of the tree (leaving out
.git, .ledger, build, compiled files, *.raw, *.log), and for each removal it takes, writes the removal into its copy,
runs the tests of the removal's file there (TEST_FILES and NEW_FILES: only those modules, never the whole of tests/;
a removal in LIMITED: only the tests named there, and its line says so) and puts the file back: the copy is reused
from one removal to the next. The tests run to the end (no -f), by `python -I -B`, so no compiled file is written in
the copy: every test that fails or errors is recorded by its name (each test's
result is written by the runner to a file of its own, so nothing a test prints can pass for a result) and written
to --out. The word for a removal is:
  CAUGHT    at least one test that passed on the unbroken tree failed or errored; and, if the removal is in CENTRAL,
            each test CENTRAL names for it is among them (a CENTRAL test of a module this run does not run is not
            asked for, and the removal's line names it as "CENTRAL not in this run")
  MISSED    tests failed, but not the one CENTRAL names for this removal
  UNLOADED  no test that passed on the unbroken tree failed, and a test module could not be loaded
  UNNAMED   the run failed (an exit code that is not 0, or an error that names no test method) and no test that
            passed on the unbroken tree failed
  SURVIVED  no test that passed on the unbroken tree fails with the refusal gone (a test that passed there and
            skips under the removal is not a catch; a test that skips on the unbroken tree is not among those kept)
  TIMEOUT   the run did not end in --timeout seconds (a test that kills the runner ends the run early: its exit
            code is not 0 and the tests after it are not run, so it is UNNAMED unless a test failed before it)
  DIED      the worker running it raised an exception (it is named); that worker stops
  NOT RUN   it was chosen and no worker was left to run it
  NOT APPLIED  a hand-written removal whose text is not found exactly once
Every removal chosen for a run is in the total, whatever its word, and the last line's total is checked against
the number chosen. --out begins with the date (in UTC, and it says so), the machine (in a container of the pinned
image, it says so and names the image env/kits.json pins), the tree's hash (TREE_FILES: the files removed from,
the tests run, this file) and the unbroken run's lines, and ends with the line "N of M caught". The exit code is 0
only when every removal chosen was CAUGHT; 2 when the run was refused before anything ran; 4 when the unbroken
tree does not pass; 1 otherwise.
"""
import ast
import datetime
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.getcwd()          # run from the root of the tree (env/run does)
FILES = ["spec/profile.py", "spec/extractors.py", "gates/run", "sim/spice.py", "env/run", "spec/budget.py", "spec/pad.py",
         "env/inside.py"] + ["gates/parts"]        # (OC10) the start of a whole run in parts, the ninth
PREFIX = {"spec/profile.py": "P", "spec/extractors.py": "X", "gates/run": "R", "sim/spice.py": "S", "env/run": "E",
          "spec/budget.py": "B", "spec/pad.py": "N", "env/inside.py": "I", "gates/parts": "G"}
EXIT_CODE_FILES = ("gates/run", "env/run", "spec/budget.py", "env/inside.py", "gates/parts")      # a return of a number above zero, or of UNREACHED, is how these refuse
# ... but only in a function whose result is the exit code (TR5: WTR4's finding 3; gates/run's remove_quietly returns
# 1 as a count of what it removed, which nothing reads, and three such removals were listed and could not be caught).
# gates/run: sys.exit(main(...)); env/run: sys.exit(main(...)), and main returns what on_host and docker return;
# (TR7: WTR6's finding 5) spec/budget.py: sys.exit(main(sys.argv[1:])), its --check returning 1 when the file is
# missing or differs.
# (TR8) env/inside.py: sys.exit(main(sys.argv[1:])), its check returning 1 when the image is not as pinned.
# (OC10) gates/parts: sys.exit(main(sys.argv[1:])), its main returning 2 for its use and for a refusal (Refused); its
# own look at its start, a sys.exit(2), is held by hand below.
EXIT_CODE_FUNCTIONS = {"gates/run": ("main",), "env/run": ("main", "on_host", "docker"), "spec/budget.py": ("main",),
                       "gates/parts": ("main",),
                       "env/inside.py": ("main",)}
SKIP = shutil.ignore_patterns(".git", ".ledger", "build", "__pycache__", "*.pyc", "*.raw", "*.log", ".env-run-argv.json")

# (name, file, old text, new text): each `old` must occur exactly once in the file.
MANUAL = [
    # the two exit-code conditions of a verdict
    ("run_one: 'not passed' needs a non-zero exit code", "gates/run",
     'if proc.returncode != 0 and last == v["not_passed"]:', 'if last == v["not_passed"]:'),
    ("run_one: 'passed' needs a zero exit code", "gates/run",
     'if proc.returncode == 0 and last == v["passed"]:', 'if last == v["passed"]:'),
    ("run_one: 'not passed' needs the not-passed last line", "gates/run",
     'if proc.returncode != 0 and last == v["not_passed"]:', 'if proc.returncode != 0:'),
    ("run_one: 'passed' needs the passed last line", "gates/run",
     'if proc.returncode == 0 and last == v["passed"]:', 'if proc.returncode == 0:'),
    ("run_one: anything else is no verdict", "gates/run",
     '    return None, text\n\n\nLINE_END_DROPPED', '    return "not passed", text\n\n\nLINE_END_DROPPED'),
    # (TR3: this and the nine marked "(TR3: text mended)" below did not apply on this tree, since the --jobs change
    # moved the controls into control_set and print into write; they are written again for the code as it is.)
    ("run_one: no gate is run when the environment is not as pinned", "gates/run",
     'if not environment_as_pinned():\n            return None, ""', 'if False:\n            return None, ""'),
    ("environment: the check's exit code is read", "gates/run",
     'proc.returncode == 0 and last_line_shown(text) == "ENVIRONMENT: as pinned"',
     'last_line_shown(text) == "ENVIRONMENT: as pinned"'),
    ("environment: the check's last line is read", "gates/run",
     'and last_line_shown(text) == "ENVIRONMENT: as pinned"', 'and True'),
    # (TR3: was `bool(lines)` dropped, which made an empty answer an IndexError, not "as pinned")
    # (TR7) gone: "environment: an empty answer is not 'as pinned'". ask_environment no longer has a separate test for no
    # lines (bool(lines)); its verdict is last_line_shown(text) == 'ENVIRONMENT: as pinned', and last_line_shown returns
    # '' for an answer with no line that is not blank. Now: the last-line comparison at L1012 (REQUOTED 'environment: the
    # check's last line is read'), with last_line_shown's `return lines[-1] if lines else ''` (L1376). Held by
    # R.test_an_environment_check_that_says_nothing_and_exits_zero_is_not_as_pinned.
    # the exit codes of the command
    ("main: a part run prints no pass", "gates/run", 'say_last("part run (the tests were not run): no pass given (%d notes)" % len(NOTES))', 'say_last("all checks passed (%d notes)" % len(NOTES))'),
    ("main: --no-tests is a part run even when nothing failed", "gates/run", 'if "--no-tests" in argv:\n        say_last("part run', 'if False:\n        say_last("part run'),
    ("main: the tests are run unless --no-tests", "gates/run", 'if "--no-tests" not in argv:\n        run_tests()', 'if True:\n        pass'),
    # (TR3: was run_gates(None), a TypeError; now the gates are run on the registry as read, unchecked)
    ("main: gates are not run when the registry could not be read", "gates/run",
     'if reg is not None:\n        guard("gates", run_gates, reg,', 'if True:\n        guard("gates", run_gates, reg if reg is not None else reg0,'),
    ("main: the gates' own tests are not run when the registry could not be read", "gates/run",
     'if reg is not None and ("--no-tests" not in argv or "--gate-tests" in argv):\n        guard("the gates\' own tests", run_gate_tests, reg)',
     'if ("--no-tests" not in argv or "--gate-tests" in argv):\n        guard("the gates\' own tests", run_gate_tests, reg if reg is not None else reg0)'),
    # which runs run the gates' own tests (the verifier's "line 724"): a whole run does, --no-tests alone does not,
    # --no-tests --gate-tests does
    ("main: a whole run runs the gates' own tests", "gates/run",
     '("--no-tests" not in argv or "--gate-tests" in argv)', '"--gate-tests" in argv'),
    ("main: --no-tests alone does not run the gates' own tests", "gates/run",
     '("--no-tests" not in argv or "--gate-tests" in argv)', '(True)'),
    ("main: --no-tests --gate-tests runs the gates' own tests", "gates/run",
     '("--no-tests" not in argv or "--gate-tests" in argv)', '("--no-tests" not in argv)'),
    # an ok withheld when something failed
    ("line endings: no ok when a file failed", "gates/run", 'if not bad:\n        ok("line endings', 'if True:\n        ok("line endings'),
    ("as fetched: no ok when a file failed", "gates/run", 'if directories and not bad:', 'if directories:'),
    ("rates: no ok when a rate failed", "gates/run", 'if not bad:\n        ok("spec/rates.json', 'if True:\n        ok("spec/rates.json'),
    ("standings: no ok when a standing failed", "gates/run", 'if not bad:\n        ok("standings', 'if True:\n        ok("standings'),
    ("interface: no ok when a figure disagrees", "gates/run", 'if not bad:\n        ok("docs/interface.md and', 'if True:\n        ok("docs/interface.md and'),
    ("registry: no ok when the registry failed", "gates/run", 'if not bad:\n        ok("registry:', 'if True:\n        ok("registry:'),
    ("targets: ok only when budget.py --check is clean", "gates/run", 'if code:\n        fail("spec/targets.json', 'if False:\n        fail("spec/targets.json'),
    ("tests: ok only when unittest exits zero", "gates/run",
     'if proc.returncode == 0 and n and counts', 'if n and counts'),
    ("tests: ok only when a test ran", "gates/run",
     'if proc.returncode == 0 and n and counts is not None and not others and skipped < n:',
     'if proc.returncode == 0 and n is not None and counts is not None and not others and (n == 0 or skipped < n):'),
    ("tests: ok only when unittest said OK after its count", "gates/run",
     'counts = summary_counts(said) if said is not None else None',
     'counts = summary_counts(said) if said is not None else {}'),
    ("tests: only 'OK' after the count is unittest saying OK", "gates/run",
     'said = [l for l in lines[at + 1:] if l == "OK" or l.startswith("OK (")]', 'said = [l for l in lines[at + 1:]]'),
    # a control that failed is not also reported as having done as it must
    # (TR3: text mended, the three below)
    ("controls: no verdict also reports as it must", "gates/run",
     'so the control shows nothing"\n                 % (p["id"], c["name"]))\n            continue', 'so the control shows nothing"\n                 % (p["id"], c["name"]))'),
    ("controls: the wrong verdict also reports as it must", "gates/run",
     '"gate %s, control \'%s\': it must %s and it did not" % (p["id"], c["name"], c["must"]))\n            continue', '"gate %s, control \'%s\': it must %s and it did not" % (p["id"], c["name"], c["must"]))'),
    ("controls: no kept run is also compared", "gates/run",
     '(%s)" % (p["id"], c["name"], kept))\n            continue', '(%s)" % (p["id"], c["name"], kept))'),
    ("controls: a kept run is read only when the control did as it must", "gates/run", 'if verdict != want:', 'if False:'),
    # (TR3: was the kept run swapped for an empty file, which made every must-pass control fail: a refusal added,
    # not one removed. Now a must-pass control's output is not compared with its kept run.)
    ("controls: a must-pass control is held to its kept run", "gates/run", 'if old != new:', 'if old != new and c["must"] != "pass":'),
    # (TR3: was the fail replaced by pass, the same text as the automatic removal of that fail. Now the branch goes,
    # so a gate with no verdict falls through to "does not pass".)
    ("run_gates: a gate with no verdict is not 'does not pass'", "gates/run", 'elif verdict is None:\n            fail("gate %s reached no verdict (it stopped or crashed)" % p["id"])\n        else:', 'elif False:\n            fail("gate %s reached no verdict (it stopped or crashed)" % p["id"])\n        else:'),
    ("run_gates: a gate that does not pass is not 'passes'", "gates/run", 'if verdict == "passed":\n            ok("gate %s passes" % p["id"])', 'if verdict != "x":\n            ok("gate %s passes" % p["id"])'),
    ("run_gates: a gate whose work is not there is not run", "gates/run", 'if not os.path.isfile(os.path.join(ROOT, p["work"])):\n            note(', 'if False:\n            note('),
    # guards and listings
    # (TR3: both were the except clause made to catch nothing, so the run crashed: a crash, not a run that goes on.
    # Now a Named failure is reported as a missing entry, without the words that name it, and a missing entry is
    # reported without saying which. That the guard turns an exception into a failure at all has no removal that
    # leaves a run going on; the tests that the command does not crash hold it, by "Traceback" being absent.)
    ("guard: a Named failure is a failure by its own words", "gates/run",
     'except Named as exc:\n        fail("%s: %s" % (what, exc))\n    except (KeyError,', 'except (Named, KeyError,'),
    ("guard: a missing entry is a failure that names the entry", "gates/run",
     'fail("%s could not be checked: an entry is missing or has the wrong shape (%s: %s)" % (what, type(exc).__name__, exc))',
     'fail("%s could not be checked" % what)'),
    ("check_line_endings: a NUL byte means binary", "gates/run", 'if b"\\0" in data[:8192]:\n            continue', 'pass'),
    ("check_line_endings: a binary type is left alone", "gates/run", 'if rel.lower().endswith(BINARY) or any(rel.startswith(d) for d in as_fetched):', 'if any(rel.startswith(d) for d in as_fetched):'),
    ("check_line_endings: a fetched directory is left alone", "gates/run", 'if rel.lower().endswith(BINARY) or any(rel.startswith(d) for d in as_fetched):', 'if rel.lower().endswith(BINARY):'),
    ("as fetched: an unlisted file is not also hashed", "gates/run",
     'bad += 1\n                continue\n            data = read_bytes(', 'bad += 1\n            data = read_bytes('),
    ("rates: a bad divider is not also computed with", "gates/run", 'bad += 1\n            continue\n        if abs(n * r["f_osc_ghz"]', 'bad += 1\n        if abs(n * r["f_osc_ghz"]'),
    ("registry: a parcel with no gate is not also hashed", "gates/run", 'bad += 1\n            continue\n        now = gate_hash(g)', 'bad += 1\n        now = gate_hash(g)'),
    ("loader: a duplicate entry is refused by the object hook", "spec/profile.py", 'object_pairs_hook=_no_duplicates', 'object_pairs_hook=dict'),
    # TR4 (F8): the order put back before finiteness, as it stood before 2026-12-10
    ("Quantity: finiteness is checked before order", "spec/profile.py",
     '            lo, hi = data["range"]\n            self._lo, self._hi = float(lo), float(hi)\n',
     '            lo, hi = data["range"]\n            if not lo <= hi:\n'
     '                raise ProfileError("%s: range runs high to low (%r, %r)" % (where, lo, hi))\n'
     '            self._lo, self._hi = float(lo), float(hi)\n'),
    ("loader: NaN and Infinity are refused by the constant hook", "spec/profile.py", 'parse_constant=_no_constant, ', ''),
    ("loader: the schema is checked before the data", "spec/profile.py", '    _check_schema(schema, defs)\n    errors = []', '    errors = []'),
    # (TR3: six entries were taken out here, each an `if` whose only body is a raise set to False, which does what
    # the automatic removal of that raise does: "the checks the schema cannot state run after it" (the raise of
    # "does not fit the schema"), "a quantity's corner is checked", "a quantity's range is checked low to high",
    # "value() of a range", "extractors: an unknown claim", "extractors: coupling unchecked refuses a ring".)
    ("loader: a file that is not JSON is refused with its path", "spec/profile.py", 'except ValueError as exc:\n        raise ProfileError("%s is not JSON: %s" % (path, exc))', 'except ValueError as exc:\n        raise'),
    ("loader: a quantity of the wrong size ends the walk", "spec/profile.py", 'out.append((where, node))\n            return', 'out.append((where, node))'),
    ("loader: a node of the wrong type is checked no further", "spec/profile.py",
     'errors.append("%s: expected %s, found %s" % (where, t, type(node).__name__))\n            return',
     'errors.append("%s: expected %s, found %s" % (where, t, type(node).__name__))'),
    ("loader: an infinite float stops the schema pass", "spec/profile.py", 'if isinstance(node, float) and not math.isfinite(node):', 'if False:'),
    ("loader: a bool is not a number", "spec/profile.py", ' and not (t in ("number", "integer") and isinstance(node, bool))', ''),
    ("extractors: a claim that is not text", "spec/extractors.py", 'if not isinstance(claim, str) or claim not in CLAIMS:', 'if claim not in CLAIMS:'),
    ("extractors: a record's entry that is not text", "spec/extractors.py", 'if not isinstance(rec[key], str) or not rec[key].strip():', 'if not rec[key].strip():'),
    ("extractors: a record's entry that is blank", "spec/extractors.py", 'if not isinstance(rec[key], str) or not rec[key].strip():', 'if not isinstance(rec[key], str):'),
    ("extractors: coupling unchecked allows the claims that do not need coupling", "spec/extractors.py", 'if rec["result"] == "passed, coupling unchecked" and claim in NEEDS_COUPLING:', 'if rec["result"] == "passed, coupling unchecked":'),
    ("extractors: the record is matched on extractor and kit", "spec/extractors.py", 'if rec["extractor"] == extractor and rec["kit"] == kit:', 'if rec["extractor"] == extractor:'),
    ("extractors: the record is matched on the extractor too", "spec/extractors.py", 'if rec["extractor"] == extractor and rec["kit"] == kit:', 'if rec["kit"] == kit:'),

    # gates/run since b01da60: what is printed is shown, compiled files are cleared, the image path, the process closed
    ("shown: a character that is not printable is written out", "gates/run", 'return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in line)', 'return line'),
    # (TR3: text mended, the five below and "the process is closed to others")
    ("pass_on: a gate's output goes out line by line, each line shown", "gates/run", 'write("".join(shown(l) + "\\n" for l in body.split("\\n")))', 'write(text)'),
    ("fail: the message is shown", "gates/run", 'write("FAIL  " + shown(msg) + "\\n")', 'write("FAIL  " + msg + "\\n")'),
    ("ok: the message is shown", "gates/run", 'write("ok    " + shown(msg) + "\\n")', 'write("ok    " + msg + "\\n")'),
    ("note: the message is shown", "gates/run", 'write("note  " + shown(msg) + "\\n")', 'write("note  " + msg + "\\n")'),
    ("environment: a line of the check is shown", "gates/run", 'write("        " + shown(l) + "\\n")', 'write("        " + l + "\\n")'),
    ("run_one: compiled files are cleared before a gate is run", "gates/run",
     '        cleared()\n    except Named:\n        stop_the_walk()', '        pass\n    except Named:\n        stop_the_walk()'),
    ("clear_bytecode: a __pycache__ is removed", "gates/run", 'if "__pycache__" in dirs:', 'if False:'),
    ("clear_bytecode: a .pyc beside its source is removed", "gates/run",
     'if name.endswith((".pyc", ".pyo")) and not os.path.islink(os.path.join(base, name)):', 'if False:'),
    ("python_child: every Python child the command starts (a gate, a control, the tests, the environment check) is run without writing compiled files", "gates/run",
     '[sys.executable, "-I", "-B", "-X", "pycache_prefix=" + prefix]', '[sys.executable, "-I", "-X", "pycache_prefix=" + prefix]'),
    ("run_one: a gate in the image is run without writing compiled files", "gates/run",
     '["python3", "-I", "-B", "-X", "pycache_prefix=" + PREFIX_IN_IMAGE', '["python3", "-I", "-X", "pycache_prefix=" + PREFIX_IN_IMAGE'),
    ("IN_IMAGE: inside the image the check is run directly", "gates/run", 'IN_IMAGE = os.environ.get("OPENPHY_IN_IMAGE") == "1"', 'IN_IMAGE = False'),
    ("run_one: inside the image the gate is run directly", "gates/run",
     '        if not IN_IMAGE:\n            args = [os.path.join(ROOT, "env", "run"), "--"] + image_python() + command',
     '        if True:\n            args = [os.path.join(ROOT, "env", "run"), "--"] + image_python() + command'),
    ("main: the process is closed to others", "gates/run",
     "    keep_out()\n    try:\n        selected = selected_ids(selection)",
     "    try:\n        selected = selected_ids(selection)"),
    # TR3, 2026-12-10: places the verifier (WTR) found that the list did not hold
    ("registry: a parent listed after its child overlaps", "gates/run",
     'if a.startswith(b) or b.startswith(a):', 'if b.startswith(a):'),
    ("registry: a child listed after its parent overlaps", "gates/run",
     'if a.startswith(b) or b.startswith(a):', 'if a.startswith(b):'),
    ("run_one: the environment is checked before the gate is run, not after", "gates/run",
     '        if not environment_as_pinned():\n            return None, ""\n'
     '        if not IN_IMAGE:\n            args = [os.path.join(ROOT, "env", "run"), "--"] + image_python() + command\n'
     '    proc = python_child(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_lock=True)\n',
     '        if not IN_IMAGE:\n            args = [os.path.join(ROOT, "env", "run"), "--"] + image_python() + command\n'
     '    proc = python_child(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_lock=True)\n'
     '    if parcel.get("in_image") and not environment_as_pinned():\n        return None, ""\n'),
    ("run_gate_tests: inside the image a gate's own tests are run directly", "gates/run",
     '            if not IN_IMAGE:\n                args = [os.path.join(ROOT, "env", "run"), "--"] + image_python() + args',
     '            if True:\n                args = [os.path.join(ROOT, "env", "run"), "--"] + image_python() + args'),
    # TR4, 2026-12-10: the one command's third round (OC3, 4f3df7b); its fail() and raise lines are listed by the
    # syntax tree, and these are the refusals in it that are not a fail() or a raise
    ("--jobs: a number followed by a newline is refused", "gates/run",
     'if not re.match(r"\\A[1-9][0-9]{0,3}\\Z", value):', 'if not re.match(r"\\A[1-9][0-9]{0,3}$", value):'),
    ("--jobs: more than 9999 is refused", "gates/run",
     '(value.startswith("0") or int(value) > 9999) and int(value) > 0', 'value.startswith("0") and int(value) > 0'),
    ("--jobs: a leading zero is refused", "gates/run",
     '(value.startswith("0") or int(value) > 9999) and int(value) > 0', 'int(value) > 9999 and int(value) > 0'),
    ("run_gates: controls are run only for the gates asked for", "gates/run",
     'selected is ALL or (selected is not None and p["id"] in selected)', 'True'),
    ("check_controls: every control's entry is checked in every run", "gates/run",
     '    seen = set()\n    for i, c in enumerate(p.get("controls", [])):', '    seen = set()\n    for i, c in enumerate([]):'),
    # sim/spice.py: the four signs of a simulator that failed
    ("spice: a simulator that exits non-zero failed", "sim/spice.py", 'if p.returncode != 0 or "fatal" in low', 'if "fatal" in low'),
    ("spice: a log with fatal in it failed", "sim/spice.py", 'or "fatal" in low or "simulation interrupted"', 'or "simulation interrupted"'),
    ("spice: a log with 'simulation interrupted' failed", "sim/spice.py", 'or "simulation interrupted" in low or', 'or'),
    ("spice: a log with 'could not find include' failed", "sim/spice.py", ' or "could not find include" in low:', ':'),
    # env/run: the three things a file from the other machine must be
    ("env/run unpack: a member that is not a plain file is refused", "env/run", 'if not member.isfile() or os.path.isabs(member.name) or not', 'if os.path.isabs(member.name) or not'),
    ("env/run unpack: a member with an absolute name is refused", "env/run", 'or os.path.isabs(member.name) or not (target', 'or not (target'),
    ("env/run unpack: a member that lands outside the tree is refused", "env/run", ' or not (target + os.sep).startswith(os.path.normpath(root) + os.sep):', ':'),
    ("env/run: a result with too few lines is not a result", "env/run", 'if len(lines) < 2 or not lines[0].strip().isdigit():', 'if not lines[0].strip().isdigit():'),
    ("env/run: an exit code that is not a number is not a result", "env/run", 'if len(lines) < 2 or not lines[0].strip().isdigit():', 'if len(lines) < 2:'),
    ("env/run: the files sent back are decoded strictly", "env/run", 'base64.b64decode(lines[1].strip(), validate=True)', 'base64.b64decode(lines[1].strip(), validate=False)'),
    ("env/run: a call that is no command exits 2 on the other machine too", "env/run",
     'code = 2 if inner is None else docker(inner, watch=own_input())', 'code = 0 if inner is None else docker(inner, watch=own_input())'),
    # the switch that forbids a container on this machine (added by the lead with the switch, 2026-12-10)
    ("env/run: the switch forbids a container on this machine", "env/run",
     'if os.environ.get("OPENPHY_NO_DOCKER") == "1":', 'if False:'),
    ("env/run: the switch answers with an exit code of its own", "env/run", '        return NOT_HERE\n', '        return 0\n'),
    ("env/run: the container has no network", "env/run", '"--network", "none", ', ''),
    # spec/budget.py and spec/pad.py: the transmit budget and the sampler's line (SB, 2026-12-10). Every raise in the two
    # files is found and removed automatically; these are the figures and conditions that are not a raise.
    # (second round, 2026-12-10, with the lead's correction the same morning: tx_bounded worked out per rate)
    ("spec/budget.py, by hand: the plan's 0.100 stands", "spec/budget.py", '"tx_bounded_ui_pp": 0.100,', '"tx_bounded_ui_pp": 0.110,'),
    ("spec/budget.py, by hand: the duty range is 0.020", "spec/budget.py", '"tx_duty_cycle_ui_pp": 0.020,', '"tx_duty_cycle_ui_pp": 0.040,'),
    ("spec/budget.py, by hand: the adjacent-edge random figure is 0.5 ps", "spec/budget.py", '"value": 0.5,\n        "standing": "assumed",',
     '"value": 0.4,\n        "standing": "assumed",'),
    # removed in round 4: 'spec/budget.py, by hand: the capture is held to 5 sigma'; its check was taken out of spec/budget.py in 8a02ebe. ASSUMED['pulse_capture_sigmas'] (5 sigma) was taken out in SB3; the pulse's random part is now Q of the error ratio times adjacent_ui (test_q_of_1e12_replaces_the_five_sigma asserts its absence).
    ("spec/budget.py, by hand: the spacing is the rate's own", "spec/budget.py",
     'spacing = {g: by_rate[g]["receiver"]["phase_spacing_ui_pp"]', 'spacing = {g: by_rate[5.0]["receiver"]["phase_spacing_ui_pp"]'),
    ("spec/budget.py, by hand: the edge band counts the duty range", "spec/budget.py",
     'band = {g: spacing[g] + duty for g in TX_RATES_GBPS}', 'band = {g: spacing[g] for g in TX_RATES_GBPS}'),
    ("spec/budget.py, by hand: the pulse's random part is in UI at the rate", 'spec/budget.py',
     'return adjacent_ps * g / 1000.0',
     'return adjacent_ps * 5.0 / 1000.0'),
    ('spec/budget.py, by hand: the uncorrelated total leaves its random part', 'spec/budget.py',
     'out["%s\'s uncorrelated total" % proto] = lim["uncorrelated_total_max_ps"] / ui - 2.0 * q * rr',
     'out["%s\'s uncorrelated total" % proto] = lim["uncorrelated_total_max_ps"] / ui'),
    ('spec/budget.py, by hand: the uncorrelated-deterministic limit is among what binds', 'spec/budget.py',
     'out["%s\'s uncorrelated deterministic" % proto] = lim["uncorrelated_deterministic_max_ps"] / ui',
     'pass'),
    ('spec/budget.py, by hand: the smallest pulse leaves its random part', 'spec/budget.py',
     'out["%s\'s pulse-width total" % proto] = lim["pulse_width_total_max_ps"] / (2.0 * ui) - q * a',
     'out["%s\'s pulse-width total" % proto] = lim["pulse_width_total_max_ps"] / (2.0 * ui)'),
    ('spec/budget.py, by hand: the smallest of what is left binds', 'spec/budget.py',
     'binds[g] = min(sorted(leaves[g]), key=lambda k: leaves[g][k])',
     'binds[g] = max(sorted(leaves[g]), key=lambda k: leaves[g][k])'),
    ('spec/budget.py, by hand: the sensitivity uses the figure asked', 'spec/budget.py',
     'leaves_for_uncorrelated(g, q, ps)[binds[g]]',
     'leaves_for_uncorrelated(g, q)[binds[g]]'),
    ("spec/budget.py, by hand: the stage's data-dependent share is what the plan leaves after the band", 'spec/budget.py',
     'stage_dd[g] = plan - band[g]',
     'stage_dd[g] = plan - spacing[g]'),
    ("spec/budget.py, by hand: each case's loss is at its own capacitance", 'spec/budget.py',
     'return pad.pad_loss_ui(g, db, c, l_nh, r_ohm)',
     'return pad.pad_loss_ui(g, db, caps[-1], l_nh, r_ohm)'),
    ("spec/budget.py, by hand: the simulated line takes off the pad's loss", 'spec/budget.py',
     'sim = 1.0 - loss - plan',
     'sim = 1.0 - plan'),
    ("spec/budget.py, by hand: the simulated line takes off the plan's tx_bounded", 'spec/budget.py',
     'sim = 1.0 - loss - plan',
     'sim = 1.0 - loss'),
    ('spec/budget.py, by hand: the uncorrelated-total check counts the random part', 'spec/budget.py',
     'held("uncorrelated_total_max_ps", u[g] + 2.0 * q * rr,',
     'held("uncorrelated_total_max_ps", u[g],'),
    ('spec/budget.py, by hand: the eye with the shift counted is reported at the error ratio', 'spec/budget.py',
     '"eye_at_ber_with_shift_ui": r(1.0 - u[g] - loss - tx_random_at_ber)',
     '"eye_at_ber_with_shift_ui": r(1.0 - u[g] - loss)'),
    ("spec/budget.py, by hand: every rate's limits are checked", "spec/budget.py",
     'for key, e in sorted(PROTOCOL_TX_LIMITS[proto].items()):', 'for key, e in sorted(PROTOCOL_TX_LIMITS[proto].items())[1:]:'),
    ('spec/budget.py, by hand: the pulse-width-total limit is a floor', 'spec/budget.py',
     'if ceiling else ours < line - PULSE_TOLERANCE_UI',
     'if ceiling else ours > line'),
    ('spec/budget.py, by hand: a ceiling limit is a ceiling', 'spec/budget.py',
     'bad = ours > line + PULSE_TOLERANCE_UI if ceiling',
     'bad = ours < line if ceiling'),
    ("spec/budget.py, by hand: the smallest-pulse check counts the pulse's random part", 'spec/budget.py',
     'held("pulse_width_total_max_ps", 1.0 - u[g] - q * adjacent_ui(g),',
     'held("pulse_width_total_max_ps", 1.0 - u[g],'),
    ("spec/budget.py, by hand: the smallest pulse is allowed the float's tolerance", 'spec/budget.py',
     'if ceiling else ours < line - PULSE_TOLERANCE_UI',
     'if ceiling else ours < line'),
    ('spec/budget.py, by hand: the smallest pulse is allowed no more than the tolerance', 'spec/budget.py',
     'if ceiling else ours < line - PULSE_TOLERANCE_UI',
     'if ceiling else ours < line - 10 * PULSE_TOLERANCE_UI'),
    ("spec/budget.py, by hand: 'nothing to spare' only when equal within the tolerance", 'spec/budget.py',
     '"nothing_to_spare": abs(room) <= PULSE_TOLERANCE_UI,',
     '"nothing_to_spare": True,'),
    # removed in round 4: "spec/budget.py, by hand: what the shift's exclusion rests on is the entry's own"; its check was taken out of spec/budget.py in 8a02ebe. SB3 took out the entries' deemphasis_shift_left_out/deemphasis_shift_standing and the words built from them; the shift is now left out for every limit by DD_INFERENCE.
    # removed in round 4: 'spec/budget.py, by hand: a shift read to be left out carries its standing'; its check was taken out of spec/budget.py in 8a02ebe. SB3 took out the check that a deemphasis_shift_standing is given exactly when the shift is read to be left out, along with both keys.
    # removed in round 4: 'spec/budget.py, by hand: the de-emphasis tolerance is the figure read'; its check was taken out of spec/budget.py in 8a02ebe. SB3 replaced the F3 line deemphasis_tolerance_db (READ's 0.5 dB) by Revision 6.0's windows PCIE_DEEMPHASIS_WINDOW_DB; the READ entry stays as history only.
    # removed in round 4: "spec/budget.py, by hand: the words carry the pad's loss measured with no de-emphasis"; its check was taken out of spec/budget.py in 8a02ebe. SB3 took out the zero-de-emphasis losses (zero_db) and the bind_words text they fed (LEAD_1210_SECOND).
    ('spec/budget.py, by hand: the own-link report counts the receiver', 'spec/budget.py',
     'used = loss + plan + stage_u + rx_bounded + random_total',
     'used = loss + plan + stage_u + random_total'),
    ("spec/budget.py, by hand: the own-link report counts the pad's loss", 'spec/budget.py',
     '"transmit_bounded_ui": r(loss + plan + stage_u),',
     '"transmit_bounded_ui": r(plan + stage_u),'),
    ("spec/budget.py, by hand: the metastability line takes the difference of the two Qs", "spec/budget.py",
     'final_input = half_input - (q_meta - q) * ALLOT', 'final_input = half_input - q_meta * ALLOT'),
    ("spec/budget.py, by hand: the metastability line takes the noise scale allotted", "spec/budget.py",
     '(q_meta - q) * ALLOT["sampler_input_noise_mv_rms_max"]', '(q_meta - q) * 20.0'),
    ("spec/budget.py, by hand: --check compares the file", "spec/budget.py", 'if old != new:', 'if False:'),
    ("spec/pad.py, by hand: a1 holds the wire's term", "spec/pad.py",
     'a1 = (l_ps + r * r * capacitance_pf) / (2.0 * r)', 'a1 = (r * r * capacitance_pf) / (2.0 * r)'),
    ("spec/pad.py, by hand: de-emphasis has its second tap", "spec/pad.py",
     'a, c = (1.0 + rr) / 2.0, (1.0 - rr) / 2.0', 'a, c = (1.0 + rr) / 2.0, 0.0'),
    ("spec/pad.py, by hand: the pattern is repeated four times", "spec/pad.py", 'return unit * 4', 'return unit'),
    ("spec/pad.py, by hand: the unit is made odd", "spec/pad.py", 'if len(unit) % 2 == 0:', 'if False:'),
    ("spec/pad.py, by hand: a boundary moves by its own shift", "spec/pad.py",
     't = [(i + shifts[i % 4]) * ui for i in range(n)]', 't = [(i + shifts[0]) * ui for i in range(n)]'),
    ("spec/pad.py, by hand: the transient is summed over earlier repeats", "spec/pad.py",
     'k1 = p2 / ((p1 - p2) * (1.0 - cmath.exp(p1 * period)))', 'k1 = p2 / (p1 - p2)'),
    ("spec/pad.py, by hand: the closed form counts later steps from the last period", "spec/pad.py",
     'tau = [(t[m] - t[k]) if k <= m else (t[m] - t[k] + period) for k in range(n)]', 'tau = [(t[m] - t[k] + period) for k in range(n)]'),
    ("spec/pad.py, by hand: the recursion carries the transient", "spec/pad.py",
     's1 = s1 * cmath.exp(p1 * span) + step[nxt] * j1', 's1 = s1 + step[nxt] * j1'),
    ("spec/pad.py, by hand: the slope zeros split each piece", "spec/pad.py",
     'cuts = [0.0] + _slope_zeros(s1, s2, p1, p2, span, complex_pair) + [span]', 'cuts = [0.0, span]'),
    ("spec/pad.py, by hand: the real poles' slope zero", "spec/pad.py",
     'u = math.log(-b / a) / (p1.real - p2.real)', 'u = -1.0'),
    ("spec/pad.py, by hand: each crossing is bisected to the tolerance", "spec/pad.py", 'while hi - lo > PIECE_TOL_PS:', 'while hi - lo > 1.0:'),
    ("spec/pad.py, by hand: crossings are folded modulo one UI", "spec/pad.py",
     'phase = sorted(x % ui for x in crossings)', 'phase = sorted(x % (2 * ui) for x in crossings)'),
    ("spec/pad.py, by hand: the largest gap goes round the circle", "spec/pad.py", ' + [phase[0] + ui - phase[-1]]', ''),
    # TR5, gates/run at 32801e8 (the one command's fourth round): every place the command declines to run something,
    # declines to count something, or turns something into a failure, that is not a fail(), a raise or main's exit code.
    # Each comment gives the line at 32801e8, the form, and the test expected to catch it ("none found": none was found by
    # reading). T = tests.test_run.TheOneCommand, S = tests.test_run.SomeGatesAndManyAtOnce, R = tests.test_refusals_run.Refusals,
    # K = tests.test_refusals_run.KeepOut.
    # --- Held.replay, fail
    # L99, other. Caught by: S.test_a_run_with_many_jobs_prints_the_same_lines_in_the_same_order_as_a_run_with_one
    # (the --jobs run ends with exit 3 and no "2 FAILED", the serial one with exit 1).
    ("Held.replay: a failure held under --jobs is counted", "gates/run",
     '        FAILS.extend(self.fails)\n', ''),
    # L150, other. Caught by: R.test_a_failure_gives_exit_code_1_and_counts_the_failures (and nearly every test
    # that wants exit code 1).
    ("fail: a failure is counted", "gates/run",
     '(FAILS if h is None else h.fails).append(msg)', 'pass'),

    # --- check_rates
    # L490, condition (figure). Caught by: R.test_a_rate_whose_arithmetic_is_wrong_is_not_followed_by_an_ok_for_the_rates.
    ("rates: a rate is N x f / D to within 1e-9", "gates/run",
     'if abs(n * r["f_osc_ghz"] / r["divider"] - r["line_rate_gbps"]) > 1e-9:',
     'if abs(n * r["f_osc_ghz"] / r["divider"] - r["line_rate_gbps"]) > 1.0:'),
    # L493, condition (figure). Caught by: R.test_an_oscillator_outside_the_band_is_not_also_an_arithmetic_error,
    # T.test_an_oscillator_outside_the_band_is_named.
    ("rates: an oscillator is in the band to within 1e-9", "gates/run",
     'if not lo - 1e-9 <= r["f_osc_ghz"] <= hi + 1e-9:', 'if not lo - 1.0 <= r["f_osc_ghz"] <= hi + 1.0:'),
    # L498, condition. none found: the one test of it (divider 3) also fails the arithmetic, with the same words.
    ("rates: the alternative's divider is one of the dividers", "gates/run",
     'if alt["divider"] not in dividers or abs(', 'if abs('),
    # L498, condition. Caught by: R.test_the_committed_alternative_whose_arithmetic_is_wrong.
    ("rates: the alternative is N x f / D", "gates/run",
     ' or abs(n * alt["f_osc_ghz"] / alt["divider"] - alt["line_rate_gbps"]) > 1e-9:', ':'),
    # L498, condition (figure). Caught by: R.test_the_committed_alternative_whose_arithmetic_is_wrong.
    ("rates: the alternative is N x f / D to within 1e-9", "gates/run",
     'alt["line_rate_gbps"]) > 1e-9:', 'alt["line_rate_gbps"]) > 1.0:'),

    # --- standings_in, check_standings
    # L520, condition. Caught by: R.test_a_standing_outside_the_list_is_not_followed_by_an_ok_for_the_standings,
    # T.test_a_standing_outside_the_list.
    ("standings: a standing in a node is found", "gates/run", 'if "standing" in node:', 'if False:'),
    # L524, condition. Caught by: the same two (the standing tested is inside services[0].figures[0], a list).
    ("standings: the walk goes into lists", "gates/run", 'elif isinstance(node, list):', 'elif False:'),
    # L537, filter. Caught by: the same two.
    ("standings: spec/interface.json's standings are checked", "gates/run",
     'for rel in ("spec/targets.json", "spec/interface.json"):', 'for rel in ("spec/targets.json",):'),
    # L537, filter. none found (spec/targets.json holds 65 standings; no test changes one).
    ("standings: spec/targets.json's standings are checked", "gates/run",
     'for rel in ("spec/targets.json", "spec/interface.json"):', 'for rel in ("spec/interface.json",):'),

    # --- check_interface
    # L564, condition. Caught by: R.test_the_first_bit_on_the_line_that_is_true_and_not_a_number.
    ("interface: a bool is not the first bit's number", "gates/run",
     'if isinstance(first, bool) or not isinstance(first, int):', 'if not isinstance(first, int):'),
    # L564, condition. Caught by: R.test_the_first_bit_on_the_line_that_is_a_fraction (0.0 == 0 then passes);
    # T.test_the_first_bit_on_the_line_not_stated_in_the_file (None: a crash in the % formatting, guard's words).
    ("interface: the first bit is a whole number", "gates/run",
     'if isinstance(first, bool) or not isinstance(first, int):', 'if isinstance(first, bool):'),

    # --- names_a_file: its three conditions, and the value after '='
    # L604, other. Caught by: T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate (case 5, --setting=...absent.json).
    ("names_a_file: an option's value after '=' is checked", "gates/run",
     '        arg = arg.split("=", 1)[1]\n', '        return None\n'),
    # L605, condition. Caught by: P.test_names_a_file_takes_each_form, in TR6's run C (TR7: this said none found (no test has an argument with '/' and no file-like ending that must fail).)
    ("names_a_file: an argument with a '/' names a file", "gates/run",
     'if "/" in arg or "\\\\" in arg or FILE_LIKE.search(arg):', 'if "\\\\" in arg or FILE_LIKE.search(arg):'),
    # L605, condition. Caught by: P.test_names_a_file_takes_each_form, in TR6's run C (TR7: this said none found (case 7's backslashed path ends in .json, so FILE_LIKE still finds it).)
    ("names_a_file: an argument with a backslash names a file", "gates/run",
     'if "/" in arg or "\\\\" in arg or FILE_LIKE.search(arg):', 'if "/" in arg or FILE_LIKE.search(arg):'),
    # L605, condition (regex). Caught by: T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate (case 6, absent.json).
    ("names_a_file: an argument ending like a file's name names a file", "gates/run",
     'if "/" in arg or "\\\\" in arg or FILE_LIKE.search(arg):', 'if "/" in arg or "\\\\" in arg:'),

    # --- path_in_tree: each reason it gives (a `return "<reason>"` is not listed automatically; each is made
    # `return None`, the path taken as inside the tree, or its condition loses one part)
    # L616, condition. Caught by: P.test_path_in_tree_names_each_reason, in TR6's run C (TR7: this said none found (no test gives an empty path).)
    ("path_in_tree: an empty path is refused", "gates/run", 'return "it is empty"', 'return None'),
    # L618, condition. Caught by: T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate (case 7).
    ("path_in_tree: a path with a backslash is refused", "gates/run",
     'return "it is written with a backslash; a path in the registry is written with \'/\'"', 'return None'),
    # L619, condition. The two are one test on POSIX (os.path.isabs is startswith('/') there), so they go together.
    # Caught by: T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate (case 9) and
    # T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate (case 2): an absolute
    # path then falls to "has an empty part", other words.
    ("path_in_tree: an absolute path is refused", "gates/run",
     'if rel.startswith("/") or os.path.isabs(rel) or re.match(', 'if re.match('),
    # L619, condition (regex). Caught by: P.test_path_in_tree_names_each_reason, in TR6's run C (TR7: this said none found (no test writes a drive letter; on Windows os.path.isabs holds it too).)
    ("path_in_tree: a path with a drive letter is refused", "gates/run",
     ' or re.match(r"\\A[A-Za-z]:", rel):', ':'),
    # L621, filter. Caught by: T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate
    # (case 3, tests/../tests/kept_last.txt then accepted).
    ("path_in_tree: a '..' part is refused", "gates/run", '("..", ".", "")', '(".", "")'),
    # L621, filter. Caught by: P.test_path_in_tree_names_each_reason, in TR6's run C (TR7: this said none found.)
    ("path_in_tree: a '.' part is refused", "gates/run", '("..", ".", "")', '("..", "")'),
    # L621, filter. Caught by: P.test_path_in_tree_names_each_reason, in TR6's run C (TR7: this said none found (an absolute path is refused before this on POSIX; no test writes 'a//b').)
    ("path_in_tree: an empty part is refused", "gates/run", '("..", ".", "")', '("..", ".")'),
    # L634, condition. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run ("it does not exist" becomes
    # "it is not a regular file"). In control_set the change runs no more and no less: a script that is not there
    # is then refused there too (control_set lets only "it does not exist" through).
    ("path_in_tree: a path that is not there is refused", "gates/run",
     '        return "it does not exist"\n    except (OSError, ValueError) as exc:',
     '        return None\n    except (OSError, ValueError) as exc:'),
    # L632, condition. none found (no test makes a link).
    ("path_in_tree: a link is refused", "gates/run", 'mode = os.lstat(full).st_mode', 'mode = os.stat(full).st_mode'),
    # L637, condition. Caught by: T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate (case 8, model/gate as
    # the script) and ..._kept_run_is_judged_... (kept "tests": then opened, IsADirectoryError, a traceback).
    ("path_in_tree: a path that is not a regular file is refused", "gates/run",
     'if not (stat.S_ISREG(mode) or (directory_too and stat.S_ISDIR(mode))):', 'if False:'),
    # L494, condition. none found (reachable only through a linked parent directory; every test's '..' is refused
    # earlier by the parts check).
    # (TR6) gone: 'path_in_tree: a path whose real place is outside the tree is refused'. path_in_tree has no realpath
    # test now (OC5): its docstring leans on R1. A link is what made a real place outside, and every link under the tree
    # is named by clear_bytecode before path_in_tree is first called. Now: R1: not_plain L986-1000 (a symbolic link,
    # L990-991) via clear_bytecode L1028-1035, at main's first clearing L1500; and path_in_tree's lstat L496 (REQUOTED
    # 'path_in_tree: a link is refused'). The removals are NEW's not_plain and clear_bytecode entries.

    # --- check_controls
    # L722, condition. Caught by: T.test_a_controls_name_is_not_blank_and_not_another_controls (case 11, name ' ').
    ("check_controls: a name that is blank once stripped is none", "gates/run",
     'if not isinstance(name, str) or not name.strip():', 'if not isinstance(name, str) or not name:'),
    # L725, condition. Caught by: T.test_a_controls_name_is_not_blank_and_not_another_controls, in TR6's run C (TR7: this said none found (the test's two names are both exactly 'same').)
    ("check_controls: names that differ only in white space are the same name", "gates/run",
     'elif name.strip() in seen:', 'elif name in seen:'),
    # L729, other. Caught by: T.test_a_controls_name_is_not_blank_and_not_another_controls (case 12).
    ("check_controls: a second control of the same name is refused", "gates/run",
     'seen.add(name.strip())', 'pass'),
    # L658, condition (three). Each case still fails, by other words (a path, or guard's 'could not be checked').
    # Caught by: R.test_a_control_whose_command_is_not_a_list_of_words_is_named_in_a_plain_run (its three cases:
    # a string, [], a list holding 3).
    ("command_faults: a command that is not a list is refused", "gates/run",
     'if not isinstance(cmd, list) or not cmd or not all(isinstance(a, str) for a in cmd):',
     'if not cmd or not all(isinstance(a, str) for a in cmd):'),
    ("command_faults: an empty command is refused", "gates/run",
     'if not isinstance(cmd, list) or not cmd or not all(isinstance(a, str) for a in cmd):',
     'if not isinstance(cmd, list) or not all(isinstance(a, str) for a in cmd):'),
    ("command_faults: a command with a word that is not text is refused", "gates/run",
     'if not isinstance(cmd, list) or not cmd or not all(isinstance(a, str) for a in cmd):',
     'if not isinstance(cmd, list) or not cmd:'),
    # L661, filter. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run (model/gate/absent.py as the script).
    ("command_faults: a command's script is checked", "gates/run", 'why = under_gate(cmd[0], gate)', 'why = None'),
    # L664, filter. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run (--model .../absent.py),
    # T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate.
    ("command_faults: the files a command's arguments name are checked", "gates/run",
     'for a in (names_a_file(y) for y in cmd[1:]):', 'for a in (names_a_file(y) for y in []):'),
    # L649, condition. Caught by: T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate, in TR6's run C (TR7: this said none found (no test gives a kept run that is not text; with this removed it still fails, by
    # guard's words, as kept.split raises AttributeError).)
    ("under_gate: a kept run (or a script) that is not text is refused", "gates/run",
     'why = path_in_tree(rel) if isinstance(rel, str) else "it is not a path"',
     'why = path_in_tree(rel) if isinstance(rel, str) else None'),
    # L544, condition. none found (an empty kept run: then an IndexError, guard's words).
    # (TR7) gone: 'check_controls: an empty kept run ends with no verdict'. check_controls no longer has `if not lines or
    # lines[-1] != want`; it compares last_line_shown(kept run) with the verdict, and an empty or all-blank kept run
    # gives ''. Now: `if last != want:` (L711, its fail automatic, CENTRAL 'does not end with %r, the verdict a control')
    # with last_line_shown's '' (L1376); a verdict that is '' or missing is refused by check_registry's verdicts check
    # (L764-767, automatic L766), so '' never equals want in a registry that passed.

    # --- check_registry
    # L764, condition (three). Caught by: T.test_a_directory_written_without_its_slash;
    # R.test_a_directory_that_starts_with_a_slash_is_not_written_from_the_root;
    # R.test_a_directory_with_a_backslash_is_not_written_from_the_root.
    ("registry: a directory ends with a slash", "gates/run",
     'if not d.endswith("/") or d.startswith("/") or "\\\\" in d:', 'if d.startswith("/") or "\\\\" in d:'),
    ("registry: a directory does not start with a slash", "gates/run",
     'if not d.endswith("/") or d.startswith("/") or "\\\\" in d:', 'if not d.endswith("/") or "\\\\" in d:'),
    ("registry: a directory has no backslash", "gates/run",
     'if not d.endswith("/") or d.startswith("/") or "\\\\" in d:', 'if not d.endswith("/") or d.startswith("/"):'),
    # L800, filter. Caught by: R.test_a_parcel_that_does_not_say_what_its_gate_ends_with_when_it_passes.
    ("registry: a gate says its passed line", "gates/run",
     'for key in ("passed", "not_passed"):', 'for key in ("not_passed",):'),
    # L800, filter. Caught by: R.test_a_parcel_that_does_not_say_what_its_gate_ends_with.
    ("registry: a gate says its not-passed line", "gates/run",
     'for key in ("passed", "not_passed"):', 'for key in ("passed",):'),
    # L805, condition. Caught by: R.test_a_parcel_with_a_control_that_must_pass_and_none_that_must_fail.
    ("registry: a gate needs a control that must fail", "gates/run",
     'if "fail" not in musts or "pass" not in musts:', 'if "pass" not in musts:'),
    # L805, condition. Caught by: R.test_a_parcel_with_a_control_that_must_fail_and_none_that_must_pass.
    ("registry: a gate needs a control that must pass", "gates/run",
     'if "fail" not in musts or "pass" not in musts:', 'if "fail" not in musts:'),
    # L808, other. Caught by: R.test_a_control_whose_command_is_not_a_list_of_words_is_named_in_a_plain_run
    # (absent="ok    registry").
    ("registry: a control's failure withholds the registry's ok", "gates/run",
     'bad += check_controls(p)', 'check_controls(p)'),
    # L874, condition. Caught by: R.test_a_kit_with_no_list_of_its_files_once_the_image_is_pinned (kit 0 then
    # crashes into guard's words).
    ("registry: a kit with no manifest named is refused once the image is pinned", "gates/run",
     'if not k.get("manifest") or not os.path.isfile(', 'if not os.path.isfile('),
    # L874, condition. Caught by: the same test (kit 1, a manifest that is not there).
    ("registry: a kit whose manifest is not there is refused once the image is pinned", "gates/run",
     ' or not os.path.isfile(os.path.join(ROOT, k["manifest"])):', ':'),

    # --- unittest_said, judge_tests, behind_a_mark
    # L897, other. Caught by: R.test_the_lead_s_tests_whose_last_count_is_none_are_not_a_pass_though_ok_follows.
    ("tests: the last count printed is the one read", "gates/run", 'at, n = counts[-1]', 'at, n = counts[0]'),
    # L898, filter. Caught by: T.test_the_last_count_unittest_prints_is_the_one_read, in TR6's run C (TR7: this said none found (no test prints an OK before unittest's count and no OK after it).)
    ("tests: an OK before the count is not unittest saying OK", "gates/run",
     'for l in lines[at + 1:] if', 'for l in lines if'),
    # L935, other. Caught by: T.test_tests_of_which_every_one_was_skipped_are_a_failure.
    ("tests: the skipped count is read", "gates/run", 'skipped = (counts or {}).get("skipped", 0)', 'skipped = 0'),
    # L937, condition. Caught by: T.test_tests_of_which_every_one_was_skipped_are_a_failure.
    ("tests: tests of which every one was skipped are no pass", "gates/run",
     'and not others and skipped < n:', 'and not others:'),
    # L926, other. none found (no test's output holds a character shown() rewrites).
    ("behind_a_mark: a test's line is shown", "gates/run",
     'sys.stdout.write("    | " + shown(l) + "\\n")', 'sys.stdout.write("    | " + l + "\\n")'),
    # L926, other. Caught by: T.test_the_leads_tests_that_fail_are_a_failure_and_what_they_print_is_behind_a_mark.
    ("behind_a_mark: a test's line is behind the mark", "gates/run",
     'sys.stdout.write("    | " + shown(l) + "\\n")', 'sys.stdout.write(shown(l) + "\\n")'),

    # --- run_tests (the earlier verifier's "not run after a failed clearing" and "the clearing before the lead's tests")
    # L964, clearing. Caught by: S.test_a_failure_to_clear_before_the_leads_tests_is_a_failure_and_they_are_not_run.
    ("run_tests: the tree is cleared before the lead's tests", "gates/run",
     '        cleared()\n    except Named as exc:\n        fail("the lead\'s tests (tests/) were not run',
     '        pass\n    except Named as exc:\n        fail("the lead\'s tests (tests/) were not run'),
    # L966, other (a bare return). Caught by: the same test (assertNotIn "the lead's tests (tests/) pass").
    ("run_tests: the lead's tests are not run after a failed clearing", "gates/run",
     'fail("the lead\'s tests (tests/) were not run: %s" % exc)\n        return\n',
     'fail("the lead\'s tests (tests/) were not run: %s" % exc)\n'),

    # --- run_gate_tests
    # L987, condition (a call of still_registered). Caught by:
    # S.test_a_gates_tests_removed_after_the_registry_check_are_a_failure_by_name,
    # S.test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name.
    ("run_gate_tests: the gate is looked at again before its own tests", "gates/run",
     'if not still_registered(p, "before its own tests", "its own tests were not run"):', 'if False:'),
    # L987, continue. none found: in both tests above the tests directory is then not there either, so the step
    # prints its "no tests of gate ... to run" ok beside the FAIL, and no assertion looks for that ok.
    ("run_gate_tests: a gate not as registered has its own tests not run", "gates/run",
     '"its own tests were not run"):\n            continue\n', '"its own tests were not run"):\n            pass\n'),
    # L983, clearing (the earlier verifier's "clearing before a gate's own tests").
    # Caught by: S.test_a_failure_to_clear_before_a_gates_own_tests_is_a_failure_and_they_are_not_run.
    ("run_gate_tests: the tree is cleared before a gate's own tests", "gates/run",
     '            cleared()\n        except Named as exc:\n            fail("gate %s\'s own tests',
     '            pass\n        except Named as exc:\n            fail("gate %s\'s own tests'),
    # L985, continue. Caught by: the same test (assertNotIn "own tests (model/gate/tests) pass").
    ("run_gate_tests: a gate's own tests are not run after a failed clearing", "gates/run",
     'were not run: %s" % (p["id"], rel, exc))\n            continue\n', 'were not run: %s" % (p["id"], rel, exc))\n'),
    # L993, condition. Caught by:
    # R.test_a_gate_s_own_tests_that_need_the_image_are_named_as_not_run_when_the_environment_is_not_as_pinned,
    # T.test_the_tests_of_a_gate_that_needs_the_image_run_through_the_environment.
    ("run_gate_tests: a gate's own tests that need the image are run in it", "gates/run",
     '        if p.get("in_image"):\n            if not environment_as_pinned():',
     '        if False:\n            if not environment_as_pinned():'),
    # L995, continue. Caught by: R.test_a_gate_s_own_tests_that_need_the_image_are_named_as_not_run_... (its mark
    # tests-were-run.txt).
    ("run_gate_tests: tests that need the image are not run when the environment is not as pinned", "gates/run",
     'they need the image" % (p["id"], rel))\n                continue\n', 'they need the image" % (p["id"], rel))\n'),

    # --- steady(): its two patterns (masking is a loosening, NOT_LISTED says so; how narrow each mask is is the
    # refusal, so each removal widens it)
    # L1005, regex. Caught by: T.test_a_kept_runs_comparison_masks_what_the_readme_says_and_nothing_else
    # ("in 5.5 s" against "in 6.5 s" must differ).
    ("steady: only a time in whole seconds at the end of a line is masked", "gates/run",
     'STEADY_TIME = re.compile(r" in [0-9]+ s\\Z")', 'STEADY_TIME = re.compile(r" in .+ s\\Z")'),
    # L1006, regex. Caught by: the same test ("    python 3.12.3 and more" must differ).
    ("steady: only a line that is nothing but python and a version is masked", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")',
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+")'),

    # --- python_child: its three flags (-B is REQUOTED above, as "python_child: every Python child the command
    # starts ... is run without writing compiled files", named "run_one: ..." until TR7); its refusal of a prefix inside the tree is the raise at L843, listed automatically
    # L1089, flag. Caught by: S.test_every_python_child_of_the_one_command_runs_with_dash_i_and_dash_b.
    ("python_child: a child is started isolated (-I)", "gates/run",
     '[sys.executable, "-I", "-B", "-X", "pycache_prefix=" + prefix]', '[sys.executable, "-B", "-X", "pycache_prefix=" + prefix]'),
    # L1089, flag. Caught by: S.test_every_python_child_..., S.test_a_compiled_file_written_again_and_again_during_a_run_is_never_read.
    ("python_child: a child reads no compiled file from the tree (pycache_prefix)", "gates/run",
     '[sys.executable, "-I", "-B", "-X", "pycache_prefix=" + prefix]', '[sys.executable, "-I", "-B"]'),

    # --- image_python: its flags (-B is REQUOTED above, as "run_one: a gate in the image is run without writing
    # compiled files")
    # L1143, flag. Caught by: T.FAKE_ENV's assert (e.g. T.test_a_gate_that_needs_the_image_runs_after_the_environment_check),
    # S.test_every_python_child_...
    ("image_python: python3 in the image is started isolated (-I)", "gates/run",
     '["python3", "-I", "-B", "-X", "pycache_prefix="', '["python3", "-B", "-X", "pycache_prefix="'),
    # L1143, flag. Caught by: S.test_every_python_child_... (one prefix per python3 after env/run's '--').
    ("image_python: python3 in the image reads no compiled file (pycache_prefix)", "gates/run",
     '["python3", "-I", "-B", "-X", "pycache_prefix=" + PREFIX_IN_IMAGE + os.urandom(8).hex()]', '["python3", "-I", "-B"]'),

    # --- in_place_of_source: each kind it finds
    # L1161, condition. Caught by: S.test_what_python_would_load_in_place_of_a_source_is_refused_before_anything_runs,
    # R.test_a_compiled_file_is_cleared_before_anything_is_run_even_when_no_gate_is_run.
    ("in_place_of_source: a compiled file outside a __pycache__ is refused", "gates/run",
     'if name.endswith(".pyc") and os.path.isfile(full):', 'if False:'),
    # L1163, condition. Caught by: S.test_what_python_would_load_..._before_anything_runs and ..._at_every_clearing.
    ("in_place_of_source: an extension module is refused", "gates/run",
     'elif name.endswith(EXTENSION) and os.path.isfile(full):', 'elif False:'),
    # L1146, filter. Caught by: S.test_what_python_would_load_..._before_anything_runs (.so, .abi3.so, ...linux-gnu.so).
    ("in_place_of_source: a .so is an extension module", "gates/run",
     'EXTENSION = (".so", ".pyd")', 'EXTENSION = (".pyd",)'),
    # L1146, filter. Caught by: the same test (zz_mod.pyd).
    ("in_place_of_source: a .pyd is an extension module", "gates/run",
     'EXTENSION = (".so", ".pyd")', 'EXTENSION = (".so",)'),
    # L1166, condition. Caught by: the same test (the three package cases).
    ("in_place_of_source: a package beside a module of its name is refused", "gates/run",
     'if d != "__pycache__" and d + ".py" in names:', 'if False:'),
    # L1172, condition. Caught by: the same test.
    ("in_place_of_source: a package is a directory holding an __init__", "gates/run", 'if inits:', 'if False:'),
    # L1171, filter (three). Caught by: the same test (__init__.py, __init__.pyc, __init__.abi3.so).
    ("in_place_of_source: an __init__.py makes a package", "gates/run",
     'n.endswith((".py", ".pyc") + EXTENSION)', 'n.endswith((".pyc",) + EXTENSION)'),
    ("in_place_of_source: an __init__.pyc makes a package", "gates/run",
     'n.endswith((".py", ".pyc") + EXTENSION)', 'n.endswith((".py",) + EXTENSION)'),
    ("in_place_of_source: an extension __init__ makes a package", "gates/run",
     'n.endswith((".py", ".pyc") + EXTENSION)', 'n.endswith((".py", ".pyc"))'),

    # --- remove_quietly
    # L1305, condition (the earlier verifier's islink guard). Caught by:
    # none found since the fifth round (TR6): S.test_a_symlinked_pycache_is_removed_and_never_followed is gone; a linked
    # __pycache__ is now named by R1 (not_plain) before it is reached, and only a link inside a real __pycache__
    # reaches remove_quietly; no test makes one.
    ("remove_quietly: a link is removed, never followed", "gates/run",
     'if not os.path.isdir(path) or os.path.islink(path):', 'if not os.path.isdir(path):'),

    # --- STOPPED (run_one, control_set)
    # L1374, other. Caught by: S.test_with_jobs_no_control_starts_after_the_walk_has_stopped.
    ("stop_the_walk: once the walk is stopped (a failed clearing, a gate's own stop) no gate or control not yet started starts", "gates/run",
     '        STOPPED.set()\n', '        pass\n'),
    # L1481, condition. none found: the one test runs four gates with --jobs 4, so every gate's control set has
    # started before the clearing fails; it shows only with more gates than jobs.
    ("control_set: a gate whose turn comes after a failed clearing runs no control", "gates/run",
     '    if STOPPED.is_set():\n        return False\n    if not os.path.isdir', '    if False:\n        return False\n    if not os.path.isdir'),
    # L1487, condition. Caught by: S.test_with_jobs_no_control_starts_after_the_walk_has_stopped.
    ("control_set: no control starts after a failed clearing", "gates/run",
     '        if STOPPED.is_set():\n            return False\n', '        if False:\n            return False\n'),

    # --- run_one
    # L1399, condition. Caught by: T.test_a_gate_that_needs_the_image_is_not_run_in_another_environment,
    # R.test_a_gate_that_needs_the_image_is_not_run_when_the_environment_is_not_as_pinned.
    ("run_one: a gate that needs the image is run in it", "gates/run", '    if parcel.get("in_image"):\n', '    if False:\n'),

    # --- still_registered: its four failures (the fail lines are listed automatically; each is followed by a
    # `return False`, which the syntax lister does not take, so the automatic removal leaves the step declined
    # with no FAIL)
    # L1444, condition. Caught by: S.test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name
    # (the gone directory is then named by the hash's words, not "is not there before its own tests").
    ("still_registered: a gate whose directory went is named as gone", "gates/run",
     'if not os.path.isdir(os.path.join(ROOT, *g.split("/"))):', 'if False:'),
    # L1452, condition. Caught by: S.test_a_gates_command_rewritten_after_the_registry_check_is_not_run,
    # S.test_a_gates_tests_removed_after_the_registry_check_are_a_failure_by_name,
    # S.test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control,
    # S.test_a_gate_whose_files_change_in_its_last_step_is_a_failure_by_name_at_the_end.
    ("still_registered: a gate's hash is taken again", "gates/run", 'if now != p.get("gate_sha256"):', 'if False:'),
    # L1453, other (return False). Caught by: S.test_a_gates_command_rewritten_... ("GATE X: PASSED" is printed),
    # S.test_a_gates_files_or_pass_lines_changed_... ("PASS  M 1" is printed).
    ("still_registered: a gate whose hash changed is not passed as registered", "gates/run",
     '(its hash is now %s), so %s" % (p["id"], step, now, then))\n        return False\n',
     '(its hash is now %s), so %s" % (p["id"], step, now, then))\n'),
    # L1458, other (return False). none found (no test makes spec/targets.json unreadable during a run).
    ("still_registered: a gate whose pass lines cannot be read is not passed as registered", "gates/run",
     'pass lines could not be read %s (%s), so %s" % (p["id"], step, exc, then))\n        return False\n',
     'pass lines could not be read %s (%s), so %s" % (p["id"], step, exc, then))\n        lines_now = p.get("pass_lines_sha256")\n'),
    # L1460, condition. Caught by: S.test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control
    # (its second case).
    ("still_registered: a gate's pass lines are hashed again", "gates/run",
     '    if lines_now != p.get("pass_lines_sha256"):\n        fail("gate %s:', '    if False:\n        fail("gate %s:'),
    # L1462, other (return False). Caught by: the same test ("PASS  M 1" is printed).
    ("still_registered: a gate whose pass lines changed is not passed as registered", "gates/run",
     '% (p["id"], step, lines_now, then))\n        return False\n', '% (p["id"], step, lines_now, then))\n'),

    # --- control_set
    # L1390, condition (a call of still_registered). Caught by:
    # S.test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control.
    ("control_set: the gate is looked at again before each control", "gates/run",
     'if not still_registered(parcel, step, then):',
     'if not step.startswith("before its control") and not still_registered(parcel, step, then):'),
    # L1493, other (return False). Caught by: the same test ("PASS  M 1" is printed).
    ("control_set: a gate not as registered runs no more controls", "gates/run",
     '        if verdict == "unregistered":\n            return False', '        if verdict == "unregistered":\n            continue'),
    # (TR6: the entry this comment was for is gone; see below.)
    # (TR6) gone: 'control_set: a control whose script is not a file inside the tree is not run'. control_set (now
    # control_set + controls_of) no longer checks a control's script; its path_in_tree test and `continue` are gone. Now:
    # R3 before anything runs: command_faults L523-525 (REQUOTED as 'command_faults: a command's script is checked', named 'check_controls: ...' until TR7); R2
    # just before the run: run_one L1156-1159, not_source_text L1105-1130 (NEW 'run_one: a script is read and must be
    # source text', and the not_source_text entries). controls_of L1235-1236 `if verdict == "refused": continue` only
    # keeps a second FAIL off (not a refusal).

    # --- run_gates
    # L1578, condition (the earlier verifier's `if done:`). Caught by:
    # S.test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name (--controls=X: "the controls of
    # no gate were run"), S.test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control.
    ("run_gates: a gate whose controls did not all run is not counted as run", "gates/run",
     '            if done:\n', '            if True:\n'),
    # L1390, condition (a call of still_registered). Caught by:
    # S.test_a_gates_command_rewritten_after_the_registry_check_is_not_run.
    ("run_gates: the gate is looked at again before it is run on the work", "gates/run",
     'if not still_registered(parcel, step, then):',
     'if step != "before it was run on the parcel\'s work" and not still_registered(parcel, step, then):'),
    # L1390, continue. Caught by: the same test ("GATE X: PASSED" is printed).
    ("run_one: a gate or a control not as registered is not run", "gates/run",
     '    if not still_registered(parcel, step, then):\n        return "unregistered", ""\n',
     '    if not still_registered(parcel, step, then):\n        pass\n'),

    # --- hashes_at_the_end, and its call in main
    # L1603, filter (a call of still_registered). Caught by:
    # S.test_a_gate_whose_files_change_in_its_last_step_is_a_failure_by_name_at_the_end.
    ("hashes_at_the_end: every gate is looked at once more", "gates/run",
     'if not still_registered(p, "at the end of the run", "the run gives no pass")]', 'if False]'),
    # L1604, condition. Caught by: the same test (assertNotIn the end's ok).
    ("hashes_at_the_end: no ok when a gate is not as registered", "gates/run", '    if not held_up:\n', '    if True:\n'),
    # L1915, other. Caught by: the same test.
    ("main: the gates' hashes are taken again at the end", "gates/run",
     '        guard("the gates at the end of the run", hashes_at_the_end, reg)\n', '        pass\n'),

    # --- keep_out (MANUAL's "main: the process is closed to others" removes the call; these are inside it)
    # L1718, condition. Caught by: K.test_on_linux_the_process_is_made_not_dumpable.
    ("keep_out: on Linux the process is closed", "gates/run", 'if sys.platform.startswith("linux"):', 'if False:'),
    # L1721, figure. Caught by: K.test_on_linux_the_process_is_made_not_dumpable.
    ("keep_out: the process is made not dumpable", "gates/run", 'libc.prctl(4, 0, 0, 0, 0)', 'libc.prctl(4, 1, 0, 0, 0)'),

    # --- options
    # L1746, condition. Caught by: S.test_a_selection_given_twice_or_with_the_whole_is_refused
    # (("--controls", "--controls=A")).
    ("options: --controls=ID after --controls is refused", "gates/run",
     '(given is not ALL or selection is not ALL)', '(selection is not ALL)'),
    # L1746, condition. Caught by: the same test (("--controls=A", "--controls")).
    ("options: --controls after --controls=ID is refused", "gates/run",
     '(given is not ALL or selection is not ALL)', '(given is not ALL)'),
    # L1771, condition. Caught by: S.test_jobs_where_no_controls_run_is_refused_before_anything_runs.
    ("options: --jobs without --controls is refused", "gates/run",
     'if jobs is not None and (selection is None or "--hash" in flags):', 'if jobs is not None and ("--hash" in flags):'),

    # --- selected_ids
    # L1804, other. Caught by: S.test_a_part_run_says_on_a_line_of_its_own_which_gates_controls_were_run_and_which_were_not,
    # S.test_a_selection_of_gates_can_never_give_a_pass.
    ("selected_ids: the registered gates are kept to name those whose controls were not run", "gates/run",
     '    REGISTERED[:] = registered\n', '    pass\n'),
    # L1805, other. Caught by: S.test_a_gate_registered_after_the_selection_was_checked_cannot_turn_a_part_run_into_a_pass.
    ("selected_ids: the walk uses the one reading the selection was checked against", "gates/run",
     '    REGISTRY.append(reg)\n', '    pass\n'),

    # --- main
    # L1874, clearing (the clearing at the start). Caught by:
    # S.test_what_python_would_load_in_place_of_a_source_is_refused_before_anything_runs,
    # R.test_a_compiled_file_is_cleared_before_anything_is_run_even_when_no_gate_is_run.
    ("main: the tree is cleared before anything is run", "gates/run",
     '        cleared()\n    except Named as exc:\n        fail("before anything was run',
     '        pass\n    except Named as exc:\n        fail("before anything was run'),
    # L1923, condition. Caught by: S.test_a_part_run_says_on_a_line_of_its_own_..., S.test_a_selection_of_gates_can_never_give_a_pass.
    ("main: a selection whose gates' controls did not all run is a part run", "gates/run",
     '    if isinstance(selected, set):\n', '    if False:\n'),
    # L1926, condition. Caught by: S.test_a_part_run_says_on_a_line_of_its_own_...
    ("main: a part run says which gates' controls were not run", "gates/run",
     '    if not_run:\n        print("PART RUN', '    if False:\n        print("PART RUN'),
    # L1933, other. Caught by: S.test_a_selection_runs_the_named_gates_controls_only_and_everything_else_as_before
    # (its last line).
    ("main: a part run of some controls without the tests prints no pass", "gates/run",
     'say_last("part run (the tests were not run; the controls of %s were not run): no pass given (%d notes)"',
     'say_last("all checks passed (the controls of %s were not run) (%d notes)"'),
    # L1940, other. Caught by: S.test_a_selection_of_gates_can_never_give_a_pass (assertNotIn "all checks passed").
    ("main: a part run of some controls prints no pass", "gates/run",
     'say_last("part run (the controls of %s were not run): no pass given (%d notes)" % (shown(gates_named(not_run)), len(NOTES)))',
     'say_last("all checks passed (%d notes)" % len(NOTES))'),
    # TR5, spec/budget.py: the widenings WTR4 found surviving (its M7, M10), the ceiling's own tolerance, and the
    # conditions within a raise (as for spec/profile.py: "a bool is not a number")
    ("spec/budget.py, by hand: twice the float's tolerance is too much for the smallest pulse", "spec/budget.py",
     'if ceiling else ours < line - PULSE_TOLERANCE_UI',
     'if ceiling else ours < line - 2 * PULSE_TOLERANCE_UI'),
    ("spec/budget.py, by hand: a ceiling is allowed the float's tolerance", "spec/budget.py",
     'bad = ours > line + PULSE_TOLERANCE_UI if ceiling',
     'bad = ours > line if ceiling'),
    ("spec/budget.py, by hand: a ceiling is allowed no more than the tolerance", "spec/budget.py",
     'bad = ours > line + PULSE_TOLERANCE_UI if ceiling',
     'bad = ours > line + 10 * PULSE_TOLERANCE_UI if ceiling'),
    ("spec/budget.py, by hand: _positive: a limit must be a number", "spec/budget.py",
     'if not isinstance(v, (int, float)) or isinstance(v, bool) or not v > 0',
     'if isinstance(v, bool) or not v > 0'),
    ("spec/budget.py, by hand: _positive: a bool is not a number", "spec/budget.py",
     'if not isinstance(v, (int, float)) or isinstance(v, bool) or not v > 0',
     'if not isinstance(v, (int, float)) or not v > 0'),
    ("spec/budget.py, by hand: _positive: infinity is refused", "spec/budget.py",
     ' or v != v or v == float("inf"):', ' or v != v:'),
    ("spec/budget.py, by hand: an entry holds every key it must", "spec/budget.py",
     'or not ENTRY_KEYS - OPTIONAL_ENTRY_KEYS <= set(e) <= ENTRY_KEYS:',
     'or not set(e) <= ENTRY_KEYS:'),
    ("spec/budget.py, by hand: an entry holds no key beyond those it may", "spec/budget.py",
     'or not ENTRY_KEYS - OPTIONAL_ENTRY_KEYS <= set(e) <= ENTRY_KEYS:',
     'or not ENTRY_KEYS - OPTIONAL_ENTRY_KEYS <= set(e):'),
    # TR6: the one command's fifth round (OC5, seam c3bd7db), surveyed by hand as the fourth was: R1 not_plain and
    # the walk, R2 not_source_text, R3 registry_faults/command_faults/under_gate, R4 summary_counts and
    # judge_tests, R5 the lock and the stops, R6 steady. Each comment names the line, the form and the test
    # expected to catch it (T, S, P: tests.test_run's TheOneCommand, SomeGatesAndManyAtOnce, ThePieces; R, K:
    # tests.test_refusals_run's Refusals, KeepOut), or 'none found'.
    # --- R3: registry_faults, command_faults, under_gate (read in main before anything runs)
    # L1882, other. Caught by: T.test_a_control_whose_command_is_not_there_is_refused_before_anything_runs,
    # T.test_a_controls_entry_is_checked_in_a_plain_run, S.test_a_script_or_kept_run_outside_its_gate_is_refused_before_anything_runs.
    ("main: what a registered gate runs is held to its directory before anything runs (R3)", "gates/run",
     'faults = registry_faults(reg0) if reg0 else []', 'faults = []'),
    # L677, other. none found (no test gives a registry with no list of registered parcels; check_registry's guard
    # then fails by other words). A registry that is not an object never gets here: see the faults.
    ("registry_faults: a registry with no list of registered parcels is a fault", "gates/run",
     'return ["registry: gates/parcels.json has no list of registered parcels"]', 'return []'),
    # L695, other. Caught by: T.test_a_gates_own_command_is_held_as_a_controls_is,
    # S.test_a_script_or_kept_run_outside_its_gate_is_refused_before_anything_runs (X's own command, two cases).
    ("registry_faults: a gate's own command is held to its directory", "gates/run",
     'said += command_faults("registry: parcel %s, the gate\'s own command" % p.get("id"), p.get("command"), gate)', 'pass'),
    # L698, other. none found (no test gives controls that are not a list; check_registry then fails by guard's words).
    ("registry_faults: controls that are not a list are a fault", "gates/run",
     'said.append("registry: parcel %s: its controls are not a list" % p.get("id"))', 'pass'),
    # L703, other. Was NOT_REFUSALS' fail("%s: the entry is not an object" % what) in check_controls, unreachable
    # there; now reachable, as registry_faults runs before check_registry. Caught by (TR7, by reading; it said none
    # found): R.test_a_control_entry_that_is_a_list_a_string_a_number_or_null_is_named_before_anything_runs.
    ("registry_faults: a control that is not an object is a fault", "gates/run",
     'said.append("%s: the entry is not an object" % what)', 'pass'),
    # L705, other. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run (cases 2, 3),
    # T.test_a_control_whose_command_is_not_there_is_refused_before_anything_runs,
    # T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate,
    # S.test_a_directory_named_as_a_script_is_refused_before_anything_runs.
    ("registry_faults: every control's command is held to its gate's directory", "gates/run",
     'said += command_faults(what, c.get("command"), gate)', 'pass'),
    # L708, other. CENTRAL ('its kept run (%s) is not a file inside the tree'; the words are now "is not a regular
    # file under the gate's directory"). With the removal a missing kept run reaches check_controls' open:
    # FileNotFoundError, which guard does not take, a traceback. Caught by:
    # T.test_a_controls_entry_is_checked_in_a_plain_run (case 5, CENTRAL's own), T.test_a_control_with_no_kept_run,
    # T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate,
    # T.test_a_control_that_must_pass_is_held_to_its_kept_run_too,
    # S.test_a_script_or_kept_run_outside_its_gate_is_refused_before_anything_runs.
    ("registry_faults: a kept run not under its gate is a fault (CENTRAL: 'its kept run (%s) is not a file inside the tree')", "gates/run",
     'said.append("%s: its kept run (%s) is not a regular file under the gate\'s directory: %s" % (what, c.get("kept"), why))', 'pass'),
    # L668, other. CENTRAL. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run (case 2, CENTRAL's own),
    # T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate (5, 6, 7),
    # T.test_a_gates_own_command_is_held_as_a_controls_is, T.test_a_controls_name_is_not_blank_and_not_another_controls (13).
    ("command_faults: a word naming no file inside the tree is a fault (CENTRAL: 'its command names %s, which is not a file inside the tree')", "gates/run",
     'said.append("%s: its command names %s, which is not a file inside the tree: %s" % (what, a, why))', 'pass'),
    # L659, other. CENTRAL. With the removal a string command is read word by letter (cmd[0] 'm': "does not exist"),
    # [] raises IndexError in main (a traceback). Caught by:
    # T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate (its last two cases).
    # CENTRAL's own test, R.test_a_control_whose_command_is_not_a_list_of_words_is_named_in_a_plain_run, a gate_copy
    # test, looks for "FAIL  before anything was run: registry: ..." since TR6 and passes on the unbroken tree (TR7:
    # this said it failed there, true only before TR6 mended it).
    ("command_faults: a command that is not a list of words is a fault (CENTRAL: 'its command is not a list of words')", "gates/run",
     '        return ["%s: its command is not a list of words" % what]\n', '        pass\n'),
    # L650, condition. Caught by: T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate
    # (spec/budget.py as the script), T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate
    # (tests/zz_kept_last.txt), T.test_a_gates_own_command_is_held_as_a_controls_is,
    # S.test_a_script_or_kept_run_outside_its_gate_is_refused_before_anything_runs.
    ("under_gate: a path outside the gate's directory is a fault", "gates/run",
     'if why is None and not rel.startswith(gate.rstrip("/") + "/"):', 'if False:'),
    # L650, condition. Caught by: T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate
    # (model/gate2/zz_kept_last.txt), T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate
    # (model/gate2/zz.py).
    ("under_gate: the gate's directory is compared by whole components", "gates/run",
     'rel.startswith(gate.rstrip("/") + "/")', 'rel.startswith(gate.rstrip("/"))'),

    # --- R1: not_plain and the walk (tree_files and gate_hash refuse nothing of their own: they lean on R1)
    # L1182, other. Caught by: P.test_not_plain_names_each_kind; on Linux also
    # S.test_a_symbolic_link_of_any_kind_is_refused_by_name_and_never_followed,
    # S.test_what_r1_refuses_is_refused_at_every_clearing_not_only_at_the_start.
    ("not_plain: a symbolic link is named", "gates/run", 'return "a symbolic link"', 'return None'),
    # L1186, other. Caught by: P.test_not_plain_names_each_kind; on Linux S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name.
    ("not_plain: a regular file with more than one link is named", "gates/run",
     'return None if st.st_nlink == 1 else "a regular file with %d links (a hard link)" % st.st_nlink', 'return None'),
    # L1186, figure. Caught by: P.test_not_plain_names_each_kind (2 links), on Linux S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name.
    ("not_plain: one link and no more", "gates/run", 'st.st_nlink == 1 else', 'st.st_nlink <= 2 else'),
    # L1188, other. Caught by: P.test_not_plain_names_each_kind; on Linux S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name,
    # S.test_what_r1_refuses_is_refused_at_every_clearing_not_only_at_the_start.
    ("not_plain: a FIFO is named", "gates/run", 'return "a FIFO"', 'return None'),
    # L1190, other. Caught by: P.test_not_plain_names_each_kind; on Linux S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name.
    ("not_plain: a socket is named", "gates/run", 'return "a socket"', 'return None'),
    # L1191, other. Caught by: P.test_not_plain_names_each_kind (S_IFCHR, S_IFBLK; no test makes a device).
    ("not_plain: a device is named", "gates/run", 'return "a device"', 'return None'),
    # L1252, other. Caught by (Linux only; each skips elsewhere): S.test_a_symbolic_link_of_any_kind_is_refused_by_name_and_never_followed,
    # S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name, S.test_what_r1_refuses_is_refused_at_every_clearing_not_only_at_the_start.
    ("clear_bytecode: what not_plain names stops the run", "gates/run", 'shapes.append((full, why))', 'pass'),
    # L1239, filter. os.walk lists a link to a directory among dirs. Caught by (Linux only):
    # S.test_a_symbolic_link_of_any_kind_is_refused_by_name_and_never_followed (calib/gate/spec, tests/zz_dir,
    # tests/linked/__pycache__, third_party/zz_linked).
    ("clear_bytecode: directories are looked at as well as files", "gates/run", 'for name in dirs + names:', 'for name in names:'),
    # L1230, condition (a loosening widened: every .git passed over). Caught by:
    # S.test_a_git_directory_below_the_top_is_walked_and_cleared_like_any_other.
    ("clear_bytecode: only the tree's own top-level .git is passed over", "gates/run",
     "        if at_top:\n            for top", "        if True:\n            for top"),
    # L1205, condition (a loosening widened: third_party2/ taken as under third_party/). Caught by:
    # S.test_an_as_fetched_directory_is_compared_by_whole_components.
    ("under_component: an as-fetched directory is compared by whole components", "gates/run",
     'base == f or base.startswith(f + os.sep)', 'base.startswith(f)'),
    # L1602, clearing. none found (no test makes a link, a FIFO or what Python would load in place of a source in
    # the gate's last step; S.test_a_gate_whose_files_change_in_its_last_step_is_a_failure_by_name_at_the_end writes
    # a .txt, which the hash names either way).
    ("hashes_at_the_end: the tree is cleared before the last look", "gates/run",
     '    cleared()\n    held_up', '    pass\n    held_up'),

    # --- R2: not_source_text, and its call in run_one
    # L1394, other. Caught by: S.test_what_is_run_as_a_script_must_be_source_text.
    ("run_one: a script is read and must be source text", "gates/run",
     'else not_source_text(command[0], script)', 'else None'),
    # L1349, other. Through the command R3 has refused a script that is not there; only one that goes during the
    # run reaches it. Caught by: P.test_not_source_text_names_each_kind (tests/zz_absent.py).
    ("not_source_text: a script that is not there is refused", "gates/run",
     '        return "it does not exist"\n    if not stat.S_ISREG(st.st_mode):', '        return None\n    if not stat.S_ISREG(st.st_mode):'),
    # L1351, other. Through the command R3 refuses a directory first. Caught by: P.test_not_source_text_names_each_kind
    # (tests/zz_dir.py; the link case on Linux).
    ("not_source_text: a script that is not a regular file is refused", "gates/run",
     'return "it is not a regular file"\n    try:\n        data = read_bytes(full)',
     'return None\n    try:\n        data = read_bytes(full)'),
    # L1347, other. Through the command R1 names a link first. Caught by: P.test_not_source_text_names_each_kind
    # (its link case, added on Linux only; none found elsewhere).
    ("not_source_text: a link is not followed", "gates/run", '        st = os.lstat(full)\n', '        st = os.stat(full)\n'),
    # L1356, condition. Caught by: P.test_not_source_text_names_each_kind, S.test_what_is_run_as_a_script_must_be_source_text
    # (a compiled file then falls to "it holds a NUL byte": other words).
    ("not_source_text: what begins as a compiled file is refused", "gates/run", 'if data[2:4] == b"\\r\\n":', 'if False:'),
    # L1358, condition. Caught by: P.test_not_source_text_names_each_kind, S.test_what_is_run_as_a_script_must_be_source_text.
    ("not_source_text: what begins as a zip is refused", "gates/run", 'if data.startswith(ZIP_SIGNATURES):', 'if False:'),
    # L1335, filter (three). Caught by: P.test_not_source_text_names_each_kind (each member); the first also by
    # S.test_what_is_run_as_a_script_must_be_source_text (zipfile writes PK\x03\x04 first).
    ("not_source_text: a zip's local header is a zip's beginning", "gates/run",
     'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x05\\x06", b"PK\\x07\\x08")', 'ZIP_SIGNATURES = (b"PK\\x05\\x06", b"PK\\x07\\x08")'),
    ("not_source_text: an empty zip's end record is a zip's beginning", "gates/run",
     'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x05\\x06", b"PK\\x07\\x08")', 'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x07\\x08")'),
    ("not_source_text: a spanned zip's mark is a zip's beginning", "gates/run",
     'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x05\\x06", b"PK\\x07\\x08")', 'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x05\\x06")'),
    # L1360, condition. Caught by: P.test_not_source_text_names_each_kind (zz_nul.py),
    # S.test_what_is_run_as_a_script_must_be_source_text (text with a zip after it).
    ("not_source_text: a NUL byte is refused", "gates/run", 'if b"\\0" in data:', 'if False:'),
    # L1365, other. Caught by: P.test_not_source_text_names_each_kind (zz_latin.py),
    # S.test_what_is_run_as_a_script_must_be_source_text (latin-1).
    ("not_source_text: text that is not UTF-8 is refused", "gates/run", 'return "it is not UTF-8 (%s)" % exc', 'return None'),

    # --- R4: summary_counts and judge_tests
    # L937, condition. Caught by: T.test_an_expected_failure_or_an_unexpected_success_is_not_a_pass ("OK (expected
    # failures=1)" then passes).
    ("judge_tests: an expected failure or an unexpected success is no pass", "gates/run",
     'is not None and not others and skipped', 'is not None and skipped'),
    # L934, other. none found: no test makes unittest print an OK this command does not read (P holds
    # summary_counts alone, not judge_tests).
    ("judge_tests: a summary this command does not read is no pass", "gates/run",
     'counts = summary_counts(said) if said is not None else None',
     'counts = (summary_counts(said) or {}) if said is not None else None'),
    # L911, condition. none found: P's one unbracketed case ('skipped=2') is refused by the part's pattern all the
    # same; with the removal 'OK (skipped=12' would be read as skipped=1.
    ("summary_counts: only a summary in brackets is read", "gates/run",
     'if not (said.startswith("(") and said.endswith(")")):', 'if False:'),
    # L916, condition. The removal passes over a part not in the form. Caught by: P.test_summary_counts_reads_only_its_form
    # ('(skipped=x)', '(Skipped=1)', '(skipped=1,expected failures=1)' give {} where it wants None).
    ("summary_counts: a part not in the form is not read", "gates/run",
     'if not m or m.group(1) in counts:\n            return None',
     'if not m:\n            continue\n        if m.group(1) in counts:\n            return None'),
    # L916, condition. Caught by: P.test_summary_counts_reads_only_its_form ('(skipped=1, skipped=1)').
    ("summary_counts: a count given twice is not read", "gates/run", 'if not m or m.group(1) in counts:', 'if not m:'),
    # L902, regex. Caught by: P.test_summary_counts_reads_only_its_form ('(skipped=1,expected failures=1)').
    ("summary_counts: a part ends with its number", "gates/run",
     'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=([0-9]+)\\Z")', 'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=([0-9]+)")'),
    # L902, regex. Caught by: P.test_summary_counts_reads_only_its_form ('(skipped=\u0661)').
    ("summary_counts: a count's digits are ASCII digits", "gates/run",
     'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=([0-9]+)\\Z")', 'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=(\\d+)\\Z")'),
    # L902, regex. Caught by: P.test_summary_counts_reads_only_its_form ('(Skipped=1)').
    ("summary_counts: a count's name is lower case", "gates/run",
     'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=([0-9]+)\\Z")', 'SUMMARY_PART = re.compile(r"\\A([A-Za-z][A-Za-z ]*)=([0-9]+)\\Z")'),

    # --- R5: the lock and the stops
    # L1094, condition. Caught by: S.test_with_jobs_no_control_starts_after_the_walk_has_stopped (the threads that are
    # in their clearing when the walk stops start their control: a start after the stop).
    ("python_child: a gate's process is not started once the walk has stopped", "gates/run",
     '            if STOPPED.is_set():\n                return None\n', '            if False:\n                return None\n'),
    # L1093, other (the lock). none found: the look and the start stop being one step, a race of microseconds no
    # test can make happen.
    ("python_child: the look at the stop and the start are one step under START", "gates/run",
     '        with START:\n            if STOPPED.is_set():', '        if True:\n            if STOPPED.is_set():'),
    # L1373, other (the lock). none found: the same race, from the side that sets the stop.
    ("stop_the_walk: the stop is set under START", "gates/run", '    with START:\n        STOPPED.set()', '    if True:\n        STOPPED.set()'),
    # L1475, other. Caught by: S.test_with_jobs_no_control_starts_after_the_walk_has_stopped (its second part: a
    # control with no name stops the walk with a KeyError; with the removal events["stops"] is empty).
    ("control_set: every stop of the walk holds back every control not yet started", "gates/run",
     'except BaseException:\n        stop_the_walk()', 'except BaseException:\n        pass'),
    # L1491-1232, other (return False). With the removal a gate whose last control was held back by the stop is
    # counted as run (one FAIL more, "it must ... did not"). none found: under a stop the run has failed already,
    # and same_but_for_the_stop leaves out control and PART RUN lines; the PART RUN line is the only difference.
    ("control_set: a control held back by the stop is not counted as run", "gates/run",
     '        if verdict == "stopped":\n            return False', '        if verdict == "stopped":\n            continue'),

    # --- R6: steady, each masking rule's bounds (each removal widens a mask)
    # L1005, regex (the anchor). Caught by: T.test_a_kept_runs_comparison_masks_what_the_readme_says_and_nothing_else
    # ("took in 5 s, then" against "took in 6 s, then").
    ("steady: a time is masked only at the very end of a line", "gates/run",
     'STEADY_TIME = re.compile(r" in [0-9]+ s\\Z")', 'STEADY_TIME = re.compile(r" in [0-9]+ s")'),
    # L1005, regex. Caught by: the same test ("in \u0665 s" against "in 6 s").
    ("steady: a time's digits are ASCII digits", "gates/run",
     'STEADY_TIME = re.compile(r" in [0-9]+ s\\Z")', 'STEADY_TIME = re.compile(r" in \\d+ s\\Z")'),
    # L1006, regex. Caught by: the same test ("python 3.12.3" and "    python 3.12.3" must differ).
    ("steady: the version line begins with eight spaces", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")', 'STEADY_PYTHON = re.compile(r"\\s*python [0-9]+(\\.[0-9]+)+\\Z")'),
    # L1006, regex. Caught by: the same test ("        python  3.12.3").
    ("steady: one space between python and its version", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")', 'STEADY_PYTHON = re.compile(r"        python +[0-9]+(\\.[0-9]+)+\\Z")'),
    # L1006, regex. Caught by: the same test ("        python \u0663.12.3").
    ("steady: a version's digits are ASCII digits", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")', 'STEADY_PYTHON = re.compile(r"        python \\d+(\\.\\d+)+\\Z")'),
    # L1006, regex. Caught by: the same test ("        python 3" against "        python 4", WOC4's O4).
    ("steady: a version has two numbers at least", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")', 'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)*\\Z")'),
    # L1020, other. Caught by: the same test ("FAIL  x\u3000", "FAIL  x\x0c"), P.test_steady_is_the_rule_the_readme_says.
    ("steady: only a space, a tab and a carriage return are dropped at a line's end", "gates/run",
     'line.rstrip(STEADY_END)', 'line.rstrip()'),
    # L1015, other. Caught by: the same test (its \x0b, \x1c, \x85 cases), P.test_steady_is_the_rule_the_readme_says
    # ("a\n\n" gives ["a"] where it wants ["a", ""]).
    ("steady: lines end at a line feed only", "gates/run", 'lines = text.split("\\n")', 'lines = text.splitlines()'),
    # TR7: the one command's sixth round and its mend (OC6, OC6b, seam 97a6c3e), surveyed by hand: the walks'
    # onerror, read_bytes and kind_of (no file but a regular one is opened), env/run's read_plain, tree_files'
    # git, the framed gate hash, registry_faults' gate checks, the process group and the held output, the
    # comparison of the tree after every step, the checks again at the end, and env/run's TIED program. Each
    # comment names the line, the form and the tests expected to catch it (T, S, P: tests.test_run's
    # TheOneCommand, SomeGatesAndManyAtOnce, ThePieces; R: tests.test_refusals_run's Refusals; E:
    # tests.test_env's Tied), or 'none found' with why; '(Linux)' where only tests skipped elsewhere hold it.
    # --- OC6 H: every walk fails by name on a directory it cannot list (walk(), L194-201)
    # L330, other. Caught by: P.test_every_walk_fails_by_name_on_a_directory_it_cannot_list (Linux, not root).
    ("walked_files: a directory the tree's walk cannot list is a failure by name", "gates/run",
     '    for base, dirs, files in walk(ROOT):', '    for base, dirs, files in os.walk(ROOT):'),
    # L353, other. Caught by: P.test_every_walk_fails_by_name_on_a_directory_it_cannot_list (Linux, not root).
    ("gate_hash: a directory the gate's walk cannot list is a failure by name", "gates/run",
     '    for d, dirs, files in walk(base):', '    for d, dirs, files in os.walk(base):'),
    # L399, other. Caught by: P.test_every_walk_fails_by_name_on_a_directory_it_cannot_list (Linux, not root).
    ("files_on_disk: a directory the walk of fetched files cannot list is a failure by name", "gates/run",
     '    for base, dirs, names in walk(os.path.join(ROOT, directory)):',
     '    for base, dirs, names in os.walk(os.path.join(ROOT, directory)):'),

    # --- OC6b A: only a regular file is read (read_bytes, kind_of, and each place that reads a file of the tree)
    # L266, flag. none found: read_bytes looks with lstat before it opens, so a link is named there (L231-232); only
    # a link put in place between the look and the open needs O_NOFOLLOW, and P's race case is made with a FIFO.
    ("read_bytes: a name is opened without following a link (O_NOFOLLOW)", "gates/run",
     'OPEN_PLAIN = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | ', 'OPEN_PLAIN = os.O_RDONLY | '),
    # L266, flag. Caught by: P.test_no_file_but_a_regular_one_is_ever_opened (Linux; its race case: lstat made to say
    # regular, the open of the FIFO then waits for ever and the thread has not returned in 10 s).
    ("read_bytes: a name is opened without waiting (O_NONBLOCK)", "gates/run",
     '| getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)', '| getattr(os, "O_BINARY", 0)'),
    # L259, words. Every such failure then says "is not a regular file, not a regular file". Caught by:
    # P.test_no_file_but_a_regular_one_is_ever_opened, S.test_a_fifo_a_socket_or_a_link_a_control_makes_ends_the_run_by_name_within_seconds (Linux).
    ("kind_of: what is not a regular file is named by its kind", "gates/run",
     '    return next((what for test, what in KINDS if test(mode)), "not a regular file")',
     '    return "not a regular file"'),
    # L254, words. Caught by: P.test_no_file_but_a_regular_one_is_ever_opened (the two links),
    # S.test_a_fifo_a_socket_or_a_link_a_control_makes_ends_the_run_by_name_within_seconds (Linux).
    ("kind_of: a symbolic link is named as one", "gates/run",
     'KINDS = ((stat.S_ISLNK, "a symbolic link"), ', 'KINDS = ('),
    # L254, words. Caught by: as the link's (the FIFO cases, and P's race case).
    ("kind_of: a FIFO is named as one", "gates/run", '(stat.S_ISFIFO, "a FIFO"), ', ''),
    # L254, words. Caught by: as the link's (the socket cases).
    ("kind_of: a socket is named as one", "gates/run", ', (stat.S_ISSOCK, "a socket")', ''),
    # L255, words. none found: no test gives read_bytes a character device.
    ("kind_of: a character device is named as one", "gates/run", '(stat.S_ISCHR, "a character device"), ', ''),
    # L255, words. none found: no test gives read_bytes a block device.
    ("kind_of: a block device is named as one", "gates/run", '(stat.S_ISBLK, "a block device"), ', ''),
    # L255, words. none found: no test gives read_bytes a directory (not_source_text names a directory itself first).
    ("kind_of: a directory is named as one", "gates/run", ', (stat.S_ISDIR, "a directory"))', ')'),
    # L179 (TR9: re-quoted, OC8's key-twice hook beside it). Caught by: P.test_no_file_but_a_regular_one_is_ever_opened
    # (read_json on a FIFO waits; on a link to a regular file it reads; Linux).
    ("read_json: a JSON file is read only as a regular file", "gates/run",
     '        return json.loads(read_text(path), object_pairs_hook=once)\n',
     '        return json.loads(io.open(path, encoding="utf-8").read(), object_pairs_hook=once)\n'),
    # L214, other. none found: .gitignore is read only by walked_files, after R1 has named a link or a FIFO there.
    ("ignore_rules: .gitignore is read only as a regular file", "gates/run",
     'for line in read_text(path).split("\\n"):', 'for line in io.open(path, encoding="utf-8").read().split("\\n"):'),
    # L362, other. Caught by: P.test_no_file_but_a_regular_one_is_ever_opened (gate_hash cases),
    # P.test_r1_names_a_file_it_cannot_read_and_a_name_that_is_not_utf8 (PermissionError, not Named; Linux, not root).
    ("gate_hash: a gate's file is read only as a regular file", "gates/run",
     '        data = read_bytes(p)\n', '        data = open(p, "rb").read()\n'),
    # L379, other. none found: the tree is listed and line endings read after a clearing (R1) at the start and at
    # the end; only a file swapped between the two needs it.
    ("check_line_endings: a file is read only as a regular file", "gates/run",
     '        data = read_bytes(os.path.join(ROOT, rel))\n        if b"\\0" in data[:8192]:',
     '        data = open(os.path.join(ROOT, rel), "rb").read()\n        if b"\\0" in data[:8192]:'),
    # L410, other. none found: no test makes a MANIFEST.json a link or a FIFO (and R1 would name it first in a run).
    ("manifest_hash: a manifest is read only as a regular file", "gates/run",
     'return hashlib.sha256(read_bytes(path)).hexdigest()', 'return hashlib.sha256(open(path, "rb").read()).hexdigest()'),
    # L438, other. none found: as manifest_hash's.
    ("check_as_fetched: a fetched file is read only as a regular file", "gates/run",
     '            data = read_bytes(os.path.join(ROOT, rel))\n            if hashlib',
     '            data = open(os.path.join(ROOT, rel), "rb").read()\n            if hashlib'),
    # L551, other. none found: as manifest_hash's.
    ("check_interface: docs/interface.md is read only as a regular file", "gates/run",
     'doc = read_text(os.path.join(ROOT, "docs", "interface.md"))',
     'doc = io.open(os.path.join(ROOT, "docs", "interface.md"), encoding="utf-8").read()'),
    # L738, other. none found: R3 (registry_faults, before anything runs) holds a kept run to a regular file by lstat,
    # and the end's check follows a clearing; P.test_the_verdict_and_a_kept_runs_last_line_... gives a regular file.
    ("check_controls: a kept run is read only as a regular file", "gates/run",
     'last = last_line_shown(read_text(os.path.join(ROOT, *kept.split("/")), newline=""))',
     'last = last_line_shown(io.open(os.path.join(ROOT, *kept.split("/")), encoding="utf-8", newline="").read())'),
    # L1511, other. none found: no test has a control make its own kept run a FIFO or a link (the read comes after
    # the control's process and before the next clearing, so only this read stands between it and a wait).
    ("controls_of: a kept run is read only as a regular file after its control has run", "gates/run",
     'old, new = steady(read_text(os.path.join(ROOT, kept), newline="")), steady(text)',
     'old, new = steady(io.open(os.path.join(ROOT, kept), encoding="utf-8", newline="").read()), steady(text)'),
    # L1625, other. Caught by: P.test_no_file_but_a_regular_one_is_ever_opened (bytes_of_the_tree cases),
    # S.test_a_fifo_a_socket_or_a_link_a_control_makes_ends_the_run_by_name_within_seconds (the run waits; Linux).
    ("bytes_of_the_tree: a file of the tree is read only as a regular file", "gates/run",
     'seen[rel] = hashlib.sha256(read_bytes(os.path.join(ROOT, *rel.split("/")))).hexdigest()',
     'seen[rel] = hashlib.sha256(open(os.path.join(ROOT, *rel.split("/")), "rb").read()).hexdigest()'),
    # L1353, other. none found: not_source_text's own lstat (L1287-1291) names what is not a regular file first;
    # only a swap between that look and the open needs it.
    ("not_source_text: a script is read only as a regular file", "gates/run",
     '        data = read_bytes(full)          # OC6b', '        data = open(full, "rb").read()          # OC6b'),
    # L1355, return. none found: what read_bytes refuses after not_source_text's lstat said regular is a swap or a
    # file that cannot be read, and R1's os.access (run_one's clearing just before) names an unreadable file first.
    ("not_source_text: a script that cannot be read as a regular file is refused", "gates/run",
     'return "it " + exc.why', 'return None'),

    # --- OC6 N: git is asked only outside the image, of the .git there at the start, with core.fsmonitor off
    # L269, condition. Caught by: P.test_git_is_asked_only_outside_the_image_of_the_git_there_at_the_start (IN_IMAGE).
    # (TR8) gone: 'tree_files: git is not asked inside the image'. tree_files no longer runs git anywhere (OC7, C): it is
    # `return walked_files()` (L280); GIT_AT_START, note_the_git and the IN_IMAGE test are gone. Now: the walk itself,
    # everywhere: walked_files (L283-297) with the top .gitignore's three rule shapes only (ignore_rules, L179-201). Held
    # by P.test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says (IN_IMAGE False, a .git at the top,
    # git's stand-in never asked).
    # L269, condition. Caught by: P.test_git_is_asked_only_outside_the_image_of_the_git_there_at_the_start (its first
    # case: no .git at the start or now, so (None == None) and git is asked).
    # (TR8) gone: 'tree_files: git is not asked where there was no .git when the run began'. as above: no git, so no .git
    # at the start to compare with. Now: walked_files, the same in every case; the .git at the top is passed over by name
    # (L291, L293), one below the top is listed (NEW 'walked_files: ...') and named by R1 (NEW 'clear_bytecode: a .git
    # below the tree's top is named (R1)').
    # L279, flag. Caught by: P.test_git_is_asked_only_outside_the_image_of_the_git_there_at_the_start (asked[0][:3]).
    # (TR8) gone: 'tree_files: git ls-files is asked with core.fsmonitor off'. no git ls-files is run, so no setting of
    # git's configuration can name a program to run. Now: nothing needs to: the listing starts no program (walked_files).
    # Held by P.test_every_listing_is_the_walk_... (asked == []).
    # L281, flag. none found: the P test's stand-in for git raises on the first call (ls-files), so rev-parse is
    # never asked there.
    # (TR8) gone: 'tree_files: git rev-parse is asked with core.fsmonitor off'. no git rev-parse is run (the check that
    # the tree is not inside another repository went with it). Now: nothing needs to: the listing starts no program, and
    # the walk lists the tree from ROOT whatever repository it is in.

    # --- OC6 L: the gate's hash frames each path and each file's bytes by their lengths
    # L363, other (the fifth round's NUL framing put back). Caught by:
    # P.test_the_hash_of_two_different_sets_of_files_is_never_the_same_input.
    ("gate_hash: each path and each file's bytes go in with their lengths", "gates/run",
     'h.update(len(name).to_bytes(8, "big") + name + len(data).to_bytes(8, "big") + data)',
     'h.update(name + b"\\0" + data + b"\\0")'),

    # --- OC6 J: a gate is a directory written plainly; one reading of the registry; R2 on the file that is run
    # L680, other. Without it the entry is passed over and check_registry falls on p["gate"] (KeyError: "registry
    # could not be checked"). Caught by: T.test_a_registry_with_an_entry_missing_is_named.
    ("registry_faults: a registered parcel with no gate written as a path is a fault", "gates/run",
     'said.append("registry: a registered parcel (%s) has no gate written as a path" % (p.get("id") if isinstance(p, dict) else p))',
     'pass'),
    # L691-656, other. Caught by: P.test_a_gate_not_written_plainly_is_a_failure_before_anything_runs,
    # S.test_a_gate_not_written_plainly_is_refused_before_anything_runs ('model/gate/.': its command ../evil.py is then
    # held to nothing and run, and leaves its mark).
    ("registry_faults: a gate not written plainly from the tree's root is a fault", "gates/run",
     '            said.append("registry: parcel %s: its gate %s is not a directory written plainly from the tree\'s root: %s"\n'
     '                        % (p.get("id"), g, why))\n',
     '            pass\n'),
    # L685, condition. Caught by: P.test_a_gate_not_written_plainly_is_a_failure_before_anything_runs (' model/gate/',
    # 'model/gate /': "it does not exist", passed over, no fault).
    ("registry_faults: a gate written with white space is a fault", "gates/run",
     'why = "it holds white space" if re.search(r"\\s", g) else path_in_tree(plain, directory_too=True)',
     'why = path_in_tree(plain, directory_too=True)'),
    # L688-653, condition. Caught by: P.test_a_gate_not_written_plainly_is_a_failure_before_anything_runs
    # ('model/gate/check.py/': the fault is then the command's, in other words).
    ("registry_faults: a gate that is not a directory is a fault", "gates/run",
     '        if why is None and not os.path.isdir(os.path.join(ROOT, *plain.split("/"))):\n',
     '        if False:\n'),
    # L684, other. Caught by: P.test_a_gate_not_written_plainly_is_a_failure_before_anything_runs ('model/gate//').
    ("registry_faults: no more than one '/' ends a gate's path", "gates/run",
     'plain = g[:-1] if g.endswith("/") else g', 'plain = g.rstrip("/")'),
    # L1868, call. Without it registry() reads the file again at each call. Caught by:
    # S.test_the_registry_is_read_once_and_a_change_to_it_during_the_run_is_a_failure ("has changed" said for M, and
    # the end compares the file with itself).
    ("main: the registry is read once and that reading is used from then on", "gates/run",
     '        REGISTRY.append(reg0)           # OC6, J', '        pass           # OC6, J'),
    # L1393, condition. With it gone an absolute script is joined under the tree's root (its twin there is run).
    # Caught by: S.test_r2_judges_the_very_file_python_is_started_on ("it is absolute" not said).
    ("run_one: a script written as an absolute path is refused (R2)", "gates/run",
     'script = None if os.path.isabs(command[0]) or re.match(', 'script = None if re.match('),
    # L1393, condition. none found: R3 refuses a drive-letter script before anything runs, and the S test above
    # takes R3 away only for a POSIX absolute path.
    ("run_one: a script written with a drive letter is refused (R2)", "gates/run",
     ' or re.match(r"\\A[A-Za-z]:", command[0]) else os.path.join(ROOT, *command[0].split("/"))',
     ' else os.path.join(ROOT, *command[0].split("/"))'),
    # L1450-1391, return. none found: run_one, run_gate_tests and hashes_at_the_end clear the tree (R1) just before
    # the look, and R1 names what read_bytes or the walk would refuse (an unreadable file, a FIFO, a link, an
    # unlistable directory); only a change between the two reaches it.
    ("still_registered: a gate whose files cannot all be read is not passed as registered", "gates/run",
     'its files could not all be read %s (%s), so %s" % (p["id"], step, exc, then))\n        return False\n',
     'its files could not all be read %s (%s), so %s" % (p["id"], step, exc, then))\n        now = p.get("gate_sha256")\n'),

    # --- OC6 M / E.1: a gate's process group, its output, and what holds it
    # L1092, other. Caught by: S.test_a_process_a_gate_leaves_running_is_ended_when_the_gate_returns,
    # S.test_a_process_in_the_gates_group_that_holds_its_output_and_waits_for_it_to_be_gone_does_not_hold_the_run
    # (Linux, Python 3.11+).
    ("python_child: a gate's process starts a process group of its own", "gates/run",
     'group = {"process_group": 0} if GROUPS else {}', 'group = {}'),
    # L1111-1076, call. Caught by: as the group's.
    ("python_child: a gate's process group is ended when it returns", "gates/run",
     '            if GROUPS:\n                end_group(proc.pid)\n', '            if GROUPS:\n                pass\n'),
    # L1107-1073, other (the output read to its end before the process is reaped). Caught by:
    # S.test_a_process_in_the_gates_group_that_holds_its_output_and_waits_for_it_to_be_gone_does_not_hold_the_run
    # (the waiter waits for a reaped process for ever), S.test_a_process_outside_the_gates_group_that_holds_its_output_does_not_hold_the_run
    # (40 s against the test's 35; Linux, Python 3.11+).
    ("python_child: a gate's process is reaped before its output is read to its end", "gates/run",
     '        reader.start()\n        try:\n            proc.wait()',
     '        reader.start()\n        reader.join()\n        try:\n            proc.wait()'),
    # L1115, other. Caught by: S.test_a_process_outside_the_gates_group_that_holds_its_output_does_not_hold_the_run
    # (the run waits 40 s; the test gives it 35; Linux, Python 3.11+).
    ("python_child: a gate's output is waited for no more than HELD_OPEN_SECONDS once its group is ended", "gates/run",
     'reader.join(HELD_OPEN_SECONDS if GROUPS else None)', 'reader.join(HELD_OPEN_SECONDS if False else None)'),
    # L1117, other. Caught by: S.test_a_process_outside_the_gates_group_that_holds_its_output_does_not_hold_the_run
    # (no "still held" FAIL; "not passed, as it must" said; Linux, Python 3.11+).
    ("python_child: output still held open after the wait is said", "gates/run",
     'done.held_open = reader.is_alive()', 'done.held_open = False'),
    # L1414, return. The fail is automatic (A R1352); this is the verdict withheld after it. Caught by:
    # S.test_a_process_outside_the_gates_group_that_holds_its_output_does_not_hold_the_run ("not passed, as it must"
    # said; Linux, Python 3.11+).
    ("run_one: a gate whose output was still held open reaches no verdict", "gates/run",
     '        return "refused", proc.stdout.decode("utf-8", "surrogateescape")\n', '        pass\n'),

    # --- OC6 K: the verdict a reader sees; bytes kept
    # L1418, other. Caught by: S.test_a_byte_that_is_not_utf8_is_never_equal_to_another.
    ("run_one: a byte of a gate's output that is not UTF-8 stays itself", "gates/run",
     '    text = proc.stdout.decode("utf-8", "surrogateescape")\n', '    text = proc.stdout.decode("utf-8", "replace")\n'),
    # L1434, other. Caught by: P.test_the_verdict_and_a_kept_runs_last_line_are_cut_at_a_line_feed_only,
    # S.test_a_verdict_is_read_from_the_lines_a_reader_sees.
    ("last_line_shown: lines are cut at a line feed only", "gates/run",
     'lines = [l.strip(LINE_END_DROPPED) for l in text.split("\\n")]',
     'lines = [l.strip(LINE_END_DROPPED) for l in text.splitlines()]'),
    # L1434, other. none found: every test's separator is inside the line, never at its end, and str.strip() drops
    # the same " \t\r" the P test puts at the end.
    ("last_line_shown: only a space, a tab and a carriage return are dropped from a line's ends", "gates/run",
     'lines = [l.strip(LINE_END_DROPPED) for l in text.split("\\n")]',
     'lines = [l.strip() for l in text.split("\\n")]'),

    # --- OC6 I: the tree's bytes compared after every step, and what was checked at the start checked at the end
    # L1899, call. Caught by: S.test_a_file_of_the_lead_changed_added_or_removed_by_a_gate_is_named_after_that_gate,
    # S.test_a_fifo_a_socket_or_a_link_a_control_makes_ends_the_run_by_name_within_seconds (Linux).
    ("main: the tree's bytes are taken before anything runs", "gates/run",
     '    guard("the tree\'s files", note_the_tree)', '    pass'),
    # L1410, call. Caught by: S.test_a_file_of_the_lead_changed_added_or_removed_by_a_gate_is_named_after_that_gate
    # (named "at the end of the run" in place of "after gate M, control 'fail 0'"),
    # S.test_a_fifo_a_socket_or_a_link_a_control_makes_ends_the_run_by_name_within_seconds (Linux).
    ("run_one: the tree is compared after a gate's process", "gates/run",
     '    tree_unchanged("after " + label)\n', '    pass\n'),
    # L971, call. none found: no test's lead's tests change a file of the tree.
    ("run_tests: the tree is compared after the lead's tests", "gates/run",
     '    tree_unchanged("after the lead\'s tests (tests/)")\n', '    pass\n'),
    # L1001, call. none found: no test's gate's own tests change a file of the tree.
    ("run_gate_tests: the tree is compared after a gate's own tests", "gates/run",
     '        tree_unchanged("after gate %s\'s own tests (%s)" % (p["id"], rel))\n', '        pass\n'),
    # L1671, other. Caught by: S.test_a_file_of_the_lead_changed_added_or_removed_by_a_gate_is_named_after_that_gate (removed).
    ("tree_unchanged: a file removed is named", "gates/run",
     'what = ("removed" if rel not in now else', 'what = (None if rel not in now else'),
    # L1671, other. Caught by: the same test (added).
    ("tree_unchanged: a file added is named", "gates/run",
     'else "added" if rel not in old\n', 'else None if rel not in old\n'),
    # L1672, other. Caught by: the same test (changed).
    ("tree_unchanged: a file changed is named", "gates/run",
     'else "changed" if old[rel] != now[rel] else None)', 'else None)'),
    # L1916, call. Caught by: S.test_a_file_written_outside_a_gate_during_the_run_is_a_failure_of_that_run,
    # S.test_the_registry_is_read_once_and_a_change_to_it_during_the_run_is_a_failure.
    ("main: what was checked at the start is checked again at the end of the run", "gates/run",
     '        guard("at the end of the run", checked_again, rates)\n', '        pass\n'),
    # L1687, call. none found: every change a gate's or a test's process makes is named by the comparison after
    # that step; only a change made by the start's own children (check_rates, check_targets) and seen nowhere after
    # is left to this one, and no test makes one where no later step looks (the S test that changes the registry
    # there runs a control after it).
    ("checked_again: the tree is compared at the end of the run", "gates/run",
     '    tree_unchanged("at the end of the run")\n', '    pass\n'),
    # L1697, other. Caught by: S.test_a_file_written_outside_a_gate_during_the_run_is_a_failure_of_that_run (CRLF).
    ("checked_again: line endings are checked again at the end of the run", "gates/run",
     '    for fn, args in ((check_line_endings, (files, fetched)),\n                     (check_as_fetched,',
     '    for fn, args in ((check_as_fetched,'),
    # L1698, other. none found: no test changes a fetched file during a run.
    ("checked_again: the fetched files are checked again at the end of the run", "gates/run",
     '                     (check_as_fetched, (fetched, first.get("as_fetched_manifest_sha256", {}))),\n', ''),
    # L1698-1617, other. Caught by: S.test_a_file_written_outside_a_gate_during_the_run_is_a_failure_of_that_run (owner).
    ("checked_again: the registry's checks are made again at the end of the run", "gates/run",
     ',\n                     (check_registry, (files, rates))):', '):'),
    # L1703, other. none found: no test makes a check stop (raise) at the end of the run only.
    ("checked_again: a check that stops at the end of the run is a failure", "gates/run",
     'found.append(str(h.error) if isinstance(h.error, Named) else "%s: %s" % (type(h.error).__name__, h.error))',
     'pass'),

    # --- OC6 M: --hash refuses what a run refuses
    # L1848, call. Caught by: S.test_hash_refuses_a_link_and_a_fifo_under_a_gate_as_a_run_does (R1's words missing),
    # S.test_a_directory_that_cannot_be_listed_stops_the_run_and_hash_before_anything (Linux, not root).
    ("main: --hash walks the tree for R1 and clears it before it prints a hash", "gates/run",
     '            cleared()\n            for p in reg["registered"]:', '            pass\n            for p in reg["registered"]:'),

    # --- OC6 H: R1 names what a walk could pass over in silence
    # L1226, other. Caught by: P.test_every_walk_fails_by_name_on_a_directory_it_cannot_list (R1's part),
    # S.test_a_directory_that_cannot_be_listed_stops_the_run_and_hash_before_anything (Linux, not root).
    ("clear_bytecode: a directory that cannot be listed is named (R1)", "gates/run",
     'shapes.append((exc.filename, "a directory that cannot be listed (%s)" % (exc.strerror or exc)))', 'pass'),
    # L1247, condition. Caught by: P.test_r1_names_a_file_it_cannot_read_and_a_name_that_is_not_utf8 (Linux, not root).
    ("clear_bytecode: a name that is not UTF-8 is named (R1)", "gates/run",
     'if why is None and not names_in_utf8(name):', 'if False:'),
    # L1249, condition. Caught by: P.test_r1_names_a_file_it_cannot_read_and_a_name_that_is_not_utf8 (Linux, not root).
    ("clear_bytecode: a file that cannot be read is named (R1)", "gates/run",
     'if why is None and name in names and not os.access(full, os.R_OK):', 'if False:'),

    # --- env/run (OC6 decision A, OC6b A)
    # L295, flag. none found: no env test gives read_plain a link.
    ("read_plain: a name is opened without following a link (O_NOFOLLOW)", "env/run",
     'flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | ', 'flags = os.O_RDONLY | '),
    # L295, flag. none found: no env test gives read_plain a FIFO.
    ("read_plain: a name is opened without waiting (O_NONBLOCK)", "env/run",
     '| getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)', '| getattr(os, "O_BINARY", 0)'),
    # L319, other. none found: no test makes env/kits.json a link or a FIFO.
    ("docker: env/kits.json is read only as a regular file", "env/run",
     'image = json.loads(read_plain(os.path.join(ROOT, "env", "kits.json")))["image"]',
     'image = json.loads(io.open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8").read())["image"]'),
    # L421, other. none found: tests/test_refusals_env.py's remote_side test writes a regular argument file.
    ("remote_side: the argument file is read only as a regular file", "env/run",
     'argv = json.loads(read_plain(os.path.join(ROOT, ARGV_FILE)))',
     'argv = json.loads(io.open(os.path.join(ROOT, ARGV_FILE), encoding="utf-8").read())'),
    # L116, TIED. Caught by: E.test_a_process_below_the_command_cannot_put_a_byte_into_the_runs_output (the walker
    # lists /proc/<entry>/fd and opens its memory; Linux, /bin/bash).
    ("TIED: the container's first process is made not dumpable before the command starts", "env/run",
     'libc.prctl(4, 0, 0, 0, 0)', 'libc.prctl(4, 1, 0, 0, 0)'),
    # L119, TIED. none found: no test can make prctl fail.
    ("TIED: a first process that cannot close itself runs nothing and ends with 125", "env/run",
     '(%s); nothing was run\\n" % exc)\n    sys.exit(125)\n', '(%s); nothing was run\\n" % exc)\n    pass\n'),
    # L180, TIED. Caught by: E.test_a_command_that_is_not_there_gives_127_and_says_so (Linux, /bin/bash).
    ("TIED: a command that cannot be started gives 127 or 126, never 0", "env/run",
     'sys.exit(127 if isinstance(exc, FileNotFoundError) else 126)', 'sys.exit(0)'),
    # L180, TIED. none found: no test starts a command that is there and cannot be run (a file not executable).
    ("TIED: a command there that cannot be started gives 126", "env/run",
     'FileNotFoundError) else 126)', 'FileNotFoundError) else 0)'),
    # L195, TIED. Caught by: E.test_the_watcher_stops_the_command_when_its_input_ends (143),
    # E.test_a_process_below_the_command_cannot_hold_the_containers_input_open (143),
    # E.test_a_signal_from_below_the_command_never_makes_the_exit_code_0 (SIGKILL to the command; Linux, /bin/bash).
    ("TIED: a command ended by a signal gives 128 and the signal's number, never 0", "env/run",
     'sys.exit(128 - code if code < 0 else code)', 'sys.exit(code if code >= 0 else 0)'),
    # L193, TIED. Caught by: E.test_the_watcher_stops_the_command_when_its_input_ends,
    # E.test_a_process_below_the_command_cannot_hold_the_containers_input_open (Linux, /bin/bash).
    ("TIED: the command is stopped when the container's input ends", "env/run",
     'threading.Thread(target=watch, daemon=True).start()', 'pass'),
    # L177, TIED. Caught by: E.test_the_watcher_gives_the_command_an_empty_input_and_its_own_exit_code (cat reads the
    # input the test holds open and does not end in 20 s; Linux, /bin/bash).
    ("TIED: the command gets an empty input of its own", "env/run",
     'child = subprocess.Popen(argv, stdin=subprocess.DEVNULL, close_fds=True)',
     'child = subprocess.Popen(argv, close_fds=True)'),
    # TR7: two found by setting every added line that prints or refuses against the list (scratch tr7-printed.py),
    # after the survey.
    # L117, TIED. none found (no test makes prctl fail; the 125 after it is "none found" too, README 26).
    ("TIED: a prctl that fails is a failure, not passed over", "env/run",
     '        raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))\n', '        pass\n'),
    # L1707, an ok withheld. none found by reading (no test was read for an end-of-run failure beside its ok line).
    ("checked_again: no ok at the end of the run beside a failure said there", "gates/run",
     '    if len(FAILS) == before:\n        ok("at the end of the run:', '    if True:\n        ok("at the end of the run:'),
    # TR8: the one command's seventh round (OC7: git never run, the top .gitignore's three rule shapes,
    # a .git below the top, registry strings no name can be, the guarded list, the comparison after the
    # start's checks) and the simulator path after its merge and mends (SP1c, SP1d: env/run's pinned PATH and
    # PYTHONPATH, env/inside.py's faults, sim/spice.py's simulator, environment, directories and start-up
    # file), seam a0c5959, surveyed by hand. env/inside.py is in FILES since this round; its older refusals are
    # listed here too. Each comment names the line, the form and the tests expected to catch it (prefixes as
    # in the survey: T, S, P tests.test_run; E, PP, OC, IC, IP, IW tests.test_env; SM, AP, CW tests.test_sim),
    # or 'none found' with why.
    # ================= gates/run (OC7) =================
    # --- A, C: the listing is the walk, with the top .gitignore's three rule shapes only
    # L195, other. Caught by: P.test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says ('a/b/',
    # 'zz*/', '**/zz/', 'zz\x/' read as directories, not refused).
    ("ignore_rules: a directory rule names one directory, with no '/', '*', '?', '[', ']', '!' or backslash in it", "gates/run",
     r'IGNORE_DIRECTORY = re.compile(r"\A/?([^/*?\[\]!\\]+)/\Z")', r'IGNORE_DIRECTORY = re.compile(r"\A/?(.+)/\Z")'),
    # L196, other. Caught by: P.test_every_listing_is_the_walk_... ('*.py[co]' read as an ending).
    ("ignore_rules: an ending rule is '*.' and an ending with no '/', '*', '?', '[', ']', '!' or backslash", "gates/run",
     r'IGNORE_ENDING = re.compile(r"\A\*(\.[^/*?\[\]!\\]+)\Z")', r'IGNORE_ENDING = re.compile(r"\A\*(\..+)\Z")'),
    # L231, condition. Caught by: P.test_every_listing_is_the_walk_... ('./' and '../' passed over, not refused).
    ("ignore_rules: a directory rule of '.' or '..' is a failure by name", "gates/run",
     'if directory and directory.group(1) not in (".", ".."):', 'if directory:'),
    # L232, other. A 'name/' rule then leaves out every directory of that name, not only the top's. Caught by:
    # P.test_every_listing_is_the_walk_... (sim/zz_dir/a.txt and sim/zz_top/a.txt not listed).
    ("ignore_rules: a directory rule leaves a directory out at the tree's top only", "gates/run",
     "dirs_top.add(directory.group(1))", "dirs_any.add(directory.group(1))"),
    # L332, condition. Caught by: P.test_every_listing_is_the_walk_... (sim/.git/zz.py not listed),
    # P.test_every_walk_fails_by_name_on_a_directory_it_cannot_list (sim/.git/zz_hid not walked by the tree's list;
    # not root).
    ("walked_files: only the top's own .git directory is passed over", "gates/run",
     'not (at_top and (d in dirs_top or d == ".git"))', 'not (d == ".git" or (at_top and d in dirs_top))'),
    # L334, condition. Caught by: P.test_every_listing_is_the_walk_... (a worktree's .git file at sim/.git not listed).
    ("walked_files: only the top's own .git file is passed over", "gates/run",
     'if at_top and name == ".git":', 'if name == ".git":'),
    # L1246, other. Caught by: S.test_a_git_below_the_top_is_a_failure_by_name_and_the_top_one_is_passed_over,
    # P.test_every_listing_is_the_walk_... (clear_bytecode raises nothing), P.test_every_walk_fails_by_name_on_a_directory_it_cannot_list
    # (its other side for sim/.git/zz_hid expects the .git named; not root).
    ("clear_bytecode: a .git below the tree's top is named (R1)", "gates/run",
     "why = \"a .git below the tree's top; only the tree's own .git, at its top, is passed over, and nothing in this tree has another\"",
     "pass"),

    # --- B: whatever string the registry gives, a fault by name and never a crash
    # L625, return. Then lstat raises ValueError and the words are "it cannot be looked at (embedded null byte)".
    # Caught by: P.test_a_registry_string_no_file_can_have_is_a_fault_by_name_never_a_crash.
    ("path_in_tree: a path with a NUL is refused as such", "gates/run",
     "        return \"it holds a NUL, which no file's name can\"\n", "        pass\n"),
    # L630, return. Then lstat raises UnicodeEncodeError and the words are "it cannot be looked at (...)". Caught by:
    # P.test_a_registry_string_no_file_can_have_is_a_fault_by_name_never_a_crash (Linux: on Windows fsencode passes
    # a lone surrogate).
    ("path_in_tree: a path with a lone surrogate is refused as such", "gates/run",
     "        return \"it holds a character that no file's name here can (a lone surrogate)\"\n", "        pass\n"),
    # L635, other. A name too long then leaves registry_faults as OSError. Caught by:
    # P.test_a_registry_string_no_file_can_have_is_a_fault_by_name_never_a_crash ('a' * 5000).
    ("path_in_tree: a path that cannot be looked at is a fault by name, not a crash", "gates/run",
     '    except (OSError, ValueError) as exc:\n        return "it cannot be looked at',
     '    except () as exc:\n        return "it cannot be looked at'),

    # --- TR7's two claims: the list under a guard, a comparison after the start's checks
    # L1893, call. none found since OC8 (TR9 run B: SURVIVED): the rules are read first under their own guard
    # (L1889, the entry 'main: the rules of the first listing are read under a guard ...' below), and a listing is
    # taken only when they were read, so the case of T.test_a_listing_that_fails_after_the_first_clearing_... fails
    # there; this guard now holds only a walk that fails after R1's clearing passed (a directory closed between the
    # two), which no test makes.
    ("main: the tree's list is taken under a guard, so a listing that fails is a FAIL line", "gates/run",
     "files = guard(\"the tree's list\", tree_files)", "files = tree_files()"),
    # L1908, call. The file is then named "after the lead's tests". Caught by:
    # T.test_a_file_the_start_checks_children_write_is_named_after_them.
    ("main: the tree is compared after the start's checks", "gates/run",
     "    tree_unchanged(\"after the start's checks (the frame's and the budget's children)\")\n", "    pass\n"),

    # ================= env/run (SP1c, SP1d) =================
    # L175, TIED. Popen([]) then raises IndexError: a traceback and exit 1. Caught by:
    # E.test_no_command_at_all_gives_127_and_says_so (Linux).
    ("TIED: an empty command is refused with 127 before anything is started", "env/run",
     "    sys.exit(127)\n", "    pass\n"),
    # L205, condition. Caught by: PP.test_what_is_not_a_list_of_absolute_plain_directories_is_refused ('/' and
    # ('/usr/bin',) taken character by character and as a tuple).
    ("pinned_list: what is not a list is not a pinned list", "env/run",
     "if not isinstance(value, list) or not value:", "if not value:"),
    # L205, condition. Caught by: PP.test_what_is_not_a_list_... ([]),
    # PP.test_docker_refuses_when_env_kits_json_pins_no_pythonpath_and_starts_nothing ([]),
    # PP.test_docker_refuses_when_env_kits_json_pins_no_path_and_starts_nothing ([]).
    ("pinned_list: an empty list is not a pinned list", "env/run",
     "if not isinstance(value, list) or not value:", "if not isinstance(value, list):"),
    # L208, condition. [None] then raises AttributeError. Caught by: PP.test_what_is_not_a_list_... ([None]).
    ("pinned_list: an entry that is not a string is refused", "env/run",
     '(not isinstance(d, str) or not d.startswith("/")', '(not d.startswith("/")'),
    # L208, condition. Caught by: PP.test_what_is_not_a_list_... (['usr/bin'], [''], ['/usr/bin', 'bin']),
    # PP.test_docker_refuses_when_env_kits_json_pins_no_pythonpath_and_starts_nothing (['lib']),
    # PP.test_docker_refuses_when_env_kits_json_pins_no_path_and_starts_nothing (['bin']).
    ("pinned_list: an entry that is not absolute is refused", "env/run",
     'or not d.startswith("/") or any(', "or any("),
    # L208, condition. Caught by: PP.test_what_is_not_a_list_... ('/a:/b', '/a b', '/a;b', "/a'b", '/a"b', '/a$b').
    ("pinned_list: an entry with a character outside PATH_SAFE is refused", "env/run",
     " or any(ch not in PATH_SAFE for ch in d)", ""),
    # L209-139, condition. Caught by: PP.test_what_is_not_a_list_... ('/a/../b', '/..').
    ("pinned_list: an entry with a '..' part is refused", "env/run",
     'part in ("", ".", "..")', 'part in ("", ".")'),
    # L228, condition. docker() refuses a bad path itself first (L229-231), so only the function's own test sees it.
    # Caught by: PP.test_what_is_not_a_list_... (in_image_script(bad, GOOD) is not None).
    ("in_image_script: no script without a pinned PATH", "env/run",
     "if p is None or pp is None:", "if pp is None:"),
    # L228, condition. Caught by: PP.test_what_is_not_a_list_...,
    # PP.test_docker_refuses_when_env_kits_json_pins_no_pythonpath_and_starts_nothing
    # (the stand-in for Docker is started).
    ("in_image_script: no script without a pinned PYTHONPATH", "env/run",
     "if p is None or pp is None:", "if p is None:"),
    # L230, other. Caught by: PP.test_the_pinned_list_is_set_before_the_entry,
    # OC.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends (the -lc text),
    # E.test_the_entrys_python3_the_command_and_what_it_starts_are_found_on_the_pinned_list_only (Linux).
    ("in_image_script: PATH is set to the pinned list", "env/run",
     '("PATH=%s; export PATH; ', '(": %s; '),
    # L230, other. Caught by: PP.test_the_pinned_list_is_set_before_the_entry, OC.test_through_the_stand_ins_...,
    # E.test_a_python_the_command_starts_finds_no_module_site_file_or_compiled_file_put_in_the_images_places (Linux).
    ("in_image_script: PYTHONPATH is set to the pinned list", "env/run",
     "PYTHONPATH=%s; export PYTHONPATH; ", ": %s; "),
    # L230, other. Caught by: PP.test_the_pinned_list_is_set_before_the_entry, OC.test_through_the_stand_ins_...,
    # E.test_a_python_the_command_starts_finds_no_module_site_file_or_compiled_file_put_in_the_images_places (the
    # .pth runs and leaves pth-ran; Linux).
    ("in_image_script: PYTHONNOUSERSITE=1 is set", "env/run",
     "PYTHONNOUSERSITE=1; export PYTHONNOUSERSITE; ", ""),
    # L231, other. Caught by: PP.test_the_pinned_list_is_set_before_the_entry, OC.test_through_the_stand_ins_...,
    # E.test_a_python_the_command_starts_finds_no_module_site_file_or_compiled_file_put_in_the_images_places
    # (dont_write_bytecode 0; Linux).
    ("in_image_script: PYTHONDONTWRITEBYTECODE=1 is set", "env/run",
     "PYTHONDONTWRITEBYTECODE=1; export PYTHONDONTWRITEBYTECODE; ", ""),
    # L232, other. Caught by: PP.test_the_pinned_list_is_set_before_the_entry, OC.test_through_the_stand_ins_...,
    # E.test_a_python_the_command_starts_finds_no_module_site_file_or_compiled_file_put_in_the_images_places
    # (the prefix seen; Linux).
    ("in_image_script: PYTHONPYCACHEPREFIX is taken away", "env/run",
     "unset PYTHONPYCACHEPREFIX; ", ""),
    # L344, other. The container then starts with the login shell's PATH and Python. Caught by:
    # OC.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends.
    ("docker: the container's shell is given the pinned script, not the bare entry", "env/run",
     '"-lc", script,', '"-lc", ENTRY,'),

    # ================= sim/spice.py (SP1, SP1b-d) =================
    # --- can_write and writer_of
    # L108, other. Caught by: CW.test_a_directory_of_the_users_own_at_mode_555_can_be_written_by_its_owner.
    ("can_write: what the user owns can be written (sim/spice.py)", "sim/spice.py",
     "    return os.stat(path).st_uid == os.geteuid()\n", "    return False\n"),
    # L104, other. Caught by: CW.test_a_directory_of_another_users_that_the_access_check_allows_can_be_written (/tmp).
    ("can_write: what the access check allows can be written (sim/spice.py)", "sim/spice.py",
     "    if os.access(path, os.W_OK):\n        return True\n", "    if False:\n        return True\n"),
    # L115, other. Caught by: SM.test_an_earlier_entry_that_is_a_link_to_a_writable_directory_is_refused.
    ("writer_of: a path is looked at as resolved too (sim/spice.py)", "sim/spice.py",
     "for p in (os.path.abspath(path), os.path.realpath(path)):", "for p in (os.path.abspath(path),):"),
    # L115, other. Caught by: SM.test_the_simulator_found_by_way_of_a_link_in_a_writable_directory_is_refused.
    ("writer_of: a path is looked at as written too (sim/spice.py)", "sim/spice.py",
     "for p in (os.path.abspath(path), os.path.realpath(path)):", "for p in (os.path.realpath(path),):"),
    # L122, other. Caught by: SM.test_an_earlier_entry_not_writable_under_a_directory_that_is_is_refused,
    # SM.test_an_ld_library_path_entry_writable_or_relative_is_refused_and_one_that_is_not_is_allowed (rwe/sub,
    # rwe/new), CW.test_a_path_not_there_under_a_writable_directory_can_be_made.
    ("writer_of: the directories above a path are looked at (sim/spice.py)", "sim/spice.py",
     "            p = up\n", "            break\n"),
    # --- find: the simulator found once, at load
    # L135, condition. Caught by: SM.test_a_relative_entry_is_not_searched_though_the_simulator_is_there.
    ("find: a relative PATH entry is not searched", "sim/spice.py",
     "if d and os.path.isabs(d) and os.path.isfile(f)", "if d and os.path.isfile(f)"),
    # L135, condition. Caught by: SM.test_a_directory_named_so_is_passed_over.
    ("find: only a file is taken for the simulator", "sim/spice.py",
     "os.path.isfile(f) and os.access(f, os.X_OK)", "os.access(f, os.X_OK)"),
    # L135, condition. Caught by: SM.test_a_file_named_so_that_cannot_be_run_is_passed_over.
    ("find: only a file the user may run is taken for the simulator", "sim/spice.py",
     " and os.access(f, os.X_OK):\n            return os.path.realpath(f)", ":\n            return os.path.realpath(f)"),
    # L136, other. The simulator is then held and started by the name it was found by, a link a parcel's process
    # could replace. Caught by: SM.test_the_simulator_found_by_way_of_a_link_in_a_writable_directory_is_refused
    # (the words name rwe/linkro/ngspice, not ro/ngspice).
    ("find: the simulator is taken by its real path", "sim/spice.py",
     "return os.path.realpath(f), entries, i", "return f, entries, i"),
    # --- entry_fault: what an entry ahead of the simulator's (and the child's PATH) may not be
    # L143, return. Caught by: SM.test_an_earlier_entry_that_is_empty_or_relative_is_refused.
    ("entry_fault: an entry that is empty or relative is a fault", "sim/spice.py",
     '        return "%r is not absolute" % d\n', "        pass\n"),
    # L145, return. Caught by: SM.test_found_in_a_later_entry_while_an_earlier_one_does_not_exist_is_refused,
    # SM.test_an_earlier_entry_that_is_not_a_directory_is_refused, SM.test_the_childs_path_keeps_only_entries_that_exist_and_cannot_be_written.
    ("entry_fault: an entry that is not a directory, or not there, is a fault", "sim/spice.py",
     '        return "%s %s" % (d, "is not a directory" if os.path.exists(d) else "does not exist")\n', "        pass\n"),
    # L148, return. Caught by: SM.test_an_earlier_entry_that_is_writable_is_refused,
    # SM.test_an_earlier_entry_not_writable_under_a_directory_that_is_is_refused,
    # SM.test_an_earlier_entry_that_is_a_link_to_a_writable_directory_is_refused,
    # SM.test_the_childs_path_keeps_only_entries_that_exist_and_cannot_be_written.
    ("entry_fault: an entry the user can write or make is a fault", "sim/spice.py",
     '        return "%s can be written by this user (%s)" % (d, "the entry itself" if w == d else w)\n', "        pass\n"),
    # --- simulator()
    # L199, other. Caught by: SM.test_the_simulator_found_by_way_of_a_link_in_a_writable_directory_is_refused.
    ("simulator: the name it was found by is held too, not only the file it resolves to", "sim/spice.py",
     " or writer_of(os.path.join(entries[at], NAME))", ""),
    # L189, member. Caught by: SM.test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name.
    ("simulator: LD_AUDIT set is refused", "sim/spice.py",
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'NAMED = ("GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L189, member. Caught by: SM.test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name.
    ("simulator: GCONV_PATH set is refused", "sim/spice.py",
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'NAMED = ("LD_AUDIT", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L210, member. Caught by: SM.test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name
    # (SPICE_LIB_DIR, SPICE_SCRIPTS).
    ("simulator: a SPICE_ variable set is refused", "sim/spice.py",
     'k.startswith(("SPICE_", "NGSPICE_"))', 'k.startswith(("NGSPICE_",))'),
    # L210, member. Caught by: SM.test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name
    # (NGSPICE_INPUT_DIR).
    ("simulator: an NGSPICE_ variable set is refused", "sim/spice.py",
     'k.startswith(("SPICE_", "NGSPICE_"))', 'k.startswith(("SPICE_",))'),
    # L219, other. Caught by: SM.test_the_childs_path_keeps_only_entries_that_exist_and_cannot_be_written.
    ("simulator: the child's PATH keeps only the entries with no fault", "sim/spice.py",
     "PATH=os.pathsep.join(kept))", "PATH=os.pathsep.join(entries))"),
    # (TR9) SP1e gave it a test: test_a_file_put_at_the_name_after_its_removal_is_not_written_through (in tr9-names-for.json; the comment below is TR8's).
    # --- write_new, copy_new: a file written as a new file
    # L226, flag. none found: write_new removes what is at the name just before (L186-187); only a link put there
    # between the removal and the open needs O_EXCL and O_NOFOLLOW (Apart's test of write_new puts its link there
    # before the call).
    ("write_new: the file is made new, never opened through what is there (O_EXCL, O_NOFOLLOW)", "sim/spice.py",
     'os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | ',
     "os.open(path, os.O_WRONLY | os.O_CREAT | "),
    # (TR9) SP1e gave it a test: test_copy_new_does_not_copy_through_a_link (in tr9-names-for.json; the comment below is TR8's).
    # L233, flag. none found: run() copies a file only after isfile and not islink (L347); only a link put in its
    # place between that look and the open needs it.
    ("copy_new: what is copied is not followed if it is a link (O_NOFOLLOW)", "sim/spice.py",
     'fd = os.open(src, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | ', "fd = os.open(src, os.O_RDONLY | "),
    # (TR9) SP1e gave it a test: test_a_file_put_at_the_name_after_its_removal_is_not_written_through (in tr9-names-for.json; the comment below is TR8's).
    # L238, flag. none found: as write_new's (the removal at L198-199 comes just before).
    ("copy_new: the copy is made new, never written through what is there (O_EXCL, O_NOFOLLOW)", "sim/spice.py",
     'os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | ',
     "os.open(dst, os.O_WRONLY | os.O_CREAT | "),
    # --- written_by: the files a deck may leave
    # L256, other. Caught by: AP.test_the_lines_of_a_deck_that_write_a_file_name_it_member_by_member ('* wrdata c'),
    # AP.test_a_file_the_deck_does_not_account_for_after_the_run_is_refused_and_one_it_names_is_kept ('* wrdata out.txt').
    ("written_by: only a line that begins with wrdata, write or wrs2p writes a file", "sim/spice.py",
     r'WRITES = re.compile(r"^\s*(wrdata', r'WRITES = re.compile(r"(wrdata'),
    # L256, other. Caught by: AP.test_the_lines_of_a_deck_that_write_... ('writer x'),
    # AP.test_a_file_the_deck_does_not_account_for_... ('writer x' then allows rawspice.raw).
    ("written_by: a word that only begins so writes no file", "sim/spice.py",
     r"(wrdata|write|wrs2p)\b(?:", r"(wrdata|write|wrs2p)(?:"),
    # L256, other. Caught by: AP.test_the_lines_of_a_deck_that_write_... ('write\nfoo bar' then names foo).
    ("written_by: the name is on the same line as the word", "sim/spice.py",
     r"(?:[ \t]+(\S+))?", r"(?:\s+(\S+))?"),
    # L266, condition. Caught by: AP.test_the_lines_of_a_deck_that_write_... ('wrdata ../up', 'wrdata /abs/x').
    ("written_by: only a plain name is a file the deck writes", "sim/spice.py",
     'if f and f == os.path.basename(f) and f not in (".", ".."):', 'if f and f not in (".", ".."):'),
    # L266, condition. Caught by: AP.test_the_lines_of_a_deck_that_write_... ('wrdata .').
    ("written_by: '.' and '..' are no file the deck writes", "sim/spice.py",
     'if f and f == os.path.basename(f) and f not in (".", ".."):', "if f and f == os.path.basename(f):"),
    # --- strays: the new directory listed whole
    # L280, other. Caught by: AP.test_anything_found_in_the_new_directory_before_the_start_is_refused_and_nothing_is_started
    # ('a link': a link to a regular file is then "a file this call did not write").
    ("strays: a link is looked at as a link, not followed", "sim/spice.py",
     "        st = os.lstat(path)\n", "        st = os.stat(path)\n"),
    # L284, other. Caught by: AP.test_anything_found_... ('a directory'), AP.test_a_file_the_deck_does_not_account_for_... ('8/d').
    ("strays: a directory this call did not make is named", "sim/spice.py",
     '                found.append((rel, "a directory this call did not make"))\n', "                pass\n"),
    # L286, other. Caught by: AP.test_anything_found_... ('a directory opened up').
    ("strays: a directory not of mode 700 is named", "sim/spice.py",
     '                found.append((rel or ".", "a directory of mode %o, not 700" % stat.S_IMODE(mode)))\n',
     "                pass\n"),
    # L288, other. Caught by: AP.test_anything_found_... ('owned by another user': ". (a directory owned by uid").
    ("strays: a directory owned by another user is named", "sim/spice.py",
     '                found.append((rel or ".", "a directory owned by uid %d" % st.st_uid))\n', "                pass\n"),
    # L290, other. Nothing below the new directory's top is then looked at. Caught by: AP.test_anything_found_...
    # (each case below the top), AP.test_a_file_the_deck_does_not_account_for_... (8/extra.lib, 8/d, 8/out.txt).
    ("strays: every level of the new directory is looked at", "sim/spice.py",
     "                look(os.path.join(path, n), os.path.join(rel, n) if rel else n)\n", "                pass\n"),
    # L293, other. Caught by: AP.test_anything_found_... ('a file', 'a file at the top'),
    # AP.test_a_file_the_deck_does_not_account_for_... (extra.lib, out.txt named only in a comment, rawspice.raw).
    ("strays: a file this call did not write is named", "sim/spice.py",
     '                found.append((rel, "a file this call did not write"))\n', "                pass\n"),
    # L295, other. Caught by: AP.test_anything_found_... ('a second link to the deck').
    ("strays: a file with more than one link is named", "sim/spice.py",
     '                found.append((rel, "a file with %d links" % st.st_nlink))\n', "                pass\n"),
    # L297, other. Caught by: AP.test_anything_found_... ('owned by another user': "8/deck.spice (a file owned by uid").
    ("strays: a file owned by another user is named", "sim/spice.py",
     '                found.append((rel, "a file owned by uid %d" % st.st_uid))\n', "                pass\n"),
    # L302, other. Caught by: AP.test_anything_found_... ('a link', 'a FIFO', 'a socket', 'a device').
    ("strays: what is neither a file nor a directory is named", "sim/spice.py",
     "            found.append((rel, kind))\n", "            pass\n"),
    # L299, words. Caught by: AP.test_anything_found_... ('a link': "not a file or a directory").
    ("strays: a link is named as one", "sim/spice.py",
     '("a link" if stat.S_ISLNK(mode) else ', "("),
    # L299, words. Caught by: AP.test_anything_found_... ('a FIFO').
    ("strays: a FIFO is named as one", "sim/spice.py",
     ' "a FIFO" if stat.S_ISFIFO(mode) else', ""),
    # L300, words. Caught by: AP.test_anything_found_... ('a socket').
    ("strays: a socket is named as one", "sim/spice.py",
     '"a socket" if stat.S_ISSOCK(mode) else ', ""),
    # L300, words. Caught by: AP.test_anything_found_... ('a device': a FIFO seen as a character device).
    ("strays: a device is named as one", "sim/spice.py",
     ' "a device" if (stat.S_ISCHR(mode) or stat.S_ISBLK(mode)) else', ""),
    # (TR9) SP1e gave it a test: test_a_file_the_deck_does_not_account_for_after_the_run_is_refused_and_one_it_names_is_kept (in tr9-names-for.json; the comment below is TR8's).
    # L306, other. none found: no test takes the deck or the start-up file (or a level) away, before the start or
    # during the run.
    ("strays: a directory or a file this call made that is missing is named", "sim/spice.py",
     '            found.append((rel, "missing"))\n', "            pass\n"),
    # --- kept_in: build/sim/<name> made new, nothing followed
    # L316, condition. Caught by: AP.test_a_link_at_build_is_removed_never_followed,
    # AP.test_what_comes_back_under_build_sim_replaces_a_planted_link_and_a_planted_file (build/sim a link).
    ("kept_in: a link at build/ or build/sim/ is removed, never followed", "sim/spice.py",
     "if os.path.islink(d) or (os.path.lexists(d) and not os.path.isdir(d)):",
     "if os.path.lexists(d) and not os.path.isdir(d):"),
    # L320, condition. shutil.rmtree then raises on the link. Caught by:
    # AP.test_what_comes_back_under_build_sim_replaces_a_planted_link_and_a_planted_file.
    ("kept_in: a link where the run's directory goes is removed, never followed", "sim/spice.py",
     "if os.path.islink(keep) or (os.path.lexists(keep) and not os.path.isdir(keep)):",
     "if os.path.lexists(keep) and not os.path.isdir(keep):"),
    # --- run()
    # L353, other. Caught by: SM.test_what_the_simulator_is_started_with_and_where (the file as it is now is read);
    # and, the file being absent in AP's place, every AP test that reaches the run: AP.test_a_file_planted_at_the_old_places_is_not_read,
    # AP.test_the_working_directory_..., AP.test_two_calls_..., AP.test_anything_found_..., AP.test_a_new_directory_inside_the_tree_...,
    # AP.test_a_file_the_deck_does_not_account_for_..., AP.test_a_link_at_build_..., AP.test_what_comes_back_...
    ("run: the start-up file is the copy taken when the module was loaded", "sim/spice.py",
     "init = INITS[init_path]", 'init = io.open(init_path, encoding="utf-8").read()'),
    # L361, other. The simulator then runs in the new directory itself, and a name going up leaves it. Caught by:
    # AP.test_the_working_directory_the_decks_and_the_start_up_files_are_one_new_directory_of_mode_700,
    # AP.test_a_file_planted_at_the_old_places_is_not_read (looked for outside the new directory),
    # AP.test_anything_found_in_the_new_directory_before_the_start_is_refused_and_nothing_is_started (the words).
    ("run: the simulator runs DEPTH levels below its new directory", "sim/spice.py",
     "for i in range(1, DEPTH + 1):", "for i in range(1, 1):"),
    # L375, other. Caught by: SM.test_what_the_simulator_is_started_with_and_where (argv[0]).
    ("run: the simulator is started by the absolute path found at load", "sim/spice.py",
     '[program, "-b", "deck.spice"]', '[NAME, "-b", "deck.spice"]'),
    # L384, other. Caught by: AP.test_a_file_the_deck_does_not_account_for_after_the_run_is_refused_and_one_it_names_is_kept
    # (deck.spice and .spiceinit changed).
    ("run: a deck or start-up file changed during the run is named", "sim/spice.py",
     '                        bad.append((rel, "changed since this call wrote it"))\n', "                        pass\n"),
    # (TR9) SP1e gave it a test: test_the_log_is_written_as_a_new_file_never_through_a_link_put_there (in tr9-names-for.json; the comment below is TR8's).
    # L399, other. none found: kept_in made the directory new just before; only a link put there between the two
    # needs it.
    ("run: the log is written as a new file", "sim/spice.py",
     'write_new(os.path.join(work, "log.txt"), log)', 'io.open(os.path.join(work, "log.txt"), "w", encoding="utf-8").write(log)'),

    # ================= env/inside.py (SP1, SP1d): the refusals these rounds added =================
    # L57, other. Caught by: IW.test_a_directory_of_the_users_own_at_mode_555_can_be_written_by_its_owner.
    ("can_write: what the user owns can be written (env/inside.py)", "env/inside.py",
     "    return os.stat(path).st_uid == os.geteuid()\n", "    return False\n"),
    # L53, other. Caught by: IW.test_a_directory_of_another_users_that_the_access_check_allows_can_be_written.
    ("can_write: what the access check allows can be written (env/inside.py)", "env/inside.py",
     "    if os.access(path, os.W_OK):\n        return True\n", "    if False:\n        return True\n"),
    # L64, other. Caught by: IC.test_each_kind_of_entry_that_could_hold_a_program_of_a_parcels_is_named ('linke').
    ("writer_of: a path is looked at as resolved too (env/inside.py)", "env/inside.py",
     "for p in (os.path.abspath(path), os.path.realpath(path)):", "for p in (os.path.abspath(path),):"),
    # (TR9) SP1e gave it a test: test_a_link_in_a_writable_directory_to_a_system_one_is_writable_as_written (in tr9-names-for.json; the comment below is TR8's).
    # L64, other. none found: no test of env/inside.py has a link in a writable directory to one that is not (the
    # case SM has for sim/spice.py); every path IC, IP and IW give is its own real path.
    ("writer_of: a path is looked at as written too (env/inside.py)", "env/inside.py",
     "for p in (os.path.abspath(path), os.path.realpath(path)):", "for p in (os.path.realpath(path),):"),
    # L71, other. Caught by: IC.test_each_kind_of_entry_... ('rwe/sub'), IP.test_each_setting_that_would_let_a_parcels_module_be_loaded_is_named
    # (rw/new), IP.test_what_the_loader_is_told_is_named_when_it_could_load_a_parcels_library (rw/new),
    # IW.test_a_path_not_there_under_a_writable_directory_can_be_made.
    ("writer_of: the directories above a path are looked at (env/inside.py)", "env/inside.py",
     "            p = up\n", "            break\n"),
    # L82, return. "" is then the entry '' and named in other words. Caught by: IC.test_each_kind_of_entry_...
    ("path_faults: an empty PATH is a fault", "env/inside.py",
     '        return ["the PATH is empty"]\n', "        pass\n"),
    # L85, other. The if/elif chain then stops there: an empty or relative entry is no fault at all. Caught by:
    # IC.test_each_kind_of_entry_... ('' and 'bin').
    ("path_faults: an entry that is empty or relative is a fault", "env/inside.py",
     '            faults.append("PATH entry %r is not an absolute directory (an empty or relative entry is the working directory)" % d)\n',
     "            pass\n"),
    # L87, other. The chain stops there too: an entry not there is no fault. Caught by:
    # IC.test_each_kind_of_entry_... ('absent'),
    # IC.test_a_tool_found_in_a_later_entry_while_an_earlier_one_could_be_made_fails_the_check_before_any_tool,
    # IP.test_each_setting_that_would_let_a_parcels_module_be_loaded_is_named (rw/new).
    ("path_faults: an entry that is not there is a fault", "env/inside.py",
     '            faults.append("PATH entry %s does not exist" % d)\n', "            pass\n"),
    # L89, other. Caught by: IC.test_each_kind_of_entry_... ('file').
    ("path_faults: an entry that is not a directory is a fault", "env/inside.py",
     '            faults.append("PATH entry %s is not a directory" % d)\n', "            pass\n"),
    # L93, other. Caught by: IC.test_each_kind_of_entry_... ('rw', 'rwe/sub', 'linke'),
    # IP.test_each_setting_that_would_let_a_parcels_module_be_loaded_is_named (rw).
    ("path_faults: an entry the user can write or make is a fault", "env/inside.py",
     '                faults.append("PATH entry %s can be written by this user (%s)" % (d, "the entry itself" if w == d else w))\n',
     "                pass\n"),
    # L154, other. Caught by: IP.test_each_setting_that_would_let_a_parcels_module_be_loaded_is_named.
    ("python_faults: PYTHONPATH not set is a fault", "env/inside.py",
     '        faults.append("PYTHONPATH is not set (env/run sets the list env/kits.json pins)")\n', "        pass\n"),
    # L156, other. Caught by: IP.test_each_setting_... (rw, rw/new).
    ("python_faults: each PYTHONPATH entry is held as a PATH entry is", "env/inside.py",
     '        faults += ["PYTHONPATH" + f[len("PATH"):] if f.startswith("PATH") else "PYTHONPATH: " + f for f in path_faults(value)]\n',
     "        pass\n"),
    # L158, other. Caught by: IP.test_each_setting_...
    ("python_faults: PYTHONNOUSERSITE not 1 is a fault", "env/inside.py",
     "        faults.append(\"PYTHONNOUSERSITE is not 1, so the user's site directory is on the path\")\n", "        pass\n"),
    # L160, other. Caught by: IP.test_each_setting_...
    ("python_faults: PYTHONDONTWRITEBYTECODE not 1 is a fault", "env/inside.py",
     '        faults.append("PYTHONDONTWRITEBYTECODE is not 1")\n', "        pass\n"),
    # L164, other. Caught by: IP.test_each_setting_...
    ("python_faults: PYTHONPYCACHEPREFIX set is a fault", "env/inside.py",
     '        faults.append("PYTHONPYCACHEPREFIX is set (%s): compiled files would be read from there" % environ["PYTHONPYCACHEPREFIX"])\n',
     "        pass\n"),
    # L112, return. Caught by: IP.test_a_python_that_cannot_say_its_path_is_a_fault.
    ("python_faults: a Python that cannot say its search path is a fault", "env/inside.py",
     '        return ["%s could not say its search path (%s)" % (name, exc)]\n    out = ',
     "        return []\n    out = "),
    # L127, other. Caught by: IP.test_each_setting_... (PYTHONNOUSERSITE unset).
    ("python_faults: a Python with the user's site on is a fault", "env/inside.py",
     "        faults.append(\"%s has the user's site directory on (site.ENABLE_USER_SITE)\" % name)\n", "        pass\n"),
    # L129, other. Caught by: IP.test_each_setting_... (PYTHONPYCACHEPREFIX set).
    ("python_faults: a Python with a compiled-file prefix is a fault", "env/inside.py",
     '        faults.append("%s reads compiled files from %s (sys.pycache_prefix)" % (name, prefix))\n', "        pass\n"),
    # L131, other. Caught by: IP.test_each_setting_... (PYTHONDONTWRITEBYTECODE unset).
    ("python_faults: a Python that writes compiled files is a fault", "env/inside.py",
     '        faults.append("%s writes compiled files (sys.flags.dont_write_bytecode is off)" % name)\n', "        pass\n"),
    # L136, other. Caught by: IP.test_a_relative_search_path_entry_is_a_fault_only_when_it_names_something_in_the_working_directory
    # (the image: skipped where this Python's search path has no relative entry).
    ("python_faults: a relative search path entry that names something in the working directory is a fault", "env/inside.py",
     '            faults.append("%s search path entry %r is not absolute: it is taken in whatever directory a Python starts in" % (name, entry))\n',
     "            pass\n"),
    # L140, other. Caught by: IP.test_each_setting_... (rw, rw/new).
    ("python_faults: a search path entry the user can write or make is a fault", "env/inside.py",
     '            faults.append("%s search path entry %s can be written or created by this user (%s)" % (name, entry, w))\n',
     "            pass\n"),
    # L175, member. Caught by: IP.test_what_the_loader_is_told_is_named_when_it_could_load_a_parcels_library.
    ("loader_faults: LD_PRELOAD set is a fault", "env/inside.py",
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'LOADER_NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L175, member. Caught by: IP.test_what_the_loader_is_told_...
    ("loader_faults: LD_AUDIT set is a fault", "env/inside.py",
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'LOADER_NAMED = ("LD_PRELOAD", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L186, other. Caught by: IP.test_what_the_loader_is_told_... ('' and 'lib').
    ("loader_faults: an LD_LIBRARY_PATH entry that is empty or relative is a fault", "env/inside.py",
     '            faults.append("LD_LIBRARY_PATH entry %r is not absolute (an empty or relative entry is the working directory)" % d)\n',
     "            pass\n"),
    # L190, other. Caught by: IP.test_what_the_loader_is_told_... (rw, rw/new).
    ("loader_faults: an LD_LIBRARY_PATH entry the user can write or make is a fault", "env/inside.py",
     '                faults.append("LD_LIBRARY_PATH entry %s can be written or created by this user (%s)" % (d, w))\n',
     "                pass\n"),
    # (TR9) SP1e gave it a test: test_a_directory_of_a_tools_name_is_passed_over (in tr9-names-for.json; the comment below is TR8's).
    # L198, condition. none found: no test puts a directory of a tool's name on the PATH it gives find_tool (SM has
    # the case for sim/spice.py's find).
    ("find_tool: only a file is taken for a tool", "env/inside.py",
     "if os.path.isfile(f) and os.access(f, os.X_OK):", "if os.access(f, os.X_OK):"),
    # L198, condition. Caught by: IC.test_a_tool_is_found_in_the_first_entry_that_has_it_runnable_and_is_refused_if_writable,
    # IC.test_a_tool_is_started_by_the_absolute_path_found (ro2/tool, not runnable, taken first).
    ("find_tool: only a file the user may run is taken for a tool", "env/inside.py",
     "if os.path.isfile(f) and os.access(f, os.X_OK):", "if os.path.isfile(f):"),
    # L201, return. Caught by: IC.test_a_tool_is_found_in_the_first_entry_that_has_it_runnable_and_is_refused_if_writable.
    ("find_tool: a tool the user can write is refused", "env/inside.py",
     '                return None, "is refused: %s can be written by this user (%s)" % (f, "the file itself" if w in (f, os.path.realpath(f)) else w)\n',
     "                pass\n"),
    # L212, other. Caught by: IC.test_a_tool_is_started_by_the_absolute_path_found.
    ("tool_lines: a tool is started by the absolute path found", "env/inside.py",
     "[path] + VERSION_COMMANDS[tool][1:]", "VERSION_COMMANDS[tool]"),
    # (TR9) SP1e gave it a test: test_each_fault_of_main_is_a_line_of_its_own_and_fails_the_check (in tr9-names-for.json; the comment below is TR8's).
    # L265, other. none found: IC's test of main replaces find_tool with one that always finds python3.
    ("main: no python3 on the PATH is a fault of the Python", "env/inside.py",
     'if python else ["python3 %s" % why]', "if python else []"),
    # L277, other. Caught by: IC.test_a_fault_of_python_or_of_the_loader_is_a_line_of_its_own_and_fails_the_check
    # ("NOT AS PINNED (1)" in place of (3)).
    ("main: the Python's faults are counted", "env/inside.py",
     "bad += len(faults) + len(lfaults)", "bad += len(lfaults)"),
    # L277, other. Caught by: IC.test_a_fault_of_python_or_of_the_loader_... ("(2)" in place of (3)).
    ("main: the loader's faults are counted", "env/inside.py",
     "bad += len(faults) + len(lfaults)", "bad += len(faults)"),

    # (TR9) SP1e gave it a test: test_each_fault_of_main_is_a_line_of_its_own_and_fails_the_check (in tr9-names-for.json; the comment below is TR8's).
    # ================= env/inside.py: refusals from before these rounds, in no entry until the file joins =====
    # L255, other. none found: IC's test of main gives the image's tag as env/kits.json's; no test gives another.
    ("main: an image whose version is not the one pinned fails the check", "env/inside.py",
     'image["tag"]))\n        bad += 1\n', 'image["tag"]))\n        pass\n'),
    # (TR9) SP1e gave it a test: test_each_fault_of_main_is_a_line_of_its_own_and_fails_the_check (in tr9-names-for.json; the comment below is TR8's).
    # L281, other. none found: IC's test of main gives no tools; the PATH test returns before any tool.
    ("main: a tool not found or refused fails the check", "env/inside.py",
     'print("FAIL   tool %s %s" % (tool, text))\n            bad += 1\n',
     'print("FAIL   tool %s %s" % (tool, text))\n            pass\n'),
    # (TR9) SP1e gave it a test: test_each_fault_of_main_is_a_line_of_its_own_and_fails_the_check (in tr9-names-for.json; the comment below is TR8's).
    # L288, other. none found: IC's test of main gives no kits.
    ("main: a kit not in the image fails the check", "env/inside.py",
     '(kit["id"], base))\n            bad += 1\n', '(kit["id"], base))\n            pass\n'),
    # (TR9) SP1e gave it a test: test_each_fault_of_main_is_a_line_of_its_own_and_fails_the_check (in tr9-names-for.json; the comment below is TR8's).
    # L302, other. none found: as the kit's.
    ("main: a kit with no manifest fails the check", "env/inside.py",
     '(kit["id"], kit["manifest"]))\n            bad += 1\n', '(kit["id"], kit["manifest"]))\n            pass\n'),
    # (TR9) SP1e gave it a test: test_each_fault_of_main_is_a_line_of_its_own_and_fails_the_check (in tr9-names-for.json; the comment below is TR8's).
    # L315, other. none found: as the kit's.
    ("main: a kit whose files differ from their manifest fails the check", "env/inside.py",
     "            bad += 1\n    if bad:", "            pass\n    if bad:"),
    # TR9: the one command's eighth round (OC8, seam 4c643c0), from `git diff 56194cb 4c643c0 -- gates/run` read whole
    # and set beside the lines my script found there (build/tr9/printed-a.txt). Its raises and fail() are automatic
    # (read_json's key twice, .gitignore not UTF-8, its NUL, the rule's shape, the three tries, the top .git's kind
    # changed); these are the rest. Each comment names the line, the form and the tests expected to catch it (T, P:
    # tests.test_run's TheOneCommand, ThePieces), or 'none found' with why.
    # L49, condition. The start's own look (C.4): a sys.exit before any import but sys, so no exit-code rule takes it;
    # a removal is shown all the same, since the tests start the copy's gates/run as a process of its own. Caught by:
    # T.test_the_command_refuses_a_start_from_which_a_planted_module_could_be_imported (no flags, -B).
    ("start: a start without -I is refused", "gates/run",
     "(not sys.flags.isolated or sys.pycache_prefix is not None)", "(sys.pycache_prefix is not None)"),
    # L49, condition. Caught by: T.test_the_command_refuses_a_start_... (-I with a prefix, -I -B with a prefix).
    ("start: a start with a compiled-file prefix is refused", "gates/run",
     "(not sys.flags.isolated or sys.pycache_prefix is not None)", "(not sys.flags.isolated)"),
    # L53, exit (sys.exit(2), by hand: README item 21). Caught by: T.test_the_command_refuses_a_start_... (the code 2,
    # and no "pass_lines" after the refusal).
    ("start: a refused start ends there, with exit code 2", "gates/run",
     "sys.pycache_prefix))\n    sys.exit(2)\n", "sys.pycache_prefix))\n"),
    # OC10: gates/parts, the start of a whole run in parts, its own look at its start (L29-31): a sys.exit before any
    # import but sys, as gates/run's above, so no exit-code rule takes it. Caught by (each): tests.test_parts's
    # TheStart.test_the_start_refuses_a_start_without_dash_i_or_with_a_compiled_file_prefix (-B; -I -B -X
    # pycache_prefix; no host set, so that a start that went on would print a second line).
    ("gates/parts: a start without -I is refused", "gates/parts",
     "(not sys.flags.isolated or sys.pycache_prefix is not None)", "(sys.pycache_prefix is not None)"),
    ("gates/parts: a start with a compiled-file prefix is refused", "gates/parts",
     "(not sys.flags.isolated or sys.pycache_prefix is not None)", "(not sys.flags.isolated)"),
    ("gates/parts: a refused start ends there, with exit code 2", "gates/parts",
     "nothing was run\\n\")\n    sys.exit(2)\n", "nothing was run\\n\")\n"),
    # L179, other. Caught by: P.test_a_key_given_twice_in_one_object_is_a_failure_by_name.
    ("read_json: a key given twice in one object is refused", "gates/run",
     "json.loads(read_text(path), object_pairs_hook=once)", "json.loads(read_text(path))"),
    # L230, other (A.2). Caught by: P.test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says
    # ('*.py\x0c', '\xa0*.py' and the like match a shape and are refused only here);
    # R.test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name ('*.p y', 'zz /').
    ("read_rule: a rule's name with white space or a character not printable is refused", "gates/run",
     "        directory = ending = None\n", "        pass\n"),
    # L318, other (A.4). Caught by: P.test_every_listing_of_a_run_uses_the_rules_of_its_first_listing,
    # T.test_a_gitignore_made_unreadable_during_the_run_is_named_as_changed_and_hides_nothing.
    ("tree_files: every listing of a run uses the rules of its first listing", "gates/run",
     "return walked_files(RULES_AT_START[0] if RULES_AT_START else None)", "return walked_files(None)"),
    # L1892, other (A.4). The P test above sets RULES_AT_START itself, so only a whole run shows it. Caught by:
    # T.test_a_gitignore_made_unreadable_during_the_run_is_named_as_changed_and_hides_nothing (the later listings
    # read the changed .gitignore: "is not UTF-8" said, or a .py file dropped out).
    ("main: the rules of the run's first listing are kept for every later listing", "gates/run",
     "        RULES_AT_START.append(rules)\n", "        pass\n"),
    # L1889, call (A.1, A.4; TR9 run B showed the guard of L1893 does this work now). Caught by:
    # T.test_a_listing_that_fails_after_the_first_clearing_is_a_fail_line_not_a_traceback,
    # T.test_a_gitignore_that_cannot_be_read_as_rules_stops_the_run_by_name_at_the_first_listing,
    # R.test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name (a traceback, no FAIL line).
    ("main: the rules of the first listing are read under a guard, so a .gitignore that cannot be read is a FAIL line", "gates/run",
     "rules = guard(\"the tree's list\", ignore_rules)", "rules = ignore_rules()"),
    # L1236, condition (A.3). Caught by: P.test_the_top_git_is_passed_over_only_as_a_directory_or_a_file_and_never_made_during_a_run
    # (a link, a FIFO; Linux).
    ("clear_bytecode: a top .git that is neither a directory nor a regular file is named (R1)", "gates/run",
     'if kind not in ("absent", "a directory", "a regular file"):', "if False:"),
    # L1647, other (A.3). Caught by: P.test_the_top_git_is_passed_over_only_... (absent, then a directory, then a
    # file: no FAIL without the kind noted at the first taking).
    ("note_the_tree: the top .git's kind is noted when the tree's bytes are first taken", "gates/run",
     "        TOP_GIT.append(top_git_kind())\n", "        pass\n"),
    # L1309, other (A.8: TR8's run F). Not a refusal taken out but the mend of a false one put back: removed, the
    # race is a failure again. Caught by: P.test_a_name_that_changes_kind_between_the_clearings_look_and_its_remove_is_removed_as_what_it_is_now.
    ("remove_quietly: a name made a directory since the look is removed as one", "gates/run",
     "                except IsADirectoryError:          # a directory since the look: removed as one\n                    continue\n",
     "                except IsADirectoryError:          # a directory since the look: removed as one\n                    raise\n"),
    # L1313, other (A.8). Caught by: P.test_a_name_that_changes_kind_... (the second case).
    ("remove_quietly: a name made a file since the look is removed as one", "gates/run",
     "            except NotADirectoryError:             # a file since the look: removed as one\n                continue\n",
     "            except NotADirectoryError:             # a file since the look: removed as one\n                raise\n"),
    # TR9, second part: the simulator path's mend round SP1e (seam 99b3106), surveyed by hand: the
    # pin of the .pth files and the masked one, TIED's site_faults and writable, pinned_list's new
    # refusals, probe_faults, the loader's and the simulator's named variables, can_write off POSIX, the
    # start-up file's pin at each load. Each comment names the line, the form and the tests expected to
    # catch it (classes of tests.test_env and tests.test_sim by their prefixes), or 'none found' with why.
    # ================= env/run =================
    # --- the first process's flags (ENTRY)
    # L111, flag. TIED's site_faults then says "not started with -I and -S" and every entry run ends 125. Caught by:
    # OC.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends (ENTRY compared),
    # the 13 entry tests (Linux; not root): E.test_the_watcher_gives_the_command_an_empty_input_and_its_own_exit_code,
    # E.test_the_watcher_stops_the_command_when_its_input_ends, E.test_the_entry_passes_the_commands_bytes_in_their_order_and_its_exit_code,
    # E.test_the_entrys_python3_the_command_and_what_it_starts_are_found_on_the_pinned_list_only,
    # E.test_a_python_the_command_starts_finds_no_module_site_file_or_compiled_file_put_in_the_images_places,
    # E.test_a_command_that_is_not_there_gives_127_and_says_so, E.test_no_command_at_all_gives_127_and_says_so,
    # E.test_a_command_that_is_there_and_cannot_be_run_gives_126_and_says_so,
    # E.test_the_entrys_python_is_started_with_I_and_S_and_reads_no_site_directory,
    # E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned,
    # E.test_a_process_below_the_command_cannot_put_a_byte_into_the_runs_output,
    # E.test_a_command_ended_by_a_signal_gives_128_and_the_signals_number,
    # E.test_a_process_below_the_command_cannot_hold_the_containers_input_open.
    ("ENTRY: the container's first Python is started with -S (no site directory, no .pth file, no sitecustomize)", "env/run",
     "exec python3 -I -S -B -c", "exec python3 -I -B -c"),
    # L111, flag. Caught by: as the entry above: OC.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends,
    # E.test_the_watcher_gives_the_command_an_empty_input_and_its_own_exit_code,
    # E.test_the_watcher_stops_the_command_when_its_input_ends, E.test_the_entry_passes_the_commands_bytes_in_their_order_and_its_exit_code,
    # E.test_the_entrys_python3_the_command_and_what_it_starts_are_found_on_the_pinned_list_only,
    # E.test_a_python_the_command_starts_finds_no_module_site_file_or_compiled_file_put_in_the_images_places,
    # E.test_a_command_that_is_not_there_gives_127_and_says_so, E.test_no_command_at_all_gives_127_and_says_so,
    # E.test_a_command_that_is_there_and_cannot_be_run_gives_126_and_says_so,
    # E.test_the_entrys_python_is_started_with_I_and_S_and_reads_no_site_directory,
    # E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned,
    # E.test_a_process_below_the_command_cannot_put_a_byte_into_the_runs_output,
    # E.test_a_command_ended_by_a_signal_gives_128_and_the_signals_number,
    # E.test_a_process_below_the_command_cannot_hold_the_containers_input_open (Linux; not root).
    ("ENTRY: the container's first Python is started with -I", "env/run",
     "exec python3 -I -S -B -c", "exec python3 -S -B -c"),

    # --- TIED: site_faults and its exit
    # L140, TIED. none found: every test starts TIED through ENTRY (-I -S); none starts it without them.
    ("site_faults: a first process not started with -I and -S is a fault", "env/run",
     '        faults.append("this process was not started with -I and -S")\n', "        pass\n"),
    # L141, member. Caught by: E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned
    # (the three PATH cases; Linux; not root).
    ("site_faults: each PATH entry is looked at", "env/run",
     'for var in ("PATH", "PYTHONPATH"):', 'for var in ("PYTHONPATH",):'),
    # L141, member. Caught by: E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned
    # (the three PYTHONPATH cases; Linux; not root).
    ("site_faults: each PYTHONPATH entry is looked at", "env/run",
     'for var in ("PATH", "PYTHONPATH"):', 'for var in ("PATH",):'),
    # L144, TIED. none found: in_image_script (pinned_list) refuses a relative entry before TIED is given one, and
    # no test gives TIED an environment of its own; an unset PYTHONPATH ('') is not tried either.
    ("site_faults: an entry of PATH or PYTHONPATH that is not absolute is a fault", "env/run",
     '                faults.append("%s entry %r is not absolute" % (var, d))\n', "                pass\n"),
    # L146, TIED. Caught by: E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned
    # (six cases; Linux; not root).
    ("site_faults: an entry of PATH or PYTHONPATH the user can write or make is a fault", "env/run",
     '                faults.append("%s entry %s can be written or made by this user (%s)" % (var, d, writable(d)))\n',
     "                pass\n"),
    # L150, TIED. none found: the site directories are those of the machine's python3 (root's); no test makes one
    # writable or points getsitepackages elsewhere.
    ("site_faults: a site directory the user can write or make is a fault", "env/run",
     '            faults.append("site directory %s can be written or made by this user (%s)" % (d, writable(d)))\n',
     "            pass\n"),
    # L155, flag. none found: no test puts a link named *.pth in a site directory (they are root's).
    ("site_faults: a .pth file is read without following a link", "env/run",
     "os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK", "os.O_RDONLY | os.O_NONBLOCK"),
    # L155, flag. none found: no test puts a FIFO named *.pth in a site directory.
    ("site_faults: a .pth file is read without waiting", "env/run",
     "os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK", "os.O_RDONLY | os.O_NOFOLLOW"),
    # L160, member. A .pth file there and not pinned is no longer compared. Caught by:
    # E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned ('pinned nowhere'; Linux; not root).
    ("site_faults: a .pth file there and not pinned is a fault", "env/run",
     "sorted(set(seen) | set(pinned))", "sorted(set(pinned))"),
    # L160, member. Caught by: E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned
    # ('not there, pinned 111...'; Linux; not root).
    ("site_faults: a .pth file pinned and not there is a fault", "env/run",
     "sorted(set(seen) | set(pinned))", "sorted(set(seen))"),
    # L161, TIED. Only presence is compared. Caught by:
    # E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned ('pinned 000...'; Linux; not root).
    ("site_faults: a .pth file whose bytes are not the pinned ones is a fault", "env/run",
     "if seen.get(f) != pinned.get(f):", "if (f in seen) != (f in pinned):"),
    # L166, TIED. A pin that is not JSON then ends in a traceback (exit 1), not 125 by name. Caught by:
    # E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned ('not json'; Linux; not root).
    ("TIED: a pin or a site that cannot be read is a fault by name, not a traceback", "env/run",
     'except (OSError, ValueError, IndexError, AttributeError, TypeError) as exc:\n    faults = ["it could not be looked at',
     'except () as exc:\n    faults = ["it could not be looked at'),
    # L169, TIED. The command runs though what was found is named. Caught by:
    # E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned (every case; Linux; not root).
    ("TIED: what the Pythons take not as pinned runs nothing and ends with 125", "env/run",
     '"; ".join(faults))\n    sys.exit(125)\n', '"; ".join(faults))\n    pass\n'),
    # L126, TIED. none found: the writable directory of every case is the user's own and the access check allows it.
    ("writable: what the user owns is writable (TIED)", "env/run",
     "(os.access(p, os.W_OK) or os.stat(p).st_uid == os.geteuid())", "(os.access(p, os.W_OK))"),
    # L124, TIED. none found: no case gives an entry that is a link.
    ("writable: an entry is looked at as resolved too (TIED)", "env/run",
     "for p in (os.path.abspath(path), os.path.realpath(path)):", "for p in (os.path.abspath(path),):"),
    # L131, TIED. Caught by: E.test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned
    # (rw/new, not there, under rw; Linux; not root).
    ("writable: the directories above an entry are looked at (TIED)", "env/run",
     "            p = up\n", "            break\n"),

    # --- pinned_list: the parts and an entry twice
    # L209, member. Caught by: PP.test_what_is_not_a_list_of_absolute_plain_directories_is_refused
    # ('/usr/bin/', '/', '//', '//usr/bin', '/usr//bin').
    ("pinned_list: an entry with an empty part is refused", "env/run",
     'part in ("", ".", "..")', 'part in (".", "..")'),
    # L209, member. Caught by: PP.test_what_is_not_a_list_of_absolute_plain_directories_is_refused ('/usr/./bin', '/.').
    ("pinned_list: an entry with a '.' part is refused", "env/run",
     'part in ("", ".", "..")', 'part in ("", "..")'),
    # L211, condition. Caught by: PP.test_what_is_not_a_list_of_absolute_plain_directories_is_refused (an entry twice,
    # next to itself and apart).
    ("pinned_list: an entry given twice is refused", "env/run",
     "    if len(set(value)) != len(value):\n        return None\n", "    if False:\n        return None\n"),

    # --- in_image_script: PYTHONSAFEPATH
    # L231, words. Caught by: PP.test_the_pinned_list_is_set_before_the_entry,
    # OC.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends.
    ("in_image_script: PYTHONSAFEPATH=1 is set", "env/run",
     "PYTHONSAFEPATH=1; export PYTHONSAFEPATH; ", ""),

    # --- pinned_site: env/kits.json's "site"
    # L243, condition. None then raises AttributeError in docker. Caught by:
    # PP.test_docker_refuses_when_env_kits_json_pins_no_site_and_starts_nothing (None, [], 'x').
    ("pinned_site: a site that is not an object is refused", "env/run",
     'if not isinstance(value, dict) or not isinstance(value.get("pth"), dict)', 'if not isinstance(value.get("pth"), dict)'),
    # L243, condition. Caught by: PP.test_docker_refuses_when_env_kits_json_pins_no_site_and_starts_nothing
    # ({"masked": []}, "pth" a list).
    ("pinned_site: a pth that is not an object is refused", "env/run",
     ' or not isinstance(value.get("pth"), dict) or not isinstance(value.get("masked"), list):',
     ' or not isinstance(value.get("masked"), list):'),
    # L243, condition. Caught by: PP.test_docker_refuses_when_env_kits_json_pins_no_site_and_starts_nothing
    # ({"pth": {}}, "masked" an object).
    ("pinned_site: a masked that is not a list is refused", "env/run",
     ' or not isinstance(value.get("masked"), list):', ":"),
    # L247, condition. Caught by: PP.test_docker_refuses_when_env_kits_json_pins_no_site_and_starts_nothing
    # ('s/a.pth', '/s/a b.pth', '/s//a.pth').
    ("pinned_site: a .pth name pinned_list would not take is refused", "env/run",
     "if pinned_list([name]) is None or not isinstance(digest, str)", "if not isinstance(digest, str)"),
    # L247, condition. len(None) then raises TypeError in docker. Caught by:
    # PP.test_docker_refuses_when_env_kits_json_pins_no_site_and_starts_nothing (a hash None).
    ("pinned_site: a hash that is not a string is refused", "env/run",
     " or not isinstance(digest, str) or len(digest) != 64", " or len(digest) != 64"),
    # L247, condition. Caught by: PP.test_docker_refuses_when_env_kits_json_pins_no_site_and_starts_nothing (63 characters).
    ("pinned_site: a hash not 64 characters long is refused", "env/run",
     " or len(digest) != 64 or not set(digest) <= HEX:", " or not set(digest) <= HEX:"),
    # L247, condition. Caught by: PP.test_docker_refuses_when_env_kits_json_pins_no_site_and_starts_nothing
    # (upper case, 'g' * 64).
    ("pinned_site: a hash not of lower-case hexadecimal digits is refused", "env/run",
     " or not set(digest) <= HEX:", ":"),
    # L250, condition. none found: the test's [None] is refused all the same by the pin's comparison (pth.get(None)
    # is not the empty hash); a name that cannot be hashed (a list) would then raise TypeError, and no case gives one.
    ("pinned_site: a masked name that is not a string is refused", "env/run",
     "if not isinstance(name, str) or pth.get(name) != hashlib", "if pth.get(name) != hashlib"),
    # L250, condition. Caught by: PP.test_docker_refuses_when_env_kits_json_pins_no_site_and_starts_nothing (masked not
    # pinned; masked pinned as another hash).
    ("pinned_site: a masked file not pinned as empty is refused", "env/run",
     ' or pth.get(name) != hashlib.sha256(b"").hexdigest():', ":"),

    # --- docker: the masks
    # L343, other. Caught by: OC.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends (mounts).
    ("docker: each masked .pth file has /dev/null put over it", "env/run",
     '        cmd += ["-v", "/dev/null:%s:ro" % name]\n', "        pass\n"),
    # L343, words. Caught by: OC.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends.
    ("docker: the mask is read-only", "env/run",
     '"/dev/null:%s:ro" % name', '"/dev/null:%s" % name'),

    # ================= env/inside.py =================
    # L55, condition. Off POSIX can_write then raises AttributeError. Caught by:
    # IW.test_without_an_owners_id_only_the_access_check_counts.
    ("can_write: off POSIX only the access check counts (env/inside.py)", "env/inside.py",
     '    if not hasattr(os, "geteuid"):      # off POSIX there is no owner\'s id to compare: only the access check counts\n        return False\n',
     ""),
    # L162, other. Caught by: IP.test_each_setting_that_would_let_a_parcels_module_be_loaded_is_named (PYTHONSAFEPATH unset).
    ("python_faults: PYTHONSAFEPATH not 1 is a fault", "env/inside.py",
     '        faults.append("PYTHONSAFEPATH is not 1, so a Python started without -I puts the working directory on its path")\n',
     "        pass\n"),
    # L165, member. Caught by: IP.test_a_python_that_cannot_say_its_path_is_a_fault (two faults, the first without -I),
    # IP.test_each_setting_that_would_let_a_parcels_module_be_loaded_is_named (the probe's lines without -I).
    ("python_faults: the Python is asked without -I", "env/inside.py",
     "for argv in ([python], [python, \"-I\"]):", "for argv in ([python, \"-I\"],):"),
    # L165, member. Caught by: IP.test_a_python_that_cannot_say_its_path_is_a_fault (two faults, the second with -I).
    ("python_faults: the Python is asked with -I too", "env/inside.py",
     "for argv in ([python], [python, \"-I\"]):", "for argv in ([python],):"),
    # L114, condition. Caught by: IP.test_what_a_probe_says_is_taken_only_from_one_line_and_an_exit_code_of_0 (exit 1, exit 2).
    ("probe_faults: an exit code other than 0 is a fault", "env/inside.py",
     '    if p.returncode != 0:\n        return ["%s ended', '    if False:\n        return ["%s ended'),
    # L116, member. Caught by: IP.test_what_a_probe_says_is_taken_only_from_one_line_and_an_exit_code_of_0 (two lines,
    # 'x' then the line, nothing: "could not say" in place of "said more").
    ("probe_faults: more or fewer than one line is a fault", "env/inside.py",
     "if len(out.splitlines()) != 1 or p.stderr:", "if p.stderr:"),
    # L116, member. Caught by: IP.test_what_a_probe_says_is_taken_only_from_one_line_and_an_exit_code_of_0 ('w' on stderr).
    ("probe_faults: anything on the error output is a fault", "env/inside.py",
     "if len(out.splitlines()) != 1 or p.stderr:", "if len(out.splitlines()) != 1:"),
    # L121, member. none found: the test's (5, ...) is refused all the same (all() over 5 raises TypeError, caught);
    # a string or a dict of names would pass ("/" as the path: one entry, '/', root's: no fault), and no case gives one.
    ("probe_faults: a search path that is not a list is a fault", "env/inside.py",
     "if not isinstance(path, list) or not all(", "if not all("),
    # L121, member. os.path.isabs(5) then raises TypeError outside the try. Caught by:
    # IP.test_what_a_probe_says_is_taken_only_from_one_line_and_an_exit_code_of_0 ('([5], ...)').
    ("probe_faults: a search path entry that is not a string is a fault", "env/inside.py",
     "if not isinstance(path, list) or not all(isinstance(e, str) for e in path):", "if not isinstance(path, list):"),
    # L123, member. Caught by: IP.test_what_a_probe_says_is_taken_only_from_one_line_and_an_exit_code_of_0
    # ('(1, 2)' and '(5, ...)' raise ValueError out of probe_faults).
    ("probe_faults: a line that does not unpack into five, or names no list, is a fault by name (ValueError)", "env/inside.py",
     "except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError) as exc:",
     "except (SyntaxError, TypeError, MemoryError, RecursionError) as exc:"),
    # L123, member. none found (TR9 run G2: SURVIVED under IP.test_what_a_probe_says_is_taken_only_from_one_line_and_an_
    # exit_code_of_0): its 'not python' is no SyntaxError to literal_eval (it parses, and is refused as a malformed
    # node, a ValueError); no case of that test is a line that does not parse.
    ("probe_faults: a line that is not a literal is a fault by name (SyntaxError)", "env/inside.py",
     "except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError) as exc:",
     "except (ValueError, TypeError, MemoryError, RecursionError) as exc:"),
    # L123, member. Caught by: IP.test_what_a_probe_says_is_taken_only_from_one_line_and_an_exit_code_of_0 ('None', '5').
    ("probe_faults: a literal that cannot be unpacked is a fault by name (TypeError)", "env/inside.py",
     "except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError) as exc:",
     "except (ValueError, SyntaxError, MemoryError, RecursionError) as exc:"),
    # L123, member. MemoryError and RecursionError together (no case names either: one entry). none found: no case
    # gives a line nested deep enough or large enough.
    ("probe_faults: a line too large or too deep to read is a fault by name (MemoryError, RecursionError)", "env/inside.py",
     "except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError) as exc:",
     "except (ValueError, SyntaxError, TypeError) as exc:"),
    # L124, return. The parse's return (the start's is REQUOTED above). Caught by:
    # IP.test_what_a_probe_says_is_taken_only_from_one_line_and_an_exit_code_of_0 (each of the six lines that are no 5-tuple).
    ("probe_faults: a line that is not the five-tuple is a fault", "env/inside.py",
     '        return ["%s could not say its search path (%s)" % (name, exc)]\n    faults = []',
     "        return []\n    faults = []"),
    # L133, other. Caught by: IP.test_each_setting_that_would_let_a_parcels_module_be_loaded_is_named (PYTHONSAFEPATH unset),
    # IP.test_a_relative_search_path_entry_is_a_fault_whatever_stands_in_the_working_directory (safe False).
    ("probe_faults: safe_path off is a fault", "env/inside.py",
     "        faults.append(\"%s puts the script's directory or the working directory on its search path (sys.flags.safe_path is off)\" % name)\n",
     "        pass\n"),
    # L134, other. The first entry is passed over again, as before SP1e. Caught by:
    # IP.test_a_relative_search_path_entry_is_a_fault_whatever_stands_in_the_working_directory (the name first),
    # IP.test_each_setting_that_would_let_a_parcels_module_be_loaded_is_named (PYTHONSAFEPATH unset: '' is first).
    ("probe_faults: the first search path entry is held too", "env/inside.py",
     "    for entry in path:\n", "    for entry in path[1:]:\n"),
    # L175, member (6 entries). Caught by: IP.test_what_the_loader_is_told_is_named_when_it_could_load_a_parcels_library,
    # IC.test_a_fault_of_python_or_of_the_loader_is_a_line_of_its_own_and_fails_the_check.
    ("loader_faults: GCONV_PATH set is a fault", "env/inside.py",
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L175, member. Caught by: IP.test_what_the_loader_is_told_is_named_when_it_could_load_a_parcels_library,
    # IC.test_a_fault_of_python_or_of_the_loader_is_a_line_of_its_own_and_fails_the_check.
    ("loader_faults: LOCPATH set is a fault", "env/inside.py",
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L175, member. Caught by: IP.test_what_the_loader_is_told_is_named_when_it_could_load_a_parcels_library,
    # IC.test_a_fault_of_python_or_of_the_loader_is_a_line_of_its_own_and_fails_the_check.
    ("loader_faults: NLSPATH set is a fault", "env/inside.py",
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L175, member. Caught by: IP.test_what_the_loader_is_told_is_named_when_it_could_load_a_parcels_library,
    # IC.test_a_fault_of_python_or_of_the_loader_is_a_line_of_its_own_and_fails_the_check.
    ("loader_faults: TZDIR set is a fault", "env/inside.py",
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L175, member. Caught by: IP.test_what_the_loader_is_told_is_named_when_it_could_load_a_parcels_library,
    # IC.test_a_fault_of_python_or_of_the_loader_is_a_line_of_its_own_and_fails_the_check.
    ("loader_faults: HOSTALIASES set is a fault", "env/inside.py",
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "OMP_TOOL_LIBRARIES")'),
    # L175, member. Caught by: IP.test_what_the_loader_is_told_is_named_when_it_could_load_a_parcels_library,
    # IC.test_a_fault_of_python_or_of_the_loader_is_a_line_of_its_own_and_fails_the_check.
    ("loader_faults: OMP_TOOL_LIBRARIES set is a fault", "env/inside.py",
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'LOADER_NAMED = ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES")'),

    # ================= sim/spice.py =================
    # L106, condition. Caught by: IW.test_without_an_owners_id_only_the_access_check_counts (it loops over both modules).
    ("can_write: off POSIX only the access check counts (sim/spice.py)", "sim/spice.py",
     '    if not hasattr(os, "geteuid"):      # off POSIX there is no owner\'s id to compare: only the access check counts\n        return False\n',
     ""),
    # L189, member (5 entries). Caught by: SM.test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name.
    ("simulator: LOCPATH set is refused", "sim/spice.py",
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L189, member. Caught by: SM.test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name.
    ("simulator: NLSPATH set is refused", "sim/spice.py",
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L189, member. Caught by: SM.test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name.
    ("simulator: TZDIR set is refused", "sim/spice.py",
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "HOSTALIASES", "OMP_TOOL_LIBRARIES")'),
    # L189, member. Caught by: SM.test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name.
    ("simulator: HOSTALIASES set is refused", "sim/spice.py",
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "OMP_TOOL_LIBRARIES")'),
    # L189, member. Caught by: SM.test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name.
    ("simulator: OMP_TOOL_LIBRARIES set is refused", "sim/spice.py",
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")',
     'NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES")'),
    # L178, condition. No file is ever a fault; INIT_FAULTS is always empty. Caught by:
    # AP.test_a_start_up_file_that_is_not_the_pinned_one_is_left_out_at_the_load_and_named,
    # AI.test_a_marker_a_parcels_process_appended_to_the_home_start_up_file_is_refused_at_the_next_load (the image).
    ("read_inits: a start-up file whose sha256 is not the pinned one is a fault", "sim/spice.py",
     "        if h != pins.get(kit):\n", "        if False:\n"),
    # L180, other. The faulted file is taken into INITS as well (run() still refuses it first, by INIT_FAULTS).
    # Caught by: AP.test_a_start_up_file_that_is_not_the_pinned_one_is_left_out_at_the_load_and_named (got compared).
    ("read_inits: a start-up file that is not the pinned one is left out of the texts", "sim/spice.py",
     "        else:\n            got[path] = text\n", "        got[path] = text\n"),
    # L383, other. Section D: the code is as it was at 4c643c0 (no line of it changed); SP1e's tests now hold it.
    # Caught by: AP.test_a_file_the_deck_does_not_account_for_after_the_run_is_refused_and_one_it_names_is_kept
    # (a byte changed at 0 and at -2 of deck.spice and of .spiceinit).
    ("run: a deck or start-up file changed during the run is named though its length is the same", "sim/spice.py",
     "if f.read() != text:", "if len(f.read()) != len(text):"),
    # L417, other. The key is made before float(), as before SP1e: a line that holds no number then leaves an empty
    # list, and the result is an IndexError, not "no measurement named". Caught by:
    # ME.test_a_line_of_a_measurements_form_that_holds_no_number_is_no_measurement.
    ("measures_of: a line of a measurement's form that holds no number is passed over whole", "sim/spice.py",
     "                value = float(m.group(2))\n",
     "                found.setdefault(m.group(1).lower(), [])\n                value = float(m.group(2))\n"),

    # SI1: a stand-in as a control: its entry's key, the marker in what its gate prints, the warnings of a run, of
    # a part and of the join; since SI2 the same lines hold a control judged at a looser line. Each comment
    # names the line where the quote starts and the tests that catch the removal (V, VP, VB: tests.test_run's
    # StandIns, StandInsInParts, StandInsOfBothKinds); each removal was made once and those tests alone run, and
    # each of them failed by an assertion.
    # L242. Caught by: V.test_a_stand_in_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs.
    ("said_of: a key's value that is no string is no sentence", "gates/run",
     'return said if isinstance(said, str) and said.strip() and said.splitlines() == [said] else None',
     'return said if not isinstance(said, str) or said.strip() and said.splitlines() == [said] else None'),
    # L242. Caught by: V.test_a_stand_in_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs.
    ("said_of: a key's value that is blank is no sentence", "gates/run",
     'return said if isinstance(said, str) and said.strip() and said.splitlines() == [said] else None',
     'return said if isinstance(said, str) and said.splitlines() == [said] else None'),
    # L242. Caught by: V.test_a_stand_in_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs.
    ("said_of: a key's value of more than one line is no sentence", "gates/run",
     'return said if isinstance(said, str) and said.strip() and said.splitlines() == [said] else None',
     'return said if isinstance(said, str) and said.strip() else None'),
    # L996. Caught by: V.test_a_stand_in_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs.
    ("registry_faults: a key whose value is no sentence is a fault", "gates/run",
     '                if k.key in c and said_of(k, c) is None:\n',
     '                if False:\n'),
    # L248. Caught by: V.test_the_marker_is_these_words_in_this_spelling_and_an_entry_without_it_or_it_without_an_entry_is_a_fault
    # and V.test_a_kept_run_with_the_marker_and_an_entry_without_a_stand_in_fail_in_every_run.
    ("mark_fault: the marker with no key in the entry is a fault", "gates/run",
     'if kind.mark in text and kind.key not in c:',
     'if False:'),
    # L251. Caught by: V.test_the_marker_is_these_words_in_this_spelling_and_an_entry_without_it_or_it_without_an_entry_is_a_fault
    # and V.test_an_entry_with_a_stand_in_and_a_kept_run_without_the_marker_fail_in_every_run.
    ("mark_fault: a key in the entry with no marker is a fault", "gates/run",
     'if kind.key in c and kind.mark not in text:',
     'if False:'),
    # L1035. Caught by: V.test_a_kept_run_with_the_marker_and_an_entry_without_a_stand_in_fail_in_every_run
    # and V.test_an_entry_with_a_stand_in_and_a_kept_run_without_the_marker_fail_in_every_run.
    ("check_controls: every kept run is held to its entry for the markers", "gates/run",
     '        bad += check_marks(p, what, c)\n',
     ''),
    # L1035. Caught by: V.test_a_kept_run_with_the_marker_and_an_entry_without_a_stand_in_fail_in_every_run
    # and V.test_an_entry_with_a_stand_in_and_a_kept_run_without_the_marker_fail_in_every_run.
    ("check_controls: a kept run and an entry that do not agree withhold the registry's ok", "gates/run",
     '        bad += check_marks(p, what, c)\n',
     '        check_marks(p, what, c)\n'),
    # L1035. Caught by: V.test_a_control_that_must_fail_and_one_whose_must_is_neither_word_are_held_to_the_marker_too.
    ("check_controls: a control whose must is neither word is held to the markers too", "gates/run",
     '        bad += check_marks(p, what, c)\n',
     '        bad += check_marks(p, what, c) if c.get("must") in ("pass", "fail") else 0\n'),
    # L1035. Caught by: V.test_a_control_that_must_fail_and_one_whose_must_is_neither_word_are_held_to_the_marker_too.
    ("check_controls: a control that must fail is held to the markers too", "gates/run",
     '        bad += check_marks(p, what, c)\n',
     '        bad += check_marks(p, what, c) if c.get("must") != "fail" else 0\n'),
    # L1846. Caught by: V.test_what_the_gate_prints_now_is_held_to_its_entry_whatever_its_verdict.
    ("controls_of: what the gate prints now is held to its entry for the markers", "gates/run",
     'for why in mark_faults(c, text) if text else []:',
     'for why in []:'),
    # L1846. Caught by: V.test_what_the_gate_prints_now_is_held_to_its_entry_whatever_its_verdict.
    ("controls_of: what a gate that reached no verdict printed is held to its entry too", "gates/run",
     'for why in mark_faults(c, text) if text else []:',
     'for why in mark_faults(c, text) if verdict in ("passed", "not passed") else []:'),
    # L1846. Caught by: V.test_what_the_gate_prints_now_is_held_to_its_entry_whatever_its_verdict.
    ("controls_of: a gate that printed nothing is not said to lack a marker", "gates/run",
     'for why in mark_faults(c, text) if text else []:',
     'for why in mark_faults(c, text):'),
    # L1846. Caught by: V.test_a_control_that_was_refused_and_had_printed_is_held_to_its_entry_too.
    ("controls_of: a control that was refused and had printed is held to its entry too", "gates/run",
     'for why in mark_faults(c, text) if text else []:',
     'for why in mark_faults(c, text) if text and verdict != "refused" else []:'),
    # L248. Caught by: V.test_the_marker_is_these_words_in_this_spelling_and_an_entry_without_it_or_it_without_an_entry_is_a_fault.
    ("mark_fault: the words in another case are no marker", "gates/run",
     'if kind.mark in text and kind.key not in c:',
     'if kind.mark.lower() in text.lower() and kind.key not in c:'),
    # L1950. Caught by: V.test_a_gate_that_passes_on_its_parcels_work_and_prints_the_marker_there_is_a_failure_whatever_the_entries_say
    # and VB.test_a_stand_in_that_passes_on_the_parcels_work_fails_the_whole_run_its_part_and_their_join.
    ("run_gates: a gate that passes on its parcel's work and prints a marker there does not pass", "gates/run",
     '        if verdict == "passed" and printed:\n',
     '        if False:\n'),
    # L1950. Caught by: V.test_a_gate_that_passes_on_its_parcels_work_and_prints_the_marker_there_is_a_failure_whatever_the_entries_say.
    ("run_gates: a marker on the parcel's work adds nothing to a verdict of not passed", "gates/run",
     '        if verdict == "passed" and printed:\n',
     '        if printed:\n'),
    # L2712. Caught by: VB.test_a_part_that_says_a_gate_passes_which_printed_the_marker_on_its_parcels_work_is_a_failure_by_name.
    ("join: a part that says a gate passes which printed a marker on its parcel's work is a failure", "gates/run",
     'for why in marks_passed(q):',
     'for why in []:'),
    # L2588. Caught by: VB.test_a_stand_in_that_passes_on_the_parcels_work_fails_the_whole_run_its_part_and_their_join.
    ("marks_passed: a gate that a part says failed is not named again", "gates/run",
     '        if lines and lines[-1] == "ok    %s passes" % u.replace(":", " ", 1):\n',
     '        if lines:\n'),
    # L1859. Caught by: V.test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning.
    ("controls_of: a warned control is warned of after its control's line", "gates/run",
     '        for line in warnings_after(p, i, c):\n            write(',
     '        for line in []:\n            write('),
    # L1859. Caught by: V.test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning.
    ("controls_of: a warned control that must fail is warned of after its control's line too", "gates/run",
     '        for line in warnings_after(p, i, c):\n            write(',
     '        for line in warnings_after(p, i, c) if c["must"] == "pass" else []:\n            write('),
    # L2891. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named.
    ("main: a warned control is warned of where the registry is checked", "gates/run",
     '    for s in warned():\n        write(',
     '    for s in []:\n        write('),
    # L2891. Caught by: V.test_a_registry_check_that_stopped_still_warns_at_the_start_and_at_the_end.
    ("main: a warned control is warned of at the start also where the registry's check stopped", "gates/run",
     '    for s in warned():\n        write(',
     '    for s in warned() if reg is not None else []:\n        write('),
    # L287. Caught by: V.test_a_gate_whose_only_stand_in_must_fail_is_in_no_block_and_no_last_line
    # and V.test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning.
    ("warned: only a control that must pass is said in every run", "gates/run",
     'if said_of(k, c) is not None and c.get("must") in musts]',
     'if said_of(k, c) is not None]'),
    # L332. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named
    # and V.test_a_run_that_stops_before_the_registry_is_checked_still_ends_with_the_block_and_the_gate_named.
    ("last_lines: the block stands above the last line", "gates/run",
     'return warning_block() + [line[:-1]',
     'return [line[:-1]'),
    # L332. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named.
    ("last_lines: a last line with a count of notes names the gates", "gates/run",
     'line[:-1] + "; " + said + ")" if line.endswith(" notes)") else "%s (%s)" % (line, said)',
     'line if line.endswith(" notes)") else "%s (%s)" % (line, said)'),
    # L332. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named
    # and V.test_a_run_that_stops_before_the_registry_is_checked_still_ends_with_the_block_and_the_gate_named.
    ("last_lines: a last line with a count of failures names the gates", "gates/run",
     'line[:-1] + "; " + said + ")" if line.endswith(" notes)") else "%s (%s)" % (line, said)',
     'line[:-1] + "; " + said + ")" if line.endswith(" notes)") else line'),
    # L330. Caught by: V.test_no_word_of_a_stand_in_is_said_where_no_control_is_one.
    ("last_lines: nothing is said where no gate passes a warned control", "gates/run",
     '    if said is None:\n        return [line]\n',
     ''),
    # L306. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named.
    ("warning_block: it says what such a control shows and does not", "gates/run",
     'for l in (warning(k, p, i, c), k.shows)]',
     'for l in (warning(k, p, i, c),)]'),
    # L307. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named.
    ("warning_block: it is set off by its edges", "gates/run",
     'return [EDGE] + lines + [EDGE] if lines else []',
     'return lines'),
    # L320. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all
    # and VB.test_the_run_and_each_part_name_the_gates_of_both_kinds_in_the_registrys_order.
    ("warned_gates: a gate with another control that must pass is not said to have only controls of the kind", "gates/run",
     '(every if all(k.key in c for c in passing) else some)',
     'every'),
    # L320. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("warned_gates: a control whose key is malformed is not said to have none", "gates/run",
     'all(k.key in c for c in passing)',
     'all(said_of(k, c) is not None for c in passing)'),
    # L321. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all
    # and VB.test_the_run_and_each_part_name_the_gates_of_both_kinds_in_the_registrys_order.
    ("warned_gates: the gates are named in the registry's order", "gates/run",
     '"S", what, ", ".join(ids))',
     '"S", what, ", ".join(sorted(ids)))'),
    # L320. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("warned_gates: a gate's name is said in ASCII", "gates/run",
     '.append(in_ascii("%s" % (p.get("id"),)))',
     '.append(shown("%s" % (p.get("id"),)))'),
    # L318. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all
    # and V.test_a_gate_whose_only_stand_in_must_fail_is_in_no_block_and_no_last_line.
    ("warned_gates: a control that must fail does not count as passing", "gates/run",
     'passing = [c for _, c in controls if c.get("must") == "pass"]',
     'passing = [c for _, c in controls]'),
    # L294. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("warning: a control with no name is named by its place", "gates/run",
     'if isinstance(name, str) and name.strip() else "#%d" % (i + 1),',
     'if True else "#%d" % (i + 1),'),
    # L293. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("warning: a character that is not printable is written out", "gates/run",
     'return in_ascii("%s: gate %s, control %s, which must %s: %s"',
     'return ("%s: gate %s, control %s, which must %s: %s"'),
    # L293. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all
    # and VB.test_a_sentence_with_letters_outside_ascii_is_printed_the_same_on_a_stream_that_has_none.
    ("warning: a letter outside ASCII is written out", "gates/run",
     'return in_ascii("%s: gate %s, control %s, which must %s: %s"',
     'return shown("%s: gate %s, control %s, which must %s: %s"'),
    # L253. Caught by: V.test_the_marker_is_these_words_in_this_spelling_and_an_entry_without_it_or_it_without_an_entry_is_a_fault.
    ("mark_fault: the sentence is quoted in ASCII", "gates/run",
     'in_ascii("%s" % (c[kind.key],))',
     '"%s" % (c[kind.key],)'),
    # L997. Caught by: V.test_a_stand_in_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs.
    ("registry_faults: a key refused is quoted in ASCII", "gates/run",
     'its %s is %a; it is a sentence',
     'its %s is %r; it is a sentence'),
    # L272. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("registered_controls: no registry read is no warned control", "gates/run",
     'reg = REGISTRY[0] if REGISTRY else None',
     'reg = REGISTRY[0]'),
    # L273. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("registered_controls: a registry that is no object is passed over", "gates/run",
     'registered = reg.get("registered") if isinstance(reg, dict) else None\n    out = []',
     'registered = reg.get("registered") if reg is not None else None\n    out = []'),
    # L275. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("registered_controls: a list of parcels that is none is passed over", "gates/run",
     'for p in registered if isinstance(registered, list) else []:\n        controls',
     'for p in registered:\n        controls'),
    # L276. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("registered_controls: a parcel that is no object is passed over", "gates/run",
     'controls = p.get("controls") if isinstance(p, dict) else None',
     'controls = p.get("controls")'),
    # L277. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("registered_controls: controls that are no list are passed over", "gates/run",
     '        if isinstance(controls, list):\n            out.append((p, ',
     '        if True:\n            out.append((p, '),
    # L278. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("registered_controls: a control that is no object is passed over", "gates/run",
     'for i, c in enumerate(controls) if isinstance(c, dict)]))',
     'for i, c in enumerate(controls)]))'),
    # L278. Caught by: V.test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all.
    ("registered_controls: an entry that is no object keeps its place in the count", "gates/run",
     'for i, c in enumerate(controls) if isinstance(c, dict)]))',
     'for i, c in enumerate([c for c in controls if isinstance(c, dict)])]))'),
    # L2860. Caught by: V.test_a_run_that_stops_before_the_registry_is_checked_still_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("main: the last line after a clearing that failed names a warned control", "gates/run",
     'fail("before anything was run: %s" % exc)\n        print("")\n        say_last(',
     'fail("before anything was run: %s" % exc)\n        print("")\n        print('),
    # L2870. Caught by: V.test_a_run_that_stops_before_the_registry_is_checked_still_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("main: the last line after a registry refused names a warned control", "gates/run",
     'fail("before anything was run: %s" % f)\n        print("")\n        say_last(',
     'fail("before anything was run: %s" % f)\n        print("")\n        print('),
    # L2879. Caught by: V.test_a_run_that_stops_before_the_registry_is_checked_still_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("main: the last line after a tree that cannot be listed names a warned control", "gates/run",
     '    if files is None:\n        print("")\n        say_last(',
     '    if files is None:\n        print("")\n        print('),
    # L2918. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("main: a whole run's 'N FAILED' names a warned control", "gates/run",
     'shown(gates_named(not_run))))\n    if FAILS:\n        say_last(',
     'shown(gates_named(not_run))))\n    if FAILS:\n        print('),
    # L2923. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("main: the last line of a part run of some controls without the tests names a warned control", "gates/run",
     'say_last("part run (the tests were not run; the',
     'print("part run (the tests were not run; the'),
    # L2927. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("main: the last line of a part run without the tests names a warned control", "gates/run",
     'say_last("part run (the tests were not run): ',
     'print("part run (the tests were not run): '),
    # L2930. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("main: the last line of a part run of some controls names a warned control", "gates/run",
     'say_last("part run (the controls of ',
     'print("part run (the controls of '),
    # L2932. Caught by: V.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("main: the last line of a pass names a warned control", "gates/run",
     'say_last("all checks passed',
     'print("all checks passed'),
    # L2396. Caught by: VP.test_a_part_that_failed_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("end_of_part: a failed part's last line names a warned control", "gates/run",
     '    print("")\n    if FAILS:\n        say_last(',
     '    print("")\n    if FAILS:\n        print('),
    # L2400. Caught by: VP.test_each_part_warns_at_its_start_and_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("end_of_part: a part's last line names a warned control", "gates/run",
     'say_last("part run (a part of',
     'print("part run (a part of'),
    # L2784. Caught by: VP.test_the_joined_run_is_the_serial_run_with_the_same_warnings_and_the_same_last_line
    # and VP.test_a_join_that_cannot_read_its_own_tree_ends_with_the_block_and_the_gate_named
    # and V.test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins.
    ("join_ends: the join's last line names a warned control", "gates/run",
     'out += last_lines("%d FAILED" % (len(named) + fails) if code else "all checks passed (%d notes)" % notes)',
     'out += ["%d FAILED" % (len(named) + fails) if code else "all checks passed (%d notes)" % notes]'),
    # L2665. Caught by: VP.test_the_joined_run_is_the_serial_run_with_the_same_warnings_and_the_same_last_line
    # and VP.test_a_join_that_cannot_read_its_own_tree_ends_with_the_block_and_the_gate_named.
    ("join: what its own tree's registry says of warned controls is what is owed", "gates/run",
     '        REGISTRY[:] = [reg]  ',
     '        pass  '),
    # L2710. Caught by: VP.test_a_part_that_lacks_the_warning_of_the_start_is_a_failure_by_name
    # and VP.test_a_part_that_lacks_the_warning_at_a_controls_line_is_a_failure_by_name
    # and VP.test_a_part_that_lacks_the_block_or_a_line_of_it_is_a_failure_by_name
    # and VP.test_a_part_whose_last_line_does_not_name_the_gate_or_names_another_is_a_failure_by_name.
    ("join: each part is held to the warnings it owes", "gates/run",
     'for why in warnings_not_said(q):',
     'for why in []:'),
    # L2568. Caught by: VP.test_a_part_that_lacks_the_warning_of_the_start_is_a_failure_by_name
    # and VP.test_parts_that_warn_of_a_stand_in_the_joins_tree_does_not_have_fail_by_name.
    ("warnings_not_said: a part owes the warnings among the start's lines", "gates/run",
     '        if got != owed:\n',
     '        if got != owed and "start" not in where:\n'),
    # L2568. Caught by: VP.test_a_part_that_lacks_the_block_or_a_line_of_it_is_a_failure_by_name
    # and VP.test_parts_that_warn_of_a_stand_in_the_joins_tree_does_not_have_fail_by_name.
    ("warnings_not_said: a part owes the block above its last line", "gates/run",
     '        if got != owed:\n',
     '        if got != owed and "above" not in where:\n'),
    # L2568. Caught by: VP.test_a_part_whose_last_line_does_not_name_the_gate_or_names_another_is_a_failure_by_name
    # and VP.test_parts_that_warn_of_a_stand_in_the_joins_tree_does_not_have_fail_by_name.
    ("warnings_not_said: a part owes the gates named in its last line", "gates/run",
     '        if got != owed:\n',
     '        if got != owed and "in its" not in where:\n'),
    # L2568. Caught by: VP.test_parts_that_warn_of_a_stand_in_the_joins_tree_does_not_have_fail_by_name.
    ("warnings_not_said: a part that says more than it owes is a failure", "gates/run",
     '        if got != owed:\n',
     '        if got != owed and owed:\n'),
    # L2575. Caught by: VP.test_a_part_that_lacks_the_warning_at_a_controls_line_is_a_failure_by_name.
    ("warnings_not_said: a part owes the warning after a control's line", "gates/run",
     '        if mark in lines and upto not in',
     '        if False and upto not in'),
    # L2575. Caught by: VP.test_a_part_whose_warning_stands_elsewhere_in_its_controls_unit_is_a_failure_by_name.
    ("warnings_not_said: the warning stands directly after its control's line", "gates/run",
     'upto not in [lines[at:at + len(upto)] for at in range(len(lines))]',
     'upto[-1] not in lines'),
    # L2564. Caught by: VP.test_a_line_of_the_start_that_quotes_the_marker_is_no_warning.
    ("warnings_not_said: a line of the start that quotes the marker is no warning", "gates/run",
     'if l.startswith(MARKS)]',
     'if any(m in l for m in MARKS)]'),
    # L2571. Caught by: VP.test_a_part_that_lacks_the_warning_at_a_controls_line_is_a_failure_by_name.
    ("warnings_not_said: a part owes it after the line of a control that must fail too", "gates/run",
     'for k, p, i, c in warned(("pass", "fail")):',
     'for k, p, i, c in warned():'),
    # L2632. Caught by: VP.test_the_joined_run_is_the_serial_run_with_the_same_warnings_and_the_same_last_line.
    ("passes_as: a warned control's warnings stand between its control's two ok lines", "gates/run",
     'want = ([control_passed_line(i, c)] + warnings_after(p, n, c)',
     'want = ([control_passed_line(i, c)] + []'),
    # L2492. Caught by: VP.test_the_joined_run_is_the_serial_run_with_the_same_warnings_and_the_same_last_line.
    ("whole_part: a block above a part's last line is read as one", "gates/run",
     'return edges[-2] if len(edges) > 1 else j',
     'return j'),
    # L2492. Caught by: VB.test_the_join_is_the_serial_run_where_a_gate_prints_the_blocks_edge_itself.
    ("block_begins: a line of a gate's own that is the block's edge does not begin the block", "gates/run",
     'return edges[-2] if len(edges) > 1 else j',
     'return edges[0] if len(edges) > 1 else j'),
    # L2504. Caught by: VP.test_a_block_with_no_blank_line_above_it_is_no_whole_parts_output.
    ("whole_part: a block stands under a blank line", "gates/run",
     'if b > 2 and lines[b - 1] == ""',
     'if b > 2'),
    # L2370. Caught by: VP.test_the_joined_run_is_the_serial_run_with_the_same_warnings_and_the_same_last_line.
    ("whole_part: a part's last line that names a warned control is read as one", "gates/run",
     '([0-9]+) notes(?:; (.+))?\\)\\Z',
     '([0-9]+) notes()\\)\\Z'),
    # L2371. Caught by: VP.test_a_part_that_failed_is_read_whole_and_its_failure_named.
    ("whole_part: a failed part's last line that names a warned control is read as one", "gates/run",
     '([0-9]+) FAILED(?: \\((.+)\\))?\\Z',
     '([0-9]+) FAILED()\\Z'),

    # SI2: a control judged at a looser line: its kind's words, and the lines that hold every kind, each on its
    # own and the stand-in's first. Each comment names the line where the quote starts and the tests that catch
    # the removal (L, LB: tests.test_run's LooserLines, StandInsBesideLooserLines); each removal was made once
    # and those tests alone run, and each of them failed by an assertion.
    # L226. Caught by: L.test_a_looser_line_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs
    # and L.test_the_words_are_matched_exactly_and_each_kind_is_held_on_its_own
    # and L.test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning
    # and LB.test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first.
    ("WARNED_KINDS: a control judged at a looser line is a kind a run warns of", "gates/run",
     '         "what passed was judged at a looser line, not the pass line"))\n',
     '         "what passed was judged at a looser line, not the pass line"))[:1]\n'),
    # L222. Caught by: L.test_a_looser_line_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs
    # and L.test_a_kept_run_and_an_entry_that_do_not_agree_fail_in_every_run.
    ("WARNED_KINDS: the looser line's key is looser_line", "gates/run",
     'Kind("looser_line", LOOSER_LINE, "at which lines it is judged", "judged at a looser line",',
     'Kind("looser", LOOSER_LINE, "at which lines it is judged", "judged at a looser line",'),
    # L215. Caught by: L.test_the_words_are_matched_exactly_and_each_kind_is_held_on_its_own.
    ("WARNED_KINDS: the looser line's words are these, whole", "gates/run",
     'LOOSER_LINE = "WARNING: LOOSER LINE, NOT THE PASS LINE"',
     'LOOSER_LINE = "WARNING: LOOSER LINE"'),
    # L222. Caught by: L.test_a_looser_line_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs
    # and L.test_a_kept_run_and_an_entry_that_do_not_agree_fail_in_every_run.
    ("WARNED_KINDS: a looser_line says at which lines the control is judged", "gates/run",
     'Kind("looser_line", LOOSER_LINE, "at which lines it is judged", "judged at a looser line",',
     'Kind("looser_line", LOOSER_LINE, "what stands in for what", "judged at a looser line",'),
    # L222. Caught by: LB.test_a_part_whose_warnings_after_a_control_of_both_kinds_are_missing_or_out_of_order_is_a_failure_by_name.
    ("WARNED_KINDS: a control at a looser line that is not said after its line is said to be judged at one", "gates/run",
     'Kind("looser_line", LOOSER_LINE, "at which lines it is judged", "judged at a looser line",',
     'Kind("looser_line", LOOSER_LINE, "at which lines it is judged", "a stand-in",'),
    # L223. Caught by: L.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named
    # and L.test_the_block_and_the_last_line_say_each_kind_the_stand_ins_first
    # and LB.test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first.
    ("WARNED_KINDS: the block says what a pass at a looser line does not show", "gates/run",
     '"         This control is judged at a looser line than the pass line. A pass there says nothing of the pass line.",',
     '"         This control is judged at a looser line than the pass line.",'),
    # L224. Caught by: L.test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning
    # and L.test_the_block_and_the_last_line_say_each_kind_the_stand_ins_first
    # and LB.test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first.
    ("WARNED_KINDS: the last line names a gate whose every control that must pass is at a looser line in these words", "gates/run",
     '"EVERY CONTROL THAT MUST PASS IS JUDGED AT A LOOSER LINE, NOT THE PASS LINE",',
     '"EVERY CONTROL THAT MUST PASS IS JUDGED AT A LOOSER LINE",'),
    # L225. Caught by: L.test_the_block_and_the_last_line_say_each_kind_the_stand_ins_first
    # and LB.test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first.
    ("WARNED_KINDS: the last line names a gate some of whose controls that must pass are at a looser line in these words", "gates/run",
     '"SOME BUT NOT ALL CONTROLS THAT MUST PASS ARE JUDGED AT A LOOSER LINE, NOT THE PASS LINE",',
     '"SOME BUT NOT ALL CONTROLS THAT MUST PASS ARE JUDGED AT A LOOSER LINE",'),
    # L226. Caught by: L.test_a_gate_that_passes_on_its_parcels_work_and_prints_the_words_there_is_a_failure_whatever_the_entries_say
    # and LB.test_a_part_that_says_a_gate_passes_which_printed_the_words_on_its_parcels_work_is_a_failure_by_name
    # and LB.test_a_looser_line_that_passes_on_the_parcels_work_fails_the_whole_run_its_part_and_their_join.
    ("WARNED_KINDS: a pass on the parcel's work with the looser line's words is said to be at a looser line", "gates/run",
     '"what passed was judged at a looser line, not the pass line"))',
     '"what passed is no circuit"))'),
    # L249. Caught by: L.test_the_words_are_matched_exactly_and_each_kind_is_held_on_its_own
    # and L.test_a_kept_run_and_an_entry_that_do_not_agree_fail_in_every_run.
    ("mark_fault: the FAIL names the key the entry lacks", "gates/run",
     'has no %s, which must say %s"\n                % (kind.mark, kind.key, kind.says))',
     'has no %s, which must say %s"\n                % (kind.mark, "stand_in", kind.says))'),
    # L253. Caught by: L.test_the_words_are_matched_exactly_and_each_kind_is_held_on_its_own
    # and L.test_a_kept_run_and_an_entry_that_do_not_agree_fail_in_every_run.
    ("mark_fault: the FAIL names the key the entry has", "gates/run",
     '% (kind.mark, kind.key, in_ascii(',
     '% (kind.mark, "stand_in", in_ascii('),
    # L294. Caught by: L.test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning
    # and LB.test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first.
    ("warning: the warning begins with its kind's words", "gates/run",
     '% (kind.mark, p.get("id"),',
     '% (STAND_IN, p.get("id"),'),
    # L995. Caught by: L.test_a_looser_line_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs.
    ("registry_faults: every kind's key is held to its form", "gates/run",
     '            for k in WARNED_KINDS:\n                if k.key in c and said_of(k, c) is None:',
     '            for k in WARNED_KINDS[:1]:\n                if k.key in c and said_of(k, c) is None:'),
    # L259. Caught by: L.test_the_words_are_matched_exactly_and_each_kind_is_held_on_its_own
    # and L.test_a_kept_run_and_an_entry_that_do_not_agree_fail_in_every_run
    # and L.test_what_the_gate_prints_now_is_held_to_its_entry_whatever_its_verdict.
    ("mark_faults: every kind is held between the entry and what the gate printed", "gates/run",
     '(mark_fault(k, c, text) for k in WARNED_KINDS)',
     '(mark_fault(k, c, text) for k in WARNED_KINDS[:1])'),
    # L259. Caught by: L.test_the_words_are_matched_exactly_and_each_kind_is_held_on_its_own.
    ("mark_faults: the stand-in's fault is said first", "gates/run",
     '(mark_fault(k, c, text) for k in WARNED_KINDS)',
     '(mark_fault(k, c, text) for k in WARNED_KINDS[::-1])'),
    # L1011. Caught by: L.test_a_kept_run_and_an_entry_that_do_not_agree_fail_in_every_run.
    ("check_marks: a kept run is a FAIL for each kind it does not agree with its entry on", "gates/run",
     '    for why in faults:\n        fail(',
     '    for why in faults[:1]:\n        fail('),
    # L286. Caught by: L.test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning
    # and L.test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named
    # and LB.test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first.
    ("warned: every kind is warned of", "gates/run",
     '[(k, p, i, c) for k in WARNED_KINDS for p, controls in registered_controls()',
     '[(k, p, i, c) for k in WARNED_KINDS[:1] for p, controls in registered_controls()'),
    # L286. Caught by: L.test_the_block_and_the_last_line_say_each_kind_the_stand_ins_first
    # and LB.test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first.
    ("warned: the stand-ins first, then the controls at a looser line", "gates/run",
     '[(k, p, i, c) for k in WARNED_KINDS for p, controls in registered_controls() for i, c in controls\n',
     '[(k, p, i, c) for p, controls in registered_controls() for i, c in controls for k in WARNED_KINDS\n'),
    # L301. Caught by: L.test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning
    # and LB.test_a_control_of_both_kinds_is_followed_by_both_warnings_the_stand_ins_first.
    ("warnings_after: a control is warned of after its line for each kind it is", "gates/run",
     'return [warning(k, p, i, c) for k in WARNED_KINDS if k.key in c]',
     'return [warning(k, p, i, c) for k in WARNED_KINDS[:1] if k.key in c]'),
    # L301. Caught by: LB.test_a_control_of_both_kinds_is_followed_by_both_warnings_the_stand_ins_first
    # and LB.test_a_part_whose_warnings_after_a_control_of_both_kinds_are_missing_or_out_of_order_is_a_failure_by_name.
    ("warnings_after: the stand-in's warning first", "gates/run",
     'return [warning(k, p, i, c) for k in WARNED_KINDS if k.key in c]',
     'return [warning(k, p, i, c) for k in WARNED_KINDS[::-1] if k.key in c]'),
    # L315. Caught by: L.test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning
    # and L.test_the_block_and_the_last_line_say_each_kind_the_stand_ins_first
    # and LB.test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first.
    ("warned_gates: the last line names the gates of every kind", "gates/run",
     '    for k in WARNED_KINDS:\n        every, some = [], []',
     '    for k in WARNED_KINDS[:1]:\n        every, some = [], []'),
    # L315. Caught by: L.test_the_block_and_the_last_line_say_each_kind_the_stand_ins_first
    # and LB.test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first.
    ("warned_gates: the stand-ins' gates first", "gates/run",
     '    for k in WARNED_KINDS:\n        every, some = [], []',
     '    for k in WARNED_KINDS[::-1]:\n        every, some = [], []'),
    # L1949. Caught by: L.test_a_gate_that_passes_on_its_parcels_work_and_prints_the_words_there_is_a_failure_whatever_the_entries_say
    # and LB.test_a_looser_line_that_passes_on_the_parcels_work_fails_the_whole_run_its_part_and_their_join.
    ("run_gates: every kind's words on the parcel's work are looked for", "gates/run",
     'printed = [k for k in WARNED_KINDS if k.mark in text]',
     'printed = [k for k in WARNED_KINDS[:1] if k.mark in text]'),
    # L1951. Caught by: L.test_a_gate_that_passes_on_its_parcels_work_and_prints_the_words_there_is_a_failure_whatever_the_entries_say.
    ("run_gates: a FAIL for each kind whose words a gate printed on its parcel's work", "gates/run",
     '            for k in printed:\n                fail(',
     '            for k in printed[:1]:\n                fail('),
    # L2590. Caught by: LB.test_a_part_that_says_a_gate_passes_which_printed_the_words_on_its_parcels_work_is_a_failure_by_name.
    ("marks_passed: every kind's words on the parcel's work are looked for", "gates/run",
     'k.mark, k.passed) for k in WARNED_KINDS if any(k.mark in l for l in lines)]',
     'k.mark, k.passed) for k in WARNED_KINDS[:1] if any(k.mark in l for l in lines)]'),
    # L227. Caught by: LB.test_a_part_that_lacks_a_looser_lines_warning_at_the_start_in_the_block_or_in_the_last_line_is_a_failure_by_name.
    ("warnings_not_said: every kind's warning among the start's lines is read as one", "gates/run",
     'MARKS = tuple(k.mark for k in WARNED_KINDS)',
     'MARKS = (STAND_IN,)'),
    # L2574. Caught by: LB.test_the_joined_run_is_the_serial_run
    # and LB.test_a_part_whose_warnings_after_a_control_of_both_kinds_are_missing_or_out_of_order_is_a_failure_by_name.
    ("warnings_not_said: a warning after a control's line is owed after those of the kinds before it", "gates/run",
     'upto = [mark] + owed[:owed.index(warning(k, p, i, c)) + 1]',
     'upto = [mark, warning(k, p, i, c)]'),
    # L2574. Caught by: LB.test_a_part_whose_warnings_after_a_control_of_both_kinds_are_missing_or_out_of_order_is_a_failure_by_name.
    ("warnings_not_said: a warning after a control's line is not held to those of the kinds after it", "gates/run",
     'upto = [mark] + owed[:owed.index(warning(k, p, i, c)) + 1]',
     'upto = [mark] + owed'),
    # L2632. Caught by: LB.test_the_joined_run_is_the_serial_run.
    ("passes_as: every warning of a control of both kinds stands between its two ok lines", "gates/run",
     'want = ([control_passed_line(i, c)] + warnings_after(p, n, c)',
     'want = ([control_passed_line(i, c)] + warnings_after(p, n, c)[:1]'),
]

# Places a reader may take for a refusal that are not in the list, and why (TR3, 2026-12-10). The verifier's seven
# by eye were: the condition on the gates' own tests in main, a gate with no tests directory, what counts as "OK"
# after unittest's count, the IN_IMAGE branch of the gates' own tests, the `return` after a type that does not fit
# in spec/profile.py, filter="data" in env/run, and --network none in env/run. Five of them are now listed by hand
# (above, marked TR3), with the overlap condition in both directions, the environment check moved after the gate,
# and the gates' own tests run on a registry that could not be read. The rest are here.
NOT_LISTED = [
    ("gates/run run_gate_tests: a gate with no tests directory is skipped",
     "not a refusal: a gate need not have tests of its own; the registry check refuses what a gate must have, and a "
     "directory of tests in which no test ran is refused by judge_tests ('no test ran')"),
    ("env/run unpack: filter=\"data\" in tar.extract",
     "a second guard behind the explicit check of each member just above it, which is listed three times by hand; "
     "while that check stands, nothing reaches the filter that it would refuse, so its removal cannot be seen"),
    ("gates/run steady(): what differs between two honest runs is taken out of a kept run's comparison",
     "not a refusal but a loosening of one; a removal of it makes the comparison stricter, which no test of a "
     "refusal can show"),
    # TR5 (the survey of gates/run at 32801e8, and spec/budget.py)
    ("gates/run options: `or \"--hash\" in flags` in the --jobs refusal",
     "a second copy: --hash with a selection is refused first, and with no selection the first part already holds; "
     "only the choice of words reads --hash"),
    ("gates/run path_in_tree: `rel.startswith(\"/\")` and `os.path.isabs(rel)` apart",
     "one test on POSIX (os.path.isabs is startswith('/') there); listed by hand together, as one removal"),
    ("gates/run still_registered / control_set / run_gates: the `return False` or `continue` after a gate's directory went",
     "without it the next check (the hash of a missing directory) fails and declines the same step: one FAIL more, "
     "nothing run that was not run"),
    ("gates/run clear_bytecode `if refused:`, check_registry's gate finder, a_merged, the image's digest, selected_ids's "
     "`unknown`, main's `if FAILS:`, check_controls's `elif must in (\"pass\", \"fail\")` and the call of check_controls",
     "each is the same removal as the automatic one of the fail, raise or return it guards"),
    ("gates/run loosenings: tree_files/ignore_rules, gate_hash's compiled-file exclusion, TOP_FILES, MANIFEST.json left "
     "out of its own listing, clear_bytecode's .pyo and .git, `directory_too`, control_set letting 'it does not exist' "
     "through, image_python's random name",
     "each removal makes the command stricter, never looser, so no test of a refusal can show it"),
    ("spec/budget.py _positive: `v != v` (not a number)",
     "a second copy: `not v > 0` is true of NaN too, so a NaN is refused with the same words without it"),
]

# Removals the lister makes that are not refusals (TR5: WTR4's finding 3): each is a refusal that cannot be reached,
# so no test can fail with it out. Each `match` must be found in the name of exactly one removal (checked by `list`
# and by `run`). `list` prints them with their count; a run prints them, says why, and leaves them out of what it
# chose, so a run's last line can read "N of N". (The three `return 1` of gates/run's remove_quietly are not taken
# by the lister at all: EXIT_CODE_FUNCTIONS.)
NOT_REFUSALS = [
    # (TR6) dropped: 'the entry is not an object' is no longer a fail() behind the musts line; its words
    # are registry_faults' said.append (gates/run, R3), read before anything runs and reachable, and a by-hand
    # entry below ('registry_faults: a control that is not an object is a fault')
]

# The refusals that matter most, and for each the tests that must be among those that fail when it is removed. A
# removal of one of these is CAUGHT only if each named test failed or errored. Each `match` must be found in the
# name of exactly one removal (checked by `list` and by `run`). Chosen first as the lead's decision of 2026-12-10
# names them: both exit-code conditions of a verdict, both last-line conditions, no verdict, a control that must
# fail and passes, one that must pass and does not, the lead's tests failing, not counted, none run, the pass-lines
# hash, the gate hash, the environment check, the as-fetched check, and in the loader a figure with no standing, a
# figure out of range, a corner missing, an unknown key; and since then (TR4, TR5) printing (pass_on, fail, ok),
# the one command's third round's refusals, the budget's tolerances and own-link report, the controls asked for, and
# a NaN in a range. For each, the removal is the one that removes exactly that refusal and nothing else, and the
# test is the one whose name is that refusal. For every other removal any test that passed on the unbroken tree and
# fails is taken as the catch, and the record names every one that failed.
RUN_T = "tests.test_refusals_run.Refusals."
PROFILE_T = "tests.test_refusals_profile."
BUDGET_T = "tests.test_refusals_budget."

# Removals run on these tests only, by name, in every run (TR4). Under H15 (--no-tests alone runs the gates' own
# tests) every test of test_refusals_run.py that runs the command with --no-tests runs every gate's own tests too,
# and the module does not end in 1800 s; so that removal runs the three tests of which runs run the gates' own
# tests. What it costs: under that removal no other test is run, so a second effect of it (on another test) is not
# seen; its line in the record says "LIMITED". What it saves: without it the removal ran to the 1800 s timeout
# (TIMEOUT, and nothing caught); with it, three tests in a few seconds. The tests named are run on the unbroken tree
# in every mode (added to its run when the mode would not run their module) and must pass there, or the run stops.
# H80's removal (TR5): with it, every plain run of every test runs every gate's controls, and test_refusals_run.py
# ran past 1800 s (TR4's run C, TIMEOUT with eight tests failing); its tests are the two of those eight that are
# about which controls run.
LIMITED = {
    "main: --no-tests alone does not run the gates' own tests": [
        RUN_T + "test_a_whole_run_runs_the_gates_own_tests",
        RUN_T + "test_a_run_with_no_tests_alone_does_not_run_the_gates_own_tests",
        RUN_T + "test_a_run_with_no_tests_and_gate_tests_runs_the_gates_own_tests"],
    "run_gates: controls are run only for the gates asked for": [
        RUN_T + "test_controls_are_not_run_unless_asked_for",
        RUN_T + "test_a_part_run_with_no_failure_gives_exit_code_3_and_no_pass"],
}
ONE_T = "tests.test_run.TheOneCommand."
SOME_T = "tests.test_run.SomeGatesAndManyAtOnce."
CENTRAL = [
    ("pass_on: a gate's output goes out line by line, each line shown",
     [RUN_T + "test_a_line_of_a_gate_s_output_that_holds_an_escape_is_written_out"]),
    ("fail: the message is shown", [RUN_T + "test_a_failure_whose_words_hold_a_form_feed_is_written_out_and_does_not_start_a_line"]),
    ("ok: the message is shown", [RUN_T + "test_an_ok_whose_words_hold_an_escape_is_written_out"]),
    ("spec/budget.py, by hand: the smallest pulse is allowed the float's tolerance",
     [BUDGET_T + "PulseWidthFloor.test_the_shortest_pulse_under_its_line_by_less_than_the_tolerance_is_met"]),
    ("spec/budget.py, by hand: the smallest pulse is allowed no more than the tolerance",
     [BUDGET_T + "PulseWidthFloor.test_the_shortest_pulse_under_its_line_by_more_than_the_tolerance_is_refused"]),
    ("spec/budget.py, by hand: 'nothing to spare' only when equal within the tolerance",
     [BUDGET_T + "PulseWidthFloor.test_nothing_to_spare_only_when_the_room_is_within_the_tolerance"]),
    ("spec/budget.py, by hand: the own-link report counts the pad's loss",
     [BUDGET_T + "OwnLinkReport.test_the_transmit_figure_counts_the_pad_s_loss"]),
    # TR5
    ("spec/budget.py, by hand: twice the float's tolerance is too much for the smallest pulse",
     [BUDGET_T + "PulseWidthFloor.test_the_shortest_pulse_under_its_line_by_one_and_a_half_tolerances_is_refused"]),
    ("spec/budget.py, by hand: a ceiling is allowed the float's tolerance",
     [BUDGET_T + "Ceiling.test_a_total_over_its_line_by_less_than_the_tolerance_is_met"]),
    ("spec/budget.py, by hand: a ceiling is allowed no more than the tolerance",
     [BUDGET_T + "Ceiling.test_a_total_over_its_line_by_one_and_a_half_tolerances_is_refused"]),
    ("spec/budget.py, by hand: _positive: a limit must be a number",
     [BUDGET_T + "Positive.test_a_limit_that_is_not_a_number_is_refused_by_name"]),
    ("spec/budget.py, by hand: _positive: infinity is refused",
     [BUDGET_T + "Positive.test_an_infinite_end_of_the_random_range_is_refused_by_name"]),
    ("run_gates: controls are run only for the gates asked for", [RUN_T + "test_controls_are_not_run_unless_asked_for"]),
    ("Quantity: finiteness is checked before order",
     [PROFILE_T + "Quantities.test_a_range_with_not_a_number_in_it_is_refused_as_not_finite"]),
    # TR4: the one command's third round (OC3): its writer's tests where one catches the removal, else TR4's
    ("compiled files could not be cleared: %s",
     [SOME_T + "test_a_compiled_file_that_cannot_be_removed_is_a_failure_by_name_and_no_control_runs_after_it"]),
    ('fail("gate %s: its directory %s is not there %s, so %s"',
     [SOME_T + "test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name"]),
    ("is not there at its turn, so its controls were not run",
     [SOME_T + "test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name"]),
    ("is not there at its turn, so it was not run",
     [SOME_T + "test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name"]),
    ('fail("%s has no name (a name', [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
    ("its command names %s, which is not a file inside the tree", [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
    ("must is %r; it is 'pass' or 'fail'", [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
    ("its kept run (%s) is not a file inside the tree", [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
    ("does not end with %r, the verdict a control", [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
    ("check_controls: every control's entry is checked in every run", [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
    ("its command is not a list of words", [RUN_T + "test_a_control_whose_command_is_not_a_list_of_words_is_named_in_a_plain_run"]),
    # "the entry is not an object": since the fifth round registry_faults says it before anything runs, reachable
    # (TR7: this called it unreachable, of check_controls as it was); held by
    # R.test_a_control_entry_that_is_a_list_a_string_a_number_or_null_is_named_before_anything_runs
    ("raise Refused(\"--jobs '%s': %s\" % (value", [SOME_T + "test_a_number_of_jobs_that_is_not_one_or_more_is_refused"]),
    ("--jobs: a number followed by a newline is refused", [SOME_T + "test_a_number_of_jobs_that_is_not_one_or_more_is_refused"]),
    ("--jobs: more than 9999 is refused", [SOME_T + "test_a_number_of_jobs_that_is_not_one_or_more_is_refused"]),
    ("--jobs: a leading zero is refused", [SOME_T + "test_a_number_of_jobs_that_is_not_one_or_more_is_refused"]),
    ('raise Refused("--hash prints the hashes and runs no gate', [SOME_T + "test_hash_with_controls_is_refused_and_prints_nothing_else"]),
    ("run_one: 'not passed' needs a non-zero exit code",
     [RUN_T + "test_a_gate_that_prints_not_passed_and_exits_zero_reaches_no_verdict"]),
    ("run_one: 'passed' needs a zero exit code",
     [RUN_T + "test_a_gate_that_prints_passed_and_exits_non_zero_reaches_no_verdict"]),
    ("run_one: 'not passed' needs the not-passed last line",
     [RUN_T + "test_a_gate_that_stops_with_no_last_line_of_its_own_reaches_no_verdict"]),
    ("run_one: 'passed' needs the passed last line",
     [RUN_T + "test_a_gate_that_exits_zero_with_another_last_line_reaches_no_verdict"]),
    ("run_one: anything else is no verdict",
     [RUN_T + "test_a_gate_that_stops_with_no_last_line_of_its_own_reaches_no_verdict"]),
    ('fail("gate %s reached no verdict',
     [RUN_T + "test_a_gate_that_stops_with_no_last_line_of_its_own_reaches_no_verdict"]),
    ("run_gates: a gate with no verdict is not 'does not pass'",
     [RUN_T + "test_a_gate_that_stops_with_no_last_line_of_its_own_reaches_no_verdict"]),
    ("it must %s and it did not",
     [RUN_T + "test_a_control_that_must_fail_and_passes", RUN_T + "test_a_control_that_must_pass_and_does_not"]),
    ('fail("%s do not pass"', [RUN_T + "test_the_lead_s_tests_fail"]),
    ('fail("%s did not get as far as their count"', [RUN_T + "test_the_lead_s_tests_that_stop_before_their_count_are_not_counted"]),
    ('fail("%s: no test ran, which shows nothing"', [RUN_T + "test_the_lead_s_tests_whose_last_count_is_none_are_not_a_pass_though_ok_follows"]),
    ("pass lines in spec/targets.json are not the ones", [RUN_T + "test_a_pass_line_changed_is_not_followed_by_an_ok_for_the_registry"]),
    ("gate has changed (now", [RUN_T + "test_a_gate_that_changed_is_not_followed_by_an_ok_for_the_registry"]),
    ('fail("environment: not as pinned', [RUN_T + "test_an_environment_check_that_says_nothing_and_exits_zero_is_not_as_pinned"]),
    ("run_one: no gate is run when the environment is not as pinned",
     [RUN_T + "test_a_gate_that_needs_the_image_is_not_run_when_the_environment_is_not_as_pinned"]),
    ("run_one: the environment is checked before the gate is run, not after",
     [RUN_T + "test_a_gate_that_needs_the_image_is_not_run_when_the_environment_is_not_as_pinned"]),
    ("tests: ok only when unittest said OK after its count",
     [RUN_T + "test_the_lead_s_tests_that_exit_zero_with_a_count_but_no_ok_after_it_do_not_pass"]),
    ("tests: only 'OK' after the count is unittest saying OK",
     [RUN_T + "test_the_lead_s_tests_that_exit_zero_with_a_count_but_no_ok_after_it_do_not_pass"]),
    ("own tests (%s) were not run: they need the image",
     [RUN_T + "test_a_gate_s_own_tests_that_need_the_image_are_named_as_not_run_when_the_environment_is_not_as_pinned"]),
    ("is not the file that was fetched", [RUN_T + "test_a_changed_fetched_file_is_not_followed_by_an_ok_for_the_fetched_files"]),
    ("errors.append(\"%s: missing '%s'\"", ["tests.test_p0a.ProfileLoader.test_quantity_without_standing_refused",
                                             PROFILE_T + "Keywords.test_a_missing_entry"]),
    ('errors.append("%s: %r is above %r"', [PROFILE_T + "Keywords.test_a_number_above_the_maximum"]),
    ('errors.append("%s: %r is below %r"', [PROFILE_T + "Keywords.test_a_number_below_the_minimum"]),
    ("its 'corner' entry says '%s', and there",
     [PROFILE_T + "Validation.test_a_figure_at_a_corner_that_does_not_exist_is_named_by_place_and_corner"]),
    ("no corner named '%s'", [PROFILE_T + "Asking.test_a_corner_that_is_not_there_is_named_with_its_file"]),
    ("is not an entry the schema knows", [PROFILE_T + "Keywords.test_an_entry_the_schema_does_not_know"]),
]


def read(rel):
    with io.open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8", newline="") as f:
        return f.read()


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return dotted(node.value) + "." + node.attr
    return "?"


def auto_sites(rel):
    """Every fail(...) call, every raise, every errors.append(...) statement of a file, with the lines it spans."""
    text = read(rel)
    tree = ast.parse(text)
    lines = text.split("\n")
    sites = []

    def visit(body, func=None):
        for i, st in enumerate(body):
            kind = None
            if isinstance(st, ast.Raise):
                kind = "raise"
            elif isinstance(st, ast.Expr) and isinstance(st.value, ast.Call):
                name = dotted(st.value.func)
                if name == "fail":
                    kind = "fail"
                elif name == "errors.append":
                    kind = "errors.append"
            if kind is None and func in EXIT_CODE_FUNCTIONS.get(rel, ()) and isinstance(st, ast.Return) and st.value is not None:
                v = st.value
                if (isinstance(v, ast.Constant) and isinstance(v.value, int) and not isinstance(v.value, bool) and v.value > 0) or \
                        (isinstance(v, ast.Name) and v.id == "UNREACHED"):
                    kind = "exit code"
            if kind:
                end = st.end_lineno
                nxt = body[i + 1] if i + 1 < len(body) else None
                if kind == "fail" and isinstance(nxt, ast.AugAssign) and dotted(nxt.target) == "bad":
                    end = nxt.end_lineno
                sites.append((kind, st.lineno, end, lines[st.lineno - 1].strip()[:90]))
            inner = st.name if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef)) else \
                None if isinstance(st, ast.ClassDef) else func
            for field in ("body", "orelse", "finalbody"):
                sub = getattr(st, field, None)
                if isinstance(sub, list):
                    visit(sub, inner)
            for h in getattr(st, "handlers", []):
                visit(h.body, inner)
            for case in getattr(st, "cases", []):        # match (TR5: WTR4's L3; none of the eight files has one now)
                visit(case.body, inner)

    visit(tree.body)
    return text, sites


def raw_counts(rel):
    """A second count, by text, to hold the first against: a line that has fail( or raise or errors.append( in it."""
    n = {"fail": 0, "raise": 0, "errors.append": 0}
    for line in read(rel).split("\n"):
        s = line.strip()
        if s.startswith("def ") or s.startswith("#") or s.startswith('"""'):
            continue
        if s.startswith("fail(") or ' fail("' in s and not s.startswith("if"):
            n["fail"] += 1
        if s.startswith("raise ") or s == "raise":
            n["raise"] += 1
        if s.startswith("errors.append("):
            n["errors.append"] += 1
    return n


def all_mutants():
    out = []
    for rel in FILES:
        text, sites = auto_sites(rel)
        lines = text.split("\n")
        for kind, a, b, first in sites:
            name = "%s:%d %s  %s" % (rel, a, kind, first)
            word = "return 0" if kind == "exit code" else "pass"
            put = lines[a - 1][:len(lines[a - 1]) - len(lines[a - 1].lstrip())] + word
            new = lines[:a - 1] + [put] + lines[b:]
            out.append({"id": "A%s%d" % (PREFIX[rel], a), "name": name, "file": rel, "text": "\n".join(new), "auto": True,
                        "old": "\n".join(lines[a - 1:b]), "new": put})
    for i, (name, rel, old, new) in enumerate(MANUAL):
        text = read(rel)
        n = text.count(old)
        if n != 1:
            out.append({"id": "H%02d" % i, "name": name, "file": rel, "text": None, "auto": False, "why": "the text occurs %d times" % n,
                        "old": old, "new": new})
        else:
            out.append({"id": "H%02d" % i, "name": name, "file": rel, "text": text.replace(old, new), "auto": False,
                        "old": old, "new": new})
    for m in out:
        m["central"] = central_for(m["name"])
        m["sig"] = signature(m)
    return out


def central_for(name):
    """The tests CENTRAL names for a removal of this name (an empty tuple when it is not central)."""
    found = []
    for match, tests in CENTRAL:
        if match in name:
            found.extend(t for t in tests if t not in found)
    return tuple(found)


def same_texts(muts):
    """Every pair of removals whose texts are the same, and every removal that changes nothing: [(id, id or
    'the unbroken file', file)]. A run would count one removal twice, or count a removal that removes nothing."""
    out = []
    seen = {}
    unbroken = {}
    for m in muts:
        if m["text"] is None:
            continue
        if m["file"] not in unbroken:
            unbroken[m["file"]] = read(m["file"])
        if m["text"] == unbroken[m["file"]]:
            out.append((m["id"], "the unbroken file", m["file"]))
            continue
        key = (m["file"], m["text"])
        if key in seen:
            out.append((seen[key]["id"], m["id"], m["file"]))
        else:
            seen[key] = m
    return out


def central_unmatched(muts):
    """Each CENTRAL entry that is not found in exactly one removal's name: [(match, how many)]."""
    return [(match, n) for match, n in ((match, sum(1 for m in muts if match in m["name"])) for match, _ in CENTRAL) if n != 1]


def list_refusals(muts):
    """The lines that refuse a list of removals before anything runs: two removals of one text, a removal that
    changes nothing, a CENTRAL entry that does not name exactly one removal."""
    lines = []
    names = [m["name"] for m in muts]
    for name in sorted(set(n for n in names if names.count(n) > 1)):      # (TR7) --names-for keys removals by name
        lines.append("SAME NAME  %r is the name of %d removals; a name is one removal's" % (name, names.count(name)))
    for a, b, rel in same_texts(muts):
        lines.append("SAME TEXT  %s and %s (%s): the two removals make the same file; one must go or be mended" % (a, b, rel))
    for match, n in central_unmatched(muts):
        lines.append("CENTRAL  %r is found in %d removals' names, not one" % (match, n))
    for match, why in NOT_REFUSALS:
        n = sum(1 for m in muts if match in m["name"])
        if n != 1:
            lines.append("NOT A REFUSAL  %r is found in %d removals' names, not one" % (match, n))
    for name in LIMITED:        # one place, called by `list` and by `run` (TR5: WTR4's finding 7)
        n = sum(1 for m in muts if m["name"] == name)
        if n > 1:
            lines.append("LIMITED  %r is the name of more than one removal" % name)
        elif n == 0:
            lines.append("LIMITED  %r is the name of no removal" % name)
    return lines


def not_a_refusal(m):
    """Why a removal is not a refusal (NOT_REFUSALS), or None."""
    for match, why in NOT_REFUSALS:
        if match in m["name"]:
            return why
    return None


def cmd_list():
    total = {}
    for rel in FILES:
        text, sites = auto_sites(rel)
        by = {}
        for kind, a, b, first in sites:
            by[kind] = by.get(kind, 0) + 1
            print("%-18s %4d  %-13s %s" % (rel, a, kind, first))
        raw = raw_counts(rel)
        print("== %s: syntax tree finds %s (%d); text count finds %s" % (rel, by, len(sites), raw))
        total[rel] = len(sites)
    print("")
    for m in MANUAL:
        print("MANUAL %-18s %s" % (m[1], m[0]))
    print("== by hand: %d (%s)" % (len(MANUAL), ", ".join("%s %d" % (f, sum(1 for m in MANUAL if m[1] == f)) for f in FILES)))
    muts = all_mutants()
    bad = [m for m in muts if m["text"] is None]
    for m in bad:
        print("NOT APPLIED", m["name"], m["why"])
    for m in muts:
        if m["central"]:
            print("CENTRAL %-6s %s  <- %s" % (m["id"], m["name"], ", ".join(m["central"])))
    for what, why in NOT_LISTED:
        print("NOT LISTED %s: %s" % (what, why))
    nots = [m for m in muts if not_a_refusal(m)]
    for m in nots:
        print("NOT A REFUSAL %-6s %s: %s" % (m["id"], m["name"], not_a_refusal(m)))
    print("== automatic by file:", total, " manual not applying:", len(bad), " not refusals (left out of every run):", len(nots))
    refused = list_refusals(muts)
    for line in refused:
        print(line)
    print("== %d removals, %d distinct texts, %d central, %d not refusals; %s" % (
        len(muts), len(set((m["file"], m["text"]) for m in muts if m["text"] is not None)),
        sum(1 for m in muts if m["central"]), len(nots), "refused: %d" % len(refused) if refused else "none refused"))
    return 1 if refused else 0


TEST_FILES = {
    "spec/profile.py": ["tests.test_p0a"],
    "spec/extractors.py": ["tests.test_p0a"],
    "gates/run": ["tests.test_run", "tests.test_parts"],
    "sim/spice.py": ["tests.test_sim"],
    "env/run": ["tests.test_env"],
    "env/inside.py": ["tests.test_env"],
    "spec/budget.py": ["tests.test_p0a", "tests.test_budget"],
    "spec/pad.py": ["tests.test_budget"],
    "gates/parts": ["tests.test_parts"],
}
NEW_FILES = {
    "spec/budget.py": ["tests.test_budget", "tests.test_refusals_budget"],
    "spec/pad.py": ["tests.test_budget"],
    "spec/profile.py": ["tests.test_refusals_profile"],
    "spec/extractors.py": ["tests.test_refusals_profile"],
    "gates/run": ["tests.test_refusals_run"],
    "sim/spice.py": ["tests.test_refusals_spice"],
    "env/run": ["tests.test_refusals_env"],
    "env/inside.py": ["tests.test_refusals_env"],
    "gates/parts": ["tests.test_parts"],
}
HARNESS_TESTS = "tests.test_refusals_harness"      # run on the unbroken tree with the rest, never on a removal

# The tests run to the end (no -f). Each test's result goes, by its name (test.id()), to a file of the runner's
# own, the first argument: what a test prints, or what a gate run by a test prints, cannot be taken for a result.
RUNNER = r'''
import sys, unittest
sys.path.insert(0, '.')
marks = open(sys.argv[1], 'w', encoding='utf-8')
def mark(word, test):
    marks.write('%s %s\n' % (word, test.id()))
    marks.flush()
class Result(unittest.TextTestResult):
    def addSuccess(self, test):
        super().addSuccess(test); mark('ok', test)
    def addFailure(self, test, err):
        super().addFailure(test, err); mark('FAIL', test)
    def addError(self, test, err):
        super().addError(test, err); mark('ERROR', test)
    def addSkip(self, test, reason):
        super().addSkip(test, reason); mark('skip', test)
    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err); mark('ok', test)
    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test); mark('FAIL', test)
    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            mark('FAIL' if issubclass(err[0], test.failureException) else 'ERROR', test)
unittest.main(module=None, argv=['x'] + sys.argv[2:], testRunner=unittest.TextTestRunner(resultclass=Result))
'''
LOADER_FAILED = "unittest.loader._FailedTest."       # the name unittest gives a module it could not load


def tree_files():
    """The files a run's record is a record of: every file removals are made in, every test module any run of
    this harness runs, and this file (which says what each removal is)."""
    mods = sorted(set(x for v in list(TEST_FILES.values()) + list(NEW_FILES.values()) for x in v) | {HARNESS_TESTS})
    return sorted(FILES) + [m.replace(".", "/") + ".py" for m in mods] + ["tests/fixtures/refusals/mutate.py"]


def tree_hash():
    h = hashlib.sha256()
    for rel in tree_files():
        h.update(rel.encode("utf-8") + b"\0")
        with open(os.path.join(ROOT, *rel.split("/")), "rb") as f:
            h.update(f.read() + b"\0")
    return h.hexdigest()


def machine():
    """Where a run is made, for its record. env/run sets OPENPHY_IN_IMAGE=1 inside the container it starts; the
    host name there is the container's own id, so the line says it is a container and names the image env/kits.json
    pins (which env/run runs by its digest). Elsewhere: the host's name and that it is not the image."""
    host = os.environ.get("COMPUTERNAME") or os.uname().nodename
    if os.environ.get("OPENPHY_IN_IMAGE") != "1":
        return "%s (not in the pinned image)" % host
    try:
        with io.open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            image = json.load(f)["image"]
        named = "%s:%s@%s" % (image["name"], image["tag"], image["digest"])
    except (OSError, ValueError, KeyError) as exc:
        named = "(env/kits.json does not name it: %s)" % exc
    return "container %s, in the pinned image %s" % (host, named)


def tree_of(path):
    """The tree hash an --out file says it is of, or None."""
    with io.open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("tree: sha256 "):
                return line.split()[2]
    return None


# Ways to spoil my own tests, applied to the copy a mutant is run in: (file, old, new), each `old` occurring once.
WEAK = {
    "W1-looser-words": [("tests/test_refusals_run.py",
                         "        for w in ([words] if isinstance(words, str) else words):\n            self.assertIn(w, out)",
                         "        for w in ([words] if isinstance(words, str) else words):\n            self.assertIn('FAIL', out)")],
    "W2-skip-the-absent-words": [("tests/test_refusals_run.py",
                                  "        for w in ([absent] if isinstance(absent, str) else absent):\n            self.assertNotIn(w, out)",
                                  "        for w in ([absent] if isinstance(absent, str) else absent):\n            pass")],
    "W3-skip-the-exit-code": [("tests/test_refusals_run.py", "        self.assertEqual(got, code, out)\n", "")],
    "W5-no-words-in-the-loader-tests": [("tests/test_refusals_profile.py", "assertRaisesRegex(profile.ProfileError, ", "assertRaisesRegex(profile.ProfileError, '' and ", "all"),
                                        ("tests/test_refusals_profile.py", "assertRaisesRegex(extractors.ExtractorRefused, ", "assertRaisesRegex(extractors.ExtractorRefused, '' and ", "all")],
    "W6-no-refusal-needed": [("tests/test_refusals_profile.py",
                              "        with self.assertRaisesRegex(profile.ProfileError, words):\n            profile.validate(data, \"changed fixture\")",
                              "        try:\n            profile.validate(data, \"changed fixture\")\n        except profile.ProfileError:\n            pass")],
    "W4-any-error-will-do": [("tests/test_refusals_profile.py",
                              "        with self.assertRaisesRegex(profile.ProfileError, words):\n            profile.validate(data, \"changed fixture\")",
                              "        with self.assertRaises(profile.ProfileError):\n            profile.validate(data, \"changed fixture\")"),
                             ("tests/test_refusals_profile.py",
                              "        self.assertTrue(words in str(cm.exception).replace(path, \"PATH\"), str(cm.exception))",
                              "        self.assertTrue(True)")],
}
WEAKEN = []


def copy_tree(dst):
    shutil.copytree(ROOT, dst, ignore=SKIP)
    for name in WEAKEN:
        for rel, old, new, *how in WEAK[name]:
            path = os.path.join(dst, *rel.split("/"))
            with io.open(path, encoding="utf-8", newline="") as f:
                text = f.read()
            assert text.count(old) == 1 or how == ["all"], "%s: %r occurs %d times" % (rel, old, text.count(old))
            assert text.count(old) >= 1, "%s: %r does not occur" % (rel, old)
            with io.open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text.replace(old, new))


def run_tests(tree, modules, timeout):
    """Run the test modules in the tree, to the end. Returns (the exit code, or None when the run did not end in
    timeout seconds; the output; the seconds taken; [(word, test name)], word one of ok, FAIL, ERROR, skip, as the
    runner wrote them to its file)."""
    t0 = time.time()
    marks = tree.rstrip("/\\") + ".marks.txt"
    if os.path.exists(marks):
        os.remove(marks)
    try:
        p = subprocess.run([sys.executable, "-I", "-B", "-c", RUNNER, marks] + modules, cwd=tree, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout)
        out = p.stdout.decode("utf-8", "replace")
        code = p.returncode
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", "replace")
        code = None
    results = []
    if os.path.exists(marks):
        with io.open(marks, encoding="utf-8") as f:
            for line in f:
                parts = line.split(None, 1)
                if len(parts) == 2:
                    results.append((parts[0], parts[1].strip()))
        os.remove(marks)
    return code, out, time.time() - t0, results


def failing(results):
    """The names of the tests that failed or errored, each once, in order."""
    return sorted(set(t for w, t in results if w in ("FAIL", "ERROR")))


def verdict(code, results, clean, central=()):
    """One removal's word, from its run's exit code and its tests' results. clean: the names of the tests that
    passed on the unbroken tree. central: the tests that must be among the failing ones (CENTRAL)."""
    if code is None:
        return "TIMEOUT"
    failed = set(failing(results))
    named = failed & set(clean)
    if named:
        return "CAUGHT" if all(t in named for t in central) else "MISSED"
    if any(t.startswith(LOADER_FAILED) for t in failed):
        return "UNLOADED"
    if failed or code != 0:
        return "UNNAMED"
    return "SURVIVED"


def tally(words, not_applied, chosen):
    """(counts by word, total, exit code) for a run. The total is the number of removals chosen, whatever became of
    them; if the words and the removals not applied do not add up to it, the difference is counted as LOST (it
    cannot be: a removal is lost only by a fault of this file). The exit code is 0 only when every removal chosen
    was CAUGHT."""
    n = {}
    for word in words:
        n[word] = n.get(word, 0) + 1
    if not_applied:
        n["NOT APPLIED"] = not_applied
    counted = len(words) + not_applied
    if counted != chosen:
        n["LOST"] = chosen - counted
    ok = chosen > 0 and counted == chosen and n.get("CAUGHT", 0) == chosen
    return n, chosen, (0 if ok else 1)


def summarize(code, out, results):
    tail = [l.strip() for l in out.splitlines() if l.startswith(("Ran ", "OK", "FAILED"))]
    bad = failing(results)
    return "failing %d: %s [%s; exit %s]" % (len(bad), ", ".join(bad) if bad else "-", "; ".join(tail), code)


RUN_FLAGS = {"--tests": 1, "--names": 1, "--names-for": 1, "--workers": 1, "--only": 1, "--ids": 1, "--out": 1, "--timeout": 1, "--weaken": 1, "--file": 1,
             "--survivors-of": 1, "--prior": 1, "--with-gates-run": 0}


def refuse(line):
    print("mutate.py run: %s; nothing was started" % line)
    return 2


def defined_tests():
    """Every test method of the modules tests/test_*.py, as module.Class.test_name, read from their sources by the
    syntax tree (a method a class inherits from another class is not among them)."""
    defined = set()
    for name in sorted(os.listdir(os.path.join(ROOT, "tests"))):
        if name.startswith("test_") and name.endswith(".py"):
            with io.open(os.path.join(ROOT, "tests", name), encoding="utf-8") as f:
                body = ast.parse(f.read()).body
            for node in body:
                if isinstance(node, ast.ClassDef):
                    defined.update("tests.%s.%s.%s" % (name[:-3], node.name, f.name) for f in node.body
                                   if isinstance(f, ast.FunctionDef) and f.name.startswith("test"))
    return defined


def signature(m):
    """What ties a --names-for entry to its removal (TR7: WTR6's finding 4): the sha256 of the removal's file, its
    name and the text it takes out and puts in, in hexadecimal. It does not move when another entry is added to
    MANUAL or a line is added above it; it changes when the removal does."""
    h = hashlib.sha256()
    for part in (m["file"], m["name"], m["old"], m["new"]):
        h.update(part.encode("utf-8") + b"\0")
    return h.hexdigest()


def names_for_map(path, every):
    """--names-for FILE read and checked (TR7: WTR6's finding 4). FILE is a JSON object whose keys are removals'
    names and whose values are objects {"sha256": signature(removal), "tests": [test, ...]}. Returns ({removal id:
    [test, ...]}, None), or (None, why) for the first fault found: a file that cannot be read, or is not JSON, a
    duplicate key, a map that is not an object, a key that is no removal's name, a value that is not such an object,
    a sha256 that is not the removal's (a map made for another list, or for another text of the removal), a list of
    tests that is empty or holds a word that is not text, or a test that is not a test method of tests/."""
    def no_duplicates(pairs):
        seen = {}
        for k, v in pairs:
            if k in seen:
                raise ValueError("the key %r appears twice" % k)
            seen[k] = v
        return seen
    try:
        with io.open(path, encoding="utf-8") as f:
            raw = json.load(f, object_pairs_hook=no_duplicates)
    except (OSError, ValueError) as exc:
        return None, "%s cannot be read as a JSON object of its own: %s" % (path, exc)
    if not isinstance(raw, dict):
        return None, "%s is not a JSON object (it is %s)" % (path, type(raw).__name__)
    by_name = dict((m["name"], m) for m in every)
    defined = defined_tests()
    out = {}
    for key in sorted(raw):
        v = raw[key]
        m = by_name.get(key)
        if m is None:
            return None, "%s names %r, which is no removal's name" % (path, key)
        if not isinstance(v, dict) or sorted(v) != ["sha256", "tests"]:
            return None, "%s: the entry for %r is not an object of exactly \"sha256\" and \"tests\"" % (path, key)
        sig = m.get("sig") or signature(m)
        if v["sha256"] != sig:
            return None, "%s: the entry for %r was made for another text of it (its sha256 is not %s)" % (path, key, sig)
        tests = v["tests"]
        if not isinstance(tests, list) or not tests or not all(isinstance(t, str) for t in tests):
            return None, "%s: the tests for %r are not a list of one or more test names" % (path, key)
        unknown = [t for t in tests if t not in defined]
        if unknown:
            return None, "%s: the tests for %r name %s, which %s no test of tests/" % (
                path, key, ", ".join(unknown), "is" if len(unknown) == 1 else "are")
        out[m["id"]] = list(tests)
    return out, None


def cmd_run(argv):
    # SB, 2026-12-10: an argument this does not know (a 'run --help') used to start a full run, gates/run's long
    # tests included. Now anything unknown is refused, and a run that would start gates/run's tests must say so.
    i = 0
    while i < len(argv):
        if argv[i] not in RUN_FLAGS:
            return refuse("'%s' is not an argument it knows (%s)" % (argv[i], sorted(RUN_FLAGS)))
        i += 1 + RUN_FLAGS[argv[i]]
    which = argv[argv.index("--tests") + 1] if "--tests" in argv else "existing"
    names = argv[argv.index("--names") + 1].split(",") if "--names" in argv else None
    names_for = None
    if "--names-for" in argv:
        if names:
            return refuse("--names and --names-for: give one")
    workers = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else 3
    only = argv[argv.index("--only") + 1] if "--only" in argv else None
    outp = argv[argv.index("--out") + 1] if "--out" in argv else None
    timeout = int(argv[argv.index("--timeout") + 1]) if "--timeout" in argv else 1800
    if "--weaken" in argv:
        WEAKEN.extend(argv[argv.index("--weaken") + 1].split(","))
    every = all_mutants()
    refused = list_refusals(every)
    if refused:
        for line in refused:
            print(line)
        return refuse("the list of removals is refused (above)")
    if "--names-for" in argv:
        names_for, why = names_for_map(argv[argv.index("--names-for") + 1], every)
        if why is not None:
            return refuse("--names-for: " + why)
    here = tree_hash()
    for flag in ("--prior", "--survivors-of"):
        if flag in argv:
            of = tree_of(argv[argv.index(flag) + 1])
            if of != here:
                return refuse("%s %s is of another tree (its tree: %s; this tree: %s)" % (flag, argv[argv.index(flag) + 1], of, here))
    muts = [m for m in every if not only or only in m["name"] or only == m["id"]]
    if names_for is not None and not (only or "--ids" in argv or "--file" in argv):
        muts = [m for m in muts if m["id"] in names_for]       # (TR7) the map's removals, unless chosen otherwise
    if "--ids" in argv:
        ids = argv[argv.index("--ids") + 1].split(",")
        unknown = [x for x in ids if x not in [m["id"] for m in every]]
        if unknown:
            return refuse("--ids: %s %s no removal's id" % (", ".join(unknown), "is" if len(unknown) == 1 else "are"))
        muts = [m for m in muts if m["id"] in ids]
    if "--file" in argv:        # only the removals in this one file (a name can mention another file's path)
        muts = [m for m in muts if m["file"] == argv[argv.index("--file") + 1]]
    if "--survivors-of" in argv:
        survivors = set()
        with io.open(argv[argv.index("--survivors-of") + 1], encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) > 1 and parts[0] == "SURVIVED":
                    survivors.add(parts[1])
        muts = [m for m in muts if m["id"] in survivors]
    left_out = [m for m in muts if not_a_refusal(m)]           # NOT_REFUSALS: printed, and not in what was chosen
    muts = [m for m in muts if not not_a_refusal(m)]
    if names_for is not None:
        lacking = [m["id"] for m in muts if not names_for.get(m["id"])]
        if lacking:
            return refuse("--names-for: no tests are named for %s" % ", ".join(lacking))
    chosen = len(muts)
    not_applied = [m for m in muts if m["text"] is None]
    muts = [m for m in muts if m["text"] is not None]
    by_id = dict((m["id"], m) for m in muts)
    files = [f for f in FILES if any(m["file"] == f for m in muts)]
    if names_for is not None:
        runs = sorted(set(t for m in muts for t in names_for[m["id"]]))
    elif names:
        runs = names
    else:
        runs = sorted(set(x for f in files for x in (NEW_FILES[f] if which == "new" else TEST_FILES[f] if which == "existing"
                                                       else TEST_FILES[f] + NEW_FILES[f])))
    print("this run starts, for %d removals in %s, only the tests %s, and %s on the unbroken tree" % (
        len(muts), files, runs, HARNESS_TESTS), flush=True)
    if "gates/run" in files and "--with-gates-run" not in argv:
        return refuse("this run would start gates/run's tests; give --with-gates-run to mean it")
    if "gates/parts" in files and "--with-gates-run" not in argv:       # (OC10) its tests start gates/run as well
        return refuse("this run would start gates/parts's tests, which start gates/run; give --with-gates-run to mean it")
    base = tempfile.mkdtemp(prefix="openphy-mut-")
    lock = threading.Lock()
    results = []
    if outp:
        os.makedirs(os.path.dirname(os.path.abspath(outp)), exist_ok=True)
    out_f = io.open(outp, "w", encoding="utf-8", newline="\n") if outp else None

    def emit(line):
        with lock:
            print(line, flush=True)
            if out_f:
                out_f.write(line + "\n")
                out_f.flush()

    def finish(code):
        if out_f:
            out_f.close()
        shutil.rmtree(base, ignore_errors=True)
        return code

    prior = {}
    if "--prior" in argv:
        with io.open(argv[argv.index("--prior") + 1], encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) > 1 and parts[0] in ("CAUGHT", "SURVIVED"):
                    prior[parts[1]] = parts[0]

    def mods_for(rel, mid=None):
        """The existing tests, then the new (all); a removal the existing tests did not catch runs the new first.
        With --names, those tests and no others, whatever the file (a part run, and its record says so). A
        removal in LIMITED runs only the tests LIMITED names for it (its line in the record says so). With
        --names-for, each removal its own tests, and the unbroken tree every test named for a removal of the file."""
        if names_for is not None:
            if mid is not None:
                return list(names_for[mid])
            return sorted(set(t for m in muts if m["file"] == rel for t in names_for[m["id"]]))
        if names:
            return names
        if mid is not None and by_id[mid]["name"] in LIMITED:
            return list(LIMITED[by_id[mid]["name"]])
        if which == "new":
            return NEW_FILES[rel]
        if which == "existing":
            return TEST_FILES[rel]
        if prior.get(mid) == "SURVIVED":
            return list(dict.fromkeys(NEW_FILES[rel] + TEST_FILES[rel]))
        return list(dict.fromkeys(TEST_FILES[rel] + NEW_FILES[rel]))

    emit("date: %s" % datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ (UTC)"))
    emit("machine: %s; python %s; tests: %s; workers %d; weakened: %s" % (
        machine(), sys.version.split()[0], "only the tests named (a part run): " + ",".join(names) if names else
        "each removal on the tests named for it in %s (its sha256 %s, which the tree's hash below does not cover; "
        "a part run)" % (argv[argv.index("--names-for") + 1], hashlib.sha256(
            open(argv[argv.index("--names-for") + 1], "rb").read()).hexdigest())
        if names_for is not None else which, workers, ",".join(WEAKEN) or "no"))
    emit("tree: sha256 %s of %s" % (here, " ".join(tree_files())))
    emit("chosen: %d removals: %s" % (chosen, " ".join(m["id"] for m in not_applied + muts)))
    for m in left_out:
        emit("NOT A REFUSAL  %s  %s: %s; left out of this run" % (m["id"], m["name"], not_a_refusal(m)))

    # The unbroken tree first, run as every removal is, on the tests of each file that has a removal in this run
    # and on the harness's own tests (SB, 2026-12-10: only the files of this run, so that a run --only one file does
    # not put gates/run's long tests on every run). Every test must pass; their names are kept.
    clean = set()
    t = os.path.join(base, "clean")
    copy_tree(t)
    def covered(test, mods):
        return any(test == x or test.startswith(x + ".") for x in mods)

    def limited_of(rel):
        """LIMITED's tests for the removals of this file in this run (none in a part run)."""
        if names or names_for is not None:
            return []
        return [t for m in muts if m["file"] == rel and m["name"] in LIMITED for t in LIMITED[m["name"]]]

    # LIMITED's tests are run on the unbroken tree in every mode (TR5: WTR4's finding 7): added to the file's group
    # when the mode would not run their module.
    groups = [(rel, mods_for(rel) + sorted(set(t for t in limited_of(rel) if not covered(t, mods_for(rel)))))
              for rel in files] + [("the harness", [HARNESS_TESTS])]
    # Twice (TR4): a test whose name changes between two runs (a temporary path in a subtest's name) would read
    # as "passed on the unbroken tree, failing now" under every removal. The two runs' names must be the same.
    for rel, mods in groups:
        names_seen = []
        for once in ("first", "second"):
            code, out, secs, res = run_tests(t, mods, timeout)
            bad = failing(res)
            good = [x for w, x in res if w == "ok"]
            emit("%-9s %-18s unbroken tree (%s run), tests %s: %d passed; %s  (%d s)" % (
                "CLEAN" if code == 0 and not bad and good else "NOT CLEAN", rel, once, " ".join(mods), len(good),
                summarize(code, out, res), secs))
            if code != 0 or bad or not good:
                emit(out[-3000:])
                return finish(4)
            names_seen.append(sorted(x for w, x in res))
        if names_seen[0] != names_seen[1]:
            only = sorted(set(names_seen[0]) ^ set(names_seen[1]))
            emit("NOT CLEAN %-18s the two unbroken runs name different tests: %s" % (rel, ", ".join(only[:10])))
            return finish(4)
        clean.update(good)
    for m in muts:
        mods = mods_for(m["file"], m["id"])
        for name in m["central"]:
            if covered(name, mods) and name not in clean:
                emit("NOT CLEAN  %s: CENTRAL names %s for it, and that test did not pass on the unbroken tree" % (m["id"], name))
                return finish(4)
        for name in limited_of(m["file"]):
            if name not in clean:
                emit("NOT CLEAN  %s: LIMITED names %s, and that test did not pass on the unbroken tree" % (m["id"], name))
                return finish(4)
    shutil.rmtree(t, ignore_errors=True)

    for m in not_applied:
        emit("NOT APPLIED  %s  %s: %s" % (m["id"], m["name"], m["why"]))

    queue = list(muts)

    def work(n):
        tree = os.path.join(base, "w%d" % n)
        try:
            copy_tree(tree)
        except BaseException as exc:
            emit("WORKER %d could not make its copy of the tree (%s: %s); it runs nothing" % (n, type(exc).__name__, exc))
            return
        while True:
            with lock:
                if not queue:
                    return
                m = queue.pop(0)
            try:
                path = os.path.join(tree, *m["file"].split("/"))
                with io.open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(m["text"])
                mods = mods_for(m["file"], m["id"])
                code, out, secs, res = run_tests(tree, mods, timeout)
                here_c = tuple(t for t in m["central"] if covered(t, mods))
                away_c = [t for t in m["central"] if not covered(t, mods)]
                word = verdict(code, res, clean, here_c)
                with io.open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(read(m["file"]))
                line = "%-9s %s  %s   %s%s%s%s  (%d s)" % (word, m["id"], m["name"], summarize(code, out, res),
                                                           "; CENTRAL: " + ", ".join(here_c) if here_c else "",
                                                           "; CENTRAL not in this run: " + ", ".join(away_c) if away_c else "",
                                                           "; LIMITED to %d tests by name" % len(LIMITED[m["name"]])
                                                           if m["name"] in LIMITED and not names and names_for is None else "", secs)
            except BaseException as exc:
                emit("%-9s %s  %s   worker %d raised %s: %s; the worker stops" % ("DIED", m["id"], m["name"], n, type(exc).__name__, exc))
                with lock:
                    results.append(("DIED", m))
                return
            with lock:
                results.append((word, m))
            emit(line)

    threads = [threading.Thread(target=work, args=(i,)) for i in range(workers)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    for m in queue:
        emit("%-9s %s  %s   no worker was left to run it" % ("NOT RUN", m["id"], m["name"]))
    results.extend(("NOT RUN", m) for m in queue)
    n, total, code = tally([word for word, m in results], len(not_applied), chosen)
    emit("TOTAL %s of %d chosen" % (n, total))
    for rel in FILES:
        c = {}
        for word, m in results:
            if m["file"] == rel:
                c[word] = c.get(word, 0) + 1
        emit("  %s: %s" % (rel, c))
    emit("%d of %d caught%s" % (n.get("CAUGHT", 0), total, "" if code == 0 else ": NOT ALL"))
    return finish(code)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        sys.exit(cmd_list())
    elif len(sys.argv) > 1 and sys.argv[1] == "run":
        sys.exit(cmd_run(sys.argv[2:]))
    else:
        print(__doc__)
