Saved by the lead from SB's message of 2026-12-10 (it arrived between 05:28 and 05:30 by the machine's clock; saved at
05:31), word for word, by a script from the session's transcript. SB is the writer of the transmit budget's rebuild
(Opus); this is its report on the second round. Not yet read against its tree when saved.

# SB2 report: the stage's allotment and the protocol's limits

**Commit:** `04bde14` on `spec-budget`, on top of `8d07a39`. Nothing was pushed and there is no remote.

The brief changed three times during the round, and all of it is in this one commit:
- **The lead's correction** (around 05:08–05:11), after the research found how PCI Express measures the smallest pulse. `tx_bounded_ui_pp` is now worked out per rate, two assumed figures are added, and the pulse check counts the random part of a pulse's width.
- **The time correction.** The `rests_on` words say "corrected between 05:08 and 05:11 the same morning", not "about 05:17".
- **The verifier's rewording** of two standings: the de-emphasis jitter being removed (item 8) and the de-emphasis level note (item 9). The pulse entry now also says that counting the random part is the lead's reading, not a document's statement.

**The incident.** At about 05:17 I ran `mutate.py run --help` to read the options. The harness does not know `--help`, so it treated the command as a full run. It started the clean-tree tests for every file, and had begun gates/run's long tests when I stopped it by its task id after about 2 minutes. No process was left behind, and I removed its temp copy (`openphy-mut-p316yhmu`). Since then:
- `mutate.py run` refuses any argument it does not know.
- It will not start gates/run's tests unless given `--with-gates-run`.
- It prints the test modules it will start before it starts anything.
- Tests hold all three.
- The incident is recorded in the ledger.

## The eight cases

| rate | de-emph | C | pad loss | band | stage | simulated line | eye at 1e-12, without / with pad loss |
|---|---|---|---|---|---|---|---|
| 2.5 | 3.5 dB | 0.484 | 0.0087 | 0.055 | 0.045 | 0.8913 | 0.7593 / 0.7506 |
| 2.5 | 3.5 dB | 1.016 | 0.0136 | 0.055 | 0.045 | 0.8864 | 0.7593 / 0.7457 |
| 2.5 | 6.0 dB | 0.484 | 0.0144 | 0.055 | 0.045 | 0.8856 | 0.7593 / 0.7449 |
| 2.5 | 6.0 dB | 1.016 | 0.0224 | 0.055 | 0.045 | 0.8776 | 0.7593 / 0.7369 |
| 5 | 3.5 dB | 0.484 | 0.0174 | 0.070 | 0.0175 | 0.8951 | 0.7718 / 0.7544 |
| 5 | 3.5 dB | 1.016 | 0.0271 | 0.070 | 0.0175 | 0.8854 | 0.7718 / 0.7447 |
| 5 | 6.0 dB | 0.484 | 0.0288 | 0.070 | 0.0175 | 0.8837 | 0.7718 / 0.7430 |
| 5 | 6.0 dB | 1.016 | 0.0447 | 0.070 | 0.0175 | 0.8678 | 0.7718 / 0.7271 |

**What sets `tx_bounded_ui_pp` at each rate** (the script prints this):
- **5 Gb/s: 0.0875, set by the smallest pulse.** That limit leaves 0.0875. The plan leaves 0.100, the eye limit 0.1093 and the deterministic-jitter limit 0.15.
- **2.5 Gb/s: 0.100, the plan's own figure.** The eye limit would leave 0.1093.
- **Stage:** 0.0175 UI at 5 Gb/s (3.5 ps) and 0.045 UI at 2.5 Gb/s (18 ps).
- **Sensitivity report (no line):** the stage's share at 5 Gb/s would be 0.0225 UI if the adjacent-edge random figure were 0.3 ps, and 0.005 UI at 1.0 ps. The words beside it say the stage's allotment at 5 Gb/s hangs on a figure nobody has measured.

All of the lead's expected figures match mine to four decimals; none differ.

## Protocol checks, with their room

**PCI Express 5 Gb/s**
- **Eye:** 0.7718 against 0.75, room +0.0218.
  - Report with the pad's loss counted: 0.7271 to 0.7544. This is now "not every case" would meet 0.75, where the first version of the brief said "no case".
