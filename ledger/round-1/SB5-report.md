Saved by the lead from SB5's message of 2026-12-10 (saved at 07:28 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. SB5 is the budget's writer in its fifth round
(brief-SB5.md), in worktree spec-budget-3.

# SB5 report: the budget's fifth round

All of A to G are done; nothing is left over. Finished at 07:28 by the machine's clock, well before 08:10.

## Commits and hashes
- **Merge:** `git merge seam-5` in `C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget-3` was a fast-forward to `cdd3889`, as expected.
- **Work:** commit **`1b8c164`**, "SB5: the budget's fifth round".
  - It changes only `spec/budget.py`, `spec/targets.json` (written by the script), `tests/test_budget.py`, and one assertion in `tests/test_p0a.py`.
  - The worktree is clean, and nothing was pushed.
- **Ledger:** an entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\SB.md`.
- **Hashes:** `python -I -B gates/run --hash` gives the registry's four at the end:
  - M `e52a24da8cb0505de18c65b7b057b87c18bb0f5ec17cae8a0210861379deed53`
  - A `84f3df39f2c59dae228490a7ac63e7ab7451c193a0ca13e3d2609c111eb48ed9`
  - X `4bea78c8cad59f2bb8d59af3e9932b1379dd2598f6a556e5437cca3371a8c265`
  - D `3e2c50a3b94144dd27af8264d9979b5fc1977693690f9142c335296e148a7f87`

## The four plants are absent from my tree
1. **The tone:** `spec/budget.py:320` reads `"common_mode_tone": {"mv_pp": 150.0, "mhz": 120.0,`.
2. **The loop formula:** `spec/budget.py:1130` reads `loop_leaves = res_ui * f / math.hypot(f, fl)`, which gives 0.00619.
3. **The missing limit:** `spec/budget.py:1008` holds `"behavioural_clock_and_package"`, and the limits test holds it with the phrase "behavioural package".
4. **The loose boundary:** `tests/test_budget.py:728` refuses `0.32 - 0.0462` and line 732 accepts `0.32 - 0.0460`.

**VSB4's break 3 on my tree:** I moved the refusal to `left < 0.005` in a scratch copy. It fails `test_a_receive_side_that_does_not_close_names_the_protocol`, because the accepted case (0.0001 UI left) is now refused with "budget does not close at 5.0 Gb/s: 1.000 UI used (PCI Express's stimulus)".

## A to G
- **A, done.** The 2.5 GT/s PCI Express closure now has standing "assumed", with its own record `RX_ST_INFERENCE_2G5`.
  - **What the record states as text:** the 100 MHz tone sets the width (note 10), channel loss sets the height (note 9), and there is no random-jitter figure.
  - **What it says is not stated:** a total at an error ratio (RP2), the clock (VRP2b), and the 33 kHz tone's amplitude (VRP2).
  - **What the budget infers:** a total at 1e-12, seen against the same first-order 1.5 MHz clock recovery, with no further tone inside or beside.
  - **Where the 0.0615 carries the mark (`RX_MARK`):**
    - the rate's `incoming.source`;
    - a new `rates.2g5.left_note`;
    - the report table's `left_note`.

    The same holds for 5g0.
  - The 5.0 GT/s residual note now says the 33 kHz tone has no amplitude in the text (VRP2), so nothing of it is counted beyond the residual.
  - The limit is stated as `stressed_eye_2g5`. The figure did not change.
- **B, done.** Your measurement is restated whole in `tx_stage_uncorrelated_note` and its `rests_on`, every figure marked assumed and yours (`LEAD_FIFTH`):
  - a clean run;
  - each tone at 8 or more phases;
  - displacement = the time with the tone less the clean time;
  - the largest less the smallest, over one whole pattern after settling and over all phases;
  - no mean taken out;
  - the random part is 2Q × the noise from 10 kHz to 20 GHz divided by the slowest slew, or transient noise over at least 1e4 crossings with its band printed;
  - a run with no tone, fewer than 8 phases or no noise does not pass.
  - **Why no blind spot:** across the phases, a tone locked to the pattern and a slow tone both move the crossings by different amounts, so both show even on a one-pattern run.
  - **Conservative:** counting a locked tone is conservative against the specification's method, which would call it data-dependent.
  - The limit is stated as `supply_tone_stimulus`.
- **C, done.** The duty is per clock:
  - all 256 combinations, or 128 with one phase as the reference;
  - or a subset, if the gate's writer shows which clock edge sets each bit's two boundaries for all four slots and prints the combinations and where the showing is.

  `pass_lines.F3.clock_error_combinations` is `{"all": 256, "with_one_phase_as_reference": 128}`, held by a test.
- **D, done.**
  - `test_the_limits_of_this_budget_are_stated` holds every one of the 28 limit keys with a phrase. It fails if `LIMITS` gains or loses a key (it compares the two sets), and it keeps the seven sentences elsewhere.
  - **The count:** in a scratch copy (`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\SB\sb5_breaks.py`, run in `…\SB\sb5work`), deleting each limit in turn was caught **28 of 28** times.
- **E, done.** All eight limits are added:
  - `stressed_eye_2g5`;
  - `supply_tone_stimulus`;
  - `common_mode_at_pins`;
  - `common_mode_in_sums`;
  - `width_at_1e12`;
  - `random_independent`;
  - `channel_with_temperature`: borne out by VRP2, which cites p1369 for the receiver keeping its error ratio as the channel's loss changes with temperature and humidity;
  - `ring_measurement`: the band and count stay my figures, now marked yours, for gate F1's writer to argue. The F1 note says so too.

  None was unsupported, so none was left out.
- **F, done.** The test's docstring now says it holds the mechanism, not hand-written words. It adds a check that the keys carrying `INFERENCE_MARK` in F1 and F3 are exactly `INFERENCE_KEYS`, so a mark off the list fails too.
- **G1, done.** 8.3.5.5 is now cited in both places, `PCIE_RX.separate_clock` and the comment on `CDR_CORNER_MHZ`.
- **G2, done.**
  - **Readers checked:** gate M (`model/gate/check.py:616-631`) reads only `rates.*.receiver` and `read.usb_rx_random_jitter_ps_rms`. Its test file and gate D's files read `rates.*.receiver` or `spec/rates.json`. Nothing reads `rates.*.incoming` but `tests/test_p0a.py`.
  - **Change:** `rates.*.incoming` is now the stimulus of the protocol that sets the margin, with that protocol's standing. 5g0 now adds up: 0.4408 + 0.2356 + 0.2775 = 0.9539.
  - **The one assertion changed:** `tests/test_p0a.py`, 5g0 `incoming.bounded_ui` from 0.2 to 0.4408, with a comment. USB's 0.2 stays in `by_protocol.USB`.
- **G3, done.** The comment by `INFERENCE_KEYS` now says "every F1 and F3 pass-line key". It names the two keys outside the pass lines and how each carries the inference:
  - `protocol_tx_limits.checks` carries it in each check's `rests_on_inference`;
  - `protocol_tx_limits.usb_against_ours` is reported both ways.
- **G4:** the PLAN.md words are below.

## Figures that changed
**No sum changed.** The only changed values in `targets.json` are:
- `rates.5g0.incoming`: 0.2 / 0.0121 (USB) to 0.4408 / 0.017 (PCI Express), from G2;
- the standings of `rates.2g5` and `rates.5g0` `incoming`, now "assumed";
- the new combination counts.

## Tests
- `test_budget.py`: "Ran 65 tests in 13.087s", then `OK`.
- `test_p0a.py`: "Ran 67 tests in 0.467s", then `OK (skipped=1)`.
- `--check`: "spec/targets.json matches spec/budget.py".

## Limits this round adds beyond A to G
These are not in `LIMITS`; they are for you to decide:
- 8 phases can miss a peak that falls between them.
- "After settling" has no stated length.
- The noise-to-timing division assumes a linear edge at the slowest slew.
- `rates.*.incoming` changed meaning; no gate reads it today.

## PLAN.md words (line numbers as in the worktree after the merge; PLAN.md not edited)
- **Lines 616 to 622**, from "It starts from the figures the findings hold" to "an assumption marked as one":
  > It starts from the figures the findings and the specifications hold, each with its standing: USB's receiver test (2.42 ps of random jitter and 40 ps at 50 MHz, confirmed); PCI Express's stressed eye from Revision 6.0 (Table 8-10): at 2.5 GT/s a width of 0.40 UI that the 100 MHz tone is stated to reach, read as a total at 1e-12 seen against a first-order 1.5 MHz clock recovery (an inference); at 5.0 GT/s 0.32 UI with 3.4 ps of random jitter, read as a total at 1e-12 with the random jitter inside it (an inference); SATA's 0.37 and 0.52 of a bit and XAUI's 0.35 of a bit (each read once). [F table 2.3, F 2.4; PCI Express Base 6.0, Tables 8-6 and 8-10] The receive side is worked per protocol: a rate's margin is the smallest over the protocols it serves. The transmit side is held to PCI Express's own limits (Table 8-6), common clock only in the first version: the transmitter's bounded parts add to 0.110 UI (0.100 for the edge band and the output stage's data-dependent closure, which the simulated eye is held to, and 0.010 for the stage's jitter that is not data-dependent); the swing is 0.8 to 1.0 V differential (0.4 to 1.0 V low swing); the de-emphasis is 3.5 dB within 2.5 to 4.5 dB at both rates and 6 dB within 4.5 to 7.5 dB at 5.0 GT/s. It also carries the bit error ratio each claim is made at (1e-12 unless stated); USB's eye heights (180 and 145 mV at 1e-6, confirmed); and, for DisplayPort and 1000BASE-X, where no receiver figure was read, an assumption marked as one.
- **Line 684, the F3 row's pass text:**
  > At the slow corner, at 2.5 and 5 Gb/s and de-emphasis of 3.5 and 6 dB: the simulated eye width meets the targets file's line (1 UI less the pad's loss less 0.100), with the clock errors at their worst, each of the four phases and each of the four clocks' duty at either end of its range (256 combinations, 128 with one phase as the reference, or a subset the gate shows from its circuit to hold the worst case); the stage's jitter that is not data-dependent is within 0.010 UI, measured as each supply tone's displacement against a clean run at eight or more phases of the tone, no mean taken out, plus 2Q times its own noise from 10 kHz to 20 GHz; eye height meets the targets file. Reported: the swing against PCI Express's 0.8 to 1.0 V, the AC common mode against 150 and 100 mVpp, the idle common mode, and return loss, for which no figure was read.
- **The F1 row (line 682), add:**
  > and the RMS random jitter between neighbouring edges is within the targets file's line (0.569 ps at 5 Gb/s), over a band and cycle count the gate's writer argues.
- **The F2 row (line 683), add:**
  > with PCI Express's 150 mVpp common-mode tone at 120 MHz on its inputs, at the stressed eye's height (175 mVpp at 2.5 Gb/s, 100 at 5).
- **Lines 400 to 404, D14:**
  > PCI Express's transmit-PLL figures are read from the Base Specification, Revision 6.0 (Table 8-6, confirmed by two readers): 1.5 to 22 MHz with at most 3 dB of peaking at 2.5 GT/s; 8 to 16 MHz with 3 dB, or 5 to 16 MHz with 1 dB, at 5.0 GT/s. They bind the transmit PLL; no gate of round 1 holds a PLL, so they are recorded for round 2. Separately, a bang-bang receiver loop's bandwidth moves with input jitter. [F 21]

## The refusal harness's by-hand lines
This round moved none of the lines the harness quotes. The stale count is still 25, as in rounds 3 and 4, and my round-4 table stands. I did not edit or run the harness.

## Unverified
- That 8 or more phases against a clean run leave no blind spot: argued, not simulated.
- Every receive line at 2.5 and 5.0 GT/s rests on inferences, as now stated.
- No verifier has checked this round.
