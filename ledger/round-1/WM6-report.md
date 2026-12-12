Saved by the lead from WM6's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WM6 is the verifier of
gate M after its sixth round, on a copy of the seam in which the lead had planted errors (key-WM6.md, hashed in the
ledger before the copy was planted; not shown to the verifier).

# WM6 report: gate M after round 6

All gate runs went to aibox in the pinned image, from my scratch copies `work\c1`, `work\c2` and `work\c3`, one at a time, each through the start gate. They ran under booking B1116 (14:04 to 14:58), which is released. `tree\` is as I received it: `diff -rq tree work/c1` shows only my own added files.

There were three runs:
- **Run 1** (14:07:34 to 14:07:42): the hashes, `--list`, and the two short controls. Its test suite did not import, because I called it wrongly (`-m unittest tests.test_gate_m` under `-I`). I re-ran the suite properly in run 2.
- **Run 2** (14:15:04 to 14:28:52): the suite, my probes A and B, and the passing and doubled-latency controls.
- **Run 4** (14:32:34 to 14:58:10): the suite again, `--list`, and 22 harness breaks by `--only`. There was no run 3.

## Findings, most serious first

**1. A limit stated before the round has been taken out of the README, and it is still true.**
- `before/model/gate/README.md:325` says: "That the same seed gives the same result. The gate requires it of a model and does not check it."
- No such sentence is in the tree's README. The only mention left is the requirement itself (`README.md:122-123`).
- Nothing in `check.py` runs a seed twice to compare. Checks 1a and 1c rely on it: each tone is run once and once inverted, from the same seed.
- GM6's report does not say this limit was removed.

**2. The README gives the wrong size for the largest whole number, and no test would notice.**
- `README.md:251` says "A whole number is at most 2^63".
- The code has `BIGGEST = 2 ** 53` (`check.py:711`), and GM6's report says 2^53.
- Probe A3 shows the code's rule: `latency_words` of 2^53 is taken; 2^53+1, 2^60 and 2^63 are refused.
- My break WM6-8 changed the code to 2^63 and was **NOT CAUGHT**. The one test at that edge (`test_gate_m.py:2145`, `word_ui` 2^53+1) still passes, because that setting is also refused on another key.

**3. `pass_lines.M.control_step_per_word.word_ui` is not held to be a whole number. A non-whole value stops the gate with a TypeError and no line naming the key.**
- `README.md:87` says "its word a whole number". `CONTROL_KEYS` (`check.py:157`) has the right label, but its test is `lines_number(v, 1.0, above=False)`.
- Probe A1: `check_lines` accepts 1.0, 20.0, 20.5 and 2^53.
- Through the gate's own command (probe B1, `--only 3c`), 20.0 and 20.5 each end with stderr "the gate stopped on an error it did not expect (TypeError): slice indices must be integers or None or have an __index__ method". The exit code is 1, there is no FAIL line and no verdict.
- The stop comes in `steps_moved` (`check.py:470`). In a whole run, 1a to 3b would run and print their lines first. This is exactly what decision E2 forbids.
- The test (`test_gate_m.py:2199`) never tries a non-whole word.

**4. E6: 1a and 1c give a false cause when the gain is below -3 dB everywhere.**
- `above_sweep` (`check.py:562-572`) decides that the bandwidth "lies above the sweep's top" whenever the peaking is finite and no crossing is found.
- Probe A6, check 1c, with a model returning 0.3 times its input (flat -10.46 dB): the line says "the gain does not fall 3 dB inside the sweep: the bandwidth lies above the sweep's top (4.5 MHz)". The gain is under -3 dB at every point, so there is no bandwidth at all. A gain of 0.6 (-4.44 dB) gets the same words.
- The verdict (FAIL) is right; the cause is false.
- `README.md:65-67` and `:367-369` state the rule without this case. The same function serves 1a (I read this; I did not run it).

**5. The gate's own files: values of the right JSON kind but no meaning are used as given, and the README's account of what happens is not complete.**
- `README.md:372-376` says a key missing inside them, or of another kind, "stops the gate with Python's own error (a KeyError or a TypeError)". Probes A4, A7 and B1 show more than that:
  - `gate_choices.offsets_ppm: []`: check 2 prints only its report line, and `judge` with every other check passing prints **GATE M: PASSED**.
  - `check_3a.settings: []`: no 3a line at all.
  - `step_limit_slack_steps` set to `true` or Infinity: a move of 2.999999 steps passes a limit of 2. Run through the gate with Infinity, 3c passes 3 of 3.
  - `held_if_worst_error_under_ui: true`: taken.
- The stops are not always the errors the README names:
  - `jitter_tolerance: []` gives an AttributeError;
  - `readings: []` gives an IndexError in 1b (and with `--only 3c` it is not noticed at all);
  - `check_3b.seeds: []` gives a ValueError.
- These files are guarded by the registry's hash, so this matters only if a hashed file is wrong.

**6. Some guards of the round have no test that fails without them (breaks of my own, run 4).**
- **WM6-7, a reading's fault not a fault: NOT CAUGHT.** The file test (`test_gate_m.py:2276-2307`) covers `targets.json`, `authority.json` and `interface.json`, but not the readings.
- **WM6-5, the F4 report's tolerance typed into the code: NOT CAUGHT.** No test changes `declared_steps_tolerance_steps`, although `README.md:33-35` says tests now change such figures and see the check follow.
- **WM6-4, check 2's "phase against the trace" zeroed where not finite, before `unread`: NOT CAUGHT.** This is the gap GM6 admits in its report (its figure tests swap the value inside `unread`). It is not stated in the README.
- WM6-8 is finding 2.

**7. The report line to F4 can say the steps were kept when the phase was off the grid.**
- It measures only `y[::upd]` (`check.py:881-885`): net changes over updates aligned at bit time 0, in the spread-on runs only.
- Probe A5, "midupdate_frac": the phase is half a step off the grid for one UI in every update. The report says "every change over an update was a whole number of the declared steps". The step line does fail that model (3.000000 against 2).
- With the spread off nothing is measured at all: a phase standing between codes there is reported as kept.
- `README.md:175-178` says "with the spread on" for the largest change only; the line's last clause has no such qualification.
- WM5's own rotator (dpc 2, max 1, and dpc 32, max 2) is correctly reported as "did not move in the declared steps".

**8. A harness child process runs without `-B`.**
- `tests/breaks_gate_m.py:661` runs `[sys.executable, "-I", ...]`. The `PYTHONDONTWRITEBYTECODE=1` it sets in the environment is ignored, because `-I` implies `-E`.
- Its copies are temporary, and nothing was left behind (`run4_pycache.txt` is empty). But the rule "every Python process carries `-I -B`" is broken.
- `test_every_subprocess_of_these_tests_runs_python_with_minus_b` scans only `test_gate_m.py`.

**9. Small false causes and casts.**
- A `pass_lines.M` of null, or a `pass_lines` that is a list, is reported as "spec/targets.json has no pass_lines.M" (`check.py:990-992`; probes A8 and B1).
- A fully masked numpy array is judged on its hidden data (probe B3, both keys). A uint64 of 2^63+1 is rounded. `README.md:73-74` says "Nothing is cast".

**10. The registered gate is not the gate the writer reported.**
- `gates/run --hash` (run 1) gives M `82ecf476…b407`, which matches `parcels.json`.
- GM6's report gives `ff2c4377…25c2`. The pass lines match (`e52a24da…`).

## Limits, my list against the README

I read the README whole before writing `work\my-limits.md` (I needed its commands), so my list was not written blind.

| # | Limit | How it ended |
|---|---|---|
| L1 | Same seed, same result: not checked | **a finding** (1) |
| L2 | Closed form against a time-step model | stated at README:364-366 |
| L3 | 1b cannot tell a loop from none | stated at README:282-288 |
| L4 | Tolerance below the bandwidth | stated at README:289-297 |
| L5 | 3b is an extreme over 8 seeds | stated at README:298-299 |
| L6 | 3b at the paper's jitter is only reported | stated at README:300 |
| L7 | Bounded jitter is not in the stimulus | stated at README:301-312 |
| L8 | Check 2's windows read means | stated at README:313-314 |
| L9 | A model built to deceive; the disk; root | stated at README:315-322 |
| L10 | Error ratio from a Gaussian | stated at README:323-324 |
| L11 | 5 Gb/s only | stated at README:325 |
| L12 | Whether it can be built | stated at README:326 |
| L13 | How often the code changes | stated at README:327-329 |
| L14 | The code itself; uneven rotator | stated at README:330-331 |
| L15 | Phase off the grid | stated at README:338-342 |
| L16 | Honest slewing fails | stated at README:343-347 |
| L17 | A trace of one update or less | stated at README:348-349 |
| L18 | The setting's latency and jitter | stated at README:350-352 |
| L19 | Bang-bang ramp error | stated at README:353-354 |
| L20 | Early part of a run; one seed (2, 3c) | stated at README:355-357 |
| L21 | Hang | stated at README:358 |
| L22 | Declared rotator; report measured on spread-on runs at aligned updates | **a finding** (7); the rest stated at README:359-363 and 173-178 |
| L23 | 1a/1c no crossing with a gain below -3 dB | **a finding** (4) |
| L24 | A pass line of the right kind but the wrong figure | stated at README:370-371, 88-90 |
| L25 | Gate files: empty lists, true, Infinity used; other errors | **a finding** (5) |
| L26 | Unknown setting keys | stated at README:377-378 |
| L27 | Other data | stated at README:379-381 |
| L28 | Transfer at large signals | stated at README:382-383 |
| L29 | Control `word_ui` not whole | **a finding** (3) |
| L30 | Masked or large-integer results cast | **a finding** (9) |
| L31 | Size of the largest whole number | **a finding** (2) |
| L32 | Vote divides the word, not the update | stated at README:170, 253-256 |
| L33 | Warning causes; underflow not heard | stated at README:332-337 |
| L34 | A null `pass_lines.M` told as absent | **a finding** (9) |

Comparing the two READMEs' limits one by one: every limit in the old one is still present except "same seed" (finding 1).

## The eight common points

1. **A figure that is not finite.**
   - Through the child (probe B3, 25 kinds × 2 keys plus 2 more): NaN gives "not finite everywhere" (a stop), and 1e308 is judged and fails.
   - No PASS was printed on a figure that is not finite.
   - Empty lists in the gate's own files do pass (finding 5).
2. **Where the verdict's values live.**
   - `declared_steps_tolerance_steps` is in `authority.json:106-107` with its reason. It does not decide a verdict, and no test holds it (finding 6).
   - `BIGGEST` is typed in the code, and the README gives the wrong figure (finding 2).
   - The bounds of decision E5b ("at least 2", "at most dpc") are typed in the code and stated at README:249-256.
3. **Lines read whole.**
   - Every key the code uses is in `LINE_KEYS` and `CONTROL_KEYS`, and every key there is used (`limit_ppm` only in what is printed; `rests_on` is not read, as stated).
   - Probe A1 tried 20 values × 15 keys; every bad kind is refused except non-whole `word_ui` (finding 3).
   - `step_ui` of 0.3 is taken. README:87 only asks "under a UI", so that is stated.
4. **Kept runs.** 4 of 5 compared, each by its own command with masking:
   - `fail_step_limit` and `fail_step_dither`: same (run 1).
   - `pass_loop` (PASSED, 30/0) and `fail_latency` (NOT PASSED, 27/3): same (run 2).
   - The three changed kept runs differ from `before\` only at line 40, plus the time.
   - The registry's commands and "must" fields agree with the README's list; the `parcels.json` diff is the hash alone.
   - `fail_no_saturation` was not run.
5. **Children.**
   - The gate's child runs with `-I -B`, and no `__pycache__` was found after runs 1, 2 or 4.
   - The harness's child does not (finding 8).
6. **Can the gate's own tests fail?**
   - The suite ran twice: "Ran 138 tests in 203.907s OK" and "Ran 138 tests in 190.886s OK". The 138 names are identical.
   - Breaks: 22 by `--only`, "18 of 22 breaks caught; 1343 s".
     - Writer's breaks redone: 5 of WM5's (2, 3, 4, 7, 8) and 8 of the round's own, all caught by failure, by the tests GM6 names.
     - Mine: 5 of 9 caught (WM6-1, 2, 3, 6, 9); 4 not caught (WM6-4, 5, 7, 8).
   - `--list`: "191 breaks, 0 whose text is not found once" (200 in my copy, with my nine added).
7. **An error the gate does not expect.**
   - "The model's process ended before it answered (it exited, or it crashed)" names both of its causes.
   - Finding 3 is a stop in the gate's own words, but naming no key. The causes in findings 4 and 9 are false.
8. **Is the text true?**
   - The README figures I checked hold: 70.8, 61, 28 ppm, 0.0578, 0.0356, 0.0121 and 0.0157 UI, 72 runs, 18 points from 0.25 to 4.5 MHz, 4 UI and 64 steps.
   - The `rests_on` entries and PLAN A7's M rows agree with the keys.
   - False or incomplete: findings 1, 2, 3, 4 and 5.
   - GM6's line citations are right. Its report does not name the two breaks it says it mended.

## My brief's points

1. **E2:** findings 3 and 9. A wrong key or value is refused with a FAIL line of M naming it, "the model was not run", and exit 1. `gates/run` reads that ending as a fail.
2. **E3:**
   - 4 gate files × 8 kinds, and the setting × 8 kinds plus 7 bad keys (probes B1 and B2): every one gives a FAIL line naming the file, with exit 1.
   - An empty-object `authority.json` stops with "(KeyError): 'gate_choices'". The README states that, but see finding 5.
3. **E4:**
   - Refused, with identical words from the child and from `Model.run` (the gate puts "the gate refused the model's result:" in front of the child's): bool, complex64, complex128, object, U, S, datetime64, timedelta64, structured, None.
   - Taken: f8, f4, f2, longdouble, int and uint kinds, a list, a masked array (finding 9).
   - A scalar, an array of the wrong length, or a column: "has … entries" (a stop).
4. **E5:**
   - Each bound was tried at both sides (probe A3): it refuses at 65 and at 3 (above dpc), at update 8 and 40, and at vote 3, 8 and 40. It takes vote 5 with an update of 4.
   - The word rule is the right one: the decimator sums over a word, which is what `pass_loop.py:52` and `check.py:634` already assume. The code (`:783`), the README (`:170`, `:253-256`) and the tests (`:2154`, `:2173-2174`) all apply it, and WM6-6 was caught.
   - The F4 report: finding 7. The tolerance of 1e-6 is the step line's slack, reused. It lets through nothing measurable at the aligned update points.
5. **E6:** finding 4. A peaking that is NaN or infinite gives "could not read" (held by a test). A finite peaking with no crossing always gets the "above the sweep" words.
6. **E1:** findings 6 and 2.
7. **Registry:** point 4 above, and finding 10.
8. **Text:** point 8 above.

## Not checked

- The harness's whole run (the lead's), and `fail_no_saturation`.
- 1a, 1b, 2 and 3a run whole on odd models through the gate (only functions in-process, or 3c and 3b through the gate).
- Which two breaks GM6 mended (the report does not say).
- `gates/run --controls` itself.
- Only read, not run: the plan rows, the `-I`/`-E` effect on the harness child, and 1a's use of `above_sweep`.
