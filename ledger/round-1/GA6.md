# GA6: gate A, round 6 (ledger)

## 2026-12-10 04:57:31 -0700 | Started; worktree checked; first probe of the grid-point part on aibox

Worktree C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5 at 396cb46, git status empty (checked 04:51).
Read: brief-gates-common, brief-machines-2, brief-GA6, SL-report, VSL-report, GA5-report, lead.md from 04:25 on,
the gate's README and check.py, spicechain, libref, sim/spice, sim/kits, spec/budget (A), profile.py, the schema,
gates/run (run_one runs a control as `python3 -I -B CMD` from the root, inside env/run), SL's interp.py and shape.py.
Written so far: sim/chain.py (spicechain.py's text, moved), libref thresholds and grid_cell, gridpoint.py (driver
of the reference inverter, its load tuned to the entry's slew within 1 percent, ideal load, the file's thresholds).
Probe started on aibox (ga6_probe.py at the root, not committed): SG13G2's thresholds, the chain at full precision,
the grid-point part with its wall time.
Measured: nothing yet. Believed: nothing yet. For: items 2 and 3.

## 2026-12-10 05:20:16 -0700 | Grid-point figures for the three kits; stubs and profiles carry chain_delay_ps; new scenarios

Probe (ga6_probe.py, aibox, one thread) finished. Thresholds: SG13G2 and sky130 50/50, slew 20-80, derate 1;
gf180mcuD 50/50, slew 30-70, derate 0.5. Chains (twolevel, full precision, ps): SG13G2 111.6315 / 71.5017 / 47.71175
(Liberty 96.682 / 61.388 / 40.810); sky130 142.5395 / 73.21615 / 47.0551; gf180 251.4355 / 144.7805 / 97.00865.
Grid points: SG13G2 slow 4 of 8 counted (-1.27 to +0.94), typical 7 (-3.23 to +4.80), fast 8 (-2.09 to +2.27): within
15 at every corner. sky130 -33.5 to +29.7 (rise slow, fall fast at every corner); gf180 -17.2 to -1.0. Wall time of the
grid part: SG13G2 about 200 s, sky130 about 275 s, gf180 about 33 s: about 8.5 minutes for the three kits, under the
brief's 10, so it is the default and the lead need not be asked.
spec/budget.py rests_on finished with these figures and the verifier's 111.64 / 71.507; targets.json regenerated.
Stubs: stubs/chain_delay_ps.json, every write_profile.py writes chain_delay_ps; profiles and profiles_speaks rewritten
in env/run; new stub fail_chain_at_typical with profiles_chain_at_typical. Scenarios in more_scenarios_d.py.
Measured: the figures above (probe output in my scratchpad). Believed: the gate's run gives the same (same code).
For: items 2, 3, 5, 6.

## 2026-12-10 05:44:28 -0700 | Kept runs remade as gates/run runs a control; the passing stub passes; both new controls fail as they must

