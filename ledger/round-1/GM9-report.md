Saved by the lead from GM9's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. GM9 is the writer of gate M's ninth round (model/gate/, branch gate-M4,
final commit 2316f21, standing on the seam at 97a6c3e). A claim, not evidence: nothing in it has been run or
read against the tree by the lead yet. Its last section, "For the lead only", answers the lead's question
about the four planted places of the verifier before it and is cut from any copy a verifier is given. The
report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# GM9 report: gate M, ninth round

## Commits, seam and hash

Branch gate-M4, worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-M4`. Nothing is pushed.

- d09cc22: merge of seam-5 at **97a6c3e**. This is the seam commit every run stood on.
- c4bc466: the main GM9 work (check.py, child.py, README, tests, breaks).
- 6662e19: two of the tests set right after run 1.
- 5898f3a: the registry's `gate_sha256`, taken from `gates/run --hash` in run 2.
- 7f443aa: a break added, "the model's group ended by SIGTERM, not SIGKILL" (WM8-9).
- 2316f21: one test reordered after run 5.

`model/gate` is unchanged since 6662e19. Gate hash M is **8e4b10d40bda822ca1506e11cf5a3611633951be72e4f1ee08bc7239d6aeec91**. The pass_lines hash is e52a24da8cb0505de18c65b7b057b87c18bb0f5ec17cae8a0210861379deed53 and did not change.

## Limits: my list, with WM8's 39 beside it

I wrote this list from the code. The README lines were found by `gm9_lines.py` and the Read tool on the final tree. Each README quote is the text at that line.

| # | Limit | Ends |
|---|---|---|
| 1 | 1a/1c: one tone size, the paper's loop only | stated, README 523–524: "Check 1a measures with a tone of 0.01 UI at 18 frequencies, on the paper's loop only." |
| 2 | Peaking from a parabola, bandwidth from a straight line | stated, README 525–527: "The peaking is read from a parabola through the highest point and its two neighbours, and the bandwidth from a straight line" (new this round) |
| 3 | Bandwidth above 4.5 MHz | stated, README 487–489: "the gate measured no bandwidth, and says so." |
| 4 | Bandwidth under 0.25 MHz | stated, README 489: "So is a model whose gain is 3 dB down at every point of the sweep, in 1a and in 1c" |
| 5 | The cause is read from the highest of the 18 points | stated, README 490–491: "read from the highest of the sweep's 18 points (not from its first), and not between them." |
| 6 | 1b cannot tell a loop from none | stated, README 393: "So 1b cannot tell a loop from none." |
| 7 | Nothing is held below the bandwidth | stated, README 403–404: "Nothing is held below the bandwidth." |
| 8 | Two readings; the hidden markers are inferred | stated, README 261: "Two of the five are markers hidden under other curves, which both readers inferred" |
| 9 | 1b assumes Gaussian jitter only | stated, README 430: "It is computed from the tracking error and a Gaussian." |
| 10 | 1b uses one seed | stated, README 529–530: "Every run of 1b, at every point and every step of its search, uses one seed" (new) |
| 11 | The readings' points are paired by index | stated, README 531–533: "Check 1b pairs the first point of one reading with the first of the other" (new) |
| 12 | Check 2 runs only its offsets | stated, README 534–535: "what a loop does at an offset between them is not seen." (new) |
| 13 | Check 2's trace is the model's own report | stated, README 230–231: "A model built to lie consistently in both is not something this gate can find." |
| 14 | Check 2 misses a wobble shorter than its window | stated, README 420: "shorter than a window of 4096 words" |
| 15 | 3a measures only the linear detector | stated, README 461–462: "Check 3a measures only the linear detector with the gain decimator" |
| 16 | 3a runs one ramp slope | stated, README 536–537: "the closed form is held at that slope only." (new) |
| 17 | 3b runs at 5 Gb/s only | stated, README 432: "The setting at any rate but 5 Gb/s, or with a far end that does not spread while the near end does." |
| 18 | 3b runs two spread shapes; whether the slope limit holds at 5 Gb/s is unknown | stated, README 539–541: "A spread of any other shape is not run, and whether the slope limit, read from a log at 10 Gb/s, is the same at 5 Gb/s is not known" (new) |
| 19 | 3b gives no rate of failure | stated, README 406: "A setting that misses a line once in fifty runs passes here more often than not." |
| 20 | 3b at the paper's jitter is reported only | stated, README 407: "It is run and reported there; no line is held." |
| 21 | 3b has no bounded jitter | stated, README 409–410: "also carries bounded jitter, 0.2 UI by USB's receiver test" |
| 22 | One transition density, no data | stated, README 520: "No bits are given: the model is given a transition density" |
| 23 | 3c's figure is not tied to the budget; between its offsets and at its limit | stated, README 501–502: "a figure of the right kind that is not the budget's is read as given"; and 542–544: "the limit itself, and the offsets between the two, are not tried." (new) |
| 24 | Whether a latency or update rate can be built | stated, README 433: "Whether a latency or an update rate can be built." |
| 25 | A hang | stated, README 466: "There is no timeout: a model that never answers holds the gate forever." |
| 26 | A model that recognises the stimuli | stated, README 422–423: "a model that recognises the gate's stimuli is outside what it can find." |
| 27 | Same seed, same result | stated, README 519: "The gate requires it of a model and does not check it." |
| 28 | The gate killed outright; a process moved out of its group | stated, README 205–209: "The ways left are a signal that cannot be caught (`SIGKILL`; ..." and "A process the model starts and moves out of that group on purpose (a new session, say) is not killed" |
| 29 | A line written into the output above the gate | stated, README 178–179: "As it stands today a model's process can put a line into the output above the gate" |
| 30 | The import test sees only 3c's path | stated, README 194–195: "It sees the modules check 3c's path loads" |
| 31 | The time a taken figure asks for | stated, README 477–478: "would run for days or years" |
| 32 | A figure that makes the model's own arithmetic not finite | stated, README 474–475: "a figure inside them may still make the model's own arithmetic not finite" |
| 33 | The rest of `spec/targets.json` | refused this round, not stated: README 506–508: "a figure of the right kind that 3b cannot use (a rate of 0, say, ...) is a `FAIL` line of `M` naming it, and no model is run" |
| 34 | The setting's faults are told by 3b after 1a to 3a have run | stated, README 110: "for the setting it is a line of 3b, the rest of the gate runs" |
| 35 | The gate run as root | stated, README 426–427: "If the gate is run as root, closing the process does not keep another root process out." |
| 36 | A model at a terminal, or one that knows the output file's name | stated, README 182–185: "a model run by a person at a terminal can write to that terminal ... Neither has been tried; both are believed to work." (new) |
| 37 | The model's printing kept without bound | mended and stated, README 45: "only those 8 lines are kept, each cut at 4096 bytes" |
| 38 | Answer pipe closed, process alive | mended and stated, README 95: "one that closed its answer pipe and did not end" |
| 39 | Halvings | stated, README 125: "a search of at most 64 halvings" (matches the code's `whole(v, 1, 64)`, check.py 348) |
| 40 | Time is not bounded at a stop | stated, README 467: "`Child.close()` waits up to 10 s for the model's process to end" |
| 41 | A fault of the gate's own process | stated, README 206–207: "`SIGSEGV`, `SIGBUS`, `SIGILL` and `SIGFPE` are left to their default" |
| 42 | WM8's 100 s sleeper was not measured again | stated, README 471: "(not measured again in this round with WM8's model)" |
| 43 | Answer heads are bounded | stated, README 96–97: "a head nested too deeply to read or longer than 1 MiB, or a shape of more than 40 million entries" |
| 44 | Error text is cut | stated, README 93–94: "cut to 1000 characters in the model's process and to 400 by the gate" |
| 45 | 3b's skip is held at the longer period | stated, README 138: "held at the period of the spread's lower rate, the longer" |
| 46 | A catch that comes only from an error | stated, README 572–573: "such a test marks and the harness tells as \"turned\") is printed as caught only by an error, and is no success" |
| 47 | Some paths `Child` can take are not tested (see B) | a finding |

## A. Every way out ends the model's group

- **What changed:** the group is now ended in one place, the `finally` of `guarded()`, which calls `end_groups()` (check.py 731) over `STARTED`.
- **Signals:** `catch_signals()` (761) turns every catchable signal that would end the process (`CAUGHT_NAMES` at 749, plus SIGRTMIN to SIGRTMAX) into `Stopped`. The caught signals are blocked around `Popen` (807–815).
- **`Child.close()`** no longer kills the group.
- **Tests** (tests/test_gate_m.py):
  - `test_the_verdict_ends_the_models_group` (3701);
  - `test_each_stop_by_name_ends_the_models_group` (3718), six stops;
  - `test_an_error_of_any_kind_from_inside_the_gate_ends_the_models_group` (3736), six raised kinds;
  - `test_each_signal_the_gate_catches_ends_the_models_group` (3746), six signals.
- **The sleeper** (`SLEEPER_HEAD`, 3547) ignores SIGTERM, SIGHUP and SIGINT, so only SIGKILL ends it.
- **Breaks** (breaks_gate_m.py 769–791): 8, all caught in run 3.

## B. What the model sends

Every case in the brief is now a test through the gate's command: `SENT` (3758) and the closed-pipe case in `test_what_the_model_sends_is_told_as_what_it_is_through_the_gates_command` (3779). `head_fault`, `shape_fault` and `ended()` are new. child.py cuts error text at 1000 characters and reads unreadable text safely.

There are 10 breaks (793–815), all caught in run 4.

| Input | Raised where | Cause printed | Test |
|---|---|---|---|
| Short read: process ended | `take` 880 → `ended` | "the model's process ended before it answered (it exited with code 3)" or "(it was ended by SIG…)" | STOPS "end" (3710); GM8 causes table "end" |
| Short read: pipe closed, process alive | `ended` 855 | "…closed the gate's pipe for answers before it answered, and did not end" | closed-pipe case (3790) |
| Size over 1 MiB | `answer` 888 | NOT_AN_ANSWER "(a head of N bytes)" | `test_a_head_of_exactly_1_mib…` (3996); GM8 "bighead" |
| Nested brackets | `RecursionError` 893 | "(a head nested too deeply to read)" | SENT[0] |
| Bytes that are not UTF-8 or JSON | `ValueError` 896 | "(UnicodeDecodeError)" or the type's name | STOPS "garbage"; GM8 "garbage" |
| `[]`, `{}`, `{"ok":1}`, `ok false` with no cause or two causes, a cause that is not text | `head_fault` 693 | each named | SENT; `test_each_head_and_shape…` (3795) |
| `ok false` without "error" at load | `__init__` 819 | "(a head that child.py does not send at loading)" | **no test** |
| A load error | 822 | "…did not load as a model: …" | STOPS "load" |
| Writing to the model's stdin fails | `simulate` 913 → `ended` | as in the first two rows | **no test** |
| Refused, returned, error | 918–926 | "the gate refused…", `returned()`, "the model raised …" (cut at 400) | STOPS; SENT: ragged list, long message, SystemExit, BadText |
| `ok true` with no shapes dict | 929 | "(no shapes)" | **no test** |
| A bad shape, or a product over 40 million | `shape_fault` 712 | "(a shape that is not one)" or "(a shape of N entries…)" | SENT[1]; `test_a_shape_is_held…` (4022) |
| A missing key, wrong shape or not-finite values after the read | `Model.run` 980–992 | "the model's result has no…", "…entries for…", "…not finite everywhere" | 1487–1489; 1797 |
| `close()`: stdin `OSError`, wait timeout | 954, 958 | swallowed, then kill | not by name |

No row ends "did not expect". The SENT test asserts `assertNotIn("did not expect", err)`.

## C. The reading's own arithmetic

The new rules:
- `check_arithmetic` refuses a K·freq_gain product that is not finite or not above 0 (check.py 507–512).
- `check_targets` (557) reads `TARGET_KEYS` (542) and `RATE_KEYS` (550).
- `check_together` (609) holds 3b's worst-error line finite.
- `follow()` returns NaN figures when nothing is left to read.

Tests: 3807, 3830, 3863, 3895, 3923, 3931. Breaks (818–835): 9, all caught in run 4.

`spec/targets.json`'s zero figures are refused by name rather than stated in the README. The reason is at README 508–509: "a stop with no verdict on a file of the gate's is what this round removes".

The syntax-tree script `gm9_ast.py` read these functions: check_authority, check_arithmetic, check_setting, check_together, check_reading, check_targets and their callees. It found **36 operations**:

| Line | Operation | Figures that could break it, alone or in pairs | What the gate does |
|---|---|---|---|
| 213 ×4 | `refusal`: `2**53`, `int(max/min)` | constants; an integer array | safe. Not on the reading's path (picked up by name) |
| 443, 447 | `word % group` | group must be whole ≥1 (AUTH_KEYS) | cannot be 0 |
| 454 | `// (window·word)` | each ≥1; ≥2 is checked first | safe |
| 482 | `0.5 / ui_s` | ui_s = 0 is never reached: `to_hz·0 < 0.5` gives no refusal; a subnormal gives inf, which is printed, not raised (checked on the desktop) | safe |
| 486 | `/ ui_a_run` | run ≥1 | safe |
| 497 | `slope·1e-6·ui_s / 1e-6` | constant divisor | safe |
| 513 | `/ den`, den = K·freq_gain | **pair**: K, fg (1e-200²; TINY alone; 1e200², BIGF²) | refused by name (new) |
| 524 ×3 | `whole_periods` | guarded by `0 < rate < 0.5` | safe |
| 537, 538 | `/ gbps`, `1/r` | gbps > 0 is checked; `r > 0` is guarded | safe |
| 572 | `1000 / line_rate` | > 0 (RATE_KEYS); a subnormal gives inf | refused at 575 |
| 582 | `1 / cycles` | **pair** khz·ui_s; guarded by `cycles > 0` | refused at 583 |
| 585 | `depth / slope · rate` | **triple**: inf or 0 | refused at 586 ("ramp above 0 and under half a period") |
| 589 | `depth · run` | **pair** | refused at 590 |
| 591, 592 | `/ ui_ps`, `hypot` | **pair** of the jitters: 0 or overflow | refused at 593 |
| 603, 605 | `tolerance_run` | guarded by `f·ui_s > 0` and `isfinite` | safe |
| 623 | `word % group` (3c) | group whole ≥1 | safe |
| 1065–1069 ×6 | `ber_of` | not reached by the reading (runs in 1b) | not in scope |
| 1132 | `int(n·share)` | n ≤ MOST_UI, share < 1 | safe |
| 1454 ×2 | `2**bits / n_interleave` | bits 1–64 and interleave ≥1, both now in TARGET_KEYS | safe |
| 1476, 1481, 1492 | `%` in check_setting | divisors each ≥1 (SETTING_KEYS) | safe |

