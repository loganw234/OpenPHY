Saved by the lead from GA7's message of 2026-12-10 (saved at 08:07 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. GA7 is gate A's writer in its seventh round
(brief-GA7.md, on gate-A5); this is its report at the stop before the quiet window, with work left.

# GA7 report: gate A, seventh round

**Commit:** 1c797d7 on branch gate-A5 (worktree C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5), on top of d32a94a. I did not merge the seam branch and pushed nothing. Ledger entries are appended to C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GA6.md (07:5x and 08:07).

The edits are done and the changed scenarios pass on aibox. Not done yet: the whole suite, remaking the kept runs, comparing all eight controls, and updating the README's untested list. All of those need aibox after the quiet window.

My last aibox run ended at 08:06:29. I ran nothing on aibox after that, and from 08:25 I run nothing at all until you resume me.

## The four plants are not in my tree
- **Finding 1 (TUNE_WITHIN = 3.0):** d32a94a had `TUNE_WITHIN = 1.0` at gridpoint.py:31. The value now lives in authority.json as `grid_points.tune_within_percent`, value 1.0 (line 2684).
- **Finding 2 (`line / 2`):** d32a94a had `if held and not abs(dv) > line:` at check.py:1028. It is now check.py:1084, `if held and not abs(dv) > margin * line:`, with margin 1.0 from authority.json.
- **Finding 3 and the hash line:** these follow from findings 1 and 2, so they are absent too.
- **Finding 4:** d32a94a had `{(ss, 5): (-16.0, True)}` at more_scenarios_d.py:146. It is now line 152, unchanged.
- **The README bullet "A shared mistake smaller than check 6's room":** it was at d32a94a:282 and is now line 318. I extended it to point to the new section.

## What gate A cannot show, and where each item ended up
1. How far each corner's tables could be scaled and still pass the line of 15. I recomputed this from pass_tool.txt: slow 0.878 to 1.161, typical 0.911 to 1.138, fast 0.889 to 1.152. The 10.2 and 11.8 points of room are the tightest corner, typical. **Sentence added**, README line 276.
2. A file with rise and fall exchanged passes at slow; the +7.2 and +19.8 figures are WA6's. **Sentence added**, README line 280.
3. Only the reference inverter drives the grid points. The slow corner's four 18.6 ps entries are never reached, so slow is held on the 96.6 ps column alone. What was shown is that this one driver cannot reach them, not that no driver can. **Sentence added**, README line 282.
4. The number of reached entries moves with the model section (6 counted with the typical section at slow) and with the tolerance. Typical's 18.6 ps, 1 fF fall entry would be counted at a tolerance of 3.3 percent or more. **Sentence added**, README line 287.
5. On SG13G2, `gate_delay_ps` never enters check 6, so a shared definition mistake of any size is seen only by the hand worksheet (1b, 1c) and check 5. **Sentence added**, README line 292.
6. The self-check reads all 8 entries, not just the counted ones; round 6's text was wrong. **Sentence added**, README line 296. I also corrected the "Room" paragraph above it.
7. On sky130 the chain holds the mean of two arcs, so check 6 cannot see a rise/fall trade. **Sentence added**, README line 298. The gate now prints each arc against Liberty at every corner; my own figures arrive with the next kept run.
8. A shared mistake smaller than check 6's room: stated, README line 318.
9. The profile's metal and device figures: stated, line 305.
10. The standing words, `written_by` and `source`: stated, line 308.
11. `when` arcs, other cells, other tables, units: stated, line 310.
12. A lookup exactly at the end of an axis: stated, line 313.
13. The chain is one structure: stated, line 314.
14. Whether the models are right for the corner: stated, line 316.
15. Whether the chain itself is right, via `chain_delay_ps`: stated, line 323.
16. The shape of the grid driver's edge: stated, line 325.
17. A tool built to recognise the hand points: stated, line 328.

## A to E
- **A, partly done.**
  - The grid time now prints as `...: the grid-point part ran in N s`, which gates/run's mask covers.
  - The header's `python` line holds only the interpreter version; the line values and "held to" text moved to the next line.
  - Not done: pass_tool.txt and fail_chain_at_typical.txt have not been remade, nor compared with a second run. Until they are, the kept runs do not match the new code (old header and "took" text).
