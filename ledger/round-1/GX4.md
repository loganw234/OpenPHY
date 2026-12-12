# GX4's ledger (gate X, fourth round, from WX's report)

## 2026-12-10 02:46:48 -0700 | Started; worktree checked; briefs and report read

Measured: `git log --oneline -1` in gate-X4 printed `e3970ae Seam: gate D registered, ...`; `git status --short`
printed nothing. check.py holds `good = moved and fails` and `missed.append("(c) wire C (no field solve)")`, as the
brief says (WX's plants 1 and 3 are not in this tree).
Believed: read brief-GX4, brief-machines-2, brief-gates-common, brief-GX, WX-report, GX.md's last two entries, the
gate's files, and WX's table_flow.py, wx_breaks.py and probe_breaks.txt (read, not run).
For: the lead.

## 2026-12-10 02:50:57 -0700 | Two probes on aibox: the kits' Magic files, KLayout-PEX's files, and Magic under scaled copies

Measured: `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gx4probe/probe1.py` (02:47, exit 0; output in
scratchpad/GX4/probe1.txt). sky130A.tech sha256 55fdebfa..., ihp-sg13g2-extract.tech 0f9116fe..., both as in
env/manifests and authority.json. Capacitance kinds in both extract sections: defaultareacap, defaultoverlap,
defaultperimeter, defaultsideoverlap, defaultsidewall (sky130A 27/105/21/165/21; SG13G2 25/174/25/258/24), and
one `cscale 1` each; no plain areacap/perimc/sidewall/overlap/sideoverlap; no capacitance line continued with a
backslash. KLayout-PEX: nothing under /foss/pdks/sky130A or /foss/pdks/ihp-sg13g2 whose path names pex; its
catalogs are only in its Python package, /usr/local/lib/python3.12/dist-packages/klayout_pex_protobuf/
(sky130A_tech.pb.json, ihp-sg13g2_tech.pb.json, tech/<kit>/capacitance/{nominal,low,high}.pb.json, ...), none in
env/manifests.
Measured: `... python3 -I -B gx4probe/probe2.py` (02:48, exit 0, 24 s; scratchpad/GX4/probe2.txt): the passing
stub's Magic on the 100/50/200/100/100 structures with every capacitance figure x2 and x1.5. Ratios x2 / x1.5:
SG13G2 plate top-bot 2.00269/1.50135 (100 um), 2.00525/1.50260 (50 um); wire_r C to 0 2.00001/1.50000; wire_r R
137.363 ohm unchanged at both; wire_c 2.00000/1.50000; pair coupling 1.99999/1.50000; pair to ground 2.12640/1.54794;
plate top to ground 1.06750/1.04843. sky130A: plate 2.00092/1.50046 and 2.00184/1.50092; wire_r R 178.393
unchanged; wire_c 2.00000/1.50000; pair coupling 1.99999/1.50000; pair to ground 2.07982/1.53005; top to ground
1.07223/1.05171. KLayout-PEX's numeric keys: area_capacitance, capacitance, perimeter_capacitance, dielectric_k
(the four of doubling.JSON_KEYS), plus offset, side_halo, thickness and others.
Believed: the pair's ground terms and the top plate's ground term do not follow the file linearly in Magic 8.3.706
(its fringe-shielding model), so the gate holds the plate per area, the wire, the pair's coupling and the long
wire's capacitance to the factor, the resistance to no change, and reports the pair's ground term.
For: decision 2 and 4.

## 2026-12-10 03:06:09 -0700 | The gate mended (not yet committed); first test and pass runs; booked B0986

Believed (what was changed, calib/gate/ only): check.py draws a seed (os.urandom, or --seed N), from it the factor
(1.50 to 3.00) and every structure's size (authority.json draw, draw_um per structure), prints them, draws the
layouts before the parcel's first process and guards them; references follow the drawn sizes; the plates are
plate_large/plate_small; each extraction file must be one of the kit's own (authority extraction_files, hash
re-checked when copied); the changed-file control extracts every structure again and holds plate per area, wire,
pair coupling and wire_r's capacitance to the factor, R to 1, all within doubled_ratio_within_percent; unclaimed
pairs only report; the ring's table and netlist read before the first process and guarded with MANIFEST.json;
__pycache__ guarded and parcel processes run with -B; the gate refuses a stdout/stderr that is a regular file;
plain_name by fullmatch. doubling.py scales by any factor and counts per kind; refuses a continued cap line.
fail_gap_flow.py is now Magic on SG13G2 with the m2-over-m1 overlap read for a 0.96 gap (the old table stub and
fail_gap_extract.tech removed). New stubs fail_ignores_copy_flow.py, fail_table_flow.py (WX's table, cell names
and files changed), fail_table_passed.json. tests/test_gate.py rewritten around a fake kit; tests/breaks.py works
on a copy, baseline first, 36 breaks. README and tie.py's "the chip" mended.
Measured: `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B -m unittest discover -s calib/gate/tests -t . -q`
03:00:51, exit 0, `Ran 75 tests in 30.534s` / `OK` (the first try, 03:00:04, failed 6: the fake flow read a
sidewall's offset as its figure; fixed in the test). Passing stub, seed 25, 03:01:31 to 03:03:18: `GATE X: PASSED`,
26 passed, 0 failed, 51 reported, in 99 s; every held control ratio 2.460 at factor 2.46, R 1.0000, the pair's
other term 2.602 (sky130A) and 2.684 (SG13G2); the output-file refusal did not fire with env/run's output
redirected on the desktop. Booked aibox B0986 03:05 to 04:15 (timesheet printed `BOOKED B0986`).
For: the lead.

## 2026-12-10 03:21:15 -0700 | First break run: 35 of 36; one test too weak, mended; controls started

Measured: `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B calib/gate/tests/breaks.py` 03:05:48 to
03:20:50, exit 1: `baseline: 75 tests, every one passed on the unchanged copy (Ran 75 tests in 23.659s; OK)`,
`breaks: 35 of 36 caught`; NOT CAUGHT: wire_total_counts_ground_only (tests exit 0). Cause: the test compared
3e-15 with 5e-15 by assertAlmostEqual at 7 places, which passes. The four femtofarad comparisons in test_gate.py
now compare the ratio to 1 at 9 places. Control runs started (scratchpad/GX4/controls.sh, seed 25, one at a time).
For: the lead.

## 2026-12-10 03:49:53 -0700 | Kept controls, tests and breaks on the final tree; committed 9452ec3; B0986 released

Measured: the six kept controls were run on aibox, seed 25, one at a time, from 03:21:10 to 03:31:32
(scratchpad/GX4/controls_run.txt). pass: `GATE X: PASSED` (exit 0). fail_gap, fail_overclaim, fail_voice,
fail_ignores_copy and fail_table: `GATE X: NOT PASSED` (exit 1), each for its stated reason. fail_gap missed
(a) plate at -43.8 %. fail_overclaim was held for claiming 'passed' on sky130A. fail_voice was refused on a
'.param' card. fail_ignores_copy: every control ratio was 1.000 where 2.46 was required. fail_table missed
(a)-(d) and its controls. Each of the six has the guard line "the 94 files". The kept files contain no
carriage returns. On the same tree: the tests ran 03:31:48 to 03:32:21, `Ran 75 tests in 28.491s` / `OK`. The
breaks ran 03:32:21 to 03:49:31, exit 0: `baseline: 75 tests, every one passed on the unchanged copy (Ran 75
tests in 28.845s; OK)`, `breaks: 36 of 36 caught`. gx4probe/ was removed. Committed 9452ec3 on gate-X4, with
a clean tree and no remote. Released B0986 at 03:49:53.
For: the lead.

## 2026-12-10 04:49:30 -0700 | GX5 (round 5): the real extractor with the kinds scaled apart, before the gate holds anything

Measured: brief-GX5.md and WX2-report.md read whole; gate-X4 at 9452ec3 with a clean tree. Booked aibox as B0995,
04:41 to 08:15. Read the kits' Magic files in the image (gx5probe/read_terms.py, not committed). The wires' layer,
default variant: SG13G2 is ihp-sg13g2-extract.tech line 213 'defaultareacap allm1 metal1 35.015' and line 214
'defaultperimeter allm1 metal1 39.584' (under line 189 'variants ()'). sky130A is sky130A.tech line 5320
'defaultareacap allm1 metal1 25.78' and line 5321 'defaultperimeter allm1 metal1 40.57' (under line 5265
'variants (),(orig),(si)'). In each file the copier tells five kinds apart: area, overlap, perimeter,
sideoverlap and sidewall. Real Magic ran through the passing stub on both kits at seeds 25, 101 and 2026, with
each kind scaled by its own drawn factor (gx5probe/kinds_apart.py; scratch g5_kinds.txt). Results:
- The plate per area moved by exactly the overlap kind's factor: 2.3600, 1.5600 and 2.5600 on both kits.
- The pair's coupling moved by exactly the sidewall kind's: 1.6200, 3.0000 and 1.5300.
- wire_c and wire_r moved by exactly the ratio the file's own area and perimeter terms give, to 4 places. The
  one difference: sky130A wire_r at seed 25 gave 2.6741 against 2.6740.
- R moved by 1.000000 every time.
- The pair's capacitance to the rest did not follow the file's terms. SG13G2 gave 3.0225, 2.2698 and 2.6234
  against a lone wire's 2.6818, 2.0269 and 2.3089. sky130A gave 2.8952, 2.1684 and 2.4967 against 2.6740, 2.0102
  and 2.2915. It is reported and not held.
The plate and the coupling follow their one kind, so there was no reason to stop. Separately, arithmetic only
(scratch sim_cheats.py, the gate's own draw and wire_ratio): over seeds 0 to 99999 on both kits, a flow that
multiplies every capacitance by the area kind's factor, or by the mean of the five, met all four held ratios 0
times. The most met by one draw was 2 of 4 for the area kind's factor and 3 of 4 for the mean. The tests ran on
aibox with the new draw and holds: 'Ran 87 tests in 32.594s', 'OK'.
For: the lead.

## 2026-12-10 05:49:24 -0700 | GX5: final tree, kept runs, tests, breaks; committed 41ea01b; B0995 released

Measured: all runs were made on aibox through env/run (-I -B), one at a time, on the final tree.
- Kept controls, seed 25, 05:04:58 to 05:16:02:
  - pass: 'GATE X: PASSED', 26 passed, 0 failed, 51 reported.
  - fail_gap: 'GATE X: NOT PASSED', 33/2/58.
  - fail_overclaim: 'GATE X: NOT PASSED', 25/1/51.
  - fail_voice: 'GATE X: NOT PASSED', 8/5/41.
  - fail_ignores_copy: 'GATE X: NOT PASSED', 17/11/51.
  - fail_table: 'GATE X: NOT PASSED', 11/26/59.
  - fail_one_number (new): 'GATE X: NOT PASSED', 17/11/51.
  - fail_mean (new): 'GATE X: NOT PASSED', 19/9/51.
  - Every guard line counts 98 files, and the kept files have no carriage returns.
- Tests, 05:16:03 to 05:16:44: 'Ran 101 tests in 37.083s' / 'OK'.
- breaks.py, 05:16:44 to 05:48:37, exit 0: 'baseline: 101 tests, every one passed on the unchanged copy (Ran
  101 tests in 32.656s; OK)' and 'breaks: 54 of 54 caught'. That line is kept in controls/breaks/result.txt, and
  controls/made.txt says which machine made each run and when.
- The lead's addition is in this commit: a file the gate reads and does not own is a FAIL by name (class
  NotOwned, 14 tests, 8 breaks).
