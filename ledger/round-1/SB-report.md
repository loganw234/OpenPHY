Saved by the lead from SB's message of 2026-12-10 (received at about 05:02 by the machine's clock), word for word, by a
script from the session's transcript. SB rebuilt the transmit budget on the lead's instruction (brief-SB.md).
Not yet read by a verifier.

# SB report: the transmit budget

## The commit
`8d07a39` on branch `spec-budget`, cut from `fbd712e`, in `C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget`. The working tree is clean. There is no remote and nothing was pushed. The commit ends with my own `Co-Authored-By: Claude Opus 5.5` line.

Files:
- new: `spec/pad.py`, `tests/test_budget.py`, `tests/fixtures/refusals/removal-run-sb-budget.txt`, `tests/fixtures/refusals/removal-run-sb-pad.txt`
- changed: `spec/budget.py`, `spec/targets.json`, `tests/fixtures/refusals/mutate.py`

I touched no gate directory, `gates/parcels.json` or PLAN.md. I set no value for `tx_stage_ui_pp` (it is `None` in the script and `null` in the targets file). The protocol-limit table is empty. The ledger entry is in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\SB.md`.

## The eight cases
Printed by `python -I spec/budget.py`:

| Rate (Gb/s) | De-emphasis | Capacitance a side | Pad loss (UI) | Edge band (UI) | Left for the stage under the old 0.100 |
|---|---|---|---|---|---|
| 2.5 | 3.5 dB | 0.484 pF | 0.0087 | 0.0550 | +0.0363 |
| 2.5 | 3.5 dB | 1.016 pF | 0.0136 | 0.0550 | +0.0314 |
| 2.5 | 6.0 dB | 0.484 pF | 0.0144 | 0.0550 | +0.0306 |
| 2.5 | 6.0 dB | 1.016 pF | 0.0224 | 0.0550 | +0.0226 |
| 5 | 3.5 dB | 0.484 pF | 0.0174 | 0.0700 | +0.0126 |
| 5 | 3.5 dB | 1.016 pF | 0.0271 | 0.0700 | +0.0029 |
| 5 | 6.0 dB | 0.484 pF | 0.0288 | 0.0700 | +0.0012 |
| 5 | 6.0 dB | 1.016 pF | 0.0447 | 0.0700 | **−0.0147** |

How the pad model compares with the earlier two:
- **5 Gb/s, top capacitance:** widths 0.972910 (3.5 dB) and 0.955269 (6 dB). That is the verifier's 0.9729 / 0.9553 to four decimals, and within 1.5e-4 of the 0.9730 / 0.9554 that the study and the gate writer read.
- **The study's table A.2:** all eight losses are within 1e-4.
- **Pattern orders 6 and 7:** they differ by at most 3e-14.
- **Moving one boundary:** a move of 0.05 or 0.07 UI on any one of the four boundaries, at either rate, costs 0.0500 / 0.0700 (to within 2e-5).

**Sampler metastability line:**
- `metastability_final_input_max_mv` = 25 − (Q(1e-13) − Q(1e-12)) × 20 = 25 − 0.3143 × 20 = **18.71 mV**.
- **Own transmitter into own receiver, no channel** (a report row, no line, ideal stage): at 5 Gb/s it uses 0.5493 and leaves 0.4507; at 2.5 Gb/s it uses 0.4742 and leaves 0.5258. The stage's own allotment still has to come off both.

## Pass-line hashes (`python -I gates/run --hash`), before and after
These are identical before and after, for both the gate directories and the pass lines:
```
M e52a24da8cb0505de18c65b7b057b87c18bb0f5ec17cae8a0210861379deed53   gate 7bd6546c...
A 93ce961d08c079e171448c077fa0fc5638b0c73580eec451245929f214a8dd06   gate 58e82416...
X c2b9c19adbd38b37e37dc8435efe9958388ae20a7465042f895129e597d92fad   gate bfea4f12...
D 3e2c50a3b94144dd27af8264d9979b5fc1977693690f9142c335296e148a7f87   gate cee4ae4d...
```
A test in `tests/test_budget.py` now compares these against `gates/parcels.json` on every run.

## Tests and deliberate breaks
- **Tests:** `test_refusals_harness`, `test_budget` and `test_p0a` together: `Ran 105 tests in 3.580s` / `OK (skipped=1)`. `test_budget` alone runs 38 tests and passes.
- **Break harness on `spec/budget.py`:** the unbroken tree passed first ("CLEAN ... Ran 94 tests ... OK (skipped=1)"). This covers every `raise` in the file (14) and 17 breaks by hand. Last line: **`31 of 31 caught`**.
- **Break harness on `spec/pad.py`:** the unbroken tree passed first ("CLEAN ... Ran 38 tests ... OK"). This covers every `raise` (8) and 13 breaks by hand. Last line: **`21 of 21 caught`**.

Both runs used one worker, on the desktop. Their output is kept in `tests/fixtures/refusals/removal-run-sb-*.txt`.

One mishap on the way: my first harness run filtered by the text `spec/budget.py`. That also matched a `gates/run` break whose message names `spec/budget.py`, so gates/run's long tests started on the desktop. I stopped it after about 4 minutes, confirmed its four recorded processes were gone, and deleted its temporary copy. I then added a `--file` filter to the harness and used that.

## Text for PLAN.md
> **The transmit budget (2026-12-10, the lead's decisions after the study BQ and its verifier).** The 0.100 UI given to the transmitter whole, which made the output stage's line 0.9 UI everywhere, is withdrawn. It had never been checked against the pad. At 5 Gb/s, 6 dB and the top capacitance, an ideal source loses 0.0447 UI to the pad network alone. With the clock spacing that is 0.0947 of the 0.100, which leaves a real stage about 1 ps, and nothing once the duty error is counted.
>
> The line is now worked out for each rate, de-emphasis and end of the capacitance range: 1 UI, less the pad's loss to an ideal source, less the band every clock edge lies in, less an allotment for the stage itself.
> - The pad's loss comes from `spec/pad.py`, an exact model of the circuit held to two earlier independent models.
> - The edge band is the rate's phase spacing plus a duty-cycle range of 0.020 UI: 0.07 at 5 Gb/s and 0.055 at 2.5 Gb/s.
> - Clock errors are applied to the edges inside that band, never added to a result.
>
> The stage's allotment has no value until the protocols' transmit limits are read and a stage is studied at 5 Gb/s. Until then the output stage's width lines are absent and its gate cannot judge, so "try 5 Gb/s" is not yet judged. A table for the protocols' own transmit limits is in place and empty.
>
> The receive closure is unchanged, because a receiver is held to the protocol's own test stimulus. A report row shows our transmitter into our receiver with no channel.
>
> On the sampler side, the 50 mV smallest input is stated as the eye at the sampling instant at the link's error ratio. The metastability allotment becomes a line on the smallest input the sampler must still resolve in time: 18.71 mV, from an assumed noise scale of 20 mV that the link model owes a bound on. The edge sampler gets no such line.

## Where the brief did not fit the script as I found it
1. **Where the capacitance sits.** `spec/targets.json` gives the pad network's values but not where the capacitance sits. I put it at the die, between the source resistance and the bond wire, as the F3 draft gate, the study and the verifier all do, and wrote that into `pad_model.topology`.
2. **Lines at both ends of the capacitance range.** `pad_model.about` said F3 is held at the top capacitance and only reports the bottom. Decision 1 gives a line at each end, so I rewrote that sentence.
3. **The F3 draft gate will crash, not stop by name.** In `OpenPHY-parcels/gate-F3` at `aeaaed7`, `check.py` lines 511 and 515 read `lines["eye_width_min_ui_simulated"]` directly. With the line now absent it would crash rather than stop by name. It also reads `applied_phase_spacing_ui_pp` as a single number, which is now a per-rate table (0.05 / 0.035; before, it applied the D=1 figure at both rates). The gate's writer has to change both.
4. **Protocol limits while the stage has no value.** Decision 4 compares a case's eye width at the error ratio, but there is no such width while the stage is unset. I compare the width an ideal stage would give, so a limit that even an ideal stage cannot meet still stops the script.
5. **Where the 20 mV noise scale lives.** I put it among the allotments (standing "allotted"), and its text says it is the lead's assumption. If you want it standing as "assumed" instead, it moves to the assumptions table.
6. **Pattern.** My pattern repeats an odd-length de Bruijn sequence four times, so every bit history meets each of the four boundaries. The two earlier models each use one order-7 sequence. With no clock error the widths are identical.
7. **Where the tests went.** The budget's existing tests are in `tests/test_p0a.py`. Mine are in a new `tests/test_budget.py`.
8. **Changes to the break harness.** It had no entries for `spec/`, so I added `spec/budget.py` and `spec/pad.py`. Its first run with nothing broken now runs only the tests of the files that have breaks in that run (before, it ran gates/run's long tests every time). I also added the `--file` filter.
9. **Importing pad.py.** `budget.py` run as `python -I spec/budget.py` puts the tree's root on its import path itself, because `-I` leaves the script's directory off.

## What is unverified
- Whether a real pad and package match this topology. It is the D16 stand-in, not a design.
- The F3 draft gate was not run against the new targets file.
- `tests/test_run.py` and `tests/test_refusals_run.py` (gates/run's long tests) were not run, under the desktop rules. Neither was a full `python -I gates/run`, nor any of the registered gates (I checked only their hashes).
- How the formulas behave once `tx_stage_ui_pp` or a protocol limit is set is shown only with test values (0.01, 0.74 and so on), never with real figures.