- **Deterministic jitter:** 0.0875 against 0.15, room +0.0625.
- **Smallest pulse:** 1 − 0.0875 − 5 × 0.0025 = 0.9 against 0.9, room +0.0000.
  - It is compared within a stated float tolerance of 1e-9 UI, and tests hold both sides of it.
  - The words say this limit sets `tx_bounded_ui_pp` at this rate.
- **Low-frequency jitter:** 2.00 ps over the full band, beside the 3.0 ps RMS limit, as a report only.

**PCI Express 2.5 Gb/s**
- **Eye:** 0.7593 against 0.75, room +0.0093. Report with the pad's loss: 0.7369 to 0.7506, "not every case"; whether the shift is left out at this rate has not been read.
- **Median-to-max jitter:** 0.125, a report only, not checked.

**USB 5 Gb/s:** not binding, recorded in words only.

**De-emphasis tolerance:** `deemphasis_tolerance_db` = 0.5, checked against the two ranges read. **The output stage's gate must read this tolerance from here and drop its own.**

## Hashes

`python -I gates/run --hash` gives the same pass-line hashes before and after:

| gate | pass_lines hash |
|---|---|
| M | `e52a24da8cb0505de18c65b7b057b87c18bb0f5ec17cae8a0210861379deed53` |
| A | `93ce961d08c079e171448c077fa0fc5638b0c73580eec451245929f214a8dd06` |
| X | `c2b9c19adbd38b37e37dc8435efe9958388ae20a7465042f895129e597d92fad` |
| D | `3e2c50a3b94144dd27af8264d9979b5fc1977693690f9142c335296e148a7f87` |

## Tests and harness

- **Tests:** `test_refusals_harness`, `test_budget` and `test_p0a` gave `Ran 118 tests` and `OK (skipped=1)`. `spec/budget.py --check` matches the targets file.
- **New tests include:**
  - each of the three limits made the binding one, plus the plan binding;
  - both sides of the pulse check, including that the old `1 − tx_bounded` check is now refused at 0.100;
  - the stage-at-or-below-zero refusal;
  - the six-case 0 dB pad test;
  - the order-of-events words;
  - the reworded standings.
- **Harness, spec/budget.py:** the run printed "starts only ['tests.test_budget', 'tests.test_p0a']"; last line `58 of 58 caught`. It now has 34 breaks by hand, rewritten for the new code.
- **Harness, spec/pad.py:** the run printed "starts only ['tests.test_budget']"; last line `21 of 21 caught`.
- **Kept runs:** `C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget\tests\fixtures\refusals\removal-run-sb2-budget.txt` and `C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget\tests\fixtures\refusals\removal-run-sb2-pad.txt`.
- **Booking:** the desktop was booked as B1001 (shared, 05:20–06:10) and released at 05:28.
- **Ledger:** a new entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\SB.md`.

## Text for PLAN.md (F3)

> F3's width line is worked out per rate in spec/budget.py:
> - `tx_bounded_ui_pp` is the smaller of the plan's 0.100 and what each protocol limit read for the rate leaves:
>   - the eye: 1 − limit − 2Q·tx_random;
>   - the deterministic-jitter limit itself;
>   - the smallest pulse: 1 − limit − 5 × the adjacent-edge random figure (assumed 0.5 ps).
> - That gives 0.0875 UI at 5 Gb/s (the smallest pulse binds) and 0.100 at 2.5 Gb/s.
> - The output stage's share is that less the clock edge band: 0.0175 UI at 5 Gb/s, 0.045 at 2.5 Gb/s.
> - A simulated eye is held, per rate, de-emphasis and capacitance end, to 1 − pad_loss − tx_bounded_ui_pp, with the clock errors applied to the edges.
> - The width at 1e-12 leaves out the de-emphasis's shift, as PCI Express's measurement at 5.0 GT/s does as read. It is checked against PCI Express's limits by name.
> - The stage must give the de-emphasis within 0.5 dB at both levels. Both levels are held: a transmitter cannot offer only one.
> - The 5 Gb/s stage share depends on an adjacent-edge jitter figure that parcel F1 is to measure.

## Where the brief did not fit

- **"read" is not a standing word** in `spec/standings.json`, so the tolerance and the PCI Express entries use "confirmed", with the qualification in notes.
- **Renamed and reshaped outputs:**
  - `protocol_tx_eye_min_ui` became `protocol_tx_limits`, holding the limits, the not-binding record and the checks;
  - `eye_width_at_ber_ui` is now per rate;
  - `tx_bounded_ui_pp` in F3 is now a per-rate table, while `ALLOT["tx_bounded_ui_pp"]` stays at 0.100 as the ceiling.
- **Median-to-max jitter is not checked:** the budget has no figure of that kind.
- **The checks cannot fail on their own.** Since `tx_bounded_ui_pp` is now worked out from the same limits it is checked against, the eye, jitter and pulse checks are always met, with the binding one at room zero. Their refusals are tested by calling the check directly.
- **The F3 gate** must read `tx_bounded_ui_pp` and the per-case lines per rate, and must read `deemphasis_tolerance_db` from here. It currently reads `applied_phase_spacing` as a scalar.
- **The 0.364 pF case** in the 0 dB test is built from the figures read (the pad's lower end plus the protection figure).
- **The `rests_on` wording** is finished from computed figures. The "decision" became "decisions", and the order of events now includes the 05:04 figure and the correction.

## Unverified

- That the random part of a lone pulse's width counts against 0.9 UI. This is the lead's reading, not any document's statement.
- The 0.5 ps adjacent-edge figure and the 5-sigma figure are both assumed.
- How much of `tx_random` lies below 1.5 MHz is unknown.
- The LeCroy manual was read only from a text extraction; nobody saw the page image.
- The PCI Express specification itself was not read.
- The capacitance is taken to sit at the die.

## Commit message

```
Budget: tx_bounded worked out per rate from the plan and the protocols' limits; the protocol table filled

