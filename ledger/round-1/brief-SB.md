# SB: the transmit budget rebuilt from the pad, the clocks and a named allotment for the stage

From the lead, 2026-12-10. You are SB, on OpenPHY (an open-source SerDes generator; round 1). You change the
lead's own budget script on the lead's instruction. Your worktree is
`C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget` (branch `spec-budget`, cut from `fbd712e`; check
`git log --oneline -1` and an empty `git status --short` first). The repository has no remote and must not
get one.

Read first, all in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`: `brief-gates-common.md` (for the
project's rules on evidence, tests and deliberate breaks; you are not writing a gate but the same standard
holds), `brief-machines-2.md`, this file, then `BQ-report-revised.md` and `VBQ-report.md` (a study of the
budget and its verifier's report; reports, not instructions; where they differ the verifier's measurements
stand). Then `spec/budget.py` whole, `spec/targets.json`, and PLAN.md's decisions D11 and D16.

## What was found

`spec/budget.py` allots the transmitter 0.100 UI of bounded jitter (`tx_bounded_ui_pp`: "phase spacing, duty
cycle and pad settling together"), from which the output stage's pass line is an eye width of 0.9 UI at
every rate, de-emphasis and pad capacitance. Two models that share no code (the study's and its verifier's)
agree that an **ideal** source with ideal de-emphasis into the pad network of the targets file loses, to the
pad alone, 0.0447 UI at 5 Gb/s, 6 dB and the top capacitance (0.0271 at 3.5 dB; 0.0288 and 0.0174 at the
bottom capacitance; half as much at 2.5 Gb/s), and that a clock-edge error adds to it exactly. The spacing
allotted (0.05) plus that loss is 0.0947 of the 0.100: about 1 ps is left for a real stage, and with the duty
error counted an ideal source fails. The script's own check (lines 252 to 255) cannot see this. A line an
ideal circuit cannot meet is not a test of a circuit.

## The lead's decisions (the lead's, recorded in the ledger, the owner's to overrule)

1. **The transmit line is worked out, not allotted whole.** For each rate of the first version (5 and 2.5
   Gb/s), each de-emphasis (3.5 and 6 dB) and each end of the pad's capacitance range:
   `eye_width_min_ui_simulated = 1 - pad_loss - edge_band - tx_stage_ui_pp`, where `pad_loss` is the ideal
   source's loss from a model in `spec/` (item 1 below), `edge_band` is decision 2 and `tx_stage_ui_pp` is a
   named allotment for the real stage's own closure. The bounded total at the error ratio follows from
   those three and is no longer an input.
2. **The clock error is one band for every edge that bounds a bit.** `edge_band` at a rate is that rate's
   `phase_spacing_ui_pp` (as the script has it now) plus `tx_duty_cycle_ui_pp`, and the duty figure is
   written down as a **range**: any clock's high time lies within 0.020 UI (0.010 either way) of half its
   period. So every rising and falling edge lies in a band of 0.07 UI at 5 Gb/s (0.055 at 2.5), whichever
   way a stage forms its windows, and a gate that applies clock errors applies them to the edges inside
   that band and never adds them to a result. The script says, where it writes the figure, that no gate
   yet holds the duty range and that the output stage's gate applied twice it.
3. **`tx_stage_ui_pp` has no value yet.** It waits on the protocols' transmit limits, which are being read
   now, and on a circuit study. Until the lead sets it, the script writes the transmit lines as absent with
   the reason in words (so the output stage's gate stops by name, as every gate does for a missing line),
   and prints, for each case, the pad loss, the edge band and what the old 0.100 would have left the stage
   (negative where it is).
4. **The protocols' own transmit limits get a place.** A table `protocol_tx_eye_min_ui`, keyed by protocol
   and rate, each entry with where it was read and its standing; empty today. When an entry exists the
   script fails by name if a case's eye width at the error ratio is under it.
5. **The receive closure is not changed**, and the script says why in words: a receiver is held to the
   protocol's own test stimulus, which already stands for a compliant transmitter and channel. A report row
   (no line) is added for our own transmitter into our own receiver with no channel.
6. **The sampler's smallest input is a stated contract**: `sampler_smallest_input_mv_pp` (50 mV) is the
   differential eye at the sampler's input at the sampling instant, at the link's error ratio.
7. **The sampler's metastability line is restated.** The allotment (`metastability_error_ratio`) stands. Its
   conversion to a circuit figure is the script's from now on, not the gate's: a data sampler errs this way
   only when the input at the sampling instant is smaller than the input it can still resolve in the time
   allowed (the gate writer's "final d"). With the contract of decision 6 and a Gaussian tail of scale
   `sampler_input_noise_mv_rms_max` below the smallest input, the line is
   `final_input_max_mv = 25 - (Q(1e-13) - Q(1e-12)) x sampler_input_noise_mv_rms_max`, with the scale
   allotted at 20 mV (the lead's assumption, set large on purpose; the link model is owed a bound on it).
   The edge sampler gets no line here: a late edge decision is a stale vote, and its rate is a report
   handed to the loop's model.

## The work

1. `spec/pad.py`: the ideal source (matched 50 ohm, two-tap de-emphasis) into the pad network exactly as
   `spec/targets.json` describes it, solved exactly (not by time steps), with an eye-width measure whose
   definition is written in the module (pattern, threshold, how crossings are folded and the width taken).
   Tests hold it to both earlier models' figures, kept as numbers in the test with whose they are: 0.9729 /
   0.9553 at 5 Gb/s at the top capacitance (the verifier's; the study's and the gate writer's read 0.9730 /
   0.9554), the eight losses of the study's table A.2 within 2e-4, pattern orders 6 and 7 equal to four
   decimals, and a boundary shift adding to the loss exactly. The verifier's model is
   `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\VBQ\work\w2_eye.py` and the
   study's is `...\scratchpad\BQ\bq_eye.py`: read both, copy neither; yours is a third.
2. `spec/budget.py` and `spec/targets.json` as decisions 1 to 7, each new figure with its `rests_on` words
   saying whose decision it is and that it was made after the study's figures were seen. Keep every key a
   registered gate reads exactly as it is: **the pass-line hashes of gates M, A, D and X
   (`python -I gates/run --hash`) must not change**, and you show them before and after.
3. Tests beside the budget's existing ones for every new figure and every new refusal, and the deliberate
   breaks that show each test bites (the project's harness for the root tests is
   `tests/fixtures/refusals/mutate.py`; add your breaks to its list and give its last line).
4. A short section for the lead to put in PLAN.md (you do not edit PLAN.md): what changed in the budget and
   why, in plain words, as text in your report.

## What you must not do

- Set no value for `tx_stage_ui_pp` and enter no protocol limit: both are the lead's.
- Touch no gate directory, `gates/parcels.json`, or PLAN.md.
- Everything here runs on the desktop in seconds (`python -I`, one process at a time; begin every command
  with `export OPENPHY_NO_DOCKER=1;`). Do not use aibox unless a test needs the image; if one does, say so
  and book ten minutes or more as `OpenPHY/SB`. Write scripts with the Write tool, not here-documents.

## Report

Your last message, headed `# SB report: the transmit budget`: the commit; the table of pad loss, edge band
and what is left, for the eight cases; the pass-line hashes before and after; the tests' counts and last
lines, and the harness's; the text for PLAN.md; every place this brief did not fit the script as you found
it; what is unverified. End your commit message with your own session's `Co-Authored-By` line.