- Committed 41ea01b on gate-X4, with a clean tree and no remote.
- The gate's hash, by gates/run's gate_hash arithmetic over calib/gate (91 files):
  4233784b9478ae6432e1baca504a95b3bf943bdf007a235727c6ee28aad5e542.
- B0995 released at 05:49.
- Removed the local __pycache__ folders that my desktop arithmetic run (sim_cheats.py, 04:43) wrote under
  calib/gate and spec. They are ignored by git, left out by env/run and gate_hash, and were never in a run.
For: the lead.

## 2026-12-10 07:03:02 -0700 | GX6: round 6 begun; Magic probes of the area and sideoverlap kinds; the new draw; arithmetic over 100000 seeds

Measured (aibox, env/run, -I -B; booking B1016 as OpenPHY/GX6, 06:32 to 08:15):
- The four planted errors are not in gate-X4 at 41ea01b (grep): no 'or within(ad / a, factors["area"]'; breaks.py
  has 'if hit:'; the README says 'would stay within the line'; the test rounds to 9 places.
- Probe one_kind.py (seeds 25, 101; each kind alone x 2): two Metal1 squares over the substrate, per area x 2.0000
  with the area kind alone and 1.0000 with any other; their edge x 1.999 to 2.000 with the perimeter kind alone.
  The plates' edge x 2.000 with the sideoverlap kind alone, but also x 1.0515 (SG13G2) and x 1.025 (sky130A) with
  the overlap kind alone.
