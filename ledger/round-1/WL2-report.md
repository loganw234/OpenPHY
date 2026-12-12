Saved by the lead from WL2's message of 2026-12-10 (saved at 08:08 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WL2 is the verifier of the lead's amendments to
the plan and of the budget's sixth round (brief-WL2.md), on a planted copy of seam-5 at 2d67185.

# WL2 report: the plan's amendments and the budget's sixth round

All the runs were made before 08:20 by the machine's clock (the last at 08:05:57), so nothing is left that needs a run. Everything was run in `work\copy`, a copy of `tree\`. Afterwards I compared the copy with `tree\` using `diff -rq` and they are identical. I made one `__pycache__` and removed it (see finding 9). The scripts and their saved outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WL2\work\`: `plandiff.py`/`.txt`, `leafdiff.py`/`.txt`, `hashes.py`/`.txt`, `breaks.py`/`.txt`, `breaks2.py`/`.txt`, `sums.py`/`.txt`, `keys.py` with `keys.txt` and `keys2.txt`, `run-hash.txt`, `run-notests.txt`, `baseline-tests.txt`, `p0a.txt` and `my-limits.md`.

## Findings, most serious first

**1. Section 12 calls the 2.5 GT/s reading "confirmed by two readers". The file calls it an inference.**
- Place: `tree\PLAN.md:923-924`, in A2: "read as a total at 1e-12 seen against a first-order 1.5 MHz clock recovery (confirmed by two readers)".
- What the file says:
  - `rates.2g5.incoming.standing` is "assumed".
  - `receive_side_report.inference_records.2.5` ends "The budget infers: a total at 1e-12, seen against the same behavioural clock recovery … An inference, the lead's (fifth round, A)".
  - `limits_of_this_budget.stressed_eye_2g5` says "the receive line at 2.5 Gb/s rests on an inference too".
- What SB5 proposed: the words in `claims\SB5-report.md:103` say "(an inference)" at this place.
- It contradicts the plan itself: section 12's own A2 "What is open" (T944) says every PCI Express receive margin rests on an inference.

**2. A4 gives the wrong frequency for the common-mode tone: 100 MHz where the file has 120 MHz.**
- Place: `tree\PLAN.md:964`, "150 mVpp at 100 MHz".
- The file has `pass_lines.F2.common_mode_tone_line.tone_mhz = 120.0`, and its `rests_on` says "a 150 mVpp sinusoid at 120 MHz".
- SB5's proposed words (SB5-report:109) say 120 MHz.
- A gate writer reading the plan would apply the wrong tone. Section 12 says the file wins where they differ, but this difference is not flagged anywhere.

**3. SB6's claim that the pinned-text test "fails if a limit is added … without a hash" is false.**
- Place: `tests/test_budget.py`, `test_the_pinned_texts_are_whole`. It checks `assertLessEqual({pinned limit keys}, limits)`, which is a subset test, not equality.
- My break 0 added a limit without a hash. Only `test_the_limits_of_this_budget_are_stated` failed, because the new limit had no phrase. The pinned test passed.
- `breaks2.txt`, case 1: I added a limit and its phrase in `LIMIT_PHRASES`, with no hash. All 66 tests pass.
- So an unpinned limit can enter unseen. This repeats the subset-for-equality fault VSB5 found in the mark test (VSB5 finding 4).

**4. Approved sentences that are now overruled or out of date carry no note.** This makes false the claim in section 12 (T899-900) that "every approved sentence stands where it was, with a note that points here".
- On the committed rate, overruled by the owner's answer, with no note:
  - `tree\PLAN.md:287`: "*The committed rate has two routes.* 2.5 Gb/s is …"
  - `PLAN.md:381`: "the first chip is a 2.5 Gb/s chip"
  - `PLAN.md:737`: "the first chip is a 2.5 Gb/s chip and 5 Gb/s waits"
- `PLAN.md:360` (D11) still weighs a converter "against a 3.0 ps low-frequency limit read once for 5 GT/s". The file now calls that figure history that "is not checked" (`protocol_tx_limits.limits.PCI Express.5.history`). There is no note.

