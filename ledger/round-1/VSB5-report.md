Saved by the lead from VSB5's message of 2026-12-10 (saved at 07:44 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. VSB5 is the verifier of the budget's fifth round
(brief-VSB5.md), on a planted copy of seam-5 at 99aa7b8.

# VSB5 report: the budget's fifth round

Checked from 07:33 to about 07:45 by the machine's clock. All work was done in scratch copies under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\VSB5\work\`, and `tree\` was only read. The scripts I wrote are `work\numdiff.py`, `work\sums.py`, `work\breaks.py`, `work\deletions.py` and `work\dhash.py`. My own list of limits is `work\my-limits.md`, written before I read `limits_of_this_budget`. I had already seen the new limit keys' names, but not their sentences, in my leaf diff.

## Findings, most serious first

**1. The limit `random_independent` is missing, though the report says it was added.**
- The report says "All eight limits are added", lists `random_independent` among them, and says the limits test holds "every one of the 28 limit keys", 28 of 28 caught.
- The tree's `limits_of_this_budget` has 27 keys (besides `about` and `standing`): `before\` had 20, and 7 were added.
- The root-sum-square limit appears nowhere: not in `LIMITS` (`spec/budget.py` about lines 1027–1043) and not in `LIMIT_PHRASES` (`tests/test_budget.py` 579–607).
- Brief E asks for it, and it was on my own list (item 4). The 5 Gb/s line rests on it: 3.4/200 = 0.017 UI and our 0.010 UI are added in root-sum-square to give 0.2775 UI.
- Because the key is missing from both the limits and the test's phrases, the test's set comparison cannot see the loss. My deletion loop catches 27 of 27, not 28 of 28.
- The test file's lines also moved: the report's boundary lines 728/732 are 727/731 in the tree, which fits one phrase line being removed before them.

**2. The 2.5 GT/s inference record gives the wrong clock-recovery corner.**
- `spec/budget.py:344`, in `RX_ST_INFERENCE_2G5`, reads "(first order, 5.0 MHz)". That text is carried into `rates.2g5.incoming.source` and `by_protocol."PCI Express".incoming.source`.
- At 2.5 GT/s the corner is 1.5 MHz. `CDR_CORNER_MHZ["2.5"]` is 1.5 (line 362), VRP2 says so in its answer 3 (line 123), and so do VRP2b (line 24) and brief A.
- The report's own words for `PLAN.md` say "a first-order 1.5 MHz clock recovery", so the tree contradicts the report.
- No test catches it. My break 2 (5.0 changed to 22 MHz in the record) passes every test, because the test holds only "same behavioural clock recovery". The record is hand-written and not derived from `CDR_CORNER_MHZ`.

**3. The transient-noise count is 1e3 crossings; the brief and the report say 1e4.**
- `spec/budget.py:830` reads "transient noise over at least 1e3 crossings".
- Brief B and the report both say "at least 1e4 crossings".
- The test holds the wrong figure: `tests/test_budget.py:815` asserts "1e3 crossings", so restoring 1e4 would fail a test.
- For scale, the RMS estimate's relative error is about 1/√(2N): roughly 2.2% at 1e3 against 0.7% at 1e4.

**4. The mark test holds a subset, not "exactly" as its docstring, the report and the code comment say.**
- `tests/test_budget.py:826` uses `assertLessEqual(list, carrying)`: every key on the list must carry the mark, but a marked key that is not on the list passes.
- Brief F asked for equality. The docstring (822–824), the report (F, "a mark off the list fails too") and the comment at `spec/budget.py:350` ("the set of keys carrying the mark is exactly this list") all claim equality.
- My break 9 puts `INFERENCE_MARK` on `F3.rests_on.clock_error_combinations`. I confirmed the mark is in the built `targets.json`, and no test fails.

**5. Gate M's README still states the old `incoming` figure.**
- `model/gate/README.md:242–243` reads "bounded jitter, 0.2 UI (`rates.5g0.incoming.bounded_ui` of `spec/targets.json`)", next to USB's 0.0121 UI.
- After G2 the key is 0.4408, and its random part is 0.017.
- The report says "Nothing reads `rates.*.incoming` but `tests/test_p0a.py`". That is true of code, but this document now quotes a wrong figure as the key's value.
- SB5's fourth point ("rates.*.incoming changed meaning") is stated nowhere in the limits.

