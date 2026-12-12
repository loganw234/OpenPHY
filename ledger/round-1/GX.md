# Ledger of GX, gate-writer for parcel X (round 1)

## 2026-12-09 21:16:48 -0700 | Started; briefs read

Read brief-gates-common.md and brief-GX.md whole, then lead.md's last entries (nothing addressed to GX),
PLAN.md section 2 item 9, D13, P0 and row X, model/gate/, gates/run, gates/parcels.json, spec/extractors.py,
env/kits.json and the three kit manifests. Worktree gate-X at 34a79ab, clean.

Measured: `git log --oneline -1` gives 34a79ab. The manifests hold the SG13G2 Magic extract tech file, its
ITF files (min, typ, max) and sg13g2_tech.lef; sky130A's Magic tech and sky130_fd_sc_hd's tlef files; no
file under any kit's libs.tech/klayout is in a manifest.
Believed: nothing yet.
For: the lead.

## 2026-12-09 21:47:13 -0700 | What the image holds for extraction; first field solves

Found in the image: Magic 8.3.706; KLayout 0.30.14; klayout-pex (kpex) 0.11.1 on the path, with bundled
catalogs for ihp-sg13g2, sky130A, gf180mcuD and ihp-sg13cmos5l and engines --2.5D, --fastercap, --fastcap,
--magic; FasterCap 6.4.0 (IIC-JKU fork, batch mode -b, JSON report); openEMS and palace ARE on the path
(/foss/tools/bin), against the brief; sak-pex.sh / iic-pex.sh in /foss/tools/sak; OpenRCX rule files for
sky130A under libs.tech/librelane. No KLayout PEX deck under either kit's libs.tech/klayout (SG13G2 has an
xsect script, sky130A an xsect script and a d25 file). kpex's SG13G2 cap tables are Magic's numbers (35.015,
39.584, 67.225 ...), so its 2.5D engine is not independent of Magic's file.

Measured:
- SG13G2 typ ITF (sha c73498a2..., in the manifest): ox1 THICKNESS 0.960 ER 4.1, Metal1 THICKNESS 0.420
  embedded in it, so M1 top to M2 bottom is 0.54 um; 8.8541878 x 4.1 / 0.54 = 67.226 aF/um^2. The lead's 67.2
  holds. With 0.96: 37.81. The xsect script (sha ae625c44..., not in a manifest) says t_metal1 0.42,
  t_via1 0.54, imd1 deposited as their sum. Magic's file: 67.225 (and 73.947 in its hrhc/lrhc variants).
- sky130A: no permittivity found in the kit's files in the image (grep of libs.tech and the tlef; the xsect
  script has thicknesses only). Magic's met2-over-met1 figure in the pinned file is 133.86, with its own heights
  (met1 1.3761+0.36, met2 at 2.0061: gap 0.27 um) implying er 4.08. The lead's 70.519 is not in the pinned file.
- Magic on SG13G2, by script (stub prototype): plate 100 um square 690.2 fF; M1 0.16 x 200 um wire R 137.36 ohm
  (pins as ports were needed for extresist); C 16.97 fF; pair 0.16/0.18 x 100 um coupling 12.87 fF.
- FasterCap 2D, the gate's own input from the ITF stack: validated against closed forms (coax, two wires,
  with and without er) within 0.05 percent. Plate per area by two widths: 67.53 aF/um^2 (+0.45 percent from
  hand). Isolated M1 min wire to ground: 83.8 aF/um; Magic's per length 84.8; the tech LEF's 68.8.
  Pair coupling: 237.5 aF/um at -a0.002 (stopped after 3 iterations) but 122.5 aF/um at -a0.0005: FasterCap's
  automatic stop can end early. FasterCap reads a file as 2D only when its title line says "2D".
Believed: Magic's SG13G2 wire figures are right and the LEF's edge figure is low (by the field solve).
For: the lead.

## 2026-12-09 22:38:24 -0700 | Field solve settled; gate reworked for the lead's 22:15 rule; ring run timing

- FasterCap 2D: pre-meshing the outlines in the gate gave results three times apart between two meshes
  (266.7 and 88.5 aF/um); abandoned. What works: FasterCap's own refinement at a fixed -m with -t1e-6 (its
  default GMRES tolerance, 0.01, moved results by several per cent). Round wire over a plane, r 0.2, h 0.6,
  er 4.1: 130.88, 129.77, 129.43 aF/um at -m 0.01, 0.003, 0.001; exact 129.40. SG13G2 Metal1 pair at min
  width and spacing: 125.46, 126.75, 127.58. The image method for two wires over a plane was 5 % off FasterCap;
  that is the thin-wire formula's error at d/r = 4, not FasterCap's (arccosh vs log).
- A first validation run read a stale report: FasterCap's --report writes only to a new file. fieldsolve.py
  deletes it first.
