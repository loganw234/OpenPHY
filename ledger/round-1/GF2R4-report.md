Saved by the lead from the gate F2 writer's last message of 2026-12-11 (arrived 01:22 by the transcript, saved at
the time the ledger's entry for it gives), word for word. GF2R4 is gate F2's fourth revision round
(cells/sampler/gate/, branch gate-F2 of the worktree gate-F2, on top of 311e399), answering verifier WF2c's
findings under brief-GF2R4.md and the lead's ruling on control 5a. These are the writer's claims; what the lead
measured of them, and what a verifier found, is in lead.md. The report's "&lt;", "&gt;" and "&amp;" are as the
message carried them. Its last section, "For the lead only", is cut from any copy a verifier is given.

# GF2R4 report: gate F2, fourth revision round

Work is on branch `gate-F2` in `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F2`, from base 311e399. There are three commits:
- 50a31ac: the code, tests, README and authority.json.
- 87a94c2: the kept runs and the README's figures from them. No code or test changed.
- d2092f9: the README sentence naming run B. README only.

The last commit is d2092f9. Nothing is merged and nothing is pushed. Only `cells/sampler/gate/` changed. The full copy of this report is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R4\report.md`. Ledger entries are appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF2.md`, the last one for run B. Booking B1247 is released.

Line numbers below are those of the last commit. R is README.md, C is check.py, T is tests/test_gate_f2.py, B is tests/break_gate.py, A is authority.json.

## Limits first

### My own list: what F2 cannot show

Each item is either "stated" at a README line with its words quoted, or "added" with the sentence I added. There is no third answer.

| # | What F2 cannot show | Where |
|---|---|---|
| 1 | Corners other than the slow one | stated, R 321: "Corners: only the profile's slow corner (ss, 1.08 V, 125 C) is run" |
| 2 | Other temperatures and supplies; 125 C is not shown to be the worst | stated, R 321-323: "other supplies and other temperatures are not" |
| 3 | Any kit but SG13G2; the default profile is absent | stated, R 325: "the allow-list admits only the four `sg13_*` transistor models"; R 29: "does not exist until parcel A delivers it" |
| 4 | The kit's models are trusted | stated, R 329: "the gate trusts the kit's transistor and mismatch models" |
| 5 | Ideal supply | stated, R 335: "The sampler's supply: ideal." |
| 6 | Ideal clock and inputs | stated, R 336: "the clock has no jitter" |
| 7 | Schematic only; a reference load | stated, R 340: "Layout: schematic only, no extracted parasitics" |
| 8 | The tone between the receiver's pins and the sampler | stated, R 342: "The gate applies the tone at the sampler's own pins at its full 150 mVpp" |
| 9 | Tone phases between those run | stated, R 345: "gaps of up to 25.2 deg at 1.5 GHz" |
| 10 | Checks 3, 4, 5a and the fit at mid common mode only | stated, R 352: "the control 5a run at its middle only" |
| 11 | Noise | stated, R 318: "Noise of any kind (thermal, flicker, of the clock): no figure (check 6)" |
| 12 | Inputs between 18.71, 25 and 50 mV | stated, R 360: "A sampler slower at an input in between is not seen." |
| 13 | tau is not held, and the fit's quality is not judged | stated, R 468: "held by no line, and the fit is not checked for quality." |
| 14 | Offset: 40 instances, a statistical bound | stated, R 354: "Offset statistics: 40 instances." |
| 15 | Offset degrees of freedom: n - 1 = 39 only; other counts refused | added, R 465: "the 95 percent upper bound of sigma uses n - 1 = 39 degrees of freedom" |
| 16 | 3 GHz only, against DC; a dip between them | added, R 461: "a sampler whose response dips between them and recovers at 3 GHz is not seen." |
| 17 | Power and kickback are not held | stated, R 203: "Reported, no line" |
| 18 | Kickback onto a neighbouring sampler | stated, R 369: "Kickback onto a neighbouring sampler on the same input: each instance has its own source" |
| 19 | Where check 1 starts to fail | stated, R 210: "it does not show where check 1 starts to fail" |
| 20 | Whether 5a's input decides late or never, on the gate's clock | added, R 385: "What 5a's first line cannot tell apart (GF2R4, the lead's ruling)" |
| 21 | Stuck or wandering outputs on the small cycles | added, R 395-401: "stuck both high, both low or at mid-supply, or stuck at the previous decision, reads as not moved yet" |
| 22 | A sampler that decides at 5a's input only on the stretched clock | added, R 404: "within the gate's clock period: nothing more" |
| 23 | 5a's input is placed from a balance point found with no tone | added, R 389: "the input is placed from the balance point found with no tone, check 2's" |
| 24 | 5a can fail an honest fast sampler (the floor) | stated, R 380: "The control 5a can fail an honest, fast sampler" |
| 25 | A glitch between the two reads; one hold instant | stated, R 363: "A glitch between those two instants that recovers is not seen" |
| 26 | One pattern, memory one cycle back | stated, R 357: "memory is tested one cycle back" |
| 27 | The sampler's own offset at the small inputs | stated, R 373: "the smallest input is never run against an instance with its own offset" |
| 28 | The declared edge is used by nothing | stated, R 377: "used by nothing" |
| 29 | Ageing, reliability, ESD | added, R 463: "Ageing, reliability (hot carriers, bias temperature instability, electromigration) and electrostatic discharge: none is simulated or held" |
| 30 | No limit on the whole run's time | added, R 458: "no limit on the whole run's time" |
| 31 | The watch: a change made and undone between its marks | added, R 423: "a change made and undone between its two marks" |
| 32 | The watch: writes outside the gate's directory, spec/, sim/ and the top | added, R 424: "anything outside those places, such as `env/`, another parcel's directory" |
| 33 | A later run in the same tree, started directly, after a run that named a change | added, R 427: "What a later run in the same tree is worth after a run that named a change: nothing, when that run is started directly" |
| 34 | Programs found by name: the generator's `python3` | added, R 431-438: "one starts a program by name: the generator, three times, each as `python3 -I -B`" |
| 35 | The generator's writes to processes above the gate | added, R 439-445: "it can still put lines of its own among the gate's, in the run's output and in a kept file" |
| 36 | A circuit built for this gate's stimuli | stated, R 406: "A circuit built to behave well only under this gate's stimuli" |
| 37 | 0d is weak | stated, R 447: "only \"at least one size changes when the gate delays double\" (0d)" |
| 38 | `--work` and `--profile` are free | stated, R 451: "the gate prints `GATE F2: PASSED` for whatever directory and profile it is given" |
| 39 | One draw | stated, R 457: "A pass on one draw is not a pass on every draw." |
| 40 | What follows the sampler | stated, R 454: "does not see whether a retimer after it would take a later decision" |
| 41 | `--settling` gives a report only | stated, R 45: "`GATE F2: no verdict (--settling, a LOWER line)`" |

