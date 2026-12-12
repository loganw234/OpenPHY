Saved by the lead from WM8's last message of 2026-12-11 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WM8 is the verifier of gate M (the model's gate,
model/gate/) after its eighth round and that round's mend, on a copy of the gate's branch the lead had
planted errors in. The key to the plants is key-WM8.md; the score is in lead.md. The report's "&lt;",
"&gt;" and "&amp;" are as the message carried them.

# WM8 report: gate M after round 8

Run A, run B and run C all ended and are read below. Each found the gate files in `tree\` as I received them.

The desktop ran only reading, writing, editing and Python scripts of a second or two. Every run of the gate, its tests or its tools went to aibox in the pinned image, through the start gate, one process at a time, bookings B1228, B1232 and B1241 (all released). All times are the desktop's `date`. Loads are aibox `/proc/loadavg` (1, 5 and 15 minutes).

Gate M ends with several faults the round and the mend say are closed, so I cannot say the mend is at the root. The two I rank first (findings 1 and 2) are each reproduced through the gate's own command, with exit 1 and no verdict line. Finding 1 also leaves a model's process alive.

| Run | Start (load) | End (load) | What it ran |
|---|---|---|---|
| A | 23:27 (5.13 4.31 5.14) | 23:37 (7.54 6.88 6.05) | `--hash`, `--list`, probe 1, three kept runs |
| B | 23:42 (6.78 6.96 6.34) | 00:15 (11.76 10.28 9.48) | suite twice, 16 harness breaks |
| C | 00:16 (11.13 10.38 9.56) | 01:17 (14.21 12.67 11.48) | probe 2, 15 breaks of my own |

Run A and run B's three timings are as the run's own files show them. Run C ran 3649 s, over the hour the brief says is not mine. Only the breaks the tests did not catch cost that, because each of those ran the 299 s suite whole. I did not stop it.

## Findings, most serious first

**1. The model's process group is not killed on "an error the gate did not expect". The README says it is, and the gate does not even name the cause.**
- README 174-176 reads: "the whole group is killed (`SIGKILL`) when the gate ends it, which it does on every way out of a run: the verdict, a stop, an error it did not expect".
- `Child.answer()` (check.py 658-671) catches only `ValueError` from `json.loads`. A head of deeply nested brackets raises `RecursionError`, which no handler in `Child` catches.
- It reaches `guarded()` (check.py 1546-1553), which raises `SystemExit` without calling `Child.close()`. The `killpg` at check.py 726 is never reached.
- Run A, `probe1.txt`, model `load_time_deep_head_with_sleeper` (a forked sleeper, then a 400000-bracket head):
  - Through the gate's command it gave exit 1 and "the gate stopped on an error it did not expect (RecursionError): maximum recursion depth exceeded while decoding a JSON array from a unicode string".
  - The sleeper was still in state `S` right after the gate ended, and one second later.
  - The control `fork_sleeper_ignores_sigterm_then_raise`, through the "model raised" path, shows `gone`.
- The cause is also named falsely: the gate says it erred, when the model wrote a head.
- A second route to the same leak is `head_shape_huge_product`, a shape of `[40000000, 40000000]`. Each side passes the per-dimension bound `0 <= s <= 2*MOST_UI` (check.py 703), the product is not bounded, and `take()` raises `MemoryError`: "the gate stopped on an error it did not expect (MemoryError): " with an empty text. No sleeper was in that model, so I did not show the leak for it.
- No test covers either route. `test_a_process_the_model_leaves_in_its_group_is_gone_when_the_gate_ends` (test_gate_m.py 3351) uses only "the model raised".
- Under `gates/run` a stop with no verdict is read as "the gate reached no verdict" (gates/run 1238), a FAIL of M. The verdict is not moved. The model's own processes are left behind.

**2. `longest_spread_period` takes the shorter period, so the reading takes a skip that stops check 3b with no verdict. This is WM7's finding 6 only half mended.**
- check.py 517-528: the docstring says "the spread's longer period". The line is `return min(1.0 / r ...)`.
- Run A, `probe1.txt`, section 2: it returns 151515.15 UI (33 kHz). The period at the lower rate, 30 kHz, is 166666.67 UI. Check 3b's triangle runs at 30 kHz (`lo_rate`, check.py 1298).
- `check_authority` took `skip_periods` 0.63 with a 3b run of 100000 UI (`[]`, no refusal), and 6.3 periods with a run of 1e6 UI.
- Through the command, `--only 3b` ran the model and then stopped: "the gate stopped on an error it did not expect (ValueError): zero-size array to reduction operation maximum which has no identity", exit 1, no verdict. That is WM7's finding 6 text unchanged. `follow()` at check.py 881 gives an empty `e` when `k0` is past the run.
- The README says (117) "check 3b's skipped periods of the spread short of its runs" are refused. They are not, between the two periods.
- The test does not see it. `test_every_rule_between_rows_is_held_at_both_sides` (test_gate_m.py 3136, 3174-3176) takes the bound from the code's own `longest_spread_period`. Its taken side is `(run3b-1)/longest` and its refused sides `run3b/longest*(1+1e-12)` and 10. A change of `min` to `max` leaves the test unchanged. My break WM8-1 (`>=` to `>`) was NOT CAUGHT (finding 8).

**3. check_arithmetic divides by zero in the reading itself, on figures the rows take.**
- check.py 503: `want = a_ui * W * W / (K * st["freq_gain"])`. The product `K * freq_gain` underflows to 0.
- Run A: `loop_gain_per_word` 5e-324 alone raised `ZeroDivisionError` in `check_authority`. `loop_gain_per_word` 1e-200 together with every `freq_gain` 1e-200, and the same at 1e-170, raised it too. A `freq_gain` of 5e-324 alone does the same.
- Through the command, `--only 3c` gave exit 1: "the gate stopped on an error it did not expect (ZeroDivisionError): float division by zero", with no verdict line.
- This is the mend's own class of fault (a division in a rule written to refuse a division by 0), in the rule itself. The README (119-125) says the reading refuses each such figure "by name".
- The mend's table (GM8b "Point 1") has `got / want, want = a_ui*W*W/(K*fg)` as "refused", and its tests try `K` of BIG with a loop gain, not a product that underflows.

**4. README 115 says "a search of at most 46 halvings". The code holds 64.**
- Code: check.py AUTH_KEYS `whole(v, 1, 64)`. Test: `rows_table` "halvings" ([1, 64], [0, 65]). GM8's table row 98: "1, 64".
- Run A: halvings 46, 47 and 64 are taken, 65 is refused with "at least 1 and at most 64".
- README 115 is the changed paragraph the lead asked to be checked figure by figure.

**5. Causes the gate names falsely or loosely** (E, the mend). All are through the child, run A.
- A head `{}` or `{"ok": false}` is told "the model raised None". The model raised nothing.
- A head `{"ok": false, "error": {"a": 1}}` is told "the model raised {'a': 1}".
- A model that returns a ragged list is told "the model raised ValueError: setting an array element...". The child's `np.asarray` raised, not the model (the same class as WM7's finding 10, `None`).
- A model that closes its answer pipe and lives on is told "ended before it answered (it exited, or it crashed)" after 10.1 s. The group was killed (`gone`).
- Probe 2 (run C): a model that raises an exception whose message is 1.1 million characters, or `SystemExit('y' * 1100000)`, is told "wrote something that is not an answer on the gate's pipe for answers (a head of 1100038 bytes)". The model raised an error. The cause is false, after 11 s.
- A model that raises an exception whose `__str__` raises is told "the model's process ended before it answered (it exited, or it crashed)". Closer to true, since the child died.

**6. Tests that do not see what the writers say they do** (point B; each member is in table 2):
- `declared_steps_tolerance_steps`: the test's refused side is `[-TINY]` only (test_gate_m.py 2945). GM8's table, row 102, says "-TINY, 0.5". The code rule is `share(v) and v < 0.5` (check.py, AUTH_KEYS). A change to `< 1` is NOT CAUGHT (WM8-2).
- `two_readings`: the code excludes "." and ".." (check.py 276). The table (2931) has "." and "" and no "..". Removing the ".." guard is NOT CAUGHT (WM8-17).
- A reading's point whose run is exactly `MOST_UI`: tests take 3.6 kHz and refuse 3.4 kHz and TINY (3208). Neither is the edge. `<=` to `<` NOT CAUGHT (WM8-3).
- `whole_periods` at exactly half a cycle a UI: no test calls it at 0.5 (only at 0.25 and at `BIG*BIG`). `<` to `<=` NOT CAUGHT (WM8-4).
- A head of exactly 1 MiB is refused (WM8-10), a shape of ten times `MOST_UI` taken (WM8-11), and a shape of -5 taken (WM8-15): all NOT CAUGHT. The "head" case in `test_each_cause...` tests 1 MiB + 1 only. `returned()` cutting a kind name at 4000 not 40 (WM8-7) and SIGTERM for SIGKILL (WM8-9) are NOT CAUGHT too. In the CAUSES table a named kind is a short word, and the fork sleeps by `time.sleep`, which SIGTERM also ends.

**7. `refused_by()` makes a break "caught" for an unrelated reason.**
- test_gate_m.py 34-42 turns any `Exception` into `case.fail("... stopped on X: ..., where it must answer in words")`. It does not assert the gate's words, and the harness counts `AssertionError` as "failed" (breaks_gate_m.py 862).
- WM8-16 makes `check_setting` raise `ZeroDivisionError` on every call. It is "CAUGHT" by a failing test (the rule test, and others). No test fails because the divide-by-zero was named. It counts as a catch because 15 `check_setting` calls are wrapped by `refused_by` (all 15 confirmed).
- The reading's rules (`authority_rule`, test_gate_m.py 3121) and the arithmetic rules are not wrapped. An error there is "errored", which the harness would show as `CAUGHT ONLY BY AN ERROR` (none arose in my 31 breaks).

**8. Stale or wrong line and figure cites in the README and the writers' reports.**
- README 176: "WM7 had a process the model started live 90 s past the gate's verdict". WM7's report (line 208): the process "lived 90 s", and the verdict came at 10 s. That is about 80 s past, not 90.
- GM8b's "stated as guarded by the registry's hash (README 466)" for check 3b's spread arithmetic. README 466 is about `pass_lines.M`. The words for `spread` are at 472.
- README 467-472 names only a `KeyError` or a `TypeError`. A right-kind figure of 0 in `spread` or `rates` gives `ZeroDivisionError` in 3b (the mend's table row for 868-883 says "not guarded").
- GM8's cited README numbers (447-448, 125, 430-435, 172...) are 5 to 7 lines under the tree's. GM8b's mend added lines at 119-125. The words are all there (table 4).

**9. Two limits the "before" README stated are no longer in the tree, and they are still true.**
- Before, line 350-351: "If the gate is run as root, closing the process does not keep another root process out." The word "root" occurs in the tree only at line 7.
- Before, lines 130-132: "A model run by a person at a terminal can write to that terminal, and a model that knows the name of a file the output is being saved in can write to that file. Neither has been tried; both are believed to work." The tree replaces this with "What runs above the gate, and where its output goes, is the one command's to state, not this file's". It names one route (WM7's through the output of a process above). It says nothing of a terminal or a file.

**10. Minor.**
- Probe 2: `Child.close()` waits up to 10 s per stop. `sleeper_holds_pipe_model_exits` held the gate 100.4 s (the sleeper held the stdout pipe). That is the stated "no timeout" limit (435). It is also the "hold the gate past its own time limit" route of point 9, with a FAIL at the end.
- My own unwritten-limit items (table 3, items 2, 10, 11, 16, 18, 37): none is stated.

## Limits first (my list, then the README)

The full list of 39 items, each ending "stated at" or "a finding", is `work\my-limits.md`. I wrote it before comparing, with the README's line numbers re-found by Python search at 23:33. The table gives the words found at the cited line.

| # | Limit | Ends |
|---|---|---|
| 1 | 1a/1c one tone size, paper's loop only | stated 485-486: "Check 1a measures with a tone of 0.01 UI at 18 frequencies, on the paper's loop only." |
| 2 | peaking is a parabola, bandwidth a linear interpolation | a finding |
| 3 | bandwidth above 4.5 MHz | stated 451-453: "A bandwidth above the sweep, in 1c ... the gate measured no bandwidth, and says so." |
| 4 | bandwidth under 0.25 MHz | stated 453 and 68: "a model whose gain is 3 dB down at every point of the sweep, in 1a and in 1c" |
| 5 | cause read from the highest of 18 points | stated 454-455: "read from the highest of the sweep's 18 points (not from its first), and not between them" |
| 6 | 1b cannot tell a loop from none | stated 362: "So 1b cannot tell a loop from none." |
| 7 | nothing held below the bandwidth | stated 372-373: "Nothing is held below the bandwidth." |
| 8 | two readings, hidden markers inferred | stated 230: "Two of the five are markers hidden under other curves, which both readers inferred; the gate says so on those lines." |
| 9 | 1b Gaussian only | stated 399-400: "It is computed from the tracking error and a Gaussian." |
| 10 | 1b one seed (7) for every point | a finding (434 "use one seed each" is of checks 2 and 3c) |
| 11 | j-th points of the readings averaged by index | a finding |
| 12 | check 2 four offsets only | the count stated 457-458 ("one offset of check 2 where there are four, say, passes"); the gaps between the four: a finding |
| 13 | check 2's trace is the model's report | stated 199-200: "A model built to lie consistently in both is not something this gate can find." |
| 14 | check 2 wobble under 4096 words | stated 389-390: "shorter than a window of 4096 words" |
| 15 | 3a linear detector only | stated 430-431: "Check 3a measures only the linear detector with the gain decimator" |
| 16 | 3a one ramp slope | a finding (233 gives the slope; no sentence says the others are unseen) |
| 17 | 3b 5 Gb/s only | stated 401: "The setting at any rate but 5 Gb/s, or with a far end that does not spread while the near end does." |
| 18 | 3b two spread shapes; slope limit at 5 Gb/s unknown | a finding (234 only describes the stimulus) |
| 19 | 3b eight seeds, no rate of failure | stated 374-375: "A setting that misses a line once in fifty runs passes here more often than not." |
| 20 | 3b paper's jitter reported only | stated 376: "It is run and reported there; no line is held." |
| 21 | 3b no bounded jitter | stated 377-379: "The receiver under the incoming signal's whole jitter ... also carries bounded jitter, 0.2 UI" |
| 22 | one transition density, no data | stated 482-483: "No bits are given: the model is given a transition density" |
| 23 | 3c figure not tied; behaviour between the two offsets | the figure stated 465-466: "a figure of the right kind that is not the budget's is read as given"; between the offsets told in table row 235; "781.2 itself not exercised": a finding (small) |
| 24 | whether a latency or update rate can be built | stated 402 |
| 25 | a hang | stated 435: "There is no timeout: a model that never answers holds the gate forever." |
| 26 | a model that recognises the stimuli | stated 391-392 |
| 27 | the same seed giving the same result | stated 481 |
| 28 | gate killed by signal; process moved out of its group | stated 177-181 |
| 29 | a line above the gate | stated 161-164 |
| 30 | import test sees 3c's path only | stated 171-172 |
| 31 | time a taken figure asks for | stated 440-442: "would run for days or years" |
| 32 | a figure that makes the model's arithmetic not finite | stated 438-440 |
| 33 | the rest of `spec/targets.json` | stated 467-472 for a missing key or a wrong kind; a 0 figure: a finding (small) |
| 34 | setting's faults told by 3b after 1a to 3a ran | stated 100 |
| 35 | gate run as root | a finding (before 350-351; none in the tree) |
| 36 | model at a terminal or knowing the output file | a finding in part |
| 37 | the model's printing kept without bound | a finding |
| 38 | closed answer pipe, process alive | stated 90 ("a process that ended before it answered"); the words say "exited, or crashed", see finding 5 |
| 39 | a search of at most 64 halvings | a finding (README 115 says 46) |

### Lines the writers' reports cite

The words are found by Python search at the cited line in `tree\model\gate\README.md`. GM8's numbers are of its own commit (36a33bd), 5 to 7 lines under the tree's, so each cite lands on other words at its own number. The words found where the cite points are quoted in the third column.

| Id | Cited line | Words at the cited line in the tree | Where the limit's words are (tree) |
|---|---|---|---|
| M1 | 447-448 | "is to read the setting against the model's code." | 454-455 |
| M2 | 125 | "finite number above 0. Check 3b's runs must also be longer than the" | 130-131 |
| M3 | 430-435 (GM8b: 436-440) | 430: "- A trace of one update or less, with the step limit" (GM8b's 436: "A figure of the gate's files far past any the checks were built for.") | 436-442 |
| M4 | 172 | "modules check 3c's path loads; the other checks' paths are held by the imports at the top" | 178-181 |
| M5 | 171 | "is imported after the gate's first line, with modules of those names planted at both places." | 176-178 |
| M6 | 155-157 | "the same user's): a verdict on a model the lead has not read counts only from a run in the image." | 160-164 |
| M7 | 165-166 | an empty line | 171-172 |
| M8 | 472 | "words, and no verdict. It is guarded by the registry's hash, not by this reading." | 479 |
| M9, L18 | 429 | "`random_jitter_ui_rms` only there and in check 2." | 435 |
| L1 | 479 | "- Keys of the setting the gate does not know." | 485-486 |
| L3, L14 | 450 | "asks for a time-step model; parcel M's verifier reads the code." | 457-458 |
| L4 | 124 | "a phase that is not finite over the check's runs; and a ramp..." | 129-130 |
| L5 | 393, 428 | "whoever runs the gate: it is kept from the checker's memory..." | 399-400, 434 |
| L6 | 383 | "sees that too, as a spread of its edges..." | 389-390 |
| L7 | 424 | "- A trace of one update or less..." | 430-431 |
| L8 | 468 | "`spec/interface.json`'s widths and the readings..." | 474-475 |
| L9 | 460 | "values, as `numpy.asarray` gives them." | 467 |
| L10, L15 | 458 | "four, say, passes). The files' hash, and their reading..." | 465-466 |
| L12 | 452 | "(4.5 MHz) misses 1a's lines..." | 459 |
| L16 | 187 | "```" | 193 |
| L17 | 385 | "7.5 ps is from what the receiver will meet..." | 391-392 |
| L20 | 418-419 | "phase to the grid." | 424-425 |
| L2, L11, L13, L19 | 68-69, 83-84, 78-80, 113 | the words are at the cited lines | same |
| GM8b spread guard | 466 | "the registry's hash; a figure of the right kind that is not the budget's is read as given." | 472 |
| GM8b new rules | 119-125 | 119 "point at which check 1b's run would be longer than `MOST_UI`..."; 125 "Check 3b's runs must also be longer than the" | 119-126 |

