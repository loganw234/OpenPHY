Saved by the lead from VSB's message of 2026-12-10 (saved at 05:58 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. VSB is the verifier (Opus) of the transmit
budget's rebuild, on a copy of seam-4 at a202cda with four planted errors in five replacements (key-VSB.md, hashed
before the copy was made).

# VSB report: the transmit budget's rebuild

All runs were on the desktop between 05:45 and 05:57 on 2026-12-10, one process at a time, each under a minute, with `OPENPHY_NO_DOCKER=1`. Nothing ran on aibox, nothing used Docker, and I did not run `gates/run` without `--hash`, the harness `run`, or the whole of `tests/`. I did not change `tree\` (a `diff -rq` against my copy shows only my deliberate correction in the copy). My scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\VSB\work\`: `mypad.py`, `compare_pad.py`, `hand.py`, `brk.py`, `probe.py`, `diff_targets.py` and `extra.py`. The breaks were made in `...\work\brk_tree\`.

## Findings, most serious first

**1. The smallest-pulse check is loosened, and the tree fails its own test.**
- Where: `spec/budget.py:431` reads `if ours < v - PULSE_TOLERANCE_UI - rnd:`. `ours` has already had `rnd` taken off (line 430), so the random part is counted twice. The check lets the smallest pulse fall short of 0.9 by up to rnd = 0.0125 UI.
- What I ran (`probe.py budget`, which calls `protocol_checks` directly):
  - tx_bounded at 5 Gb/s = 0.0875 + 2e-9, 0.0875 + 2e-6 and 0.100 are all not refused. At 0.100 it records `met: True` with `room -0.0125`.
  - The first refusal comes at 0.100000002.
- What should happen: 0.100 must be refused. That is the "old check" SB2 says the correction now refuses.
- Tests: `python -I -B -m unittest discover ... test_budget.py` gives 49 tests, 1 failure: `test_the_smallest_pulse_check_counts_the_pulses_random_part_on_both_sides`, "SystemExit not raised". The three modules SB2 names give `Ran 118 tests`, `FAILED (failures=1, skipped=1)`. SB2 reports `OK (skipped=1)`.
- With line 431 corrected in my copy, all 49 pass. So this line is the whole of the failure.

**2. Because of finding 1, the budget cannot see a protocol limit go missing.**
- `check_protocol_table` (`_rate_of`, `float(key)`) accepts a rate key of `"5.0"`. But `bounded_by_rate` (line 381) looks the entry up as `"%g" % g`, which is `"5"`, so an entry keyed `"5.0"` is silently skipped when tx_bounded is worked out.
- What I ran: the real table with its 5 Gb/s entry re-keyed `"5.0"` builds without a refusal and gives tx_bounded 0.1 at 5 Gb/s, set by "the plan's 0.100", with a stage of 0.03.
- So the smallest-pulse limit is ignored, and only the loosened check stands between that and a 0.030 stage. With line 431 correct, `protocol_checks` would refuse it (0.8875 < 0.9).
- The same key mismatch hides a double entry: a not-binding record `{"PCI Express": {"5.0": ...}}` is not refused as "also entered as binding" (line 364 compares the strings).

**3. The pad model's closure check is loosened from "or" to "and".**
- Where: `spec/pad.py:207` refuses only if S1 **and** S2 both miss the closed form. The module's head (line 35) says "a refusal if they differ".
- What I ran (`probe.py pad`), with one jump 1% wrong at 5 Gb/s, 6 dB, 1.016 pF:
  - only S1 wrong: no refusal, width 0.955437;
  - only S2 wrong: no refusal, width 0.955437;
  - both wrong: refused;
  - the true width is 0.955269. An error that touches only one of the two is passed, with a wrong figure.
- No test notices. `test_a_recursion_that_does_not_close_is_refused` scales both jumps together, and the tree passes all pad tests with "and".
- My break B6 (the S1 tolerance loosened from 1e-9 to 1e-3) also survived.

**4. A publisher count the research does not give.**
- Where: `spec/budget.py:209-210`, the `level_note`: "-6 dB is selected when that bit is 0 (two publishers, PLX and IDT)".
- What the research says: RT2's table gives "1 publisher, PLX, on the bit meaning and default". VRT2 (findings 6 and 3) attributes the bit rule to PLX's Err_2 alone. IDT note 11 is about which controller sets the level, not about the bit's value.
- `tests/test_budget.py:412` asserts the wrong wording, so the test enshrines the error.

**5. The 5 Gb/s line was taken as worked out; the kept harness runs are not of this tree.**
- `mutate.py list` on the tree shows two of the budget's hand breaks as "NOT APPLIED ... the text occurs 0 times". They are "the smallest pulse is allowed the float's tolerance" and "...no more than the tolerance", both because of line 431.
- The unbroken tree also fails `test_budget`. So `mutate.py run --file spec/budget.py` on this tree would stop at "NOT CLEAN" (exit 4).
- `removal-run-sb2-budget.txt` (58 of 58, CLEAN with 105 tests) therefore records a different `budget.py` line 431. Its 24 raise line numbers do match this tree.
- `removal-run-sb2-pad.txt` (21 of 21) does match pad.py's raise lines, but no break in it covers the and/or at line 207.
- What "caught" means (`verdict`, mutate.py:438): any FAIL or ERROR line in a fail-fast run of test_p0a and then test_budget. Seven budget breaks are "caught" only as an ERROR in test_p0a's `test_a_budget_that_does_not_close_stops_the_script`, because `build()` raises. Three pad breaks are caught only as an ERROR in `CheckCommand`. That is a failure, but not a test that names the break.

**6. At 2.5 Gb/s the eye limit is passed on a reading nobody made, and its report mixes in cases that are not PCI Express cases.**
- The 2.5 eye check is marked `met` (0.7593, room +0.0093), with the pad's shift left out. The entry itself says whether the shift is left out at 2.5 "has not been read", and RT2 and VRT2 found nothing either way.
- Decision 5 asks that a limit the budget cannot check be reported, not passed.
- `with_pad_loss_report` at 2.5 gives 0.7369 to 0.7506. Those include the 6 dB cases, which `deemphasis_tolerance_note` says are not PCI Express cases at 2.5. For the -3.5 dB cases alone it is 0.7457 to 0.7506, and the top-capacitance case is under 0.75.

**7. The same file gives one figure two standings, and its old text contradicts the new.**
- LF jitter: `READ.pcie_5g_low_frequency_jitter_ps_rms` is still "read once", and F3's `transmit_clock_note` still says "read once, FINDINGS 2.4". The new protocol entry gives the same 3.0 ps as confirmed, with three publishers per VRT.
- The same note says "The allotment is inside it", while the check beside it says how much lies in the band "is not known". Since RMS over a sub-band cannot exceed the full-band 2.0 ps, the limit could in fact be checked. Its "report, not passed" is over-cautious and contradicts the note.
- `READ.deemphasis_db.pcie_5g0 = [6.0]` ("except the 6 dB at 5 GT/s, which was read once") contradicts the new level_note: both levels at 5.0 GT/s, five publishers. Both texts predate the rebuild, but the rebuild left them standing.

**8. Lesser points.**
- The tolerance check (line 510) does not refuse a `levels_db` with a level missing. I removed "6.0" and it built.
- In `test_each_of_the_three_limits_can_be_the_binding_one`, the stage is held only to `places=1` (±0.05).
- The own-link report adds the rounded `bounded_total_ui` (0.2356 against 0.235625). No digit shown changes.
- The SB (first) report's gate hashes for M (7bd6546c) and D (cee4ae4d) are not this tree's: `gates/run --hash` gives f0a186d0 and 5650a9a4, which match parcels.json. A and X match.

## The eight points

**1. The pad model by my own method.**
- My solver is a Fourier-series sum (`mypad.py`). The source's coefficients are exact (steps over j·ω), multiplied by H(s) = 2R/((sL+R)(1+sRC)+R), which I derived from the node equations. It runs up to about 2.4 THz, the output goes onto a 0.4 ps grid by inverse FFT, and each sign change is located by cubic Hermite interpolation with the derivative series.
- I compared it with `pad.py` in 24 cases:
  - **The eight target cases:** pad.py minus mine is at most 2.9e-9 UI.
  - **At 0 dB, six cases:** at most 1.4e-9. The losses are 0 at 2.5 Gb/s and 6e-7, 9.8e-6 and 9.55e-5 at 5 Gb/s, so "at most 0.0001" is right.
  - **Ten shifted cases** (one boundary ±0.02, 0.025 or 0.03, and alternating ±0.01): at most 3.1e-9. A shift adds exactly its size.
  - **My method's own error:** about 1e-8 (K against K/2; K/4 moves by up to 5e-7). The two agree within it.
- Near critical damping (2.3313708500 to 2.35 pF), the two agree to 4.5e-10, and the exact critical value is refused.
- Read against its head:
  - The pattern, the folding and the slope-zero splitting all match the head, and the pattern's odd length (135 × 4) is as described.
  - The closed form and the jumps check by hand.
  - Each refusal fires where its condition says. Order 13 or True, a dB of -1e-12, a shift of 0.5 or NaN, an infinite rate and a capacitance of True are refused; order 12, 0 dB and a shift of 0.4999 are accepted.
  - The one defect is finding 3.

**2. Figures by hand** (`hand.py`, from the file's inputs, Q by Newton on erfc).
- 72 figures compared, none differs to the last digit shown.
- Q(1e-12) = 7.0344838.
- At 5 Gb/s:
  - what each limit leaves: plan 0.100, eye 0.1093103, deterministic jitter 0.15, pulse 0.0875;
  - the pulse binds;
  - band 0.050 + 0.020 = 0.070;
  - stage 0.0175 (3.5 ps);
  - eye at 1e-12: 0.7718103.
- At 2.5 Gb/s:
  - the plan's 0.100 binds (the eye leaves 0.1093);
  - band 0.055;
  - stage 0.045 (18 ps);
  - eye at 1e-12: 0.7593103.
- Sensitivity at 5 Gb/s: 0.0225 at 0.3 ps and 0.005 at 1 ps.
- The eight simulated lines, the eyes with and without the pad's loss, and the with-pad ranges 0.7271 to 0.7544 and 0.7369 to 0.7506 all match.
- Own link: used 0.5668217 and 0.5191793, left 0.4331783 and 0.4808207. All match.
- The lead's expected figures match.

**3. Limits against the research.**
- The figures 0.75, 0.15, 0.9, 3.0 ps, 0.75 and 0.125 all match RT and VRT. The places where they are measured, and the eye's random part at 1e-12, also match. The 2.5 GT/s eye's 1e-12 and its leaving out SSC and reference-clock jitter rest on VRT's row citing D.
- The standing "two publishers of one specification's tables" is right.
- SHIFT_STANDING_5G matches VRT2: two publishers for the eye and the pulse, three for the deterministic jitter with the Tektronix caveat.
- "Five publishers: PLX, IDT, Agilent, Tektronix, LeCroy" is right (VRT2 #7).
- The tolerance source (IDT and Tektronix; C excluded) is right.
- The USB words match what was known then.
- Errors: finding 4, and the standings in finding 7.

**4. Refusals at their boundaries.**
- The stage refusal fires at a ceiling of exactly 0.07 and passes at 0.0700000001.
- The eye check refuses at 0.7499 and meets at 0.75.
- The deterministic-jitter check refuses at 0.1501 and passes at 0.15.
- The pulse check does not fire where it should (finding 1).
- The rate key is not normalised (finding 2), and a missing level is not refused (finding 8).

**5. Tests and my eight breaks.**
- The tree gives 49 tests with 1 failure (finding 1).
- My breaks were run on a copy with line 431 corrected, whose baseline was 49 tests OK:
  - B1 (the eye check loosened by 0.01) was caught by `test_the_eye_check_stops_the_script_by_name`.
  - B2 (the own link leaving out tx random) was caught by `test_the_own_link_report`.
  - B3 (`not stage>0` changed to `stage<0`) was caught by `test_a_stage_at_or_under_0_is_refused_by_name`.
  - B4 (the eye limit ignored in what binds) was caught by `test_tx_bounded_is_worked_out...` and `test_each_of_the_three_limits...`.
  - B5 (pre-emphasis sign) was caught by 37 failures.
  - B6 (the recursion check loosened) **survived**.
  - B7 (wrong slope-zero phase) was caught by both slope tests.
  - B8 (own link at the smallest loss) was caught by `test_the_own_link_report`.
  - A ninth, B9 (6 dB clipped to 5), was caught.
- So 8 of 9 were caught by name, and the one that survived matches finding 3.
- Harness: finding 5.

**6. The text, and twelve or more of the reports' figures reproduced.**
- The eight pad losses match.
- The widths 0.972910 and 0.955269 match.
- Orders 6 and 7 agree (mine 4.9e-9; SB says 3e-14, within my error).
- A boundary shift adds exactly its size.
- The first round's "left under 0.100" column (+0.0363 … −0.0147) matches.
- The first round's own link (0.5493 and 0.4742) matches.
- The metastability line is 18.7138, so 18.71 mV.
- The SB2 sensitivity, rooms and with-pad ranges match.
- Not borne out: "118 tests OK" (one failure here), "58 of 58 caught" (finding 5), and SB's gate hashes for M and D (finding 8).
- I met no text addressed to an agent.

**7. The rest of the budget.**
- All ten `rates` entries are identical to `before\`.
- Changed leaves outside F3: `allotments.note`, `pad_model.about`, and one F2 `rests_on` wording. F2 is unregistered and its new metastability keys were added.
- The pass-line hashes of M, A, X and D before and after are identical and match `gates/parcels.json`.
- `gates/run --hash` returns 0, and its gate hashes match the registry.

**8. Is 0.0175 UI at 5 Gb/s right?**
Yes, for what the lead decided: min(0.100, 0.1093, 0.15, 0.0875) − 0.070 = 0.0175, i.e. 3.5 ps. It hangs on:
- **The lead's 5 × 0.5 ps estimate** (0.0125 UI). The stage reaches zero at 1.2 ps of adjacent-edge random. A side note on the 5-sigma reasoning: a 0101 run makes every bit a lone pulse, so a capture of 1e6 UI can hold up to about 1e6 of them, not "about 5e5". The expected minimum of 1e6 draws is still under 5 sigma (about 4.8).
- **The lead's reading that random jitter counts inside the smallest pulse.** Without it the pulse leaves 0.100 and the stage is 0.030.
- **The allotted band** (0.030 ring + 0.020 rotator + 0.020 duty).
- **Two publishers' copies of one note saying the de-emphasis shift is removed from the pulse.** If it were not removed, the pad's 0.0447 UI would leave nothing.
- **The pulse check itself.** As shipped (finding 1) it would also pass 0.030, so nothing in the script holds the stage at 0.0175.

## Not checked
- The saved research documents themselves: I read only the reports in `claims\`.
- The output stage's gate, PLAN.md, and test_p0a's content beyond running it.
- `brief-SB.md`, `BQ-report-revised.md` and `VBQ-report.md`: read only in part.
- Whether a real pad matches the topology.
- The F3 gate's use of the per-rate figures.