### WF2c's list, each item as it now ends

I checked each item WF2c ended "stated" against the README of the last commit. Line numbers have moved; the words are quoted.

| WF2c | Item | Now |
|---|---|---|
| L1 | Slow corner only | stated, R 321: "Corners: only the profile's slow corner (ss, 1.08 V, 125 C) is run" |
| L2 | One kit; the default profile absent | stated, R 325 and R 29, as in my item 3 |
| L3 | Ideal supply | stated, R 335: "The sampler's supply: ideal." |
| L4 | One temperature, one supply | stated, R 321-323: "other supplies and other temperatures are not" |
| L5 | 3, 4, 5a and the fit at mid common mode | stated, R 352: "the control 5a run at its middle only" |
| L6 | The range is the parcel's | stated, R 352-353: "The range itself is the parcel's to declare." |
| L7 | Tone phases between those run | stated, R 345: "gaps of up to 25.2 deg at 1.5 GHz" |
| L8 | Tone applied at the pins | stated, R 342: "at its full 150 mVpp" |
| L9 | Balance point, ladder, fit and stretched line with no tone | stated, R 389: "the balance point found with no tone"; R 202: "On the stretched clock, no tone" |
| L10 | Eye height from the 5 Gb/s row | stated, R 179: "there is no 6 Gb/s entry" |
| L11 | `--settling` gives a report only | stated, R 45 |
| L12 | Ideal clock | stated, R 336: "the clock has no jitter" |
| L13 | Ideal input sources | stated, R 338: "voltage sources at the pins" |
| L14 | Reference load | stated, R 340: "the load is four reference inverters and nothing for wiring." |
| L15 | No noise figure | stated, R 318: "no figure (check 6)" |
| L16 | Metastability at 18.71 mV only | stated, R 360 |
| L17 | tau not held; fit quality not judged | stated, R 468 |
| L18 | 40 instances | stated, R 354 |
| L19 | The kit's mismatch model trusted | stated, R 329 |
| L20 | 3 GHz at one frequency; a dip below 3 GHz | stated, R 371: "one reading of four". The dip is added at R 461. |
| L21 | Power and kickback not held | stated, R 203: "Reported, no line" |
| L22 | Where check 1 starts to fail | stated, R 210 |
| L23 | What 5a counts as late: stuck, oscillating, short of the levels, S10 | added, R 385-405: "A cycle still showing the previous cycle's decision, at full level or short of it, reads the same whether the sampler is slow, has not decided, or decided the same way again". S10 at R 202: "\"every one of the small-input cycles is late\" is printed only when every one is" |
| L24 | 5a's input placed from a balance point with no tone | stated, R 389 |
| L26 | Schematic only | stated, R 340 |
| L27 | Ageing, reliability, ESD | added, R 463 |
| L28 | 0d is weak | stated, R 447 |
| L29 | The watch reads 64 KiB of each file | not true of my tree (the lead's plant, item 1 at the end); added at R 413: "each file hashed whole" |
| L30 | `.pyc` and `__pycache__` not watched | mended; added, R 413: "compiled files and `__pycache__` included" |
| L31 | At the top only added names; a name removed | mended: removal is named and the top's files are hashed whole. Added, R 418: "each name added or removed at the top" |
| L32 | A change made and undone | added, R 423 |
| L33 | An empty directory, a link to a directory | mended; added, R 414 |
| L34 | Writes come back through env/run | stated, R 426: "but it is an input of later runs" |
| L35 | Which ngspice runs is decided by PATH | added for the gate's own part, R 431 (SP1 mends the rest). The old R 313-314 now reads R 333: "which ngspice runs is decided by the PATH (WF2c's finding 1), and a parcel's process could put one ahead of it" |
| L36 | A process left after a generator timeout | mended; R 108: "However it ends (it exits, it is stopped at the time limit, or a signal ends it), the gate then kills its session and every process that appeared while it ran" |
| L37 | Resolved means both outputs past 0.9/0.1 | stated, R 198 |
| L38 | The hold read at one instant | stated, R 363 |
| L39 | One pattern | stated, R 357 |
| (WF2c 200) | Kickback onto a neighbouring sampler | stated, R 369 (the lead's plant, item 3 at the end) |

## A. 5a, the lead's ruling

`check.control_cycles` (C 989) replaces `missing_crossings`. 5a's block calls it at C 1499.

**1. Counts, and "late" only when every cycle is late.**
- **The PASS line (C 1509).** It gives:
  - n, the cycles of check 1's pattern;
  - k, how many are not valid the right way at the deadline;
  - how many of those k completed both crossings later within the period;
  - how many had not by the next edge.
- **k = 0** is a FAIL by name (C 1506).
- **"every one of the N small-input cycles is late"** is printed only when the count not valid equals the count of small cycles (C 1508).
- **Tests and break:**
  - T 1803: WF2c's S10, 1 of 64 cycles not valid; the sentence is not printed.
  - T 1812: all 32 late; the sentence is printed.
  - T 1443: the counts on the default fake.
  - Break "A: 'every one of the small-input cycles is late' printed always".

**2. Not moved yet, against a wrong decision.**
- **The rule (C 1051).** A cycle is a wrong decision only when both hold:
  - it is fully the wrong way, at or past both thresholds, at either read;
  - the previous cycle was itself not valid (`prev_ok` false).

  Otherwise a cycle that is not valid, has not crossed and is not standing right is counted as "not by the next edge".
- **"The previous decision the right way round".** In check 1's pattern, a small cycle always follows a full-swing cycle of the other sign. So that case arises only on a full-swing cycle, and a full-swing cycle that is not valid is already a FAIL (C 1042, R 392).
- **Held by:**
  - T 1711: eight readings at each of cycles 1 and 3;
  - T 1727: the wrong decision at either read, and at both thresholds;
  - T 1824: `prev_ok`, member by member;
  - the whole-run fake "wrong" in T 1461.
- **Stop condition: not met.** See H.

**3. Made in time and not held.** This is a fault by name (C 1046).
- T 1754: 300.0 ps and 333.29 ps are faults; 333.31, 400 and 650 ps are counted later.
- Break "A: a cycle made in time and not held counted late".

**4. Stuck and wandering outputs.**
- **What the code catches:**
  - stuck on every cycle: the full-swing cycles fail (T 1783);
  - stuck the right way on a small cycle: a crossing is missing (T 1747);
  - stuck fully the wrong way after a cycle that was not valid;
  - crossed in time and then fallen back.
- **What it cannot tell:** stuck both high, stuck both low, stuck at mid-supply, stuck at the previous decision, or wandering that crosses late. Each of these reads as not moved, or late.
- **The README** states these limits (R 385), with the two sentences asked: R 401 ("What stands against a sampler that never decides at the control's input is the stretched clock's line") and R 404 ("nothing more").

**5. The hold read is judged whenever it is read.** A read that is absent or not finite is a FAIL at either read (C 1012).
- The comment "judged already" is gone; a Python search of check.py finds neither "judged already" nor "already judged".
- T 1766 holds six cases. Break "A: a read that is not a number not judged".

**6. "none within its period".** These words are gone. The pass row now gives the kept run's own counts (R 482).

Every M break is in the harness with its own named test (F).

## B. The watch

- **`mark_of` (C 372) and `own_marks` (C 386)** mark every entry under the gate's directory, spec/ and sim/:
  - files are hashed whole, in 1 MiB blocks;
  - directories are marked as directories;
  - links are marked by `readlink` and never followed, so a dangling link is named and does not raise;
  - every file at the top is hashed whole, and the top's names are listed;
  - `.pyc` and `__pycache__` are included.
- **`own_changes` (C 407)** names entries added, removed and changed, and names added or removed at the top.
- **T 1888** uses a 102400-byte file. Each change is named: the first byte, a byte at 76000, the last byte, and a line appended. A change made and undone is not seen. A removal is named. Break W1 is caught by this test's assertion.
- **T 1912** names each of these:
  - a `__pycache__` with a `.pyc` in it;
  - an empty directory;
  - a top file changed in place;
  - `spec/targets.json` changed in place;
  - a top file removed;
  - on Linux, a link to a directory and a dangling link.
- **The README** states what is not seen at R 412-430.
- **A later run.** The FAIL line now says what a later run in the same tree is worth (C 1615). It is held by T 2142 and by break "B: the watch's line silent on a later run".

## C. Processes left by the generator

- **`run_generator` (C 503).**
  - Output goes to `out.stdout.txt`, a file, not a pipe. On a pipe, `communicate()` waited for a grandchild to close it, so every ending looked like the time limit.
  - The gate waits on the generator alone, and always calls `end_processes` in `finally`.
- **`end_processes` (C 437).**
  - It records every new live process before any kill.
  - Then, up to 50 times, it kills the session's group and the generator, scans `/proc` (a zombie counts as not alive) and kills each process it finds.
  - Finally it reaps the generator.
- **A process found refuses the netlist by name.**
- **T 1980 (Linux).** A stand-in generator leaves a child that sleeps 60 s. It is tried four ways:
  - the generator exits;
  - the child is in its own session (`setsid`);
  - the generator kills itself with SIGKILL;
  - the generator runs past the 3 s limit.

  Each is refused with the words asked, and the child is dead within 2 s.
- **Breaks.** "LINUX C: the generator's session not killed" is caught. A second break, "processes left looked for only after the kill", was missed in h1 and taken out (see F).
- **Nothing after the last line.** Every process of the generator's is dead before `run_generator` returns, so none can write after the gate's last line.
- **Finding 13** (writes from processes above the gate):
  - I believe those writes went into the stream that `env/run` carries back. That is from the pipe layout; I did not probe it.
  - Mended: such a process is now killed before the gate goes on.
  - Stated, not mended: such a process can still put lines among the gate's (R 439).

## D. The command line

- **The parser:** `Parser(..., add_help=False, allow_abbrev=False)` (C 1205).
  - `-h` and `--help` are refused like any unknown option, so the last line is still `GATE F2: NOT PASSED`.
  - `whole_number` (C 1193) takes ASCII digits only.
  - An option given twice is refused (C 1204).
- **T 2010.** Each of these is refused, ending with a `FAIL --` line and then `GATE F2: NOT PASSED`, with no deck run:
  - `-h`, `--help`, `--he`;
  - `--tone`, `--set`, `--dr 1`;
  - `1_000`, full-width `１２`, `+5`, `--draw=` (empty);
  - `--jobs 0` (P1);
  - `--only` twice, and `--draw=1 --draw 2`.

  `--draw 12` and `--draw=7 --jobs 1` are taken.
- **T 1181:** `-5` is refused.
- **README:** R 18.

## E. Settings

- **The valid-level relation** could never fire: the low range is (0, 0.4] and the high range [0.6, 1). I took it out (C 317). T 2033 holds the two ranges apart, and catches break A1.
- **The offset count must be 40** (C 319).
  - T 2037 takes 2x20, 1x40 and 4x10.
  - It refuses 3x20, 2x21 and 1x39.
- **Locked phases:** at least four, all different (C 323). T 2045 takes four and five distinct phases, and refuses:
  - [0];
  - four equal phases;
  - three phases;
  - a repeat among four.
- **Limits added to the README:**
  - no limit on the whole run's time (R 458);
  - a dip between DC and 3 GHz (R 461);
  - ageing, reliability and ESD (R 463);
  - the degrees of freedom (R 465), held by T 2081, which catches break O1.
- **README:** R 137.

## F. Tests and the harness

**The harness's rule (B 12).** It prints three counts:
- caught by the named test's own assertion;
- caught only by an error, or only by another test;
- missed.

It also counts breaks not applied or not run. The run passes only when every break is in the first count. `status_of` now tells FAIL from ERROR (B 348). R1's test turns the refusal into `self.fail` (T 1554).

**WF2c's twenty-one missed breaks.** Each is rewritten against the code as it now reads. In the final batch, every one was caught by its named test's own assertion.

| WF2c | WF2c's words | Named test |
|---|---|---|
| M1 | "wrong way looked for only before the next edge, not at the deadline" | FourthRound.test_cc_fully_the_wrong_way_after_a_cycle_not_valid_is_a_wrong_decision |
| M2 | "missing_crossings reads case 0 only" | FourthRound.test_cc_every_case_is_read |
| M3 | "wrong way strict at the thresholds" | FourthRound.test_cc_fully_the_wrong_way_after_a_cycle_not_valid_is_a_wrong_decision |
| M4 | "the tie taken by the negative side" | FourthRound.test_5a_on_a_tie_takes_the_positive_side |
| M5 | "agreement band strict at its edge" | FourthRound.test_agrees_at_the_band_on_both_sides |
| M6 | "fallback only above the smallest, not at it" | FourthRound.test_place_control_at_each_bound |
| M7 | "floor a tenth of its value" | FourthRound.test_under_floor_at_the_floor |
| M8 | "missing crossing valid at the deadline: high output only" | FourthRound.test_cc_not_moved_yet_at_each_level_after_a_decision_of_each_sign |
| M9 | "the hold read's low threshold made strict" | ThirdRound.test_hold_thresholds_at_equality |
| M10 | "a crossing before its own edge no fault in 5a's cycles" | FourthRound.test_cc_other_faults |
| W1 | "own_marks hashes nothing (a constant per file)" | FourthRound.test_the_watch_hashes_whole_files |
| W2 | "inside_tree takes off the tree's root only" | FourthRound.test_inside_tree_takes_every_directory_of_the_tree |
| C1 | "check 4's line strict at 0.7071" | FourthRound.test_meets_3db_at_its_line |
| C2 | "check 4's report taken at the best phase" | FourthRound.test_check_4_reports_the_aperture_at_the_worst_phase |
| C3 | "every check-4 deck's tone held at 0 deg" | Options.test_the_tone_is_in_every_deck_that_carries_a_tone_line |
| A1 | "valid_low below valid_high not checked" (now: the low range widened to meet the high range) | FourthRound.test_the_valid_levels_cannot_meet |
| A2 | "ladder length against fit_min_points not checked" | FourthRound.test_ladder_of_too_few_inputs_is_named |
| A3 | "hold_read range widened to 5" | FourthRound.test_named_ends_as_written |
| A4 | "tone offsets' upper end made inclusive" | FourthRound.test_named_ends_as_written |
| P1 | "--jobs 0 accepted" | FourthRound.test_the_command_line_takes_whole_options_and_ascii_digits_once |
| O1 | "the upper bound of sigma with n, not n - 1, degrees" | FourthRound.test_sigma_bound_has_n_minus_one_degrees |

**The harness's runs.**
- **h1, on the uncommitted tree:** "138 of 141 breaks caught by the named test's own assertion; 2 caught only by an error or by another test; 1 missed".
  - The two errors ("D: a hold read not made raises" and "D: too few offsets divide by zero") are WF2c's finding 8, seen in my own harness. Both tests now turn an unexpected exception into `self.fail` (T 1374, T 1515).
  - The one missed, "processes left looked for only after the kill", cannot be told from the code: a process just killed is still seen alive by the next scan. I took the break out and kept the line (C 440).
- **The final batch at 50a31ac:** "145 of 145 breaks caught by the named test's own assertion; 0 caught only by an error or by another test; 0 missed; 0 not applied or not run", exit 0.
- **Where the 145 come from:** GF2R3's 101 (eleven moved to the current code), WF2c's 21, and GF2R4's own 24, less the one taken out after h1. That is 101 + 21 + 24 - 1 = 145.

### Each test of R3 and R4 beside the code's rule, member by member

"Added" marks a case I added this round.

**ThirdRound:**

| Test (T) | Rule and members | Cases | Gaps |
|---|---|---|---|
| hold_one_output_falling_back (1325) | `hhi >= hi_l and hlo <= lo_l` | p falls back; n falls back | none |
| hold_thresholds_at_equality (1335) | the same | high at 0.9 and a hair under; low at 0.1 and a hair over | none |
| deadline_thresholds_at_equality (1346) | `hi >= hi_l and lo <= lo_l` | at the thresholds; a hair past each | none |
| both_outputs_read_again_before_the_next_edge | the hold read's `.meas` cards | all 16 cycles, p and n | none |
| a_read_not_made_is_named (1363) | deadline and hold, p and n | hold n; hold p, deadline p, deadline n (added) | none now |
| crossing_at_its_own_edge (1378) | `min(th, tl) - edge < -EDGE_TOL_PS` | th at the edge and 0.01 ps before; tl 0.01 ps before (added) | none now |
| 5a_agreement_on_both_sides | `abs(t1-pred) <= within*tau` | -0.3, -0.2, +0.2, +0.3 tau | equality: FourthRound |
| 5a_of_the_worse_side_either_way | `max(fits, key=tau)` | either side worse | the tie: FourthRound |
| 5a_falls_back (two tests) | `dc <= 0`; `dc >= A` | dc < 0; dc > A | the equalities: FourthRound |
| 5a_passes_only_by_a_late_decision (1443, changed) | control_cycles' faults; the counts | nan, missing, hold, in_time; default: 4 of 64, 4 later, 0 never | the other faults: FourthRound |
| 5a_a_decision_not_made_within_its_period (changed) | "never"; a wrong decision | unresolved: 4 of 64, 3 later, 1 never; wrong: a FAIL naming cycles 0 and 1 | none |
| 5a_with_a_flat_ladder | tau not above 0 | a flat ladder | none |
| chi2_p_on_both_sides | `abs(chi2_p - 0.05) <= within` | 0.04, 0.0496, 0.05, 0.0504, 0.06 | none |
| the_same_is_a_distance | `varied = all(b - a > q)` | across a step; 0.98 q; 1.02 q; exactly q (added) | none |
| too_few_offsets | `n < 2` raises | 0, 1 (an error now fails by `self.fail`); 2 is taken (added) | none |
| balance_ramp, search_moves | the cards as written | as written | structural |
| a_refused_log_is_named_by_its_deck (changed) | run_deck turns a Refused log into the deck's error | a log with a name twice | none |
| draw_at_each_end | `lo <= draw <= hi` | lo-1, lo, hi, hi+1 | none |
| options_not_whole_numbers | Parser.error | 1.5, abc, x, an unknown option | the R4 members: FourthRound |
| number_at_its_bounds | finite, above 0 | 0, 0.0, -0.0, 1e-300, inf, -inf, 1e308; also 0 and inf with positive=False | none |
| lines_at_zero_and_infinity | each line above 0 and finite | every key at 0, 0.0, inf | negatives: Lines |
| wf2bs_values | WF2b's eight values | eight | none |
| every_entry_at_and_past_each_end | the ends in AUTH_RANGES | at and past each end | the ends are read from AUTH_RANGES itself; three are written as numbers in FourthRound |
| values_held_to_one_another | edge < reach, from_cycle < cycles, ladder distinct | each at equality; a duplicate | ladder length: FourthRound |
| main_names_a_value_out_of_range | a value out of range in a whole run | seed_count 0 | none |

**WhatTheGeneratorReaches:**
- no_module_from_the_tree: every option.
- a_hostile_generator (changed): 39 modules, `--jobs 2`, and the new line's words.
- own_changes_are_named: as in R3. The rest is covered by FourthRound's two watch tests.

**FourthRound (all new):**

| Test | Rule | Cases |
|---|---|---|
| cc_every_cycle_in_time | the counts | all valid: (64, 32, 0, 0, 0, []) |
| cc_not_moved_yet | not valid, not crossed, not a wrong decision | 8 readings x cycles 1 and 3 |
| cc_fully_the_wrong_way | fully wrong at either read, and not prev_ok | cycles 1 and 3, at each read: fully, at both thresholds, a hair inside |
| prev_ok_takes_the_previous_cycle (added) | prev_ok | at the thresholds; fully; each output 1 nV out; the other way; absent; nan |
| cc_valid_with_a_crossing_missing | valid, small, not crossed | at both thresholds, cycles 1 and 3 |
| cc_made_in_time_and_not_held | `tc <= td` | 300 and 333.29 ps are faults; 333.31, 400 and 650 ps are later |
| cc_reads_are_judged | absent or not finite | six cases: deadline and hold, p and n |
| cc_other_faults | before its edge; nan crossing; missing; not held; full-swing not valid | each one |
| cc_every_case_is_read | `range(len(offsets))` | a fault in each of cases 0 to 3 |
| 5a_one_cycle_late_in_64 | the counts | S10 |
| 5a_every_small_cycle_late | invalid == small | 32 of 32, directly and in a whole run |
| place_control_at_each_bound | `dc <= 0`; `dc >= A` | 0, < 0, 1e-12, A, > A, A - 1e-9 |
| agrees_at_the_band | `<=` | at the band; 1e-9 past on each side; the centre |
| under_floor_at_the_floor | `dc < floor` | under; at; over; a tenth |
| 5a_on_a_tie | `max` on a tie | the default fakes |
| meets_3db_at_its_line | `ratio >= line` | at; 1e-9 under; above |
| check_4_worst_phase | the worst ratio | four phases, the worst at 180 deg |
| watch_hashes_whole_files | whole hash; changed; removed | first, middle and last byte; a line appended; made and undone; removed |
| watch_names_compiled_files_directories_links | the walk; the top; links | as in B. A link removed or changed: no case (unverified) |
| inside_tree_takes_every_directory | `==` or `startswith` | ROOT, GATE, sim, the parent, ROOT_other |
| no_process_outlives_the_generator | end_processes | exit, setsid, a signal, the time limit |
| command_line | as in D | 14 refused, 2 taken |
| valid_levels_cannot_meet | the two ranges' ends | low's upper end below high's lower end |
| offset_count | `n_off != 40` | 3 taken, 3 refused |
| locked_phases | four or more, all different | 2 taken, 4 refused |
| ladder_too_few | `len < fit_min_points` | 3 taken; 2 refused; a repeat refused |
| named_ends_as_written | the hold read [0.5, 4.0]; offsets [0, 360) | 4.0, 4.0+1e-9, 5.0, 0.5, 0.5-1e-9; 359.9, 360, 0, -1e-9 |
| sigma_bound_n_minus_one | chi at 39 degrees | the bound, and chi against chi2_lower(39) |

**Other test changes.**
- Two older tests now use a stand-in Popen with pid 2**30 + 7, and `killpg`, `kill` and `alive` are patched, so nothing real is signalled. They are Children.test_the_generator_is_run_with_I_and_B and HoldsWhatTheGateDoes.generator_run.
- Options' tone test (C3): each check-4 deck's body differs from the others.
- HoldsWhatTheGateDoes.test_draw_outside_its_range_is_refused (T 1181) now also refuses `-5`.

**A finding against myself.** The name test_5a_passes_only_by_a_late_decision says more than the test now holds. I kept the name because the harness names breaks by it.

## G. Text

- **R 186's "with that side's inputs"** is now R 202. It reads: "its small inputs at both sides' own balance points moved by d_c the right way (`control_values`: +400 mV, x_n - d_c, -400 mV, x_p + d_c; the side chosen above sets d_c only)". This matches C 863.
- **The command-line paragraph** is R 18. R 104 needed no change.
- **Moved lines:**
  - R 103 is now R 108.
  - R 376 and R 384 are now R 412-430.
  - R 313-314 are now R 333 and "Programs found by name" (R 431). That item gives the gate's own part only: `python3` three times, and the simulator through `sim/spice.py`. SP1's d473a56 was read, not merged.
- **A finding against my own README.** "GF2R's runs 918 to 972 s" was wrong: 972 s was fail_half_gain's run. GF2R's pass run took 918 s (GF2.md entry of 12:10:16; 62e8ff7's controls/pass.txt). Corrected, now R 26.

**Every figure in the changed sentences, with its source and the value redone:**

| Where | As written | Source | Redone |
|---|---|---|---|
| R 26 | 1115 s | GF2R3\runA.txt: "in 1115 s" | 1115 |
| R 26 | 828 s | 7c52555 controls/pass.txt | 828 |
| R 26 | 918 s (was "918 to 972 s") | 62e8ff7 controls/pass.txt | 918; the old range was wrong |
| R 183 | 87 s and 23 s | GF2R3\r1.txt | 87, 23 |
| R 137-138 | 40; 39 degrees; 1 x 40 | chi2_0p05_39; n - 1 | 40, 39 |
| R 140 | (0, 0.4] and [0.6, 1) | C 209, C 208 | as written |
| R 201 | 10 mV, 3 GHz, 0.7071 | authority.json | as written |
| R 202 | ±400 mV | `su.full` 0.4 V | as written |
| R 278 | 1e-6 mV | same_within_mv | as written |
| R 301 | 10 ps | bench.tran step | not redone (unchanged; WF2c checked it) |
| R 389 | 1.6 to 2.9 mV | 1.584, 1.714 and 2.872 mV in the kept runs | as written |
| R 405 | 25 and 50 mV | smallest_input_mv_pp 50; eye 100 | as written |
| R 420 | 64 KiB | 102400-byte file; byte 76000 | as written |
| R 459 | 805 s, 902 s | WF2c-report.md | as written |
| R 465 | 39; 1.232 | sqrt(39/25.695) = 1.23199 | 1.232 |
| R 516 | 39 modules | HOSTILE in T 2090 | 39 |
| R 534 | 10m51s; 125 tests; 101 of 101 | GF2R3\r5.txt | as written |
| R 535 | 97 of 98 | GF2R3\r3.txt | as written |
| R 537 | 3m14s; 95 tests; 68 of 68; 67; 38 of 40 | GF2.md entries | as written |
| R 484 | 0.125 | PAIR_SCALE | as written |
| R 482 / 484 | 0.957 / 0.667 (GF2R2) | 7c52555 controls | as written |
| R 491 | 20:32 to 21:21, 522eeb3 | the lead's message; GF2.md | as written |
| R 490 | 03:37 to 04:24 | GF2R3\runA2.txt | as written |
| R 24 | 848 s | controls/pass.txt | 848 |
| R 482 | 21 of 21; 281.7/254.3/287.3/249.2 ps; 296.9/305.5 ps; 24.55 to 35.05 mV; 0.979, 0.955, 0.954, 0.926; 254/262 uW; 1.584 mV; 32 of 64, 3, 29; 438.0/456.5 | controls/pass.txt | as written |
| R 483 | 14/7; 350.6/377.8; 377.9/404.8; 605.6/719.5; two phases; 1.714 mV | controls/fail_half_gain.txt | as written |
| R 484 | 9/12; 45.47 to 49.48; 0.683, 0.659, 0.299, 0.839; three phases; 2.872 mV; 629.1/623.6 | controls/fail_small_pair.txt | as written |
| R 528 | 145 | the final batch | 145 |

All 89 quoted README phrases in the full report were checked by script. The 2 not found quote old text on purpose.

## H. Runs, the kept runs, run B

All runs were on aibox, in the image, with one process. Each started through the start gate from a throwaway copy made with `mktemp`. aibox times are from `date` inside the run (+0100). Desktop times are from `date` (-0700).

| Run | Booking | Desktop start / end | aibox start / end | Result |
|---|---|---|---|---|
| t1 | none | 22:46:56 / about 22:48 | 06:47:34 / 06:48:17 | tests twice on the uncommitted tree: "FAILED (failures=3, errors=3)" both times (the pipe and two stale tests); mended |
| t2 | none | 22:47 / 22:50 | 06:50:05 / 06:50:30 | tests twice: "Ran 152 tests", "OK", the same both times |
| h1 | B1216 | 22:50:34 / 23:14:38 | 06:51:19 / 07:14:34 | 138 of 141 caught by assertion; mended (see F) |
| final batch, 50a31ac | B1225 | 23:15:22 / 00:31:34 | 07:21:19 / 08:31:34 | tests twice: "Ran 153 tests", "OK", the same names both times. Harness: "145 of 145 ... 0 missed", exit 0. Then run A |
| run B, 87a94c2 | B1247 (released 01:20) | 00:31:49 / 01:19:50 | 08:32:08 / 09:19:50 | pass exit 0, 941 s, PASSED; fail_half_gain exit 1, 877 s, NOT PASSED; fail_small_pair exit 1, 1023 s, NOT PASSED; fail_speaks exit 1, 0 s, NOT PASSED |

I did not read aibox's load; the start gate admitted each run. TimeSheet held 8 to 10 other live OpenPHY aibox bookings at each start.

**Run A (kept), from 50a31ac, 07:45:39 to 08:31:34:**

| Control | Exit | Wall | Last lines |
|---|---|---|---|
| pass | 0 | 848 s | "21 passed, 0 failed; in 848 s" / "GATE F2: PASSED" |
| fail_half_gain | 1 | 918 s | "14 passed, 7 failed; in 918 s" / "GATE F2: NOT PASSED" |
| fail_small_pair | 1 | 973 s | "9 passed, 12 failed; in 973 s" / "GATE F2: NOT PASSED" |
| fail_speaks | 1 | 1 s | "0 passed, 2 failed; in 0 s" / "GATE F2: NOT PASSED" |

**5a's first line on each stub.**
- **pass:** 32 of 64 cycles are not valid at 333.3 ps. Of those, 3 completed later within the period and 29 had not by the next edge. "Every one of the 32 small-input cycles is late" is printed. This confirms WF2c's 3 of 32.
- **fail_half_gain and fail_small_pair:** 32 of 64 not valid, 0 later, 32 not by the next edge. Under the ruling these cycles have "not moved yet", so 5a's first line now passes on both stubs. It failed them in GF2R3.
  - fail_half_gain still ends NOT PASSED on 7 FAIL lines (GF2R3 had 8): check 1 at 25 mV, check 2, 5a's second line (605.6 ps against the fit's 719.5 ps, outside a band of 96.5 ps), and check 3 at two phases.
  - fail_small_pair still ends NOT PASSED on 12 FAIL lines (GF2R3 had 13).
- **Everything else is unchanged.** `git diff 50a31ac 87a94c2` changes 2 lines in each simulated file: 5a's first line, and the count-and-time line.

**WF2c's times, booked.** WF2c's runs took 805 s (pass) and 902 s (fail_half_gain); mine took 848 s and 918 s. There is no whole-run time limit; this is stated at R 459.

**Run B: done, not handed over.** It ran from 87a94c2 (the same code as 50a31ac). I split it with GF2R2\split.py and compared it with the kept files using GF2R\compare.py, which applies `gates/run`'s `steady()`:
- "pass the same under the masking (49 lines)"
- "fail_half_gain the same under the masking (49 lines)"
- "fail_small_pair the same under the masking (47 lines)"
- "fail_speaks the same under the masking (11 lines)"
- "all four the same"

The README says so (R 489), in commit d2092f9.

**If the lead wants to repeat it.** From the worktree at d2092f9, run:

```
OPENPHY_ENV_HOST=aibox python -I env/run -- sh -c "$(cat C:/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/GF2R4/controls_inner.sh)" > out.txt
```

It takes about 46 minutes. Then split the output with `scratchpad\GF2R2\split.py out.txt DIR` and compare with `scratchpad\GF2R\compare.py <tree> cells/sampler/gate/controls DIR`.

## The registry entry I propose

```json
{
 "id": "F2",
 "name": "Sampler",
 "directories": ["cells/sampler/"],
 "gate": "cells/sampler/gate",
 "gate_sha256": "342b8a545c491846bd5f76ed073e4134b71c7e77e2d72530fbd3b8405f83e930",
 "pass_lines_sha256": "ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788",
 "work": "cells/sampler/",
 "command": ["cells/sampler/gate/check.py", "--profile", "profiles/ihp-sg13g2.json"],
 "controls": [
  {"name": "passing stub", "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/pass", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"], "must": "pass", "kept": "cells/sampler/gate/controls/pass.txt"},
  {"name": "failing stub: half the regeneration gain", "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/fail_half_gain", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"], "must": "fail", "kept": "cells/sampler/gate/controls/fail_half_gain.txt"},
  {"name": "failing stub: an input pair too small for the offset line", "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/fail_small_pair", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"], "must": "fail", "kept": "cells/sampler/gate/controls/fail_small_pair.txt"},
  {"name": "failing stub: a .meas inside the subcircuit", "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/fail_speaks", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"], "must": "fail", "kept": "cells/sampler/gate/controls/fail_speaks.txt"}
 ],
 "entered": "P0b",
 "verdicts": {"passed": "GATE F2: PASSED", "not_passed": "GATE F2: NOT PASSED"}
}
```

The hashes are of d2092f9, computed with `gates/run`'s `gate_hash`. The main command's `profiles/ihp-sg13g2.json` does not exist until parcel A delivers it (R 29).

## What is unverified

- **Finding 13, where the writes went.** This is my reading of the pipe layout, not a run. What is measured is narrower: no process of the generator's outlives `run_generator`.
- **"The previous decision the right way round" arises only on full-swing cycles.** This holds for `control_values` as it is now. A pattern with two small cycles of one sign in a row would need the rule again.
- **Stuck outputs** are held by fakes only; no stub is stuck.
- **SP1 (d473a56)** was read, not merged or run.
- **A link removed or changed in place** is believed named by the watch, but no test has that case.
- **The process test and the link cases are Linux only.** On Windows, nothing is looked for.
- **No whole-run time limit is held.** This is stated in the README.

## For the lead only

1. **`own_marks` reads each file whole in my tree.** `mark_of`, which `own_marks` calls for every file, has at C 381 `        for block in iter(lambda: f.read(1 << 20), b""):` followed by `            h.update(block)`. The copy's `f.read(1 << 16)` is not in my tree at 311e399 or now. The rest of findings 2 and 3 is mine, in section B: W1 is caught by `FourthRound.test_the_watch_hashes_whole_files`'s own assertion, compiled files are watched, and the line about a later run is printed.
2. **The 3 GHz row.** At 311e399 the pass row read "0.979, 0.955, 0.954, 0.926"; the copy's 0.962 was not in my tree. In the last commit it is R 482: "3 GHz with the tone held at 0, 90, 180, 270 deg: 0.979, 0.955, 0.954, 0.926".
3. **The Kickback bullet** is at R 369: "- Kickback onto a neighbouring sampler on the same input: each instance has its own source; the four samplers". At 311e399 it was line 349.
4. **"low at 0.1"** is at T 1339: `("low at 0.1", "p", lo, True), ("low a hair over", "p", lo + 1e-9, False)):`, in `ThirdRound.test_hold_thresholds_at_equality`. The break "WF2c M9: the hold read's low threshold strict" was caught by that test's own assertion in the final batch.