The products refused in earlier rounds are still held:
- lo·hi (488);
- 2·amp·run (484);
- ppm·1e-6·n2 (493);
- the ramp phase (499);
- skip·longest (464);
- the 3c offsets (619).

## D. The longest period of the spread

`test_the_longest_period_of_the_spread_is_the_period_at_its_lower_rate_worked_by_hand` (3941) holds the period to 166666.67 UI ± 0.01. That is 1/30 kHz = 33.33 µs, divided by 200 ps a UI. It holds the same with the two rates swapped.

`test_a_skip_exactly_as_long_as_check_3bs_runs_is_refused_and_the_next_float_under_it_taken` (3951) holds the rule at the exact product and at the next float on each side.

Both breaks (838, 840) were caught by their tests' own assertions in run 3.

## E. A case for every edge WM8 broke

| Edge | Case | Break, and the test that caught it |
|---|---|---|
| WM8-3: a run of exactly MOST_UI | `test_a_readings_point_whose_run_is_exactly_most_ui…` (3967): runs of most−1, most, most+1 | 844 ✓ |
| WM8-4: `whole_periods` at 0.5 | 3985: 0.5, and the next float each side; 0.25 | 846 ✓ |
| WM8-7: `returned()` cut at 40 | 3991: 39, 40, 41, 4001 characters | 848 ✓ |
| WM8-9: SIGKILL, not SIGTERM | the sleepers ignore SIGTERM (3554) | **new break** (7f443aa), caught by 4 A tests in run 5 ✓ |
| WM8-10: a head of 1 MiB | 3996: 2^20−1, 2^20, 2^20+1 | 850 ✓ |
| WM8-11, WM8-15: shapes | 4022: [most], [most+1], [10·most], [−1], [−5], [True], [1.0], "10", 10, plus whole-count cases | 852, 854, 856 ✓ |
| WM8-17, WM8-8: `two_readings` | `rows_table` 2966–2969: `..` either side, `.`, `""`, `x/a.json`, three names, [a,b,a], [1,b] | 858, 860 ✓ |
| WM8-12, WM8-13: −3.0103 dB | 4034: on the line, and the next float each side; crossings | 862, 864 (caught only by an error in run 5, mended in 2316f21, caught by assertion in run 6), 866 ✓ |

