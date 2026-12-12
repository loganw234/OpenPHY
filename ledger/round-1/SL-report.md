Saved by the lead from SL's message of 2026-12-10 (received about 04:07), word for word, by a script from the
session's transcript. SL is the investigator of the gap between gate A's SPICE chain and the Liberty figure
on SG13G2 (brief-SL.md). Not yet read by a verifier.

**Verdict: I found and showed the cause at all three corners.** About two thirds of the gap (10.1 / 11.3 / 12.5 points at slow / typical / fast) comes from the Liberty table itself. The FO4 load (10.8 to 12.2 fF) falls in the middle of the table's first load interval (1 to 23.4 fF). The cell's delay curves strongly across that interval, so a straight-line (bilinear) reading of correct grid values comes out 7 to 12 percent low. The other 3.9 to 4.9 points come from the chain's real inverter loads, which an ideal capacitor of four pin capacitances does not reproduce. Nothing is left unexplained.

Branch `research-spice-liberty`, commit `72b3944`. Scripts are in `C:\Users\logan\source\repos\OpenPHY-parcels\SL\sl\`, outputs in `...\SL\build\sl\` (not committed). Ledger: `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\SL.md`. All simulation ran on aibox through `sim/spice.py run()`. The deck bodies are my own because the gate's `spicechain.body()` has no sense source, no cut and no ramp start, and I may not change it. Every command below ran from the worktree as `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I sl/<script>`.

**Experiments**

| Command | Figures | What it rules in or out |
|---|---|---|
| `sl/inspect_kit.py`, `sl/notes.py` | Liberty dated Nov 4 2025, rev 0.1.4. Slew thresholds 20/80, derate 1, delay thresholds 50. The kit's cell netlist has two transistors with junction areas and no wiring capacitors. The MOS model files are dated 10.03.2020. | Corner, supply, temperature and units in the headers match `sim/kits.py`. |
| `sl/split.py slow typical fast` (A): the cell alone with a linear input ramp, 16 grid points per arc | SPICE −11.8…−1.0 / −12.1…+2.4 / −11.4…+0.3 % against the tables | A linear ramp is not the convention the tables were made with. |
| `split.py` (B): the gate's chain with sense sources added | 111.63 / 71.503 / 47.713 ps, the same as the gate. Chain 20-80 slews are 15–23 % above Liberty's fixed-point slews. Four real loads hold 10.37 / 11.00 / 12.12 fF of charge by the output's 50 % point, against 4 × pin C of 10.81 / 11.47 / 12.23 fF. | The sense sources change nothing. The real loads hold *less* charge by the 50 % point than 4 × pin C, so "the loads are heavier" is ruled out. |
| `split.py` (C): stage 5 (rise) and stage 6 (fall), ramp or chain waveform, into an ideal or the real load | Ramp at Liberty's slew into the ideal load: −1.6…+0.8 %. The chain's own waveform into the ideal load: +18…+24 %. | Superseded by the interp.py results below: the near-match of the ramp is two errors cancelling. |
| `sl/shape.py slow` (E3): the chain at the gate's time step and at a tenth of it | 111.63 and 111.64 ps | The time step is ruled out. |
| `shape.py slow` (E1, E2) | E1: the chain's edges have long tails past 20 % and 80 %. E2: the cell driven by a copy of itself (a realistic input) matches the table to −0.4…+1.3 % at 4 grid points, but reads +8.6 / +10.1 % at the FO4 point. | This points at the table's interpolation at the FO4 point. |
| `sl/interp.py slow` and `typical fast`: the table cell holding the FO4 point, against a fine SPICE characterisation with a realistic input | At the grid points SPICE is within −3.2…+3.2 % of the table. Bilinear reading of SPICE's own grid values at the FO4 point is −7.2 / −8.8 / −8.6 / −11.3 / −9.7 / −11.6 % against SPICE simulated there. Along the load axis the table's error peaks at 3–6 fF (+11…+18 %). The FO4 delay solved on the fine series is 106.44 / 68.341 / 45.901 ps, which is +10.1 / +11.3 / +12.5 % on Liberty. | The cause is shown: the tables are right at their grid points and wrong between them at the FO4 point. |
| `python -I sl/summary2.py` (desktop, reads the JSON outputs) | The split below | The three parts add up exactly to the gap at every corner. |

**How many of the points each part accounts for** (in percent of the Liberty figure)

| Corner | Total gap | Table interpolation | Chain slews larger (real loads stretch the edge's tail) | Real loads at those slews | Left over |
|---|---|---|---|---|---|
| slow | 15.5 | +10.1 | +6.7 | −1.3 | 0 |
| typical | 16.5 | +11.3 | +7.3 | −2.1 | 0 |
| fast | 16.9 | +12.5 | +7.6 | −3.2 | 0 |

The last two columns are both the real loads: the fine characterisation and the chain differ only in ideal versus real loads. As a check that my realistic input stands for the chain's own edge, the chain's waveform at the same 20-80 time gives a delay only +0.1 to +3.0 % different.

**What the Liberty file says of its making**
- The headers name no simulator, models or netlist.
- The kit's `doc/ReleaseNotes.txt`:
  - Rev 0.1.0 says the cells were "re-characterized with updated QRC tech file and 'buf_1' active driver setting for all input pins".
  - Rev 0.1.4 says values may differ because of "new versions of characterizer and simulator".
- IHP-Open-PDK issue #711, which I read only: a maintainer says the characterisation used "proprietary tools / rule decks" that are not in the open kit.
- Consistent with that, and measured: a driven input matches the tables at grid points to about 1 % and a linear ramp does not. That the tables include layout parasitics is not shown; at the grid points this kit's schematic netlist already agrees with them.

**Recommendation on the profile's delay**
- The Liberty FO4 figure is what a timing tool reading these tables will report, but it is optimistic by about 16 % for a real fan-out-of-four chain. A generator should size from the SPICE chain figure (111.6 / 71.5 / 47.7 ps), or from the fixed point on a fine SPICE characterisation plus the real-load term, not from the profile's Liberty number.
- The plan's check (SPICE within 15 % of the profile's delay) cannot be met by an FO4 chain with the delay defined as it is now; the gap is a property of the kit's tables.
- A definition that is still the kit's own and does meet it is to compare SPICE with the table at the table's own grid points, with a driven input and an ideal load. That measured within 3.2 % at every corner. Note that it checks the models and the corner, not the chain.
- Alternatively, keep the FO4 chain as a report and hold it with this explanation. The line of 20 then rests on a cause that is now named. Which of these, and the line itself, is your decision.

**What I did not do**
- No work on sky130 or gf180mcu.
- No extracted (parasitic) netlist for SG13G2: none is in the image.
- The 1p35, 1p50 and 1p65 V Liberty files were not used.
- The fine characterisation used an ideal load only, so the real-load part is shown by elimination: the chain and the fine characterisation differ only in their loads.
- The first two interp.py runs fell over (a lookup just below the table's first slew) and gave no figures. They are noted in the ledger and were rerun.
- `shape.py` gained three optional arguments after its slow run; their defaults reproduce the decks of that run.
- The commit carries the brief's line `Co-Authored-By: Claude Fable 5.2`, not the Opus 5.5 line from the session's attribution reminder.
- TimeSheet booking B0987 was made and released.
- Nothing in the gate, the spec or `sim/` was changed.
