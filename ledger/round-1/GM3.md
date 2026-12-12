# Ledger of GM3, gate-writer for gate M, third pass (round 1)

## 2026-12-10 02:04:19 -0700 | Started; read the gate and VD's findings; the step limit measured

Read model/gate/README.md, check.py, authority.json, child.py, the stubs, the kept runs and tests/test_gate_m.py
whole; VD's report sections 1 (F5, F6), 2 and 3, and work-VD/mutate.py. Worktree gate-M3 at e04c5e0, clean.
Baseline: tests/test_gate_m.py on the desktop, "Ran 53 tests in 136.601s", "OK (skipped=1)".

The step limit, measured on the desktop with a probe (scratchpad GM3/steps_probe.py) that runs the tree's own
check_3b and check_3c with the model imported directly and measures, in every run whose config has
max_steps_per_update set, max over i of |phase_out[i + update_ui] - phase_out[i]| x dpc_steps_per_ui:
- passing stub, stubs/pass_setting.json: "largest move over any 4 UI = 2.000000000 steps" at each of the three
  jitter levels (limit 2); in 3c "largest move over any 20 UI = 1.000000000 steps" (limit 1). "in 70 s".
- parcel M's model (loop.py and setting.json copied from worktree M at f6b8156 to scratch; nothing done in M):
  the same four figures, 2.000000000 and 1.000000000. "in 75 s".
- the passing stub told to ignore the limit (new stubs/fail_step_limit.py): 2.000000000 steps at all three
  levels of 3b, so in 3b with the pass setting ignoring the limit changes nothing; in 3c
  "largest move over any 20 UI = 13.000000000 steps", and 3c's own line already failed it: "FAIL    3c  ...
  offset 5000 ppm: worst error 0.073 UI; it must lose lock, and it holds". "in 69 s".

Measured: as quoted above.
Believed: both the stub and M's model obey the limit by construction (both clamp each update's move to
max_steps_per_update in their word-by-word path, read in the source); the probe agrees on these stimuli.
For: the lead. The passing stub obeys, so I go on and add the check.

## 2026-12-10 02:27:56 -0700 | Breaks run cut on the lead's word; moved to aibox