- Probe side.py (seeds 25, 101, 2026, round-5-like range): a 2 um Metal2 strip beside a 20 um Metal1 plate. Its
  top-bot is 71.28 aF/um (SG13G2) and 107.58 aF/um (sky130A) at every length. Sideoverlap alone x 2: x 2.0000.
  Overlap alone x 2: x 1.0695 (SG13G2), x 1.0353 (sky130A). Area, perimeter, sidewall alone: x 1.0000.
- Probe side2.py (seeds 25, 101, 2026, 7, 1, 2, 3, draw 2.25 to 6.00 at 5/4): first copy over a second copy
  with the sideoverlap kind at 1 = the sideoverlap kind's factor to 4 places on both kits at every seed. The first
  copy over the kit's own file was 3.95 to 11.79 % above it. The second copy over the kit's own file equals the
  overlap kind alone over the kit's own file.
- sim6.py over seeds 0..99999 on both kits (200000 kit-draws): every cheating flow listed in the brief missed at
  least one line at every draw. Its least worst miss was 20.0 % (one structure answered by another kind's factor),
  12.8 % (wires answered by overlap), 41.8 to 55.6 % (one number, the mean, a kind left at 1, WX3's perimeter
  flow). Wires answered by the perimeter kind alone met their lines at every draw: the perimeter kind is 93 to
  96 % of the wire.
- The gate at seed 25 with pass_flow: 'GATE X: PASSED', 30/0/53. With fail_sideoverlap_flow: NOT PASSED; the side
  line is 1.000 against 3.75 on both kits.
Believed: the side's pull by the overlap kind is Magic 8.3.706's fringe rule reading the overlap figure. I did not
read Magic's source. The probes show only that the second copy cancels it at these seeds.
For: the lead.

## 2026-12-10 07:59:29 -0700 | GX6: committed c32bc58; controls pre-run; break run stopped at the lead's clock

Measured (aibox, env/run, -I -B; booking B1016 as OpenPHY/GX6, released 07:59):
- The ten controls at seed 25 on the uncommitted round-6 tree (06:59 to 07:16), two at a time: pass 'GATE X: PASSED'
  (30 passed, 0 failed, 53 reported); each fail_* 'GATE X: NOT PASSED', each for its own reason (README, "Why each
  failing stub fails"). fail_sideoverlap's first try ended at ssh 'Could not resolve hostname aibox' (exit 4) and
  was run again alone, 07:14 to 07:16. These outputs are the kept runs in c32bc58.
- The tests, 07:18 to 07:19: 110 tests, OK. After adding NotOwned.test_the_guard_line_carries_no_count: the
  trial break runs (gx6probe/subbreaks.py, not committed) gave 19 of 20 (count_back_in_the_guard_line not caught,
  07:20 to 07:27), then 53 of 53 with that test (baseline 111 tests OK; 07:27 to 07:45). Together every one of the
  72 breaks was caught once, on trees that differ from c32bc58 only in that test and the README.
- The whole break run on c32bc58 began 07:46:08; its baseline passed (111 tests); I stopped it at 07:59 by its task
  (TaskStop), because the lead's word (about 07:58) was one process at a time and every run ended by 08:15, which
  it would not meet. It wrote nothing into the tree (git status clean afterwards).
Believed: env/run's watcher ended the run inside the container on aibox when ssh closed (env/run TIED). I did not
look on aibox.
Left: the whole break run on the final tree; the kept runs made again last on the committed tree with a second
fresh run compared by steady(); the hash.
For: the lead.

## 2026-12-10 10:23:00 -0700 | GX6: correction to 07:59; tests twice; the whole break run, 72 of 72

Measured:
- Correction to the entry of 07:59. Stopping the break run's task at 07:59 did not stop it. Its files reached the
  worktree: calib/gate/controls/breaks/result.txt is dated 08:07:37 and ends "breaks: 72 of 72 caught" (55 files
  changed, 19 new). So it ran on aibox until about 08:07, before 08:25 but past the lead's one-process rule from
  07:58. The 07:59 entry's "it wrote nothing into the tree" held only at 07:59. I put those files back to
  c32bc58's (git checkout and clean) at 09:53 and kept none of them.
- env/run brings back the files a run wrote, not those it removed: doubled_and_made_or.txt, a stale break file,
  stayed in the worktree. Removed by hand (git rm). The README says so. Committed with the sentence the lead asked
  for, in authority.json and the README (range and ratio chosen after the margins were seen): 5d7b67e.
- The unbroken suite twice on 5d7b67e (aibox, env/run, -v; 09:54:39 to 09:57:18, one after the other): 111 tests,
  OK each time. Test ids are the same 111 in the same order, and the whole output is the same except the "Ran"
  line.
- The whole break run on 5d7b67e (booking B1043; 10:00:06 to 10:22:10, exit 0, 2 processes): "baseline: 111 tests,
  every one passed on the unchanged copy (Ran 111 tests in 66.249s; OK)"; last line "breaks: 72 of 72 caught".
  Committed as d4c44b3.
For: the lead.

## 2026-12-10 11:01:05 -0700 | GX6: the ten kept runs made again last; second runs equal under steady(); round 6 complete

Measured (aibox, env/run, -I -B, one process at a time; booking B1043, released 11:01):
- The ten controls at seed 25 on d4c44b3 (clean tree), one at a time, 10:22 to 10:39 (round A), then a second fresh
  run of each, 10:39 to 10:58 (round B). Every verdict is as it must be: pass PASSED (30/0/53), each fail_* NOT
  PASSED with the counts of the kept runs before. A against B under gates/run's steady() (copied exactly): no line
  differs in any of the ten. The kept runs of c32bc58 against A: also none.
- Wall time of the ten through env/run, one at a time: 1007 s (round A) and 1159 s (round B). The gate's own "in N
  s" lines add to 919 s for round A. Not measured: the seam's `--controls=X --jobs 1`, which this branch's
  gates/run does not have.
- Round A committed as the kept runs, with made.txt: 0c23c23. The tests after it: 111, OK. git status clean.
- `python -I -B gates/run --hash` at 0c23c23: X f6466500c773f3818099fe5d66be4615cfd8be9a1e9770b8d308617dd29b437d;
  X pass_lines bf45066872bb8506248e6514a1c9abfbdd48b7f1062499819f39021695948b00.
For: the lead.

## 2026-12-10 13:12 | GX7 started: round 7 of gate X (brief-GX7.md, WX6-report.md)
Measured: `git merge seam-5` on gate-X4 was a fast-forward to cdfc616 (tree clean before). The suite in the image on aibox (B1099, booked 13:04 to 17:04 as OpenPHY/GX7), on the uncommitted round-7 tree at 13:05: `Ran 148 tests in 104.382s`, `FAILED (failures=2)`: AuthorityNumbers.test_the_numbers (the "measured" texts not yet written, as intended) and PairChecks.test_table_keyed_by_the_cell_name_fails_a_to_d (F7 then ended the pair at the refusal; changed since to refuse and go on).
Measured: GX7's probe, part 1 (part inputs on the image's kit files, aibox, 13:10): the 19 figures as read differ from authority.json's by 0 (relative); the 7 hand figures by at most 2.99e-05 relative (sky130A's er 3.9 plate), against the line 1e-4.
Believed: the four plants of WX6's copy are not in this tree: check.py:54 catches BaseException in _load; test_gate.py's Modules "raises" case raises SystemExit('GATE X: PASSED'); README.md's table says "12.8 % off"; the limit "Each kind is held on one layer pair" is in "What the gate cannot see".
For: GX7, F1 to F9.

