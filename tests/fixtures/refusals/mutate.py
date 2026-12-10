"""TR: list every refusal in spec/profile.py, spec/extractors.py and gates/run, and remove each one in turn.

    python -I tests/fixtures/refusals/mutate.py list                         # the list, with counts, and the cross-check
    python -I tests/fixtures/refusals/mutate.py run  --tests existing|all|new [--workers 3] [--only SUBSTRING or ID] [--out FILE]
                                                    [--prior FILE] [--survivors-of FILE] [--weaken W1-...,W2-...] [--timeout SECONDS]

Run it from the root of the tree. On aibox: OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tests/fixtures/refusals/mutate.py run ...
(env/run does not send build/, so give --out a path that env/run brings back, under build/, and read files such as --prior from the tree.)
--prior FILE     an earlier --out file: a mutant it shows SURVIVED runs my tests first, to stop sooner
--survivors-of FILE  only the mutants FILE shows SURVIVED
--weaken ...     spoil my own tests in the copy (see WEAK) to show that the removal run notices tests that test nothing

A refusal is found by reading the syntax tree, not by text search:
  fail(...)           a call of the name fail                (gates/run)
  raise ...           any raise                              (all three files)
  errors.append(...)  the loader's list of what is wrong     (spec/profile.py)
and then the ones that are not a call or a raise, written out by hand in MANUAL below: an exit code that means
"not passed", a branch that withholds an ok, a condition of a verdict.

Removing a refusal: the statement is replaced by `pass` (and, when the next statement is `bad += 1`, that goes too,
so the check's own count does not remember what was removed). Each mutant is made in a private copy of the tree,
the tests that bear on the file run in it with -f (stop at the first failure), and the result is CAUGHT (they fail
and the output names the test that failed), SURVIVED (they pass with the refusal gone), UNNAMED (the run ended badly
and named no test: a crash of the runner is not a test that saw the removal) or TIMEOUT. A first run with nothing
removed must pass, or nothing is shown. A hand-written removal whose text is no longer found once is NOT APPLIED: it
is printed, written to --out and counted in the total. The run's exit code is 0 only when every removal in the total
was CAUGHT; 4 when the unmutated tree does not pass; 1 otherwise.
"""
import ast
import io
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.getcwd()          # run from the root of the tree (env/run does)
FILES = ["spec/profile.py", "spec/extractors.py", "gates/run", "sim/spice.py", "env/run"]
PREFIX = {"spec/profile.py": "P", "spec/extractors.py": "X", "gates/run": "R", "sim/spice.py": "S", "env/run": "E"}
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
     '    return None, text\n\n\ndef run_gates', '    return "not passed", text\n\n\ndef run_gates'),
    ("run_one: no gate is run when the environment is not as pinned", "gates/run",
     'if not environment_as_pinned():\n            return None, ""', 'if False:\n            return None, ""'),
    ("environment: the check's exit code is read", "gates/run",
     'proc.returncode == 0 and bool(lines) and', 'bool(lines) and'),
    ("environment: the check's last line is read", "gates/run",
     'and lines[-1].strip() == "ENVIRONMENT: as pinned"', 'and True'),
    ("environment: an empty answer is not 'as pinned'", "gates/run",
     'proc.returncode == 0 and bool(lines) and', 'proc.returncode == 0 and'),
    # the exit codes of the command
    ("main: a part run prints no pass", "gates/run", 'print("part run (the tests were not run): no pass given (%d notes)" % len(NOTES))', 'print("all checks passed (%d notes)" % len(NOTES))'),
    ("main: --no-tests is a part run even when nothing failed", "gates/run", 'if "--no-tests" in argv:\n        print("part run', 'if False:\n        print("part run'),
    ("main: the tests are run unless --no-tests", "gates/run", 'if "--no-tests" not in argv:\n        run_tests()', 'if True:\n        pass'),
    ("main: gates are not run when the registry could not be read", "gates/run", 'if reg is not None:\n        guard("gates"', 'if True:\n        guard("gates"'),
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
    # a control that failed is not also reported as having done as it must
    ("controls: no verdict also reports as it must", "gates/run",
     'so the control shows nothing"\n                         % (p["id"], c["name"]))\n                    continue', 'so the control shows nothing"\n                         % (p["id"], c["name"]))'),
    ("controls: the wrong verdict also reports as it must", "gates/run",
     '"gate %s, control \'%s\': it must %s and it did not" % (p["id"], c["name"], c["must"]))\n                    continue', '"gate %s, control \'%s\': it must %s and it did not" % (p["id"], c["name"], c["must"]))'),
    ("controls: no kept run is also compared", "gates/run",
     '(%s)" % (p["id"], c["name"], kept))\n                    continue', '(%s)" % (p["id"], c["name"], kept))'),
    ("controls: a kept run is read only when the control did as it must", "gates/run", 'if verdict != want:', 'if False:'),
    ("controls: a must-pass control is held to its kept run", "gates/run", 'kept = c.get("kept")', 'kept = c.get("kept") if c["must"] != "pass" else "tests/__init__.py"'),
    ("run_gates: a gate with no verdict is not 'does not pass'", "gates/run", 'elif verdict is None:\n            fail("gate %s reached no verdict (it stopped or crashed)" % p["id"])\n        else:', 'elif verdict is None:\n            pass\n        else:'),
    ("run_gates: a gate that does not pass is not 'passes'", "gates/run", 'if verdict == "passed":\n            ok("gate %s passes" % p["id"])', 'if verdict != "x":\n            ok("gate %s passes" % p["id"])'),
    ("run_gates: a gate whose work is not there is not run", "gates/run", 'if not os.path.isfile(os.path.join(ROOT, p["work"])):\n            note(', 'if False:\n            note('),
    # guards and listings
    ("guard: a Named failure is a failure by name", "gates/run", 'except Named as exc:\n        fail("%s: %s" % (what, exc))', 'except ZeroDivisionError as exc:\n        fail("%s: %s" % (what, exc))'),
    ("guard: a missing entry is a failure by name", "gates/run", 'except (KeyError, TypeError, AttributeError, IndexError, ValueError) as exc:', 'except ZeroDivisionError as exc:'),
    ("check_line_endings: a NUL byte means binary", "gates/run", 'if b"\\0" in data[:8192]:\n            continue', 'pass'),
    ("check_line_endings: a binary type is left alone", "gates/run", 'if rel.lower().endswith(BINARY) or any(rel.startswith(d) for d in as_fetched):', 'if any(rel.startswith(d) for d in as_fetched):'),
    ("check_line_endings: a fetched directory is left alone", "gates/run", 'if rel.lower().endswith(BINARY) or any(rel.startswith(d) for d in as_fetched):', 'if rel.lower().endswith(BINARY):'),
    ("as fetched: an unlisted file is not also hashed", "gates/run", 'bad += 1\n                continue\n            with open', 'bad += 1\n            with open'),
    ("rates: a bad divider is not also computed with", "gates/run", 'bad += 1\n            continue\n        if abs(n * r["f_osc_ghz"]', 'bad += 1\n        if abs(n * r["f_osc_ghz"]'),
    ("registry: a parcel with no gate is not also hashed", "gates/run", 'bad += 1\n            continue\n        now = gate_hash(g)', 'bad += 1\n        now = gate_hash(g)'),
    ("loader: a duplicate entry is refused by the object hook", "spec/profile.py", 'object_pairs_hook=_no_duplicates', 'object_pairs_hook=dict'),
    ("loader: NaN and Infinity are refused by the constant hook", "spec/profile.py", 'parse_constant=_no_constant, ', ''),
    ("loader: the schema is checked before the data", "spec/profile.py", '    _check_schema(schema, defs)\n    errors = []', '    errors = []'),
    ("loader: the checks the schema cannot state run after it", "spec/profile.py", '    if errors:\n        raise ProfileError("%s does not fit the schema', '    if False:\n        raise ProfileError("%s does not fit the schema'),
    ("loader: a file that is not JSON is refused with its path", "spec/profile.py", 'except ValueError as exc:\n        raise ProfileError("%s is not JSON: %s" % (path, exc))', 'except ValueError as exc:\n        raise'),
    ("loader: a quantity of the wrong size ends the walk", "spec/profile.py", 'out.append((where, node))\n            return', 'out.append((where, node))'),
    ("loader: a quantity's corner is checked", "spec/profile.py", 'if "corner" in q and q["corner"] not in corners:', 'if False:'),
    ("loader: an infinite float stops the schema pass", "spec/profile.py", 'if isinstance(node, float) and not math.isfinite(node):', 'if False:'),
    ("loader: a bool is not a number", "spec/profile.py", ' and not (t in ("number", "integer") and isinstance(node, bool))', ''),
    ("loader: a quantity's range is checked low to high", "spec/profile.py", 'if not lo <= hi:', 'if False:'),
    ("loader: value() of a range", "spec/profile.py", '        if self.is_range:\n            raise ProfileError("%s is a range', '        if False:\n            raise ProfileError("%s is a range'),
    ("extractors: an unknown claim", "spec/extractors.py", 'if not isinstance(claim, str) or claim not in CLAIMS:', 'if False:'),
    ("extractors: a claim that is not text", "spec/extractors.py", 'if not isinstance(claim, str) or claim not in CLAIMS:', 'if claim not in CLAIMS:'),
    ("extractors: a record's entry that is not text", "spec/extractors.py", 'if not isinstance(rec[key], str) or not rec[key].strip():', 'if not rec[key].strip():'),
    ("extractors: a record's entry that is blank", "spec/extractors.py", 'if not isinstance(rec[key], str) or not rec[key].strip():', 'if not isinstance(rec[key], str):'),
    ("extractors: coupling unchecked refuses a ring", "spec/extractors.py", 'if rec["result"] == "passed, coupling unchecked" and claim in NEEDS_COUPLING:', 'if False:'),
    ("extractors: coupling unchecked allows the claims that do not need coupling", "spec/extractors.py", 'if rec["result"] == "passed, coupling unchecked" and claim in NEEDS_COUPLING:', 'if rec["result"] == "passed, coupling unchecked":'),
    ("extractors: the record is matched on extractor and kit", "spec/extractors.py", 'if rec["extractor"] == extractor and rec["kit"] == kit:', 'if rec["extractor"] == extractor:'),
    ("extractors: the record is matched on the extractor too", "spec/extractors.py", 'if rec["extractor"] == extractor and rec["kit"] == kit:', 'if rec["kit"] == kit:'),

    # gates/run since b01da60: what is printed is shown, compiled files are cleared, the image path, the process closed
    ("shown: a character that is not printable is written out", "gates/run", 'return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in line)', 'return line'),
    ("pass_on: a gate's output goes out line by line, each line shown", "gates/run", 'sys.stdout.write("".join(shown(l) + "\\n" for l in body.split("\\n")))', 'sys.stdout.write(text)'),
    ("fail: the message is shown", "gates/run", 'print("FAIL  " + shown(msg))', 'print("FAIL  " + msg)'),
    ("ok: the message is shown", "gates/run", 'print("ok    " + shown(msg))', 'print("ok    " + msg)'),
    ("note: the message is shown", "gates/run", 'print("note  " + shown(msg))', 'print("note  " + msg)'),
    ("environment: a line of the check is shown", "gates/run", 'print("        " + shown(l))', 'print("        " + l)'),
    ("run_one: compiled files are cleared before a gate is run", "gates/run", '    clear_bytecode()\n    cmd = PY', '    cmd = PY'),
    ("clear_bytecode: a __pycache__ is removed", "gates/run", 'if "__pycache__" in dirs:', 'if False:'),
    ("clear_bytecode: a .pyc beside its source is removed", "gates/run", 'if name.endswith((".pyc", ".pyo")):', 'if False:'),
    ("run_one: a gate is run without writing compiled files", "gates/run", 'cmd = PY + ["-B", os.path.join(ROOT, command[0])] + command[1:]', 'cmd = PY + [os.path.join(ROOT, command[0])] + command[1:]'),
    ("run_one: a gate in the image is run without writing compiled files", "gates/run", '"python3", "-I", "-B"] + command', '"python3", "-I"] + command'),
    ("IN_IMAGE: inside the image the check is run directly", "gates/run", 'IN_IMAGE = os.environ.get("OPENPHY_IN_IMAGE") == "1"', 'IN_IMAGE = False'),
    ("run_one: inside the image the gate is run directly", "gates/run", 'if not IN_IMAGE:\n            cmd =', 'if True:\n            cmd ='),
    ("main: the process is closed to others", "gates/run", '    keep_out()\n    if "--hash"', '    if "--hash"'),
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
    return out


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
    bad = [m for m in all_mutants() if m["text"] is None]
    for m in bad:
        print("NOT APPLIED", m["name"], m["why"])
    print("== automatic by file:", total, " manual not applying:", len(bad))