Every cited limit is stated in the tree README at the moved line. The exception is the GM8b spread-guard cite, which holds the pass-line sentence (finding 8).

WM7's L1 to L20 and findings 1 to 10 against the tree:
- Findings 1, 3, 5, 7, 9 and 10 are mended or stated, with tests (cause read, the one-update trace at README 424-425, `bigneg` at test 3214-3224, seed at least 0 at README 109, `two_readings`, `returned()`).
- Finding 4 is mended by `rows_table`.
- Finding 6 is mended in part: the vote and the key are, but a skip between the periods (finding 2) and a product that underflows (finding 3) are not.
- Finding 2 (the cause) is mended with the shape test.
- L2, L4 and L19 move from "finding" to stated, L19 with the holes above.
- Every limit of the "before" README is found again at its own grain, except "run as root" and "at a terminal or a file" (finding 9). The one-update trace is back.

## The nine common points and the nine of my brief

**Common point 1: a figure that is not finite.**
- I tried NaN, inf, -inf and zero gain at one point, and "highest at index 0", through `check_1a`/`check_1c` (probe 1, section 3). Each gave a FAIL line naming the figure, and no PASS.
- Through the gate's command: a model returning NaN gives "the model's 'phase_out_ui' is not finite everywhere" (probe 2).
- A negative control cannot be satisfied by NaN here; I found no fault that satisfied one.
- Finding 3 is the exception in the reading, not in the checks.

