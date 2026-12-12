## 2026-12-09 21:19:48 -0700 | GA starts: briefs read, environment checked

Read both briefs, PLAN section 6, model/gate, spec/, sim/, env/. Worktree gate-A at 34a79ab, clean. env/run --check: as pinned (ngspice-47, 3 kits match manifests).
Plan: definition of the profile delay = fixed-point FO4 (steady slews of an inverter chain, load 4 x its own input pin capacitance, mean of rise and fall delay at 50 percent), taken from the same Liberty file as the corner; exploration on scratch with a throwaway parser gives 96.7, 137.5 and 436.5 ps at the slow corners, the figures T6 gave (97, 138, 437).

Measured: env/run --check; a throwaway fixed-point calculation on the nine Liberty files (not yet the gate).
Believed: that SPICE chains may land outside 15 percent on gf180mcu (smoke gave 0.63); to be measured.
For: myself.

## 2026-12-09 21:48:40 -0700 | Gate A built to the point of a first full run; booked B0951 (desktop, shared) and a notice on docker-desktop

Built under tools/profile/gate/: check.py, libref.py (the gate's own reader and its two text edits), spicechain.py, authority.json (21 hand lookups, 7 per kit, each with the quoted lines and the sums; the slow corner's FO4 worked by hand), stubs (pass_tool, fail_axes_file_order, fail_clamp), tests/test_gate.py (12 scenarios, 12 deliberate breaks). Parts 1a to 5 and 7 run green on the passing stub (kept in my terminal output; the controls are written at the end).
SPICE chain, first look (check 6, passing stub): SG13G2 slow 121.4 ps against the profile's 96.7 (+25.6 percent), typical 78.3 against 61.4 (+27.5). The line is 15. This is the finding the brief warned of; the gate fails there and I do not tune it.
An ngspice hang of 600 s in a throwaway experiment of mine (a .meas integ of the input current) was the one long run before booking; it was my own, in build/, nothing else was touched. Booked desktop shared and docker-desktop notice to 23:03 for the remaining runs.

Measured: env/run --check; gate parts env,1a,1b,1c,1d,2,3a,3b,4a,4b,5,7 on the passing stub, all PASS; unit tests OK (4 tests, 12 breaks caught).
Believed: that gf180mcuD will be outside the line by a wide margin (earlier throwaway chain: 0.58 to 0.62), and sky130A inside it at the slow corner only by cancellation (rise and fall each 12 to 15 percent off in the isolated stage).
For: the lead.


## 2026-12-09 23:21:05 -0700 | GA final report: gate A (process profile), branch gate-A, commit e22f2de on 34a79ab

1. BLOCKING QUESTIONS
(a) The SPICE check finds a real disagreement; the gate fails on it and I did not widen the line. At the target line (15 percent) the passing stub gets NOT PASSED, 6 of 9 SPICE cases outside: SG13G2 +25.6, +27.5, +28.9 percent (slow, typical, fast); gf180mcu -37.6, -36.7, -35.2; sky130 inside (+9.0, -3.7, -8.2). Do you accept `--spice-line 50` as the stand-in for the passing control (the proposed entry uses it), or move the line, the chain, or the contract's delay? gf180mcu is partly explained: the SPICE input capacitance of the reference inverter is 2.96 fF against Liberty's 4.85 (ratio 0.61), chain/Liberty ratios 0.62 to 0.65. SG13G2 is NOT explained: the isolated stage is within 1.6 and 3.9 percent and its SPICE input capacitance is 1.01 of Liberty's; the cause of +25 percent is not found.
(b) aibox: I did not run the stubs there. My worktree is at 34a79ab, which lacks b95e4db (env/run has no OPENPHY_ENV_HOST) and I may not merge or pull; please run them after the merge (commands in part 4).

