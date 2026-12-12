# GF1 ledger: the gate for parcel F1 (the ring)

## 2026-12-09 22:14:30 -0700 | Start: briefs read, worktree checked, aibox ready

Read whole: brief-GF1.md, brief-gates-common.md, brief-gates-cells.md, brief-machines.md, and the lead's
corrections in my instructions (worktree at b95e4db; the phase_spacing_note's last sentence is wrong in
words, line is the share of the period and the ps beside it; gate A's SPICE FO4 121.4 ps slow against
96.7 ps from Liberty, unverified, no line to be adjusted). Read PLAN D12, D13, section 6 (P0, F1's row),
model/gate/, gates/parcels.json, gates/run (run_one, run_gates), sim/spice.py, sim/kits.py, sim/smoke.py,
spec/profile.py and its schema, spec/targets.json pass_lines.F1, margin_d13, stand_ins. Lead ledger tail read
(last entry 21:56, aibox set up).

Measured: git log --oneline -1 in gate-F1: b95e4db. OPENPHY_ENV_HOST=aibox python -I env/run --check:
  "ENVIRONMENT: as pinned", exit 0, 17 s (22:13:49 to 22:14:06).
Believed: nothing yet.
For: the record.

## 2026-12-09 22:36:35 -0700 | Design fixed (before any control is run); the lead's rule on the parcel's voice taken in; first runs slow

The interface. The parcel's generator (cells/ring/generate.py) is run by the gate as its own process
(bare environment: no PDK_ROOT, PATH only the Python's own directory) with --profile, --supplies (a file the
gate writes, naming D12's two options and their voltages) and --out DIR. It writes one stage netlist per option,
DIR/ring_stage.<option>.spice, and DIR/prediction.json (per option the predicted stage delay and frequency, and
which option it claims). The gate reads only those files. The stage is one subcircuit, ring_stage, ports
inp inn outp outn vdd vss vctl; the GATE wires four of them into the ring (one crossing), attaches the loads on
the eight phase nodes, drives vdd at the option's voltage and vctl from 0 V to that voltage, kicks it, runs the
transient and writes the waveforms. So the loads are on the ring's own nodes and the parcel declares nothing.
Netlist allow-list (the lead's 22:15 rule): comments, .subckt/.ends, X lines to the kit's devices or the
file's own subcircuits, parameters w l ng m b as plain numbers; mm_ok refused if set and written =1 by the
gate on every device; every other card and element letter refused by name.

Stage input capacitance: measured by the gate in the unloaded ring, as the charge through a zero-volt source in
series with a stage input per transition over the driving node's swing (Miller included).

Decided now, before any run of it: the doubling control predicts T(2L) = 2T(L) - T(0) (period linear in the
attached load, from the runs at 0 and L) and holds the measured fall from L to 2L within 10 percent of the
predicted fall. Process swap: the reach point with ff for ss must rise at least 5 percent. Spacing: 30 seeds,
figure max(mean+3sd) - min(mean-3sd) over the eight phases, against 0.0075 turn; 90 percent interval of sd by
Wilson-Hilferty printed beside it. Supply options: core 0.90 V at slow / 1.00 V at fast (D12's 'perhaps'),
I/O-fed: the profile's core_v (1.2 V) at every corner. All in authority.json, marked assumed or allotted.

Measured: aibox, ngspice-47, a CML ring of 20 devices: 3008 timepoints at a 1 ps max step take 28 to 63 s
  (matrix load is almost all of it, about 5.6 ms a point, PSP through OSDI), so a 1 ps step for every run is
  out; at a 5 ps max step a 6 ns run took a few seconds. My first desktop run was stopped (the desktop had
  five other gate containers running); I stopped only my own container (741e236d9f35, mounting gate-F1).
  First trial ring (4 um pair, 6 um tail, rppd 520 ohm, 0.9 V) does not oscillate: loop gain too low.
Believed: a CML ring with poly loads is the likeliest to reach 1.92 GHz at 0.9 V; not shown yet.
For: the gate's README and the report.

## 2026-12-09 22:51:38 -0700 | First rings: a current-mode stage at 1.2 V reaches 2.49 GHz loaded; at 0.9 V it does not start

Measured (aibox, cells/ring/gate/_dev/proto.py, 6 ns runs, 5 ps max step, slow corner ss 125 C; load = 4 x the
  stage input measured in the unloaded ring; scratch, not the gate):
  - current-mode stage, pair 8 um, tail 20 um, rppd 1 x 2.5 um (650 ohm) loads, vctl = supply:
    1.2 V: unloaded 8.21 GHz, stage input 16.2 fF, loaded 2.486 GHz, swing 1.63 V differential pp, 4.79 mA.
    0.9 V: no oscillation (swing 0.0000 V). Same with 1 x 1.5 um loads at 0.9 and 1.2 V: no oscillation.
  - pseudo-differential stage (no tail, vctl on p loads, cross-coupled p pair): 0.9 V unloaded 1.62 GHz,
    loaded under 4 cycles in the window; 1.2 V unloaded 2.95 GHz, loaded 1.324 GHz.
  - 12 runs of 6 ns took 342 s with 3 at once on aibox (about 85 s a run when shared).
Believed: the I/O-fed option (1.2 V) can carry D13's line with this stage; the core option at 0.9 V needs a
  different stage and may not reach it (PV2's judgement in the plan). Tail-current control may not tune wide
  enough to reach 1.25 GHz at the fast corner; a sweep is running.
For: the passing stub.

## 2026-12-09 23:03:00 -0700 | FOR THE LEAD, at once: parallel ngspice runs are slowed up to 10x by OpenMP threads; OMP_NUM_THREADS=1 cures it

ngspice-47 in the image evaluates the OSDI models (PSP) with OpenMP and takes every core by default. Three
ngspice processes at once on aibox (12 threads) each spawn 12 threads; with other agents' runs there too the
machine is oversubscribed many times over. The same deck, same machine, same minute:
Measured (aibox, cells/ring/gate/_dev/time2.py, one 6 ns ring transient, 28 devices):
  alone, default threads: 0.6 to 1.6 s a run (four settings).
  three at once, default threads: 74.1, 64.4, 15.4, 59.0 s.
  three at once, OMP_NUM_THREADS=1: 14.7, 13.6, 8.3, 6.5 s. Results identical to the digit printed.
  Earlier, three at once (default) gave 85 to 130 s a run.
Believed: every agent running several ngspice processes at once (on aibox or the desktop) is losing most of
  its time this way and slowing everyone else; sim/spice.py could set OMP_NUM_THREADS=1 in the environment it
  passes to ngspice (a change to sim/, the lead's). Gate F1 sets it in its own process environment before any
  run, which sim/spice.py passes on.
For: the lead, now; every circuit gate-writer.

## 2026-12-09 23:14:29 -0700 | The lead's rule of 23:05 taken in: set num_threads=1 in every deck the gate writes

bench.ring_deck now writes 'set num_threads=1' first in its .control block (the gate's harness only; the
parcel's allow-list is unchanged). The lead reports GF4's measurement that OMP_NUM_THREADS from outside does
nothing. My entry above compared default against OMP_NUM_THREADS=1 with three runs at once and saw 74/64/15/59 s
against 15/14/8/7 s; with aibox's load average near 38 tonight (the lead's figure) two back-to-back sets of
three runs are not a controlled comparison, so I withdraw the cause I gave there: the variable may have done
nothing and the load fallen between the two sets. check.py still sets the variable; it costs nothing.
Measured: nothing new.
Believed: as above.
For: the lead.

## 2026-12-09 23:22:00 -0700 | The passing stub's stage chosen; a gate run started; thirteen deliberate breaks all caught

With 'set num_threads=1', 48 six-ns runs took 26 s on aibox (three at once), against about 85 s a run before.

Measured (aibox, scratch cells/ring/gate/_dev/proto.py, 6 ns runs, load 4 x measured stage input):
  - current-mode stage with poly loads, tail control, 1.2 V: slow 2.440 to 2.486 GHz (vctl 0.7 to 1.2 V),
    fast 2.977 to 3.081 GHz: tail current hardly tunes it; it cannot cover 1.25 GHz at the fast corner.
  - symmetric loads (diode p plus p on a bias node made in the stage from vctl), pair 12 um, tail 36 um,
    loads 10 um, 1.2 V: slow 1.354 GHz (vctl 0.58) to 2.326 GHz (1.2); fast 1.305 GHz (0.52) to 2.699 (0.65)
    and 3.762 (1.2). Stage input 24.95 fF slow, 26.24 fF fast. Below those control points the ring still
    starts but too slowly for a 6 ns window. Loads 6 um: slow top 1.790 GHz.
  Taken as the passing stub (stubs/ringstub.py, sized from the profile; the constants LOAD_K and CAP_PER_UM
  back-fitted so the stand-in profile gives these sizes; said so in the file).
  - cells/ring/gate/tests: 32 tests, OK. Breaks (scratchpad/GF1/breaks.py, each applied alone and restored):
    13 of 13 caught: doubling one-sided; spacing line x1.5; cover's monotonic check skipped; cover's hole check
    skipped; reach line x0.95; plain verdict at another line; process swap any-direction; prediction's
    frequency unchecked; sources let through; unnamed cards let through (first form of this break, '.meas'
    taken off the list, survived because the general rule still refused it; a test for unnamed cards added);
    mm_ok not written; repeated vector in the table; swing floor dropped.
Believed: the stub reaches the row's line at the I/O-fed option with about 20 percent to spare; whether its
  spacing under mismatch is inside 0.0075 is not known yet.
For: the report.

## 2026-12-09 23:31:07 -0700 | First whole run of the gate on the passing stub: reach 2.326 GHz at 1.2 V; the spacing guard had a bug

Measured (aibox, booked B0963 shared 23:30 to 01:30; OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I
  cells/ring/gate/check.py --profile cells/ring/gate/profiles/ihp-sg13g2.standin.json --generator
  cells/ring/gate/stubs/pass_ring.py --sky130-profile cells/ring/gate/profiles/sky130A.standin.json;
  output kept at scratchpad/GF1/run1_pass.txt; 699 s in the gate, 13 min 16 s with the round trip):
  - stage input 24.961 fF (io, slow), 27.282 fF (io, fast), 24.030 fF (core, slow 0.9 V).
  - check 1, io_regulated 1.2 V, slow, loaded 4 x 1.0: 2.326 GHz against 1.919: PASS (prediction 2.585).
    core_regulated 0.9 V: 1.245 GHz (reported); at 1.0 V: 1.611 GHz.
  - check 3: slow 0.426 to 2.326 GHz over 17 points, fast 0.7217 to 3.761 over 16: PASS both.
  - check 6a: 2.326 -> 1.437 GHz measured, 1.436 predicted from 6.113 (unloaded) and 2.326: PASS.
    6b: ff in place of ss 3.737 against 2.326 GHz (+60.7 percent): PASS.
  - reported: reach against 2.487 (1.62 GHz line): no, for both options; against 0.959: yes, both. Load at the
    bottom of the range (2 inputs): 3.369 GHz. Gain at 1.25 GHz: 6.46 GHz/V slow, 9.7 fast; at 0.625 GHz
    5.07 slow, not reached at fast (lowest 0.7217). Supply: 4.8 percent per 100 mV at 1.251 GHz. Power at
    1.25 GHz 7.86 mW; floor -111.0 dBc/Hz at 1 MHz. sky130A (stand-in profile, ss 1.6 V 100 C): 0.6649 to
    1.547 GHz, predicted 1.818.
  - check 4 FAILED all three frequencies with 'mismatch is not acting': my guard took the smallest sd over the
    eight phases, and phase 0 is the reference, so its sd is always zero. A bug in the gate, caught by its
    first run. Fixed (mismatch_acting: the largest sd), with a test that holds the case. Spacing rerun now.
Believed: nothing beyond the figures.
For: the report.

## 2026-12-09 23:37:46 -0700 | Spacing of the first passing ring is four times the line; the statistic made reference-free; the lead's 'no run' correction checked

Measured (aibox, --only spacing on stubs/pass_ring.py, 30 seeds in ss_mismatch, 261 s in the gate; output at
  scratchpad/GF1/run2_spacing.txt), with the statistic as it then stood (positions relative to phase 0):
  1.25 GHz (vctl 0.5642 V): 0.03030 of a period (24.19 ps) against 0.0075; worst phase sd 0.00505.
  1.5 GHz (0.6034 V): 0.02808 (18.67 ps); 1.62 GHz (0.6253 V): 0.02700 (16.55 ps). Without mismatch 0.00000.
  The 90 percent band at 1.25 GHz: 0.02501 to 0.03877.
Changed: the spacing figure now takes each seed's eight positions about their own mean before the per-phase
  mean and sd (a common delay is no spacing error; measured against phase 0, phase 0 had no spread and the
  other seven carried its error twice). By my arithmetic that lowers the figure by about 1.5 for independent
  phase errors; tested (a common shift changes nothing; phase 0 gets a spread). The sd interval still uses
  n-1 degrees of freedom; the centring takes a little from that, not accounted.
Believed: the ring tunes to 1.25 GHz by starving its current (vctl near threshold), where matching is worst;
  widening every device by k leaves the frequency (load is in stage inputs) and divides sigma by sqrt(k), at
  k times the power. Trying k = 4 and 8 now (fingers of at most 12 um added to the stub).
The lead's correction of 23:xx (no 'run' in .control): the gate's decks hold no .tran card and no 'run'; their
  one analysis is the 'tran' line in the .control block, and the gate reads only the wrdata file, never a .meas.
  Checked on a kept deck: build/sim/f1_sweep_io_regulated_slow-*/log.txt holds one 'Initial Transient Solution'
  and one 'No. of Data Rows : 3210'. check.py also sets OMP_THREAD_LIMIT=1.
For: the report.

## 2026-12-09 23:47:20 -0700 | The netlist reader now refuses whatever ngspice might read differently (the lead's request)

Changed (cells/ring/gate/bench.py logical_lines and screen): refused, by line, (1) any character outside letters,
  digits, blanks and _ . = + - * on any line, comments included, so no $ or ; end-of-line comments, no //, #,
  backslash, quotes, braces, parentheses, commas or non-ASCII; (2) any line starting with a blank or tab; (3) a
  + continuation that does not directly follow a netlist line (ngspice would skip a comment or blank between and
  join it); (4) .ends followed by anything but the name it closes. Case: cards, devices and parameters are
  compared lower-cased, so .INCLUDE, .Control, .LIB are refused by name. A card split by a continuation
  (.inc / +lude) is '.inc lude' to both readers and refused. The deck holds only the gate's joined lines, with
  every parcel comment dropped; sim/spice.py writes the title line, so no parcel line can be the title.
Measured: tests 42, OK (10 new in Screen, one per case). Breaks now 16 of 16 caught (scratchpad/GF1/breaks.py,
  output breaks_out.txt), three new ones on the reader: character check off; leading-blank check off; a
  continuation after a comment joined as ngspice does. Each caught by its own test.
Not done: the refused forms were not fed to ngspice itself to see how it reads them; written in the README's
  'does not check'.
Also: the passing stub now writes fingers (ng = ceil(w / 12 um)); its reach moved from 2.326 to 2.285 GHz.
  With fingers and the centred statistic its spacing is 0.01309 / 0.01266 / 0.01257 of a period at 1.25 / 1.5 /
  1.62 GHz (was 0.0303 / 0.0281 / 0.0270): still above 0.0075. Widths x4 and x8 running.
For: the report.

## 2026-12-09 23:58:33 -0700 | Widening the ring hardly moves its spacing: the kit draws a length error per instance that no width averages

Measured (aibox, --only reach,spacing, 30 seeds, ss_mismatch; scratchpad/GF1/run3_k.txt; centred statistic):
  passing stub with every width x1 / x4 / x8 (fingers of at most 12 um, one instance per device):
  1.25 GHz: 0.01309 / 0.01219 / 0.01060 of a period; 1.5 GHz: 0.01266 / 0.01224 / 0.01063;
  1.62 GHz: 0.01257 / 0.01228 / 0.01067. Reach at 1.2 V: 2.285 / 2.916 / 3.022 GHz.
  Pelgrom scaling would give /2 and /2.8; seen: /1.07 and /1.23.
Read (aibox, /foss/pdks/ihp-sg13g2/libs.tech/ngspice/models/sg13g2_moslv_mod_mismatch.lib and
  sg13g2_moslv_mismatch.lib): with mm_ok=1 each instance draws w = agauss(w, 4 nm) and l = agauss(l, 2 nm), not
  scaled by size, beside delvto and factuo whose sd is scaled by 1/sqrt(m l w). At l = 0.13 um a 2 nm sd is 1.5
  percent of the length on every device of any width, and ng or m does not split the draw.
Believed: the kit as modelled makes spacing under mismatch depend on the number of separate instances (or on
  length), not on width. That is a finding for parcel F1, not a gate matter: the gate passes the netlist the
  parcel writes. A ring built from many separate narrow instances averages the length draws; whether real
  silicon behaves so is not known here. Trying the stub with every device split into instances of at most 3 and
  1.5 um (same total widths) now.
For: the report; parcel F1.

## 2026-12-10 00:28:03 -0700 | The lead's rule (a)(b)(c) folded into gate F1

Changed (cells/ring/gate/check.py): (a) targets, authority, both profiles read and the simulator imported before
  the first generator process; the generator gets a fresh copy of the profile from the gate's bytes each run;
  5c scales those bytes; targets, authority and the kit's model and init files hashed before the first
  generator and checked before the verdict. (b) one printer, out(), escaping every unprintable character;
  argparse and any stopping error go through it, nothing to stderr; parcel text cut to 300 (160 for a
  prediction's 'from'). (c) prctl(PR_SET_DUMPABLE, 0) on Linux before the first generator, the gate stops if it
  is not 0; outside Linux it says nothing is closed. The generator also runs in its own session, killed after.
Found on the way: the gate's own header line in the screened netlist held ' ; / , and the hardened reader
  refused it when 5c read it back (the gate stopped on an error). Header made plain; a test now holds that the
  screened text passes the reader.
Measured (desktop, no simulator): tests 49, OK, one skipped (the (c) test, Linux only). Breaks 18 of 19 caught on
  Windows; the (c) break needs Linux and will be run in the image. New file tests/test_rule_abc.py.
For: the report, under 'the rule (a)(b)(c)'.

## 2026-12-10 00:53:16 -0700 | A split-instance run lost to a dropped ssh link; my orphaned container stopped; stub changed to widths x4, six instances a device

Measured: the run of the stub split into 3 um instances (59 a stage, --only reach,spacing on aibox) was still
  in its spacing runs after 53 min (aibox shared with about ten other containers; one ngspice run about a
  minute at 40 to 50 percent of a CPU) when env/run's ssh call ended with exit 255 and no output. The container
  went on running on aibox; I checked it was mine (docker inspect: 'env-run bash cells/ring/gate/_dev/s.sh') and
  stopped it (docker stop b585ce353ea0). No other container touched. Booked aibox on to 04:30 (B0971).
Arithmetic (fit to x1 and x8 of the last entry, figure^2 = a^2/N + b^2/k for N instances a device and widths
  times k): a = 0.0102 (the per-instance length and width draws), b = 0.0082 (threshold and mobility). k = 4,
  N = 6 predicts sqrt(1.04e-4/6 + 6.73e-5/4) = 0.0058 of a period, against 0.0075. The stub is now that:
  widths x4 (pair 48 um), every device six instances, 54 a stage. Running --only spacing now.
For: the report.

## 2026-12-10 00:56:22 -0700 | The lead's notice of the 00:52 kill read; what I did on aibox's Docker said plainly

My run of the split stub (bash cells/ring/gate/_dev/s.sh, started 23:58) was one of those ended at 00:52.
  Before the lead's notice reached me I stopped its container on aibox myself (docker stop b585ce353ea0, after
  docker inspect showed its command was mine), about 00:53. Under the lead's new rule I will not touch
  aibox's Docker again: an orphan of mine goes to the lead with its command and start time.
The run started at 00:54 (python3 -I cells/ring/gate/check.py ... --generator cells/ring/gate/stubs/pass_ring.py
  --only spacing --work build/gf1-p6) uses the gate's default of three jobs. I leave it to finish rather than
  stop it and leave an orphan; every later run of mine uses --jobs 2.
For: the lead.

## 2026-12-10 01:22:37 -0700 | The passing stub, widths x4 and six instances a device, passes spacing at all three frequencies, narrowly

Measured (aibox, --only spacing, three jobs, 1659 s; scratchpad/GF1/run5_p6.txt): stage input 99.660 fF (io,
  slow); spacing 0.00678 (5.42 ps) at 1.25 GHz, 0.00672 (4.47 ps) at 1.5, 0.00664 (4.08 ps) at 1.62, against
  0.0075; 90 percent bands 0.00561 to 0.00868, 0.00557 to 0.00858, 0.00550 to 0.00848: the line lies inside
  each, and the gate says so. Predicted 0.0058 by the fit; measured 17 percent above.
  Time: C_in and sweeps 713 s, spacing 902 s, on an aibox the lead says is now nearly empty.
Believed: a full gate run of this stub will take about 50 min with three jobs, 70 with two.
For: the report.

## 2026-12-10 01:28:54 -0700 | FO4 on SG13G2 measured myself: 121.3 ps slow, 78.2 ps typical; tests and all 19 breaks pass in the image

Measured (aibox, in the image; cells/ring/gate/_dev/fo4.py: sim/smoke.fo4_body, the kit's standard-cell
  inverter, five in a chain each loaded by four, third stage measured, set num_threads=1, no run in .control;
  each measure found once in the log):
  slow corner (ss, 1.08 V, 125 C): FO4 121.3 ps (fall 124.0, rise 118.6); the stand-in profile says 96.7 (Liberty).
  typical (tt, 1.2 V, 25 C): 78.2 ps (fall 80.3, rise 76.1); the profile says 61.4.
  So gate A's 121.4 ps is reproduced to 0.1 ps; SPICE is 1.25 (slow) and 1.27 (typical) times Liberty.
  No line adjusted. The passing stub's prediction (half of 96.7 ps, 2.585 GHz) rests on the Liberty figure.
  Unit tests in the image: 48, OK (the Linux-only (c) test included). Breaks in the image: 19 of 19 caught,
  the (c) break by the (c) test.
For: the report.

## 2026-12-10 02:09:52 -0700 | Kept runs: fail_speaks NOT PASSED at 5b only; pass_ring PASSED, 12 of 12, in 1961 s

Measured (aibox, booked B0963/B0971/B0978; OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I
  cells/ring/gate/check.py --profile cells/ring/gate/profiles/ihp-sg13g2.standin.json --sky130-profile
  cells/ring/gate/profiles/sky130A.standin.json --generator cells/ring/gate/stubs/<stub>.py; two jobs; stdout
  kept in scratchpad/GF1/kept_<stub>.txt, stderr empty):
  - fail_speaks: FAIL 5b twice (".meas" refused by name), nothing simulated, exit 1, 3 s with the round trip.
  - pass_ring: exit 0, GATE F1: PASSED, 12 checks passed, 17 reported, 1961 s (01:35:19 to 02:09:40).
    Reach 2.288 GHz (io, 1.2 V, slow, 4 x 99.660 fF); cover slow 0.6538 to 2.288, fast 0.4746 to 3.664;
    spacing 0.00678 / 0.00672 / 0.00664 (line inside each 90 percent band, said); doubling 2.288 -> 1.413,
    predicted 1.413; ff swap +60.2 percent. Reported: core 0.9 V 1.206 GHz, core 1.0 V 1.57 GHz; load at bottom
    3.313 GHz; gains 5.74 GHz/V (slow, 1.25 GHz), 8.72 and 6.81 (fast, 1.25 and 0.625); supply 6.6 percent per
    100 mV; 38.2 mW at 1.25 GHz, floor -117.8 dBc/Hz at 1 MHz; sky130A 0.7166 to 1.593 GHz (predicted 1.818).
For: the report.

## 2026-12-10 02:49:41 -0700 | Kept run of fail_slow: NOT PASSED on check 1 alone, 2283 s

Measured (aibox, same command with --generator cells/ring/gate/stubs/fail_slow.py; scratchpad/GF1/kept_fail_slow.txt;
  stderr empty; exit 1): FAIL 1 only: 1.731 GHz against 1.919. Passed: 5a, 5b x2, 5c, 3 slow (0.6285 to 1.731)
  and fast (0.7872 to 2.733), 4 at 1.25 / 1.5 / 1.62 GHz (0.00676, 0.00648, 0.00728: the last 3 percent under the
  line), 6a (1.731 -> 1.048, predicted 1.046), 6b (+65.3 percent). sky130A 0.6354 to 1.112 GHz.
Believed: its spacing pass at 1.62 GHz is close enough that a change to the kit or the image could turn this
  control into a two-check failure; the kept run would then differ and gates/run would say so.
For: the report.

## 2026-12-10 03:32:38 -0700 | fail_unequal failed 6a and 6b as well as 4: the controls moved from the top of the control to the middle of the band; kept runs started again

Measured (aibox, first kept run of fail_unequal, exit 1, 2499 s; scratchpad/GF1/kept1/): FAIL 4 at all three
  (0.01564 / 0.01645 / 0.01705; 0.00966 / 0.01062 / 0.01124 without mismatch), as meant; but also FAIL 6a and 6b,
  'does not oscillate'. Read from its waves (build/sim/f1_dbl0-1f0ad76025, f1_swap-5e80cfd5d9): unloaded at vctl
  1.2 V the ring starts, its swing decays and by 4 ns it sits at a balanced point (differential 0.000, 0.000,
  -0.044, -0.001 V); with the ff section, loaded, it dies by 1.5 ns. The loaded slow run (6a's 2L) oscillates at
  1.449 GHz. So at the top of the control, far above the band, the unequal stage leaves the loop too little gain.
Changed: the controls run at the control that puts the loaded slow ring at the middle of the band, 1.435 GHz
  (the reach point's control only if the sweep does not cross it); authority.json and README say so. This is a
  choice of the gate's, made after seeing the stub; said here so it is not taken for a line set before.
  All kept runs are void (the gate changed) and are being made again, in the order fail_unequal, fail_speaks,
  pass_ring, fail_slow (scratchpad/GF1/kept.sh; about 2 h; booked to 06:30, B0978).
For: the report.

## 2026-12-10 04:50:25 -0700 | My controls change also moved a report: fixed; the three simulated kept runs to be made a third time

Measured (second kept runs, scratchpad/GF1/kept_*.txt): fail_unequal NOT PASSED, FAIL 4 x3 only, 2397 s; 6a at vctl
  0.6292 V 1.439 -> 0.8792 GHz, predicted 0.8818; 6b +91.9 percent. fail_speaks unchanged, byte for byte but
  the time. pass_ring PASSED 12 of 12, 1843 s; 6a at 0.6328 V 1.439 -> 0.8742 GHz, predicted 0.8766; 6b +90.7.
Found by diffing the pass_ring runs before and after: besides 6a/6b, the report 'with the interpolator load at the
  bottom of its range' went from 3.313 to 2.124 GHz, because my edit renamed the point used for the controls and
  that report used the same variable. The report is meant at the reach point. Fixed (ctl_v for the controls,
  reach_v for the report). No test catches this; the diff did.
  fail_slow's second run (started 04:49) is left to finish (stopping it would orphan its container); then
  fail_unequal, pass_ring and fail_slow are run again with the fix (fail_speaks stops before either point and
  its kept run stands). Booked aibox on to 08:30 (B0996).
For: the report.

## 2026-12-10 05:26:07 -0700 | Third pass of kept runs started at 05:27, expected to end about 07:20, before the lead's 08:25 window

Second fail_slow run (old code, void): NOT PASSED on check 1 only; 6a at 0.68 V 1.443 -> 0.8675 GHz (predicted
  0.8673); 6b +74.4 percent; 1920 s. The lead's hours rule read: no run of mine may finish between 08:25 and the
  release of B0907. Each run takes 31 to 40 min, the four together about 1 h 50 min; the last should end near
  07:20. If any is not done by 08:00 I will not start another, and will report with what is kept.
For: the lead.

## 2026-12-10 07:36:23 -0700 | Report: gate F1 drafted, kept runs made, committed (9cd9f9e)


Measured: as above. Believed: as marked above. For: the lead.

## 2026-12-10 07:36:37 -0700 | Report (the entry above lost its body to a failed file write; this is it)

1. Blocking: none for merge. Gate cannot run in gates/run until parcel A's profiles/ihp-sg13g2.json exists (the
   controls use cells/ring/gate/profiles/*.standin.json), and gates/run will name cells/ring/gate as a gate with
   no parcel until the entry in 8 goes in. No lower-line pass control was needed.
2. Interface: check.py [--profile] [--generator] [--line-ghz] [--sky130-profile] [--work] [--only] [--jobs 2];
   generator run as python -I G --profile --supplies --out, bare env, own session; writes prediction.json and
   ring_stage.<option>.spice (ring_stage or ring_stage_0..3; ports inp inn outp outn vdd vss vctl; X lines of
   sg13_lv/hv nmos/pmos, rppd, rsil, rhigh; params w l ng m b). Gate writes all else. One escaping printer.
   Verdicts GATE F1: PASSED / NOT PASSED (line named if --line-ghz is not F1's).
3. Checks: 5a/5b/5c; C_in by charge, load 4 x 1.0 x C_in; 1 reach >= 1.919 GHz slow, claimed option; 3 cover
   1.25..1.62 GHz slow and fast, one run, monotonic; 4 spacing 30 seeds ss_mismatch, centred, 3 sigma pp <= 0.0075
   (90 percent band x0.83..x1.28, chi-square 29 df); 6a T(2L)=2T(L)-T(0) within 10 percent of fall, at the
   control for 1.435 GHz loaded; 6b ff swap >= +5 percent; 7 reports.
4. Kept runs (aibox, controls/): pass_ring PASSED 12/12 1998 s, reach 2.288 GHz, spacing 0.00678/0.00672/0.00664,
   6a 1.439->0.8742 (pred 0.8766), 6b +90.7; fail_slow FAIL 1 only (1.731 GHz) 2638 s; fail_unequal FAIL 4 x3
   only (0.01564/0.01645/0.01705) 2561 s; fail_speaks FAIL 5b x2 only, 0 s. FO4 121.3 ps slow, 78.2 typical.
   Third set of kept runs; first two voided by gate changes (controls point; a report that moved with it).
5. Tests 49 OK in the image; breaks 19 of 19 caught in the image. Rule (a)(b)(c) met, one test each, plus Cards.
6. Proposed lines in authority.json only: min swing 0.4 of supply, doubling tol 0.1, swap rise 0.05, supply
   option voltages. Stand-in profiles until parcel A.
7. Not checked: regulator, layout, real interpolator, typical corner, supply noise, jitter, duty cycle, between
   sweep points, start-up from rest, generator escaping its session. Finding for F1: SG13G2 mismatch draws
   length/width per instance whatever its size; the stub needed widths x4 and six instances a device. Pass stub's
   spacing not settled by 30 seeds. I stopped my own orphan container b585ce353ea0 on aibox at about 00:53 before
   the lead's rule; one run at 00:54 used three jobs. No subagent.
8. Entry: id F1, gate cells/ring/gate, gate_sha256 e9e71c888d67b20ec6d02ba1ad90af48a628bc2907395432724041ae2523bd52,
   pass_lines_sha256 f3b11780adcd16ceab1d7577f3e7c6b19da9973968ade91c71cf82503f2aa518, work cells/ring/generate.py,
   in_image true, four controls with kept files in cells/ring/gate/controls/, verdicts GATE F1: PASSED / NOT
   PASSED. Commit 9cd9f9e on gate-F1.
Measured: as above. Believed: where marked. For: the lead.

## 2026-12-10 10:08:16 -0700 | Revision round started: seam-5 merged clean; the hand model for the adjacent-edge line, written before any measurement

Merged: git merge seam-5 (87e1856) into gate-F1 at 9cd9f9e; clean, merge commit 7bc7be4. Read whole:
brief-GF-rev.md, brief-gates-common.md (with its section of 2026-12-10), brief-gates-cells.md, the F1
part of audit-break-harnesses.md.

The line read: pass_lines.F1.ring_adjacent_edge_random_ps_rms_line = {"5": 0.569} ps rms; the note asks
for the RMS of the difference between neighbouring edges' displacements, edges one bit apart (200 ps at
5 Gb/s; at D=1 the ring runs at 1.25 GHz, period 800 ps, so neighbouring edges are ring phases two
apart: two stage delays), over 10 kHz to 2.5 GHz and at least 1e5 cycles.

The band, worked before any simulation (scratch band.py, pure Python, shares of the integral of
4 sin^2(pi f tau)/f^2, the weight a white-frequency-noise (1/f^2) phase spectrum gets in the variance of a
difference over tau = 200 ps; total 2 pi^2 tau): 10 kHz to 2.5 GHz holds 0.774 of the variance (0.880 of
the rms); to 5 GHz 0.903 (0.950); to 10 GHz 0.950 (0.975); to 20 GHz 0.975 (0.987); below 10 kHz 4e-6.
So the lower edge and the 1e5 cycles do nothing for edges one bit apart, and the upper edge at 2.5 GHz
(that is 1/(2 tau)) leaves out about 12 percent of the rms. A transient measured edge to edge has no
band: it holds what the noise sources hold.

The count, worked: with white noise the differences over consecutive disjoint intervals are independent,
so with 4 clock edges a period (phases 0, 2, 4, 6) M periods give 4M samples, and the sample rms has a
relative standard error of about 1/sqrt(2 x 4M): 250 periods give 2.2 percent (90 percent interval
about +-3.7 percent). 1e5 cycles is not needed for an rms; it would be for the 10 kHz edge, which does
nothing here.

The hand model for the control (known white current noise of one-sided density S_i, A^2/Hz, from each
of the eight phase nodes to ground, independent): each node is taken as a capacitance C to ground with
an effective resistance R to its supply. The differential voltage's noise at a crossing has variance
S_i R / (2 C); a crossing moves by that over the differential slew SR_d at the crossing, so one stage's
delay varies by sigma_d^2 = S_i R / (2 C SR_d^2), and edges one bit apart (two stages) by
sigma_adj^2 = 2 sigma_d^2 = S_i R / (C SR_d^2). The inputs, all from the gate's own noiseless runs:
C = the load the gate attaches plus the stage's own, the own part from the period's line in the load
(T = T0 + k C_load, so C_self = T0 / k); SR_d from the differential waveform at the crossings;
R = the single-ended swing over the tail current. Its known faults: a symmetric load is not a linear R;
the window in which noise moves a crossing is not exactly one RC; the next stage's sensitivity to its
input is left out; the tail's current at the crossing is not exactly the supply current shared out.
Factor stated before measuring: the control passes when the measured rise in sigma_adj^2 (noise on less
noise off) gives an rms within a factor of 2 either way of the model's, and when quadrupling S_i doubles
the measured rms within 10 percent (that part needs no model).

Before measuring, what I expect the simulator can and cannot do (Believed, to be measured next on aibox):
ngspice-47 puts no device noise in a transient (only trnoise sources), so the ring's own random jitter is
not in any transient; a .noise analysis of one stage at its balanced point may give the kit's device
noise (if OSDI's PSP gives noise in ngspice-47), which the gate could inject as sources. A rough figure
for the passing stub (Abidi's floor at its 38.2 mW, -117.8 dBc/Hz at 1 MHz, L = f0^2 kappa^2 / df^2):
kappa about 1.0e-9 s^0.5, sigma_adj about 15 fs, near 40 times below the line.
Measured: band.py as above; nothing simulated yet.
Believed: the hand model and its factor, as written. For: the control; the lead.

## 2026-12-10 10:13:39 -0700 | Hand model amended before any noisy figure was seen: R taken from the waveform, not the tail current

The gate cannot know a parcel's tail current (the stub alone has a bias branch beside its tails), so R in
the model of the entry before is replaced by tau / C, with tau the node's time constant read from the
noiseless waveform: a current-steering stage's output edge taken as an exponential of time constant tau,
its single-ended slope at the crossing is V_se / (2 tau), and the differential slope SR_d twice that, so
tau = V_se / SR_d (V_se the single-ended peak-to-peak swing). The model becomes
sigma_adj^2 = S_i tau / (C^2 SR_d^2) = S_i V_se / (C^2 SR_d^3), every input from the gate's own noiseless
runs (C = attached load + C_self, C_self from the period's line in the load). The factor stated before
measuring is unchanged: a factor of 2 either way in rms; the scaling test (4 x S_i gives 2 x rms within
10 percent) unchanged.
Seen so far from the probe on aibox (cells/ring/_dev/probe1.py, not committed): OSDI's PSP gives noise in
a .noise analysis (onoise_total 3.39e-6 over 1 MHz to 10 GHz for the differential output current of one
stage of the passing stub at balance, 1 V per A; 2.57e-6 each side), but the spectrum vector was not
written (the plot was not set; to be mended); a noiseless transient of the loaded ring at 1.25 GHz, 30 ns
at a 1 ps step, took 161 s and gave an adjacent-edge rms of 0.0136 fs over 99 intervals (the numerical
floor). The noisy runs had not printed when this was written.
Measured: as above. Believed: the amended model, as written. For: the control.

## 2026-12-10 10:17:12 -0700 | The model's figures for the probe's noisy runs, written before they printed

From the probe's noiseless runs (passing stub, io_regulated 1.2 V, ss, 125 C, vctl 0.6005 V, load 4 x
99.66 fF a node): SR_d = 6.414e9 V/s (v(p1)-v(n1) at its crossings), V_se = 0.7536 V (p1), period
unloaded 281.59 ps and loaded 799.93 ps, so C_self = 398.64 fF x 281.59 / (799.93 - 281.59) = 216.6 fF
and C = 615.2 fF. Model: sigma_adj = sqrt(S_i V_se / (C^2 SR_d^3)).
S_i = 1e-18 A^2/Hz: predicted 2.75 ps rms. S_i = 4e-18: 5.49 ps. (Accepted: a factor of 2 either way.)
Seen: the two noiseless transients (no seed, seed 7) are identical value for value: ngspice-47 puts no
device noise in a transient. Floor at max step 5 ps: 0.0154 fs; the run took 29 s for 30 ns (161 s at
1 ps).
Measured: as above. Believed: the predictions, as written. For: the control.

## 2026-12-10 10:26:34 -0700 | Probe 1 done: noise in a transient only from sources; the model within 12 percent; what the step does to be settled

Measured (aibox, one process, cells/ring/_dev/probe1.py, run 10:09 to 10:26; NOT BOOKED: it ran 17 minutes
and I had estimated under 10; booked from probe 2 on, B1056):
- .noise with OSDI's PSP works: one stage of the passing stub at its balanced point (op of the ring: all
  nodes 0.8233 V), outputs held there, onoise_total 3.392e-6 A rms (1 MHz to 10 GHz) for the difference of
  the two outputs' short-circuit currents, 2.572e-6 each side.
- No device noise in a transient: two noiseless 30 ns runs (no seed, seed 7) identical value for value.
- Noiseless floor of the adjacent-edge rms: 0.0136 fs at a 1 ps step, 0.0154 fs at max step 5 ps.
- Noisy (S_i on each of eight nodes, trnoise step 10 ps, seed 11, 20 ns measured, 99 intervals):
  1e-18 at 1 ps: 3.067 ps (model 2.75: ratio 1.115); 4e-18 at 1 ps: 6.440 ps (ratio to the first 2.10,
  2 wanted); 1e-18 at max step 5 ps: 3.488 ps; 1e-18 at 1 ps, seed 12: 3.201 ps.
- Times: noiseless 30 ns 150 to 161 s at 1 ps, 29 s at max step 5 ps; noisy 30 ns 143 to 187 s at 1 ps,
  75 s at max step 5 ps.
Not settled: whether the 14 percent between max step 5 ps and 1 ps is the step or another draw of the
noise (seeds 11 and 12 at 1 ps differ by 4 percent). Probe 2 runs one seed at 0.5, 1, 2 and 5 ps and
correlates the interval series.
Changed since the draft (not yet run whole): check 8 added; lines read whole; authority's verdict values
listed and required; one finiteness test; -B on the generator; waveform directories removed once read
(a run on aibox brought back 5.1 GB into build/ in the draft round); the gate stops at its first FAIL
unless --all; --jobs default 1; other options' sweeps, the core option at 1.0 V and sky130A moved to
--more-reports; sweep 13 points; spacing in two looks (20, then 30 more) on the nominal centre and a pooled
sd; spacing runs 8 ns.
Measured: as above. Believed: the plan of the gate as listed. For: check 8; the time cut.

## 2026-12-10 10:30:32 -0700 | My list of what gate F1 cannot see (written before going through the README for it; point 7)

1. The ring's own random noise as it is: check 8 injects white stationary sources from one stage at balance
   (cyclostationary noise, the tail's common-mode part, flicker: not seen). No pnoise to check against.
2. Flicker noise's share of the adjacent-edge jitter.
3. Jitter at other ring frequencies than 1.25 GHz, and between phases 1, 3, 5, 7.
4. Supply and substrate noise in time; the regulator; ideal supplies.
5. Layout (schematic only).
6. The interpolator (a linear capacitor stand-in).
7. Mismatch beyond the kit's model; a split into instances that lowers the modelled spread more than
   silicon's (the lead's verifier reading the netlist sees it).
8. Per corner: slow judges reach, 6a/6b, 8, 4; fast only cover; typical nothing.
9. Spacing between the three frequencies, and at the fast corner.
10. Between sweep points (13 points, 100 mV): narrow holes; reach credited at grid points.
11. Start-up from rest (kicked).
12. Duty cycle beyond the eight crossings.
13. Checks after the first FAIL (unless --all).
14. A generator that sizes from the profile only when it looks scaled (5c sees only that sizes change).
15. A generator's process outside its session; a generator that rewrites the gate's files in the tree.
16. A stage that recognises the stimulus (misbehaves at an unswept control).
17. Whether ngspice reads the allowed subset exactly as the gate does (argued, tested against the gate's
    reader only).
18. The kit's model files (trusted as pinned).
Measured: nothing. Believed: the list. For: point 7; the README's section.

## 2026-12-10 10:42:00 -0700 | Probe 2: the step does not bias the jitter; 8 ns spacing runs equal 12 ns; the stage noise is white above 500 MHz

Measured (aibox, one process, booked B1056, cells/ring/_dev/probe2.py, started 10:27):
- Stage noise of the passing stub (.noise at the ring's balanced point, the difference of the two outputs'
  short-circuit currents): 4.68e-20 A^2/Hz at 1 MHz falling as about 1/f to 1.57e-21 at 100 MHz, 1.154e-21 at
  1 GHz, flat 1.114e-21 at 10 GHz, 1.249e-21 at 100 GHz. Over 0.25 to 4 times 1.25 GHz it is about 1.13e-21.
  The figure probe 1 estimated from the total (1.15e-21) stands.
- Spacing positions, seeds 1 to 4, ss_mismatch, 1.25 GHz: 8 ns runs against 12 ns (settle half of each),
  largest difference of a centred position 1.2e-7 to 4.0e-7 turn, against sds of about 1e-3 turn. Times
  21 to 23 s (12 ns) against 14 to 16 s (8 ns). spacing.run_ns 8 stands.
- Jitter against max step, one seed (11), S_i 1e-18, 36 ns, 157 intervals: 5 ps 3.138 ps (65 s), 2 ps 3.276
  (119 s), 1 ps 2.978 (174 s), 0.5 ps 3.216 (407 s). Correlation of the interval deviations of each against
  0.5 ps: -0.031, 0.014, 0.006: each step gives a different draw of the noise (the ring's phase is a random
  walk and the solver's points differ), not the same draw with an error. The four rms lie within +-5 percent
  of their mean 3.152 ps, and the standard error of one is about 1/sqrt(2 x 153) = 5.7 percent: no bias of the
  step is seen at this resolution. Probe 1's 3.488 at 5 ps against 3.067 at 1 ps was the draw.
- Model 2.75 ps against the mean of the four, 3.152: ratio 1.15, within the factor 2 stated beforehand.
Decision: jitter.time_step_ps 1, max_step_factor 5 (5 ps) stays, chosen after these figures (the cheapest
step with no bias seen); authority.json's note will say so.
Measured: above. Believed: the step's effect is under about 5 percent. For: check 8's time; the spacing cut.

## 2026-12-10 11:14:04 -0700 | Check 8 runs whole on the passing stub; probe 3; the order of the checks; the break harness 74 of 74

Measured (aibox, one process, booked B1056):
- The gate, --only jitter, passing stub (10:42 to 10:57, 895 s; sweeps 550 s, jitter 326 s): stage noise
  1.16e-21 A^2/Hz over 0.31 to 5 GHz, so 5.82e-22 a node; SR_d 6.412e9 V/s, V_se 0.7537 V, C 615.6 fF.
  8a: a known 4.29e-20 a node moved the figure by 0.6464 ps against the model's 0.569 (ratio 1.136); 8b: four
  times that moved it 2.020 times as far; 8c: floor 0.165 fs, 0.0022 of the figure; 8: 0.07524 ps rms over 161
  intervals, one-sided 95% bounds 0.0689 to 0.0830 ps, against 0.569: PASS. The figure is 7.6 times below the
  line; the Abidi-style estimate in the hand model's entry was 15 fs (the model of the whole stage was not
  that entry's subject; the measurement stands).
- Probe 3 (cells/ring/_dev/probe3.py, 10:58 to 11:00): spacing positions at a 1 ps step (largest 5 ps) against
  0.5 ps (2.5), seeds 1 to 4, 8 ns, 1.25 GHz: largest difference of a centred position 1.2e-6 to 2.1e-6 turn;
  frequency 1.2e-4 lower at 1 ps in every seed; 9 to 11 s a run against 18 to 20 s.
Decisions, chosen after those figures (authority.json says so): spacing.time_step_ps 1.0; the largest step's
factor (5) moved from the code to authority.json (oscillation and spacing max_step_factor). The order changed
for time, no verdict can change: reach (1) is judged on the slow sweep before the fast sweep runs, so a ring
too slow stops there; spacing (4) runs before jitter (8), so a ring failing 4 does not run 8.
Break harness: each break now names the tests it is aimed at and counts only if those fail; every passing
test must be aimed at by a break. 74 breaks (40 added). Run in the image on aibox before the reorder: baseline
78 of 78 passed, the same in two runs; 74 of 74 caught by the tests aimed at them; 78 of 78 tests have a
break. Mark test strengthened: it runs check.py at --line-ghz 1.5 and needs every line marked.
Kept runs started 11:15, booked B1069 to 13:43; each run its own env/run call as gates/run makes it.
Measured: above. Believed: the reorder changes no verdict. For: check 8; the time; point 5.

## 2026-12-10 12:00:56 -0700 | The lead's start gate (message of about 12:01): my chain checked

My one chain (scratchpad GF1/kept_all.sh, launched 11:13:43, not gated): fail_speaks and fail_slow done
(each twice); fail_unequal run 1 running; left: fail_unequal run 2, pass_ring runs 1 and 2, expected to
begin about 12:05, 12:30 and 13:05 (13:30 at the latest if the spacing needs its second look). All before
14:30, so it is left. I look again before 14:25; every start of mine from 14:30 goes through startgate.sh.
(Correction to my entry of the kept runs' start: it was 11:13:43, not 11:15.)

## 2026-12-10 13:05:49 -0700 | The kept runs made, each twice, the same under the masking; pass_ring 28.6 min, controls 55.2 min

Measured (aibox, one process, booked B1069; each run its own env/run call from the desktop, as gates/run
makes it, standard output kept, standard error empty every time; chain 11:13:43 to 13:01:48):
- fail_speaks: 0 s and 0 s; 5b only. fail_slow: 259 s and 249 s; check 1 only (1.731 GHz against 1.919),
  stops there. fail_unequal: 1342 s and 1313 s; 5, 1, 3, 6a, 6b pass; 4 fails at the first look at all three
  frequencies (0.01501, 0.01617, 0.01678; lower bounds 0.01384, 0.01494, 0.01558 against 0.0075); stops.
- pass_ring: 1713 s and 1552 s; GATE F1: PASSED, 16 passed. 4 at the first look: 0.00548, 0.00534, 0.00525,
  upper bounds 0.00608, 0.00592, 0.00582. 8a ratio 1.198, 8b 1.950, 8c 0.0023; 8: 0.07096 ps rms, bounds
  0.06498 to 0.07828 against 0.569.
- Each pair the same with " in N s" masked and lines beginning "python " dropped (diff, all four).
- Controls in total, first runs: 3314 s, 55.2 min; the passing run 28.6 min. Both inside the brief's limits.
The first of each pair copied to cells/ring/gate/controls/. README: kept runs, time, and corrections (floor
0.165 fs from the kept run, not probe 1's 0.015; flicker share computed by hand from the stub's spectrum,
19 percent of the variance, 9 of the rms from 10 kHz, replacing an uncomputed "5 to 10 percent").
Measured: above. Believed: nothing new. For: the kept runs; the time.

## 2026-12-10 13:08:55 -0700 | Revision committed (b27dde8 on gate-F1); harness 74 of 74 on the final files; registry entry proposed

Measured: break harness in the image on aibox, 13:02 to 13:07, on the files committed (README edits after it
do not reach a test): "baseline: 78 tests, 78 passed, 0 skipped (none), the same names and results in two runs
of the unbroken copy"; "74 of 74 breaks caught by the tests aimed at them (0 not applied); 78 of 78 tests that
passed have a break". Desktop tests 13:08: OK (1 skipped, rule (c), Linux only). Files LF only.
My list of what the gate cannot see (entry above) against the README: every item stated (README lines 317 to
346, 170 to 179); one added that was on neither list: spacing and jitter run where the tuning lands, within
2 percent of the line's frequency (line 325).
Proposed registry entry (gates/parcels.json is the lead's): gate_sha256
4523960cfdb00dba5bec3e025da9606bbe2f8dc98260268da0006b771d723253, pass_lines_sha256
6c9baaf0c6fd15e659e333a8680b29853ab31ffa51716f83dcd970e6c40dba02, in_image true, the four controls as before.
Bookings released: B1056, B1069. cells/ring/_dev (probes) removed, never committed. No run of mine is going.
Measured: above. Believed: nothing new. For: the report.
