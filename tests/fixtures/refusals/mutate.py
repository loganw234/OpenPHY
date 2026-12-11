"""The removal harness: list every refusal in the files of FILES (seven: spec/profile.py, spec/extractors.py,
gates/run, sim/spice.py, env/run, spec/budget.py, spec/pad.py), and remove each one in turn.

    python -I -B tests/fixtures/refusals/mutate.py list       # the list, with counts, the cross-check, and what is refused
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
--names-for FILE a JSON file {removal id: [test, ...]}: each removal is run on its own tests only, the unbroken tree
                 on all of them; a part run, as --names (every removal chosen must have its entry, or nothing starts)
--prior FILE     an earlier --out file of this same tree: a removal it shows SURVIVED runs the new tests first
--survivors-of FILE  only the removals FILE shows SURVIVED; FILE must be of this same tree
--weaken ...     spoil the new tests in the copy (see WEAK) to show that the removal run notices tests that test nothing
--with-gates-run a run that would start gates/run's tests (minutes each) is refused without it

What is listed. A refusal is found by reading the syntax tree, not by text search:
  fail(...)           a call of the name fail                (gates/run)
  raise ...           any raise                              (every file)
  errors.append(...)  the loader's list of what is wrong     (spec/profile.py)
  return N, N > 0     an exit code that refuses, and return UNREACHED, in a function whose result is the exit code
                      (EXIT_CODE_FUNCTIONS: gates/run's main; env/run's main, on_host and docker); a `return 1`
                      elsewhere is a count or a flag, not an exit code, and is not taken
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
FILES = ["spec/profile.py", "spec/extractors.py", "gates/run", "sim/spice.py", "env/run", "spec/budget.py", "spec/pad.py"]
PREFIX = {"spec/profile.py": "P", "spec/extractors.py": "X", "gates/run": "R", "sim/spice.py": "S", "env/run": "E",
          "spec/budget.py": "B", "spec/pad.py": "N"}
EXIT_CODE_FILES = ("gates/run", "env/run")      # a return of a number above zero, or of UNREACHED, is how these refuse
# ... but only in a function whose result is the exit code (TR5: WTR4's finding 3; gates/run's remove_quietly returns
# 1 as a count of what it removed, which nothing reads, and three such removals were listed and could not be caught).
# gates/run: sys.exit(main(...)); env/run: sys.exit(main(...)), and main returns what on_host and docker return.
EXIT_CODE_FUNCTIONS = {"gates/run": ("main",), "env/run": ("main", "on_host", "docker")}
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
     '    return None, text\n\n\ndef still_registered', '    return "not passed", text\n\n\ndef still_registered'),
    # (TR3: this and the nine marked "(TR3: text mended)" below did not apply on this tree, since the --jobs change
    # moved the controls into control_set and print into write; they are written again for the code as it is.)
    ("run_one: no gate is run when the environment is not as pinned", "gates/run",
     'if not environment_as_pinned():\n            return None, ""', 'if False:\n            return None, ""'),
    ("environment: the check's exit code is read", "gates/run",
     'proc.returncode == 0 and bool(lines) and', 'bool(lines) and'),
    ("environment: the check's last line is read", "gates/run",
     'and lines[-1].strip() == "ENVIRONMENT: as pinned"', 'and True'),
    # (TR3: was `bool(lines)` dropped, which made an empty answer an IndexError, not "as pinned")
    ("environment: an empty answer is not 'as pinned'", "gates/run",
     'proc.returncode == 0 and bool(lines) and lines[-1].strip() == "ENVIRONMENT: as pinned"',
     'proc.returncode == 0 and (not lines or lines[-1].strip() == "ENVIRONMENT: as pinned")'),
    # the exit codes of the command
    ("main: a part run prints no pass", "gates/run", 'print("part run (the tests were not run): no pass given (%d notes)" % len(NOTES))', 'print("all checks passed (%d notes)" % len(NOTES))'),
    ("main: --no-tests is a part run even when nothing failed", "gates/run", 'if "--no-tests" in argv:\n        print("part run', 'if False:\n        print("part run'),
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
    ("as fetched: an unlisted file is not also hashed", "gates/run", 'bad += 1\n                continue\n            with open', 'bad += 1\n            with open'),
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
    ("run_one: a gate is run without writing compiled files", "gates/run",
     '[sys.executable, "-I", "-B", "-X", "pycache_prefix=" + prefix]', '[sys.executable, "-I", "-X", "pycache_prefix=" + prefix]'),
    ("run_one: a gate in the image is run without writing compiled files", "gates/run",
     '["python3", "-I", "-B", "-X", "pycache_prefix=" + PREFIX_IN_IMAGE', '["python3", "-I", "-X", "pycache_prefix=" + PREFIX_IN_IMAGE'),
    ("IN_IMAGE: inside the image the check is run directly", "gates/run", 'IN_IMAGE = os.environ.get("OPENPHY_IN_IMAGE") == "1"', 'IN_IMAGE = False'),
    ("run_one: inside the image the gate is run directly", "gates/run",
     '        if not IN_IMAGE:\n            args = [os.path.join(ROOT, "env", "run"), "--"] + image_python() + command',
     '        if True:\n            args = [os.path.join(ROOT, "env", "run"), "--"] + image_python() + command'),
    ("main: the process is closed to others", "gates/run", '    keep_out()\n    try:\n        selected', '    try:\n        selected'),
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
     'for i, c in enumerate(p.get("controls", [])):', 'for i, c in enumerate([]):'),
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
    # L87, other. Caught by: S.test_a_run_with_many_jobs_prints_the_same_lines_in_the_same_order_as_a_run_with_one
    # (the --jobs run ends with exit 3 and no "2 FAILED", the serial one with exit 1).
    ("Held.replay: a failure held under --jobs is counted", "gates/run",
     '        FAILS.extend(self.fails)\n', ''),
    # L138, other. Caught by: R.test_a_failure_gives_exit_code_1_and_counts_the_failures (and nearly every test
    # that wants exit code 1).
    ("fail: a failure is counted", "gates/run",
     '(FAILS if h is None else h.fails).append(msg)', 'pass'),

    # --- check_rates
    # L354, condition (figure). Caught by: R.test_a_rate_whose_arithmetic_is_wrong_is_not_followed_by_an_ok_for_the_rates.
    ("rates: a rate is N x f / D to within 1e-9", "gates/run",
     'if abs(n * r["f_osc_ghz"] / r["divider"] - r["line_rate_gbps"]) > 1e-9:',
     'if abs(n * r["f_osc_ghz"] / r["divider"] - r["line_rate_gbps"]) > 1.0:'),
    # L357, condition (figure). Caught by: R.test_an_oscillator_outside_the_band_is_not_also_an_arithmetic_error,
    # T.test_an_oscillator_outside_the_band_is_named.
    ("rates: an oscillator is in the band to within 1e-9", "gates/run",
     'if not lo - 1e-9 <= r["f_osc_ghz"] <= hi + 1e-9:', 'if not lo - 1.0 <= r["f_osc_ghz"] <= hi + 1.0:'),
    # L362, condition. none found: the one test of it (divider 3) also fails the arithmetic, with the same words.
    ("rates: the alternative's divider is one of the dividers", "gates/run",
     'if alt["divider"] not in dividers or abs(', 'if abs('),
    # L362, condition. Caught by: R.test_the_committed_alternative_whose_arithmetic_is_wrong.
    ("rates: the alternative is N x f / D", "gates/run",
     ' or abs(n * alt["f_osc_ghz"] / alt["divider"] - alt["line_rate_gbps"]) > 1e-9:', ':'),
    # L362, condition (figure). Caught by: R.test_the_committed_alternative_whose_arithmetic_is_wrong.
    ("rates: the alternative is N x f / D to within 1e-9", "gates/run",
     'alt["line_rate_gbps"]) > 1e-9:', 'alt["line_rate_gbps"]) > 1.0:'),

    # --- standings_in, check_standings
    # L384, condition. Caught by: R.test_a_standing_outside_the_list_is_not_followed_by_an_ok_for_the_standings,
    # T.test_a_standing_outside_the_list.
    ("standings: a standing in a node is found", "gates/run", 'if "standing" in node:', 'if False:'),
    # L388, condition. Caught by: the same two (the standing tested is inside services[0].figures[0], a list).
    ("standings: the walk goes into lists", "gates/run", 'elif isinstance(node, list):', 'elif False:'),
    # L401, filter. Caught by: the same two.
    ("standings: spec/interface.json's standings are checked", "gates/run",
     'for rel in ("spec/targets.json", "spec/interface.json"):', 'for rel in ("spec/targets.json",):'),
    # L401, filter. none found (spec/targets.json holds 65 standings; no test changes one).
    ("standings: spec/targets.json's standings are checked", "gates/run",
     'for rel in ("spec/targets.json", "spec/interface.json"):', 'for rel in ("spec/interface.json",):'),

    # --- check_interface
    # L429, condition. Caught by: R.test_the_first_bit_on_the_line_that_is_true_and_not_a_number.
    ("interface: a bool is not the first bit's number", "gates/run",
     'if isinstance(first, bool) or not isinstance(first, int):', 'if not isinstance(first, int):'),
    # L429, condition. Caught by: R.test_the_first_bit_on_the_line_that_is_a_fraction (0.0 == 0 then passes);
    # T.test_the_first_bit_on_the_line_not_stated_in_the_file (None: a crash in the % formatting, guard's words).
    ("interface: the first bit is a whole number", "gates/run",
     'if isinstance(first, bool) or not isinstance(first, int):', 'if isinstance(first, bool):'),

    # --- names_a_file: its three conditions, and the value after '='
    # L469, other. Caught by: T.test_a_controls_command_names_files_inside_the_tree_only (case 5, --setting=...absent.json).
    ("names_a_file: an option's value after '=' is checked", "gates/run",
     '        arg = arg.split("=", 1)[1]\n', '        return None\n'),
    # L470, condition. none found (no test has an argument with '/' and no file-like ending that must fail).
    ("names_a_file: an argument with a '/' names a file", "gates/run",
     'if "/" in arg or "\\\\" in arg or FILE_LIKE.search(arg):', 'if "\\\\" in arg or FILE_LIKE.search(arg):'),
    # L470, condition. none found (case 7's backslashed path ends in .json, so FILE_LIKE still finds it).
    ("names_a_file: an argument with a backslash names a file", "gates/run",
     'if "/" in arg or "\\\\" in arg or FILE_LIKE.search(arg):', 'if "/" in arg or FILE_LIKE.search(arg):'),
    # L470, condition (regex). Caught by: T.test_a_controls_command_names_files_inside_the_tree_only (case 6, absent.json).
    ("names_a_file: an argument ending like a file's name names a file", "gates/run",
     'if "/" in arg or "\\\\" in arg or FILE_LIKE.search(arg):', 'if "/" in arg or "\\\\" in arg:'),

    # --- path_in_tree: each reason it gives (a `return "<reason>"` is not listed automatically; each is made
    # `return None`, the path taken as inside the tree, or its condition loses one part)
    # L480, condition. none found (no test gives an empty path).
    ("path_in_tree: an empty path is refused", "gates/run", 'return "it is empty"', 'return None'),
    # L482, condition. Caught by: T.test_a_controls_command_names_files_inside_the_tree_only (case 7).
    ("path_in_tree: a path with a backslash is refused", "gates/run",
     'return "it is written with a backslash; a path in the registry is written with \'/\'"', 'return None'),
    # L483, condition. The two are one test on POSIX (os.path.isabs is startswith('/') there), so they go together.
    # Caught by: T.test_a_controls_command_names_files_inside_the_tree_only (case 9) and
    # T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate (case 2): an absolute
    # path then falls to "has an empty part", other words.
    ("path_in_tree: an absolute path is refused", "gates/run",
     'if rel.startswith("/") or os.path.isabs(rel) or re.match(', 'if re.match('),
    # L483, condition (regex). none found (no test writes a drive letter; on Windows os.path.isabs holds it too).
    ("path_in_tree: a path with a drive letter is refused", "gates/run",
     ' or re.match(r"\\A[A-Za-z]:", rel):', ':'),
    # L485, filter. Caught by: T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate
    # (case 3, tests/../tests/kept_last.txt then accepted).
    ("path_in_tree: a '..' part is refused", "gates/run", '("..", ".", "")', '(".", "")'),
    # L485, filter. none found.
    ("path_in_tree: a '.' part is refused", "gates/run", '("..", ".", "")', '("..", "")'),
    # L485, filter. none found (an absolute path is refused before this on POSIX; no test writes 'a//b').
    ("path_in_tree: an empty part is refused", "gates/run", '("..", ".", "")', '("..", ".")'),
    # L489, condition. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run ("it does not exist" becomes
    # "it is not a regular file"). In control_set the change runs no more and no less: a script that is not there
    # is then refused there too (control_set lets only "it does not exist" through).
    ("path_in_tree: a path that is not there is refused", "gates/run",
     '        return "it does not exist"\n    if not (stat.S_ISREG(mode)', '        return None\n    if not (stat.S_ISREG(mode)'),
    # L490, condition. none found (no test makes a link).
    ("path_in_tree: a link is refused", "gates/run", 'mode = os.lstat(full).st_mode', 'mode = os.stat(full).st_mode'),
    # L490, condition. Caught by: T.test_a_controls_command_names_files_inside_the_tree_only (case 8, model/gate as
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
    # L513, condition. Caught by: T.test_a_controls_name_is_not_blank_and_not_another_controls (case 11, name ' ').
    ("check_controls: a name that is blank once stripped is none", "gates/run",
     'if not isinstance(name, str) or not name.strip():', 'if not isinstance(name, str) or not name:'),
    # L516, condition. none found (the test's two names are both exactly 'same').
    ("check_controls: names that differ only in white space are the same name", "gates/run",
     'elif name.strip() in seen:', 'elif name in seen:'),
    # L520, other. Caught by: T.test_a_controls_name_is_not_blank_and_not_another_controls (case 12).
    ("check_controls: a second control of the same name is refused", "gates/run",
     'seen.add(name.strip())', 'pass'),
    # L522, condition (three). Each case still fails, by other words (a path, or guard's 'could not be checked').
    # Caught by: R.test_a_control_whose_command_is_not_a_list_of_words_is_named_in_a_plain_run (its three cases:
    # a string, [], a list holding 3).
    ("check_controls: a command that is not a list is refused", "gates/run",
     'if not isinstance(cmd, list) or not cmd or not all(isinstance(a, str) for a in cmd):',
     'if not cmd or not all(isinstance(a, str) for a in cmd):'),
    ("check_controls: an empty command is refused", "gates/run",
     'if not isinstance(cmd, list) or not cmd or not all(isinstance(a, str) for a in cmd):',
     'if not isinstance(cmd, list) or not all(isinstance(a, str) for a in cmd):'),
    ("check_controls: a command with a word that is not text is refused", "gates/run",
     'if not isinstance(cmd, list) or not cmd or not all(isinstance(a, str) for a in cmd):',
     'if not isinstance(cmd, list) or not cmd:'),
    # L526, filter. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run (model/gate/absent.py as the script).
    ("check_controls: a command's script is checked", "gates/run", 'why = under_gate(cmd[0], gate)', 'why = None'),
    # L526, filter. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run (--model .../absent.py),
    # T.test_a_controls_command_names_files_inside_the_tree_only.
    ("check_controls: the files a command's arguments name are checked", "gates/run",
     'for a in (names_a_file(y) for y in cmd[1:]):', 'for a in (names_a_file(y) for y in []):'),
    # L536, condition. none found (no test gives a kept run that is not text; with this removed it still fails, by
    # guard's words, as kept.split raises AttributeError).
    ("check_controls: a kept run that is not text is refused", "gates/run",
     'why = path_in_tree(rel) if isinstance(rel, str) else "it is not a path"',
     'why = path_in_tree(rel) if isinstance(rel, str) else None'),
    # L544, condition. none found (an empty kept run: then an IndexError, guard's words).
    ("check_controls: an empty kept run ends with no verdict", "gates/run",
     'if not lines or lines[-1] != want:', 'if lines[-1] != want:'),

    # --- check_registry
    # L561, condition (three). Caught by: T.test_a_directory_written_without_its_slash;
    # R.test_a_directory_that_starts_with_a_slash_is_not_written_from_the_root;
    # R.test_a_directory_with_a_backslash_is_not_written_from_the_root.
    ("registry: a directory ends with a slash", "gates/run",
     'if not d.endswith("/") or d.startswith("/") or "\\\\" in d:', 'if d.startswith("/") or "\\\\" in d:'),
    ("registry: a directory does not start with a slash", "gates/run",
     'if not d.endswith("/") or d.startswith("/") or "\\\\" in d:', 'if not d.endswith("/") or "\\\\" in d:'),
    ("registry: a directory has no backslash", "gates/run",
     'if not d.endswith("/") or d.startswith("/") or "\\\\" in d:', 'if not d.endswith("/") or d.startswith("/"):'),
    # L597, filter. Caught by: R.test_a_parcel_that_does_not_say_what_its_gate_ends_with_when_it_passes.
    ("registry: a gate says its passed line", "gates/run",
     'for key in ("passed", "not_passed"):', 'for key in ("not_passed",):'),
    # L597, filter. Caught by: R.test_a_parcel_that_does_not_say_what_its_gate_ends_with.
    ("registry: a gate says its not-passed line", "gates/run",
     'for key in ("passed", "not_passed"):', 'for key in ("passed",):'),
    # L602, condition. Caught by: R.test_a_parcel_with_a_control_that_must_pass_and_none_that_must_fail.
    ("registry: a gate needs a control that must fail", "gates/run",
     'if "fail" not in musts or "pass" not in musts:', 'if "pass" not in musts:'),
    # L602, condition. Caught by: R.test_a_parcel_with_a_control_that_must_fail_and_none_that_must_pass.
    ("registry: a gate needs a control that must pass", "gates/run",
     'if "fail" not in musts or "pass" not in musts:', 'if "fail" not in musts:'),
    # L605, other. Caught by: R.test_a_control_whose_command_is_not_a_list_of_words_is_named_in_a_plain_run
    # (absent="ok    registry").
    ("registry: a control's failure withholds the registry's ok", "gates/run",
     'bad += check_controls(p)', 'check_controls(p)'),
    # L671, condition. Caught by: R.test_a_kit_with_no_list_of_its_files_once_the_image_is_pinned (kit 0 then
    # crashes into guard's words).
    ("registry: a kit with no manifest named is refused once the image is pinned", "gates/run",
     'if not k.get("manifest") or not os.path.isfile(', 'if not os.path.isfile('),
    # L671, condition. Caught by: the same test (kit 1, a manifest that is not there).
    ("registry: a kit whose manifest is not there is refused once the image is pinned", "gates/run",
     ' or not os.path.isfile(os.path.join(ROOT, k["manifest"])):', ':'),

    # --- unittest_said, judge_tests, behind_a_mark
    # L694, other. Caught by: R.test_the_lead_s_tests_whose_last_count_is_none_are_not_a_pass_though_ok_follows.
    ("tests: the last count printed is the one read", "gates/run", 'at, n = counts[-1]', 'at, n = counts[0]'),
    # L695, filter. none found (no test prints an OK before unittest's count and no OK after it).
    ("tests: an OK before the count is not unittest saying OK", "gates/run",
     'for l in lines[at + 1:] if', 'for l in lines if'),
    # L711, other. Caught by: T.test_tests_of_which_every_one_was_skipped_are_a_failure.
    ("tests: the skipped count is read", "gates/run", 'skipped = (counts or {}).get("skipped", 0)', 'skipped = 0'),
    # L712, condition. Caught by: T.test_tests_of_which_every_one_was_skipped_are_a_failure.
    ("tests: tests of which every one was skipped are no pass", "gates/run",
     'and not others and skipped < n:', 'and not others:'),
    # L703, other. none found (no test's output holds a character shown() rewrites).
    ("behind_a_mark: a test's line is shown", "gates/run",
     'sys.stdout.write("    | " + shown(l) + "\\n")', 'sys.stdout.write("    | " + l + "\\n")'),
    # L703, other. Caught by: T.test_the_leads_tests_that_fail_are_a_failure_and_what_they_print_is_behind_a_mark.
    ("behind_a_mark: a test's line is behind the mark", "gates/run",
     'sys.stdout.write("    | " + shown(l) + "\\n")', 'sys.stdout.write(shown(l) + "\\n")'),

    # --- run_tests (the earlier verifier's "not run after a failed clearing" and "the clearing before the lead's tests")
    # L733, clearing. Caught by: S.test_a_failure_to_clear_before_the_leads_tests_is_a_failure_and_they_are_not_run.
    ("run_tests: the tree is cleared before the lead's tests", "gates/run",
     '        cleared()\n    except Named as exc:\n        fail("the lead\'s tests (tests/) were not run',
     '        pass\n    except Named as exc:\n        fail("the lead\'s tests (tests/) were not run'),
    # L736, other (a bare return). Caught by: the same test (assertNotIn "the lead's tests (tests/) pass").
    ("run_tests: the lead's tests are not run after a failed clearing", "gates/run",
     'fail("the lead\'s tests (tests/) were not run: %s" % exc)\n        return\n',
     'fail("the lead\'s tests (tests/) were not run: %s" % exc)\n'),

    # --- run_gate_tests
    # L750, condition (a call of still_registered). Caught by:
    # S.test_a_gates_tests_removed_after_the_registry_check_are_a_failure_by_name,
    # S.test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name.
    ("run_gate_tests: the gate is looked at again before its own tests", "gates/run",
     'if not still_registered(p, "before its own tests", "its own tests were not run"):', 'if False:'),
    # L751, continue. none found: in both tests above the tests directory is then not there either, so the step
    # prints its "no tests of gate ... to run" ok beside the FAIL, and no assertion looks for that ok.
    ("run_gate_tests: a gate not as registered has its own tests not run", "gates/run",
     '"its own tests were not run"):\n            continue\n', '"its own tests were not run"):\n            pass\n'),
    # L756, clearing (the earlier verifier's "clearing before a gate's own tests").
    # Caught by: S.test_a_failure_to_clear_before_a_gates_own_tests_is_a_failure_and_they_are_not_run.
    ("run_gate_tests: the tree is cleared before a gate's own tests", "gates/run",
     '            cleared()\n        except Named as exc:\n            fail("gate %s\'s own tests',
     '            pass\n        except Named as exc:\n            fail("gate %s\'s own tests'),
    # L759, continue. Caught by: the same test (assertNotIn "own tests (model/gate/tests) pass").
    ("run_gate_tests: a gate's own tests are not run after a failed clearing", "gates/run",
     'were not run: %s" % (p["id"], rel, exc))\n            continue\n', 'were not run: %s" % (p["id"], rel, exc))\n'),
    # L761, condition. Caught by:
    # R.test_a_gate_s_own_tests_that_need_the_image_are_named_as_not_run_when_the_environment_is_not_as_pinned,
    # T.test_the_tests_of_a_gate_that_needs_the_image_run_through_the_environment.
    ("run_gate_tests: a gate's own tests that need the image are run in it", "gates/run",
     '        if p.get("in_image"):\n            if not environment_as_pinned():',
     '        if False:\n            if not environment_as_pinned():'),
    # L764, continue. Caught by: R.test_a_gate_s_own_tests_that_need_the_image_are_named_as_not_run_... (its mark
    # tests-were-run.txt).
    ("run_gate_tests: tests that need the image are not run when the environment is not as pinned", "gates/run",
     'they need the image" % (p["id"], rel))\n                continue\n', 'they need the image" % (p["id"], rel))\n'),

    # --- steady(): its two patterns (masking is a loosening, NOT_LISTED says so; how narrow each mask is is the
    # refusal, so each removal widens it)
    # L778, regex. Caught by: T.test_a_kept_runs_comparison_masks_what_the_readme_says_and_nothing_else
    # ("in 5.5 s" against "in 6.5 s" must differ).
    ("steady: only a time in whole seconds at the end of a line is masked", "gates/run",
     'STEADY_TIME = re.compile(r" in [0-9]+ s\\Z")', 'STEADY_TIME = re.compile(r" in .+ s\\Z")'),
    # L779, regex. Caught by: the same test ("    python 3.12.3 and more" must differ).
    ("steady: only a line that is nothing but python and a version is masked", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")',
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+")'),

    # --- python_child: its three flags (-B is REQUOTED above, as "run_one: a gate is run without writing compiled
    # files"); its refusal of a prefix inside the tree is the raise at L843, listed automatically
    # L844, flag. Caught by: S.test_every_python_child_of_the_one_command_runs_with_dash_i_and_dash_b.
    ("python_child: a child is started isolated (-I)", "gates/run",
     '[sys.executable, "-I", "-B", "-X", "pycache_prefix=" + prefix]', '[sys.executable, "-B", "-X", "pycache_prefix=" + prefix]'),
    # L844, flag. Caught by: S.test_every_python_child_..., S.test_a_compiled_file_written_again_and_again_during_a_run_is_never_read.
    ("python_child: a child reads no compiled file from the tree (pycache_prefix)", "gates/run",
     '[sys.executable, "-I", "-B", "-X", "pycache_prefix=" + prefix]', '[sys.executable, "-I", "-B"]'),

    # --- image_python: its flags (-B is REQUOTED above, as "run_one: a gate in the image is run without writing
    # compiled files")
    # L853, flag. Caught by: T.FAKE_ENV's assert (e.g. T.test_a_gate_that_needs_the_image_runs_after_the_environment_check),
    # S.test_every_python_child_...
    ("image_python: python3 in the image is started isolated (-I)", "gates/run",
     '["python3", "-I", "-B", "-X", "pycache_prefix="', '["python3", "-B", "-X", "pycache_prefix="'),
    # L853, flag. Caught by: S.test_every_python_child_... (one prefix per python3 after env/run's '--').
    ("image_python: python3 in the image reads no compiled file (pycache_prefix)", "gates/run",
     '["python3", "-I", "-B", "-X", "pycache_prefix=" + PREFIX_IN_IMAGE + os.urandom(8).hex()]', '["python3", "-I", "-B"]'),

    # --- in_place_of_source: each kind it finds
    # L869, condition. Caught by: S.test_what_python_would_load_in_place_of_a_source_is_refused_before_anything_runs,
    # R.test_a_compiled_file_is_cleared_before_anything_is_run_even_when_no_gate_is_run.
    ("in_place_of_source: a compiled file outside a __pycache__ is refused", "gates/run",
     'if name.endswith(".pyc") and os.path.isfile(full):', 'if False:'),
    # L871, condition. Caught by: S.test_what_python_would_load_..._before_anything_runs and ..._at_every_clearing.
    ("in_place_of_source: an extension module is refused", "gates/run",
     'elif name.endswith(EXTENSION) and os.path.isfile(full):', 'elif False:'),
    # L856, filter. Caught by: S.test_what_python_would_load_..._before_anything_runs (.so, .abi3.so, ...linux-gnu.so).
    ("in_place_of_source: a .so is an extension module", "gates/run",
     'EXTENSION = (".so", ".pyd")', 'EXTENSION = (".pyd",)'),
    # L856, filter. Caught by: the same test (zz_mod.pyd).
    ("in_place_of_source: a .pyd is an extension module", "gates/run",
     'EXTENSION = (".so", ".pyd")', 'EXTENSION = (".so",)'),
    # L874, condition. Caught by: the same test (the three package cases).
    ("in_place_of_source: a package beside a module of its name is refused", "gates/run",
     'if d != "__pycache__" and d + ".py" in names:', 'if False:'),
    # L880, condition. Caught by: the same test.
    ("in_place_of_source: a package is a directory holding an __init__", "gates/run", 'if inits:', 'if False:'),
    # L879, filter (three). Caught by: the same test (__init__.py, __init__.pyc, __init__.abi3.so).
    ("in_place_of_source: an __init__.py makes a package", "gates/run",
     'n.endswith((".py", ".pyc") + EXTENSION)', 'n.endswith((".pyc",) + EXTENSION)'),
    ("in_place_of_source: an __init__.pyc makes a package", "gates/run",
     'n.endswith((".py", ".pyc") + EXTENSION)', 'n.endswith((".py",) + EXTENSION)'),
    ("in_place_of_source: an extension __init__ makes a package", "gates/run",
     'n.endswith((".py", ".pyc") + EXTENSION)', 'n.endswith((".py", ".pyc"))'),

    # --- remove_quietly
    # L938, condition (the earlier verifier's islink guard). Caught by:
    # none found since the fifth round (TR6): S.test_a_symlinked_pycache_is_removed_and_never_followed is gone; a linked
    # __pycache__ is now named by R1 (not_plain) before it is reached, and only a link inside a real __pycache__
    # reaches remove_quietly; no test makes one.
    ("remove_quietly: a link is removed, never followed", "gates/run",
     'if not os.path.isdir(path) or os.path.islink(path):', 'if not os.path.isdir(path):'),

    # --- STOPPED (run_one, control_set)
    # L961, other. Caught by: S.test_with_jobs_no_control_starts_after_the_walk_has_stopped.
    ("run_one: a failed clearing stops every control not yet started", "gates/run",
     '        STOPPED.set()\n', '        pass\n'),
    # L1014, condition. none found: the one test runs four gates with --jobs 4, so every gate's control set has
    # started before the clearing fails; it shows only with more gates than jobs.
    ("control_set: a gate whose turn comes after a failed clearing runs no control", "gates/run",
     '    if STOPPED.is_set():\n        return False\n    if not os.path.isdir', '    if False:\n        return False\n    if not os.path.isdir'),
    # L1020, condition. Caught by: S.test_with_jobs_no_control_starts_after_the_walk_has_stopped.
    ("control_set: no control starts after a failed clearing", "gates/run",
     '        if STOPPED.is_set():\n            return False\n', '        if False:\n            return False\n'),

    # --- run_one
    # L964, condition. Caught by: T.test_a_gate_that_needs_the_image_is_not_run_in_another_environment,
    # R.test_a_gate_that_needs_the_image_is_not_run_when_the_environment_is_not_as_pinned.
    ("run_one: a gate that needs the image is run in it", "gates/run", '    if parcel.get("in_image"):\n', '    if False:\n'),

    # --- still_registered: its four failures (the fail lines are listed automatically; each is followed by a
    # `return False`, which the syntax lister does not take, so the automatic removal leaves the step declined
    # with no FAIL)
    # L989, condition. Caught by: S.test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name
    # (the gone directory is then named by the hash's words, not "is not there before its own tests").
    ("still_registered: a gate whose directory went is named as gone", "gates/run",
     'if not os.path.isdir(os.path.join(ROOT, *g.split("/"))):', 'if False:'),
    # L993, condition. Caught by: S.test_a_gates_command_rewritten_after_the_registry_check_is_not_run,
    # S.test_a_gates_tests_removed_after_the_registry_check_are_a_failure_by_name,
    # S.test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control,
    # S.test_a_gate_whose_files_change_in_its_last_step_is_a_failure_by_name_at_the_end.
    ("still_registered: a gate's hash is taken again", "gates/run", 'if now != p.get("gate_sha256"):', 'if False:'),
    # L995, other (return False). Caught by: S.test_a_gates_command_rewritten_... ("GATE X: PASSED" is printed),
    # S.test_a_gates_files_or_pass_lines_changed_... ("PASS  M 1" is printed).
    ("still_registered: a gate whose hash changed is not passed as registered", "gates/run",
     '(its hash is now %s), so %s" % (p["id"], step, now, then))\n        return False\n',
     '(its hash is now %s), so %s" % (p["id"], step, now, then))\n'),
    # L1000, other (return False). none found (no test makes spec/targets.json unreadable during a run).
    ("still_registered: a gate whose pass lines cannot be read is not passed as registered", "gates/run",
     '(%s), so %s" % (p["id"], step, exc, then))\n        return False\n',
     '(%s), so %s" % (p["id"], step, exc, then))\n        lines_now = p.get("pass_lines_sha256")\n'),
    # L1001, condition. Caught by: S.test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control
    # (its second case).
    ("still_registered: a gate's pass lines are hashed again", "gates/run",
     '    if lines_now != p.get("pass_lines_sha256"):\n        fail("gate %s:', '    if False:\n        fail("gate %s:'),
    # L1004, other (return False). Caught by: the same test ("PASS  M 1" is printed).
    ("still_registered: a gate whose pass lines changed is not passed as registered", "gates/run",
     '% (p["id"], step, lines_now, then))\n        return False\n', '% (p["id"], step, lines_now, then))\n'),

    # --- control_set
    # L1022, condition (a call of still_registered). Caught by:
    # S.test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control.
    ("control_set: the gate is looked at again before each control", "gates/run",
     'if not still_registered(parcel, step, then):',
     'if not step.startswith("before its control") and not still_registered(parcel, step, then):'),
    # L1023, other (return False). Caught by: the same test ("PASS  M 1" is printed).
    ("control_set: a gate not as registered runs no more controls", "gates/run",
     '        if verdict == "unregistered":\n            return False', '        if verdict == "unregistered":\n            continue'),
    # (TR6: the entry this comment was for is gone; see below.)
    # (TR6) gone: 'control_set: a control whose script is not a file inside the tree is not run'. control_set (now
    # control_set + controls_of) no longer checks a control's script; its path_in_tree test and `continue` are gone. Now:
    # R3 before anything runs: command_faults L523-525 (REQUOTED 'check_controls: a command's script is checked'); R2
    # just before the run: run_one L1156-1159, not_source_text L1105-1130 (NEW 'run_one: a script is read and must be
    # source text', and the not_source_text entries). controls_of L1235-1236 `if verdict == "refused": continue` only
    # keeps a second FAIL off (not a refusal).

    # --- run_gates
    # L1102, condition (the earlier verifier's `if done:`). Caught by:
    # S.test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name (--controls=X: "the controls of
    # no gate were run"), S.test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control.
    ("run_gates: a gate whose controls did not all run is not counted as run", "gates/run",
     '            if done:\n', '            if True:\n'),
    # L1111, condition (a call of still_registered). Caught by:
    # S.test_a_gates_command_rewritten_after_the_registry_check_is_not_run.
    ("run_gates: the gate is looked at again before it is run on the work", "gates/run",
     'if not still_registered(parcel, step, then):',
     'if step != "before it was run on the parcel\'s work" and not still_registered(parcel, step, then):'),
    # L1112, continue. Caught by: the same test ("GATE X: PASSED" is printed).
    ("run_gates: a gate not as registered is not run on the work", "gates/run",
     '    if not still_registered(parcel, step, then):\n        return "unregistered", ""\n',
     '    if not still_registered(parcel, step, then):\n        pass\n'),

    # --- hashes_at_the_end, and its call in main
    # L1124, filter (a call of still_registered). Caught by:
    # S.test_a_gate_whose_files_change_in_its_last_step_is_a_failure_by_name_at_the_end.
    ("hashes_at_the_end: every gate is looked at once more", "gates/run",
     'if not still_registered(p, "at the end of the run", "the run gives no pass")]', 'if False]'),
    # L1125, condition. Caught by: the same test (assertNotIn the end's ok).
    ("hashes_at_the_end: no ok when a gate is not as registered", "gates/run", '    if not held_up:\n', '    if True:\n'),
    # L1298, other. Caught by: the same test.
    ("main: the gates' hashes are taken again at the end", "gates/run",
     '        guard("the gates at the end of the run", hashes_at_the_end, reg)\n', '        pass\n'),

    # --- keep_out (MANUAL's "main: the process is closed to others" removes the call; these are inside it)
    # L1136, condition. Caught by: K.test_on_linux_the_process_is_made_not_dumpable.
    ("keep_out: on Linux the process is closed", "gates/run", 'if sys.platform.startswith("linux"):', 'if False:'),
    # L1139, figure. Caught by: K.test_on_linux_the_process_is_made_not_dumpable.
    ("keep_out: the process is made not dumpable", "gates/run", 'libc.prctl(4, 0, 0, 0, 0)', 'libc.prctl(4, 1, 0, 0, 0)'),

    # --- options
    # L1164, condition. Caught by: S.test_a_selection_given_twice_or_with_the_whole_is_refused
    # (("--controls", "--controls=A")).
    ("options: --controls=ID after --controls is refused", "gates/run",
     '(given is not ALL or selection is not ALL)', '(selection is not ALL)'),
    # L1164, condition. Caught by: the same test (("--controls=A", "--controls")).
    ("options: --controls after --controls=ID is refused", "gates/run",
     '(given is not ALL or selection is not ALL)', '(given is not ALL)'),
    # L1189, condition. Caught by: S.test_jobs_where_no_controls_run_is_refused_before_anything_runs.
    ("options: --jobs without --controls is refused", "gates/run",
     'if jobs is not None and (selection is None or "--hash" in flags):', 'if jobs is not None and ("--hash" in flags):'),

    # --- selected_ids
    # L1222, other. Caught by: S.test_a_part_run_says_on_a_line_of_its_own_which_gates_controls_were_run_and_which_were_not,
    # S.test_a_selection_of_gates_can_never_give_a_pass.
    ("selected_ids: the registered gates are kept to name those whose controls were not run", "gates/run",
     '    REGISTERED[:] = registered\n', '    pass\n'),
    # L1223, other. Caught by: S.test_a_gate_registered_after_the_selection_was_checked_cannot_turn_a_part_run_into_a_pass.
    ("selected_ids: the walk uses the one reading the selection was checked against", "gates/run",
     '    REGISTRY.append(reg)\n', '    pass\n'),

    # --- main
    # L1278, clearing (the clearing at the start). Caught by:
    # S.test_what_python_would_load_in_place_of_a_source_is_refused_before_anything_runs,
    # R.test_a_compiled_file_is_cleared_before_anything_is_run_even_when_no_gate_is_run.
    ("main: the tree is cleared before anything is run", "gates/run",
     '        cleared()\n    except Named as exc:\n        fail("before anything was run',
     '        pass\n    except Named as exc:\n        fail("before anything was run'),
    # L1305, condition. Caught by: S.test_a_part_run_says_on_a_line_of_its_own_..., S.test_a_selection_of_gates_can_never_give_a_pass.
    ("main: a selection whose gates' controls did not all run is a part run", "gates/run",
     '    if isinstance(selected, set):\n', '    if False:\n'),
    # L1308, condition. Caught by: S.test_a_part_run_says_on_a_line_of_its_own_...
    ("main: a part run says which gates' controls were not run", "gates/run",
     '    if not_run:\n        print("PART RUN', '    if False:\n        print("PART RUN'),
    # L1315, other. Caught by: S.test_a_selection_runs_the_named_gates_controls_only_and_everything_else_as_before
    # (its last line).
    ("main: a part run of some controls without the tests prints no pass", "gates/run",
     'print("part run (the tests were not run; the controls of %s were not run): no pass given (%d notes)"',
     'print("all checks passed (the controls of %s were not run) (%d notes)"'),
    # L1322, other. Caught by: S.test_a_selection_of_gates_can_never_give_a_pass (assertNotIn "all checks passed").
    ("main: a part run of some controls prints no pass", "gates/run",
     'print("part run (the controls of %s were not run): no pass given (%d notes)" % (shown(gates_named(not_run)), len(NOTES)))',
     'print("all checks passed (%d notes)" % len(NOTES))'),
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
    # L1508, other. Caught by: T.test_a_control_whose_command_is_not_there_is_refused_before_anything_runs,
    # T.test_a_controls_entry_is_checked_in_a_plain_run, S.test_a_script_or_kept_run_outside_its_gate_is_refused_before_anything_runs.
    ("main: what a registered gate runs is held to its directory before anything runs (R3)", "gates/run",
     'faults = registry_faults(reg0) if reg0 else []', 'faults = []'),
    # L539, other. none found (no test gives a registry with no list of registered parcels; check_registry's guard
    # then fails by other words). A registry that is not an object never gets here: see the faults.
    ("registry_faults: a registry with no list of registered parcels is a fault", "gates/run",
     'return ["registry: gates/parcels.json has no list of registered parcels"]', 'return []'),
    # L546, other. Caught by: T.test_a_gates_own_command_is_held_as_a_controls_is,
    # S.test_a_script_or_kept_run_outside_its_gate_is_refused_before_anything_runs (X's own command, two cases).
    ("registry_faults: a gate's own command is held to its directory", "gates/run",
     'said += command_faults("registry: parcel %s, the gate\'s own command" % p.get("id"), p.get("command"), gate)', 'pass'),
    # L549, other. none found (no test gives controls that are not a list; check_registry then fails by guard's words).
    ("registry_faults: controls that are not a list are a fault", "gates/run",
     'said.append("registry: parcel %s: its controls are not a list" % p.get("id"))', 'pass'),
    # L554, other. Was NOT_REFUSALS' fail("%s: the entry is not an object" % what) in check_controls, unreachable
    # there; now reachable, as registry_faults runs before check_registry. none found (no test gives a control
    # that is not an object; with the removal check_registry's musts line raises AttributeError and guard fails
    # 'registry could not be checked').
    ("registry_faults: a control that is not an object is a fault", "gates/run",
     'said.append("%s: the entry is not an object" % what)', 'pass'),
    # L556, other. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run (cases 2, 3),
    # T.test_a_control_whose_command_is_not_there_is_refused_before_anything_runs,
    # T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate,
    # S.test_a_directory_named_as_a_script_is_refused_before_anything_runs.
    ("registry_faults: every control's command is held to its gate's directory", "gates/run",
     'said += command_faults(what, c.get("command"), gate)', 'pass'),
    # L559, other. CENTRAL ('its kept run (%s) is not a file inside the tree'; the words are now "is not a regular
    # file under the gate's directory"). With the removal a missing kept run reaches check_controls' open:
    # FileNotFoundError, which guard does not take, a traceback. Caught by:
    # T.test_a_controls_entry_is_checked_in_a_plain_run (case 5, CENTRAL's own), T.test_a_control_with_no_kept_run,
    # T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate,
    # T.test_a_control_that_must_pass_is_held_to_its_kept_run_too,
    # S.test_a_script_or_kept_run_outside_its_gate_is_refused_before_anything_runs.
    ("registry_faults: a kept run not under its gate is a fault (CENTRAL: 'its kept run (%s) is not a file inside the tree')", "gates/run",
     'said.append("%s: its kept run (%s) is not a regular file under the gate\'s directory: %s" % (what, c.get("kept"), why))', 'pass'),
    # L530, other. CENTRAL. Caught by: T.test_a_controls_entry_is_checked_in_a_plain_run (case 2, CENTRAL's own),
    # T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate (5, 6, 7),
    # T.test_a_gates_own_command_is_held_as_a_controls_is, T.test_a_controls_name_is_not_blank_and_not_another_controls (13).
    ("command_faults: a word naming no file inside the tree is a fault (CENTRAL: 'its command names %s, which is not a file inside the tree')", "gates/run",
     'said.append("%s: its command names %s, which is not a file inside the tree: %s" % (what, a, why))', 'pass'),
    # L521, other. CENTRAL. With the removal a string command is read word by letter (cmd[0] 'm': "does not exist"),
    # [] raises IndexError in main (a traceback). Caught by:
    # T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate (its last two cases).
    # CENTRAL's own test, R.test_a_control_whose_command_is_not_a_list_of_words_is_named_in_a_plain_run, is a
    # gate_copy test and also looks for "FAIL  registry: parcel M, control 'c-pass': ..." where OC5 prints "FAIL
    # before anything was run: registry: ...": it fails on the unbroken tree. Re-point CENTRAL's test to the T test.
    ("command_faults: a command that is not a list of words is a fault (CENTRAL: 'its command is not a list of words')", "gates/run",
     '        return ["%s: its command is not a list of words" % what]\n', '        pass\n'),
    # L512, condition. Caught by: T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate
    # (spec/budget.py as the script), T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate
    # (tests/zz_kept_last.txt), T.test_a_gates_own_command_is_held_as_a_controls_is,
    # S.test_a_script_or_kept_run_outside_its_gate_is_refused_before_anything_runs.
    ("under_gate: a path outside the gate's directory is a fault", "gates/run",
     'if why is None and not rel.startswith(gate.rstrip("/") + "/"):', 'if False:'),
    # L512, condition. Caught by: T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate
    # (model/gate2/zz_kept_last.txt), T.test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate
    # (model/gate2/zz.py).
    ("under_gate: the gate's directory is compared by whole components", "gates/run",
     'rel.startswith(gate.rstrip("/") + "/")', 'rel.startswith(gate.rstrip("/"))'),

    # --- R1: not_plain and the walk (tree_files and gate_hash refuse nothing of their own: they lean on R1)
    # L991, other. Caught by: P.test_not_plain_names_each_kind; on Linux also
    # S.test_a_symbolic_link_of_any_kind_is_refused_by_name_and_never_followed,
    # S.test_what_r1_refuses_is_refused_at_every_clearing_not_only_at_the_start.
    ("not_plain: a symbolic link is named", "gates/run", 'return "a symbolic link"', 'return None'),
    # L995, other. Caught by: P.test_not_plain_names_each_kind; on Linux S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name.
    ("not_plain: a regular file with more than one link is named", "gates/run",
     'return None if st.st_nlink == 1 else "a regular file with %d links (a hard link)" % st.st_nlink', 'return None'),
    # L995, figure. Caught by: P.test_not_plain_names_each_kind (2 links), on Linux S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name.
    ("not_plain: one link and no more", "gates/run", 'st.st_nlink == 1 else', 'st.st_nlink <= 2 else'),
    # L997, other. Caught by: P.test_not_plain_names_each_kind; on Linux S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name,
    # S.test_what_r1_refuses_is_refused_at_every_clearing_not_only_at_the_start.
    ("not_plain: a FIFO is named", "gates/run", 'return "a FIFO"', 'return None'),
    # L999, other. Caught by: P.test_not_plain_names_each_kind; on Linux S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name.
    ("not_plain: a socket is named", "gates/run", 'return "a socket"', 'return None'),
    # L1000, other. Caught by: P.test_not_plain_names_each_kind (S_IFCHR, S_IFBLK; no test makes a device).
    ("not_plain: a device is named", "gates/run", 'return "a device"', 'return None'),
    # L1035, other. Caught by (Linux only; each skips elsewhere): S.test_a_symbolic_link_of_any_kind_is_refused_by_name_and_never_followed,
    # S.test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name, S.test_what_r1_refuses_is_refused_at_every_clearing_not_only_at_the_start.
    ("clear_bytecode: what not_plain names stops the run", "gates/run", 'shapes.append((full, why))', 'pass'),
    # L1028, filter. os.walk lists a link to a directory among dirs. Caught by (Linux only):
    # S.test_a_symbolic_link_of_any_kind_is_refused_by_name_and_never_followed (calib/gate/spec, tests/zz_dir,
    # tests/linked/__pycache__, third_party/zz_linked).
    ("clear_bytecode: directories are looked at as well as files", "gates/run", 'for name in dirs + names:', 'for name in names:'),
    # L1024, condition (a loosening widened: every .git passed over). Caught by:
    # S.test_a_git_directory_below_the_top_is_walked_and_cleared_like_any_other.
    ("clear_bytecode: only the tree's own top-level .git is passed over", "gates/run",
     'if os.path.normcase(base) == os.path.normcase(ROOT):\n            for top', 'if True:\n            for top'),
    # L1006, condition (a loosening widened: third_party2/ taken as under third_party/). Caught by:
    # S.test_an_as_fetched_directory_is_compared_by_whole_components.
    ("under_component: an as-fetched directory is compared by whole components", "gates/run",
     'base == f or base.startswith(f + os.sep)', 'base.startswith(f)'),
    # L1337, clearing. none found (no test makes a link, a FIFO or what Python would load in place of a source in
    # the gate's last step; S.test_a_gate_whose_files_change_in_its_last_step_is_a_failure_by_name_at_the_end writes
    # a .txt, which the hash names either way).
    ("hashes_at_the_end: the tree is cleared before the last look", "gates/run",
     '    cleared()\n    held_up', '    pass\n    held_up'),

    # --- R2: not_source_text, and its call in run_one
    # L1156, other. Caught by: S.test_what_is_run_as_a_script_must_be_source_text.
    ("run_one: a script is read and must be source text", "gates/run", 'why = not_source_text(command[0])', 'why = None'),
    # L1115, other. Through the command R3 has refused a script that is not there; only one that goes during the
    # run reaches it. Caught by: P.test_not_source_text_names_each_kind (tests/zz_absent.py).
    ("not_source_text: a script that is not there is refused", "gates/run",
     '        return "it does not exist"\n    if not stat.S_ISREG(st.st_mode):', '        return None\n    if not stat.S_ISREG(st.st_mode):'),
    # L1117, other. Through the command R3 refuses a directory first. Caught by: P.test_not_source_text_names_each_kind
    # (tests/zz_dir.py; the link case on Linux).
    ("not_source_text: a script that is not a regular file is refused", "gates/run",
     'return "it is not a regular file"\n    with open', 'return None\n    with open'),
    # L1113, other. Through the command R1 names a link first. Caught by: P.test_not_source_text_names_each_kind
    # (its link case, added on Linux only; none found elsewhere).
    ("not_source_text: a link is not followed", "gates/run", '        st = os.lstat(full)\n', '        st = os.stat(full)\n'),
    # L1120, condition. Caught by: P.test_not_source_text_names_each_kind, S.test_what_is_run_as_a_script_must_be_source_text
    # (a compiled file then falls to "it holds a NUL byte": other words).
    ("not_source_text: what begins as a compiled file is refused", "gates/run", 'if data[2:4] == b"\\r\\n":', 'if False:'),
    # L1122, condition. Caught by: P.test_not_source_text_names_each_kind, S.test_what_is_run_as_a_script_must_be_source_text.
    ("not_source_text: what begins as a zip is refused", "gates/run", 'if data.startswith(ZIP_SIGNATURES):', 'if False:'),
    # L1102, filter (three). Caught by: P.test_not_source_text_names_each_kind (each member); the first also by
    # S.test_what_is_run_as_a_script_must_be_source_text (zipfile writes PK\x03\x04 first).
    ("not_source_text: a zip's local header is a zip's beginning", "gates/run",
     'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x05\\x06", b"PK\\x07\\x08")', 'ZIP_SIGNATURES = (b"PK\\x05\\x06", b"PK\\x07\\x08")'),
    ("not_source_text: an empty zip's end record is a zip's beginning", "gates/run",
     'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x05\\x06", b"PK\\x07\\x08")', 'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x07\\x08")'),
    ("not_source_text: a spanned zip's mark is a zip's beginning", "gates/run",
     'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x05\\x06", b"PK\\x07\\x08")', 'ZIP_SIGNATURES = (b"PK\\x03\\x04", b"PK\\x05\\x06")'),
    # L1124, condition. Caught by: P.test_not_source_text_names_each_kind (zz_nul.py),
    # S.test_what_is_run_as_a_script_must_be_source_text (text with a zip after it).
    ("not_source_text: a NUL byte is refused", "gates/run", 'if b"\\0" in data:', 'if False:'),
    # L1129, other. Caught by: P.test_not_source_text_names_each_kind (zz_latin.py),
    # S.test_what_is_run_as_a_script_must_be_source_text (latin-1).
    ("not_source_text: text that is not UTF-8 is refused", "gates/run", 'return "it is not UTF-8 (%s)" % exc', 'return None'),

    # --- R4: summary_counts and judge_tests
    # L785, condition. Caught by: T.test_an_expected_failure_or_an_unexpected_success_is_not_a_pass ("OK (expected
    # failures=1)" then passes).
    ("judge_tests: an expected failure or an unexpected success is no pass", "gates/run",
     'is not None and not others and skipped', 'is not None and skipped'),
    # L782, other. none found: no test makes unittest print an OK this command does not read (P holds
    # summary_counts alone, not judge_tests).
    ("judge_tests: a summary this command does not read is no pass", "gates/run",
     'counts = summary_counts(said) if said is not None else None',
     'counts = (summary_counts(said) or {}) if said is not None else None'),
    # L759, condition. none found: P's one unbracketed case ('skipped=2') is refused by the part's pattern all the
    # same; with the removal 'OK (skipped=12' would be read as skipped=1.
    ("summary_counts: only a summary in brackets is read", "gates/run",
     'if not (said.startswith("(") and said.endswith(")")):', 'if False:'),
    # L764, condition. The removal passes over a part not in the form. Caught by: P.test_summary_counts_reads_only_its_form
    # ('(skipped=x)', '(Skipped=1)', '(skipped=1,expected failures=1)' give {} where it wants None).
    ("summary_counts: a part not in the form is not read", "gates/run",
     'if not m or m.group(1) in counts:\n            return None',
     'if not m:\n            continue\n        if m.group(1) in counts:\n            return None'),
    # L764, condition. Caught by: P.test_summary_counts_reads_only_its_form ('(skipped=1, skipped=1)').
    ("summary_counts: a count given twice is not read", "gates/run", 'if not m or m.group(1) in counts:', 'if not m:'),
    # L750, regex. Caught by: P.test_summary_counts_reads_only_its_form ('(skipped=1,expected failures=1)').
    ("summary_counts: a part ends with its number", "gates/run",
     'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=([0-9]+)\\Z")', 'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=([0-9]+)")'),
    # L750, regex. Caught by: P.test_summary_counts_reads_only_its_form ('(skipped=\u0661)').
    ("summary_counts: a count's digits are ASCII digits", "gates/run",
     'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=([0-9]+)\\Z")', 'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=(\\d+)\\Z")'),
    # L750, regex. Caught by: P.test_summary_counts_reads_only_its_form ('(Skipped=1)').
    ("summary_counts: a count's name is lower case", "gates/run",
     'SUMMARY_PART = re.compile(r"\\A([a-z][a-z ]*)=([0-9]+)\\Z")', 'SUMMARY_PART = re.compile(r"\\A([A-Za-z][A-Za-z ]*)=([0-9]+)\\Z")'),

    # --- R5: the lock and the stops
    # L939, condition. Caught by: S.test_with_jobs_no_control_starts_after_the_walk_has_stopped (the threads that are
    # in their clearing when the walk stops start their control: a start after the stop).
    ("python_child: a gate's process is not started once the walk has stopped", "gates/run",
     '            if STOPPED.is_set():\n                return None\n', '            if False:\n                return None\n'),
    # L938, other (the lock). none found: the look and the start stop being one step, a race of microseconds no
    # test can make happen.
    ("python_child: the look at the stop and the start are one step under START", "gates/run",
     '        with START:\n            if STOPPED.is_set():', '        if True:\n            if STOPPED.is_set():'),
    # L1137, other (the lock). none found: the same race, from the side that sets the stop.
    ("stop_the_walk: the stop is set under START", "gates/run", '    with START:\n        STOPPED.set()', '    if True:\n        STOPPED.set()'),
    # L1216, other. Caught by: S.test_with_jobs_no_control_starts_after_the_walk_has_stopped (its second part: a
    # control with no name stops the walk with a KeyError; with the removal events["stops"] is empty).
    ("control_set: every stop of the walk holds back every control not yet started", "gates/run",
     'except BaseException:\n        stop_the_walk()', 'except BaseException:\n        pass'),
    # L1231-1232, other (return False). With the removal a gate whose last control was held back by the stop is
    # counted as run (one FAIL more, "it must ... did not"). none found: under a stop the run has failed already,
    # and same_but_for_the_stop leaves out control and PART RUN lines; the PART RUN line is the only difference.
    ("control_set: a control held back by the stop is not counted as run", "gates/run",
     '        if verdict == "stopped":\n            return False', '        if verdict == "stopped":\n            continue'),

    # --- R6: steady, each masking rule's bounds (each removal widens a mask)
    # L851, regex (the anchor). Caught by: T.test_a_kept_runs_comparison_masks_what_the_readme_says_and_nothing_else
    # ("took in 5 s, then" against "took in 6 s, then").
    ("steady: a time is masked only at the very end of a line", "gates/run",
     'STEADY_TIME = re.compile(r" in [0-9]+ s\\Z")', 'STEADY_TIME = re.compile(r" in [0-9]+ s")'),
    # L851, regex. Caught by: the same test ("in \u0665 s" against "in 6 s").
    ("steady: a time's digits are ASCII digits", "gates/run",
     'STEADY_TIME = re.compile(r" in [0-9]+ s\\Z")', 'STEADY_TIME = re.compile(r" in \\d+ s\\Z")'),
    # L852, regex. Caught by: the same test ("python 3.12.3" and "    python 3.12.3" must differ).
    ("steady: the version line begins with eight spaces", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")', 'STEADY_PYTHON = re.compile(r"\\s*python [0-9]+(\\.[0-9]+)+\\Z")'),
    # L852, regex. Caught by: the same test ("        python  3.12.3").
    ("steady: one space between python and its version", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")', 'STEADY_PYTHON = re.compile(r"        python +[0-9]+(\\.[0-9]+)+\\Z")'),
    # L852, regex. Caught by: the same test ("        python \u0663.12.3").
    ("steady: a version's digits are ASCII digits", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")', 'STEADY_PYTHON = re.compile(r"        python \\d+(\\.\\d+)+\\Z")'),
    # L852, regex. Caught by: the same test ("        python 3" against "        python 4", WOC4's O4).
    ("steady: a version has two numbers at least", "gates/run",
     'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)+\\Z")', 'STEADY_PYTHON = re.compile(r"        python [0-9]+(\\.[0-9]+)*\\Z")'),
    # L866, other. Caught by: the same test ("FAIL  x\u3000", "FAIL  x\x0c"), P.test_steady_is_the_rule_the_readme_says.
    ("steady: only a space, a tab and a carriage return are dropped at a line's end", "gates/run",
     'line.rstrip(STEADY_END)', 'line.rstrip()'),
    # L861, other. Caught by: the same test (its \x0b, \x1c, \x85 cases), P.test_steady_is_the_rule_the_readme_says
    # ("a\n\n" gives ["a"] where it wants ["a", ""]).
    ("steady: lines end at a line feed only", "gates/run", 'lines = text.split("\\n")', 'lines = text.splitlines()'),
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
    # "the entry is not an object" (check_controls) has no test: a control that is not an object stops the registry
    # check at gates/run's musts line (c.get on a non-object) before check_controls is reached; a finding for the lead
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
            for case in getattr(st, "cases", []):        # match (TR5: WTR4's L3; none of the seven files has one now)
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
            new = lines[:a - 1] + [lines[a - 1][:len(lines[a - 1]) - len(lines[a - 1].lstrip())] + word] + lines[b:]
            out.append({"id": "A%s%d" % (PREFIX[rel], a), "name": name, "file": rel, "text": "\n".join(new), "auto": True})
    for i, (name, rel, old, new) in enumerate(MANUAL):
        text = read(rel)
        n = text.count(old)
        if n != 1:
            out.append({"id": "H%02d" % i, "name": name, "file": rel, "text": None, "auto": False, "why": "the text occurs %d times" % n})
        else:
            out.append({"id": "H%02d" % i, "name": name, "file": rel, "text": text.replace(old, new), "auto": False})
    for m in out:
        m["central"] = central_for(m["name"])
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
    "gates/run": ["tests.test_run"],
    "sim/spice.py": ["tests.test_sim"],
    "env/run": ["tests.test_env"],
    "spec/budget.py": ["tests.test_p0a", "tests.test_budget"],
    "spec/pad.py": ["tests.test_budget"],
}
NEW_FILES = {
    "spec/budget.py": ["tests.test_budget", "tests.test_refusals_budget"],
    "spec/pad.py": ["tests.test_budget"],
    "spec/profile.py": ["tests.test_refusals_profile"],
    "spec/extractors.py": ["tests.test_refusals_profile"],
    "gates/run": ["tests.test_refusals_run"],
    "sim/spice.py": ["tests.test_refusals_spice"],
    "env/run": ["tests.test_refusals_env"],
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
        with io.open(argv[argv.index("--names-for") + 1], encoding="utf-8") as f:
            names_for = json.load(f)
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
    here = tree_hash()
    for flag in ("--prior", "--survivors-of"):
        if flag in argv:
            of = tree_of(argv[argv.index(flag) + 1])
            if of != here:
                return refuse("%s %s is of another tree (its tree: %s; this tree: %s)" % (flag, argv[argv.index(flag) + 1], of, here))
    muts = [m for m in every if not only or only in m["name"] or only == m["id"]]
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
        "each removal on the tests named for it in %s (a part run)" % argv[argv.index("--names-for") + 1]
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
