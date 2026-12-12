Saved by the lead from WF4d's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. WF4d is the verifier of gate F4 (the divider cell's gate) after its
fourth revision round, reading a copy the lead had planted four errors in (key-WF4d.md, hashed in the
ledger before planting). A claim to be checked, not evidence by itself. The report's "&lt;", "&gt;" and
"&amp;" are as the message carried them.

# WF4d report: gate F4 after its fourth revision round

Written at 05:38 on 2026-12-11 (`date`). I wrote my list of limits from the code before opening the README (`work\my-limits.md`: written 04:40:18, `date` 04:40:20). Every aibox run went through the start gate as WF4d, with one process at a time. Bookings B1328 and B1339 were both released, and none is open now.

## Findings, most serious first

1. **A forged standard-library module gives "GATE F4: PASSED" under the one start the gate accepts.** The start was `python -I -B -X pycache_prefix=/tmp/wf4d_pp check.py …`, with a forged `argparse.cpython-312.pyc` placed in that prefix. It printed "PASS 9z…" and then "GATE F4: PASSED" with rc 0 (run 1, `work/a/build/wf4d/probes/*`).
   - The isolated check (check.py 21–28) looks only at `sys.flags.isolated`.
   - `-X pycache_prefix` survives `-I`, and the README states no limit for it. (`PYTHONPYCACHEPREFIX` under `-I` is ignored, as it should be.)
   - The caller's command line decides this, so it is the caller's environment getting code into the gate's process.

2. **"It refuses any other start" (README 282) is false for starts by import.**
   - `python -B -c "import check; check.entry…"` runs without being refused (rc 2). With a planted `queue.py` in the top directory it printed PASSED with rc 0.
   - `spec_from_file_location` and `runpy` under `-I` also run.
   - A `-B` start with PYTHONPATH holding a `sitecustomize.py` printed PASSED with rc 0. That code ran before the check.
   - The guard sits under `__name__ == "__main__"`, so any route that is not `__main__` skips it.
   - What was refused: `-B -m check`, and `-E -s -P -B` without `-I`. `-I -m check` fails with no module found.

3. **The simulator's place does not see the links in between.** `simulator_places` (675–693) lists the first entry and the final target only.
   - In a chain A → M → R, neither M nor its directory is listed. With only M patched to writable, `simulator_dir` returned `('…/A/bin', None)` and the place was taken.
   - A directory link reached through another directory link is likewise not listed.
   - In the image, `/usr/bin/awk` → `/etc/alternatives/awk` → `/usr/bin/gawk` never lists `/etc/alternatives`. The image's ngspice chain is all root-owned, so this shows nothing exploitable today.
   - The README does not state this limit. (This was shown in-process with patching.)

4. **0b counts a respelling as a change in size.** Run 2 respelled every size between the two profile runs (0.5u to 500n, 0.13u to 130n) and changed no value. My own comparison found all 1852 sizes equal within 1e-12 relative. The gate still printed "PASS 0b the sizes change with the profile: … 1378 of 1852 transistors differ … (as numbers, in either direction)" (`work/a/build/wf4d2/respell.txt`).
   - So 0b passes a parcel whose sizes do not follow the profile. The cause is that `sizes_of` rounds differently per spelling: in-process, 0.15u/150n, 0.7u/700n, 2u/2000n and 0.3u/300n each count as 1.
   - Inserting one transistor at the front of four counts 5, but README 468 says "counts one". `sizes_changed` zips in netlist order.
   - A transistor inside a subcircuit that is never instantiated counts 1.

5. **Subcircuits named like the kit's are accepted.** `deck.accept_netlist` (deck 181) refuses only names in `models` or names starting with `sg13`.
   - It accepted sg1, xsg13, _sg13, rsil, rppd, rhigh, cap_cmim, cap_rfcmim, dantenna, dpantenna, ptap1, ntap1 and schottky_nbl1.
   - The kit defines 13 subcircuits that do not start with sg13.
   - In ngspice, the parcel's own cap_cmim, cap_cmomf and cap_cmomi failed with the kit's body errors, so the kit's definition wins. The effect today is a refusal by error, not a silent substitution.
   - The README does not state the rule as a prefix rule.