- Read the lead's 22:15 entry. The gate imported the parcel's flow and ring modules into its own process and
  ran the parcel's ring deck: both holes. Reworked: the parcel's scripts run as their own processes, write one
  named file each; the flow writes a netlist per structure, read against an allow-list (strict.py); the gate
  writes the ring deck itself around the published netlist; a guard hashes calib/gate, spec, sim, env, gates
  before and after; a must-fail stub (fail_voice_flow.py) prints the gate's lines and adds .param/.meas/
  .option/.control cards.
- Booked desktop B0954 and B0959 (shared) for the ring runs. The first run of the whole tile at clksel 2,
  60 ns, has been in ngspice since 21:59 and has not finished.
- No subagents.

Measured: the figures above, each printed by build/gx/proto/fs_try2.py and fs_val2.py; the gate's part run on
the passing stub prints Magic on SG13G2 plate 67.22 aF/um^2 (ratio 1.000), R 137.36 ohm, wire 8489.7 aF over
100 um (LEF 6888.5, +23.2 %), coupling 12869.7 aF (field solve 12758); Magic on sky130A R 178.39 ohm, wire
8486.3 aF (LEF 8485.7), plate 133.86 aF/um^2.
Believed: that (c) on SG13G2 against the LEF cannot be passed by an extractor that agrees with the field solve.
For: the lead.

## 2026-12-09 23:29:09 -0700 | GX report: gate X drafted, commit 57ff992 on gate-X

