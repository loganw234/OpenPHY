Saved by the lead from WA8's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WA8 is the verifier of
gate A after its eighth round (brief-WA8.md), on a copy of the seam branch at ae11624 in which the lead had planted
four errors (key-WA8.md, hashed in the ledger before the copy was planted; not shown to the verifier). Its line
numbers are of that copy. The report's "&gt;" and "&lt;" are as the message carried them.
# WA8 report: gate A after round 8

## Findings, most serious first

1. **1a no longer catches a pin capacitance quoted at another pin's line, and no test sees the change.** At `tree/tools/profile/gate/check.py:380` this round changed `r"^\s*pin\s*\("` to `r"^pin\s*\("`. Every pin line in the three kit files is indented, so the "another pin between" refusal never matches a real file.
   - Run (probes.out P8): I quoted the NAND's first pin at the second pin's capacitance line, on the real files. On ihp-sg13g2 (line 20220), sky130A (89883) and gf180mcuD (160047), `confirm_pin_place` now returns `[]` and **1a PASSES** ("all 102 quoted lines are at their line numbers"). Round 7's code (`before/`) FAILs each one with "another pin starts between the pin line and the capacitance".
   - My breaks M8 (cell check removed) and M16 (NAND pin order removed) were **missed** by `worksheet_against_the_files` and `lookup_place`.
   - README lines 594–595 still describe the refusal of "another cell or pin between". For real files that is no longer true.