**Eighth-round and GM8b tests set beside the code's rules**

Rules are from check.py 282–369. Lists are written out from `rows_table` (2926–3018).

`rows_table` against the rules:

- **above_0**: `number(v)`, finite > 0, not bool, an int ≤ 2^53.
  - Taken: TINY, 1, BIGF.
  - Refused: 0, 0.0, −TINY, INF, NAN, True, "1", None.
  - **No case:** an int of 2^53+1 (the BIGGEST bound), −INF.
- **count**: `whole(v, 1, 2^53)`.
  - Taken: 1, W. Refused: 0, W+1, 1.0, True. Complete.
- **seed**:
  - Taken: 0, W. Refused: −1, W+1, 0.0, True. Complete.
- **run**: `whole(1, MOST_UI)`.
  - Taken: 1, most. Refused: 0, most+1, 1.0.
  - **No case:** True.
- **settle**:
  - Taken: 0, most. Refused: −1, most+1.
  - **No case:** 0.0, True.
- **bins**:
  - Taken: 1, most. Refused: 0, most+1.
  - **No case:** 1.0, True.
- **name**:
  - Taken: "x". Refused: "", 1, None. Complete.
- **share**: ≥0 and <1.
  - Taken: 0, 0.0, 0.9999999999999999. Refused: −TINY, 1.0, True.
  - **No case:** NAN, a string.