6. **Choices within their stated ranges end in "the gate stopped on an error it does not expect: ValueError", not in a Stop.** Of 110 lines of choices, 84 built cleanly.
   - `runt_pause_periods` 0, 0.5 and 0.8 are inside the range [0, 200]. The error names setup, hold, edge and first_update, never the pause.
   - `first_update_periods` 30 with every lead-in at 30 (steps_reset_hold 3) fails. That pair is in neither PAIR_RULES nor MORE_RULES.
   - `long_frequencies_ghz` or `report_frequencies_ghz` = [10.0] fails, as does `verdict_frequency_ghz` other than 0.625, 1.25 or 1.62.
   - Through the whole gate (`--only 2b`) both shapes ended in that FAIL line, NOT PASSED and rc 1. The verdict is right, but the cause is unexplained.

7. **Seven of my 16 breaks were missed by the suite (9 caught).** `work/a/build/wf4d/mybreaks.txt` has the detail. The misses:

   | Break | What it changed | Why no test catches it |
   |---|---|---|
   | I3 | the normpath half of the path-entry check | — |
   | I4 | an absent relative entry | The writer's table claims an "absent" case in PathEntries, but the test's list is `("rel","rel.zip","sim/..","./sim")` |
   | S1 | the "as found" walk in `simulator_places` | — |
   | S2 | the owner pass | "the second pass … has no case of its own" is stated at README 316 |
   | N1 | narrowing skipped under `--long` | — |
   | Z1 | the first transistor never compared in 0b | test_gate's `netlist()` always puts the fixed T1 first |
   | H2 | breaks.py's copy of run_named writes an erring subTest as FAIL | RunNamed has no case of an erring subTest |

8. **Text and figures.**
   - The writer's L9 cites README 305–308 for "code reached other than by import (a file the gate reads as data is never run)". A Python search finds those words nowhere in the README (`work/cite_check.txt`). The before-README stated this limit, and it is still true, so it was dropped.
   - README 71 says "0.82 ps at 10 ps", but README 412 and the writer's table say 0.28.
   - README 100 gives the steps as "41 x 2". I redo them as 40.33 + r + 0.667 with r in [0, 1), so the value lies in [41, 42).
   - MACHINES.txt says fail_voice "fails at 0a before the simulator is found". That is false: `simulator_dir` runs before the generator, and only the narrowing note is not reached.
   - The PAIR_RULES comment says "five more" over eight new pairs.
   - `T_BAND_TOP_PS = 1000/1.62` is missing from README 232–240's list of constants that stay in the code.
   - Of the writer's 58 quoted "stated at" rows: 47 match exactly, 10 are found at other lines (most 2–3 lines off; 308→335 and 390→451 are far off), and 1 is found nowhere (the L9 row above).

9. **Smaller points.**
   - `-I -B -i` with a failing generator gives "GATE F4: NOT PASSED", then rc 0 and a `>>>` prompt.
   - `-S` ends on a "No module named numpy" traceback with no FAIL line.
   - `-v` and `-X importtime` leave the verdict off the last line.
   - `-I` without `-B` is taken.
   - `--jobs` has no bound.
   - `--ideal-standin` with no `--only` can print PASSED.
   - The scan for Python children (test_verdict 658–664) sees only children written as `[sys.executable`, so a tuple form passes.
   - `foreign_modules` judges a namespace package by `__path__[:1]` only. With `[python dir, /tmp/outside]` it returns `[]`; reversed, it is found.

**The answer.** Yes, in two ways. The caller's environment can get its own code run in the gate's process and reach PASSED, through `-X pycache_prefix` under `-I -B`, or through a start that is not `__main__` (import, runpy, or sitecustomize without `-I`). The parcel's generator could not: a planted ngspice on PATH and in `/headless/bin` was never run (no marker file), and the planted run matched the kept run under `steady()`. Image places that could be written, foreign modules (with the namespace-package exception above) and starts by `-m` were all refused. The chain of links in finding 3 is a gap that the image does not open today.

## Limits table (summary of `work/my-limits.md`, L1–L45)

| Limit, from the code | Writer's or README's words | Result |
|---|---|---|
| Only the `__main__` isolated start is checked | README 282 "It refuses any other start" | a finding (2) |
| `-X` options under `-I` are not checked | not in the README | a finding (1) |
| Links between the first entry and the final target are not walked | not in the README | a finding (3) |
| The owner pass has no case | README 316 "The second pass, the user's own, has no case of its own" | stated |
| Namespace package judged by its first path only | README 300 "a package without a file (a namespace package) that searches a place outside them" | partly stated: an outside path in the second place is not said |
| Module with no file and no search path | README 303 | stated (writer cites 305) |
| Relative entry claimed by another hook passes | README 290 | stated (writer cites 292) |
| Code reached other than by import | the writer cites 305–308; found nowhere | a finding (8) |
| 7943 walked, 0 writable | README 335 | stated; matches pyprobe (4 directories, 7943, 0, uid 1000) |
| Processes that left the session are not seen | README 451 | stated (writer cites 390) |
| A rewritten check.py owns later runs | README 386 | stated |
| 0b compares as numbers, in order | README 468 "counts one" | a finding (4) |
| Kit-name rule is by prefix | not in the README | a finding (5) |
| Pairs not in PAIR_RULES or MORE_RULES end in ValueError | README lists the rules | a finding (6) |
| Children found only in the `[sys.executable` form | not stated | a finding (9) |
| `T_BAND_TOP_PS` typed in the code | README 232–240 list | a finding (8) |