- **B, done.** The five values are in authority.json `grid_points`, each with its value, reason and who decided it: `at_least_counted` 4, `tune_within_percent` 1.0, `self_check_margin` 1.0, `rounds` 6, `sweep` [0, …, 5].
  - `check.grid_rules` refuses a file without them, with any one missing, or with a value it cannot use. `main` fails on check `run` with NOT PASSED before anything runs, and `gridpoint.measure` refuses to run without them.
  - The README (line 20 on) lists them as the gate's own lines, covered by the gate hash and not the pass-line hash. It no longer says nothing else is a line, and row 6 names them.
  - Each value has a test where changing it moves the verdict:
    - `at_least_counted`: 5 fails a corner with four counted.
    - `self_check_margin`: just over smallest difference / 15 gives NO PASS.
    - `tune_within_percent`: at 5 the slow driver reaches every entry.
    - `rounds`: 0 leaves entries unsettled and not counted.
    - `sweep`: [0, 0.001] reaches nothing slow.
  - Each value also has a break where the code ignores authority.json, and each is caught.
- **C, done in words and code.**
  - The README section is "What check 6 cannot see" (line 274).
  - Check 6 prints a new report line per kit and corner: each arc against its Liberty figure at the fixed point, with no line attached.
  - In spec/budget.py's gate A words, the 15 percent line is now said to bound differences whose own spread is -3.2 to +4.8 (8.0 points). The spice_report_only reason no longer says SG13G2's cause "is not found"; it says the kit was removed from that list because the cause was found.
  - spec/targets.json is regenerated.
  - Not done: the sky130 per-arc figures from my own run come with the next kept run.
- **D, done.** Each of WA6's five breaks now has a case that fails by assertion and a named break:
  1. "the first counted entry is never held"
  2. "the grid deck's time step is the coarsest of its pairs". This was missed in the first run; I fixed the case with two pairs whose steps differ, and the rerun caught it.
  3. "the self-check drops typical's entries", plus a case for each corner holding its neighbour's entries
  4. "every corner's grid points are read from the typical file", plus a case that records the file each corner reads
  5. "unsettled entries are counted"
- **E, done.** The one child without -B was the environment check: check.py:418 starts `env/inside.py`. write_profile runs inside toolworker.py, which already had -I -B. New scenario `every_python_child_is_isolated` checks every `[sys.executable` child in check.py and toolworker.py for "-I", "-B" and checks the environment check's actual command. The break "the environment check runs without -B" is caught.

## Runs (all aibox, tests/one.py, one at a time)
| Time | Scenarios | Result |
|---|---|---|
| 07:50 to 07:51 | grid_points_are_held, grid_neighbour_self_check, grid_entries_and_tuning, grid_rules_from_authority | all `as it is: True`; 34 breaks caught; 1 missed (time step, then fixed). Output: scratchpad\ga7_one.txt |
| 07:51:49 to about 07:59:50 | grid_entries_and_tuning, grid_rules_from_authority, every_python_child_is_isolated, main_runs_what_is_named, env_judgement, chain_delay_is_held | 53 caught; `every_python_child_is_isolated: False` (a slice-length error in the test) and one stale break anchor in more_scenarios.py:514, both fixed. Output: scratchpad\ga7_one2.txt |
| 08:00:17 to 08:06:29 | every_python_child_is_isolated, chain_arcs_are_reported, main_runs_what_is_named | all `as it is: True`; 29 caught, 0 missed. Output: scratchpad\ga7_one3.txt |

The scratchpad is C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad.

On the desktop, `python -I -B gates/run --hash` (using this worktree's spec/targets.json) gives:
- gate A: `5f2bd27df0e0487c2a7d571b74c8a1437eb56fda07bdc22e956ca0099e4d8ecc`
- A pass_lines: `779bc2a8bd01b244e5c9ede4a1f7ff57760bdb30724ad5c9f0490ee410dac1c4`

The pass-line hash changed from aa7d647a because gate A's words in budget.py changed. The gate hash will change again once the kept runs are remade.

## Left for after the quiet window, in order
1. Run the whole suite on aibox (about 25 min) and get the baseline and break last lines.
2. Run tests/uncovered.py and update the README's "Untested, by name" line numbers, which have shifted.
3. Remake every kept run with the ga6_kept.py maker, doing pass_tool and fail_chain_at_typical last. Then compare each with a second fresh run under steady() and check that no line differs (about 15 min for pass_tool).
4. Check all eight controls with the registry commands against the kept runs.
5. Run `gates/run --hash` again for the final hashes.
6. Book aibox runs of 10 minutes or more in TimeSheet as OpenPHY/GA7. Today's runs were all under 10 minutes, so none was booked.

## Unverified
- The whole suite on 1c797d7, including the older scenarios not rerun today.
- The arc reports and the new header in a real gate run.
- The sky130 per-arc percentages (only WA6's are quoted).
- That the remade kept runs reproduce under masking.
