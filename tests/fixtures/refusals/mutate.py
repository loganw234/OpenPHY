"""The removal harness: list every refusal in the files of FILES (seven: spec/profile.py, spec/extractors.py,
gates/run, sim/spice.py, env/run, spec/budget.py, spec/pad.py), and remove each one in turn.

    python -I tests/fixtures/refusals/mutate.py list          # the list, with counts, the cross-check, and what is refused
    python -I tests/fixtures/refusals/mutate.py run  --tests existing|all|new [--workers 3] [--only SUBSTRING or ID]
                       [--ids ID,ID,...] [--file spec/budget.py] [--out FILE] [--prior FILE] [--survivors-of FILE]
                       [--weaken W1-...,W2-...] [--timeout SECONDS] [--with-gates-run]

Run it from the root of the tree. On aibox: OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tests/fixtures/refusals/mutate.py run ...
(env/run does not send build/, so give --out a path that env/run brings back, under build/, and read files such as --prior from the tree.)
--only S         the removals whose id is S or whose name holds S
--ids A,B,...    the removals with exactly these ids (an id that is no removal's is refused)
--file F         only the removals in the file F
--names T,T,...  run only these tests (test ids, as module.Class.test_name), on the unbroken tree and on each removal:
                 a part run, to show what given tests catch in seconds where the whole modules take minutes a removal;
                 its record says so on its second line, and a removal no test named catches is SURVIVED in it only
--prior FILE     an earlier --out file of this same tree: a removal it shows SURVIVED runs the new tests first
--survivors-of FILE  only the removals FILE shows SURVIVED; FILE must be of this same tree
--weaken ...     spoil the new tests in the copy (see WEAK) to show that the removal run notices tests that test nothing
--with-gates-run a run that would start gates/run's tests (minutes each) is refused without it

What is listed. A refusal is found by reading the syntax tree, not by text search:
  fail(...)           a call of the name fail                (gates/run)
  raise ...           any raise                              (every file)
  errors.append(...)  the loader's list of what is wrong     (spec/profile.py)
  return N, N > 0     an exit code that refuses, and return UNREACHED   (gates/run and env/run)
and then the ones that are not a call, a raise or an exit code, written out by hand in MANUAL below: a condition of
a verdict, a branch that withholds an ok, a check that must come before what it guards, a figure. Beside MANUAL,
NOT_LISTED says, for each place a reader may take for a refusal and that is not listed, why it is not one.

Removing a refusal: the statement is replaced by `pass` (an exit code by `return 0`; and, when the next statement is
`bad += 1`, that goes too, so the check's own count does not remember what was removed). A hand-written removal
replaces one text that occurs exactly once. Two removals whose texts are the same (by hand or automatic), or a
removal that changes nothing, are refused by `list` and by `run`, both named: a run would count one thing twice.

What a run does. The unbroken tree is run first, twice, the same way every removal is (below), on the tests of every
file that has a removal in the run and on tests/test_refusals_harness.py; every test must pass both times, the two
runs must name the same tests (a name that changes between runs, such as a temporary path in a subtest's name,
would read as a catch under every removal), and the names of the tests that passed are kept. Then each removal is
made in a private copy of the tree and the tests that bear on its file are run there (a removal in LIMITED: only the
tests named there, and its line says so), to the end (no -f), by `python -I -B`, so no compiled file is written in
the copy: every test that fails or errors is recorded by its name (each test's
result is written by the runner to a file of its own, so nothing a test prints can pass for a result) and written
to --out. The word for a removal is:
  CAUGHT    at least one test that passed on the unbroken tree failed or errored; and, if the removal is in CENTRAL,
            each test CENTRAL names for it is among them
  MISSED    tests failed, but not the one CENTRAL names for this removal
  UNLOADED  no test that passed on the unbroken tree failed, and a test module could not be loaded
  UNNAMED   the run failed (an exit code that is not 0, or an error that names no test method) and no test that
            passed on the unbroken tree failed
  SURVIVED  the tests pass with the refusal gone
  TIMEOUT   the run did not end in --timeout seconds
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
     '    return None, text\n\n\ndef control_set', '    return "not passed", text\n\n\ndef control_set'),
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
     'if proc.returncode == 0 and n and said is not None:', 'if n and said is not None:'),
    ("tests: ok only when a test ran", "gates/run",
     'if proc.returncode == 0 and n and said is not None:', 'if proc.returncode == 0 and n is not None and said is not None:'),
    ("tests: ok only when unittest said OK after its count", "gates/run",
     'if proc.returncode == 0 and n and said is not None:', 'if proc.returncode == 0 and n:'),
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
    ("run_one: compiled files are cleared before a gate is run", "gates/run", '    cleared()\n    cmd = PY', '    cmd = PY'),
    ("clear_bytecode: a __pycache__ is removed", "gates/run", 'if "__pycache__" in dirs:', 'if False:'),
    ("clear_bytecode: a .pyc beside its source is removed", "gates/run", 'if name.endswith((".pyc", ".pyo")):', 'if False:'),
    ("run_one: a gate is run without writing compiled files", "gates/run", 'cmd = PY + ["-B", os.path.join(ROOT, command[0])] + command[1:]', 'cmd = PY + [os.path.join(ROOT, command[0])] + command[1:]'),
    ("run_one: a gate in the image is run without writing compiled files", "gates/run", '"python3", "-I", "-B"] + command', '"python3", "-I"] + command'),
    ("IN_IMAGE: inside the image the check is run directly", "gates/run", 'IN_IMAGE = os.environ.get("OPENPHY_IN_IMAGE") == "1"', 'IN_IMAGE = False'),
    ("run_one: inside the image the gate is run directly", "gates/run", 'if not IN_IMAGE:\n            cmd =', 'if True:\n            cmd ='),
    ("main: the process is closed to others", "gates/run", '    keep_out()\n    try:\n        selected', '    try:\n        selected'),
    # TR3, 2026-12-10: places the verifier (WTR) found that the list did not hold
    ("registry: a parent listed after its child overlaps", "gates/run",
     'if a.startswith(b) or b.startswith(a):', 'if b.startswith(a):'),
    ("registry: a child listed after its parent overlaps", "gates/run",
     'if a.startswith(b) or b.startswith(a):', 'if a.startswith(b):'),
    ("run_one: the environment is checked before the gate is run, not after", "gates/run",
     '        if not environment_as_pinned():\n            return None, ""\n'
     '        if not IN_IMAGE:\n            cmd = PY + [os.path.join(ROOT, "env", "run"), "--", "python3", "-I", "-B"] + command\n'
     '    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)\n',
     '        if not IN_IMAGE:\n            cmd = PY + [os.path.join(ROOT, "env", "run"), "--", "python3", "-I", "-B"] + command\n'
     '    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)\n'
     '    if parcel.get("in_image") and not environment_as_pinned():\n        return None, ""\n'),
    ("run_gate_tests: inside the image a gate's own tests are run directly", "gates/run",
     'if not IN_IMAGE:\n                cmd = PY + [os.path.join(ROOT, "env", "run"), "--", "python3", "-I"] + args',
     'if True:\n                cmd = PY + [os.path.join(ROOT, "env", "run"), "--", "python3", "-I"] + args'),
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
     'bad = 0\n    for i, c in enumerate(p.get("controls", [])):', 'bad = 0\n    for i, c in enumerate([]):'),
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
]

# The refusals that matter most, and for each the tests that must be among those that fail when it is removed. A
# removal of one of these is CAUGHT only if each named test failed or errored. Each `match` must be found in the
# name of exactly one removal (checked by `list` and by `run`). Chosen as the lead's decision of 2026-12-10 names
# them: both exit-code conditions of a verdict, both last-line conditions, no verdict, a control that must fail
# and passes, one that must pass and does not, the lead's tests failing, not counted, none run, the pass-lines hash,
# the gate hash, the environment check, the as-fetched check, and in the loader a figure with no standing, a
# figure out of range, a corner missing, an unknown key. For each, the removal is the one that removes exactly that
# refusal and nothing else, and the test is the one whose name is that refusal. Not on the list: everything else
# (what is printed and how, compiled files, the rates, the interface, the standings, the registry's other checks,
# the controls' kept runs, sim/spice.py, env/run, spec/budget.py, spec/pad.py): for those any test that passed on the
# unbroken tree and fails is taken as the catch, and the record names every one that failed.
RUN_T = "tests.test_refusals_run.Refusals."
PROFILE_T = "tests.test_refusals_profile."
BUDGET_T = "tests.test_refusals_budget."

# Removals run on these tests only, by name, in every run (TR4). Under H15 (--no-tests alone runs the gates' own
# tests) every test of test_refusals_run.py that runs the command with --no-tests runs every gate's own tests too,
# and the module does not end in 1800 s; so that removal runs the three tests of which runs run the gates' own
# tests. What it costs: under that removal no other test is run, so a second effect of it (on another test) is not
# seen; its line in the record says "LIMITED". The tests named are among those the unbroken run must pass.
LIMITED = {
    "main: --no-tests alone does not run the gates' own tests": [
        RUN_T + "test_a_whole_run_runs_the_gates_own_tests",
        RUN_T + "test_a_run_with_no_tests_alone_does_not_run_the_gates_own_tests",
        RUN_T + "test_a_run_with_no_tests_and_gate_tests_runs_the_gates_own_tests"],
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
    ("run_gates: controls are run only for the gates asked for", [RUN_T + "test_controls_are_not_run_unless_asked_for"]),
    ("Quantity: finiteness is checked before order",
     [PROFILE_T + "Quantities.test_a_range_with_not_a_number_in_it_is_refused_as_not_finite"]),
    # TR4: the one command's third round (OC3): its writer's tests where one catches the removal, else TR4's
    ("compiled files could not be cleared: %s",
     [SOME_T + "test_a_compiled_file_that_cannot_be_removed_is_a_failure_by_name_and_no_control_runs_after_it"]),
    ("own tests were not run: its directory %s is not there at its turn",
     [SOME_T + "test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name"]),
    ("is not there at its turn, so its controls were not run",
     [SOME_T + "test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name"]),
    ("is not there at its turn, so it was not run",
     [SOME_T + "test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name"]),
    ('fail("%s has no name"', [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
    ("which does not exist\" % (what, a)", [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
    ("must is %r; it is 'pass' or 'fail'", [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
    ("its kept run (%s) does not exist", [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),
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

    def visit(body):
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
            if kind is None and rel in EXIT_CODE_FILES and isinstance(st, ast.Return) and st.value is not None:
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
            for field in ("body", "orelse", "finalbody"):
                sub = getattr(st, field, None)
                if isinstance(sub, list):
                    visit(sub)
            for h in getattr(st, "handlers", []):
                visit(h.body)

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
    for name in LIMITED:
        if sum(1 for m in muts if m["name"] == name) > 1:
            lines.append("LIMITED  %r is the name of more than one removal" % name)
    return lines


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
    print("== automatic by file:", total, " manual not applying:", len(bad))
    refused = list_refusals(muts) + ["LIMITED  %r is the name of no removal" % name for name in LIMITED
                                     if not any(m["name"] == name for m in muts)]
    for line in refused:
        print(line)
    print("== %d removals, %d distinct texts, %d central; %s" % (
        len(muts), len(set((m["file"], m["text"]) for m in muts if m["text"] is not None)),
        sum(1 for m in muts if m["central"]), "refused: %d" % len(refused) if refused else "none refused"))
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


RUN_FLAGS = {"--tests": 1, "--names": 1, "--workers": 1, "--only": 1, "--ids": 1, "--out": 1, "--timeout": 1, "--weaken": 1, "--file": 1,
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
    chosen = len(muts)
    not_applied = [m for m in muts if m["text"] is None]
    muts = [m for m in muts if m["text"] is not None]
    by_id = dict((m["id"], m) for m in muts)
    files = [f for f in FILES if any(m["file"] == f for m in muts)]
    if names:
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
        removal in LIMITED runs only the tests LIMITED names for it (its line in the record says so)."""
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
        machine(), sys.version.split()[0], "only the tests named (a part run): " + ",".join(names) if names else which,
        workers, ",".join(WEAKEN) or "no"))
    emit("tree: sha256 %s of %s" % (here, " ".join(tree_files())))
    emit("chosen: %d removals: %s" % (chosen, " ".join(m["id"] for m in not_applied + muts)))

    # The unbroken tree first, run as every removal is, on the tests of each file that has a removal in this run
    # and on the harness's own tests (SB, 2026-12-10: only the files of this run, so that a run --only one file does
    # not put gates/run's long tests on every run). Every test must pass; their names are kept.
    clean = set()
    t = os.path.join(base, "clean")
    copy_tree(t)
    groups = [(rel, mods_for(rel)) for rel in files] + [("the harness", [HARNESS_TESTS])]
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
            if any(name == x or name.startswith(x + ".") for x in mods) and name not in clean:
                emit("NOT CLEAN  %s: CENTRAL names %s for it, and that test did not pass on the unbroken tree" % (m["id"], name))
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
                code, out, secs, res = run_tests(tree, mods_for(m["file"], m["id"]), timeout)
                word = verdict(code, res, clean, m["central"])
                with io.open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(read(m["file"]))
                line = "%-9s %s  %s   %s%s%s  (%d s)" % (word, m["id"], m["name"], summarize(code, out, res),
                                                         "; CENTRAL: " + ", ".join(m["central"]) if m["central"] else "",
                                                         "; LIMITED to %d tests by name" % len(LIMITED[m["name"]])
                                                         if m["name"] in LIMITED and not names else "", secs)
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