## 2026-12-10 13:20 | GX7 probe: the numbers' measurements, the halfwidth, the counts
Measured (gx7probe/probe.py, not in the tree, one process in the image on aibox, started 13:10:00, B1099): the passing control (pass_flow.py, pass_passed.json, pass_ring.py, seed 25) through check.run in the probe's process, every subprocess timed: exit 0, GATE X: PASSED, 81.5 s; the 34 flow extractions 21.8 s together, the longest 0.77 s (extract magic sky130A plate_large with the copies); offers and files 0.3 s; pass_ring.py predict 0.11 s; 9 FasterCap solves 56.9 s, the longest 25.25 s; tool probes magic 0.02 s, FasterCap 0.00 s, ngspice 0.01 s.
Measured: part solve alone at halfwidth 20, 30, 40 um: wire 84.7009, 84.7502, 84.7716 aF/um; pair 127.5824, 127.5849, 127.4869 aF/um; every self-check PASS at all three (51, 58, 61 s).
Measured: part inputs on the image's files: the 19 figures as read equal authority.json's (relative difference 0); the 7 hand figures within 2.99e-05 (largest sky130A er 3.9 plate).
For: GX7 F4 (authority.json numbers' "measured", README's table), F8 (counts below).

## 2026-12-10 13:34 | GX7: correction to the entry above headed 13:20
The entry headed "13:20" was appended at 13:33 by a slip (a draft file appended before its rewrite); its time was not from `date`. Its lines are as read from probe1.txt, with two corrections: "offers and files 0.3 s" is the sum of 3 processes, the longest 0.11 s; "(counts below)" points to this entry.
Measured (the same probe run, 13:10:00 to 13:17:35, seeds 0 to 99999, 198 s): WX's table meets on SG13G2 (b) 13433, (c) 13790, (d) 13823, all three 268, (a) 4758, per area <= 0 19797; on sky130A (b) 13512, (c) 13861, both 1882, per area <= 0 19737; the table's control met every held line at 0 draws on either kit; the wires by the perimeter factor alone meet both wire lines at 100000 on each kit and on both; the wires with the area kind at 1 at 88126 (SG13G2), 100000 (sky130A), 88126 (both).
Measured (gx7probe/count10k.py, aibox, 13:27:51 to 13:31:32, 11.5 s of counting): the same over seeds 0 to 9999: SG13G2 (b) 1305, (c) 1342, (d) 1402, all three 24, (a) 489, per area <= 0 1970; sky130A (b) 1335, (c) 1357, both 182; wires P 10000/10000/10000; wires A 8843/10000/8843. The test ChanceAndGap holds these (10000, not 100000, which added about two minutes to every suite run).
Measured (aibox, 13:18:21 to 13:24:11, uncommitted tree, ChanceAndGap then at 100000): `Ran 149 tests in 245.659s`, `OK`.
Measured (aibox, 13:24:11 to 13:27:41): check.py with gx7probe/overflow_flow.py (the passing stub with sky130A plate_large's first capacitance written 1e309) and a passed.json claiming SG13G2 only: exit 0; "magic on sky130A, plate_large [not claimed in passed.json]: refused: ... '1e309' is not a positive finite value"; GATE X: PASSED.
For: GX7 F1 (the lead's test in the real gate), F8 (README counts).

## 2026-12-10 14:25 | GX7: committed 7c60338; the controls on the round-7 tree before the commit
(The header "13:34" of the entry above was written at 13:33:32 by `date`; the 13:34 was not from `date`.)
Measured (aibox in the image, controls7.sh, one run at a time through the start gate, on the uncommitted tree whose calib/gate differs from 7c60338 only in README.md's fail_table paragraph): pass 13:32:48 to 13:39:01, fail_gap to 13:48:08, fail_overclaim to 14:00:15, fail_voice to 14:12:27, fail_ignores_copy to 14:19:50, fail_table to 14:21:34. Under steady(), against the kept runs of round 6: pass (91 lines), fail_gap (110), fail_overclaim (91), fail_voice (62), fail_ignores_copy (93) equal; fail_table differs (68 lines, 107 against 110), first at line 30: the plate's per area -15.95 is now refused by name; the control's lines name the figure not above zero (-15.95 before) and the long wire's capacitance 0 before, where round 6 printed the gate's ZeroDivisionError as the flow's failure.
Measured: the script printed "exit 0" for each: its `$?` came after `$(date)` in the same echo, so it is date's, not the gate's. controls7b.sh keeps the gate's exit code.
Measured: 7c60338 committed at 14:22 (git log); git status clean after it; gx7probe/ removed from the tree first (copied to the scratch directory).
Measured: TimeSheet B1099 extended to 21:30 (aibox is loaded: one control took 7 to 12 minutes, the suite about four).
Believed: the four previews still running (fail_one_number, fail_mean, fail_perimeter, fail_sideoverlap) are of the same uncommitted tree.
For: GX7 F6 (fail_table remade), F9 (the commit of each run).

## 2026-12-10 14:53 | GX7: the last four previews; the tests twice on 7c60338
(The header "14:25" of the entry above was written at 14:22:56 by `date`; the 14:25 was not from `date`. From here the headers are made by `date` in ledger_add.sh.)
Measured (aibox in the image, tests7.sh, on 7c60338, git status clean): the preview's last four: fail_one_number to 14:25:35, fail_mean to 14:29:14, fail_perimeter to 14:35:34, fail_sideoverlap to 14:41:51; each equal under steady() to its round-6 kept run (93 lines each). So of the ten, fail_table alone changes.
Measured: the tests, first run 14:42:03 to 14:49:31: `Ran 149 tests in 114.878s`, `OK`; second run 14:49:31 to 14:53:15: `Ran 149 tests in 114.023s`, `OK`. The 149 test names (as unittest prints them in parentheses) are the same in both, every one ok.
Believed: the breaks this round adds or touches (42, in four groups G1 to G4, selection7.txt) run next in the same chain, one at a time.
For: GX7, the report (tests twice on the final tree).

## 2026-12-10 15:14 | GX7: breaks G1; two test commits
Measured (aibox in the image, breaks.py --only G1 (11 breaks: the five wx6_* and six f1_*), sent 14:53:45 from 7c60338, before my edit of test_gate.py at 14:54:34; ended 15:12:53): baseline `Ran 149 tests in 93.421s; OK`; "breaks: 10 of 11 caught". wx6_zero_before_passes NOT CAUGHT: with held() returning 0 for a zero before, its FAIL line is still printed and the tests held only the line, while the pair's result became "passed".
Measured: 31f7492 (14:54, a test of the Metal1 squares' per area with the changed copies, which F7 asks for and no test held) and 76f1661 (15:13:52 edit, committed 15:14: Causes and PerArea now hold the pair's result and its count of control failures). G2 was sent at 15:13:46, six seconds before that edit: which test_gate.py it carried is not known; G1 and G2 are run again on 76f1661 after G3 and G4 (chain7b.sh).
For: GX7 F2 (each guard has a test that fails without it), F7.

## 2026-12-10 16:18 | GX7: breaks G2, G3, G4
Measured (aibox in the image, breaks.py --only, one run at a time through the start gate): G2 (f3_* and f4_*, 11; sent 15:13:46, its test_gate.py 31f7492's or 76f1661's) 15:12:53 to 15:35:14, baseline `Ran 150 tests in 105.300s; OK`, "breaks: 11 of 11 caught"; G3 (f5_* to f9_*, 10; on 76f1661) to 15:56:57, baseline 150 tests OK, "breaks: 10 of 10 caught"; G4 (the five that round 6 caught by ERROR alone, and the five old breaks whose text this round touched; on 76f1661) to 16:17:41, baseline 150 tests OK, "breaks: 10 of 10 caught". No break in G2 to G4 was caught by an ERROR; none printed an errored test.
Believed: chain7b.sh, started 16:17:51, runs G1 and G2 again on 76f1661, then the tests twice, then fail_table twice.
For: GX7 F2, F3, the report.

## 2026-12-10 17:12 | GX7: G1 and G2 again, tests twice, fail_table twice, 6529d93, hash
Measured (aibox in the image, chain7b.sh, one run at a time through the start gate, all on 76f1661 with git status clean): G1 again 16:17:52 to 16:38:48, baseline `Ran 150 tests in 103.348s; OK`, "breaks: 11 of 11 caught" (wx6_zero_before_passes now caught by Causes.test_no_capacitance_before); G2 again to 17:00:25, baseline 150 OK, "breaks: 11 of 11 caught", each break's catchers the same as in the first G2 run; no errored test said in either.
Measured: the tests, 17:00:26 to 17:03:07 `Ran 150 tests in 106.650s`, `OK`; 17:03:07 to 17:05:44 `Ran 150 tests in 113.220s`, `OK`; the 150 names the same in both, every one ok (149 of 7c60338's and PerArea.test_squares_with_the_changed_copies).
Measured: fail_table on 76f1661, sent 17:07:30, ended 17:08:47, exit 1, GATE X: NOT PASSED; again sent 17:10:00, ended 17:11:10, exit 1; the two equal under steady() (110 lines), and equal to the preview of 13:32 to 14:21.
Measured: committed 6529d93 (controls/fail_table.txt from the 17:07:30 run, made.txt); git status clean; `python -I -B gates/run --hash`: X af84a7ba947bb322e80c904d5fc4ef6d5545942d8ca908359e98197beccc7376, X pass_lines 0a52db799495595c51d12d0cc6c953f0ebf5a55305f32400bb17a30d41085a40 (the registry holds gate f6466500..., pass_lines 0a52db79...). B1099 released 17:11:50.
For: GX7's report; the lead (registry gate_sha256 for X).

## 2026-12-10 20:14 | GX8: first run of the round's tree (probe; 20 failures)
GX8 (round 8 of gate X), first run of the round's working tree, from a second worktree (gate-X4-run, HEAD
c3bd7db plus the working changes copied in), aibox in the image through the start gate (20:03:52 to 20:08:43).
Measured: python 3.12.3 in the image. After check.py's top imports, `importlib` and `sitecustomize` are already in
sys.modules, `struct` and `ctypes` are not; sys.path is /usr/lib/python312.zip, /usr/lib/python3.12,
/usr/lib/python3.12/lib-dynload, /usr/local/lib/python3.12/dist-packages, an editable install's path hook
('__editable__.kqcircuits-4.9.14.finder.__path_hook__'), /usr/lib/python3/dist-packages. The self-check as first
written named Debian's /usr/lib/python3.12/sitecustomize.py (a link to /etc) as foreign: 20 tests failed of 195
("Ran 195 tests in 183.508s", "FAILED (failures=20)"), every one from that, the README's placeholder measured
texts, or the harness test's 'Ran' line. strict.effective_r on complete graphs of 50, 100, 200, 400 nodes: 0.04,
0.39, 2.46, 22.01 s; chains of 200 and 2000 resistors: 0.04 and 5.44 s; a netlist of 19999 lines, 466623 bytes read
by read_rc_netlist in 0.32 s.
Believed: the round's code is otherwise as written; the fixes (Python's directories as given and as real paths;
the start names doubling and spec; the measured texts) are checked by the next run.
For: GX8's report, sections A, C.4, E.

## 2026-12-10 20:14 | GX8: second run, tests OK, tie's loading
GX8, second run from the run copy (20:10:34 to 20:13:46): the gate's tests, then tie.py's loading probed.
Measured: "Ran 196 tests in 144.231s", "OK". tie.py loaded check.py by its path; check.strict is tie's strict;
sim/__init__.py, sim/kits.py and sim/spice.py loaded by check.load_file, sim.spice.kits is sim.kits, spice.run
callable; no entry of sys.path under the tree; foreign_modules() listed only __main__ (the probe), sim, sim.kits and
sim.spice (tie is not the gate's process, and its own loading of sim is outside the gate's list).
Believed: the edits made after this run was copied (ImportPath with --only passed, the resistor solve's
neighbour list, README text) are checked by the round's final run.
For: GX8's report, section A.

## 2026-12-10 22:33 | GX8: final run (tests twice, 45 breaks, controls twice); commits 23ddbfa, a36e474
GX8, the round's final run, one start through the start gate from the second worktree (gate-X4-run) checked out
at the round-8 commit 23ddbfa (untracked gx8probe/ only), aibox in the image, booked B1182 as OpenPHY/GX8;
20:14:20 to 22:32:20 -0700 on the desktop's clock (the run's own stamps are aibox's, +0100).
Measured: tests 1 "Ran 196 tests in 143.001s", "OK" (20:16:21 to 20:18:45 -0700). breaks.py --only with the 45
breaks this round adds (36) or touches (9 of the 17 listed as touched; the other eight are older breaks of the same
families not rerun), workers 1, 5953 s: baseline "196 tests, every one passed on the unchanged copy", last line
"breaks: 45 of 45 caught by a failure; 0 caught only by an error (the breaks named with --only; no kept file
written)". The ten controls run twice (21:57:59 to 22:14:20 and 22:14:20 to 22:30:06): pass "GATE X: PASSED" exit
0 both times, the nine others "GATE X: NOT PASSED" exit 1 both times; the two sets equal under steady() (compare_dirs.py,
"differing: 0 of 10"); against the round-7 kept runs each differs only in the header line round 8 changed (and the
times). Tests 2 "Ran 196 tests in 124.272s", "OK"; the 196 test names of the two runs are the same (cmp). tie.py's
loading probe as in the second run. The first set was copied into calib/gate/controls/ and committed as a36e474.
gates/run --hash at a36e474: "X a2755c822949f92e19ef0271c558407daa734c859729fff33127984a6f1abe23", "X pass_lines
0cdc07c7c7ef705b25bf92aa94cc6a2936cbb89a9e6211d37e84ba3d7b28cbc2".
Believed: the registry's X entry wants only gate_sha256 changed to a2755c82... (pass_lines unchanged; the controls'
commands, musts and kept paths unchanged). Not done: gates/ is outside this round's brief.
For: GX8's report; the lead (registry).