**Point 2: where the verdict's values live.** I found no number typed into `check.py` that decides a verdict beyond what the README states. Row table checked below. `MOST_UI`, `SMALLEST`, and the 64 halvings are definitions of what a value may be.

**Point 3: lines read whole.** Unchanged from WM7, and the diff touches only `check_lines` and `main`'s call to `check_together`. I did not rerun WM7's eight probes. I read the guard.

**Point 4: kept runs.**
- `gates/run --hash` (run A, `hash.txt`) gives M `14539306c577b339c4ec8ee092644f4b63b8685675ccfeb9799a246f3549d498` and its `pass_lines` hash `e52a24da...deed53`. Both equal the registry's.
- The registry's M entry differs from `before\` in `gate_sha256` only. No control was added or changed.
- Five controls, five stubs, none unrun. The kept runs, controls and stubs are byte-identical to `before\`.
- Run A, `ctl.txt`: `pass_loop` (rc 0, 262 s, load 6.85 5.70 5.49 to 7.54 6.88 6.05), `fail_step_limit` (rc 1, 2 s) and `fail_step_dither` (rc 1, 2 s) are each the same under `steady()` (45 lines and 7 lines).
- `fail_latency` and `fail_no_saturation` I did not run.

**Point 5: children.** Every Python child started in the gate, the tests and the harness is `[sys.executable, "-I", "-B", ...]` (found by my AST search of five files). No `__pycache__` outside `build/` after runs A, B and C (`pycache.txt` empty).

**Point 6: can the tests fail?**
- Run B: `unittest discover -v`, once and again. "Ran 169 tests in 301.938s OK" and "Ran 169 tests in 303.489s OK" (load 6.78 6.96 6.34 at the start). The 169 names are the same both times. A static count of the test methods gives 169, as the writers say.
- Harness breaks: 16 of the round's and the mend's, run in run B. "16 of 16 breaks caught, 0 of them only by an error; 1364 s" (load 8.17 7.72 6.86 to 11.76 10.28 9.48). Those are the writer's "GM8 A, B, C×4, D, E×2, F×2" and "GM8b ×5" (one per item A to F).
- My own breaks: 15, run in run C (point 7 of my brief).

**Point 7: an error the gate does not expect.** Findings 1, 3 and 5. The gate's last line and exit code are its own words in each. The causes are false or loose in the cases of finding 5 and the "did not expect" cases of findings 1 and 3.

**Point 8: is the text true?** Table 4 below. The README's two false figures are "46" (115) and "90 s" (176). Everything else I redid checks.

**Point 9: what the model's process can reach.**
- *A module loaded late:* `check.py` imports everything at its top (lines 16-33) and looks up the `unicode_escape` codec; `ctypes` is imported in `keep_out()` before the first child. The test plants ten names at two places, and asks that no module but `ctypes` is imported after the gate's first line, for check 3c's path only. That is stated (171-172).
- *The stream and a process left behind:* WM7's route 2 is stated (161-164) and not closed (the `/proc/1/fd/1` route is not the gate's). A process that stays in the group is killed on the "model raised" path and not on the error path (finding 1). A process that leaves it is stated (178-181).
- *Later runs:* unchanged by the round.
- *By-name programs:* a Python search (`byname.py`) of `check.py`, `child.py`, `gates/run`, the tests and the harness finds `git` by name, twice, in `tree_files()` (gates/run 196, 198). It runs at gates/run 1515, once, before `run_tests`, any gate or any control, and so before the model's first process. Every other process is `sys.executable`, an absolute path (check.py 637, gates/run 937 and 941, tests, harness 892). `gate_hash` and `pass_lines_hash` use none. Gate M is not open today by name. I did not read the other gates' tests.

**Brief point 1 (the root of the open finding):** not mended at the root. See findings 2 and 3. I called `check_authority` in run A at figures taken singly and together (table 1). I tried the smallest double, products of two taken figures that underflow, the largest taken figure, and quotients that overflow.

**Brief point 2 (rows and bounds):** Table 2. The two sets (`rows` and `table`) are compared by the dotted path as a dict key, so two rows cannot share an entry. `AUTH_KEYS` has 65 rows, all paths unique. I did not run the largest case through the command. By reasoning from the code, `points` = `MOST_UI` and `ui_a_run` = `MOST_UI` is taken (run A) and the gate would then run days (stated, 440-442).

**Brief point 3 (bad only together):** I probed 39 combinations of my own through `check_authority` (table 1). Refused with the right words: a window and a word (2^53) beyond the counted part; `ui_ps` at 1e-300, 5e-324 and 1e300; `ramp` 1e-308; `to_hz` past half the bit rate; a window of 1 UI. Taken that the checks cannot judge: `skip_periods` 0.63 (finding 2), `K` times `freq_gain` underflowing (finding 3). Taken and costly but stated: `points` = run = 2e7, `histogram_bins` = 2e7, `halvings` 64. An unknown key in `paper_loop.config` is refused at the top level of that block (WM7's `update_ui: "x"` through the command); I did not try a nested key. I did not run the gate on any of these except five through the command (probe 1, section 4).

**Brief point 4 (the cause from the highest point):** probe 1, section 3, through `check_1a`/`check_1c` with a faked `gain_at`.
- Flat -3.0103 gives "above" (the gain "does not fall 3 dB", peaking -3.01). A hair above gives "above". A hair under (-1e-9) gives "under".
- A highest point exactly -3.0103 at index 9, rest -10: a measured bandwidth (1.155 MHz) and no cause, correct.
- Two equal highest points: bandwidth measured, no cause.
- Highest last and above: "above". Highest last and under, -20 to -4: "under".
- All 0 dB: "above". The "-3 dB at index 0, flat -2" case: "above".
- NaN, -inf (zero gain) and inf at one point: "could not read the peaking/bandwidth (not a finite number)", no cause. A rise from -6 to +1 then a fall through -3.01: a bandwidth 1.846 MHz, no cause.
- 1a's three lines and 1c's one gave the same cause in each case. The words are true in every case I tried. WM8-13 (the `<` to `<=` at exactly -3.0103) is a break I did not run.

**Brief point 5 (causes, the head):** probe 1 (run A, section 5) and probe 2 (run C).
- Head of exactly 1 MiB: taken. One byte over: refused (the test and my probes). A head that is a list, a number, `null`, a string or `true`: "a head that is not an object". `{}` and `{"ok": false}`: "the model raised None" (finding 5). A head `{"ok": true, "refused": 5}`: "the gate refused the model's result: 5". A shape that is a float, negative, bool, scalar or a string: "a shape that is not one". A shape with a product past memory: `MemoryError` (finding 1).
- Bytes after the answer: the next head read 626678104 bytes ("not an answer"), true.
- A length that lies, short, then exit: "ended before it answered". An answer split in two writes: I did not try one.
- A child that closes the pipe and lives: 10.1 s, and the group is killed. A deeply nested head: finding 1.

**Brief point 6 (the group):**
- A model that forks a sleeper that ignores SIGTERM and SIGHUP, then raises: through the child and through the command, `gone` right after the gate ended.
- A forked sleeper in a new session (`setsid`): alive after the gate ended and a second later, in the child and the command, for 20.2 s. This is stated.
- A fork, then a garbled head at load time: `gone`. A fork, then a nested head at load time: `S` (finding 1). A sleeper holding the pipe with the model exited: 100 s, `gone`.
- I did not test "the gate ended by an exception between the child's start and the group being recorded" (the `Popen` is the single call). I did not test the gate killed by a signal; it is stated.
- `/proc` was read in the container by the PIDs my script recorded; the clean-up signalled only those.

**Brief point 7 (catches only by error; the harness):**
- `--list`: "282 breaks, 0 whose text is not found once" (run A, `list.txt`).
- 16 of 16 of the writers' breaks, caught by assertion (run B).
- My own 15 (run C, a copy whose harness list I extended; the harness there lists 299 names). They are in three kinds:

| Where | Break | Result |
|---|---|---|
| rules between rows | WM8-1 skip equal to run taken | NOT CAUGHT |
| | WM8-2 tolerance 0.5 or more taken | NOT CAUGHT |
| | WM8-3 reading's run exactly `MOST_UI` refused | NOT CAUGHT |
| mend | WM8-4 `whole_periods` at exactly half a cycle | NOT CAUGHT |
| | WM8-5 least tone 1e-300 | CAUGHT (failed) |
| | WM8-6 tone's sum not doubled | CAUGHT (failed) |
| `two_readings`, `returned()` | WM8-7 `returned()` cut at 4000 | NOT CAUGHT |
| | WM8-17 ".." taken | NOT CAUGHT |
| child's group code | WM8-9 SIGTERM for SIGKILL | NOT CAUGHT |
| | WM8-18 no session of its own | CAUGHT (failed) |
| elsewhere | WM8-10 head of exactly 1 MiB refused | NOT CAUGHT |
| | WM8-11 a shape of ten times `MOST_UI` | NOT CAUGHT |
| | WM8-14 a list row held by one good entry | CAUGHT (failed) |
| | WM8-15 a shape negative or true | NOT CAUGHT |
| | WM8-16 an unrelated `ZeroDivisionError` in `check_setting` | CAUGHT (failed), see finding 7 |

- Count: caught by assertion 5, caught only by an error 0, not caught 10 ("5 of 15 breaks caught, 0 of them only by an error; 3649 s", run C).
- I made 17 of my own and ran 15. WM8-8 (`two_readings` takes more than two names) and WM8-12/13 I did not run.
- The harness's classification: `CAUGHT` needs a test that passed unbroken to fail by `AssertionError` (breaks_gate_m.py 862, 909-912). `CAUGHT ONLY BY AN ERROR` needs the same by an error. `--quick` runs the fast tests, then the slow tests only if no fast test failed by assertion.

**Brief point 8 (tests, controls, registry):** point 4 and point 6 of the common brief above.

**Brief point 9 (limits and text):** the limits table, the cited-lines table, and table 4.

## Table 1: functions probed, with inputs (run A, `probe1.txt`; run C, `probe2_stdout.txt`)

| Function | Inputs tried | What I found |
|---|---|---|
| `check_authority` | 39 changes in section 1 (figures singly and together, listed below) | refusals as stated, except findings 2 and 3 |
| (`check_authority` figures) | `K` 1e-200, 1e-170, 5e-324; `freq_gain` 1e-200, 5e-324; `skip_periods` 0.63 with run 1e5 and 6.3 with run 1e6; `halvings` 46, 47, 64, 65; `ui_ps` 1e-300, 5e-324, 1e300, 1e-5; offsets [5e-324]; `phase_gain` 5e-324, 1e308; `random_jitter` 5e-324; `word_ui` 2^53, 2e7; `points` and run `MOST_UI`; bins `MOST_UI`; share 1-2^-53; run 1 and 21; vote 8; `to_hz` nextafter(`from_hz`); search [1e-160, 1e-160+], [1e-200, 1e-100]; tone 1e300; ramp 1e-250, 1e-300, 1e-308; loop gain 1e300 | |
| `whole_periods` | (100,0,0.25,1)=25; rate 0.5 gives 0; nextafter(0.5, 0) gives 49; settle = n gives 0; settle > n gives -25; rate 0, -0.25, TINY, 1e-300 give 0; n=1 gives 0; (1e7,0,1e-7,1)=1 | negative count for settle past n (the reading refuses that first) |
| `longest_spread_period` | the targets; rates swapped [33, 30] | 151515.15 both ways: the shorter period (finding 2) |
| `follow` | k0 past the run | `ValueError` (finding 2) |
| `tolerance_run` | 1e3, 0, 2.5e9 Hz | 7e7, inf, 240000 |
| `steps_moved` | size = update, update + 1 | 0.0, 256.0 |
| `counted_from` | n=1, n=2e7 | 0, 1e7 |
| `number`, `whole` | 2^53, 2^53+1, -0.0, 1e-320, True | True, False, False, True, False |
| `two_readings` | "a\\b.json", "a.json " , "ß"/"SS" | True, True, False (casefold) |
| `returned` | "NoneType", "X"*100, "a\nb" | cut at 40, escaped |
| `steady_error`, `mean_vote`, `ber_of` | 0.5 and 0.0157; sigma 1e-320 at 0, 1, -1; sigma 1e-320 and 1e300 | finite |
| `peak_and_bandwidth` | 13 shapes (point 4 above) | true cause in each |
| `Child` through the child and the command | 34 heads and models (listed in `probe1.txt`) | findings 1, 5 |
| the gate's command | 12 models of my own (probe 2) | findings 5, 10 |

## Table 2: tests read, each list of cases beside the code's rule

| Test | Cases it has | The code's rule | What has no case |
|---|---|---|---|
| `test_every_row_of_the_authority_is_held_at_both_sides_of_each_bound` | 65 rows; each row with taken and refused values (`rows_table` 2889-2980) | `AUTH_KEYS` 65 rows, `held_to` | `declared_steps_tolerance_steps`: 0.5, 1.0, True (finding 6). `two_readings`: "..". `bit_error_ratio`: NaN, True. `settings`: NaN peaking, negative freq_gain, missing key, non-string name. `skip_periods`: NaN. `max_steps_per_update`: True, "x". `offsets_ppm`: NaN |
| `test_every_rule_between_rows_is_held_at_both_sides` | 15 rules in the table, plus 2 with `pass_lines`, 1 with a reading, 1 with the setting: 19 groups; GM8's table lists 18 rows | `check_authority`, `check_together`, `check_reading`, `check_setting(run=)` | skip: the equality `skip*longest == run`, and the bound itself comes from the code (finding 2); reading: the edge (3.5 kHz) not 3.4/3.6; `rate`: one refused value |
| `test_the_refused_kinds_of_a_result_at_both_sides_of_2_to_the_53` | i53, i53neg taken; big, bigneg refused | `child.py` 27 and `check.py` 200-212 | complete |
| `test_wm7s_files_bad_only_together_are_each_a_fail_line_of_m_and_run_no_model` | 8 files through `main` | the reading | the skip between the periods |
| `test_one_reading_or_the_same_reading_twice_is_refused` | one, twice, same upper-cased | `two_readings` | ".."; "." |
| `test_each_cause_the_gate_gives_is_what_the_model_did` | 2 through `Model` (None, list); 10 through the child (none, list, nokey, raise, sysexit, end, garbage, bighead, notobject, printed) | `returned()`, `Child.answer/simulate` | exactly 1 MiB; a head `{}`; ragged list; a nested head; a shape product; a `None` of shapes |
| `test_each_figure_the_checks_arithmetic_needs_is_held_at_both_sides` | each rule of `check_arithmetic`, `check_together` and `check_reading`, edges by `nextafter` | check.py 469-508, 541-557, 560-576 | `K*freq_gain` underflow (finding 3); the edge of a reading's run |
| `test_the_least_values_that_stopped_the_gate_...` | 4 least values through `main` | the same | the greatest side (stated) |
| `test_the_cause_is_read_from_the_highest_point_...` and the command's high-pass test | 3 shapes, 4 FAIL lines through the command | `peak_and_bandwidth` | exactly -3.0103 (WM8-13 not run) |
| `test_a_process_the_model_leaves_in_its_group_is_gone_when_the_gate_ends` | a forking model that raises, 50 `/proc` reads | `close()` / `killpg` | every other way out (the error path of finding 1) |
| `test_nothing_is_imported_after_the_gates_head_but_ctypes_...` | check 3c, 10 planted names at 2 places | the imports at the top | the other checks' paths (stated) |
| `refused_by()` / `guarded()` uses | 15 `check_setting` calls, `check_1b`, `check_1c`, `Model.run`, E test | turn an error into `self.fail` | the words are not asserted (finding 7) |

## Table 3: the figures of point 8 (the changed README paragraphs and the writers' reports)

| Where | Figure as written | Source | Value I redid |
|---|---|---|---|
| README 68 | "0.25 MHz" | `authority.json` `transfer.from_hz` | 250000 Hz, true |
| README 71, 452 | "4.5 MHz" | `transfer.to_hz` | 4500000 Hz, true |
| README 69 | "-3.01 dB" | check.py 793 -3.0103 | 20 log10(1/sqrt 2) = -3.0103, true |
| README 114 | "20 million bit times" | check.py `MOST_UI` | 20000000, true |
| README 115 | "at most 46 halvings" | check.py AUTH_KEYS `whole(v, 1, 64)`, run A | 64, FALSE |
| README 122 | "1e-290 UI" | check.py `SMALLEST` | 1e-290, true |
| README 117 | "check 2's window of two bit times at least" | check.py `window_words * word < 2` | true |
| README 149 | "`PR_SET_DUMPABLE` 0" | check.py `libc.prctl(4, 0, 0, 0, 0)` | 4 is PR_SET_DUMPABLE, true |
| README 169 | "ten such names" | WM7 report 203: four named plus "six other names" | 10, true |
| README 174 | "`SIGKILL`" | check.py 726 `os.killpg(..., 9)` | 9, true |
| README 176 | "90 s past the gate's verdict" | WM7 report 208: lived 90 s, verdict in 10 s | about 80 s, FALSE |
| README 389 | "4096 words" | `authority.json` `check_2.window_words` | 4096, true |
| README 441 | "20 million points", "20 million bit times" | `MOST_UI` | true |
| README 454 | "18 points" | `transfer.points` | 18, true |
| README 234 | "0.0121", "0.0157", "0.0375 UI" | 2.42 ps / 200 ps; hypot(0.0121, 0.01); 7.5 ps / 200 ps | 0.0121, 0.015697, 0.0375, true |
| check.py comment (MOST_UI) | "13 times its longest today (1.5 million UI)" | `check_2.ui_a_run` 1500000 | 13.33, true; "160 MB" is 160 MB, true |
| GM8 | "65 rows" | `AUTH_KEYS` | 65, true |
| GM8 | "eighteen rules between rows" | GM8's table rows 121-138 | 18 rows in the table, true (the test has 19 groups) |
| GM8b | "169 tests", "282 breaks", "13 new breaks" | static count; `--list`; `GM8b` names | 169, 282, 13; run B 169 twice |
| GM8b | "1048577 bytes" | 2^20 + 1 | true |
| GM8b | check.py lines 469-508, 514, 767, 775, 868-883, 1087-1088, 1146-1158, 1399; tests 3009, 3422, 3496; breaks 734-762 | read at each | all true |
| GM8b | README 466 for the spread | README | FALSE (472) |
| GM8b | "8 refused + 4 failed + 11 part run = 23" | its table | 23, true |
| GM8 | "269 breaks", "167 tests", "7 tests failing by assertion" | | 282 and 169 after the mend; 15 `refused_by` calls confirmed |
| GM8 | line cites of README and `check.py` at 36a33bd | | 5 to 7 under the tree's (finding 8) |
| Probe 1, A | pass_loop "45 lines", the same under `steady()` | `ctl.txt` | 45 and 45, 262 s |

## What I did not check

- The 266 harness breaks I did not run (the whole 282 is the lead's), and WM8-8, 12, 13 of mine.
- The greatest side of the figures, and the tiny values of `paper_loop.*`, `jitter_tolerance.*`, `gate_choices.tolerance.*` through the command (each runs all of 1b).
- `fail_latency` and `fail_no_saturation` against their kept runs. `gates/run --controls` and a run of the registry as a whole.
- The answer in two writes. A nested key in `paper_loop.config`. The other gates' tests for by-name programs.
- Anything on the desktop: no test, gate or tool ran there. `/proc` was read in the container only, by recorded PIDs.

## What I ran and what I only read

- **Ran (aibox, pinned image):** `gates/run --hash`, `--list`, probe 1 (sections 1 to 5 and the three kept runs, run A), the suite twice and 16 harness breaks (run B), probe 2 and 15 of my own breaks (run C).
- **Only read:** all of `check.py` except the check bodies for 1b and 3a, `child.py`, the README and its diff, the tests named, the harness and `gates/run`'s `tree_files`/`gate_hash`, the registry, the writers' reports, the WM7 report.

Files: `work\my-limits.md`; `work\probe1.py`, `work\a\wm8\probe2.py`; run outputs under `work\b\build\wm8\` (runs A and B) and `work\a\build\wm8\` (run C).
