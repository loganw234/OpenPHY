Saved by the lead from WOC4's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WOC4 is the verifier of
the one command after its fourth round (brief-WOC4.md), on a copy of the branch one-command-2 at a8a96bf in which the
lead had planted four errors (key-WOC4.md, hashed in the ledger before the copy was planted; not shown to the
verifier). Its line numbers are of that copy.
# WOC4 report: the one command after its fourth round

**Verdict: the round does not hold.** I made six configurations end "all checks passed", exit 0, while something the run owes did not run or did not hold. Five of them come from new findings:
- a script outside the tree run as the gate;
- a gate file swapped and put back mid-run;
- an outside directory, holding compiled modules, linked into a gate;
- tests that are all expected failures;
- the forged-summary case, which is already stated.

The round's main claim, D1 ("the judge runs from source"), is false in three ways I measured. The D6 claim is false by a run with no artificial delay. Six of my eight own breaks pass every test named for them. The README gives the wrong exit code for the refusal at the start, and it lacks a limit the report says it states.

## Findings, most serious first

1. **Compiled files are run under a gate, outside every hash and refusal.** The causes are `gates/run:216-217` (`gate_hash`), `894-906` (`clear_bytecode`) and `198-208` (`tree_files`).
   - `os.walk` does not go into a directory that is a symbolic link, so that link and everything behind it is:
     - not hashed;
     - not listed, so no ownership check and no line-ending check;
     - not refused and not cleared.
   - Gate X puts its own directory first on `sys.path` (`calib/gate/check.py:37-38`). I made the link `calib/gate/spec`, pointing outside the tree to a package of sourceless `__init__.pyc` and `extractors.pyc`. Probe "hidden":
     - gate X's hash is still the registered one, before and after I changed the compiled file;
     - nothing new is listed, and `clear_bytecode()` refused and removed nothing;
     - a child with `-I -B -X pycache_prefix` and gate X's `sys.path` imports `spec.extractors` from `.../calib/gate/spec/extractors.pyc`, the forged text.
   - Harness "linked": the same link in a whole run with the lead's tests ends **"all checks passed (5 notes)", exit 0**.
   - This contradicts:
     - README:30-31 ("any file of a gate (code or data) has changed");
     - README:73-76 ("a compiled file under the tree is not read");
     - the docstrings of `gate_hash` and `python_child`.
   - The README does not state it.

2. **A file run as a script is run as compiled code, whatever its name.**
   - Measured in the image's Python 3.12.3 (probe "python"):
     - a `.py` whose bytes are a `.pyc` (it starts with the magic number) runs as compiled code;
     - a zip named `.py` that holds `__main__.pyc` runs as compiled code;
     - a directory named `x.py` that holds `__main__.py` runs as well.
   - Harness "compiled_scripts":
     - M's control script was compiled bytes and X's control script was a zip of `__main__.pyc`;
     - both were judged "as it must" and both kept runs matched;
     - there was no FAIL and no refusal (exit 3 only because of `--no-tests`).
   - The line-ending check passes both files over (a NUL near the start), and `in_place_of_source` looks only at names.
   - README:76-84 lists what loads in place of a source and what does not; this is neither.

3. **D3: a gate file changed and changed back during its step is not seen, and the README does not say so.**
   - Harness "toctou":
     - one of the lead's tests leaves a process running;
     - that process waits until gate X's process appears in `/proc`, rewrites `calib/gate/zz_helper.py` (imported after a short pause) to say PASSED, then puts it back once the process ends.
   - Result: "ok gate X passes", "the gates at the end of the run: each one's files and pass lines are still the registered ones", **"all checks passed (4 notes)", exit 0**. Unchanged, that gate does not pass.
   - The window runs from `still_registered` (`gates/run:1111`) through the clearing walk in `run_one` (`959`) to the moment the process reads the file.
   - The report's limit 6 ("changed and changed back between two hash checks ... stated, 120–121") is false. README:120-121 is the end of the kept-run sentence and "A caller who sets"; no sentence anywhere states this limit. The broken line wrap at README:120-123 suggests a sentence was taken out there.