- **density**: >0 and ≤1.
  - Taken: TINY, 1, 1.0. Refused: 0, 1.0000000000000002, True.
  - **No case:** NAN.
- **dpc_steps_per_ui**: ≥2.
  - Taken: 2, W. Refused: 1, W+1.
  - **No case:** 2.0, True.
- **max_steps_per_update**:
  - Taken: None, 1, W. Refused: 0, W+1, 1.0.
  - **No case:** True.
- **config.detector**:
  - Taken: bang-bang. Refused: linear 1, bang-bang + "x", {}.
  - **No case:** a value that is not a dict.
- **config.decimation**:
  - Taken: vote 1, vote W. Refused: vote 0, vote W+1, vote + "x", boxcar.
  - **No case:** group 1.0 or True, gain, a value that is not a dict.
- **detector**:
  - Taken: bang-bang, linear TINY.
  - Refused: linear 0, linear with no gain, kind "x", bang-bang + "x", {}, "bang-bang".
  - **No case:** linear with an extra key, linear INF.
- **decimation**:
  - Taken: boxcar, vote 1, vote W, gain TINY.
  - Refused: vote 0, vote W+1, gain 0, boxcar + "x", "y", {}.
  - **No case:** vote or gain with an extra key, a value that is not a dict.
- **settings**:
  - Taken: [st()], tiny values, BIGF values.
  - Refused: [], name "", freq_gain 0, bandwidth 0, peaking INF, ["x"].
  - **No case:** a name missing or not text, freq_gain INF or True, peaking NAN, bandwidth INF, a bad second member.