On the desktop I started tests/breaks_gate_m.py with 8 workers (booking B0979) at 02:16. The lead asked for
the load off the desktop. The run had printed only "unbroken: the tests pass (163 s)" and no break's result
(results are printed at the end), so all 111 breaks were cut. I stopped it through its task id (the shell I
started it from), then found no python process left whose command line held breaks_gate_m, test_gate_m or
openphy-break, removed its nine temporary folders under %TEMP%, and released B0979 ("RELEASED B0979 ...
[released 2026-12-10T02:26:11-07:00]"). The harness now prints each break as it ends, can write its lines to a
file (--out, under build/ through env/run), can run part of the list (--part), and with --quick runs the
16-second set of fast tests first ("Ran 73 tests in 15.926s") and the slow ones (the whole-tree test and check
3b's) only where no fast test catches. All 111 are to be rerun on aibox in the image, two workers.

Kept runs so far, made on aibox through env/run (booking B0980): fail_step_limit "exit 1 wall 6 s";
pass_loop "exit 0 wall 311 s"; fail_latency "exit 1 wall 223 s". Against the old kept runs the passing and
doubled-latency stubs differ only by the two new step-limit lines (PASS, 2.000000 and 1.000000 steps) and the
count line (28 -> 30 passed; 25 -> 27 passed, 3 failed).

Measured: as quoted.
Believed: nothing new.
For: the lead.

## 2026-12-10 03:26:41 -0700 | Breaks of check.py on the new tests: every one caught

Run in the image on aibox through env/run, two workers, --quick (a line then names only the fast tests that
catch it, with "(the slow tests not run)"), in three calls:
- part A (breaks 0 to 55): "53 of 56 breaks caught; 792 s"; not caught: "no pass ignored" (my test of judge()
  did not reset the gate's list of lines between its two cases), "2: window line doubled" (my 100 ppm wobble
  also passed the trace's 1 percent cap, so the cap caught the model and the window line was not needed) and
  "2: lost lock with no upper bound on the slope" (my trace of 1050 ppm also failed the trace's level). The three
  tests were put right (the list reset; a 79 ppm wobble, "largest 979.0"; phase 1045 and trace 980 ppm,
  "apart by 65.0 ppm").
- part B (breaks 56 to 110): "55 of 55 breaks caught; 2430 s".
- the three again, on the tests put right: "3 of 3 breaks caught; 183 s".
In each the unbroken copy passed first: "unbroken: the tests pass (153 s)", "(140 s)", "(151 s)".
So 111 of 111 caught; parts A and B ran against the test file before the three were put right, which only
changed those three tests and the judge helper.

Gate M's hash, from python -I gates/run --hash after the kept runs were put in: "M f0a186d0d34fe66d79be9a3ffb650b38dbf5d295b18cb41e1a5c896da7c06e24".

Measured: as quoted.
Believed: a fresh full run of all 111 on the final test file would also give 111 of 111 (not run: an hour on aibox).
For: the lead.

## 2026-12-10 04:36:39 -0700 | The same breaks against the tree as it was (e04c5e0): before

The checker and tests of e04c5e0 (git archive into a folder build-before/ of the worktree, removed after),
same harness, in the image on aibox, two workers, --quick: part A "28 of 47 breaks caught (9 not applied to
this checker); 1837 s", part B "27 of 41 breaks caught (14 not applied to this checker); 2348 s". So 55 of the
88 breaks whose text is in the old checker were caught; 23 breaks are of text the old checker does not have
(the new printer, the step limit, the figures moved to authority.json). Not caught before, among others: VD's
four (1a at -6 dB, 1a without the inverted run, the peaking without the parabola, 3b from UI 0), the model's
contract (no key, wrong length, not finite), "no pass ignored", "a part run given a pass", every stimulus of
3a and 3b (ramp, depth, slope, run length, still phase), the vote's arithmetic, and 3c's jitter and step. VD's
fifth, 1b's Gaussian at twice the jitter, was caught then by the whole-tree test only.

Measured: as quoted.
Believed: nothing new.
For: the lead.

## 2026-12-10 04:52:36 -0700 | Done: committed 1f04924 on gate-M3; report

The one command with controls, in the image on aibox (OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I
gates/run --controls --no-tests): "exit 3 wall 942 s"; every check "ok", including for gate M each of the four
controls "not passed, as it must" / "passed, as it must" and "the kept run ... is what the gate prints now";
last line "part run (the tests were not run): no pass given (4 notes)". Bookings B0979 and B0980 released.
tests/test_gate_m.py passed in the image as the unbroken copy of the last breaks run: "unbroken: the tests pass (151 s)".

Report as sent to the lead (the final message of this session). In short:
1. check.py: the step limit (3b, 3c); four figures read from authority.json; every line through say().
   authority.json: transition_density, counted_from_share_of_run, step_limit_slack_steps (each with a note),
   check_1c {setting, latency_times}, check_2.setting. README: the F6 sentence made true; the step-limit change
   in the section on changes after results; the limits of 3b's held levels; the new stub; the breaks script.
   New stub fail_step_limit.py and kept run; the three kept runs remade; registry: hash and the new control.
2. Breaks: before 55 of 88 applicable (23 not applicable to the old checker); after 111 of 111.
3. Step limit: stub and M's model obeyed before (2.000000000 / 1.000000000 steps). Control fail_step_limit:
   "FAIL 3c ... offset 5000 ppm: worst error 0.073 UI; it must lose lock, and it holds", "FAIL 3c the code's
   step limit: ... moved at most 13.000000 steps ...", "GATE M: NOT PASSED", wall 6 s on aibox including ssh.
4. Kept runs differ from the old only by the two new step lines and the count line.
5. Hash f0a186d0d34fe66d79be9a3ffb650b38dbf5d295b18cb41e1a5c896da7c06e24.
6. Outside my files: gate M's registry entry has no in_image (VD F6); child.py lets the model's process reach
   the answer pipe (read, not tried); the step limit reads phase, so a rotator with nonlinearity fails it.

Measured: as quoted in this and earlier entries.
Believed: see the report's section 7.
For: the lead.