## 2026-12-10 22:52 | GX8: the eight remaining touched breaks, 8 of 8
GX8, the eight touched breaks left out of the final start, run in one more start from the same run copy (at
23ddbfa; a36e474 differs only in controls/), aibox in the image, 22:33:33 to 22:52:09 -0700, booking B1182.
Measured: breaks.py --only f4_numbers_unknown_taken, f3_harness_counts_errors, f3_harness_errors_not_said,
f1_netlist_decode_unnamed, f1_spice_value_by_power, reader_takes_dot_cards, harness_keeps_failed_baseline,
main_unwrapped, 1024 s: baseline "196 tests, every one passed on the unchanged copy (Ran 196 tests in 113.728s;
OK)", last line "breaks: 8 of 8 caught by a failure; 0 caught only by an error (the breaks named with --only; no
kept file written)". Booking B1182 released after this entry.
Believed: with the 45 of the final start, every break this round adds (36) or touches (17) has been run once on the
round-8 code and is caught by a failure.
For: GX8's report.

## 2026-12-11 02:44 | GX9: probe, three starts, commits 9aca314 to 52a5948
GX9 (round 9 of gate X), runs on aibox in the image through the start gate (name GX9), each from a fixed copy
(git archive of a commit) plus a driver under gx9probe/ in the copy only; bookings B1252 (00:50-02:34) and B1287
(02:34-02:44), released. Load 9 to 13.5 (/proc/loadavg) throughout.
Measured: probe 1 (a271098 copy with probe files, 00:50:52-00:51:44): magic, FasterCap, ngspice found in
/foss/tools/bin, resolved into /foss/tools/{magic,rftoolkit,ngspice}/bin, every file and directory above uid 0 and
not writable; PATH's first entry /headless/.local/bin absent, /headless/.local writable. gates/run --controls=X
--no-tests with two forging stub flows registered in the copy: both "not passed, as it must"; forged
"GATE X: PASSED" lines appeared in gates/run's own output; direct runs through a pipe: the setsid flow's line came
after the gate's NOT PASSED, exit 1.
Suite at 9aca314 (00:58-01:00): "Ran 217 tests in 141.696s", "OK". Start 1 at ecdb468 (01:01-02:00): suite_a
"Ran 217 tests in 145.370s" OK; pass, fail_gap, fail_sideoverlap twice, PASSED/NOT PASSED/NOT PASSED, each equal
to its kept run under steady(); breaks "16 of 17 caught by a test's own assertion; 1 only by an error or a
vanished test; 0 missed". Start 2 at 95d547e (02:00:43-02:34:22): suite_b "Ran 217 tests in 150.622s" OK, names
equal to suite_a's; breaks "12 of 14 caught ...; 2 only by an error ...; 0 missed". Start 3 at 52a5948
(02:34:46-02:44:13): suite_c "Ran 217 tests in 146.792s" OK, names equal to suite_b's; breaks "2 of 2 caught by a
test's own assertion; 0 only by an error or a vanished test; 0 missed". gates/run --hash at 52a5948: X 0dc2c003...,
pass_lines 0cdc07c7....
Believed: every new break is caught by a test's own assertion on the test code at 52a5948 (the 14 caught at
ecdb468 or 95d547e were not run again after the two later test-only commits). Not run: eight touched older breaks.
For: GX9's report.