TEST_FILES = {
    "spec/profile.py": ["tests.test_p0a"],
    "spec/extractors.py": ["tests.test_p0a"],
    "gates/run": ["tests.test_run"],
    "sim/spice.py": ["tests.test_sim"],
    "env/run": ["tests.test_env"],
}
NEW_FILES = {
    "spec/profile.py": ["tests.test_refusals_profile"],
    "spec/extractors.py": ["tests.test_refusals_profile"],
    "gates/run": ["tests.test_refusals_run"],
    "sim/spice.py": ["tests.test_refusals_spice"],
    "env/run": ["tests.test_refusals_env"],
}
RUNNER = ("import sys, unittest; sys.path.insert(0, '.'); "
          "unittest.main(module=None, argv=['x', '-f'] + sys.argv[1:])")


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
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable, "-I", "-B", "-c", RUNNER] + modules, cwd=tree, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout)
        out = p.stdout.decode("utf-8", "replace")
        code = p.returncode
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", "replace")
        code = None
    return code, out, time.time() - t0


def verdict(code, out):
    """One removal's result from the test run's exit code and output."""
    if code is None:
        return "TIMEOUT"
    if code == 0:
        return "SURVIVED"
    named = any(l.startswith(("FAIL:", "ERROR:")) for l in out.splitlines())
    return "CAUGHT" if named else "UNNAMED"


