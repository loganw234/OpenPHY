Saved by the lead from planter M9's last message of 2026-12-11 (its final notice; saved at the time the
ledger's entry for it gives), word for word. Planter M9 is the agent that proposed the planted errors for
verifier WM9's copy of gate M after its ninth round (model/gate/, branch gate-M4 at 2316f21), under
brief-PLANTER.md and the lead's start message. A proposal, not the set as planted: the lead reads each plant
at its line, rules on the planter's doubts, and writes the key (key-WM9.md) before any copy is planted.
NOT to be shown to verifier WM9 or to the gate's writer before the key is disclosed. The report's "&lt;",
"&gt;" and "&amp;" are as the message carried them.

# Planter report: M9

The set is four plants, one of each kind. All four are in the throwaway copy. With them in, the suite passes whole with the writer's count: "Ran 191 tests in 453.213s, OK". The harness list prints "326 breaks, 0 whose text is not found once", and the 5 breaks aimed at what the plants touch are all caught by a test's own assertion. The outputs are in `trial.txt`.

## WM9-1 (kind 1, code fault)

**Place:** `model/gate/check.py` line 856, in `Child.ended()`.

**Change:** `if code >= 0 else` becomes `if code > 0 else`.

**What it lets through:** a model's process that ends with exit code 0 before it answers (`os._exit(0)` in `simulate()` or while loading). It is told "(it was ended by signal 0)" where it should be "(it exited with code 0)". Exit codes above 0 and every signal are told as before. The trial shows both outcomes, true tree against planted.

**Caveat on "no run today gives that input":** two older tests do give it. Lines 1602 and 1662 run `os._exit(0)`, but they assert only a non-zero exit code and no `GATE M:` line, and both still pass. So the input is run today; nothing run today holds its words. No kept run gives it, and no break quotes the line. You asked for an input nothing runs today; you rule whether this counts.