1. Blocking questions.
   (i) (c) on SG13G2 cannot be passed by a correct extractor. targets.json holds the wire to the tech LEF:
       68.78 aF/um. The gate's FasterCap solve gives 84.75, so the LEF is 18.8 % low. Magic 8.3.706 gives
       8489.7 aF per 100 um: 0.2 % from the field solve, +23.2 % from the LEF. Should (c) on SG13G2 be held
       to the field solve instead?
   (ii) The ring tie (the gate's own ngspice run of the whole published tile) has never finished:
       - 60 ns: not done in 50 min;
       - 2 ns: not done in 8 min, three ways (default, the publisher's tolerances, uic). Those probes ran at
         about seven threads each, before num_threads.
       The gate runs the tie only when nothing else has failed, with a 1-day timeout. A passing run is over an
       hour. Keep it so, or make the tie its own long command?
2. Interface (README):
   - calib/flow.py runs as its own process:
     - offers <out.json>
     - files <ext> <kit> <out.json>
     - extract <ext> <kit> <gds> <cell> <out.spice> [replace.json]
   - The netlist is checked against an allow-list:
     - one .subckt whose ports are the structure's labels;
     - 4-field R and C cards only;
     - .ends;
     - substrate node 0.
   - calib/ring.py predict <out.json>: periods_s for exactly the 14 taps.
   - calib/passed.json in the spec/extractors.py form, one record per pair the gate finds passing.
3. Checks.
   - inputs: exact.
   - solve:
     - self-checks: round wire +0.03 % against its exact answer, plate +0.66 %; line 2 % (proposed);
     - wire 84.75 and pair 127.58 aF/um; refinements apart by 0.18 % and 0.65 %, line 1 % (proposed).
   - (a) SG13G2: 67.226 aF/um^2. The lead's 67.2 is CONFIRMED. Line 10 % (targets).
     - Misread-gap control: 37.81 must be missed.
     - Magic's ratio to the hand figure: 1.000.
   - (a) sky130A: report only. 133.86 in the file; 127.89 at er 3.9. PLAN's 70.519 and 0.565 um are not in
     the pinned file.
   - (b) 10 % (targets):
     - SG13G2 hand 137.5 ohm, Magic 137.36;
     - sky130A hand 178.571 ohm, Magic 178.39.
   - (c) against the LEF, 10 % (proposed): SG13G2 6888.5 aF; sky130A 8485.66 aF, Magic 8486.3.
   - (d) against the field solve x 100 um, 10 % (proposed): Magic +0.9 %. Unchecked on sky130A (no
     permittivity in its files).
   - Doubled control: x2 within 10 %. Magic gives 2.000 on both kits.
   - passed.json is held to the findings both ways.
   - Guard.
   - Ring:
     - fit recomputed: 0.2399 ns/N + 4.194 ns;
     - ratios per tap;
     - the measurement page's limits;
     - tie 2 % (proposed).
4. Stubs (kept, 37-52 s each, on the desktop):
   - fail_gap: plate plus its claim.
   - fail_overclaim: Magic SG13G2 (c) plus the claim.
   - fail_voice: .param refused; claim; nothing passing.
   - The passing stub's full run reaches the tie, so it is handed to the lead:
     python -I env/run -- python3 -I calib/gate/check.py --flow calib/gate/stubs/pass_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py
     pass_parts.txt (--only inputs,solve,extract,passed) has no FAIL. pass_ring states the measured fit, not
     a simulation.
   - Threads:
     - num_threads=1 is in the gate's deck .control;
     - FasterCap runs with OMP_NUM_THREADS=1: 12 threads become 1, the matrix is identical, 18.8 s against
       11.6 s;
     - Magic is single-threaded.
     The kept runs are unchanged by either line.
   - The worktree is at 34a79ab, older than b95e4db, so the stubs were not rerun on aibox. B0959 is
     released; nothing of mine is running.
5. Tests: 29 pass. Seven breaks (calib/gate/tests/breaks.py), each caught: one_sided, widened_plate_line,
   widened_proposed_line, skipped_resistance, skipped_doubled_control, reader_takes_dot_cards,
   passed_file_not_held.
6. Missing:
   - six percentage lines in targets.json (in proposed_pass_lines);
   - sky130A permittivities;
   - sg13g2_for_EM.xs in no manifest (not used).
7. Not checked or wrong:
   - KLayout-PEX untested;
   - the tie never seen to run;
   - the field solve is 2D;
   - unguarded files are writable by the parcel;
   - openEMS and palace are on the path, contrary to the brief;
   - my ring probes loaded the desktop at about 7 cores each, 22:00-23:10.
8. gates/parcels.json entry: in the final report. gate_sha256
   5bd3f7868304cb5f2b3b314c29fbcc851e2f4aa9d01ea836055a9cceca20e1c8. Commit 57ff992, not pushed.

Measured: the kept runs, build/gx/proto scripts, the tests and breaks.py print every figure above.
Believed: Magic is right on SG13G2 and the LEF's edge figure is low.
For: the lead.

## 2026-12-10 00:03:45 -0700 | GX second round: decisions (i) to (vi) done, commit ac93976 on gate-X

(i) (c) per kit, as `wire_against` in calib/gate/authority.json (proposed for spec/budget.py): SG13G2 held to
the gate's field solve at coupling_within_percent 10, the LEF printed beside it as a ratio (Magic/LEF 1.232, no
line); sky130A held to the LEF at wire_within_percent 10, with the README's note that Magic 8486.3 against the
LEF's 8485.66 is one source read twice. The LEF split came apart: area 34.90 against the solve's 37.24 aF/um^2
(5.584 against 5.96 aF/um of the wire), edge 31.60 against 39.40 aF/um each (63.2 against 78.8); 15.6 of the
15.97 aF/um the LEF is under are the edges.
(ii) The 14 taps are one inverter chain with a 16:1 loop-back mux (src/ring_osc.v), not separate rings. The ring
part is now a report; the line on the tie says "tie not run: the prediction is the parcel's word" unless
controls/tie.json matches the netlist and prediction by sha256. calib/gate/tie.py takes the head's fan-in cone
(878 of 8025 transistors, 270 of the off-rail R, 14563 C of which 1428 grounded to the rest of the tile, ideal
supplies, fan-out left out). On aibox, one thread: 30 ns in 55 s of wall, about 33 simulated ns per wall minute,
period 4.405 ns over rises 2 to 5 (chip 4.91 ns). Not kept: no tie.json; the lead's to run with --keep.
(iii) check.protect(): prctl(PR_SET_DUMPABLE, 0) at the gate's start. Test KilledGate: a child prints the passing
verdict, tries /proc/<ppid>/fd/1, kills the parent; in the image the output has no verdict and the exit is -9.
The same child against a gate without protect() got "GATE X: PASSED" into the gate's output (gx_kill_ctl.py,
run once on aibox, then removed).
(iv) Merge of e1770ac done earlier (af4e12a).
(v) Kept runs, on aibox, one process at a time, one thread each, booked B0966 (released):
controls/pass.txt "GATE X: PASSED" exit 0 in 126 s (the plain run on the passing stub); fail_gap NOT PASSED
(the plate, and its passed.json claim, only); fail_overclaim NOT PASSED (claims 'passed' for Magic on sky130A);
fail_voice NOT PASSED. Tests: 32 OK in the image (none skipped). Breaks: all 7 caught. The stub passed.json
files changed because Magic on SG13G2 now passes; the gap stub's wire moved to the solve's 84.75.
(vi) strict.screen and stricter name/parameter checks: continuation, $ and ; comments, leading blank or tab,
CR, control character, trailing backslash, quotes/braces/= in names and expressions in parameters refused by
name; case folded as ngspice folds it; a title line is not reached (the deck includes the netlist). A test for
each.
Gate hash (gates/run gate_hash, calib/gate, no pycache): 03ecc900e04e16323ad82284df162a5a7ea1840129a217675e8d27f220df46d0.

Measured: the kept runs under calib/gate/controls/, tie.py's printed rate, the tests and breaks.
Believed: case folding matches ngspice; not run through ngspice case by case.
For: the lead.