def tally(words, not_applied):
    """(counts by word, total, exit code) for a run: every removal listed is in the total, applied or not."""
    n = {}
    for word in words:
        n[word] = n.get(word, 0) + 1
    if not_applied:
        n["NOT APPLIED"] = not_applied
    total = len(words) + not_applied
    return n, total, (0 if total and n.get("CAUGHT", 0) == total else 1)


def summarize(code, out):
    first = [l.strip() for l in out.splitlines() if l.startswith(("FAIL:", "ERROR:"))][:1]
    tail = [l for l in out.splitlines() if l.startswith(("Ran ", "OK", "FAILED"))]
    return "%s [%s]" % (first[0] if first else "", "; ".join(tail))


def cmd_run(argv):
    which = argv[argv.index("--tests") + 1] if "--tests" in argv else "existing"
    workers = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else 3
    only = argv[argv.index("--only") + 1] if "--only" in argv else None
    outp = argv[argv.index("--out") + 1] if "--out" in argv else None
    timeout = int(argv[argv.index("--timeout") + 1]) if "--timeout" in argv else 1800
    if "--weaken" in argv:
        WEAKEN.extend(argv[argv.index("--weaken") + 1].split(","))
    muts = [m for m in all_mutants() if not only or only in m["name"] or only == m["id"]]
    if "--survivors-of" in argv:
        survivors = set()
        with io.open(argv[argv.index("--survivors-of") + 1], encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) > 1 and parts[0] == "SURVIVED":
                    survivors.add(parts[1])
        muts = [m for m in muts if m["id"] in survivors]
    not_applied = [m for m in muts if m["text"] is None]
    muts = [m for m in muts if m["text"] is not None]
    base = tempfile.mkdtemp(prefix="openphy-mut-")
    lock = threading.Lock()
    results = []
    if outp:
        os.makedirs(os.path.dirname(os.path.abspath(outp)), exist_ok=True)
    out_f = io.open(outp, "a", encoding="utf-8", newline="\n") if outp else None

    def emit(line):
        with lock:
            print(line, flush=True)
            if out_f:
                out_f.write(line + "\n")
                out_f.flush()

    prior = {}
    if "--prior" in argv:
        with io.open(argv[argv.index("--prior") + 1], encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) > 1 and parts[0] in ("CAUGHT", "SURVIVED"):
                    prior[parts[1]] = parts[0]

    def mods_for(rel, mid=None):
        """The existing tests, then mine (all); a mutant the existing tests did not catch runs mine first, to stop sooner."""
        if which == "new":
            return NEW_FILES[rel]
        if which == "existing":
            return TEST_FILES[rel]
        if prior.get(mid) == "SURVIVED":
            return NEW_FILES[rel] + TEST_FILES[rel]
        return TEST_FILES[rel] + NEW_FILES[rel]

    # the unmutated tree must pass first, on each file's tests
    t = os.path.join(base, "clean")
    copy_tree(t)
    emit("machine: %s; python %s; tests: %s; workers %d; weakened: %s" % (os.environ.get("COMPUTERNAME") or os.uname().nodename, sys.version.split()[0], which, workers, ",".join(WEAKEN) or "no"))
    for rel in FILES:
        code, out, secs = run_tests(t, mods_for(rel), timeout)
        emit("%-8s %-18s unmutated tree, tests %s: %s (%d s)" % ("CLEAN" if code == 0 else "NOT CLEAN", rel, " ".join(mods_for(rel)), summarize(code, out), secs))
        if code != 0:
            emit(out[-3000:])
            shutil.rmtree(base, ignore_errors=True)
            return 4
    shutil.rmtree(t, ignore_errors=True)

    for m in not_applied:
        emit("NOT APPLIED  %s  %s: %s" % (m["id"], m["name"], m["why"]))

    queue = list(muts)

    def work(n):
        tree = os.path.join(base, "w%d" % n)
        copy_tree(tree)
        while True:
            with lock:
                if not queue:
                    return
                m = queue.pop(0)
            path = os.path.join(tree, *m["file"].split("/"))
            with io.open(path, "w", encoding="utf-8", newline="") as f:
                f.write(m["text"])
            code, out, secs = run_tests(tree, mods_for(m["file"], m["id"]), timeout)
            word = verdict(code, out)
            emit("%-8s %s  %s   %s  (%d s)" % (word, m["id"], m["name"], summarize(code, out), secs))
            with lock:
                results.append((word, m))
            with io.open(path, "w", encoding="utf-8", newline="") as f:
                f.write(read(m["file"]))

    threads = [threading.Thread(target=work, args=(i,)) for i in range(workers)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    n, total, code = tally([word for word, m in results], len(not_applied))
    emit("TOTAL %s of %d" % (n, total))
    for rel in FILES:
        c = {}
        for word, m in results:
            if m["file"] == rel:
                c[word] = c.get(word, 0) + 1
        emit("  %s: %s" % (rel, c))
    emit("%d of %d caught%s" % (n.get("CAUGHT", 0), total, "" if code == 0 else ": NOT ALL"))
    shutil.rmtree(base, ignore_errors=True)
    return code


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        cmd_list()
    elif len(sys.argv) > 1 and sys.argv[1] == "run":
        sys.exit(cmd_run(sys.argv[2:]))
    else:
        print(__doc__)
