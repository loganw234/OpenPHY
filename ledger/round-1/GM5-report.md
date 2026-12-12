Saved by the lead from GM5's message of 2026-12-10 (saved at 08:11 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. GM5 is gate M's writer in its fifth round
(brief-GM5.md, on gate-M4); this is its report at the stop before the quiet window, with work left.

# GM5 report: gate M, fifth round

**Commit:** `58992d6` on `gate-M4`, on top of 2f49414. The worktree is clean. Gate hash from `python -I -B gates/run --hash`: **M d584157d94db148ad0291dbfb2be14d4c569e962bb7319ccb65ba42cc93e2687**. Pass lines: e52a24da…deed53 (unchanged).

**State:** every aibox run of mine ended by 08:09:54. Booking B1030 was released at 08:09:58. Nothing of mine is running. The ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GM5.md`.

## The plants: none is in my tree
- **Finding 1:** README line 236 reads "one rotator step and the dither: 0.01562 + 0.02 = 0.0356 UI".
- **Finding 2, first line:** check.py line 70 reads `np.errstate(divide="warn", over="warn", invalid="warn", under="ignore")`.
- **Finding 3b:** test_gate_m.py line 1172 has `half[:5]`.
  - On my tree, WM4's break "the last span of a trace not read" is caught by assertion in the new `test_steps_moved_reads_the_first_and_the_last_update_of_a_trace`.
  - The five-sample test **errors** on that break rather than failing an assertion. Its 5-sample trace leaves no span, so `max` is taken on an empty array. The brief's claim that it fails by assertion holds only for the new test.
- **Finding 4:** this is how the planting shows. My hash is the one above.
- **The removed limit:** README line 298, "- A warning's cause.", is present.

## My list of limits, and where each ended
I wrote the list before opening that section. Each item is either already stated (with its README line) or I added a sentence.

| Limit | Where it ended |
|---|---|
| A model built to deceive | Stated, line 281 |
| The code itself (the gate reads the phase) | Stated, line 296 |
| How often the code changes | Stated, line 293 |
| A phase never on the code grid | Added, line 304 |
| An honest phase moving between updates fails (slewing, uneven steps within the 0.03 UI allotment); the rotator cell's gate decides the real steps | Added, line 309 |
| A trace of one update or less | Added, line 314 |
| The model believed to implement the setting at 3b | Added, line 316 |
| 3a is linear-only | Added, line 319 |
| Second half only; one seed in checks 2 and 3c | Added, line 321 |
| A model that hangs | Added, line 324 |
| Same seed, same result | Added, line 325 |
| Transition density fixed; no long runs | Added, line 326 |
| 1a small-signal, 18 points, paper configuration only | Added, line 329 |
| A warning's cause | Stated, line 298 |
| Trouble with no warning that leaves the judged figures finite | Added, lines 300–303 |
| Underflow not heard | Added, lines 54 and 302 |
| Rate of failure | Stated, line 264 |
| Bounded jitter absent from the stimulus | Stated, line 267 |
| Other rates | Stated, line 291 |
| Error ratio by counting | Stated, line 289 |
| Tolerance below the bandwidth | Stated, line 255 |

## A. Numbers the gate could not read: done
- **New function `unread()`.** It tests each judged figure with `np.isfinite`. If one is not finite, it prints a FAIL naming that figure, and the line gives no PASS. It is applied in:
  - 1a and 1c: the peaking and the bandwidth;
  - 1b: the tolerance;
  - 2: the slope, the worst error, the trace's mean and largest value, the gap, and the mean error;
  - 3a: the settled error;
  - 3c: the worst error.
- **3b** fails a run whose figures are not finite, through `readable` in every flag, plus one FAIL line counting such runs at all three levels.
- **The step sums** now use `np.maximum`. Python's `max(0.0, nan)` returned 0.0, so a NaN sum could have passed.

**What a NaN or infinity did to each comparison, before and after:**

| Check | Before | After |
|---|---|---|
| 1a | FAIL, without naming the figure | FAIL by name |
| 1b | FAIL, or "edge" | FAIL by name; below the bandwidth it is now a FAIL where it was a report |
| 1c | **PASS** on a NaN bandwidth (the `or isnan`), and on an infinite peaking or bandwidth | FAIL by name; a bandwidth with no crossing is no longer a miss |
| 2 | FAIL in practice (a NaN slope fails every branch) | FAIL by name |
| 3a | FAIL | FAIL by name |
| 3b lines | NaN made FAIL. **The control could PASS** when the spread-on worst error was infinite | FAIL |
| 3c | **"must lose" could PASS** on an infinite worst error | FAIL by name |
| Step line | **A NaN sum was dropped** | It reaches the line and fails |

**Tests added:**
- divide, overflow and invalid each heard as a FAIL in `heard_in`;
- an overflow inside a complex dot product (the input × 1e307), with no PASS anywhere in 1a and 1c;
- a model of zeros never gets PASS 1c;
- each check's figure not finite: 1a, 1b and 1c, 2, 3a and 3c, and 3b.

The README now says what is heard (divide, overflow, invalid; not underflow) and what the finite test catches instead (lines 52–68).

## B. Test boundaries: done
- **B1:** `test_lock_is_lost_only_past_the_authoritys_lost_line` puts the lost line at 1.001 and 0.999 of the measured worst error.
- **B2:** a move placed in the first update and one in the last, each held by assertion. The five-sample test is kept.
- **B3:** the slack is tried at +0.99e-6 (PASS) and +1.01e-6 (FAIL).
- **B4:** WM4's six breaks are added with this tree's texts. All six were run, and each was caught by a test that **failed**:
  - overflow → the divide/overflow/invalid test;
  - the last and first spans → the first/last-update test;
  - 3b counted over a word → 13 or more `test_3b_*`;
  - 1c's bandwidth miss → `test_1c_passes_only_…`;
  - 2's lost line → the new lost-line test.
- The harness now holds 160 breaks, each found once (`--list`). 18 are new for this round, and two old 1c breaks were rewritten.

## C. The setting: done
`SETTING_KEYS` in check.py lists ten keys, each with its kind:

| Key | Must be |
|---|---|
| `word_ui` | a whole number, at least 1 |
| `update_ui` | null, or a whole number |
| `latency_words` | a whole number, at least 0 |
| `dpc_steps_per_ui`, `phase_gain`, `freq_gain` | finite numbers above 0 |
| `freq_limit_steps_per_word` | null, or a number above 0 |
| `max_steps_per_update` | a whole number, at least 1 (null is refused; a bool is refused) |
| `detector` | an object with a `kind` |
| `decimation` | boxcar, a vote with a whole `group_ui`, or a gain with a number |

- A key that is missing or of the wrong kind gives a FAIL line in 3b naming it, and 3b runs nothing.
- One test covers each key, both missing and of a wrong kind. The old "null means no limit" test is replaced.
- The README has a new section, "The setting's keys", at line 215.
- By reading only, parcel M's setting at f6b8156 has all ten keys of the right kind. It has not been run against this round's gate.

## D. The README: done
- **D1:** my round-4 report was the true one. The README (line 199) now gives the run: `--only 3b,3c`, 14 passed, sums 2.000000 and 1.000000. The run is recorded in GM4.md at 06:57.
- **D2:** line 42 now says 8 lines (`Child.SHOWN`), then a count.
- **D3:** the limits are as in the table above.
- **Your addition on the bounded-jitter key:** line 269 no longer names `rates.5g0.incoming`.
  - The gate's code reads no bounded jitter at all. 3b's levels come from `read.usb_rx_random_jitter_ps_rms` and `rates.5g0.receiver.random_ui_rms`, plus `rates[gate_choices.check_3b.rate]` for the receiver figures (check.py around lines 688 and 702).
  - The README now points USB's stimulus at `rates.5g0.by_protocol.USB.incoming`, "from the budget's fourth round on".
  - That README line was the only place in `model/gate/` naming `rates.*.incoming`. check.py, authority.json, the stubs and the controls do not.

## E. Runs (all on aibox, in the image, one process at a time)
1. **Tests, 07:47–07:50:** `Ran 120 tests in 165.532s`, `FAILED (failures=1)`. My 3b test expected 24 runs; two seeds give 18. I fixed the test.
2. **Tests, 07:50–07:53:** `Ran 120 tests in 171.916s`, `OK`.
   - After this run's upload, only README prose and the authority's `step_limit_note` changed. No test reads the changed parts.
3. **WM4's six breaks, 07:53–07:59:** `breaks_gate_m.py --jobs 1 --quick --only …` gave "unbroken: 120 tests pass" and `6 of 6 breaks caught; 368 s`, exit 0.
4. **Controls on 58992d6's tree, 07:59–08:09:** all five run by their registry commands against the kept runs, masking only " in N s" at a line's end. Each kept file is unchanged, so no kept file was remade.

   | Control | Lines | Differing | Exit |
   |---|---|---|---|
   | fail_step_limit | 7 | 0 | 1 |
   | fail_step_dither | 7 | 0 | 1 |
   | pass_loop (`GATE M: PASSED`) | 45 | 0 | 0 |
   | fail_latency | 45 | 0 | 1 |
   | fail_no_saturation | 45 | 0 | 1 |

Outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\`: gm5_t1.txt, gm5_t2.txt, gm5_breaks_wm4.txt, gm5_controls_a.txt, gm5_controls_b.txt.

## Left for after the quiet window
- Run the 18 GM5 breaks, about 6 minutes with `--quick --jobs 1`.
- One more full test run on the final tree, for completeness.
- Run parcel M's model against this round's gate, which now requires the ten keys.
- The whole break run remains yours.

## Unverified
- The 18 GM5 breaks are believed caught, not run.
- That parcel M's setting is accepted is from reading only.