- **bit_error_ratio**:
  - Taken: TINY, 0.99…. Refused: 0, 1, 1.0.
  - **No case:** True.
- **readings**: as in the table above.
  - **No case:** a string where a list is due, "x/".
- **offsets**:
  - Taken: [TINY], [−BIGF, BIGF]. Refused: [], [0], [INF], [True].
  - **No case:** NAN, a bad second member.
- **control freq_limit**:
  - Taken: None, TINY, BIGF. Refused: 0, INF.
  - **No case:** −TINY, True.
- **declared_steps_tolerance**:
  - Taken: 0, 0.49999999999999994. Refused: −TINY, 0.5.
  - **No case:** True.
- **points**:
  - Taken: 3, most. Refused: 2, most+1.
  - **No case:** 3.0, True.
- **search_ui_pp**:
  - Taken: [TINY, BIGF], [1, 1.0000000000000002].
  - Refused: [1,1], [0,1], [1], [1,2,3], [1,INF], [2,1].
  - **No case:** [True, 2], a value that is not a list.
- **halvings**:
  - Taken: 1, 64. Refused: 0, 65.
  - **No case:** 1.0, True.
- **check_3a.settings**:
  - Taken: [x], [x,y]. Refused: [], [""], [1].
  - **No case:** [x, ""].