## 2026-12-10 00:35:35 -0700 | GX third round: the lead's two forgeries closed, commit 450a2e2 on gate-X

1. Parcel text in the gate's lines: check.clean() writes every unprintable character as an escape in every line
the gate prints (say and the header); check.pq() cuts each parcel string to a stated length where it enters a
message (prediction keys, offers, files.json paths, passed.json fields, node lists, every refusal's text, cut to
400). Offers' extractor and kit names must also be plain names (they go into paths the gate rmtrees). Tests:
Forged.test_parcel_text_cannot_start_a_line (the lead's stub, copied as tests/forge_ring.py) and
test_say_prints_one_line_whatever_it_is_given; break say_unescaped (clean() made the identity) is caught by both.
Taking out say's escaping alone is not caught, because pq escapes the key where it enters: two layers.
2. Tie record: read once at start (read_tie) before any parcel process; the guard now hashes controls/ too, except
the file whose device and inode match fstat of the gate's fd 1 or 2. Test Forged.test_forged_tie_is_not_believed_
and_the_guard_fails: "tie not run", FAIL guard naming controls/tie.json, NOT PASSED, exit 1.
3. prctl failing on Linux: the gate prints why, then GATE X: NOT PASSED, exit 1. Off Linux it prints "NOT closed".
4. Comment fixed; README (c) row carries the lead's sentence as given.
Runs on aibox, booked B0969 (released): tests 35 OK (none skipped); 8 breaks all caught; kept runs remade:
pass PASSED exit 0, fail_gap / fail_overclaim / fail_voice NOT PASSED. Only change in their text: the guard's
count, 43 to 56 files. aibox did not answer ssh for about 6 minutes around 00:15; the breaks were also run on the
host in that gap (that host run is where say_unescaped first showed "NOT CAUGHT" and was re-aimed at clean()).
Gate hash: 456770f2aaf8911f1a35999fc32b8aecf783245f8e28efc56cceaf8a76e9126f.

Measured: the kept runs and breaks under calib/gate/controls/, the tests' output.
Believed: nothing beyond what these show.
For: the lead.

## 2026-12-10 00:42:02 -0700 | GX round 4: merged da85df4; stopped at step 2 on two figures in the rests_on text

Merged da85df4 into gate-X (03c2d17), no conflict. Did not run seam_x_budget.py: two figures it quotes are not
what the gate prints. The plate self-check: the text says 0.45 percent seen; every kept run prints +0.66 %
(67.67 against 67.23 aF/um^2 at -m 0.003); 0.45 was an exploratory run of 2026-12-09 (ledger line 36), not the
gate's. The pair: the text says moved 0.66 percent; the gate prints "apart 0.65 %" (126.75 against 127.58). Both
figures came from authority.json's proposed text, which was mine. gates/run --no-tests on the merged tree:
3 FAILED, a bare CR in controls/breaks/say_unescaped.txt (mine; breaks.py now escapes its kept output, not yet
rerun) and two registry lines that fail by design while calib/gate exists and X is only reserved.

Measured: calib/gate/controls/pass.txt; gates/run --no-tests output.
Believed: nothing else in the rests_on sentences is off (68.78, 84.75, 18.8, 0.2 and 0.03 match the kept run).
For: the lead.

## 2026-12-10 00:55:32 -0700 | GX round 4 done: commit 8e09e52 on gate-X, entry.json written

Ran the lead's seam_x_budget.py (sha256 44e34b99... checked first) as given. Lines now read pass_lines.X only,
checked whole at start; wire_against_by_kit drives (c); refusals by name for a missing line, an unknown
reference, an unknown kit, a field solve without permittivities. authority.json lost proposed_pass_lines and the
per-kit wire_against. main wraps run(): an unexpected error ends on "FAIL gate ..." and NOT PASSED.
In the image on aibox (B0973, released): 38 tests OK; 9 breaks, all caught (new: widened_coupling_line,
main_unwrapped). Kept runs: pass PASSED, fail_gap, fail_overclaim, fail_voice NOT PASSED. Their text changed only
by losing the "is not in spec/targets.json" report lines and the guard's count, 56 to 57. The first pass and
fail_voice runs were cut when every desktop env/run was killed about 00:52 (the lead's note); both remade once
after, and every kept file ends on a verdict. gates/run --no-tests: exactly the two registry failures.
Gate hash a18aa72da0162b4c8e116f4147bef3e6a10f2f255c0b8ee6b1c42914a85df184; pass_lines.X hash
bf45066872bb8506248e6514a1c9abfbdd48b7f1062499819f39021695948b00. Entry: scratchpad/GX/entry.json, work
calib/flow.py.

Measured: calib/gate/controls/, build/gx/tests_r4.txt, build/gx/breaks_r4.txt, gates/run output.
Believed: nothing beyond these.
For: the lead.
