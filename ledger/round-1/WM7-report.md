Saved by the lead from WM7's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WM7 is the
verifier of gate M after its seventh round, reading a copy of the seam branch the lead had planted errors in.
The key to the plants is key-WM7.md; the score is in lead.md.
# WM7 report: gate M after round 7

Ten findings, in order of seriousness. Route 2 of the added point is open (finding 1); route 1 is closed. Every gate run went to aibox in the pinned image, through the start gate, one process at a time, under booking B1149 (17:16 to 18:52, now released). The load on aibox was 8 to 14 throughout. `tree\` is as I received it: `diff -rq` against `work\a` and `work\b` shows only my `build\` and `wm7\` folders.

## Findings, most serious first

**1. Route 2 is open: a model's process can put a line into the run's output, and the README says it cannot.**
- The model reaches the output through `/proc/1/fd/1`, which belongs to the container's entry shell, one level above the gate.
- Run 3 (`wm7/routes.py`, model `forge.py`, `--only 3c`):
  - The model's child could not open the gate's own `/proc/104/fd/1`: `[Errno 13] Permission denied`. So the gate's `prctl` works.
  - The same model wrote to `/proc/1/fd/1`, a pipe (`pipe:[7258800]`). PID 1 is `bash`: the process list was `1 0 bash | … | 25 19 python3`.
  - The line `ok    gate M passes (forged via /proc/1/fd/1, route 2)` arrived twice in the output on the desktop, ahead of the gate's own lines.
- The gate itself still ended `GATE M: NOT PASSED` with exit code 1. `gates/run` reads the gate's last line and exit code, so it is not moved. A reader of a saved transcript is.
- `README.md:132-134` says: "The arrangement in which the lead knows no way is the one used for anything that counts: `env/run` starts the one command as the first process of a container with no terminal, its output a pipe with no name." That is false:
  - `env/run:115-118` starts `/bin/bash -lc TIED` as PID 1, and the gate is a child of it.
  - That bash's fd 1 is the output pipe, and nothing closes it to the model.
- No limit in the README states this route.

**2. Section A's fix is incomplete: 1a and 1c still give a false cause, and no test can see it.**
- `check.py:573` picks the cause from one point: `NoCrossing("under" if db[0] < -3.0103 else "above", …)`.
- The writer's report (A) says "'under' when the sweep's highest point is below −3.0103 dB". The code does not do that.
- Where the gain rises across the sweep (`db[0]` under −3 dB, the peak at or near the top, no crossing after it), the line takes the "under" words and contradicts itself.
- Run 2 (`probe.txt:7-16`), gain rising from −6 to 0 dB, prints: "the gain is 3 dB down or more at every point of the sweep, its first (0.25 MHz) too (its highest point is 0.00 dB)".
  - The case "first −3.5, the rest 0" gives the same words.
  - So do "rises to +1 then falls to −2.9" and "first −3.02, peak +1".
- Through the gate's own command, a high-pass model of my own with a 1 MHz corner (`probe.txt:254-257`) gives 1a ×3 and 1c "3 dB down or more at every point … (its highest point is −0.21 dB)". The gain there is −0.21 dB, nowhere near 3 dB down.
- The verdict (FAIL) is right; the cause is false. This is the same kind of fault as WM6's finding 4.
- `README.md:401` says "Which of the two causes is given is read from the sweep's 18 points": in fact it is read from the first point.
- Break WM7-1, which sets the rule to `db.max()` (the rule the writer reports), is **NOT CAUGHT** (run 3, fast and slow tests both run). Every no-crossing case in `test_the_cause_is_taken_from_the_points_of_the_sweep` (`test_gate_m.py:2505-2506`), and every flat gain in the test at 2485, has `db[0]` and `db.max()` on the same side of −3.0103.

**3. A limit the README stated before the round is gone, and it is still true.**
- `before/model/gate/README.md:348-349` says: "A trace of one update or less, with the step limit: it has no whole span, and `steps_moved` gives 0 for it. No run of the gate's is that short."
- The round-7 README does not hold it. I searched with Python for "one update or less", "no whole span", "is that short" and "whole span": none is found.
- The bullet next to it ("An honest phase…") was reflowed and kept, which hides the removal.
- The code still has `check.py:688` `if y.size <= upd: return 0.0`.
- Since the round, the reading of `authority.json` accepts `check_3b.ui_a_run` and `check_3c.ui_a_run` of 1, so such a run can now be configured. The file's hash is what prevents it.
- The writer's report does not say this limit was removed.

**4. Section B's guards are mostly untested: 9 of my 12 B breaks were not caught.**
- The code refuses every one of these values today: run 2's probes through the gate's command each give `FAIL M`, "the model was not run", exit code 1.
- But no test would notice if a guard were dropped. These breaks were **NOT CAUGHT**, with the full suite run each time:
  - WM7-2: `check_1c.setting` no longer held to the paper's settings. Only `check_2.setting` has a test case.
  - WM7-5: a setting named twice.
  - WM7-6: `to_hz` not held above `from_hz`.
  - WM7-7: `settle_ui` not held under `ui_a_run`.
  - WM7-8: a vote's group longer than the word.
  - WM7-9: `check_3a.settings` no longer held to the paper's settings.
  - WM7-10: a seed of −1 taken.
  - WM7-12: a density over 1 taken.
  - WM7-13: 0 or a negative taken where a number above 0 is needed.
- Of `check_authority`'s rules, only these have a test case: lost under held, `check_2.setting`, `check_3b.rate`, the window, and the search's order (`test_gate_m.py:2559-2580`).
- The writer's claim of "one per kind of fault per file" does not cover the range rows, which are tested on one side only.

**5. The refusal of whole numbers past −2^53 has no test.**
- `REFUSED_CASES` (`test_gate_m.py:2459`) holds `"big"` (+2^53+1) but not `"bigneg"`. `bigneg` is built at line 2445, and the test even has a branch for it at line 2715, but it is never run.
- Break WM7-3 removes the `int(got.min()) < -2 ** 53` half of the guard in `Model`, and it is **NOT CAUGHT**.
- The code itself refuses −(2^53+1) today, both in `Model.run` and in the child (`probe.txt:173-174`), and through the gate's command.

**6. Some values that pass the authority reading one by one still stop the gate with no verdict.**
- `check_authority` accepts `check_3b.skip_periods` = 10, which reaches past the run.
  - `--only 3b` then ends with stderr "the gate stopped on an error it did not expect (ValueError): zero-size array…" (`probe.txt:531-534`).
  - There is no `FAIL M` line and no verdict, and the model has already run.
- It also accepts a vote `group_ui` of 3, which does not divide the word of 8 (`probe.txt:131`).
- It accepts a key outside the rows, such as `paper_loop.config.update_ui: "x"`, which is handed to the model: "the model raised ValueError" (`probe.txt:536`). The README says unused keys "are not read", but this whole config is passed to the model.
- A `transfer.ui_a_run` of 50000 degrades properly to `FAIL 1c`, but the line names the cause as "the gate's arithmetic on what the model returned", which is false: the authority file made it.
- Section B claims a fault in these files is "a `FAIL` line of `M` naming the file and the key; the model is not run" (`README.md:103-105`). That does not hold for these combinations.
- All of these are guarded by the registry's hash.

**7. A README sentence is false: `README.md:100` says "a seed a whole number of at least 1".**
- The code's rule is `SEED = whole(v, 0)`, at least 0 (`check.py:240`).
- A seed of 0 is taken and the check runs (`probe.txt:377-383`).

**8. The writer's report states the rule for the cause wrongly.**
- See finding 2: the report says the rule reads the sweep's highest point; the code reads `db[0]`.

**9. The plan's "both readings" is not held.**
- `jitter_tolerance.readings` with a single file, or the same file twice, passes the reading (`probe.txt:135-136`), and the gate runs (`probe.txt:499-512`).
- The plan's row M says "the gate holds both readings"; check 1b's line would then say "two readings" of one.
- This falls under the README's "the reading holds the kind … not that it is the right figure" (`README.md:115-116`), but only loosely.

**10. One cause is named wrongly.**
- A model that returns `None` gets "the model raised TypeError" through the child (`probe.txt:207-208`). The model raised nothing; it returned no object. This predates the round.

## Limits: my list against the README

My list (`work\my-limits.md`) was written after I had seen `diff` of the two READMEs, which shows the changed limit lines. That was before I read the README's whole list of limits or the writer's list.

| # | Limit | How it ended |
|---|---|---|
| L1 | 1a/1c measured at the sweep's points only | stated at README:431-432 ("at 18 frequencies, on the paper's loop only") and 398-401 |
| L2 | the cause is chosen from `db[0]` alone | **a finding** (2) |
| L3 | 1b: a setting with no point above its bandwidth judges nothing; `spoke()` is per check | stated at README:402-404 ("not held to give every line it would give") |
| L4 | one reading, or one file twice, accepted | **a finding** (9) |
| L5 | 1b's error ratio from a Gaussian; one seed; the search's edges | stated at README:354-355 and 185 |
| L6 | check 2's trace is the model's own | stated at README:153-155 and 344-345 |
| L7 | 3a: linear detector only | stated at README:384-385 |
| L8 | phase not held to the grid; a constant offset unseen; net change | stated at README:369-373, 390-394, 421-424 ("A phase that stands off the code grid by the same fraction…") |
| L9 | the rest of `targets.json` not read whole | stated at README:413-420 |
| L10 | 3c's `limit_ppm` is printed and not tied to the other figures | stated at README:411-412 ("That a pass line is the right figure") |
| L11 | other widths cast; long double rounded | stated at README:79-83 |
| L12 | array subclasses taken | stated at README:405-406 |
| L13 | a numpy kind in neither string would be cast | stated at README:77-78 (a test holds that numpy has none). A user dtype, `rational`, has kind V and is refused |
| L14 | one line per check is enough | stated at README:402-404 |
| L15 | the files hold kind, not the right figure | stated at README:115-116 |
| L16 | the model applies its jitter itself | stated at README:381-383 |
| L17 | a model that recognises the stimuli | stated at README:346-353 |
| L18 | no timeout | stated at README:389 ("A model that hangs. There is no timeout") |
| L19 | authority values that are bad only together | **a finding** (6) |
| L20 | a trace of one update or less (from `before\` README) | **a finding** (3) |

The two READMEs' limits, compared one by one: every old limit is still present except the trace of one update or less (finding 3). "That the same seed gives the same result", which WM6 found missing, is back at README:427.

## The common points

1. **Figures that are not finite.**
   - A NaN slack in the authority file is refused as `FAIL M`.
   - A NaN or Infinity in a result: the gate stops.
   - A long double of 1e4000 reaches the gate as 1e308 after the cast (`probe.txt:169`): finite, and judged.
   - No PASS was printed on a figure that was not finite.
2. **Where the verdict's values live.** Nothing new is typed into `check.py` that decides a verdict. The new bounds (2^53, under 0.5 for the tolerance, at least 3 points) are definitions of what a value may be.
3. **Lines read whole.**
   - `pass_lines` absent, null, a list or a string, and `pass_lines.M` absent, null, a list or a string: each is told as what it is (8 runs, `probe.txt:317-356`), with the model not run and exit 1.
   - The `AUTH_KEYS` rows were tried at 22 values each (`probe.txt:29-93`). Each takes what its words say.
4. **Kept runs.**
   - pass_loop, fail_latency and fail_step_dither are each the same as their kept runs under the masking (run 2).
   - The three kept runs that changed this round differ from `before\` at line 40 and in the time only.
   - `gates/run --hash` gives M `52e6e6d5…aad5`, the same as `parcels.json`.
   - The registry's diff also changes gate A's hash (another gate's round).
5. **Children.** Every child carries `-I -B`, and no `__pycache__` was left after runs 1 to 4. The AST test does not see a tuple, a starting list whose first item is not `sys.executable`, `os.system`, or a call with `shell=True`. The files it reads hold none of these.
6. **Can the gate's own tests fail?**
   - The suite ran twice: 155 tests, OK, in 228.9 s and 231.6 s, with the same names and results.
   - The harness's `--list` gives "234 breaks, 0 whose text is not found once".
   - I made 21 breaks with `--jobs 1 --quick`: 10 caught, 11 not caught.
   - Breaks from earlier rounds (8 of 8 caught, each by a named test failing on its assertion):
     - WM6-4, WM6-5, WM6-7 and WM6-8, the four the writer says are now caught.
     - GM7 B, true taken for a number: the one the writer says got through, now mended.
     - GM7 C, the kinds S, U and T taken in Model: the three the writer says were caught only by an error.
   - Mine (13; 2 caught):
     - Caught: WM7-4 (the largest change never measured) and WM7-11 (the spread-on runs not read).
     - Not caught: WM7-1, WM7-2, WM7-3, WM7-5 to WM7-10, WM7-12 and WM7-13 (findings 2, 4 and 5).
7. **Errors the gate does not expect.**
   - A missing reading file gives `FAIL M` "there is no file there".
   - `skip_periods` past the run stops with no verdict (finding 6).
   - A model that never answers held the gate past my 30 s limit: stated at README:389.
8. **The text.** See findings 2, 3, 7 and 8. The count "72 runs" in the report to F4 is true (3 levels × 8 seeds × 3 runs).

## The points of my own brief

1. **The causes (A).**
   - I tried 10 gains directly through `peak_and_bandwidth`, plus 4 special cases, and 3 models through the gate's command. A plain not-a-number with no cause goes to `unread()` and gives "could not read".
   - Wrong cause: finding 2.
2. **The gate's files read whole (B).**
   - The rows: each takes what its words say. The relational rules: 6 of them fail correctly.
   - 38 changed copies were run through the gate's command: each gave the right `FAIL M`, the model not run, exit 1. A seed of 0 and the accepted combinations ran.
   - `spoke()` fails a check that gives only report lines. `--only` takes no pass in any case. `--only` listing all seven checks in another order would give "part run, no pass" (from reading `check.py:1285`; not run).
3. **The kinds (C).**
   - I tried 23 kinds, each through `Model.run` and through the child, with the same words from both.
   - Shape refuses `np.matrix`, a 0-d result and an empty one in both paths.
   - −2^53 and +2^53 are taken; ±(2^53+1) are refused.
4. **The report to F4 (D).**
   - I tried 10 models on all 8 seeds (`probe.txt:213-242`).
   - WM6's model: "0.5000 of a step off".
   - Up and back inside an update: "whole steps" (true), and the step line FAILs at 4 steps.
   - A constant offset of 0.3 step: "whole steps" (the stated limit).
   - A grid of 1/128, a slew, and a model that follows its input exactly: each "did not move in the declared steps".
   - Each thing the line said was true of what the model did.
5. **Children, causes, casts (E).** See common points 3 and 5.
6. **Every guard has a test.** See common point 6.
7. **Controls and the registry.** See common point 4.
8. **Limits and text.** See the table above and findings 3, 7 and 8.

### The functions I probed

| Function | Inputs tried |
|---|---|
| `peak_and_bandwidth` / `above_sweep` / `unread` | flat 0 dB; flat −3.02; rising −6→0; rising −6→+2; first −3.5 with the rest 0; first −3.02 then a peak; rises then falls to −2.9; exactly −3.0103 everywhere; falling to −3.0103 at the end; a crossing; a plain NaN; a NaN or Infinity peaking with a `NoCrossing`; a finite float carrying a cause |
| `AUTH_KEYS` row tests (63 rows) | true, false, a string, null, [], [1], {}, NaN, ±Infinity, −1, 0, 0.0, 0.4999, 0.5, 1, 1.0, 2, 3, 2.5, 2^53, 2^53+1 |
| `check_authority` | 29 cases: every rule, and combinations |
| `check_reading` | 6 cases |
| `refusal` / `Model.run` / child | 23 kinds |
| `measured` / `check_3b` | 10 models |
| `spoke` / `check_1b` | two settings with no point above their bandwidth |

### The tests I read case by case

| Test | Its cases | The code's rule | Missing |
|---|---|---|---|
| `test_the_cause_is_taken_from_the_points_of_the_sweep` | 0, −2.9→0, −3.02, −3.5→−40 | `db[0] < −3.0103` | `db[0]` and `db.max()` on opposite sides |
| `test_a_gain_that_never_falls…` | gains 1.0, 0.3, 0.6 | the same | any curve that is not flat |
| `test_each_kind_of_fault_in_authority_json_is_named` | 16 cases | 63 rows and 10 rules | names twice; to/from; settle/run; group/word; `check_1c` and `check_3a` membership; negative numbers; density over 1; seed under 0; both sides of most bounds |
| `test_each_refused_kind_alone_…` (both) | b c m M O S U V T, masked, big | 9 letters, masked, ±2^53 | bigneg (−2^53−1) |
| `test_the_report_to_f4_reads_every_bit_time…` | on the grid; WM6's model; off the grid with the spread off only | every bit time of every run | off the grid with the spread on only (held instead by the test at line 2357) |

## Added point: what the parcel's process can reach

**Route 1 (a module loaded after the parcel has run): not open.**
- `check.py` imports everything at its top (lines 16-28), except `ctypes` in `keep_out()` (line 411). `keep_out()` runs at line 1253, before the first child is made at line 1254. So nothing is imported after any child has run.
- The gate has no `--jobs` and no `multiprocessing`; its options are `--model`, `--setting` and `--only`.
- Under `-I`, the gate's `sys.path` is `/usr/lib/python312.zip`, `/usr/lib/python3.12`, `lib-dynload`, `dist-packages`, and the `__editable__.kqcircuits-4.9.14` finder hook. Neither the tree's top nor `''` is on it (`routes.txt:3-5`), and neither is `model/gate`. The child's path is the same, without the tree.
- I planted `multiprocessing.py`, `pickle.py`, `numpy.py`, `sitecustomize.py` and six other names at the tree's top and in `model/gate`. The gate then ran normally, 3 PASS, part run, with nothing loaded (`routes.txt:15-23`).
- The README does not speak of this, and it need not.

**Route 2: open (finding 1), in its first half.**
- A line put into what a reader sees: **open**, through `/proc/1/fd/1`. The gate's exit code was 1 (`NOT PASSED`), unchanged by the forged line. Not stated; README:132-134 says the opposite.
- A process left behind: **not open**. The model forked a process that lived 90 s holding the inherited pipes. The gate gave its verdict in 10 s (`NOT PASSED`, exit 1), bounded by the 10 s timeouts of `Child.close()`.
- A model that never answers: it holds the gate with no time limit, and no exit code comes. Stated at README:389.

## What I did not check
- The harness's whole run (234 breaks): it is the lead's.
- The fail_no_saturation and fail_step_limit controls; `gates/run --controls`.
- The jitter tolerance of 1b with a real loop.
- Route 2 through `gates/run` as the parent: from reading only, the shell above is the same.

## What I ran and what I only read
- Run 1 (17:17:30 to 17:25:21): the suite twice, `--hash`, `--list`.
- Run 2 (17:26:15 to about 17:40): the probes, and three controls.
- Run 3, first attempt (17:47:35): ran nothing; I had left out `mkdir`.
- Run 3 (17:50:01 to 18:13:09): the route probes and break set 1.
- Run 4 (18:16:15 to 18:52:26): break set 2.
- Everything else was read only: the plan's row, A7, `targets.json`, the READMEs, the claims.

My scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WM7\work\b\wm7\` (`probe.py`, `mybreaks.py`, `routes.py`). The outputs are under `work\a\build\wm7\` and `work\b\build\wm7\` in the same folder.