- **check_3b.seeds**:
  - Taken: [0], [W], [0,W]. Refused: [], [−1], [W+1], [1.0].
  - **No case:** True, [0, −1].
- **skip_periods**:
  - Taken: 0, 0.0, BIGF. Refused: −TINY, INF, True.
  - **No case:** NAN, an int past 2^53.

`test_every_rule_between_rows_is_held_at_both_sides` (3164), rule by rule:

1. A setting named twice: one case each side. Complete.
2. `check_1c.setting`: each paper name is taken; "frug=2^-13" is refused. Complete.
3. `check_2.setting`: the same. Complete.
4. `check_3a.settings`: names[:1] taken; plus a foreign name refused.
   - **No case:** all three names.
5. lost ≥ held: equal is taken; nextafter below is refused. Complete.
6. to_hz > from_hz: nextafter above is taken; equal is refused. Complete.
7. settle < run: run−1 taken; run and run+1 refused. Complete.
8. A whole period: `least` taken; `least−1` refused.
   - `least` is computed with the code's own `whole_periods`. That function is now held by the E test at 3985.
9. The config vote divides a word of 8: 1, 2, 4, 8 taken; 3 and 16 refused.
   - **No case:** 5, 6, 7.
10. The linear vote: 8 taken; 3 refused.
    - **No case:** 1, 2, 4; a kind that is not a vote.
11. The window of 2 UI: one case each side. Complete.
12. Window ww and ww+1: one case each side. Complete.
13. A rate not in targets: "9g9" refused.
    - **No case:** `rates` not a dict.
14. Skip: (run−1)/longest taken; ×(1+1e−12) and 10 refused. The exact edge is now held by D.
15. Unknown config keys: 2 refused. Complete.
16. 3c run against its word: word+1 taken; word and 1 refused. Complete.
17. The 3c vote divides 20: 1, 4, 20 taken; 3 and 40 refused.
    - **No case:** 2, 5, 10.
18. The 1b run against MOST_UI: 3.6 taken; 3.4 and TINY refused. The exact edge is now held by E.
19. The setting's update against 3b's runs: upd+1 and None taken; upd and 1 refused. Complete.

GM8b `test_each_figure_the_checks_arithmetic_needs_is_held_at_both_sides` (3460):
- to_hz, the tone, the offsets, the 3a ramp phase, the 3c stimulus and the reading's half rate are each at the exact float edge.
- **search_ui_pp's overflow edge** is not at the next float ([2, BIGF] against [1, BIGF]).
- **The closed form's edge** is not at the next float (TINY against 1e−250).
- **must_hold at −most_3c** is not taken.

The ninth round's own targets test (3830): n_interleave has **no case** at W, W+1 or True; rotator_step has **no case** at TINY or −TINY; random_ui_rms has **no case** at −TINY.

## F. A catch is the test's own assertion

- `refused_by(case, fn, *args, words=None)` no longer catches exceptions.
- Three remaining wrappers mark their failures with `TURNED` ("AN ERROR, TURNED INTO A FAILURE"): `main_with`, the KeyError catch near 1089, and the kinds cast near 2751.
- The harness's `failed_or_turned()` gives the class "turned". It is counted with errors and blocks "every break caught".
- Harness test: `test_a_failure_a_test_made_of_an_error_is_counted_with_the_errors_and_is_no_success`, on `made_up()`.
- Break "GM9 F" (869) was caught in run 3.
- The script `gm9_flist.py` found **85** breaks that touch check_setting or the reading; **71** of them are not GM9's. The list is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\gm9\flist.txt`.

