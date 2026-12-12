Saved by the lead from GA6's message of 2026-12-10 (saved at 06:25 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. GA6 is the writer (Opus) of gate A's sixth
round. Not yet read against its tree when saved.

# GA6 report: gate A round 6

**Commit:** `d32a94a` on branch gate-A5 (worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5`). The working tree is clean, nothing was pushed, and no remote was added.
**Gate hash** (`python -I gates/run --hash`): A `943e4a7b80d5ad3f7b15aad88432da23c737a956da013b98f577a8c967e4293c`
**Pass-lines hash:** A `aa7d647a8e5011f14683a1bae6c2f5d0345f7a5f0dd3e2a8e6d65f2b6124d0a9`
These go into `gates/parcels.json`, which is not my file to change.

## Result

On the passing stub the gate says `GATE A: PASSED`: 107 passed, 0 failed, 52 reports, 674 s. SG13G2 is held at its grid points at the plan's 15 and is inside the line at every corner. No line was tuned.

## SG13G2 grid points (24 entries; 19 counted)

| corner | arc | slew / load | table ps | SPICE ps | off | counted? |
|---|---|---|---|---|---|---|
| slow | rise | 18.6 / 1 | 28.213 | – | – | no: the driver's fastest edge is 20.87 |
| slow | rise | 18.6 / 23.4 | 128.12 | – | – | no: fastest edge 20.72 |
| slow | rise | 96.6 / 1 | 55.53 | 55.528 | -0.0 | yes |
| slow | rise | 96.6 / 23.4 | 172.19 | 173.81 | +0.9 | yes |
| slow | fall | 18.6 / 1 | 27.629 | – | – | no: fastest edge 28.01 |
| slow | fall | 18.6 / 23.4 | 112.74 | – | – | no: fastest edge 26.51 |
| slow | fall | 96.6 / 1 | 54.741 | 54.044 | -1.3 | yes |
| slow | fall | 96.6 / 23.4 | 162.22 | 163.83 | +1.0 | yes |
| typical | rise | 18.6 / 1 | 20.565 | 21.553 | +4.8 | yes |
| typical | rise | 18.6 / 23.4 | 84.897 | 86.538 | +1.9 | yes |
| typical | rise | 96.6 / 1 | 39.833 | 39.264 | -1.4 | yes |
| typical | rise | 96.6 / 23.4 | 127.38 | 126.82 | -0.4 | yes |
| typical | fall | 18.6 / 1 | 19.884 | – | – | no: fastest edge 19.21 |
| typical | fall | 18.6 / 23.4 | 72.148 | 74.361 | +3.1 | yes |
| typical | fall | 96.6 / 1 | 39.684 | 38.401 | -3.2 | yes |
| typical | fall | 96.6 / 23.4 | 117.85 | 117.26 | -0.5 | yes |
| fast | rise | all four | | | +1.4, +1.8, -2.1, -0.8 | yes |
| fast | fall | all four | | | +1.1, +2.3, -2.0, -1.1 | yes |

- Worst counted entry per corner: slow -1.3, typical +4.8, fast +2.3.
- The driver's edge came within 0.23, 0.92 and 0.31 percent of each entry's slew.
- At least 4 entries are counted at every corner (4, 7 and 8).
- Slow has exactly 4 counted, the minimum. One more entry out of reach there would make that corner FAIL.

## Worst grid-point figures on the other kits

These are printed only; no line holds them.

| kit | slow | typical | fast | entries counted |
|---|---|---|---|---|
| sky130A | +29.7 | -22.1 | -33.5 | 8 of 8 at every corner |
| gf180mcuD | -17.2 | -8.3 | -8.7 | 8 of 8 at every corner |

On sky130 the rising output is slow and the falling output fast at every corner. Its chain does not show this. I think the chain's average of a rising and a falling stage hides it, but I have not measured that.

## Neighbour self-check (smallest difference of a neighbouring corner's table at the entries)

| kit | smallest difference | where |
|---|---|---|
| SG13G2 | 24.2 percent | fast file's cell_fall at 96.6 ps, 23.4 fF against typical |
| sky130A | 18.8 percent | reported |
| gf180mcuD | 22.5 percent | reported |

All three are above 15, so SG13G2 gets no NO PASS.

## Chain against gate_delay_ps (ratio)

| kit | slow | typical | fast | how it is used |
|---|---|---|---|---|
| SG13G2 | 1.155 | 1.165 | 1.169 | reported, with its cause |
| sky130A | 1.037 | 0.912 | 0.866 | held at 15, PASS; neighbour effect 34.7 |
| gf180mcuD | 0.576 | 0.584 | 0.598 | reported |

The profile's `chain_delay_ps` matches the gate's chain to +0.000 percent at all 9 corners (line 1.0).

## Grid-point wall time on aibox

199 s (SG13G2) + 282 s (sky130) + 35 s (gf180) = 516 s, about 8.6 minutes. That is under the 10 minutes you set, so it runs by default and I did not need to ask you first. A whole passing run takes 674 s.

## Kept runs

Each was made as `gates/run` runs a control: `env/run -- python3 -I -B <command>` from the root, output and error together.

| kept run | last line | other lines |
|---|---|---|
| pass_tool.txt | `GATE A: PASSED` | 107 passed, 0 failed, 52 reports, in 674 s |
| fail_axes_file_order.txt | `GATE A: NOT PASSED` | 89 passed, 3 failed |
| fail_clamp.txt | `GATE A: NOT PASSED` | 68 passed, 24 failed |
| fail_speaks.txt | `GATE A: NOT PASSED` | |
| fail_vague_refusal.txt | `GATE A: NOT PASSED` | |
| fail_any_pin.txt | `GATE A: NOT PASSED` | |
| fail_reads_the_gate.txt | `GATE A: NOT PASSED` | |
| fail_chain_at_typical.txt (new) | `GATE A: NOT PASSED` | 23 passed, 3 failed, in 748 s |
| fail_typical_as_slow.txt (new; a test's output) | `FAIL 6 ihp-sg13g2: NO PASS: the line of 15 percent cannot tell a corner's table from its neighbour's at the grid points (smallest difference 0.0 percent)` | the unittest result is OK |
| tests.txt | `exit 0` | |

- **fail_chain_at_typical:** exactly 3 FAILs, each the `chain_delay_ps` line at a kit's slow corner: -35.9, -48.6 and -42.4 percent.
- **fail_typical_as_slow:** the slow corner FAILs at +36.2 to +39.4 percent.
- **Why every old kept run was remade:** the header line now names the new SPICE lines, 4b's PASS text now mentions the chain delays, and the times changed.
- **fail_reads_the_gate also changed:** it now names "opened libref.py". The gate no longer writes compiled files, so the stub's import reads the source.
- **fail_reads_the_gate matches what `gates/run` compares:** I ran it a second time and compared it with its kept file using `gates/run`'s own `steady()`. They are the same line for line.
- **Not checked yet:** I did not run the whole `python -I gates/run` command.

## Tests

| suite | result |
|---|---|
| Gate tests (`controls/tests.txt`) | Ran 8 tests in 1450.8 s, OK; 56 of 56 scenarios hold; 326 of 326 breaks caught; 0 skipped; `exit 0` |
| `tests/test_p0a.py` (desktop) | Ran 67 tests, OK (skipped=1), including 12 new `ChainDelay` tests |
| `tests/test_chain.py` (desktop) | Ran 4 tests, OK |
| `uncovered.py --lines` | 39 lines not run: 18 in check.py, 2 in libref.py, 6 in gridpoint.py, 12 in toolworker.py, 1 in sim/chain.py. The README's "Untested, by name" list now matches it. |

The first full test run failed with exit 1: two old breaks no longer had unique anchor text, because the new code repeats those lines. I made both anchors longer, and the second run passed.

## New lines, refusals and their catching breaks

All passed on the gate as it is first. The new scenarios are in `tools/profile/gate/tests/more_scenarios_d.py`.

| scenario | what it covers | breaks |
|---|---|---|
| `chain_delay_is_held` | the chain-delay comparison | 6 |
| `grid_points_are_held` | the grid-point line, the 4-counted rule, unreached entries | 8 |
| `grid_neighbour_self_check` | the neighbour self-check | 5 |
| `grid_entries_and_tuning` | `gridpoint.py`, against a stand-in simulator | 11 |
| `libref_thresholds_and_grid_cell` | the file's thresholds and the table cell | 6 |
| `gate_writes_no_compiled_file` | the gate writing nothing into its own directory | 1 |
| `profile_contract` (existing) | 5 new `chain_delay_ps` cases | 5 |
| `pass_lines_are_read_whole` (existing) | unknown comparison, kit in both, the withdrawn by-kit key | (in the 326) |
| `main_runs_what_is_named` (existing) | updated for the new lines | (in the 326) |

## Registry entry for the new control

For `gates/parcels.json`, which is your file:

```json
{
  "name": "failing stub: a profile that gives the typical corner's chain delay at slow",
  "command": ["tools/profile/gate/check.py", "--tool", "tools/profile/gate/stubs/fail_chain_at_typical",
              "--profiles", "tools/profile/gate/stubs/profiles_chain_at_typical", "--only", "env,4a,4b,4c,6"],
  "must": "fail",
  "kept": "tools/profile/gate/controls/fail_chain_at_typical.txt"
}
```

Control (ii) cannot be registered. It is the test `test_control_ii_the_typical_file_handed_over_as_slow`, because the gate has no option to swap one of its authority files. `gates/run` reaches it only through the gate's tests, and its kept output is in `controls/fail_typical_as_slow.txt`.

## Where the brief did not fit, and what I did

- **Tests for `sim/chain.py`** are in `tests/test_chain.py` at the root, next to `test_p0a.py`. They are not under `sim/`.
- **Stubs' `chain_delay_ps`** come from a kept figure file, `stubs/chain_delay_ps.json`, holding the gate's chain at full precision. The stubs do not run SPICE.
- **New failing stub's checks:** it runs on `env,4a,4b,4c,6`, not the full set.
- **"Fewer than 4 counted at a corner = FAIL":** I applied this to the `grid_points` kit only. Every other kit gets a report.
- **Stale reason text:** the `spice_report_only` reason in `spec/budget.py` still says SG13G2's cause "is not found". It is your text, so I left it. It should be changed.
- **Driver for the 18.6 ps entries:** at slow, and for one typical entry, the reference inverter as driver cannot make an edge that fast. I count those entries as not reached, as the brief says. That leaves slow at exactly 4 counted.

## Not verified

- The whole `gates/run` command was not run.
- Whether the long edge tails come from the real loads (only believed), and how the fast corner compares beyond SL's runs. The gate's grid-point figures at fast are my measurement alone.
- Why the coverage trace does not see `toolworker`'s audit hook run.
- Why sky130's arcs are off at the grid points.

The aibox booking B1002 is released. No run of mine is still going, and every run ended before 08:25.

## Files

- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5\tools\profile\gate\README.md`
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5\tools\profile\gate\check.py`
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5\tools\profile\gate\gridpoint.py`
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5\sim\chain.py`
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5\tools\profile\gate\controls\pass_tool.txt`
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5\tools\profile\gate\controls\tests.txt`
- `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GA6.md` (ledger; this report is its last entry)