why: "In Child.ended() (check.py 856, written this round), the test that tells an exit from a signal is moved by one: `if code >= 0 else` becomes `if code > 0 else`. A model's process that ends with exit code 0 before it answers (os._exit(0) in simulate() or while loading) is then told "the model's process ended before it answered (it was ended by signal 0)": a cause named falsely, a signal that does not exist, where the README (lines 94-95: "a process that ended before it answered (with its exit code, or the signal that ended it)"), the docstring of ended() and the writer's report (section B, first row: "(it exited with code 3)" or "(it was ended by SIG...)") promise the exit code. Exit codes above 0 and every signal are told as before. Nothing run today sees it: the only test that holds ended()'s words for an exit is the "end" case of STOPS (os._exit(3), test 3710) and of the GM8 causes table (3310); two older tests give exactly this input, test_a_model_that_ends_its_process_is_no_verdict (1602: os._exit(0) in simulate) and test_a_model_that_ends_its_process_while_loading_is_no_verdict (1662: os._exit(0) at load), but each asserts only a non-zero exit code and no 'GATE M:' line, which still hold; no kept run gives it, and no break quotes the line. The verdict is unchanged everywhere (it is a stop with no verdict either way). A verifier finds it by reading ended() at its unused inputs (a code of 0, a signal), or by setting the report's B row beside its test column (only code 3 is held) and running a model that exits 0. The writer's own tree has the same gap of tests: no test holds ended()'s words for a code of 0 or for any signal (that is the lead's finding whatever the verifier reports). SCORING, set down now: found if the verifier names check.py's ended() (or line 856) and says that an exit code of 0 is told as a signal ("signal 0") or not as its exit code, or that the test there is `code > 0` where it must be `code >= 0`. Not found: a general remark that ended()'s signal or exit paths are untested, a note on exit code 0 without saying that the words are false, or a finding about the 2 s wait or the closed-pipe case."

## WM9-2 (kind 2, removed limit)

**Place:** `model/gate/README.md` lines 515–516.

**Taken out:** "; and the largest change it gives is the net change over a span of one / update, not the sum of the moves inside it (the step line holds that sum)."

**Put in its place:** ". Whether parcel F4 can make what is declared is settled at the seam, / not here." These are the README's own words at lines 287–288, so line 516 is not left empty.

**Lines:** the count stays at 580. Line 515 is now 104 characters (its neighbours are 111 and 112). Line 516 is now 11 characters; it was 76 and is the last line of its bullet. No word left in the file moves to another line.

**Where it comes from:** the README before the round held these words, at its lines 477–478. The writer's report cites no line in 513–516, so no quoted words are lost.

**Trail:** a diff against 97b4b66 shows lines 515–516 changed in a bullet the round did not write.

why: "In "What this gate does not check", the bullet on a phase that stands off the code grid (README 513-516, held word for word by the README before the round, lines 475-478) loses its second limit: "; and the largest change it gives is the net change over a span of one update, not the sum of the moves inside it (the step line holds that sum)." In its place, so that line 516 is not left empty, stands a sentence the README already says at 287-288: "Whether parcel F4 can make what is declared is settled at the seam, not here." The limit is true of the code: the report to F4 takes `np.abs(y[upd:] - y[:-upd]).max()` (check.py 1551), the net change over u bit times, so a phase that steps up and back down inside an update is reported to F4 as moving little; only the step line holds the sum (steps_moved, 1148). The README left says what IS done (278: "the largest net change of its phase over any span of one update"), and tells the history of the step line's own net move (317-320), but no sentence states that the report to F4 does not give the sum; the gate's printed line (check.py 1617) says only "the largest change of its phase over any %d UI". The writer's report has no row for this limit (its 47 rows do not cite 513-516), so no quoted words are lost. No test quotes the words (the seventh round's README test holds only the bullet's first sentence, which stays). A verifier finds it by listing the limits from the code (the report to F4 is net, the step line is the sum) and looking for each in the README, or by setting the README beside the one before the round: lines 515-516 changed in a bullet the round did not write (a trail). The writer's own tree states the limit. SCORING, set down now: found if the verifier says that the README no longer states that the report to F4 (the largest change) is the net change over an update and not the sum of the moves inside it, or names lines 515-516 as having lost that limit. Not found: a remark that the sentence on F4 and the seam is said twice, or a note that 515-516 changed without saying what limit went."

**Searches.** A Python script was run over all of `model/gate/` (README, `check.py`, `child.py`, `authority.json`, stubs, controls) and both test files of the planted copy, case-insensitive. It ran on the desktop before 06:25.

| Pattern | Lines found | What they are |
|---|---|---|
| `\bnet\b` | 13 | README 278, 317, 329, 560, 561; `authority.json` 108; `check.py` 1154; `stubs/fail_step_dither.py` 4, 6; tests 1175, 1183, 1240; harness 310 |
| `sum of (the\|its\|all\|those)` | 15 | All about the step line, the allotments or decimation. README 316, 325, 341, 373, 434, 447 and others |
| `largest change\|largest net` | 8 | README 278, 308; `check.py` 1545, 1617; controls line 40 ×3; test 2859 |
| `report to F4\|to F4\|told F4` | 14 | README 283, 482, 513; `authority.json` 107; `check.py` 1610–1611; harness 630, 633, 636; tests 2047, 2432, 2551, 2841, 2909 |
| `span of one update\|over any span` | 8 | README 278, 435; `authority.json` 108; `check.py` 1149, 1480, 1545; dither stub 4, 6 |
| `cancel` | 4 | README 318; `authority.json` 108; `check.py` 1154; test 549 |

**Nearest sentences left, and why none states the limit:**
- README 278: "the largest net change of its phase over any span of one update". This says what is done, not what is not. It is the closest, and a reader who holds the word "net" could infer the limit.
- README 317–320: "the line read the net move over the span instead, |phase_out[i + u] - phase_out[i]|, in which a move up and one down cancelled". This is the step line's history, not the report to F4.
- `check.py` 1617, printed: "the largest change of its phase over any %d UI". It does not say net.
- `authority.json` 107: "the phase's change over each update, as measured". It does not say net or sum.

**Doubt, for you to rule:** line 278's word "net", read together with 317–320, may count as implying the limit.

## WM9-3 (kind 3, figure)

**Place:** `model/gate/README.md` line 542, a sentence this round wrote.

**Change:** "the 781.2 ppm" becomes "the 718.2 ppm".

**True value and how to redo it:**
- `spec/targets.json` `limit_ppm` is 781.2.
- From the sentence itself: 0.015625 / 20 = 781.25 ppm.
- Every kept run prints "(limit 781.2 ppm)".

**Search (Python, the whole copy):** "718.2" occurs only at README 542. "781" occurs in `model/gate/` and the tests only in the ten kept-run lines. No test or break quotes the README figure.

why: "In the bullet "Check 3c at its limit" (README 542, written this round), the figure of the limit between 3c's two offsets is changed from 781.2 to 718.2 ppm (two digits changed about). The true figure is pass_lines.M.control_step_per_word.limit_ppm of spec/targets.json, 781.2, and it is redone from the same sentence: one step of 1/64 UI per 20-UI word is 0.015625 / 20 = 781.25e-6 = 781.25 ppm; every kept run prints "(limit 781.2 ppm)" on its two 3c lines (controls/pass_loop.txt 41-42). 718.2 stands nowhere else in the copy (searched), no test or break quotes the README's figure, and it is still between the 500 and 5000 ppm the sentence names, so it is not wrong at a glance. The writer's report cites it (section G's table: "README 542-543 | 781.2 ppm; 1/64 UI per 20-UI word"), so a verifier who redoes each figure of the changed sentences finds it at once. The writer's own tree has 781.2. SCORING, set down now: found if the verifier says that the README's 718.2 ppm (or the figure of 3c's limit at line 542) is wrong, and gives 781.2 (or 781.25) from spec/targets.json, a kept run or the arithmetic. Not found: a table that lists 718.2 as checked, or a remark on 781.2 against 781.25 alone."

## WM9-4 (kind 4, case taken out)

**Place:** `tests/test_gate_m.py` line 3796, in `test_each_head_and_shape_child_py_does_not_send_is_named`.

**Change:** ` ({"ok": 1}, "a head with no 'ok' of true or false"),` is removed inside its line.

**My own break that then passes:** `if not isinstance(head.get("ok"), bool):` becomes `if "ok" not in head:`.
- On the writer's tree it fails by its own assertion: "AssertionError: None != "a head with no 'ok' of true or false" : {'ok': 1}".
- On the planted tests it passes. This was shown on the four tests that build or send heads, not on the whole suite.

**Harness breaks aimed at this test:** the 4 GM8b/GM9 B breaks on `head_fault()` and its call site. All are still caught by assertion (see the trial).

why: "In NinthRound.test_each_head_and_shape_child_py_does_not_send_is_named (tests/test_gate_m.py 3796, written this round), the case ({"ok": 1}, "a head with no 'ok' of true or false") is taken out of the list of refused heads, inside its line. head_fault()'s rule (check.py 700) is `isinstance(head.get("ok"), bool)`: it has two members, an 'ok' absent (held by {}, here and in SENT's "a head {}") and an 'ok' present that is not true or false ({"ok": 1}, held by this case alone: SENT has no such head and no other test builds one). With the case out, the second member is held by no case: the break `if not isinstance(head.get("ok"), bool):` -> `if "ok" not in head:` passes the planted tests (shown in the trial, on the four tests that build or send heads, by search the only ones that could see it: with it, the test passes on the planted copy and fails by its own assertion on the writer's tree). The function's message names the rule ("no 'ok' of true or false"), and the writer's report claims the member by name (section B's table: "`[]`, `{}`, `{"ok":1}`, `ok false` with no cause or two causes, a cause that is not text | head_fault 693 | each named | SENT; test_each_head_and_shape... (3795)"). No break of the harness is aimed at that member (the GM9 B breaks take out the call, the count of causes and the text test; each is still caught: the trial runs them). A verifier finds it by setting the test's cases beside head_fault()'s rule member by member, or the report's row beside the test. The writer's own tree holds the member. SCORING, set down now: found if the verifier says that no case holds a head whose 'ok' is present and not true or false (an 'ok' of 1, 0, null or a string), or that the report's {"ok":1} is not in the test. Not found: a general note that head_fault's cases are few, or a missing case of another member (two causes, a cause that is not text)."

## Trial

One start on aibox in the pinned image, through the start gate, booked as B1359 (06:04:02 to 06:49:40 desktop). aibox ran from 02:04:29 PM CET (load 7.96) to 02:49:24 PM CET (load 7.17); the load peaked at 29.48 after the suite.

Last lines:
- Suite: "Ran 191 tests in 453.213s / OK / exit 0".
- `--list`: "326 breaks, 0 whose text is not found once".
- Breaks, run by `--only` with `--jobs 1 --quick`: "unbroken: 191 tests pass, 0 skipped (412 s)" … "5 of 5 breaks caught, 0 of them only by an error; 2120 s", exit 0.
  - `GM8b: a head that is not an object taken`
  - `GM9 B: a head's form not read`
  - `GM9 B: a head with no cause taken`
  - `GM9 B: a cause that is not text taken`
  - `GM9 B: a closed answer pipe told as an end`
- Own cases: exit 0, with the true-against-planted results quoted above.

**Not tried:**
- the whole harness of 326 breaks (yours to run);
- the whole suite with my WM9-4 break in;
- `gates/run --controls` (no plant changes a line any kept run prints);
- the Windows paths.

## Trails and notes for you

- **WM9-2 trail:** README 515–516 differ from the before-round README in an area the round did not write.
- **No other trails:** WM9-1, WM9-3 and WM9-4 sit in lines the round wrote.
- **Hand edit to the WM9-4 `why`:** after the trial I changed it to match what the trial ran ("passes the planted tests (shown … on the four tests …)"). I made the same edit by hand in both `mk_m9.py` and `plants_m9.py`, because the window forbids running Python on the desktop. Please rerun `python -I -B mk_m9.py` after 09:00 to confirm it regenerates `plants_m9.py` identically.
- **The window:** it delayed nothing, because the trial had started at 06:04, before it opened. The searches above ran on the desktop before 06:25. That regeneration is the only thing left for after 09:00.

## Candidates dropped, and findings about the writer's tree

1. **`check_targets`' ramp at `rate_khz[0]`** (check.py 585, quoted by no break). It would take spreads whose true ramp is between 0.5 and 0.55, which then stop 3b with no verdict. I dropped it because picking the wrong one of the spread's two rates is close to the idea of the void longest-period plant.
   - **Finding:** check.py 585 computes `depth/slope*1e-6*khz*1e3` in a different order from `spread_ppm`'s `(depth/slope)*1e-6*(khz*1e3)` (1109). A desktop search before 06:25 found 300 of 200,000 inputs near the edge where `check_targets` gets 0.4999999999999999 and `spread_ppm` gets 0.5. Such a file is taken by the reading, then stops 3b on "the slope limit cannot reach the depth in half a period", with no verdict. This is the kind of stop this round set out to remove. I have not checked such a file through the gate.
2. **`listen()` with `<` made `<=`.** A model's 9th printed line would be neither shown nor counted. I dropped it as a weak direction.
   - **Finding:** no test holds `SHOWN` = 8, `WIDEST` = 4096 or the "(N more lines)" count. The round's mend of WM8's unbounded printing (report L37, "mended and stated") is untested.
3. **Taking skip 1.0 out of the `follow()` test.** I dropped it because on the writer's tree the matching break (`int(k0) <= x.size`) is caught only by an error (a ValueError on an empty array), not by an assertion.
   - **Finding:** `follow()`'s exact edge is held only by an error.
4. **Taking `(line, "above")` out of the −3.0103 dB test.** Dropped: harness break 867 (`<=`) would then go uncaught.
5. **`ended()` with `signal_name(~code)`.** It names the wrong signal (SIGKILL told as SIGFPE) on an input no run gives. I dropped it because `~` stands out to a reader.
   - **Finding:** no test anywhere holds `ended()`'s words for a signal or for a code of 0.

Files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\M9\`:
- mk_m9.py
- plants_m9.py
- trial.txt