## G. The text

README:
- 204 now says what was measured.
- 182–187 state the terminal and the file again, with what was and was not tried.
- 466–471 give the 10 s and WM8's 100 s.

Break "GM9 G" (872) was caught in run 3. Every cite above is from `gm9_lines.py` on the final tree.

| Place | Figure | Source | Redone |
|---|---|---|---|
| README 204 | 90 s, 80 s, 10 s | WM7-report.md 209: "lived 90 s … The gate gave its verdict in 10 s" | 90 − 10 = 80 |
| README 467 | 10 s | check.py 957 `wait(timeout=10)` | 10 |
| README 469 | 1 s | check.py 961 `join(timeout=1)` | 1 |
| README 469 | 100 s | WM8-report.md 240: "holding the pipe with the model exited: 100 s" | 100 |
| README 470 | a second | check.py 869 `select(…, 1.0)` | 1 |
| README 42, 45 | 8 lines | check.py 795 `SHOWN = 8` | 8 |
| README 45–46 | 4096 bytes | check.py 826 `WIDEST = 4096` | 4096 |
| README 93 | 1000, 400 | child.py LONGEST_TEXT=1000; check.py 690 `[:400]` | 1000, 400 |
| README 97 | 1 MiB | check.py 796 `1 << 20` | 1048576 |
| README 97 | 40 million | `2 * MOST_UI` (MOST_UI = 20000000, check.py 249) | 40000000 |
| README 125 | 64 halvings | check.py 348 `whole(v, 1, 64)` | 64 |
| README 140–141 | rotator bits 1 to 64 | check.py 543 | 1, 64 |
| README 490 | 18 points | authority `transfer.points` = 18 | 18 |
| README 530 | one seed | authority `tolerance.seed` = 7 | one |
| README 534 | 900, 1000, −1000, 3000 | authority `offsets_ppm` [900.0, 1000.0, −1000.0, 3000.0] | same |
| README 536 | 100 ppm/µs | authority `ramp_ppm_per_us` = 100.0 | 100 |
| README 540 | 10 Gb/s | targets `spread.note`: "The log's run was at 10 Gb/s." | 10 |
| README 542 | 500, 5000 | pass_lines `must_hold_ppm` 500.0, `must_lose_ppm` 5000.0 | same |
| README 542–543 | 781.2 ppm; 1/64 UI per 20-UI word | pass_lines `limit_ppm` 781.2; `step_ui` 0.015625, `word_ui` 20 | 0.015625 / 20 = 781.25 ppm; the file writes 781.2 |
| Test 3942–3946 | 166666.67, 151515.15 UI | targets rate_khz [30, 33], 5 Gb/s | 1/30e3/200e−12 = 166666.67; 1/33e3/200e−12 = 151515.15 |

## Runs

All runs were on aibox through the start gate, each from a `git archive` copy. Start and end times are `date` on aibox (CET); release times are `date` on the desktop.