**5. The header does not tell the whole truth about what changed.**
- The approved header sentence itself was rewritten. Approved line 5, "…carried when he read it; apart from those entries the text is as he approved it.", is now `PLAN.md:4-8`. That changed line is none of the three listed kinds (his answers, the lead's notes, section 12).
- What the header calls "his two answers … entered in section 5" (T526-549) also holds the lead's own text:
  - the lead's question;
  - "the lead asked him about the rate only";
  - the lead's readings, which are marked;
  - "This overrules the recommendation's sentence on the rate, and the sentence … in section 1" (T531), which is **not** marked as the lead's.
- The notes at T107 and T520 likewise say as fact that the sentence "is overruled by the owner's answer". Whether "Try for 5Gb/s, accepting 2.5 if unable" overrules "commits … to 2.5 … and attempts 5" is the lead's reading, and these places do not say so.
- Both quotations are exact and whole (T529, T545, T905-906).

**6. Section 12's last paragraph says more than the reports support.** It says the budget's figures "were recomputed by two verifiers … each found every planted error, and their arithmetic agrees".
- I was given one verifier's report, VSB5. It found the four plants (its findings 1 to 4; SB6 lists the same four) and its sums agree with the file. The second verifier's report is not among `claims\`, so that part is unsupported by what I have.
- VSB5 checked SB5's proposed words, not section 12's. The two places where section 12 departs from those words (findings 1 and 2) were never checked.
- VSB5 recomputed the receive margins and the SSC residual. For 0.569, 175/100, 0.110 and 256/128 it compared with the file, and it says plainly that it did not check D14's "Table 8-6". The 8/7/4 fail counts, the PLL ranges and gate D's 4 and 8 words are not shown recomputed by anyone. I checked them myself (point 2).
- The paragraph does not say that the budget's sixth round (cf4034e) was unverified when the section was written: "No verifier has checked this round" (SB6-report:108).

**7. Faults VSB5 raised that bear on the plan's words were not carried into section 12.**
- The subset rule rests on the gate writer's own showing, and no line judges it (VSB5 limit 14). A5 at T972-973 and T981-982 states the subset rule but not this.
- The eight-phase under-read of up to 7.6 percent (VSB5 limit 7) is not in A5.
- VSB5 left "Table 8-6" for D14 unchecked ("RP gives only pages for the PLL figures"). A1 at T913 cites "Table 8-6, two readers" without that caution. The file's `pll_bandwidth_mhz_and_peaking_db` has a `where` naming Table 8-6 but no standing key and no "two readers".
- A1 also states "They bind the transmit PLL" (T915) with no source, no standing and no owner of the decision. The approved D14 called this "an open disagreement". The file says only "for the transmitter". Section 12's intro (T899) says each amendment says whose decision it is; A1 does not.

**8. A5 and A2 disagree with each other, and with the file, on whether swing, de-emphasis and AC common mode are lines.**
- A2 (T928-933, T938-939) says the transmitter is "held to" PCI Express's swing and de-emphasis windows.
- A5 (T976-977) lists the swing and the AC common mode under "Reported", and leaves the de-emphasis window out altogether.
- The file says:
  - `pass_lines.F3.about` lists "Height, swing, de-emphasis and common mode" among F3's lines;
  - `deemphasis_note` says the ratio "must lie in the window";
  - `ac_common_mode_max_mv_pp` is a maximum;
  - only `swing_min_v_reported_against` is marked "reported, no pass".

**9. `gates/run` writes bytecode even when run with `-B`.**
- Place: `gates/run:52` has `PY = [sys.executable, "-I"]` with no `-B`.
- `python -I -B gates/run --no-tests` left `spec/__pycache__/{__init__,pad}.cpython-312.pyc` in my copy. I removed it.
- The same file (about line 685) warns that a compiled file is outside every hash. This predates this round.

**10. Two stale items VSB5 found are still in the tree.** This round was not asked to fix them, so I note them only.
- `model/gate/README.md:243` still says "bounded jitter, 0.2 UI (`rates.5g0.incoming.bounded_ui`…)". The file now has 0.4408. The new limit `incoming_meaning` names the change, but the README is not corrected.
- `rtl/gate/authority.json:275` still says "within a stated number of words".

**11. Smaller points.**
- A6 (T984) says gate D has "two lines … that its row does not give". The file also holds `pass_lines.D.max_run_length` (5) and `max_running_sum` (3), which the gate computes; the row gives neither.
- PINNED_TEXTS does not cover the `measured_at` texts that are now built from `CDR_CORNER_MHZ["5"]`. My break 14 (5.0 changed to 5.1) does not fail the pinned test; it is caught by `test_the_loop_question` and others. 61 note-like texts remain unpinned (`hashes.txt`). Four one-word breaks to unpinned notes pass every test (breaks 9 to 12: `F2.metastability_note`, `F3.swing_note`, `ssc_residual_5g.note`, `allotments.note`), and SB6 does not claim otherwise.
- A3 does not say that the 5 Gb/s line for the stage's non-data-dependent jitter goes negative (-0.0052 UI) if the neighbouring-edge jitter is 1 ps. That is in `pass_lines.F3.tx_stage_uncorrelated_sensitivity_ui_pp`, and the 0.5 ps is assumed.

Nothing in any file addressed an agent.

## My limits against the amendments (`work\my-limits.md`)

Note: my diff script printed section 12 once before I wrote the list.

| # | Limit | Ended |
|---|---|---|
| 1 | PCI Express receive margins rest on an inference about the stressed eye | stated at T944-945, but contradicted at T924 (finding 1) |
| 2 | Two other 5.0 readings do not close | stated at T946-949 |
| 3 | Root-sum-square assumes independence | a finding |
| 4 | Bounded parts added linearly | a finding |
| 5 | No circuit simulated; every allotment unmeasured | receive side stated at T949; allotments in general: a finding |
| 6 | The 0.100/0.010 split is the lead's | stated at T937-938 |
| 7 | The de-emphasis shift is an inference, and what fails if it is wrong | stated at T939-942 |
| 8a | Supply tones assumed, no supply network | stated at T979-980 |
| 8b | Nothing between the listed frequencies; 7.6 % under-read; settling length | a finding |
| 9 | Supply noise through the clock path not tried | a finding |
| 10 | Noise band and the way the stage's jitter is measured are the lead's | stated at T980-981 |
| 11 | The subset showing is judged by no line | a finding |
| 12 | Whether all 256 combinations are physical | a finding |
| 13 | Ring band and count assumed; whether it can be a pass line at all | stated at T955-960 |
| 14a | Common-mode tone at the pins, its path to the sampler not modelled | stated at T966-967 |
| 14b | Counted only through F2, nothing in used_ui | a finding |
| 15 | The tone's phase must be swept or argued | a finding |
| 16 | Pins or pad not chosen | a finding |
| 17a | Common clock only | stated at T928 and T938 |
| 17b | Behavioural clock recovery and package | a finding |
| 18a | Return loss has no figure | stated at T977 |
| 18b | Pad model is ideal | a finding |
| 19 | DisplayPort and 1000BASE-X unread; SATA and XAUI read once | stated at T934-935 and T910 |
| 20 | No verifier can check a figure against the specification | a finding |
| 21 | The meaning of `rates.*.incoming` changed | a finding |
| 22 | The 33 kHz tone's amplitude is not in the text | a finding |
| 23 | The PLL figures bind no gate of round 1 | stated at T915-916 |
| 24 | The owner has not read section 12 | stated at T897-898 |
| 25 | His answers' readings and the "showing" rule are the lead's | stated at T533 and T547 |
| 26 | Gate D's 4 and 8 words are the lead's | stated at T986-987 |
| 27 | Sixth round unverified; the pinned test is a subset | a finding |
| 28 | Channel ISI and temperature, crosstalk, Gaussian tails, test duration | a finding |

## The six points

**1. The plan, change by change** (`plandiff.txt`). There are 8 change blocks:
- the header rewrite (finding 5);
- 7 lead's notes, at T107, T409, T520, T633, T693, T695/696/697 and T891;
- the two answers' block at T525-549;
- section 12.

Every other approved line is present word for word. My sentence check flagged only splits where a note was inserted. Every note points at an amendment that exists, and each amendment does what its note says, except for the unmarked lead's reading (finding 5) and the missing notes (finding 4).

**2. Section 12 against `targets.json`.**

| Amendment | Statement | Key | Agree? |
|---|---|---|---|
| A1 | 1.5-22 MHz, 3 dB at 2.5; 8-16 MHz 3 dB or 5-16 MHz 1 dB at 5.0 | `pcie_other_figures.pll_bandwidth…value` | agree. "two readers" has no standing key there |
| A2 | USB 2.42 ps, 40 ps at 50 MHz, confirmed | `read.usb_rx_*` | agree |
| A2 | 2.5: 0.40 UI, reading "confirmed by two readers" | `stressed_eye.2.5.width_ui` 0.4; standing assumed | **no** (finding 1) |
| A2 | 5.0: 0.32 UI, 3.4 ps, an inference | `stressed_eye.5`; `inference_records.5` | agree |
| A2 | SATA 0.37 and 0.52, XAUI 0.35, read once | `rates.*.by_protocol` | agree |
| A2 | 0.110 = 0.100 + 0.010 | allotments; edge band + stage: 0.055 + 0.045 and 0.07 + 0.03 | agree |
| A2 | swing 0.8-1.0 V, low 0.4-1.0 V; approved had 0.8-1.2 | `F3.swing_*`; approved line | agree |
| A2 | de-emphasis 2.5-4.5 dB at both rates; 6 dB in 4.5-7.5 at 5.0 | `deemphasis_window_db` | agree |
| A2 | USB eye heights 180 and 145 mV at 1e-6, confirmed | `read.usb_rx_eye_height_mv` | agree |
| A2 | DisplayPort and 1000BASE-X assumed | `unread_protocols` | agree |
| A2 | fails 8 of 8, 7, 4 at 5 Gb/s; passes at 2.5 | `eye_with_shift_counted_report` | agree |
| A2 | margins 0.0461, 0.0615, -0.0563, -0.1931, USB 0.3435 | rates; `pcie_5g_readings` | agree. Recomputed 0.6+0.1978+0.1407 and 0.4408+0.2356+0.2775; USB 0.3436 from rounded parts |
| A3 | 0.569 ps; 10 kHz-2.5 GHz; 1e5 cycles | `F1.ring_adjacent_edge_*` | agree. (0.1-0.07-0.01)/7.0345×200 ps = 0.569 |
| A4 | 150 mVpp at **100 MHz**; heights 175 and 100 | `F2.common_mode_tone_line` | **no** (finding 2); heights agree |
| A5 | line 1 - pad loss - 0.100; 256 and 128; 0.010; 8 phases; 10 kHz-20 GHz | `eye_width_min_ui_simulated`, `clock_error_combinations` | agree. Checked 0.8913, 0.8826 and 0.8553 |
| A5 | 2 %, 1/10/100 MHz and half the bit rate, assumed | `ASSUMED tx_stage_supply_tone` | agree |
| A5 | swing and AC common mode "Reported" | `F3.about`, `ac_common_mode_max_mv_pp` | **unclear or no** (finding 8) |
| A6 | 4 and 8 words, the lead's | `pass_lines.D` | agree |

On what the replacements drop:
- A2 correctly drops the 3.0 ps and "2.5 Gb/s PCI Express … no jitter figure".
- A1 drops D14's "open disagreement" without saying who settled it (finding 7).

**3. What section 12 leaves out** (file keys against the approved rows):
- **M:**
  - `integral_path_within_percent` 1, `ramp_error_within_percent` 10 and `steady_error_within_percent` 15 are the lead's tolerances; the row gives no number. The steady-error line was added after P0a.
  - `loop_dither_ui_pp` 0.02.
- **A:**
  - `chain_within_percent` 1 is the lead's.
  - `spice_against_by_kit` holds SG13G2 to its Liberty table at grid points, not to its chain. This is a departure, chosen after the results were seen.
  - `spice_report_only` gf180mcuD: no line.
- **X:**
  - `wire_against_by_kit` SG13G2 is held to a field solve, not the LEF. The file calls this "a departure from the plan's row for (c)".
  - `doubled_ratio_within_percent` draws random factors of 1.5 to 3.0 in place of the control's "doubled".
  - `coupling_within_percent` 10 is assumed; the row gives (d) no number.
  - `field_solve_selfcheck` 2 % and `settled` 1 % are the gate's own lines.
  - `wire_within_percent` 10 is assumed.
- **D:** `max_run_length` 5, `max_running_sum` 3, `codes` 268 and `disparities` 2 (A6 names two lines only).
- **F1:**
  - phase-spacing lines of 6.0, 5.0 and 4.63 ps;
  - reported lines of 0.959 and 2.487 GHz;
  - the measurement definition of the neighbouring-edge line, and the reported 0.853 and 0.5 ps.
- **F2:**
  - the row's "regeneration time constant" is held as `metastability_final_input_max_mv` 18.71 at 1e-13 (decision 7, made after the results were seen);
  - `smallest_input_mv_pp` 50 is a contract (decision 6, made after the results were seen);
  - offset three sigma inside 45 mV is the lead's reading;
  - the edge sampler has no metastability line;
  - the tone's phase must be swept or argued;
  - the tone is 120 MHz, not 100 (finding 2).
- **F3:**
  - both ends of the capacitance range (0.484 and 1.016 pF) carry a line;
  - eye heights 481.2 and 360.9 mV;
  - edge bands 0.055 and 0.07 UI, and the duty range of ±0.010 (the gate's draft applied ±0.020);
  - the 6 dB cases at 2.5 Gb/s are not PCI Express cases;
  - transient noise over at least 1e4 crossings is an alternative;
  - a run with no tone does not pass;
  - "every one of the four bit slots";
  - the sensitivity of the line to the 0.5 ps (finding 11);
  - the de-emphasis window and swing as lines (finding 8).
- **F4:** phase spacing of 3.33, 6.4 and 12.35 ps, 0.02 UI at each divider and 0.0075 turn. These are consistent with the row, and section 12 needs no word on them.

**4. The claims behind the words.** See findings 1, 2, 6 and 7. Section 12 departs from SB5's proposed words in exactly the two places that are now wrong.

**5. The budget's sixth round.**
- Leaf comparison: 1369 leaves before and 1376 after. No number changed; 897 numeric leaves on both sides. 7 leaves added: 5 limits and 2 records. 5 strings changed, all as SB6 lists them.
- Hashes: all 45 pinned hashes recompute equal. The 45 are 33 limits, 3 inference records and 9 method texts. Every limit is pinned.
- Registry: `gates/run --hash` agrees with `parcels.json` for M, A, X and D. The four pass-line hashes are SB6's: e52a24da…, 84f3df39…, 4bea78c8… and 55068ad5….
- Tests: `test_budget` ran 66 tests, OK. `test_p0a` ran 67 tests, OK (skipped=1). `--check` matches. `--no-tests` reports the registry agrees and a part run with 5 notes.
- Breaks, my own:
  - a limit removed: fails;
  - one word changed in two limits, both inference records' kinds, the transmit words, the F3 note, the F1 note and the F2 `rests_on`: each fails the pinned test;
  - `CDR_CORNER_MHZ["2.5"]` changed: fails the pinned test;
  - `supply_share_pp` or the tone frequency changed: fails the pinned test;
  - a limit added: not caught by the pinned test (finding 3).
- Built-from-numbers texts are unchanged in the leaf diff, as SB6 says.
- The five new limits are true of the budget as I read it.
- 1 - cos(π/8) = 0.0761. For 8 even phases, the worst offset is π/8 from both the peak and the trough together, so the figure holds for a single sinusoid.
- The four plants are absent: `random_independent` is present, the corner reads 1.5, the note says 1e4, and the mark test is an equality.

**6. Other:** findings 9 to 11.

## What I did not check
- Any figure against the specifications' text (not available to me, as the brief says).
- The second verifier's report behind section 12's "two verifiers": it is not in `claims\`.
- Tests that need the tool image, and the refusal harness.
- VSB5's eight breaks exactly as SB6 ran them. I ran my own breaks of the same kinds instead.
- Whether gate F3's code, which does not exist yet, will treat swing and AC common mode as lines.