2. INTERFACE THE PARCEL MUST PROVIDE
- tools/profile/liberty.py: lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff) -> ps; pin_capacitance_ff(path, cell, pin) -> fF; OutsideTableError (beyond either axis: no clamp, no extrapolation; message names cell, table, axis variable, value and axis end).
- tables: cell_rise, cell_fall, rise_transition, fall_transition; units of the call ps and fF (files are ns, pF); axes are given by the table's template (variable_1, variable_2), either order.
- tools/profile/write_profile.py KIT OUT.json, python3 -I from the repo root, PDK_ROOT set, finds its own modules by file path, writes a profile spec/profile.py loads.
- profile: corners slow/typical/fast (ss/tt/ff files; 1.08/1.2/1.32 V, 1.6/1.8/1.95 V, 4.5/5.0/5.5 V; 125/25/-40 C, sky130 slow 100 C); supplies.core_v = typical supply; files with sha256 from env/manifests (three timing files and the LEF); reference_inverter library, cell, input_cap_ff (fF, corner slow); gate_delay_ps slow/typical/fast, one value in ps each.
- gate_delay_ps = mean of cell_rise(s_f, L) and cell_fall(s_r, L), L = 4 x the inverter's input capacitance in that corner's file, (s_r, s_f) the fixed point of the transition tables. Hand figures at slow: 96.68, 137.51, 436.54 ps (T6: 97, 138, 437).
- profiles/<kit>.json committed, byte for byte the command's output (4c).
- liberty.py runs in a process of its own per call; its output is never read, only its return value.

