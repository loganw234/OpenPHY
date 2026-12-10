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
the tests that bear on the file run in it with -f (stop at the first failure), and the result is CAUGHT (they fail)
or SURVIVED (they pass with the refusal gone). A first run with nothing removed must pass, or nothing is shown.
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
FILES = ["spec/profile.py", "spec/extractors.py", "gates/run"]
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
    ("main: a failure gives exit code 1", "gates/run", '        print("%d FAILED" % len(FAILS))\n        return 1', '        print("%d FAILED" % len(FAILS))\n        return 0'),
    ("main: a part run gives exit code 3", "gates/run", 'len(NOTES))\n        return 3', 'len(NOTES))\n        return 0'),
    ("main: a part run prints no pass", "gates/run", 'print("part run (the tests were not run): no pass given (%d notes)" % len(NOTES))', 'print("all checks passed (%d notes)" % len(NOTES))'),
    ("main: an argument it does not know gives exit code 2", "gates/run", '            print(__doc__)\n            return 2', '            print(__doc__)\n            return 0'),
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
    ("tests: ok only when the tests pass", "gates/run", 'if code:\n        fail("the lead\'s tests', 'if False:\n        fail("the lead\'s tests'),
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
            new = lines[:a - 1] + [lines[a - 1][:len(lines[a - 1]) - len(lines[a - 1].lstrip())] + "pass"] + lines[b:]
            out.append({"id": "A%s%d" % (rel.split("/")[-1][:1], a), "name": name, "file": rel, "text": "\n".join(new), "auto": True})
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
}
NEW_FILES = {
    "spec/profile.py": ["tests.test_refusals_profile"],
    "spec/extractors.py": ["tests.test_refusals_profile"],
    "gates/run": ["tests.test_refusals_run"],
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
    for m in muts:
        if m["text"] is None:
            print("NOT APPLIED  %s  %s: %s" % (m["id"], m["name"], m["why"]), flush=True)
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
            word = "TIMEOUT" if code is None else ("SURVIVED" if code == 0 else "CAUGHT")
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
    n = {}
    for word, m in results:
        n[word] = n.get(word, 0) + 1
    emit("TOTAL %s of %d" % (n, len(muts)))
    for rel in FILES:
        c = {}
        for word, m in results:
            if m["file"] == rel:
                c[word] = c.get(word, 0) + 1
        emit("  %s: %s" % (rel, c))
    shutil.rmtree(base, ignore_errors=True)
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        cmd_list()
    elif len(sys.argv) > 1 and sys.argv[1] == "run":
        sys.exit(cmd_run(sys.argv[2:]))
    else:
        print(__doc__)