**6. The limits test holds a key and one phrase, not the limit itself.**
- Four of my breaks remove the substance of a limit, and each passes every test:
  - break 7: `stressed_eye_2g5` loses "the clock it is seen against";
  - break 8: `supply_tone_stimulus` loses "no supply network is modelled";
  - break 10: `common_mode_at_pins` loses "or conversion to a differential signal";
  - break 16: `width_at_1e12` cut down to its bare phrase "not the width's definition".
- Several phrases are generic: "conservative", "not argued", "held by no line".

**7. The old words for gate D are still in the tree.**
- `rtl/gate/authority.json:275` still says "what 'within a stated number of words' means". That phrase is not in `PLAN.md` (grep finds no "stated number" there); it is the sentence WL1 found.
- No code depends on it: gate D reads `pass_lines.D` values only (`rtl/gate/check.py:113–119`).
- The old hash `3e2c50a3…` is nowhere in the tree.

**8. Smaller points.**
- **33 kHz tone note.** `receive_side_report.ssc_residual_5g.note` says the 33 kHz tone "has no amplitude in the text (VRP2)". The "no amplitude" is RP2's statement (RP2 line 28); VRP2 only agrees there is a single tone (line 78). VRP (line 155) infers that the 75 ps is that tone's amplitude at 5.0 GT/s, so at 5.0 the sentence is stronger than the readers.
- **Old about-text.** `receive_side_report.about` still names only the 5.0 GT/s inference.
- **Capital letter.** The 2g5 `source` reads "…taken whole as bounded; At 2.5 GT/s…".
- **Line numbers off by one.** The report gives the loop at `spec/budget.py:1130`; it is at 1131. The lines at 320 and 1008 are right.
- **`PLAN.md` line numbers.** The report gives 616–622, 682, 683 and 684. In `tree\PLAN.md` the anchors are at 621–627, and the F1, F2 and F3 rows at 687, 688 and 689. The worktree after the merge may have differed, so I do not count this as a finding without checking that.

## Limits: mine against the file, the brief and the report

