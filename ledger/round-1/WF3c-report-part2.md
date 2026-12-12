Saved by the lead from WF3c's LAST message of 2026-12-11 (record time 12:46:56 UTC), word for word: the
remainder of its report, whose first and longer part (record time 12:46:13 UTC) is saved beside this file
as WF3c-report.md. A claim to be checked, not evidence by itself.

My full report ran long and was interrupted. Findings 1-8, the long-control analysis, the limits table, and the citation check were delivered above. Here is the concise remainder.

## Brief points (what I tried, what I found)

1. **Code of the gate / a program it starts.** Run 2's audit hook (16 modes: jobs 1 and 3, each `--only`, `--full`, lower runs, failing/missing generator, fail_speaks, `--boom`, `--real`) found no module first imported after the first generator in any mode; the gate opens only .py and .json; the generator runs as `python3 -I -B`. Python dirs, PATH, ngspice startup files all read-only to uid 1000 (run 2 env probe). `--boom` ended on the gate's own FAIL line, exit 1. So no planted file becomes code. The open surface is a left-behind process (finding 1) and the writable work-dir `.spiceinit`.
2. **Fraction.** My `scan.py` reproduced the products table (rows 1-8) exactly to README 171-178. `design_faults` refuses the stated triple shape but three other triple shapes fall on fitted terms (run 2 `scan.txt` DESIGN lines) — these are among limit 1's 20. "about the product's own amplitude" is one family's figure, not a bound (finding 7).
3. **Values held to what is written.** `WRITTEN_AUTHORITY` vs `AUTHORITY_KEYS`: all 46 rows present; M11/A1/A3 caught. Screen probed per device/parameter/node-count (run 2 `screen.txt`): all edges refused as claimed; gaps in finding 6 and finding 8.
4. **Tests and harness.** Suite twice in run 1, 107 each, same names. Run 3: 14 of my breaks + 8 writer breaks; 8 missed (finding 4), harness miscounts an error (finding 5). Loop list by script: `work/loops.py` → `loops.txt`, 292 loops.
5. **Lower-run lines.** Two unmarked error lines (finding 8); `gates/run`'s `run_one` matches only the unmarked last line, `steady` masks only " in N s" and `python N` — so a marked summary line does not disturb the verdict.
6. **What can print PASSED.** A left-behind process can append "GATE F3: PASSED" to the parent's stdout (run 2 forge2); the gate's own verdict was NOT PASSED. Inside the gate, only an honest pass prints it; `--boom`, `--full`, `--only` do not (exit 3 or 1).
7. **Kept runs.** Four short controls compared under `steady` to their kept files in run 1: all SAME. Figures redone (`work/figures.py`): the only wrong one is 0.9525 (finding 3). Registry entry: `pass_lines_sha256` matches gates/run's own computation; verdict keys and must-pass/must-fail controls satisfy the checks; gate_sha256 is the lead's placeholder — right as written but for that hash.
8. **Limits.** Table above; my list written before the README (04:38:15).
9. **Text and figures.** `work/figures.py` → `figures.txt`, 392 figures in 180 changed lines; arithmetic (116, 108, 132, 124, 418, 4.93/2.43/1.07 ps, 0.0311, the time sums) all check; 0.9525 the lone error.

**Functions probed at unused inputs:** `stage_totals` (m on subcircuits, no-w transistor, depth) — run 2 TOTALS; `authority_faults` (missing node count, missing limits) — finding 6; `screen` (every device at node±1, params at bounds, duplicate case, ground variants, ports) — run 2; `design_faults` (four designs) — run 2; `programs_now` — read only, not reachable without editing the gate.

## Closing answer

After this round, a file a parcel's process writes cannot become code of the gate's process or stand for the program it starts: the gate changes `sys.path` nowhere under `python3 -I`, loads its seven files by path, imports everything before the first generator and checks its modules four times, and holds ngspice by path and SHA-256 — and nothing a parcel can write is on a writable path (run 2). But a process the generator leaves behind, running as the same user, can still rewrite the simulator output the gate judges mid-run, stop and restart the gate with no time limit, and write a forged "GATE F3: PASSED" into the parent's stdout (finding 1); the README states only the leaving-behind, not these. A `GATE F3: PASSED` at the lower line shows that the hand-made stub meets the gate's lines at 2.5 Gb/s with the uncorrelated jitter held to 0.08 UI (a line chosen after the figure was seen), and nothing more: it is not a pass at 5 Gb/s, it does not bound a width that turns on four or more clock edges together, and it does not certify that the run was the gate's own rather than one a left-behind process edited.

Both aibox bookings (B1331, B1335) are released. Scripts and outputs are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF3c\work\`.