4. **D6 is false: controls start after a clearing has failed, under `--jobs`, with no delay added** (`gates/run:1014-1029`, `959-962`).
   - The check of `STOPPED` and the start of the control are not one step. A thread that checked before the failure then clears (a walk of the whole tree) and starts its control afterwards.
   - "race_big": 60,000 empty files under `tests/`, nothing patched except the one failing clearing.
     - The first controls of A, D and X started 27, 57 and 73 ms after M's clearing failed.
     - The README (93-96), the usage text (`gates/run:34-37`) and the `cleared()` docstring all say no control that has not started is started.
   - "race_slow": the clearing lengthened to one second, which stands for a larger tree. A_1, D_1 and X_1 started 0.84 to 0.93 s after the failure, and their results counted.
   - The round's test (`test_with_jobs_no_control_starts_after_a_clearing_has_failed`) passes only because A, X and D's first controls are still asleep when the failure happens.

5. **A gate's own `command`, the step that prints "gate X passes", is held to nothing** (`gates/run:963`, `1113`; `check_controls` checks only controls).
   - Harness "gate_command_outside": X's command `["../outside_gate.py"]` ran a script outside the tree. Result: "ok gate X passes", **"all checks passed (4 notes)", exit 0**.
   - The round closed this for controls (WOC3's finding 5) but not for the step that decides whether a gate passes.

6. **D5: tests that are all expected failures pass** (`gates/run:711-713`).
   - Probe "unittest": `OK (expected failures=1)` was judged "pass: 1 tests (0 skipped)".
   - Harness "expected_failures": a whole run ended "all checks passed (5 notes)", exit 0.
   - The README does not state this.
   - The other way round: one passing test plus a class skipped in `setUpClass`, or subtests skipped, is a FAIL saying "every one of the 1 tests was skipped", which is untrue. That error is on the safe side, but the message is false.

7. **README:86 says the refusal at the start gives exit code 2; it gives 1.** Measured twice (probe "start_refusal" and harness "start_exit"): exit 1, "1 FAILED". The code returns 1 (`gates/run:1283`) and the round's own test asserts 1 (`tests/test_run.py:1827`).

8. **Kept runs and control scripts outside the gate's directory are in no hash.**
   - `check_controls` requires only "a regular file inside the tree"; the README says "the run kept beside the gate" (37).
   - The round's own test (`tests/test_run.py:1960`) gets "all checks passed", exit 0, with every control script and kept run under `tests/`, outside every gate's hash.
   - Not stated.

9. **The README overstates what `steady()` masks: more differences are hidden than it says** (`gates/run:777-781` against README:117-120; probe "steady"). Each pair below compared equal:
   - `python 3.12.3` against `python 3.11.9/NOT-PASSED`;
   - `    python 3.12.3` against `    python 3.12.3:GATE-M:-NOT-PASSED` (the pattern ends in `\S*`);
   - `a\nb` against `a\x0bb`, `a\rb`, `a\x1cb`, `a\x85b` and `a\u2028b`: `str.splitlines` treats each as a line end, while `pass_on` says only a line feed ends a line;
   - trailing `\u3000` and `\x0c` (said only as "white space").

   README:120 says "every other difference is" seen. The D7 test, "...masks ... only", has none of these cases.

10. **What is behind a `.git` directory, and a sibling of an as-fetched directory, is never refused or cleared** (`gates/run:895-899`).
    - `startswith(f)` has no separator, so `third_party2/` is passed over along with `third_party/`.
    - Probe "hidden": `third_party2/zz.pyc`, `calib/gate/.git/zz.pyc` and `tests/.git/zz.cpython-312-x86_64-linux-gnu.so` all stayed after a clearing, and `gates/run --no-tests` gave no FAIL.
    - `gate_hash` also leaves out every name ending `.pyc`, so `calib/gate/.git/zz.pyc` was outside the gate's hash.
    - This contradicts README:87 ("every compiled Python file in the tree is removed") and the `clear_bytecode` docstring.

11. **No test holds the link rule or the real-place rule of `path_in_tree`.** Breaks O1 (the `islink` check removed) and O2 (the real-place-outside check removed) pass all four D4 tests (Ran 4, OK, both). README:50-52 states both rules.

12. **Other D4 edges, from probe "path_in_tree":**
    - a hard link into the tree of a file outside it is accepted as a kept run (`None`); I changed it from outside and it read "changed from outside the tree";
    - a path through a linked directory whose target is inside the tree is accepted.
    - Not stated.
    - Probe also: `'absent.pý'` is not taken as naming a file, though the README's rule ("a dot, a letter and letters or digits") says it is.

13. **README:110-111, "python -I -B gates/run leaves no compiled file in the tree", is false.**
    - Harness "leaves_compiled": a gate's child, in the last control, left `tests/__pycache__/fake_zz.cpython-312.pyc`; nothing cleared after it.
    - The README's own example (102-105) says gate A writes such files.
    - That example is itself untrue on this tree, from reading: gate A runs `toolworker.py` with `-I -B` (`tools/profile/gate/check.py:182`, `752`), which runs `write_profile.py` by `runpy` in the same process. So README:98-99 and 103-105 describe a writer that does not exist. I did not run gate A.

14. **"What the three leave" names only a gate's children** (README:96-100). Other grandchildren also run without the flags, from reading:
    - the lead's tests' children (`tests/test_gate_m.py:1505` runs gate M's `check.py` with `-I` only);
    - the environment check's child (`env/inside.py:26` runs `python3 -c "import sys, numpy"` with neither `-I` nor the prefix, its working directory the tree's root, so `sys.path[0]` is the root).

15. **Tests that hold less than their names, shown by breaks that pass:**
    - O3 (names compared without stripping) passes `test_a_controls_name_is_not_blank_and_not_another_controls`: no case differs only by white space.
    - O7 (a backslash no longer makes an argument a file) passes `test_a_controls_command_names_files_inside_the_tree_only`: its backslash case also ends in `.json`.
    - O4 (`python 3`, with no dot, masked) passes the D7 test.
    - O5 (the first "Ran" count taken instead of the last) passes all four D5-related tests.
    - `tests/test_refusals_run.py:789` keeps its name, "...and a compiled file beside its source are gone...", but no longer plants one.

16. **Small points:**
    - README:91, "a symbolic link is removed, never followed": a link `tests/zz_link.pyc` pointing to a file is followed in order to refuse it (named in the FAIL). It is then removed (probe).
    - README:44-46: under `--jobs`, after a stop that is not a clearing (a KeyError), later controls do start (the round's own test shows it). The README's "controls that had started" is not exact.

## My limits (written first, `work\my-limits.md`) and how each ended

| # | Limit | Ended |
|---|---|---|
| L1 | A run without `--controls` can pass | stated at README.md:113 |
| L2 | Linked directories, `.pyc` names and empty directories are outside the gate hash | a finding (1, 10) |
| L3 | Change-and-restore between a hash check and the step; leftover processes | a finding (3) |
| L4 | Control scripts and kept runs outside the gate directory; lead files; the work | a finding (8); the registry and `gates/run` stated at README.md:114-116 |
| L5 | Grandchildren do not inherit the flags | stated at README.md:96-99 for a gate's children; a finding (14) for the rest |
| L6 | A script run by name as compiled code or a zip | a finding (2) |
| L7 | `.git` directories and as-fetched prefix siblings are not searched | a finding (10) |
| L8 | A refused file written after a clearing is not seen | stated at README.md:99-100 |
| L9 | `remove_quietly` leaves a directory after three tries | stated at README.md:90-91 |
| L10 | Arguments not taken as files (`-ofile.py`, `Makefile`, `x.7z`, non-ASCII) | stated at README.md:52-54 and 128-129 (`pý` a finding, 12) |
| L11 | Hard links; a linked directory on the way | a finding (12) |
| L12 | A non-UTF-8 kept run passes the check, then stops the walk | a finding, minor: it ends in a FAIL, but is unstated |
| L13 | `steady` masks wider than said | a finding (9) |
| L14 | Forged summary; expected failures; skip counting | forged summary stated at README.md:126-128; the rest a finding (6) |
| L15 | `--hash` with an unreadable registry gives a traceback | a finding, minor and unstated |
| L16 | `bash -l` in the image | a finding, minor and unstated |
| L17 | Ignored files are not listed or owned | stated in part at README.md:123-125; a finding for linked directories (1) |
| L18 | Under `--controls` (all), a complete control set is not tracked | stated in effect at README.md:41; each stop gives a FAIL by name |

**Against the report's list:**
- Limits 1-5 and 7-19 are at the lines given, except limit 5, which is inaccurate (finding 9).
- Limit 6 is not at 120-121 and is stated nowhere (finding 3).
- Limit 20 is the README sentence at 96-98.

## The nine points

1. **A run that passes when it should not** (14 whole runs in the harness, plus about 10 more as probes).
   - Exit 0 wrongly: "gate_command_outside", "toctou", "expected_failures" and "linked", plus the round's own test at line 1960 (finding 8).
   - D2: a gate directory removed during the lead's tests, during its last control, and at the end is caught by name (the round's tests, which passed in my full run).
   - D3: changes before each step are caught by name. A change made and undone inside a step is not.
   - D5 runs: all skipped is caught; none ran is caught; expected failures pass; a forged summary passes (stated).
   - D6: race shown (finding 4).
2. **Something other than the source is run.**
   - D1a holds: the import test passed, and R1 is caught.
   - D1b, direct children: they carry `-I -B -X` on both sides of env/run (R2-R4 are caught by their tests).
   - D1b, forged `__pycache__`: the round's own test measures it, and it passed in my full run.
   - My grandchild probe was invalid: the planting code ran under a prefix, so the forged file landed in the prefix directory. That limit stays stated, not measured by me.
   - D1c: the listed kinds are refused, but three ways around it exist (findings 1, 2 and 10).
3. **The registry's words (D4):** 25 `names_a_file` inputs, 16 `path_in_tree` inputs and one `check_controls` entry. Findings 5, 11 and 12.
4. **Options and the comparison:** 20 `options` forms, all as the usage says. `--hash` alone gives 0, and with any other option it is refused (exit 2). `steady`: 15 pairs, 12 masked, 10 of them beyond the README's words (finding 9).
5. **Can the tests fail?**
   - `tests/test_run.py` whole: Ran 128 tests in 1038.7 s, OK.
   - The round's 17 breaks, made again: all are caught, each by an AssertionError in the named test (R1-R17).
   - My 8 breaks: O6 and O8 are caught; O1, O2, O3, O4, O5 and O7 pass every named test.

   Functions I probed at inputs the tree does not hold:

   | Function | Inputs tried |
   |---|---|
   | `steady` | version suffixes, `\x0b \r \x1c \u2028 \x85`, Arabic digit, `\u3000`, `\x0c`, final newline, `python 3` |
   | `names_a_file` | 25 forms (`-ofile.py`, `x.7z`, `pý`, a trailing `\n`, `=x/y`, `--a=b=c/d`, `~/x`, ...) |
   | `options` | 20 forms (Arabic digit, full-width 2, `+2`, `00`, 9999, 10000, `--controls=all`, duplicates, `-h`, `--hash --bogus`) |
   | `path_in_tree` | link to a file, linked directory inside, link outside, hard link, FIFO, dangling link, trailing `/`, `//`, empty, case, `C:x`, NUL |
   | `check_controls` | hard-linked kept run, script under a linked directory, `'b '` and `'b'`, `-o...`/`Makefile`/`x.7z` arguments |
   | `gate_hash`, `tree_files`, `clear_bytecode`, `in_place_of_source` | linked directory to outside `.pyc`, `.git/zz.pyc`, `.git/*.so`, `third_party2/zz.pyc`, empty directory, link named `.pyc` |
   | `judge_tests` / `unittest_said` | expected failures, class skip plus one test, skipped subtests, FAILED then OK with exit 0 |
   | `control_set` / `run_one` | compiled script, zip script, outside `command`, swap mid-step |

   Tests I read assertion by assertion:

   | Test | Holds less than its name? |
   |---|---|
   | D1a import test | no |
   | D1b forged-cache tests (two) | no |
   | `test_every_python_child...` | records the driver's own children only (grandchildren unseen, as stated) |
   | `test_every_python_process_env_run_starts...` | the ssh line is checked as source text only |
   | D1c refused-before and at-every-clearing | no; nothing for links, `.git` or script magic |
   | D2 four forms | no |
   | D3 four tests | no; nothing for change-and-restore |
   | D4 kept, command and name tests | **yes**: no link, outside or hard-link case (O1, O2); names (O3); backslash (O7) |
   | D5 skipped | no; nothing for expected failures |
   | D6 | **yes**: timing hides the race (finding 4) |
   | D7 | **yes** (O4; finding 9) |
   | D8 | no |
   | D9 (three) | no |
   | `leaves_no_compiled_file` | holds `--no-tests` only, narrower than README:110-111 |
   | `refusals_run:789` | **yes** (name) |

6. **Is the text true?** False:
   - README:86 (finding 7);
   - README:30-31 and 73-76 (finding 1);
   - README:76-84, the list is incomplete (finding 2);
   - README:87 (finding 10);
   - README:91 (finding 16);
   - README:93-96, the usage text and `cleared()` (finding 4);
   - README:98-99 and 103-105 (finding 13);
   - README:110-111 (finding 13);
   - README:117-120 (finding 9);
   - the report's limit 6 (finding 3).

   True: the report's 128 tests (my run: 128, OK) and its D1-D9 break table (all 17 made again are caught).
7. **`env/run` (D11):** the diff against `before\env\run` is the new `python_in_image()`, `--check` and `--write-manifests` using it, the remote `subprocess.call` and ssh line flags, and the extra `rmtree` of the prefix directory. All are the flags or their cleanup.
8. **Outside its own tests:** both mended refusal tests were stale by design (D1c refuses a `.pyc` beside its source). They were not catching a fault. The first now holds less than its name (finding 15), and the second's `assertNotEqual(code, 0)` would not see the exit code 1 vs 2 question. I did not judge `mutate.py`.
9. **Other:** none beyond the above. I met no text in any file addressed to an agent.

## What I did not check
- I did not run the real gates' controls (A, X, D), so what each gate writes (README:102-108) is checked by reading only.
- The grandchild forged-cache probe was invalid (see point 2).
- I did not run the whole of `tests/`; only `test_run.py` whole, and the named tests under each break.
- Finding 14 is from reading only.
- Each race and swap scenario ran once (each succeeded on its first try).

## What I ran and what I only read
- **On aibox, in the pinned image, through the start gate:**
  - 15:08:45-15:26 (desktop clock): `tests/test_run.py` whole, from `work\b`, booked B1125.
  - 15:26-15:31: `woc4/probe.py`, `woc4/harness.py` and `woc4/breaks.py`, from `work\a`, booked B1128.
  - Both bookings are released. One process of mine was busy at a time.
- **On the desktop:** reading, writing files, `cmp`, and a one-second syntax check of my scripts.
- **`tree\` was never written.** `gates/run`, `env/run`, `README.md` and `tests/test_run.py` in `work\a` and `work\b` are byte-identical to `tree\`; my scripts are only in `work\a\woc4`, and results came back under `work\a\build\woc4`.

Files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WOC4\work\`:
- `full-run.txt`
- `my-limits.md`
- `a\build\woc4\probe.txt`
- `a\build\woc4\harness.txt`
- `a\build\woc4\breaks.txt`
- my scripts in `a\woc4\`