| Mine | In the file? |
|---|---|
| 1. 2.5 GT/s error ratio, clock and 33 kHz amplitude inferred | `stressed_eye_2g5`: yes. But the record's corner is wrong (finding 2). |
| 2. 5.0 GT/s inference, including the 33 kHz tone's amplitude | `stressed_eye_5g` and `ssc_residual`. The 33 kHz amplitude at 5.0 is only in the report note. |
| 3. Width taken at 1e-12 | `width_at_1e12`: yes. |
| 4. Root-sum-square assumes independence | **Missing** (finding 1). Brief E asks for it and the report says it was added. |
| 5. Bounded parts added linearly | Not stated. It is conservative; minor. |
| 6. Tone amplitude and frequencies; no supply network; nothing between the frequencies | `supply_tone_stimulus`: yes. |
| 7. Eight phases can miss a peak | Yes (lead's sentence), but no figure. I computed it: up to 1 − cos(π/8) = 7.6% of a sinusoid's peak to peak. |
| 8. "After settling" has no length | Yes (lead's sentence). |
| 9. Noise to timing assumes a linear edge; the band is assumed; the transient count | The linear edge is a limit; the band is in `rests_on`. The count is wrong (finding 3). |
| 10. Common mode at the pins against at the sampler | `common_mode_at_pins`: yes. |
| 11. Common mode counted only through F2 | `common_mode_in_sums`: yes. |
| 12. Channel loss with temperature and humidity | `channel_with_temperature`: yes. Borne out by RP2 line 47 and VRP2 line 95 (p1369). |
| 13. Ring line's band and count | `ring_measurement`: yes. Its figures (10 kHz to 2.5 GHz, 1e5) agree with the F1 note at line 845. |
| 14. C's subset rule rests on the gate writer's own showing, which no line checks | **Not stated.** A gate can name "where the showing is" and nothing judges it. |
| 15. Behavioural clock recovery and package | `behavioural_clock_and_package`: yes. |
| 16. Pad model | `pad_model`: yes. |
| 17. `incoming` changed meaning | **Not stated** (SB5's fourth point; see finding 5). |
| 18. DisplayPort and 1000BASE-X not read | `unread_protocols`: yes. |
| 19. Return loss | `return_loss`: yes. |
| 20. A locked tone counted both in the data-dependent allotment and here | Stated as "conservative" in `rests_on`. Acceptable. |

- **Brief E against the file:** 7 of 8 present; `random_independent` is absent.
- **The report's added limits:** 8 claimed, 7 present.
- **Limits in the file that the sources do not bear out:** none found. `channel_with_temperature` cites VRP2 for p1369; RP2 has it as well.

## The six points

**1. A to G against the tree** (read; G2 also computed)

- **A.**
  - Standing is "assumed" on 2g5 (`incoming` and `by_protocol`) and on 5g0's `incoming`.
  - `RX_MARK` is on `rates.2g5/5g0.left_note` and on the per-rate table's `left_note`.
  - The figure 0.0615 is unchanged.
  - The record's statements (note 10, note 9, no random-jitter figure, single 33 kHz tone at 2.5 and 5.0) agree with RP2 and VRP2, except the corner (finding 2).
- **B.**
  - Every step of the brief is present: clean run, at least 8 phases, displacement, largest less smallest, worst tone, no mean taken out, the no-blind-spot argument, conservatism, the 10 kHz–20 GHz band, the slowest slew, and refusal of a run with no tone, fewer phases or no noise.
  - The exception is 1e3 for 1e4 (finding 3).
  - Supply tone: 2% of the supply at 1, 10 and 100 MHz and half the bit rate, as in `ASSUMED`.
  - Blind spots that remain, argued by me:
    - phase sampling, up to 7.6% under-read for a single tone;
    - frequencies between the listed ones;
    - the tone on the stage's supply only: the ideal clock edges mean supply coupling into the clock path feeding the stage is not tried;
    - the settling length.
  - The locked-tone and slow-tone argument itself holds. For a slow tone, one 40-UI pattern (8 ns at 5 Gb/s) is a nearly constant shift, and eight phases spread over the cycle show it.
- **C.**
  - Counts: 2^4 × 2^4 = 256, and 2^3 × 2^4 = 128 with one phase as reference. Both are correct in `targets.json` and in the test.
  - The subset rule can be met by a gate that merely prints where a showing is; no line judges the showing (unstated limit, item 14).
- **D.** The seven sentences are kept elsewhere (`test_budget.py:618–626`). My deletion loop caught 27 of 27, not 28.
- **E.** 7 of 8 (finding 1).
- **F.** The docstring was changed, but the check is a subset (finding 4).
- **G1.** 8.3.5.5 is cited at lines 329 and 362.
- **G2.**
  - Every reader of `incoming` is a test or gate M's own `read.*` key; gate M does not read `rates.*.incoming` (`model/gate/check.py:630`).
  - The changed `test_p0a` assertion now pins 0.4408, with a correct comment.
  - The README is stale (finding 5).
  - My sums for 5g0: 0.44083 + 0.23563 + 0.27748 = 0.95394, left 0.04606, which matches the file.
- **G3.** The comment now names the two keys outside the pass lines, but its claim "exactly this list" is false of the test (finding 4).

**2. Sums** (computed with my own script, `sums.py`; Q(1e-12) = 7.03448, so 2Q = 14.06897)

| Case | Used (UI) | Left (UI) |
|---|---|---|
| 2.5 Gb/s (0.6 + 0.19781 + 14.069 × 0.010) | 0.93850 | 0.06150 |
| 5 Gb/s, reading (i) | 0.95394 | 0.04606 |
| 5 Gb/s, reading (ii) | 1.05631 | −0.05631 |
| 5 Gb/s, reading (iii) | 1.19311 | −0.19311 |
| 5 Gb/s, USB | 0.65647 | 0.34353 |

- Reading (iii)'s ideal-receiver eye is 0.08083 UI.
- The SSC residual is 0.00619 UI.
- All match the file to four figures. No pad loss enters these sums. `pad.py` is identical to `before\`.
- Leaf diff (`numdiff.py`):
  - only 2 numbers changed: `rates.5g0.incoming.bounded_ui` 0.2 → 0.4408 and `random_ui_rms` 0.0121 → 0.017, both named in the report;
  - 17 strings changed;
  - nothing removed;
  - 22 leaves added: 7 limits, 2 combination counts, 1 combinations `rests_on`, and 12 `left_note` keys. The report names the counts and the 2g5/5g0 `left_note`; the eight `left_note`s on other rates are not named.

**3. Tests** (run)
- `test_budget.py`: "Ran 65 tests in 14.226s", OK.
- `test_p0a.py`: "Ran 67 tests in 0.498s", OK (skipped=1).
- Breaks of my own, 16 in all:

| Break | Result |
|---|---|
| 1. Record's 1e-12 changed to 1e-10 | Fails `test_the_receive_side_per_protocol` |
| 2. Record's corner changed to 22 MHz | **None fails** |
| 3. "8 phases" changed to "2 phases" | Fails `test_the_rests_on_words_of_the_third_round` |
| 4. "less the smallest" dropped | **None fails** |
| 5. Combinations 2^8 changed to 2^6 | Fails `test_the_rests_on_words_of_the_third_round` |
| 6. 2.5 standing back to "confirmed" | Fails `test_the_receive_side_per_protocol` |
| 7. Limit loses "the clock" | **None fails** |
| 8. Limit loses "no supply network" | **None fails** |
| 9. Mark on a key off the list | **None fails** |
| 10. Limit loses "conversion to a differential signal" | **None fails** |
| 11. "with the supply clean" dropped | **None fails** (the method's reference run can be deleted unseen) |
| 12. Per-rate `RX_MARK` dropped | Fails `test_the_receive_side_per_protocol` |
| 13. `rests_on` band 20 GHz changed to 2 GHz | **None fails** |
| 14. VSB4's break 3 (refuse at `left < 0.005`) | Fails `test_a_receive_side_that_does_not_close_names_the_protocol`, as the report says |
| 15. `CDR_CORNER_MHZ["2.5"]` changed to 5.0 | Fails `test_the_loop_question` |
| 16. A limit cut to its bare phrase | **None fails** |

**4. Hashes and gates** (run)
- `gates/run --hash`: M `e52a24da…`, A `84f3df39…` and X `4bea78c8…` are unchanged; D's pass-line hash is `55068ad5…`, which the registry carries.
- I put `before\`'s `pass_lines.D` into a copy and re-hashed it: the result is `3e2c50a3…`, `before\`'s registry value. So D's move is wholly the two `rests_on` strings, and D's figures are equal.
- The gates' own hashes agree with the registry. The only diff between the two `parcels.json` files is D's pass-line hash.
- `--check`: "spec/targets.json matches spec/budget.py".
- `--no-tests`: "registry: 4 registered, 6 reserved; … agree with the tree". Part run, 5 notes.
- The lead's new D words are true of `tree\PLAN.md`: the gate D row at line 685 gives no lock or sync figure.

**5. The writer's report** (read)
- False:
  - "28" limit keys and "All eight limits", with `random_independent` (finding 1);
  - "1e4 crossings" (finding 3);
  - "a mark off the list fails too" (finding 4);
  - "Nothing reads `rates.*.incoming`" (true of code only; the README states its value, finding 5).
- Off by one: line 1130, and test lines 728/732.
- The `PLAN.md` words: their figures agree with `targets.json` (0.569 ps, 175/100 mVpp, 0.110 = 0.100 + 0.010, 256/128) and with RP for D14's PLL ranges. Their 1.5 MHz is right and the tree's record is wrong.
- No new note in `budget.py` quotes more than a short phrase of a specification.

**6. Other:** `rtl/gate/authority.json:275` (finding 7). Nothing in any file addressed an agent.

## What I did not check
- The page and table citations against a specification's text (not allowed).
- That D14 cites Table 8-6; RP gives only pages for the PLL figures.
- Whether the four phase spacings' constraint (they sum to a period) makes some of the 256 combinations unphysical.
- The refusal harness's table of by-hand lines.
- The worktree's `PLAN.md` line numbers after the merge.
- `test_p0a` beyond its last lines and the one changed assertion.