| Run | Booking | Commit | Start (load) | End (load) | Last lines |
|---|---|---|---|---|---|
| 1 | B1294 | c4bc466 | 02:44:43 desktop, load 10.40 10.94 10.82 | 02:52:53, load 10.09 10.62 10.73 | "Ran 191 tests in 463.569s", FAILED (failures=2); `--list` "325 breaks, 0 whose text is not found once" |
| 2 | B1297 | 6662e19 | 10:54:08 CET, load 8.22 9.96 10.49 | 11:21:30 CET, load 8.96 8.69 9.26 | "Ran 191 tests in 458.460s OK" and "Ran 191 tests in 461.597s OK", same names; `--list` 325/0; hash as above; the five kept runs each the same under steady() (pass_loop exit 0, 45 lines; fail_latency exit 1, 45; fail_no_saturation exit 1, 45; fail_step_limit exit 1, 7; fail_step_dither exit 1, 7). Released 03:21:35 desktop |
| 3 | B1307 | 5898f3a | 11:22:28 CET, load 8.63 8.60 9.19 | 11:57:02 CET, load 11.77 12.08 11.81 | "12 of 12 breaks caught, 0 of them only by an error; 2073 s", exit 0 (A, D, F, G). Released 03:57:07 |
| 4 | B1318 | 5898f3a | 11:59:08 CET, load 10.06 11.35 11.57 | 12:49:46 CET, load 9.56 8.03 7.11 | "unbroken: 191 tests pass, 0 skipped (476 s)"; "19 of 19 breaks caught, 0 of them only by an error; 3037 s", exit 0 (B, C). Released 04:49:51 |
| 5 | B1332 | 7f443aa | 12:50:07 CET, load 10.43 8.34 7.24 | 13:10:22 CET, load 12.00 10.83 9.56 | `--list` "326 breaks, 0 whose text is not found once"; "unbroken: 191 tests pass, 0 skipped (446 s)"; "13 of 13 breaks caught, 1 of them only by an error; 1213 s", exit 1 (E). Released 05:10:25 |
| 6 | B1340 | 2316f21 | 13:11:48 CET, load 9.34 10.28 9.47 | 13:27:40 CET, load 25.14 16.93 13.52 | "Ran 191 tests in 461.097s OK"; `--list` "326 breaks, 0 whose text is not found once"; "unbroken: 191 tests pass, 0 skipped (435 s)"; "1 of 1 breaks caught, 0 of them only by an error; 489 s", exit 0. Released 05:27:45 |

All **44 GM9 breaks** are caught by a test's own assertion across runs 3 to 6. The ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GM9.md`.

## Registry entry

`gates/parcels.json`, entry M:
- `gate_sha256` 8e4b10d40bda822ca1506e11cf5a3611633951be72e4f1ee08bc7239d6aeec91 (was 4361fabd…22ff);
- `pass_lines_sha256` e52a24da…deed53, unchanged.

No printed line of the gate changed, so the kept runs and their fields are unchanged; run 2 showed them the same.

## Where the brief did not fit the code

- **Commit message:** c4bc466's message was written with a here-document, against the rule. Later messages were written with the Write tool and passed by `-F`.
- **Number of breaks:** my working note said "47 new breaks". The file holds 43 from c4bc466, plus 1 added in 7f443aa, for 44.
- **`Child.close()`** no longer kills the group. The brief's "close() waits up to 10 s for each stop" holds, but the kill now lives in `guarded()`'s `finally`.
- **`ber_of`, `refusal` and `returned`** appear in the syntax-tree list only because local names (`run`, `bad`) matched. The reading does not reach them.
- **F:** running all 71 older breaks would pass an hour, so it is the lead's run. It would show which of them are now caught only by an error or as "turned". By reading the code, only exceptions from `check_setting` and `main_with` paths change class. I did not give each of the 71 a case.
- **Test twice on the final tree:** the suite ran twice under unittest on 6662e19. Only one test changed after that (2316f21, reordered). On the final tree the suite ran once under unittest and once as the harness's unbroken baseline, both in run 6.

## Unverified

- Three paths in `Child` have no test: the loading head without "error" (819), "no shapes" (929), and a failed write to the model's stdin (913).
- The members marked **No case** in the E table.
- Only 6 of the caught signals are tested. SIGRTMIN to SIGRTMAX, SIGTRAP and the others are caught but not tested.
- WM8's 100 s sleeper was not run again.
- Writing to a terminal and to the output file has not been tried.
- The F run over the 71 older breaks has not been run.
- The Windows paths (`take` without select, no groups) were not run.

## For the lead only

The four places as found in my tree (2316f21), by `gm9_lines.py`:

- `model/gate/check.py` line 538: `return max(1.0 / r if r > 0 else math.inf for r in rates)`. This is the longer period, held by D's test at 166666.67 UI.
- `model/gate/README.md` line 125: "a search of at most 64 halvings". This matches the code's bound, `whole(v, 1, 64)` at check.py 348.
- `model/gate/README.md` lines 426–427: "If the gate is run as root, closing the process does not keep another root process out." is present.
- `tests/test_gate_m.py` line 2984: `"gate_choices.declared_steps_tolerance_steps": ([0, 0.49999999999999994], [-TINY, 0.5]),`. This matches the rule `share(v) and v < 0.5` at both sides.