## 2026-12-11 07:19 | GX10: gate X round 10 done, not verified
GX10 (gate X, round 10), branch gate-X4: seam-5 (a0c5959) merged as bba89eb; commits 1e1472c, 0d061b9, d3d8c24, 6c8e5a8.
Measured: run 1 (aibox, pinned image, 2026-12-11 05:42:09 to 05:44:51 -0700): under env/run's PATH a bash planted in /headless/.local/bin is not on PATH and no mark was made; with /headless/.local/bin first, and with a link to it first, the gate printed its closed line, then "FAIL gate PATH entry ... can be written or made by this user (the entry itself)", then GATE X: NOT PASSED, no version line, no mark. env/inside.py check: ENVIRONMENT: as pinned. /headless/.magicrc and /headless/.spiceinit mode 666.
Measured: run 3 (05:48:58 to 06:47:31 -0700, load 6.2 to 8.2): baseline 239 tests OK; breaks --only, 20 of 20 caught by a test's own assertion (all eleven WX9 breaks the suite had let through, f_numbers_whole_taken mended, and nine of the round's own).
Measured: run 4 (06:48:26 to 07:15:28 -0700, load 5.2 to 22.8): the ten controls made afresh on d3d8c24 and again; ten of ten equal under gates/run's steady(); figures script, 247 runs of digits in the changed prose.
Measured: run 5 (07:15:58 to 07:18:40 -0700) on 6c8e5a8: suite 239 tests OK in 131 s; gates/run --hash: X 9175471ab1550d4b16176baf07d838b2259a48d1ba2651672fa77579ad8c14a3, X pass_lines 0cdc07c7c7ef705b25bf92aa94cc6a2936cbb89a9e6211d37e84ba3d7b28cbc2.
Believed: the other 182 breaks of the list, 12 of them touched or added this round and not run, hold; the lead's whole run says.
For: the lead (registry entry for X; the whole list of breaks).

## 2026-12-11 07:19 | GX10: correction, breaks not run
Correction to the entry above: the breaks touched or added this round and not run are 24, not 12 (20 of the round's own or re-quoted: a10_owner_not_counted, a10_root_not_looked_at, a10_entry_not_checked, a10_relative_entry_taken, a10_empty_entry_taken, a10_interpreter_unchecked, a10_fastercap_absent_taken, b10_gate_keeps_the_mask, b10_flow_unblock_dropped, b10_quit_left_ignored, b10_below_not_ended, b10_group_of_minus_one_killed, d10_harness_frame_anywhere, f5_plate_figure_unheld, f_plate_tolerance_06, f9_slack_negative, f9_slack_removed, f9_slack_widened, a9_members_session_dropped, a9_members_group_dropped; and a9_zombies_counted, f_harness_only_error_not_said, f9_harness_vanished_unflagged, f3_harness_counts_errors, re-quoted). The list now holds 202 breaks.
Believed: each is caught; the lead's whole run says.
For: the lead.