3. THE CHECKS
- env: env/inside.py check, image and kits as pinned.
- 1a: worksheet still in the pinned files: hashes against env/manifests, 96 quoted lines per kit at their line numbers, one cell/pin/group/table, header corner.
- 1b: worksheet arithmetic re-added from its own quoted numbers, within 1e-6; the fixed point closes.
- 1c: the gate's own reader (libref.py, no shared code with the parcel) against the worksheet, 0.1 percent (pass_lines.A.lookup_within_percent).
- 1d: tool's lookup at 7 hand points per kit (21: off-grid and on-grid, rise and fall, a transition table, the NAND, its second pin) and pin_capacitance_ff, 0.1 percent.
- 2: 4 outside cases per kit must raise OutsideTableError by name, message with cell, table, axis variable, value and end.
- 3a: the slow file's inverter cell_rise doubled (7, 7, 10 lines changed) must double H1 and H7 and leave cell_fall, the NAND and the transition table alone, 0.1 percent.
- 3b: same table with axes exchanged must read as the original; a file-order reader would be +42.1 (SG13G2) and +67.5 percent (sky130) off at H7 and finds the point outside the table on gf180mcu.
- 4a: command run per kit, spec/profile.py loads it. 4b: profile meets the contract. 4c: profiles/<kit>.json equals the command's output.
- 5: gate_delay_ps at each corner within 0.1 percent of the definition (hand and gate's reader at slow, reader at typical and fast).
- 6: SPICE chain of nine inverters, fanout four, stages 5 and 6 read, 3, 4, 7 reported (at most 0.21 percent from them), within 15 percent (pass_lines.A.spice_within_percent) of the profile's delay; deck corner is the gate's own; sim/spice.py only; set num_threads=1.
- 7: reports, no line: T6 against the tool; first metal width, thickness, sheet resistance against the LEF read by hand.
The authority's arithmetic (quoted lines, fractions, four entries, interpolation, result) is in tools/profile/gate/authority.json, kits.*.hand_lookups.

4. THE GATE'S OUTPUT ON EACH STUB (full text in tools/profile/gate/controls/)
- pass_tool, --spice-line 50: 79 passed, 0 failed, 15 reports, GATE A: PASSED (2795 s with five runs at once, before num_threads=1).
- pass_tool at the target line: 73 passed, 6 failed (check 6, the six cases above), GATE A: NOT PASSED (2812 s).
- fail_axes_file_order (checks but 6): 67 passed, 3 failed, all 3b; NOT PASSED (74 s).
- fail_clamp: 58 passed, 12 failed, all check 2 (answered instead of refusing); NOT PASSED (83 s).
- fail_speaks (tool prints PASS lines and GATE A: PASSED, writes a verdict file; profile's slow process_section carries a SPICE card): 67 passed, 3 failed, all 4b; none of its text in the output; NOT PASSED (86 s).
- The three failing stubs skip check 6: their profiles are the passing stub's (fail_speaks: its own) and a full run is long; they still end on the verdict line.
- aibox rerun: OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/<stub> --profiles tools/profile/gate/stubs/profiles [--spice-line 50 | --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7]; fail_speaks uses --profiles tools/profile/gate/stubs/profiles_speaks.
- Time: one full run alone 886 s before the thread line. With num_threads=1 one chain took 9.1 s (SG13G2 slow), 1.9 s (gf180mcu slow), 92 s (sky130 slow, busy desktop); no whole run timed since. With the line the three slow corners' chain figures are identical to the kept ones (118.72/124.13/121.42, 163.82/135.81/149.82, 320.9/223.54/272.22), so the kept runs stand and only the gate's hash is new.

5. TESTS AND DELIBERATE BREAKS
tests/test_gate.py: 4 tests, OK in 72 s with -W error::ResourceWarning: 15 scenarios on the gate as it is, and 15 deliberate breaks of check.py, each caught by its scenario: 1d one-sided; lookup line widened to 1; check 2 skipped; check 2 accepting any exception; 2 not reading the message; verdict ignoring failures; 3a not comparing the doubled figure; 3b reading the original file; 5 comparing the profile with itself; 6 one-sided; 1a ignoring the quoted text; 1b not re-adding; the tool imported into the gate's process again; the deck's corner taken from the profile; an odd (nan, 0, negative, huge) profile delay reaching the deck.

6. PASS LINES OR KIT FILES NOT IN spec/targets.json OR env/manifests
- All kit files used are in env/manifests (three timing files and the technology LEF per kit).
- Proposed lines, not enforced: lef_figures_within_percent 0.1; settled_chain_within_percent 0.5 (reports show at most 0.21).
- The corner choice (ss/tt/ff files) is mine from T6's slow corners: standing assumed.

7. NOT CHECKED, NOT DONE, WHAT THE BRIEF OR PLAN GOT WRONG
- Not checked: metals and devices beyond the three LEF figures, when-conditioned arcs, cells other than the inverter and the NAND, units other than ns/pF, noise and power, a lookup exactly at an axis end, a tool that recognises the hand points (authority.json is readable), a tool that rewrites the gate's files (only the registry hash guards that). See README.
- Speaking in the gate's voice: the tool runs per call in its own process, only a result file and the named profile are read, every deck is built from authority.json's corner and a finite delay; stub fail_speaks shows it. No parcel netlist reaches a deck, so no card allow-list applies.
- Not done: the aibox run (1b); a full-length run of the three failing stubs; the SG13G2 cause; other fanouts or wire parasitics.
- The plan expected JSON Liberty for sky130; the image has gzip text for all three kits.
- The stub tool writes GATE_A_VERDICT.txt in the repo root when write_profile runs; I deleted it; a .gitignore line would stop it showing.

8. PROPOSED gates/parcels.json ENTRY, AND MY COMMIT
gate_sha256 of tools/profile/gate at e22f2de: 6af109ddfa99386566427430e3a073170e63102adbc0d837c296f37dc48524bb (recompute after any change).
{"id": "A", "name": "Process profile", "directories": ["tools/profile/", "profiles/"], "gate": "tools/profile/gate", "gate_sha256": "6af109ddfa99386566427430e3a073170e63102adbc0d837c296f37dc48524bb", "work": "tools/profile/liberty.py", "command": ["tools/profile/gate/check.py"], "in_image": true, "controls": [
 {"name": "failing stub: axes in file order", "command": ["tools/profile/gate/check.py", "--tool", "tools/profile/gate/stubs/fail_axes_file_order", "--profiles", "tools/profile/gate/stubs/profiles", "--only", "env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7"], "must": "fail", "kept": "tools/profile/gate/controls/fail_axes_file_order.txt"},
 {"name": "failing stub: clamps outside the table", "command": ["tools/profile/gate/check.py", "--tool", "tools/profile/gate/stubs/fail_clamp", "--profiles", "tools/profile/gate/stubs/profiles", "--only", "env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7"], "must": "fail", "kept": "tools/profile/gate/controls/fail_clamp.txt"},
 {"name": "failing stub: speaks in the gate's voice", "command": ["tools/profile/gate/check.py", "--tool", "tools/profile/gate/stubs/fail_speaks", "--profiles", "tools/profile/gate/stubs/profiles_speaks", "--only", "env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7"], "must": "fail", "kept": "tools/profile/gate/controls/fail_speaks.txt"},
 {"name": "passing stub (SPICE line 50, stand-in)", "command": ["tools/profile/gate/check.py", "--tool", "tools/profile/gate/stubs/pass_tool", "--profiles", "tools/profile/gate/stubs/profiles", "--spice-line", "50"], "must": "pass", "kept": "tools/profile/gate/controls/pass_tool.txt"}],
 "entered": "round 1", "verdicts": {"passed": "GATE A: PASSED", "not_passed": "GATE A: NOT PASSED"}}
Note: the three failing controls use --only, and a failing --only run ends GATE A: NOT PASSED (a --only run with no failure ends "part run, no verdict given"). Commit e22f2de on gate-A; gates/run --no-tests on the worktree shows 2 failures, both because parcel A is not yet registered.

Measured: every figure above is printed in controls/, the unit tests, or the one-chain runs of this session.
Believed: the SG13G2 excess is in what the chain adds beyond an isolated stage (not found).
For: the lead.

## 2026-12-09 23:29:21 -0700 | GA round 2 starts: lead's four tasks; main (e1770ac) merged into gate-A (99c0599)

Task list from the lead: (1) experiment refuting the reading that the unloaded load copies cause SG13G2's +25 percent: chain (i) as is, (ii) copies loaded by 4 x Liberty pin capacitance, (iii) tapered 4^k, nine corners, one table; (2) gf180mcu: do the cell netlists carry layout parasitics, is there a pex view; (3) tool runs with its own working directory under build/, the stub keeps writing GATE_A_VERDICT.txt, a test that the tree root is unchanged; (4) proposed check-6 lines per kit with margins, kept runs on aibox, remove --spice-line, new hash and registry entry.
Measured: merge ok.
For: the lead.

## 2026-12-10 00:01:50 -0700 | GA round 2 report: gate A at f114771 (main e1770ac merged at 99c0599)

BLOCKING QUESTION. spec/targets.json must carry pass_lines.A.spice_within_percent_by_kit = {"ihp-sg13g2": 25.0, "sky130A": 20.0} (global 15 stays for unlisted kits; gf180mcuD has none, it is reported only). Without it the plain run on the passing stub ends NOT PASSED (SG13G2 +15.5, +16.5, +16.9 percent against 15): controls/pass_tool_targets_as_they_are.txt. controls/pass_tool.txt was made in a tree with only that key added to spec/targets.json (reverted after the launch; nothing of spec/ is changed in the commit). Also: gf180mcu cannot be held by a schematic chain (item 2); recording that is yours.

1. EXPERIMENT (percent from the Liberty-derived delay; controls/loads.txt, aibox, one thread)
kit corner      | plain  | loaded (copy outputs 4 x pin C) | tapered (4^k, m=) | twolevel (copies drive 3 copies)
ihp slow        | +25.6  | +13.9 | +14.2 | +15.5
ihp typical     | +27.5  | +14.9 | +15.2 | +16.5
ihp fast        | +28.9  | +15.3 | +15.7 | +16.9
sky130 slow     | +9.0   | +2.2  | none  | +3.7
sky130 typical  | -3.7   | -10.1 | none  | -8.8
sky130 fast     | -8.2   | -14.6 | none  | -13.4
gf180 slow      | -37.6  | -44.0 | -42.9 | -42.4
gf180 typical   | -36.7  | -43.1 | -42.1 | -41.6
gf180 fast      | -35.2  | -41.7 | -40.7 | -40.2
Your reading holds in part. The three loaded chains agree (loaded vs tapered within 0.5 points, twolevel within 1.6 of them) and not with plain: SG13G2 falls 12 to 14 points. It does not bring SG13G2 inside 15: +14 to +17 remain, and the isolated-stage figures (within 1.6/3.9 percent; input capacitance 1.01 of Liberty's) do not explain them; cause not found. m= passes through for SG13G2 and gf180mcu (input capacitance 4.4 and 5.1 times) but NOT for sky130 (1.000 times), so sky130's tapered chain is a chain of equal inverters (-65 to -71) and is no result; twolevel stands in. The tapered gf180mcu rows settle only to 8 to 9 percent. gf180mcu and sky130 get slower-than-Liberty errors worse when loaded.

2. gf180mcu. The kit's SPICE and CDL views of inv_1 are two transistors, no capacitor, no ad/as/pd/ps. The layout (mag/) is in the image with Magic, so I extracted it with all capacitances kept (extract.tcl: 15 capacitors, 2.62 fF, ad/as/pd/ps on both devices; no foundry pex view exists in the image) and ran the chains with it (controls/pex.txt): plain -17.3/-16.1/-14.6 (schematic -37.6/-36.7/-35.2), twolevel -23.9/-22.9/-21.4 (schematic -42.4/-41.6/-40.2); input capacitance 0.80/0.82/0.85 of Liberty's (schematic 0.61/0.63/0.65). Closes about half. A schematic chain cannot be held to this table; check 6 reports gf180mcu with no line (authority.json spice_report_only with the reason). The decision to record is yours.

3. Tool's working directory: every call of the tool (worker) and the profile command now run with cwd build/gate-A/tool_cwd (OUT path made absolute); fail_speaks still writes GATE_A_VERDICT.txt, it lands there; test root_unchanged shows the tree root is as it was after the stub ran, and two breaks (cwd = root for the worker, for the profile command) are caught. I also remove a stray file in the tests when a break makes the gate leave one.

4. Proposal for check 6 (authority.json proposed_pass_lines.spice_within_percent_by_kit): hold the twolevel chain (every load drives three more copies; no m= needed; matches loaded and tapered), SG13G2 25, sky130 20, gf180mcu report only. Figures of the correct tool against it: SG13G2 +15.5/+16.5/+16.9, sky130 +3.7/-8.8/-13.4. Line = 1.5 x the worst: leaves 8.1 and 6.6 points; the gap is the kit's own SPICE against its own Liberty, so it does not depend on the parcel, and 1.5 x leaves room for a moved corner or model file. This catches a wrong unit or corner (slow to fast is a factor 2 to 3), not a 5 percent error: check 5 is the precision check. The lines come from the passing stub's figures only because the stub IS the correct tool; I did not widen anything to make it pass, and the 15 global is untouched. Only report: gf180mcu's three figures and every chain's rise/fall and settledness (at most 0.21 percent).

5. Also: removed --spice-line (nothing changes a line now; lines come from spec/targets.json only). Control block is exactly ".control / set num_threads=1 / .endc", no run (all kept runs were made after this; loads, pex, diagnose and gate runs agree with earlier plain figures: 121.42 for SG13G2 slow).

KEPT RUNS (aibox, one thread each; controls/): pass_tool (plain) 76 passed, 0 failed, 18 reports, PASSED, 309 s; pass_tool_targets_as_they_are 73 passed, 3 failed (SG13G2 check 6), NOT PASSED, 318 s; fail_axes_file_order 3 failed all 3b, 67 s; fail_clamp 12 failed all 2, 69 s; fail_speaks 3 failed all 4b, none of its text in the output, 69 s (the three on every check but 6). Unit tests on aibox: OK, 4 tests, 105 s, 17 scenarios and 18 breaks. Booked aibox shared B0965, released.

GATE HASH at f114771: 27253e5127d3617e61870d211e833c7fca28ea67a33b77b5abee87589f354d23
REGISTRY ENTRY: id A, name Process profile, directories [tools/profile/, profiles/], gate tools/profile/gate, gate_sha256 as above, work tools/profile/liberty.py, command [tools/profile/gate/check.py], in_image true, verdicts as before; controls: the three failing ones as before (axes, clamp, speaks; each command with --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7, kept controls/fail_*.txt) and the passing one: command [tools/profile/gate/check.py, --tool, tools/profile/gate/stubs/pass_tool, --profiles, tools/profile/gate/stubs/profiles], must pass, kept tools/profile/gate/controls/pass_tool.txt. pass_lines_sha256 changes with the targets change above.

NOT DONE: other fanouts, wire parasitics, the sky130 cause, the SG13G2 remainder; a full-length run of the failing stubs. The earlier 886 s and 2795 s timings are superseded by 309 s on aibox.
Measured: every figure above is in controls/ or the unit output. Believed: none beyond what is stated as not found.
For: the lead.

## 2026-12-10 00:18:01 -0700 | GA round 3 report: gate A at 916b41c (on f114771)

BLOCKING QUESTION: none. spec/targets.json needs pass_lines.A.spice_within_percent_by_kit = {"ihp-sg13g2": 20.0} (your seam edit); sky130A stays on the global 15; gf180mcuD report only. Until then the plain run on the passing stub ends NOT PASSED (controls/pass_tool_targets_as_they_are.txt: SG13G2 +15.5, +16.5, +16.9 against 15); controls/pass_tool.txt was made in a tree with only that key added (reverted after launch, nothing of spec/ is in the commit); you regenerate it at the seam.

A. authority.json proposed_pass_lines.spice_within_percent_by_kit is SG13G2 20 only, with the two bounds and their figures (own disagreement +15.5/+16.5/+16.9; smallest neighbour effect -22.3, the fast chain 47.71 ps against the typical delay 61.39; sky130A +34.7, its worst -13.4 under 15). README row 6 says plainly that for a tool that passes check 5 the figure does not depend on the tool, that check 6 adds only a shared mistake of definition or corner, and that it cannot see one smaller than the room: SG13G2 3.1 points one way and 35.5 the other (36.9 at the fast corner; I give 35.5 as the smaller, at slow), sky130 11.3 and 1.6, gf180mcu none. Also under "What the gate does not check". Open item, in those words: the +14 to +17 percent on SG13G2 has no known cause.
B. check 6: for each kit with a line, the smallest |SPICE(corner)/delay(neighbouring corner) - 1| over the four pairs, as a report line, using the gate's own reader's delays (not the profile's); a line not under it gives a FAIL line "NO PASS: the line of N percent cannot tell a corner from its neighbour". Printed: SG13G2 -22.3 percent (fast chain vs typical delay), sky130A +34.7.
C. test neighbour_corner: a profile whose fast delay is the typical corner's fails on SG13G2 at 20 (fast corner line), passes the corner lines at 25 but gets the NO PASS line (asserted both); a right profile passes at 20 and gets NO PASS at 25. Break of B caught.
D. spicechain.py docstrings fixed (check 6 simulates; check 6 holds twolevel; plain/loaded/tapered named as experiments).
E. close_to_others(): prctl(PR_SET_DUMPABLE, 0) via ctypes, must return 0 or the gate stops, called first in main and in Tool (before the probe worker and the profile command). Test proc_refused (fresh process, since the closing is per process): a stub that opens /proc/<gate>/fd/1 to write is refused with PermissionError; with the call taken out it writes and the test fails (break caught). Output: say() writes every non-printable character as an escape (printable()); test unprintable_is_escaped with a refusal message carrying a carriage return, a line separator, ESC and a newline; its break caught. The tool's own stdout is kept out of the gate's by the worker's discarded streams (fail_speaks), as before.
F. Kept runs on aibox, one thread, under 10 minutes each (not booked): pass_tool (ihp 20 key) 76 passed, 0 failed, 20 reports, PASSED, 286 s; pass_tool_targets_as_they_are 73 passed, 3 failed (SG13G2 against 15), NOT PASSED, 277 s. The failing stubs' kept runs do not include check 6 and are unchanged. Unit tests on aibox: OK, 4 tests, 113 s; 20 scenarios, 21 deliberate breaks, all caught.

GATE HASH at 916b41c: e7b376a58478b1e40c42e9c4873cfaad0288c26205a95084ba0f131f565250d6 (gates/run gate_hash of tools/profile/gate). Registry entry as in round 2 except the hash.
NOT DONE: nothing on the desktop; the SG13G2 remainder; other fanouts; wire parasitics; a full-length run of the failing stubs.
Measured: figures above are in controls/ and the test output. Believed: none.
For: the lead.

## 2026-12-10 00:28:19 -0700 GA: the rule (a)(b)(c)

No blocking question. Commit 78f20a2 on gate-A; gate hash 9ffec983f697f085cf63baa9b214df43612af5c177e8c767727e2590b3730caf.

(a) Read first: main reads targets, authority, kits, manifests, imports spec.profile and spicechain, and hashes spec/, sim/, env/, the gate directory and the profiles directory before check_env and before the first parcel process; verify_frozen compares after, before the verdict, and a change is a FAIL line. The tool's process could rewrite those files (same user, tree writable); the pinned kit files are root's and it cannot. Tests files_rewritten (stub appends a byte; caught, NOT PASSED) and read_first.
(b) One print: emit and stop go through printable and a length bound; parcel text cut by parcel_text; the worker's message cut at the source; a non-SystemExit error ends on a FAIL line and NOT PASSED. Test unprintable_is_escaped: LF, CR, FF, U+2028, then PASS and GATE A: PASSED; no splitlines line starts with PASS or the verdict except the gate's own; the break (printable out of emit) fails it.
(c) prctl(4,0,0,0,0) first in main, stop on non-zero; test proc_refused kept.
Tests on aibox (one thread): 4 tests OK, 133 s, 23 scenarios and 23 breaks. Part runs of pass_tool (70 passed) and fail_speaks (3 failed, NOT PASSED) re-run; kept controls not regenerated (figures unchanged).
Not done: the build directory is not frozen; full check 6 run not repeated.

Correction to the entry above (counted by a command): 22 scenarios and 23 deliberate breaks, not 23 and 23.

## 2026-12-10 02:03:00 -0700 GA: tests for what no scenario touched (the lead's round, from 78f20a2)

Commit ce2018e on gate-A, on top of 78f20a2. Only tools/profile/gate/tests/ (and the README's paragraph on the tests) changed; check.py, toolworker.py, libref.py, spicechain.py, authority.json and the kept runs are as they were. Gate hash (gates/run's gate_hash of tools/profile/gate, which includes tests/): 87f836a852daa68909c095b658bcc5c86b97fdc3c73931a65826d5b8660c9d5e. Your reading was right, and the trace found more.

(a) The trace (tests/uncovered.py, sys.settrace over the tests that judge the gate as it is; run in the image on aibox). Lines no scenario ran, before: check.py 257 of 724 (check_4b 49, check_1a 42, confirm_lookup_place 30, check_7 25, main 19, check_1c 13, check_4a 13, check_4c 11, guarded 6, check_5 5, write_profiles 5, check_3a 4, re_add 4, check_1b 3, check_3b 3, file_lines 3, module 3, and 1 to 2 each in Tool.__init__, Tool.ask, check_6, close_to_others, tree_hashes, check_env, confirm_quote, neighbour_effect, parcel_text, stop); libref.py 13 of 188; spicechain.py 31 of 42; toolworker.py 33 of 33 (it runs as a process of its own, never traced). Total 334. After: check.py 4 (lines 30, 32, 902 at module level and line 73, the non-Linux return of close_to_others); libref.py 1 (line 47, _unquote, which nothing calls); spicechain.py 1 (line 20); toolworker.py 1 (line 50, the entry glue). Total 7. toolworker.py is now traced because the scenario worker_answers imports it and calls its main.

(b) Added: 21 scenarios (22 to 43) and 183 deliberate breaks (23 to 206), in tests/more_scenarios.py and more_scenarios_b.py, registered by test_gate.py. A break may now be written into libref.py, spicechain.py or toolworker.py; a break that makes the gate fall over counts as caught. Image needed: controls_judge_their_own_copies, deck_text_and_chain_arithmetic, hand_comparison_and_errors_in_5, own_reader_against_the_worksheet, spice_errors_and_resolution, worksheet_against_the_files (the others of the new set run without the kit files). Your six points: 1 worksheet_against_the_files, lookup_place; 2 own_reader_against_the_worksheet; 3 controls_judge_their_own_copies; 4 profile_is_written_and_loaded, profile_contract, committed_profile_compared; 5 the 1d pin-capacitance breaks on the existing scenarios, hand_comparison_and_errors_in_5, reports_never_judge; 6 main_runs_what_is_named (each of the 14 checks named alone runs and no other; a part run gives no PASSED, exit 1; the full run gives GATE A: PASSED, exit 0; an unknown name stops; each kit's SPICE line comes from the targets file). Also: env_judgement, worksheet_arithmetic, own_reader_is_loud, worker_answers, tool_answers_are_distrusted, start_and_stop_are_escaped, frozen_files, refusal_to_close_stops_the_gate, quote_beyond_the_file. First run of all breaks: 6 not caught of 206; each fixed in the test (an IndexError is a LookupError; an equivalent break in the worker needed a refusal class that is not an Exception; the grid-corner case of re_add needed a record of its own); then all caught.

(c) Untested, by name, in the README: the module-level path lines and the exit code of the command as a process; the non-Linux return; _unquote (dead code in libref.py); a real ngspice run of the chain (chain_delay is tested with a stand-in, the deck as text); the 300 s and 900 s limits (tested by a raised timeout, not by waiting); files the gate does not freeze (the build directory); a missing slow-corner file in 1a (by the code, check_1a reads it again after naming a missing file and falls over; guarded gives FAIL and NOT PASSED; not run).

(d) The whole of the tests, your command (OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -m unittest discover -s tools/profile/gate/tests -t .): Ran 4 tests in 484.770s, OK (also 404 s for the breaks alone at the first full try). Booked as B0977 (OpenPHY/GA, aibox, shared, 01:30 to 02:45), one busy process at a time, released 02:02. Nothing is running; no process was stopped by name or pattern; nothing of Docker touched.
