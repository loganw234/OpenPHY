# GF1R3: gate F1, third revision round (ledger)

Brief: .ledger/round-1/brief-GF1R3.md; the verifier's report WF1b-report.md. Worktree OpenPHY-parcels/gate-F1,
branch gate-F1, on 0a07f3e.

## 2026-12-10 23:27:23 -0700 | Sections A to E on the desk; commits 5f36992 and 479f39c; runs P and Q

Booked B1223 (aibox, shared, 23:15 to 03:00, OpenPHY/GF1R3) after the list showed 7 of the project's bookings live.

Run P (aibox, 23:15:00 to 23:22:41, one start for each tree, each through the start gate): an import hook
(scratchpad GF1/r3_importprobe.py) logging every import asked for after the first generator started.
- On 0a07f3e, six modes (default with fail_speaks; --all --more-reports --jobs 2 --line-ghz 1.5; --only generator
  with pass_ring; --only reach with pass_ring, 302 s; an absent profile; --jobs 0): no import after the generator.
- On the working tree of 23:15 (the loader in, tests not yet), five modes: none; no (A) line.
Measured, read from r3P/old/build/late.txt and r3P/new/build/late.txt: only "start" and "generator started" lines.

The changes (commit 5f36992, then 479f39c adding one break):
- A: check.py loads spec, spec.profile, sim, sim.kits, sim.spice and bench by path, compiled from source; no
  sys.path change; Python's modules it uses imported first; self_check before the first generator and before the
  last line; LOAD_FAILS a FAIL. Tests tests/test_isolation.py; breaks 11.
- B: PR_SET_CHILD_SUBREAPER with rule (c); reap_leftovers after each generator and before the last line; README
  "What the stream holds". close_process's printed line kept as before, so the kept runs' lines do not change.
- C: supply_faults, netlist_faults; NOISE_STEP_MAX_PS 10; README list of every line with a test against the code;
  authority jitter.about, count_note, noise_step_note; bench.noise_sources' docstring; non-whole cases; typed pairs.
- D: 8b case; exit 4 for the unexpected error; --only exit 3; cover NaN; jitter_verdict refusals; floor_ok negative;
  8n edges by nextafter; W3, W5, W6, W9, W10, W11, W12, W13, W14, W16, W17 as tests and breaks; the harness counts
  ERROR apart.
- E: README 0.453 (0.5 / 1.103, check.rms_bounds at 157 dof, 0.95); the noise step guarded.

Run Q started 23:27 (commit 479f39c, a throwaway copy): the image's user and PATH, the tests twice, the harness whole.

## 2026-12-10 23:34:44 -0700 | Run Q on 479f39c read; mended; commit 7f1ce2c; run Q again

Run Q (23:32:30 to 23:33:44; output scratchpad GF1/r3Q1/log.txt). Measured, read from the log:
- the image runs as uid 1000; no PATH directory, no sys.path directory and not /usr/bin/python3 is writable by it;
  PATH's first entry /headless/.local/bin does not exist; ngspice is /foss/tools/bin/ngspice.
- tests: 121 run, one subtest ERROR both times (Imports.test_a_foreign_module_is_a_fail_by_name [imported after it]:
  `.replace` bound to a tuple, the test's own fault); every other test ok, Leftovers and the isolation tests included.
- the harness stopped at its baseline on that error (exit 2): no break was tried.
Mended: the test's precedence; and, from the probe, check.trusted_path (PATH cut to existing directories the
gate's user cannot write, set before the first generator), its test and break. Commit 7f1ce2c; run Q started again.

## 2026-12-11 01:15:14 -0700 | Run Q on 7f1ce2c read; six tests mended; commit 6963071; run R started

Run Q (23:40:00 to 01:14:09; scratchpad GF1/r3Q/log.txt). Measured, read from the log: tests 122 ran OK twice
(19.7 s each); harness baseline 122 passed twice, same names; "252 of 258 breaks caught ... 0 not applied; 122 of
122 tests that passed have a break"; "breaks: 252 caught by an assertion, 6 made an aimed test only err ... 0
missed". The six (all older than this round): a good prediction refused; the tolerance read as zero
(Prediction.test_good); 8: distinct stages, only the first analysed; card names compared with their case; an element
at the top level let through; too few cycles not refused. The harness whole took 94 min: over an hour, so the
whole run on the final commit is the lead's.
Mended: the six tests assert on the outcome (raised/outcome in test_gate_f1.py; a try in Check8's); breaks.py
--match for a part run. Commit 6963071. Run R: tests twice, the six breaks, then fresh fail_speaks, fail_slow and
fail_unequal against the kept runs. pass_ring's fresh run (about 44 min) does not fit before 03:00 with R: the lead's.

## 2026-12-11 01:48:15 -0700 | Run R read; final commit b253255; pass_ring's fresh run started after all

Run R (01:15:40 to 01:48:11; scratchpad GF1/r3R/log.txt and kept.txt). Measured, read from the files: tests 122 OK
twice (26.5 s, 26.1 s); harness baseline 122 passed twice; part run "6 of 6 breaks caught ... breaks: 6 caught by an
assertion, 0 ... err, 0 missed (a part run)" (exit 1 by design for a part run). Fresh runs on 6963071 against the
kept runs, under gates/run's steady(): fail_speaks 6 s, 17 and 17 lines, the same; fail_slow 508 s, 25 and 25, the
same; fail_unequal 1190 s, 41 and 41, the same; each exit 1, stderr 0 bytes, last line GATE F1: NOT PASSED.
So the kept runs' printed lines did not change: none is remade.
Final commit b253255 (6963071 plus the README's harness paragraph). R ended at 01:48, so pass_ring's fresh run
(about 44 min, ends near 02:35) fits after all: started on b253255. Entry hashes on b253255 (gates/run's own
functions): gate_sha256 d782bd64802b74f68878fcffbaf05dc9c368c640c8568f1e32204d2d83cebeef, pass_lines_sha256
6c9baaf0c6fd15e659e333a8680b29853ab31ffa51716f83dcd970e6c40dba02.

## 2026-12-11 02:29:38 -0700 | pass_ring's fresh run read; B1223 released; report

Fresh pass_ring on b253255 (01:48:41 to 02:29:33; scratchpad GF1/r3R/kept_pass.txt, r3K/pass_ring.2.txt). Measured,
read from the file: exit 0, wall 2452 s, stderr 0 bytes, last line GATE F1: PASSED; 65 and 65 lines, the same as
the kept run under gates/run's steady(). No kept run is remade. B1223 released 02:29. Left to the lead: the break
harness whole on b253255 (about 94 min).