Every kept run made by a launcher that does what gates/run's run_one does: env/run -- python3 -I -B CMD from the root,
output and error together (scratchpad ga6_kept.py). pass_tool: GATE A: PASSED, 107 passed, 0 failed, 52 reports, 674 s;
the grid-point part 199 s (SG13G2) + 282 s (sky130) + 35 s (gf180) = 516 s, under the 10 minutes. SG13G2 grid: slow 4 of
8 counted, worst -1.3 (the slow range is -1.27 to +0.99; my 05:20 entry said +0.94, which is the rise entry: the fall
entry at 96.6 ps, 23.4 fF is +0.99), typical 7 of 8 worst +4.8, fast 8 of 8 worst +2.3; neighbour self-check smallest
24.2 percent. Chain against gate_delay_ps: SG13G2 1.155 / 1.165 / 1.169, sky130 1.037 / 0.912 / 0.866, gf180 0.576 /
0.584 / 0.598. fail_chain_at_typical (--only env,4a,4b,4c,6): NOT PASSED, exactly three FAILs, the chain_delay_ps line at
each kit's slow corner (-35.9, -48.6, -42.4 percent). Control (ii) as a test: FAIL at slow (+36.2 to +39.4 percent at the 4
counted entries) and NO PASS (smallest difference 0.0). The six other failing stubs: NOT PASSED each, outputs changed only
in the header line (the new SPICE lines), 4b's wording (chain delays), the time; fail_reads_the_gate also now names
"opened libref.py" (the gate writes no compiled file any more, so the stub's import reads the source).
Measured: all of the above. Believed: nothing beyond. For: items 2, 4, 5, 7.

## 2026-12-10 05:59:02 -0700 | First full test run failed on two anchors; fixed; rerunning. uncovered.py run; kept-run comparison shown

Full tests (aibox, 1483 s): baseline 56 of 56, but two old breaks failed as "anchor": their text now occurs twice
(check.py's corner line is also in check_6_grid; libref's template refusal is also in grid_cell). Both anchors were
lengthened by the line before or after; one.py on deck_corner_is_the_gates and own_reader_is_loud: both hold, 16 of 16
caught. Full run started again. uncovered.py --lines on this tree: 39 lines not run (check.py 18, libref 2, gridpoint 6,
toolworker 12, sim/chain 1); README's list now matches it. fail_reads_the_gate run a second time by the launcher and
compared with its kept file by gates/run's own steady(): the same, line for line. A stray GATE_A_VERDICT.txt at the root
was mine (fail_speaks' write_profile run with the root as working directory by my profile script); removed.
Measured: the above. For: items 6, 7.

## 2026-12-10 06:24:35 -0700 | Final report: gate A round 6 (commit d32a94a)

Commit d32a94a on gate-A5. Gate hash A 943e4a7b80d5ad3f7b15aad88432da23c737a956da013b98f577a8c967e4293c; pass-lines hash A
aa7d647a8e5011f14683a1bae6c2f5d0345f7a5f0dd3e2a8e6d65f2b6124d0a9 (for gates/parcels.json, the lead's).
pass_tool: GATE A: PASSED (107 passed, 0 failed, 52 reports, 674 s). SG13G2 at the grid points: 19 of 24 counted, worst
slow -1.3, typical +4.8, fast +2.3; neighbour self-check 24.2. Others (reports): sky130 +29.7 / -22.1 / -33.5; gf180 -17.2 /
-8.3 / -8.7. Chain/gate_delay_ps: SG13G2 1.155 1.165 1.169; sky130 1.037 0.912 0.866; gf180 0.576 0.584 0.598.
chain_delay_ps +0.000 at all nine. Grid wall time 516 s. fail_chain_at_typical: NOT PASSED (3 FAILs at slow);
control (ii) as a test: FAIL +36.2 to +39.4 and NO PASS. Six old failing stubs: NOT PASSED. Tests: Ran 8, OK; 56 of
56 scenarios, 326 of 326 breaks, 0 skipped, exit 0. test_p0a 67 OK, test_chain 4 OK. uncovered.py: 39 lines, README
matches. fail_reads_the_gate kept run equals a second run by gates/run's steady().
Did not fit: test_chain.py is in root tests/; stubs keep chain figures in stubs/chain_delay_ps.json; the new stub runs on
env,4a,4b,4c,6; budget.py's spice_report_only reason still says SG13G2's cause is not found (lead's text, left).
Unverified: the whole gates/run; the long-tail mechanism; fast corner beyond SL's runs; why the trace misses the
audit hook; sky130's arcs at the grid points. Booking B1002 released 06:23. No run of mine is going.
Measured: all figures above. Believed: as marked. For: the lead.

## 2026-12-10 07:51:22 -0700 | GA7 (round 7) started: brief-GA7 and WA6-report read; edits for A, B, C, D, E

Plants checked on my tree (absent): gridpoint.py had TUNE_WITHIN = 1.0 at line 31 of d32a94a (now authority.json
grid_points.tune_within_percent 1.0); check.py line 1028 of d32a94a "> line" (now "> margin * line", margin 1.0 from
authority); more_scenarios_d.py line 146 of d32a94a "(-16.0, True)"; README line 282 of d32a94a "A shared mistake smaller".
Edits: the grid time printed as " ran in N s"; the python line carries only the interpreter; env/inside.py started with -B
(the child without -B was the environment check, check.py line 418; write_profile runs inside toolworker.py, which is
started with -I -B); grid rules moved to authority.json and refused when absent; per-arc chain reports; README "What check
6 cannot see"; budget.py gate A words (spread -3.2 to +4.8; the "not found" reason corrected); targets.json regenerated.
New scenarios: every_python_child_is_isolated, grid_rules_from_authority; cases and breaks for WA6's five.
A one.py run of the changed scenarios is going on aibox (started 07:50).
Measured: nothing new yet. For: GA7 A to E.

## 2026-12-10 08:06:44 -0700 | GA7 committed 1c797d7 on gate-A5 (on d32a94a); kept runs and the whole suite wait for the quiet window to end

Runs on aibox (tests/one.py, one at a time, all ended by 08:06:29): 07:50 grid_points_are_held, grid_neighbour_self_check,
grid_entries_and_tuning, grid_rules_from_authority: all True, one break missed (the time-step break; case fixed);
07:51:49-07:59 grid_entries_and_tuning, grid_rules_from_authority, every_python_child_is_isolated (False: a slice
length in the test), main_runs_what_is_named (one break anchor stale), env_judgement, chain_delay_is_held: 53 caught;
08:00:17-08:06:29 every_python_child_is_isolated, chain_arcs_are_reported, main_runs_what_is_named: all True, 29 caught,
none missed. Scale range from pass_tool.txt (line 15): slow 0.8782-1.1615, typical 0.9113-1.1384, fast 0.8893-1.1519.
Measured: the scenario runs above. Believed: the whole suite passes on 1c797d7 (not run yet).
For: GA7; left: whole suite, uncovered.py and README untested list, kept runs remade (pass_tool and fail_chain_at_typical
last, each compared with a second run), eight controls against kept runs, gates/run --hash.

## 2026-12-10 12:52:08 -0700 | GA7 complete: 1274269 on gate-A5 (on 412a2ec); suite 345 of 345, eight controls as they must and as kept

Measured (aibox, read from the outputs): whole suite 09:57:49-10:22:03 (1453 s) and again 10:29:59-10:57:50 as the
tests kept run (1671 s) after closing a file the new scenario left open: baseline 59 of 59, breaks 345 of 345 caught,
0 skipped, Ran 8 tests, OK, exit 0. uncovered.py --lines 10:22:46-10:29:30: 39 lines not run (21 check.py, 2 libref,
3 gridpoint, 12 toolworker, 1 sim/chain); README's Untested list renumbered. Per-arc figures computed on aibox 09:57
and printed by the new pass_tool.txt: sky130 rising +13.9, +0.6, -3.6; falling -7.1, -20.4, -27.9 (slow, typical, fast).
Kept runs remade 10:29-11:44, compared with a second run 11:06-11:13 and 11:44-12:14: all the same after steady().
gates/run --controls=A --jobs 1 --no-tests 12:14:47-12:51:45, 2218 s: all eight controls give their verdict and match
their kept runs; 2 FAILED, the registry's two hashes for A (expected until the seam registers them).
gates/run --hash: A 96d60a57...d557e, A pass_lines 779bc2a8...dac1c4 (spec/targets.json of the worktree).
Bookings B1048, B1054, B1057, B1093 released 12:51. Believed: nothing open. For: GA7.

## 2026-12-10 14:30:42 -0700 | GA8 (round 8) started: brief-GA8 and WA7-report read; worktree at 1274269, clean

Plan: A (non-finite figures fail by construction; every comparison listed), B (tests/room.py: per-corner ranges of the
whole gate, exchange at each corner, slow column), C (tests that hold their names), D (five values: refusals and
history), E (limits stated), F (text), G (kept runs as needed, batched runs through the start gate as GA8).
Measured: nothing yet. For: GA8.

## 2026-12-10 14:58:05 -0700 | GA8 first batch on aibox: room.py figures; 19 of 20 named scenarios hold; one break missed

Measured (aibox, start gate slot about 14:41, read from ga8_run1.txt): room.py exit 0: as pinned PASSES (smallest
self-check -24.21, slow 4 counted worst -1.27, typical 7 worst +4.81, fast 8 worst +2.27); f range of the whole gate slow
0.8782-1.1615, typical 0.9114-1.1384, fast 0.8893-1.1215 (grid alone 1.1519); exchange: slow passes +7.14, typical FAILS
+19.94, fast passes +13.15; slow 18.6 ps column passes for g 0.001-0.543 and 0.861-100, the 79 failing points the
self-check alone. one.py exit 1 at 14:56: grid_entries_and_tuning did not hold as it is (18 breaks no baseline); the break
"the self-check passes over a difference that is not a number" missed (the NaN was first in the list, so it could not
show). Believed: the time-step case picked three entries two of whose own steps are equal (both 18.6/50); fixed to pick
three distinct ones; the NaN moved to second place. A throwaway tests/_diag8.py prints the steps (not to be committed).
For: GA8.

## 2026-12-10 15:25:18 -0700 | GA8 complete: 22daaba on gate-A5 (on 1274269); touched scenarios hold and catch every break; baseline 61 of 61

Measured (aibox, read from ga8_run2.txt and ga8_run3.txt): second batch 14:59:39-15:00:25: own steps of slow entries
0.372 (all four 18.6 ps), 1.11, 1.09, 1.93: the time-step case had two equal; after the fix grid_entries_and_tuning and
grid_neighbour_self_check hold, 27 caught, none missed. Final batch 15:01:23-15:21:48 (start gate 15:02:31): harness
holds 61 scenarios and 376 breaks; room.py exit 0 (same figures); one.py on 20 named scenarios: all True, 179 caught, none
missed, exit 0; unittest -k test_1/test_harness/test_the_two/test_control_copies: Ran 5 tests, OK, baseline 61 of 61, 0
skipped; fail_clamp run fresh (68 passed, 24 failed, NOT PASSED) is the same as controls/fail_clamp.txt after steady (103
lines). The README counts were edited after that tree was sent, so the hash was taken again on the commit 15:22:07-15:25:09:
A d2edeeef2b189ee3617084e8cf3f08b530f78134b2fb94de04c0fe3910fa9e6b, A pass_lines 779bc2a8...410dac1c4 (unchanged).
No kept run remade: no printed line changed for a finite figure (diff of the say/emit lines). Booking B1118 released.
Believed: the other seven controls match their kept runs (not run this round). For: GA8; the whole suite is the lead's.
