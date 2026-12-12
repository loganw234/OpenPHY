Saved by the lead from the verifier's last message (agent transcript), 2026-12-11. Verifier WFM, model Opus, fresh,
on a planted copy of branch final-1 at c6339db (the lead's mend of five failing tests). Brief: brief-WFM.md
(SHA-256 8edcacd765fcc077a13666a251b4880d1afc0cd0668f18a9d858f18425d9984d). Key: key-WFM.md (SHA-256
1b5443dde3764a14c8b43bd0adf6850a245f577e5bc5e18c3e9210b3bfe91ad9, hashed in the ledger at 14:31:31 before planting).
The lead's notes for a reader: its findings 1, 5 and 7 are three of the four planted errors and are not in the true
tree; the fourth plant (a clause taken out of PLAN.md's new item: that no verifier had read the mends when it was
written) is not in the report. Its findings 2, 3, 4, 6 and 8 to 13 are real; the lead's triage is in the ledger entry
that follows this report's saving. The report below is the verifier's text, unchanged.

# WFM report: the mended tests

I'd stop publication. The mend makes the five tests pass, but it also quietly removes a test case. Two of the mended tests can't catch the break they were written for, a third depends on a clearing the test makes itself, and the new plan item has one wrong round number and one false clause.

## Findings, group 1

1. **A test case was removed and the mend doesn't say so.** At `tree\tests\test_run.py` line 1807, `for jobs in ("2", "1"):` became `for jobs in ("2",):`. The `--jobs 1` start of `test_with_jobs_the_tree_is_cleared_before_every_control_as_in_a_serial_run` is gone. The mend as described ("a helper `cached_beside` and its calls") doesn't cover it, and the docstring still says "with --jobs as without" (lines 1791–1792). There was no need to remove it: I restored the loop to ("2", "1") on a copy and the test passed both ways on the mended tree (`work\a\build\wfm-a1\variant-jobs21-plain.txt` and `variant-jobs21-prefix.txt`, exit 0). This is a case taken out of a test, and claim 1 ("in each only what is named") is false.

2. **`test_with_jobs_the_tree_is_cleared_before_every_control_as_in_a_serial_run` (line 1788) can't catch the break it is named for.**
   - With the clearing before a control removed from `gates/run`, it passed on the mended tree both ways and on the old tree.
   - With the prefix removed, it also passed.
   - It failed only with both removed (line 1812).
   - The reason: M's first control plants the forged file using `importlib.util.cache_from_source` in its own process. `python_child` starts that process with `-X pycache_prefix`, so the file lands under that control's own prefix directory, which is deleted when the control ends. Nothing is ever put beside the helper.
   - So the docstring's "only M's own thread can take the compiled file away" (line 1794) is untrue about what is checked. This was already true before the mend.

3. **`test_a_compiled_file_cannot_stand_in_for_a_gates_source` (line 632) and `test_with_jobs_a_compiled_file_still_cannot_stand_in_for_a_gates_source` (line 1684) rely on the test's own clearing, not the one command's.**
   - They call `self.c.keep = True` / `keep_registered()`, so `Copy.run` first runs `register()` (line 154). That runs `gates/run --hash`, which clears the tree (line 1848) and removes the forged file before the one command ever starts.
   - Both passed with every clearing in the run removed (first, before tests, before control, end), with and without the prefix.
   - They failed only when the `--hash` clearing was also removed: at line 665/1709 (prefix kept) or line 663/1707 (prefix removed). Same on the old tree, at lines 650/1694 and 648/1692.
   - So the docstring "the one command removes it and runs the source" (line 635) is untrue about what is checked. This was already true before the mend.

4. **Gate D's README is untrue in the image as `env/run` gives it.** `rtl/gate/README.md` line 1264 says "it stops with `G3` without `-I`", and line 210 says "(Python without `-I` puts `rtl/gate/` there)".
   - My probe started the gate without `-I`, with PYTHONSAFEPATH=1 as `env/run` sets it. It exited 1, its first line was "gate D  rtl: rtl/gate/stubs/pass  (stub mode)", its last was "GATE D: part run (T), no pass given", and it loaded no planted module.
   - The mend changed the test and left the README unmended. The new plan item doesn't mention the README either.

## Findings, group 2

5. **The plan item says "gate D's ninth round" (PLAN.md line 1583); it is the tenth.** `claims\history\commits.txt` gives 2a155b5 as "Gate D, round 10 (GD10)" and "the round of gate D that first holds the failing test". The test is absent from that commit's parent and present at it, in class `Round10`.

6. **One clause of the plan item (lines 1579–1581) is untrue for one of the four tests.** It says the four "put the forged file where no process they start looks, and stop, saying they show nothing". The line-1788 test didn't do that:
   - It failed at its line 1791, `self.assertTrue(os.path.exists(cached))`, with "False is not true" (`claims\plain-run\run.txt`).
   - Its forged file is put by its own child, beside the helper, and the next child does take it: the "shows nothing" check at line 1790 passed.
   - The helper's docstring at `tests/test_run.py` line 34 repeats the claim.

7. **The helper doesn't restore the prefix after an exception (claim 3 is false).** `cached_beside` has no `try/finally`. In the image, with the process prefix at '/tmp/wfm-pre-x', a TypeError (source None or an int) or a NotImplementedError (cache_tag None) left `sys.pycache_prefix` as None (`work\b\build\wfm-b1\helper-*.txt`).

8. **`test_a_compiled_file_cannot_stand_in_for_one_of_the_leads_tests` (line 796) can't tell its protections apart.** It passed with each of these removed alone: the first clearing, the clearing before the tests, and the prefix. It failed (line 813) only with all clearings and the prefix removed. It never checks that the forged file was removed. Same on the old tree.

9. **No one of the four tests runs a gate's own command,** so the clearing before a gate is checked by none of them. The "gate" break passed everywhere.

10. **"The two rounds were verified each on its own branch, without the other's change"** (PLAN.md line 1586) has no source in my folder. It rests on the lead's word.

11. **"The one test's starts are made without that setting"** is only partly true. The `sys.path` probe (`test_gate.py` line 3524) and the starts in a hook directory (line 3532) still inherit PYTHONSAFEPATH. They use `-I`, so it changes nothing.

12. **The ledger clause rests on a narrow source.** "The ledger records no run … that passed" is backed by an extract of lines containing the exact words "all checks passed". A passing run recorded in other words wouldn't appear in it.

13. **Gaps in gate D's test that are nowhere stated:**
    - It no longer starts the gate without `-I` in the `env/run` environment, so nothing checks what happens there (limit L8).
    - It removes PYTHONSAFEPATH only. With PYTHONPATH pointing into the tree, G3 stops the gate, but `rtl_gate.sitecustomize` was loaded (probe).

## My answer

No: before publication, restore the `--jobs 1` case, make the line-632, line-1684 and line-1788 tests able to fail on the breaks they are named for (or say plainly what they don't show), fix gate D's README sentence on starts without `-I` in the image, and correct "ninth" and the "saying they show nothing" clause in the plan item.

## Limits first

Written at Fri Dec 11 14:36:17 USMST 2026 (`date`), before I read the plan item or any README (`limits.txt`).

| # | Limit | Stated? |
|---|---|---|
| L1 | Line-632 test: "not passed, as it must" holds if any one of first clearing, clearing before the control, prefix (or the test's own `--hash` clearing) is there; the file-gone check likewise | a finding (3) |
| L2 | Line-1684 test: same as L1 | a finding (3) |
| L3 | Line-796 test: held by any one of first clearing, clearing before the tests, prefix; nothing checks the file was removed | a finding (8) |
| L4 | Line-1788 test: the plant lands under the control's own prefix; can't catch removal of the per-control clearing or of the prefix alone; serial case removed | a finding (1, 2) |
| L5 | Helper has no `try/finally` | a finding (7) |
| L6 | The clearing before a gate is checked by none of the four | a finding (9) |
| L7 | The "alone" checks show only what a Python with no prefix does | stated at `tests/test_run.py` line 32: "where the children these tests start with no prefix never look" |
| L8 | Gate D's test no longer starts the gate without `-I` in the `env/run` environment, where the gate runs on | a finding: the README says the opposite at line 1264 (finding 4) |
| L9 | Gate D's test removes PYTHONSAFEPATH only; other settings pass through | a finding (13) |

## Point 1: the files, by script (`diff1.py`)

- **Counts:** `before` 387 files, `tree` 387, none in only one of them, 4 differ. `work\a`, `work\b` and `work\c` were byte-identical to their sources before I patched them.

| File | Lines that differ | Accounted for by |
|---|---|---|
| `tests/test_run.py` | +15 lines after line 26 (the helper) | helper |
| | 4 lines (645, 804, 1700, 1803): `importlib.util.cache_from_source` → `cached_beside` | the helper's calls |
| | line 1809 (diff numbering; line 1807 in the tree): `("2", "1")` → `("2",)` | **nothing: finding 1** |
| `rtl/gate/tests/test_gate.py` | line 3501 → 6 lines (comment, `env` without PYTHONSAFEPATH, `env=env`) | gate D mend |
| `gates/parcels.json` | line 444: D's `gate_sha256` 92a78c…→de55b2… | registry |
| `PLAN.md` | +17 lines after line 1575, the "After that second reading" item | plan item |

Gate D's `check.py` and `gatelib.py` are byte for byte the same in both trees.

## Point 2: results (four starts per test)

The list made by script (methods whose text differs, or that call the helper) has 4 members, the same both ways. The tests are named here by their line in the tree: line 632, 1684, 796 and 1788.

| Test | Tree | Start | Result |
|---|---|---|---|
| all four | mended (`work\b`) | `-I -B` | ok (exit 0) |
| all four | mended (`work\b`) | `-I -B -X pycache_prefix` | ok (exit 0) |
| all four | before (`work\c`) | `-I -B` | ok |
| line-632 test | before | with prefix | FAIL line 639, "shows nothing" |
| line-1684 test | before | with prefix | FAIL line 1688, "shows nothing" |
| line-796 test | before | with prefix | FAIL line 795, "shows nothing" |
| line-1788 test | before | with prefix | FAIL line 1791, "False is not true" |

**Assertion by assertion** (mended line numbers):

- **Line-632 test:**
  - Line 654 (alone): checks Python's own behaviour, nothing of `gates/run`.
  - Lines 663–664: held by any one of first clearing, clearing before the control, prefix, or `--hash` clearing.
  - Line 665: held by any one of first, before-control or end clearing, or `--hash` clearing.
- **Line-1684 test:** line 1703 (alone); line 1706 (controls ran at once); lines 1707–1709 as lines 663–665.
- **Line-796 test:** line 810 (alone); lines 813–814 held by any one of first clearing, clearing before the tests, prefix.
- **Line-1788 test:**
  - Line 1805 (alone).
  - Line 1806: the test's own setup (the plant beside the helper).
  - Line 1811: the controls ran at once.
  - Lines 1812–1813: held by the clearing before the control or by the prefix.
  - Lines 1814–1815: no FAIL line, exit 3.

**Breaks** (`WFM_BREAK` patch; results for mended-plain / mended-prefix / before-plain; the before tree failed with prefix before its run, see above):

| Break | Line-632 test | Line-1684 test | Line-796 test | Line-1788 test |
|---|---|---|---|---|
| none, start, tests, gate, control, end, prefix, hash (each alone) | ok/ok/ok | ok/ok/ok | ok/ok/ok | ok/ok/ok |
| control+prefix | ok | ok | ok | FAIL line 1812 / line 1812 / line 1797 |
| start+tests+control+end | ok | ok | ok | ok |
| the same + prefix | ok | ok | FAIL line 813/813/798 | FAIL line 1812/1812/1797 |
| the same + hash | FAIL line 665/665/650 | FAIL line 1709/1709/1694 | ok | ok |
| the same + prefix + hash | FAIL line 663/663/648 | FAIL line 1707/1707/1692 | FAIL line 813/813/798 | FAIL line 1812/1812/1797 |

A test that passes with its own break in counts as a finding even if it did before the mend. Here every single break passed on the old tree too.

## Point 3: the helper (image, Python 3.12.3)

| Input | Prefix None | Prefix set | Prefix after | Same as importlib with no prefix |
|---|---|---|---|---|
| no directory | `__pycache__/fake_helper.cpython-312.pyc` | same | restored | yes |
| relative path | `tests/__pycache__/…` | same | restored | yes |
| absolute path, `.txt`, `.pyw` | beside the source | same | restored | yes |
| None, an int | TypeError | TypeError | **None** | — |
| cache_tag None | NotImplementedError | NotImplementedError | **None** | — |

The results were the same whether the process itself was started with a prefix or without.

## Point 4: gate D

**Its starts, member by member.** Both trees make the same starts:

| Start | Before | Mended |
|---|---|---|
| `-I -B` | inherited environment | environment without PYTHONSAFEPATH |
| `-I -B -X pycache_prefix` | inherited environment | environment without PYTHONSAFEPATH |
| `-B` (no `-I`) | inherited environment | environment without PYTHONSAFEPATH |
| `-I -c sys.path` probe | inherited | inherited |
| one `-I -B` start per relative path entry | inherited | inherited |

How many relative path entries the image has, I didn't establish.

**Runs of the test:**

| Tree | Plain | With prefix |
|---|---|---|
| mended | ok | ok |
| before | FAIL line 3511, "1 != 2" | FAIL line 3511, "1 != 2" |

**My probe** (13 modules planted in `rtl/gate`, 15 at the tree's top and 15 where it starts; the starting directory was a temporary directory outside the tree):

| Start | Exit | First line | Planted modules loaded |
|---|---|---|---|
| `-B`, PYTHONSAFEPATH=1 (as `env/run` gives it) | 1 | gate D … (stub mode); runs to "part run" | none |
| `-B`, PYTHONSAFEPATH removed | 2 | FAIL G3 … `rtl/gate` | none |
| `-B`, PYTHONSAFEPATH=1, PYTHONPATH with `rtl/gate` first | 2 | FAIL G3 | `rtl_gate.sitecustomize` |
| `-I -B`, either environment | 1 | runs to "part run" | none |

The README's sentence quoted in finding 4 is false in the image as `env/run` gives it.

## Point 5: the registry

- `gates/run --hash` on `tree\` prints `D de55b2e106b186ed603cf86d75c2b9262692f9015dd104f7e37c2703198fa02e`, which matches `parcels.json` line 444. Only that line changed.
- `gates/run --no-tests` printed "ok    registry: 4 registered, 6 reserved; gates, hashes, owners, rates and kits agree with the tree" and ended "part run (the tests were not run): no pass given (5 notes)", exit 3.

## Point 6: the plan item, clause by clause

| Clause | Source (how it shows it) | Source's words | Item the same? | Verdict |
|---|---|---|---|---|
| ran the whole one command without the controls | `plain-run\README.txt` (a run) | "python3 -I -B gates/run 2>&1" | yes | true |
| failed: five tests of two files | `run.txt` (a run) | "FAILED (failures=4, skipped=2)" … "FAILED (failures=1)" | yes | true |
| nothing those tests test | `run.txt` (a run) | only two FAIL lines, both about tests | yes | true |
| four forge a file and ask in their own process | `test_run.py` before, lines 630/789/1685/1788 (a reading) | `importlib.util.cache_from_source(...)` | the line-1788 test's forging is done by its child | mostly true |
| since the fourth round, tests started with a prefix | history 0d868ec, at: `gates-run` line 737 (file history) | `proc = python_child(["-m", "unittest", ...` | yes | true |
| the four stop, saying they show nothing | `run.txt` (a run) | "line 1791 … assertTrue(os.path.exists(cached)) AssertionError: False is not true" | no | **false for the line-1788 test** |
| with no prefix they pass | `trial\before\run-plain.txt`; my `work\c` run | "Ran 4 tests … OK" | yes | true |
| that morning's run was unittest, not the one command | `entry-053311.md` (the lead's ledger) | "the command `python3 -I -B -m unittest discover -s tests -t . -v`" … "the one command itself was not run" | yes | true per ledger |
| gate D's ninth round | `commits.txt` (file history) | "Gate D, round 10 (GD10)" … "first holds the failing test" | no | **false: tenth** |
| expects the gate's directory first | `test_gate.py` lines 3513–3514 (a reading) | "without -I Python itself puts rtl/gate/ first" | yes | true |
| a later simulator-path round sets PYTHONSAFEPATH | history 19a8764 `env-run` line 231, 05:43 after 00:48 (file history) | "PYTHONSAFEPATH=1; export PYTHONSAFEPATH" | yes | true |
| with it Python does not | my probe (a run) | `sys.flags.safe_path` True, no `''` entry | yes | true |
| verified each on its own branch | none in my folder | — | — | lead's word only |
| mended the tests, not what they test | my file comparison (point 1) | only 4 files; `gates/run`, `check.py` and `gatelib.py` unchanged | yes, but the README was left untrue too | true, incomplete |
| the four take the place beside the source whatever they were given | helper run (point 3) | prefix ignored at every input | yes, except on an exception | true |
| the one test's starts are made without the setting | `test_gate.py` (a reading) | `env = dict(... if k != "PYTHONSAFEPATH")` | the three loop starts only | inexact |
| gate D's hash is the mended directory's | `--hash` (a run) | "D de55b2e1…" | yes | true |
| ledger records no passing whole run after the fourth round | `all-checks-passed.txt` (the lead's ledger extract) | lines after 12:03:57 on 2026-12-10: 8119, 8134, 9562, 17483; none is a passing run of the lead's | yes | true of the extract |
| seam merged without one | `entry-053311.md`; `m2.txt` line 17490 (the lead's ledger) | "built the final tree with no whole run of the one command" | yes | true per ledger |
| no whole run on the mended tree when written | trial files (the lead's word) | only single tests and `--no-tests` | yes | consistent |

**Figures in the item:**

| Figure | Read from | My value |
|---|---|---|
| "second reading" | PLAN.md lines 1574–1575 (the lead's word) | second |
| "five" tests, "two" files | `run.txt` | 4+1=5; 2 |
| "Four" / "the four" (twice) | `run.txt` | 4 |
| "fourth round" (twice) | `commits.txt` | fourth |
| "that morning" | `entry-053311.md`: 04:46–05:32, 2026-12-11 | yes; the failed run started at 18:20 UTC |
| "One test" | `run.txt` | 1 |
| "ninth round" | `commits.txt` | **10** |
| "two rounds" | the commits | 2 |

**What a reader of the item could wrongly take from it:**
- that the tests are unchanged apart from where they look (a case was removed);
- that the mended tests show the per-control clearing and the prefix;
- that gate D's README is still true;
- that the helper is safe on every input.

## Point 7: the plan's test

`python3 -I -B -m unittest discover -s tests -t . -p "test_plan_amendments.py" -q` gave "Ran 14 tests in 0.374s", "OK", exit 0. The same with `python`: 14 tests, OK, exit 0.

## What I didn't check, and what I ran versus only read

- **Not checked:**
  - the whole one command;
  - other tests in `tests/`;
  - how many relative path entries the image has, i.e. how many hook-directory starts gate D's test makes;
  - the clearing before a gate's own tests (no break run);
  - whether `usercustomize` is loaded under `env/run`.
- **Ran in the image, on `aibox`:**
  - all the test runs and break runs above;
  - the helper probe and the gate probe;
  - `--hash`, `--no-tests` and the plan test.
  - Output is in `work\a\build\wfm-a1`, `work\a\build\wfm-a2`, `work\b\build\wfm-b1` and `work\c\build\wfm-c1`.
  - Booking B1431 is released.
- **Read only:** the history files, the ledger extracts, the lead's trial output, the READMEs and the plan.

I didn't see the computer's name in any file.

Files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WFM\`:
- limits.txt
- summary-a1c1b1.txt
- summary-a2.txt
