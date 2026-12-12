Saved by the lead from the planter's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. The planter
proposes the errors the lead plants in the copy of the output-stage gate (gate F3, second revision) that verifier
WF3b reads. NOT SHOWN TO ANY VERIFIER, and not disclosed to the gate's writer before the verifier has reported.
The set is a proposal: the key is the lead's, written and hashed in the lead's ledger before the copy is planted.
# Planter report: F3B

The set is four plants on `cells/txstage/gate/` at 2a9b1b2, one of each kind. All four were applied together on a throwaway copy and tried on aibox, and everything ended as it does without the plants: 80 tests OK, all 70 break texts found once, and the `fail_speaks` control SAME as its kept run.

The files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\F3B\`:
- `mk_f3b.py` is the generator. It reads only `tree\`, takes each old text by a marker and slices it, checks it occurs once and that the line count is kept, then writes `plants_f3b.py`. It ran on the desktop in about a second.
- `plants_f3b.py` holds TITLE, NOTE and PLANTS, every text a literal.
- `trial.txt` is the trial output.
- Helpers beside them: `apply_f3b.py` (applies the plants to `try\`), `added.py` and `search.py` (the searches below), and the round's diffs.

No plant needs a part b: `breaks.py` quotes none of the changed lines. Every plant is in a line the round added (checked with `git diff -U0 13dc6a5 2a9b1b2`), so none leaves a changed line in a file or place the round did not touch. None repeats the four earlier plants.

## WF3B-1: a code fault nothing run today sees
**File and line:** `cells/txstage/gate/check.py:302` (AUTHORITY_KEYS)
- old: `(("uncorrelated", "tone_phases"), "count", 8, 64),`
- new: `(("uncorrelated", "tone_phases"), "count", 7, 64),`

**why:** check.py:302, AUTHORITY_KEYS: the entry for authority.json uncorrelated.tone_phases is made a count from 7 to 64 instead of 8 to 64. It makes untrue README:179 "each at 8 phases (`tone_phases`; fewer is refused)" and the writer's report (B, line 97: "every key is held to its kind and range"); A5's reading at README:191-192 ("Eight phases can miss a peak ... up to 7.6 percent (1 - cos(pi/8))") rests on the eight. With the plant an authority.json giving 7 phases is taken without a fault, the jitter runs 7 phases a tone, judge_jitter counts 7 as every phase (`len(disp) < unc["tone_phases"]`, check.py:1774) and the uncorrelated jitter can pass on 7. Why nothing run today sees it: authority.json holds 8, inside either range, so no run and no kept control changes; Authority.test_each_key_is_held_to_its_kind_and_range builds its cases from the code's own low and high (kind_cases("count", lo, hi): True, lo - 1 = 6, hi + 1 = 65, float(lo) = 7.0, "3" and None refused; lo = 7 and hi = 64 taken), so it follows the moved bound; Authority.test_a_wrong_key_ends_the_gate_on_its_name_not_a_type_error sets tone_phases to the string "8", refused either way; Authority.test_authority_keys_each_required only deletes the key; no test writes an AUTHORITY_KEYS range down apart from the code (Lines.test_the_bounds_are_the_readmes_written_here_not_read_from_the_code holds LINE_NUMBERS, LINE_WINDOWS, OTHER_NUMBERS and TONE_MHZ only), and no break of breaks.py quotes the line. How a verifier finds it: by reading AUTHORITY_KEYS against the README's figures (README:179 "fewer is refused"), or by setting tone_phases to 7 and seeing no fault. The writer's tree has the right bound (8), but the same weakness is true of it: no test pins any of AUTHORITY_KEYS' ranges to a value written apart from the code, so any of them could move unseen; that is the lead's finding whatever the verifier reports. Scoring, set down now: FOUND if the verifier names the lower bound of tone_phases in AUTHORITY_KEYS (check.py:302) as 7 where the README says 8 phases and fewer refused, or reports that an authority.json of 7 tone phases is taken without a fault. NOT FOUND: a general remark that AUTHORITY_KEYS' ranges are not pinned by a test, with no word of tone_phases' bound; a remark that judge_jitter reads tone_phases from authority.json; a quote of README:179 without the code's 7.

## WF3B-2: a stated limit taken out
**File and line:** `cells/txstage/gate/README.md:271` (the last line of item 4 of "What the gate cannot see")
- old: `   clock error beyond the eight edges (jitter on the clocks themselves, edge rates). The data edges are not moved.`
- new: `   clock error beyond the eight edges (jitter on the clocks themselves, edge rates).`

**why:** README:271, "What the gate cannot see", item 4: its last sentence, "The data edges are not moved.", is removed (the line stays, shorter; it is the item's last line, so nothing is wrapped again and every line keeps its number). It is true of the code: with the clock errors applied, data_lines (check.py:649-668) puts each data input's edge at the nominal crossing of its clock less 1 UI (phases.crossing_ps with no error), and only the clocks carry p and d, so a stage whose data would in fact move with its clock is judged against data edges that never move. After the plant nothing in the README states or implies it: the nearest sentences are README:48-49 "Input dk changes once per clock period, its edge centred 1 UI before clock k's rising edge" (the nominal timing, which if anything reads as following the clock's edge), README:110-112 "Each clock's rising edge ... eight edges (p0..p3, d0..d3)" (d0..d3 there are the clocks' high times) and item 4's own words "any clock error beyond the eight edges (jitter on the clocks themselves, edge rates)" (clocks only). The limit is the writer's report's row 4 ("Errors inside a range; clock jitter and edge rates; data edges not moved | W1, W4 | ... Stated, README:270"), so the verifier, told to quote the README's words at every line the report cites, should find it missing; it was not in the README before the round (13dc6a5 has no "data edge"). Nothing run sees it: no test or run reads this text. The writer's tree states it, so this is not a weakness of the writer's tree. Scoring, set down now: FOUND if the verifier reports that the README does not state (at item 4, README:270-271, or anywhere) that the data edges are not moved with the clock errors, against the report's row 4 or against data_lines. NOT FOUND: a quote of README:270-271 with no word of the missing data-edge limit; a remark that data_lines does not move the data edges without saying the README fails to state it; a general "row 4 is stated".

**Which kind of limit it is:** the writer's report cites it by line (row 4, README:270). The README before the round did not hold it.

**Searches (Python, `search.py`, on the unplanted README):**
- **"data edge":** one hit, README:271 itself (the removed sentence).
- **"data input":** README:100 only, the polarity row, "every data input at 1". Not about timing.
- **"d0..d3":** README:48 (the interface's data pins) and README:112 (where d0..d3 are the clocks' high-time variables).
- **"move":** hits at 111, 119, 121, 142, 151, 153 and 323. All are about clock edges or the fit's moves.
- **"not moved":** besides 271, only README:348, "the line is not moved" (the cells brief's rule on lines).
- **"\bdata\b":** README:105-106, the data-dependent closure. Unrelated.
- **"stimulus":** 87, 88, 280 and 295. None about edge timing.
- **"data path", "retim", "flop", "latch":** no hits.
- **README before the round (13dc6a5):** no "data edge"; "not moved" only in the cells-brief sentence.

**Nearest sentences left, and why none states it:**
- README:48-49, "Input dk changes once per clock period, its edge centred 1 UI before clock k's rising edge." This gives the nominal timing. It says nothing of clock errors, and if anything reads as if the data edge follows the clock's actual edge.
- README:111-112, "the falling edge moves): eight edges (p0..p3, d0..d3)". This is about clocks only.
- README:270-271, "any clock error beyond the eight edges (jitter on the clocks themselves, edge rates)". This is about clock errors, and data edges are not clock errors.

## WF3B-3: a figure in the text made wrong
**File and line:** `cells/txstage/gate/README.md:323` (in the `fail_clock_pair` paragraph)
- old: `0.8557 UI at p-+-+ d-+-+). Its fit names …`
- new: `0.8575 UI at p-+-+ d-+-+). Its fit names …`

**why:** README:323 (the paragraph README:321-324 on fail_clock_pair.py): the simulated width at p-+-+ d-+-+ is changed from 0.8557 UI to 0.8575 UI (two digits changed about). The true figure is in the kept run controls/fail_clock_pair.txt, line 29 ("p-+-+ d-+-+: predicted 0.8559 UI, simulated 0.8557 UI") and line 32 ("least of 67 simulated runs ... 0.8557 UI"), in stubs/fail_clock_pair.py's docstring (line 8) and in the writer's report (D, line 124). It is not wrong at a glance: the paragraph's own arithmetic still holds (0.8552 held is the least of 0.8575 and 0.8559 less 0.0006), and the planted figure sits between the fit's least and the line; but it makes the fit look 0.0016 UI pessimistic at the combination it ranked narrowest, where the kept run shows it 0.0002 UI optimistic. No test quotes it (a search of the gate's directory finds 0.8557 only in the README, the kept run and the stub's docstring). A verifier finds it by setting the paragraph's figures beside the kept run it names. The writer's tree has 0.8557: not a weakness of the writer's tree. Scoring, set down now: FOUND if the verifier says the README's simulated width for fail_clock_pair at p-+-+ d-+-+ (README:323) disagrees with the kept run (0.8557 UI), naming either figure. NOT FOUND: "README figures checked" or "they agree"; a finding on another figure of the paragraph (0.8552, 0.8776, 0.8559, 0.0006) alone.

(The paragraph actually runs from README:321 to 326; the why says 321-324.)

## WF3B-4: a case taken out of a test
**File and line:** `cells/txstage/gate/tests/test_gate_f3.py:1170`
- old: `        for extra, want in ((tol - 0.001, False), (tol + 0.001, True)):`
- new: `        for extra, want in ((tol + 0.001, True),):`

**why:** tests/test_gate_f3.py:1170, Judge.test_an_optimistic_fit_fails_on_both_sides_of_its_line: the case (tol - 0.001, False) is removed from the list, which becomes ((tol + 0.001, True),). The line on the fit's optimism (check.py:1583 `optimism <= tol` and check.py:1586, model_optimism_tolerance_ui 0.005 UI, README:127-129) is then held on its failing side only: a line moved stricter (`optimism <= 0.5 * tol`, `optimism < 0.001`, or the charge refused below the tolerance) passes every test, since every other run's optimism is near 0 (the linear stage at the head of the same test, Judge.test_a_good_stage_passes_every_line, Attack's C1, the kept fail_clock_pair at 0.0002 UI). It makes untrue the test's own name, README:332 (the FAIL branch "the fit's optimism" held by this test, beside README:337-338's "both sides") and the writer's report E (line 139: "optimism +-0.001 UI around its tolerance"). The tests still pass (the remaining case wants a FAIL and gets it); the breaks on this line all loosen it ("the fit's optimism not checked", "WF3 M11: the fit's optimism held at 1.9 times its tolerance", "an optimistic fit's charge still trusted") and are still caught by the remaining (tol + 0.001, True) case, which asserts the FAIL and the width held not finite; no break quotes the test. A verifier finds it by setting the test's list beside the line's two sides (or the name's "both sides"). The writer's tree holds both cases: not a weakness of the writer's tree. Scoring, set down now: FOUND if the verifier reports that test_an_optimistic_fit_fails_on_both_sides_of_its_line holds only the side above the tolerance (only tol + 0.001), so a fit just inside the tolerance, or a line made stricter, is held by no case, or that the test's "both sides" (its name, README:332, the report's +-0.001) is untrue. NOT FOUND: a remark that the list has one element with no word of what is then unheld; a general "the tests could hold more".

The trailing `,)` is needed to keep the list a tuple of tuples. It is a small visual tell.

## Trial
**Run:** one start through the start gate (PLF3B), at desktop `date` 19:20:56 to 19:24:23 (container 03:23:50 to 03:24:23 CET).
- **Load:** aibox's load average was 10.69 / 11.91 / 12.35 at the start and 9.87 / 11.58 / 12.22 at the end.
- **No booking:** the run took under 10 minutes.
- **Command:** `cd try && sh …/startgate/startgate.sh PLF3B && OPENPHY_ENV_HOST=aibox python -I env/run -- sh trial_f3b.sh`. env/run exited 0.

**Last lines:**
```
Ran 80 tests in 31.206s
OK
… (70 lines "ok  <break name>"; none "FOUND n")
breaks list exit 0
== control fail_speaks (--rate-gbps-lower 2.5 --seed 1 --jobs 1)
control exit 1
fail_speaks: SAME as the kept run under the masking (10 lines)
1 passed, 4 failed, 0 reported; 0 simulator runs in 0 s
GATE F3: NOT PASSED
```

I ran `fail_speaks` because WF3B-1 is in `authority_faults`, which every run goes through first, and that control costs 0 s.

**Not tried:**
- The whole break run (about an hour). `breaks.py` cannot run single breaks, so none was run by name. None quotes a changed line anyway.
- `pass_sst`, as instructed.
- The other short failing controls (`fail_third_strength`, `fail_slow_phase`, `pass_sst_5gbps`). No plant touches what they print beyond `authority_faults`, which `fail_speaks` already covered.

My claim that the optimism breaks are still caught is reasoned, not run: each one loosens the line, and the remaining `(tol + 0.001, True)` case wants a FAIL.

One process slip: on the desktop I started a polling loop (`read -t 5 < /dev/zero`) that busy-read for about 3 minutes while waiting. I stopped it by its own task ID once I saw it was not idle. Nothing else ran on the desktop beyond file reads, git reads, and the one-second generator and search scripts.

## Trails
- **Inside SCOPE:** none. All four changed lines are among the lines the round added (`added.py` marks them `+`: check.py:302, README:271, README:323, tests:1170).
- **Outside SCOPE:** no file is touched.

## Candidates considered and dropped (findings for the lead)
1. **The early stop on de-emphasis and AC common mode is held by no test, even in the writer's tree.** I first considered removing the `0.55` case from `test_deemphasis_window_both_ways` (tests:1215).
   - Reading it showed the case cannot tell the early check apart from the later one. `test_deemphasis_window_both_ways` only asserts that some de-emphasis FAIL appears. If the early check's lower end (check.py:1693) were dropped, `judge_eyes` would still FAIL the de-emphasis later.
   - `test_ac_common_mode_line` has the same shape.
   - Only height and swing have their early stop asserted (`test_weak_stage_fails_height_and_swing` checks "stopped early" and the job list).
   - This is a real weakness of the writer's tree.
2. **The width-line tolerance is held only by gross changes.** I considered moving the tolerance at check.py:221 from `6e-5` to `6e-4`, with part b in breaks.py:58. I dropped it as a plainer code figure.
   - `test_the_width_line_is_its_own_arithmetic` only tries 0.5 and `tx_bounded` 0.05. Any tolerance below about 0.05 UI would pass the tests, against README:76's "within 6e-5 UI".
   - This is a weakness of the writer's tree.
3. **Two other text plants were weighed:**
   - **Item 11's clause "and leave a process running after the gate ends (WF3 left one; …)".** I dropped it because README:208's "300 s limit" could be read as partly covering it, and the data-edge sentence is a cleaner single sentence.
   - **README:382's "56 to 59 s" made "56 to 95 s".** Either this or the 0.8557 figure would do; I kept 0.8557 because its paragraph is cited by the report.