The lead's second-round decisions of 2026-12-10 (brief-SB2.md), with the lead's
correction the same morning after the research's second answer on how PCI
Express measures the smallest pulse, and the verifier's wording of two standings:

- spec/budget.py: tx_bounded_ui_pp per rate is worked out, not typed: the
  smaller of the plan's 0.100 (ALLOT, now a ceiling) and what each protocol limit
  read for the rate leaves (eye: 1 - limit - 2 Q tx_random; deterministic jitter:
  the limit; smallest pulse: 1 - limit - pulse_capture_sigmas x
  tx_adjacent_edge_random). 5 Gb/s: 0.0875, the smallest pulse binds; 2.5 Gb/s:
  0.100, the plan's own. tx_stage_ui_pp = tx_bounded - edge band (0.0175 UI at
  5 Gb/s, 0.045 at 2.5), refused by name at or below zero. Simulated line per
  case = 1 - pad_loss - tx_bounded. New assumed figures:
  tx_adjacent_edge_random_ps_rms = 0.5 ps and pulse_capture_sigmas = 5. A
  sensitivity report (stage at 5 Gb/s: 0.0225 UI at 0.3 ps, 0.005 at 1.0 ps).
- protocol_tx_limits: PCI Express 5.0 GT/s (eye 0.75, deterministic jitter
  0.15, smallest pulse 0.9, low-frequency 3.0 ps RMS) and 2.5 GT/s (eye 0.75,
  median-to-max 0.125), each with source, standing, where measured, what it
  includes and leaves out, and the standing of the de-emphasis shift's exclusion;
  USB at 5 Gb/s recorded as not binding, in words. Each limit checked by name
  with its room; the eye with the pad's loss counted reported beside it.
- pass_lines.F3.deemphasis_tolerance_db = 0.5 (read: two publishers of the Base
  2.x tables), checked against the ranges read; the output stage's gate is to
  read it from here.
- spec/targets.json regenerated. Pass-line hashes of the registered gates M, A,
  D and X unchanged.
- tests/test_budget.py: the transmit tests rewritten for all of the above (each
  of the three limits made the binding one; both sides of the pulse check;
  every refusal); the pad's loss at 0 dB under 2e-4 in six cases, growing with
  the de-emphasis.
- tests/fixtures/refusals/mutate.py: the breaks by hand of spec/budget.py
  rewritten (34); a run refuses an argument it does not know and will not start
  gates/run's tests without --with-gates-run, and prints the test modules it
  starts; tests/test_refusals_harness.py holds both. Kept runs:
  removal-run-sb2-budget.txt (58 of 58 caught) and removal-run-sb2-pad.txt
  (21 of 21 caught), each starting only tests.test_budget (and tests.test_p0a).

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```
