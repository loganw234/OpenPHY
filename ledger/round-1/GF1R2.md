# GF1R2: gate F1, second revision round (ledger)

Brief: .ledger/round-1/brief-GF1R2.md. Worktree OpenPHY-parcels/gate-F1, branch gate-F1, on b27dde8.

## 2026-12-10 14:47:30 -0700 | Start; brief and WF1's report read; the four plants found absent in my tree

README line 341 holds "Start-up from rest"; README line 249 says 0.0023; check.py line 140 has number(x, above=0);
test_revision.py line 278 holds ("more than twice", (1.2, 0.569, 2.0), False).

## 2026-12-10 15:03:37 -0700 | Limits first (mine, written before the edits to the README), and the first edits

My limits (each to end "stated, README line N" or a sentence added; the report carries where each ended):
L1 the noise analysis of one stage stands for all four (only when one subcircuit; distinct stages each analysed now)
L2 the eight injected currents are independent of each other (a stage's two outputs' noise taken as uncorrelated)
L3 one noise seed: the figure is one realisation; its sampling error is in the chi-square bounds only
L4 jitter measured without mismatch (nominal devices)
L5 8a and 8b run at the known source's density, about 74x the stage's own a node on the passing stub
L6 8b shows linearity only; 8a holds the conversion to a factor of 2 (a density wrong by 0.17x to 2.8x passes 8a)
L7 the conversion from the stage's .noise to the ring's jitter is a model nothing here checks (why PASS needs half)
L8 the 8n control holds the reading of .noise, not the operating point it is taken at (deck-text tests do)
L9 noise at the balanced point only; switched half-cycles and the tail left out
L10 flicker left out (white band only)
L11 jitter only at the slow corner and 5 Gb/s, at the tuned frequency (within 2 percent of the line's)
L12 check 4 pooled at one degree of freedom a seed: the least possible, so honest but conservative
L13 check 4: mismatch per instance, centre from the nominal run, slow corner only, tuned frequency
L14 the counts (seeds, periods) and confidences chosen after the draft's results were seen
L15 start-up from rest: the ring is kicked by an initial condition
L16 ideal supply; the interpolator load is a capacitor stand-in; measured at the ring's nodes
L17 a child of the generator outside its session; not Linux; writes into the tree (the rules' limits)

Edits so far (not committed): check 4 one degree of freedom a seed and two phases' chance halved; check 8 moved
into check8() with the lead's ruling (half / twice / NOT DECIDED), the control 8n (bench.reference_stage, 50 ohm,
factor 1.1, written before any run of it), each distinct stage analysed (stage_noise_deck test_stage k, both
outputs held at their own balance), noise sources by node; authority pass_share, fail_multiple, noise_control,
order pairs; --help and an unknown --only end on a line of their own; tests: Monte Carlo of the wrong-pass chance,
NoiseDeck, Check8 (FakeSim), Guards, Endings; breaks.py 188 breaks (the authority's sides made from check.py).
Booked aibox B1123, 15:03 to 19:03. Run A (tests once, probe 1: 8n's reference, each stage's noise, finding 10)
started through the start gate at about 15:03.
Measured: nothing yet. Believed: the stub passes check 4 at the first look under the new rule (upper bounds about
0.00744, 0.00725, 0.00713 against 0.0075, by hand from the kept figures x1.358). For: A, B, C.

## 2026-12-10 15:17:20 -0700 | Run A read: tests 104 OK; 8n reads 2 x 4kT/R; every stage of the stub the same; seed 1 does not repeat

Measured (aibox, one process, booked B1123, start gate, 15:06:19 to 15:17:10, exit 0):
- unittest discover: "Ran 104 tests in 9.571s", OK (my working tree as it stood at 15:03).
- 8n's reference through the gate's own .noise path (Sim.run, kind noise): 50 ohm at 125 C read 8.795283e-22
  against 2 x 4kT/R 8.795e-22 (ratio 0.99999965); 50 ohm at 27 C 6.630e-22 (same ratio); 500 ohm at 125 C
  8.795e-23 (same). Flat from 1 MHz to 100 GHz. So .noise's resistor noise takes the deck's .temp.
- The passing stub's ring stages 0, 1, 2, 3: 1.1635254401963266e-21 A^2/Hz each, identical to every digit printed.
- Finding 10: the gate's jitter job at seed 1, vctl 0.6006 V, load 398.638 fF, 1.16e-21/2 on each node: through
  Sim twice with the same name, 7.673e-14 and 7.520e-14 s (wave.txt sha256 7d60d001 / 6474fdd4); another name
  7.895e-14; the same deck by ngspice directly in fresh directories 7.578e-14 and 7.911e-14; with (b)'s title
  7.581e-14; without the kit's .spiceinit 8.279e-14. So the same deck does not repeat inside one container,
  whatever its name, directory or start-up file. Whole gate runs in fresh containers did repeat (first revision's
  kept pairs; WF1). Believed (to test): the trnoise generator is seeded from something the same in a fresh
  container (the process id) and not from .option seed. Probe 2 (run B) tests it.
Measured: above. For: B (8n, finding 7, finding 10).

## 2026-12-10 15:32:21 -0700 | Run B (probe 2) read: the seed is set to 1 and the noise still differs

Measured (aibox, one process, booked B1123, start gate, 15:21:22 to 15:31:36, exit 0), one deck of the gate's
jitter job (seed 1), each variant run by ngspice directly in its own fresh directory inside one container:
- through Sim first: 7.433e-14 s.
- V0, the deck with `.option seedinfo`: ngspice says "Seed value for random number generator is set to 1" both
  times; rms 7.535e-14 and 7.095e-14 (pids 26, 27).
- V1, `setseed 1` in .control just before tran: 7.750e-14 and 7.350e-14; `setseed 2`: 8.246e-14.
- pid_max 4194304, so a run at the same process id twice in one container was not tried.
So neither .option seed nor setseed sets trnoise's values. Believed: trnoise's generator is seeded at ngspice's
start from something else that is the same in a fresh container (the process id is the candidate; the time is
not, since fresh containers at different times repeated). Run C: probe 3 in three fresh containers, starting 0, 0
and 1 extra processes before the jitter job.
Measured: above. For: B (finding 10).

## 2026-12-10 15:48:29 -0700 | Run C (probe 3) read: trnoise follows ngspice's process id; the gate now draws its own noise

Measured (aibox, three fresh containers, each its own env/run through the start gate; 15:35:00 to 15:36:35,
15:40:00 to 15:41:38, 15:42:30 to 15:43:56; exit 0 each). The gate's jitter job (seed 1) once in each, after N
extra processes; the probe printed its own pid and the pid after its last child:
- N 0, probe pid 19, next pid 24: 7.916344584466863e-14 s
- N 0, probe pid 18, next pid 23: 7.99067184819357e-14 s
- N 1, probe pid 19, next pid 25: 7.432856988317096e-14 s
The first two are, to every digit, WF1's runD seed-1 runs 1 and 0 (7.916344584466863e-14, 7.99067184819357e-14);
the third is run B's Sim run, whose ngspice was pid 25 (V0's were 26 and 27). So trnoise's values follow ngspice's
process id; .option seed sets the generator ngspice reports, not trnoise's. Whole gate runs repeated because the
process ids came out the same; env/run's start does not always give the same ids (19, 18, 19 above).
Change (between run C's end, 15:43:56, and run D's start, 15:47:30): bench.noise_sources draws the values itself (random.Random('<seed>:<tag>:<node>'), normal,
sd sqrt(S / (2 step))) and writes a PWL current of trnoise's form; Sim.jitter passes jitter.seed and the run's
end. Tests Jitter.test_noise_sources (rewritten), test_the_jitter_run_carries_its_seeded_sources (new); breaks
for the seed, the node, the step and the end; authority jitter.seed_note; README finding 10. Desktop: Jitter,
Check8, NoiseDeck classes, 29 tests, OK in 0.3 s.
Run D started 15:47:30 (start gate): pass_ring with --more-reports, for its time (section D) and as a first whole
run of this round's gate.
Measured: above. For: B (finding 10), D.

## 2026-12-10 16:29:55 -0700 | Run D read: pass_ring with --more-reports passes in 2471 s

Measured (aibox, start gate, worktree as of 15:47:30, `check.py --profile ... --sky130-profile ... --generator
cells/ring/gate/stubs/pass_ring.py --more-reports`; start 15:47:30, end 16:28:45, exit 0, standard error empty):
`17 checks: 17 passed, 0 failed; 19 reported`, `time taken in 2471 s`, `GATE F1: PASSED`. Parts: slow corner input
capacitance and sweeps 440 s (both options), fast 239 s, spacing 520 s, jitter 358 s.
- Check 4, pooled, one dof a seed, 0.95 a look: decided at look 1 at each frequency; 0.00548 / 0.00534 / 0.00525
  of a period, upper bounds 0.00744 / 0.00724 / 0.00712 against 0.0075 (my forecast 0.00744 / 0.00725 / 0.00713).
  The seeds' covariance (record only): 2.66 / 2.60 / 2.53 dof a seed.
- 8n: 8.795e-22 against 8.795e-22, ratio 1.000.
- 8 (gate-drawn PWL noise, seed 1): 0.08367 ps rms, bounds 0.07662 to 0.09229, PASS under the ruling (half the
  line 0.2845). 8a 0.7164 ps move, ratio 1.259; 8b 2.031 for 2; 8c 0.165 fs, 0.002 of the figure. Known source
  4.29e-20, 73.8 times the stage's own a node.
- The reports with --more-reports present: core_regulated reach 1.206 GHz; at 1 V 1.57 GHz; sky130A 0.7166 to
  1.593 GHz.
Decision: 2471 s is under an hour, so the proposed command carries --more-reports (brief D), and the kept
pass_ring is made with it. The cost of the flag: against the first revision's kept plain run (1713 s) about 760 s,
not measured on the same day's load (one figure, not a pair).
Placeholders XXXRATIO, XXXFLOOR, XXXC4 filled from run D, to be checked against the kept runs. _probe/ removed.
Booking B1123 extended to 20:15. Run E (tests twice, harness whole) started about 16:30.
Measured: above. For: A, B, D.

## 2026-12-10 16:45:28 -0700 | Run E, part read: the tests pass twice; the harness cannot see one test

Measured (aibox, start gate, run E started 16:30:01, still running): `unittest discover` twice, "Ran 105 tests",
OK both. The harness's baseline: "104 tests, 104 passed"; NO BREAK for Guards.test_every_authority_value_has_its_cases;
NOT CAUGHT for the two breaks aimed at Decisions.test_wrong_pass_chance ("7 degrees of freedom a seed", "each look
at the whole chance").
Cause, by reading: test_wrong_pass_chance had a docstring, so unittest's verbose line for it is two lines and the
harness's pattern does not read it; the test is missing from the baseline (104 of 105), so its failures are never
counted. On the desktop, wrong_pass_rate with the gate's dof times 7 gives 0.36 wrong passes for all eight moving
together, pooled (200 trials), and with each look at the whole chance 0.149 (1000 trials), against the limit 0.128:
so both breaks would fail the test once the harness can read it.
Change: the docstring made a comment (it says why); a break dropping phase_noise.offset_hz from AUTHORITY_NUMBERS,
aimed at test_every_authority_value_has_its_cases. 199 breaks, all applying. The harness is run again whole (run F)
once run E ends. Booking extended to 21:45.
Measured: above. For: C, E.

## 2026-12-10 17:35:50 -0700 | Runs E and F read: tests twice OK; the harness 199 of 199

Measured, run E (start gate, 16:30:01 to 17:01:57): tests twice, 105 OK each; harness "196 of 198 breaks caught
... 103 of 104 tests that passed have a break", exit 1 (the docstring above).
Measured, run F (start gate, 17:02:30 to 17:35:32, the tree as it stands now for code and tests): `unittest
discover -s cells/ring/gate/tests -t .` twice, "Ran 105 tests in 9.984s" OK and "Ran 105 tests in 10.497s" OK;
breaks.py: "baseline: 105 tests, 105 passed, 0 skipped (none), the same names and results in two runs of the
unbroken copy"; "199 of 199 breaks caught by the tests aimed at them (0 not applied); 105 of 105 tests that passed
have a break; against the baseline above"; exit 0.
No change to check.py, bench.py, authority.json, the stubs or the tests after run F's start. Kept runs started
17:35:50 (keptR2.sh, --more-reports, fail_speaks, fail_slow, fail_unequal, pass_ring, each twice, each from a
throwaway copy, each start through the start gate).
Measured: above. For: C, E.

## 2026-12-10 19:05:05 -0700 | Kept runs: the three failing stubs, each twice, the same under gates/run's steady()

Measured (aibox, keptR2.sh, `--more-reports`, each from its own copy, each start through the start gate; times
from keptR2.sh's `date`; standard error 0 bytes each):
- fail_speaks run 1 17:38:46 to 17:38:54, run 2 17:41:15 to 17:41:22: `3 checks: 1 passed, 2 failed; 2
  reported`, `time taken in 0 s`, `GATE F1: NOT PASSED`; 5b refuses both options on `.meas`.
- fail_slow run 1 17:43:45 to 17:50:47 (413 s by the gate), run 2 17:52:31 to 18:01:36: `FAIL 1` 1.731 GHz against
  1.919 (core_regulated reported 0.8825), `5 checks: 4 passed, 1 failed; 3 reported`, `GATE F1: NOT PASSED`.
- fail_unequal run 1 18:02:30 to 18:31:33 (1736 s by the gate), run 2 18:32:31 to 19:03:54: 5, 1, 3, 6a, 6b
  pass; `FAIL 4` at 1.25 / 1.5 / 1.62 GHz, 0.01501 / 0.01617 / 0.01678 of a period, lower bounds 0.01367 / 0.01475
  / 0.01539, decided at look 1 (each phase its own sd, 0.975 a look); `12 checks: 9 passed, 3 failed; 3 reported`,
  `GATE F1: NOT PASSED`.
compare_kept.py (gates/run's own steady(), loaded from the tree): fail_speaks 17 and 17 lines, fail_slow 25 and 25,
fail_unequal 41 and 41, each "the same". pass_ring run 1 started 19:05:00.
Measured: above. For: E.

## 2026-12-10 20:36:54 -0700 | pass_ring kept twice; booking released; committed 0a07f3e; the entry's hashes

Measured (keptR2.sh as above): pass_ring run 1 19:05:00 to 19:48:42 (2614 s by the gate), run 2 19:48:45 to
20:35:19 (2787 s); each `17 checks: 17 passed, 0 failed; 19 reported`, `GATE F1: PASSED`, standard error 0 bytes;
65 and 65 lines, the same under gates/run's steady(). Run 1 is line for line run D's output but for the times
(diff with the time lines removed: no difference), so the gate's own noise values repeated in three containers at
three hours (8: 0.08367 ps each).
Booking B1123 released 20:35. The first of each pair copied to controls/ (fail_speaks.txt came out byte for byte
the first revision's). README: kept runs, Time (pass_ring 2614 s, all four 4763 s, --more-reports about 15 min
more than the first revision's plain kept run, at different hours' load), the harness's figures, finding 10.
No code or test changed after run F's start (mtimes: check.py 15:50:07, bench.py 15:44:32, authority.json
15:48:19, tests 16:41:51 at the latest).
Commit 0a07f3e5d8ead549867a3c56d558977f6b6d2864 on gate-F1. gates/run's own gate_hash("cells/ring/gate") on the
worktree and on a git archive of the commit: 00b31a95c3e9c825161660c82c86bd2923888e0e48cb76b2630332054a015608;
pass_lines_hash("F1"): 6c9baaf0c6fd15e659e333a8680b29853ab31ffa51716f83dcd970e6c40dba02.
Plants re-found absent: README line 439 holds "Start-up from rest"; README line 311 gives the floor as 0.165 fs,
0.002 of the figure; check.py line 141 has number(x, above=0); test_revision.py line 354 holds ("more than twice",
(1.2, 0.569, 2.0), False).
Measured: above. For: E, the report.