2. **The independence check does not watch the tool's child processes (unstated).** `toolworker.py` watches only code files opened in its own process.
   - Run: stub `wa8_child` computes every lookup by calling the gate's own `libref` from a child `python3 -I -B -c`. Result: `PASS run … touched no Python file of the gate's`, 37 passed, 0 failed (stub_child.out).
   - Control: `fail_reads_the_gate`, which reads the gate in-process, FAILs as it should (stub_reads_in_process.out).
   - This is my limit L24. It is not stated in the README. Lines 446 and 461–463 cover reading authority.json only.

3. **The scenarios miss 13 of my 16 breaks** (mybreaks.out). Each break was judged by `test_gate.judge` against the scenarios named; the baseline held for all 17.
   - **Missed: M10 and M11.** 1d's and check 5's comparisons put back to `not abs(d) > line`, which lets a NaN pass. `a_figure_that_is_not_a_number_fails` tests `within` and `apart` only, never their call sites.
   - **Missed, gridpoint:**
     - M5: the settle filter on the slew only.
     - M6: the driver's load does not grow.
     - M7: `<` in place of `<=` at the tolerance.
   - **Missed, grid_rules:**
     - M1: a sweep longer than 20.
     - M2: tune up to 3.009.
     - M3: a margin of `True` taken.
     - M4: the sweep's last multiple up to 20.5.
   - **Missed, check.py elsewhere:**
     - M8 and M16 (finding 1).
     - M9: the summary's time printed with "%.1f".
     - M13: far 1.3 in place of 1.4.
   - **Caught:** M12, M14, M15.

4. **Four breaks in test_gate.py are anchored to text that is no longer in check.py.** A full run therefore reports "anchor" four times.
   - The four lines are `tests/test_gate.py:620`, `655`, `662` and `666`.
   - count.out: "breaks whose anchor is not found exactly once: 4", each found 0 times.
   - one.out: `neighbour_corner`, `doubling_needs_the_file`, `spice_both_sides` and `worksheet_adds_up` each show `anchor`, and one.py exits 1.
   - So these four checks (the old 6 self-check, 3a's doubling, 6's two sides, 1b's re-adding) have no live break. The report's "179 caught, 0 missed" covers 20 scenarios that do not include these four.

5. **README:304 gives a wrong figure: it says slow passes from 0.8728; it is 0.8782.** room.out prints "slow … 0.8782 to 1.1615".
   - P10 run: at f=0.8728 both room.py and `check_6_grid` FAIL. At 0.8784 both pass.
   - I remade it by hand from pass_tool.txt's counted ratios (0.99996, 1.00941, 0.98727, 1.00992): 1.00992/1.15 = 0.87819 and 0.98727/0.85 = 1.16150.

6. **The report's pass_lines hash is wrong.** GA8-report.md:149 gives `779bc2a8…` "unchanged". `gates/run --hash` on the tree gives `A pass_lines 399cdafe12aef4089ffedfdedfe40dddf60e976f8574cf44b9ce69b8d3db9fe6` (hash.out), and that matches the registry. The gate hash `22d12b7f…` matches.

7. **A true limit was removed from the README, and the report says it is still stated.**
   - Before-README line 315 said that a lookup exactly at an axis end is not asked.
   - It is still true: no hand point lies at an axis end, and check 2 asks only beyond the ends.
   - GA8-report item 16 says "Stated, README line 378". README line 378 does not hold it (read).

8. **An unreachable driver can end check 6 on the wrong cause.** `gridpoint.py:165` (`lo, hi = below[-1], above[0]`) raises IndexError when the no-load deck gives no finite figure and every other deck is above the entry.
   - Run (P5): the FAIL line reads "ihp-sg13g2 slow at the table's grid points: list index out of range".
   - It is followed by "NO PASS: the neighbour self-check has no corner to read". The true cause, that the no-load deck gave no figure, is not named.

9. **Odd figures in authority.json, targets.json or Liberty end on FAIL, but with a wrong or vague cause.**
   - **A pass line or grid value of `10**400`** (an integer JSON holds): `FAIL run the gate stopped on OverflowError: int too large to convert to float`. The key is not named. Source: P2b, for both pass lines and `tune_within_percent`.
   - **No `pass_lines.A`:** "gate stopped on KeyError: 'A'".
   - **A Liberty entry of 0:** "float division by zero" (P6).
   - **A far case of check 2 at inf or -inf:** `case_faults` takes it (returns `[]`; P9b). check 2 then FAILs the passing stub with "the message does not give the value asked for": a false FAIL with the wrong cause. NaN is refused.

10. **The writer's claim that WA7's W5 is an equivalent break is false; the W8 claim holds.** Run P3 (100 inputs):
    - W5 (no `isfinite`) differs from the gate at 3 inputs: `10**400` for tune, the same for margin, and a sweep ending in `10**400`. The gate raises OverflowError; W5 refuses cleanly.
    - W8 is equivalent through authority.json. P4 tried every value 4–8 against every count 0–8: 0 differ. It differs only for a rules dict handed in directly (`at_least_counted` 3, 3 counted: gate PASS, W8 FAIL).

11. **The margin and floor ranges admit values that fail the kept passing run.**
    - The margin's own reason in authority.json says SG13G2's smallest difference is 24.2, which is 1.6 times the line. So any margin from about 1.62 to 3 fails SG13G2, yet 1–3 is taken.
    - `at_least_counted` 5–8 is taken. Slow counts 4 in the kept run, and P4 shows 4 counted with a floor of 5 gives FAIL.

12. **The README's list of numbers typed in the code (lines 343–349) leaves some out.** Missing are:
    - 3b's 1.0 percent;
    - 1b's 2e-5 (1e-6 is stated at line 186);
    - 1a's and 4b's 1e-9;
    - the fixed point's 1e-12 and 200 turns.

13. **Gaps in the scenarios' cases** (table below):
    - `grid_rules_from_authority` has no sweep longer than 20, no bool margin, and a coarse "just past" (3.01, 50.0).
    - `grid_entries_and_tuning`'s NaN case sets slew and delay NaN together.
    - `grid_neighbour_self_check` puts a NaN at index 1 only.
    - `printed_forms_are_the_masked_ones` does not hold the summary line's " in %.0f s".

14. **Limits not stated:** L1, L24 and L28, in the table below.

## Limits

| # | Limit | Answer |
|---|---|---|
| L1 | No real tool in the tree; every verdict is of a stub | a finding (no statement found; searched with grep only) |
| L2 | 1d lookups held to hand only at slow | stated at README.md:188 |
| L3 | pin capacitance only at slow, inverter input and NAND pins | stated at README.md:188 |
| L4 | 2 asks refusals only of H1's table | stated at README.md:332–334 |
| L5 | 3a and 3b only at slow, inverter cell_rise | stated at README.md:190–191 |
| L6 | 4b holds form; check 5 holds the value | stated at README.md:193, 195 |
| L7 | 5 at typical and fast held to the gate's reader | stated at README.md:187, 195, 355–358 |
| L8 | sky130A chain holds the mean; rise traded against fall unseen | stated at README.md:361–366 |
| L9 | SG13G2 grid part does not involve the tool's profile | stated at README.md:196, 355–358 |
| L10 | unreached entries not counted (slow 4 of 8) | stated at README.md:321–331 |
| L11 | only the 2x2 cell of cell_rise and cell_fall compared | stated at README.md:196, 335–338 |
| L12 | room is arithmetic and assumes SPICE does not move | stated at README.md:313–320 |
| L13 | gf180mcuD SPICE report only | stated at README.md:196, 282 |
| L14 | chain_delay_ps against the gate's own chain | stated at README.md:173–178, 388 |
| L15 | the five ranges set after results were seen | stated at README.md:43–46 |
| L16 | 7: T6 and LEF are reports | stated at README.md:197, 370–372 |
| L17 | confirm_pin_place reached by no scenario | stated at README.md:594–595; its weakening is a finding (finding 1) |
| L18 | independence watch: in-process code files only | stated at README.md:446, 461–463 for authority.json; the child-process part is a finding (finding 2) |
| L19 | time limits 300 s and 900 s | stated at README.md:464, 616 |
| L20 | numbers typed in the code | stated at README.md:343–349 in part; the rest is a finding (finding 12) |
| L21 | one simulator, no parasitics | stated at README.md:378–382 |
| L22 | 4c byte equality only | stated at README.md:194 |
| L23 | an entry with no finite SPICE figure is dropped | stated at README.md:63, 339–342 |
| L24 | the tool's children carry no -I -B and are not watched | a finding (finding 2) |
| L25 | sky130A grid part reported only | stated at README.md:278–281 |
| L26 | only the reference inverter (and NAND pins) | stated at README.md:375 |
| L27 | libref handles only the three kits' shapes | stated at README.md:375–377 and libref's docstring |
| L28 | chain self-check skipped with fewer than 3 corners | a finding |
| L29 | a lookup exactly at an axis end is not asked | a finding (finding 7: removed; the report's "line 378" is wrong) |

## The 8 common points

1. **Non-finite figures.**
   - Through the tool: 3 runs (NaN, inf, -inf), each 36 FAIL in 1d, 3a and 3b, and GATE A NOT PASSED.
   - Profile: a NaN delay is refused at 4a on 3 kits.
   - SPICE: NaN, inf and -inf at a counted entry FAIL (P4, 3 cases). Chain NaN, inf and -inf FAIL with NO PASS (P7, 3 cases).
   - Liberty: NaN and inf tables FAIL (P6, 2 cases). A table of 0 gives a wrong cause (finding 9).
   - Pass lines: 47 variants (P2), all refused rightly except `10**400`.
   - grid_rules: 100 inputs (P3).
   - check 2's cases: 5 (P9b); inf is taken (finding 9).
   - The real runner (P9c): `nan` and `failed` are refused by name; `9e999` passes through as inf and is filtered by gridpoint.
2. **Where verdict values live.**
   - authority.json `grid_points`: 5 values, each with reason and decider; refusal of each absence was run in P3.
   - 4 numbers typed in the code are missing from the README's list (finding 12).
3. **Pass lines read whole.** 47 variants plus 3 through main (P2, P2b). Faults: `10**400` and a missing `pass_lines.A` (finding 9).
4. **Kept runs and hashes.**
   - pass_tool: 173 of 173 lines the same after steady(); `107 passed, 0 failed … in 729 s`, against 852 s kept.
   - fail_reads_the_gate: 103 of 103 the same; `91 passed, 1 failed … in 59 s`.
   - Gate hash matches; the report's pass_lines hash does not (finding 6).
5. **Every Python child carries -I -B, and nothing is left behind.**
   - check.py starts 3 children (lines 199, 435, 770), all with `-I -B`. test_gate.py:582 also has `-I -B`.
   - ngspice and magic are not Python.
   - No `__pycache__` was found in the sent copies or the /tmp copy, and no new file appeared outside `build/` in work/a or work/b.
   - The tool's own children are not held to `-I -B` (finding 2).
6. **Can the tests fail.**
   - My own breaks: 16 written, 3 caught, 13 missed (finding 3).
   - The writer's breaks redone: 67 breaks in 11 scenarios. 63 caught, 0 missed, 4 anchor (finding 4).
   - The unbroken suite run twice: 61 of 61 held both times (177 s, 176 s), with the same names.
7. **An unexpected error ends on the gate's own FAIL line.** All 6 cases I made end on a FAIL line. 4 name the cause wrongly or vaguely (findings 8 and 9).
8. **Is the text true.** 4 untrue statements:
   - README:304;
   - README:594–595 against real files;
   - report:149 (the hash);
   - report item 16 ("line 378"), plus the W5 claim.

## The 9 WA8 points

1. **NaN at every comparison.** Sent through the tool (3 runs), SPICE (9 probe cases), Liberty (3), authority.json (P3, P9b), and the pass lines (P2). The only false outcome is the check 2 case at inf (finding 9).
2. **Ranges of the five values.** P3 tried 100 inputs across both ends, just past, and every wrong kind. Every refusal held except `10**400`, which overflows. Each reason was read; the margin and floor reasons are contradicted by the kept run (finding 11). A sweep `[0, 1e-300, 2e-300]` is taken, as the table at README:54 says.
3. **room.py.**
   - Run: exit 0. The figures match the README except slow's lower end (finding 5).
   - Its `verdict()` is a second copy of check_6_grid's rule. P10 compared the two at 13 edge points and they agree at all 13.
   - I remade one figure myself (slow 0.8782, 1.1615).
4. **W5 and W8.** W5 is not equivalent (3 inputs differ). W8 is equivalent through authority.json (45 of 45 the same). See finding 10.
5. **"Untested, by name".** I probed 9 refusals (P8, P9):
   - The NAND pin order is refused rightly.
   - A missing slow file raises FileNotFoundError out of `check_1a` (read only through `guarded`).
   - Self-check with the neighbour unreadable: FAIL when held, report when not.
   - "No corner": FAIL.
   - Arcs unreadable: report.
   - No entry counted: FAIL.
   - `grid_cell` on a one-entry axis returns duplicate points.
   - A template with other variables raises LookupError.
   - confirm_pin_place: finding 1.
6. **New and changed scenarios, case by case.** 16 breaks of my own (at least 10 required), 4 in grid_rules and 3 in gridpoint.py (at least 3 and 2 required). Findings 3 and 13.
7. **pass_tool and one failing control** run by their registry commands and compared as gates/run does: both the same (point 4 above).
8. **-I -B.** Every one of the gate's Python children carries both; the tool's children are not controlled (finding 2).
9. **Text and counts.**
   - 61 scenarios and 376 breaks confirmed (count.out). No break is aimed at a missing scenario, and no label is used twice.
   - 4 breaks are stale (finding 4).
   - The table of what each value takes (README:54 and the report's section D) matches the code for all 100 P3 inputs except the overflow.

## The functions I probed

| Function | Inputs |
|---|---|
| `within` / `apart` | nan, ±inf, 0, ±1, 1+1e-12, True, None, 10**400 |
| `pass_line_faults` | 47 variants: each line at nan, ±inf, 0, -1, True, str, None, list, 10**400, 1e±300, deleted; by-kit, report-only, rests_on forms |
| `main` / `guarded` | 10**400 as a pass line and in authority.json; no pass_lines.A |
| `grid_rules` | 100 inputs (P3), with W5 beside it |
| `check_6_grid` | NaN, ±inf at an entry; counts 3 to 5 against floors 4, 5 and 8; W8 at every value 4–8 by every count 0–8, plus a direct dict |
| `gridpoint.measure` | normal decks; no-load deck delay NaN; no-load slew NaN; all decks NaN; delay inf |
| Liberty tables through `check_6_grid` | NaN, inf, 0 |
| `check_6` chain | mean NaN, ±inf; profile delay NaN, ±inf, 0 |
| `confirm_pin_place` (now and round 7) | 9 synthetic cases and 3 real kits; 1a end to end on 3 kits |
| `case_faults` / `check_2` | far ±inf, far NaN, near inf |
| `spice.measures_of` | failed, nan, inf, 9e999, normal |
| `grid_cell` | one-entry axis; other variables |
| `room.verdict` against `check_6_grid` | 13 values of f |

## The scenarios, case by case

| Scenario | Cases it holds | The code's rule | Gap |
|---|---|---|---|
| grid_rules_from_authority | absences ×4 per key; bad values 0, 3, 9, 4.5, True, nan (count); 0, 1e-12, 0.09, 3.01, 1e9, nan, ±inf, "1" (tune); −1, 0, −0.0, 0.99, 3.01, nan, inf (margin); −1, 0, 1, 21, 6.0, True (rounds); 11 sweep cases; ends taken | int 4–8; 0.1–3.0; 1.0–3.0; int 2–20; sweep of 3–20, first 0, rising, last ≤ 20 | no length > 20, no bool margin, no −inf margin, no 10**400; just past is coarse (M1–M4 missed) |
| grid_entries_and_tuning | NaN at es[5] for slew and delay together, plus tuning and deck cases | settle drops a deck if either figure is not finite | the delay-only NaN is unseen (M5); growth and the tolerance boundary unseen (M6, M7) |
| grid_neighbour_self_check | NaN at index 1, margin cases | each pair must differ by more than margin × line | adequate (M12 caught) |
| printed_forms_are_the_masked_ones | the grid time line, the python line | steady() masks " in N s" at a line's end | the summary line is not held (M9) |
| every_python_child_is_isolated | 3 starts, textual `[sys.executable, ` | -I -B on each start | does not cover the tool's children |
| a_figure_that_is_not_a_number_fails | within and apart, 3a and 3b call sites | finite test in within and apart | 1d and check 5 call sites unseen (M10, M11) |
| worksheet_against_the_files, lookup_place | quoted lines in place | confirm_pin_place | no case of another pin, cell or NAND order (M8, M16) |
| outside_cases_are_guarded | NEAR_RATIO cases | far ≥ 1.4 or ≤ 0.6 | 1.3 is not seen (M13); inf is taken |

## What I did not check

- The full suite of 376 breaks: that run is the lead's.
- The other 6 registered controls.
- `uncovered.py`.
- Whether SPICE stays fixed when a table is scaled, which room.py assumes.
- The NaN paths with real ngspice decks: I used a stand-in simulator.
- `diagnose.py`, `loads.py` and `pex.py`.
- The missing-slow-file path through `main`.
- libref beyond `grid_cell`.

## What I ran and what I only read

- **Run on aibox through the start gate** (booking B1134, released 16:28):
  - The controls, 15:46–15:59 (-0700), load average 7.3–8.7.
  - The batch, 16:05–16:25, load average 8.5–11.4: count.py, room.py, `gates/run --hash`, probes.py (P1–P10), mybreaks.py, one.py on 11 scenarios, 6 stub runs of check.py, and the baseline twice.
  - The container's `nproc` reported 1.
- **Read only:**
  - README.md, the report's claims, authority.json and PLAN row A;
  - the diff of check.py and gridpoint.py with before;
  - the code paths of guarded's FileNotFoundError and the README line numbers.
- **Tree:** `tree/` holds no `__pycache__`, and work/b matches it file for file outside `build/` and `wa8/`.

All outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA8\work\b\build\wa8\` (probes.out, mybreaks.out, one.out, count.out, room.out, hash.out, the stub_*.out files, base1.out, base2.out) and `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA8\work\a\build\wa8\` (pass_tool.out, fail_reads_the_gate.out).