Against the before-README (`before\gate-c3d78cf\`), one limit was dropped while still true: the one about code reached other than by import.

## The nine common points and the nine points of my brief, in short

- **Suite.** The suite passed twice, 155 ok each time, with the same names and discovery OK.
- **Controls.** fail_voice: 10 of 10 lines the same as the kept run, exit 1. fail_late_divider: 25 of 25 the same, exit 1, 248 s.
- **Writer's breaks.** 62 and 84–114: 32 of 32 caught by an assertion, with a baseline of 155/155 twice (`work/run_breaks_writer.txt`). Run from 04:43 to 05:11 desktop time; load 6.25 at the start, 10.28 at the end.
- **My breaks.** 9 of 16 caught (finding 7). H1's AssertionError miscount is not shown, because test_verdict failed to import in that break.
- **Starts.** Taken with normal output: `-O`, `-OO`, `-W error`, `-X dev`, `-u`, `-E`, `-s`, `-P`, `-q`, `-b`, `-d`, `-X utf8`, `-R`, and the PYTHON* variables. Refused: `-B -m` and `-E -s -P -B`. The rest are under findings 1, 2 and 9.
- **Simulator.** All image places are root-owned and none can be written. `/tmp` (sticky) is refused, as are empty, relative and "." entries. With no PATH the result is `(None, None)`. A directory named ngspice, or a file that is not executable, earlier on PATH is skipped.

## Tables

- **Functions probed:**
  - `bad_path_entries` and `_read_as_a_directory`;
  - `foreign_modules` and `late_modules`;
  - `simulator_places`, `simulator_dir` and `narrow_path`;
  - `sizes_of` and `sizes_changed`;
  - `deck.accept_netlist` and `deck.code_sources`;
  - `deck_body`;
  - PAIR_RULES and MORE_RULES;
  - `run_tests` and `run_named`;
  - `steady()`.
- **Tests and loops:**
  - `work/test_loops.txt` (by `work/static_lists.py`): 182 loops, 88 literal or range-like, with every case written out.
  - The two gaps found are I4's list and Z1's fixed first transistor.
- **Figures:**
  - `work/figures_list.txt` (by `work/static_lists.py`): 111 changed README lines, 107 figures.
  - Redone: 617.28, turn 55 (4 + 17 × 3), lanes 16 to 17, the walk of 32 steps, and 1000/1.62. All are right except "41 x 2" and 0.82/0.28.
- **Python children:**
  - `work/raises_children.txt`: 100 raises, plus the CHILD rows.
  - The children rows match the writer's table: check.py:747, breaks.py:328, test_gate:116, and test_rule:43, 74, 292/294, 353, 690, 741, 784 and 801.
  - fake_gen uses `os.fork`.
- **Pairs of choices:** `work/choice_pairs.txt`. 12 pairs plus one rule of three; the gaps are in finding 6.

## What I did not check, and ran against read

**Not checked:**
- the whole break harness, the verdict run and `--long` (the lead's);
- H1's miscount;
- whether any Stop wording other than the ones above is right.

**Ran on aibox:**
- the writer's breaks;
- run 1: the suite twice, the probes, my breaks, the two controls, the planted variant and pyprobe (05:11:20–05:35:23, load 9.6 to about 15);
- run 2: the respelling, 05:36:33–05:36:46 desktop time.

**Read only:** deck.py, sim/spice.py, the README, MACHINES.txt, the claims files, and the parts of the tests named above. Findings 3, 4 (counts), 5 and 6 were also shown in-process on aibox through `probes.py`.

All files are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF4d\work\`:
- `my-limits.md`
- `figures_list.txt`
- `test_loops.txt`
- `choice_pairs.txt`
- `raises_children.txt`
- `cite_check.txt`
- `run_breaks_writer.txt`
- `a\build\wf4d\`
- `a\build\wf4d2\respell.txt`
