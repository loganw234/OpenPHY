Saved by the lead from the gate F4 writer's last message of 2026-12-11 (saved within minutes of its arrival, at
the time the ledger's entry for it gives), word for word. GF4R3 is gate F4's third revision round (the phase
rotator's gate, cells/rotator/gate/, branch gate-F4), answering verifier WF4b's findings under brief-GF4R3.md.
These are the writer's claims; what the lead measured of them, and what a verifier found, is in lead.md.
The report's "&lt;", "&gt;" and "&amp;" are as the message carried them. Its last section, "For the lead only",
is cut from any copy a verifier is given.

# GF4R3 report: gate F4, third revision round

**Commit:** `c3d78cf` on branch `gate-F4`, on top of 47b4a6d. The round has five commits: 74eba82, 6c19ee4, 4c337d7, 5535f4e and c3d78cf. Everything the gate runs is unchanged from 5535f4e to c3d78cf; that commit adds only the README, the kept runs and MACHINES.txt. Only `cells/rotator/gate/` was changed. The untracked `xp/` is in no commit. Nothing was pushed or merged, and the registry entry is untouched.

**Results:**
- **Tests:** 132 tests pass twice in the image with the same names (on 4c337d7 and again on 5535f4e).
- **Breaks:** 30 breaks were run with `--only` on 4c337d7. 28 were caught by an assertion, 1 only by an error and 1 was missed. Both causes were mended, and those breaks plus the PlantedCode breaks (8 in all) were run again on 5535f4e: 8 of 8 caught by an assertion.
- **Kept runs:**
  - fail_late_divider and fail_edge_jumps were remade; their 0b line changed.
  - fail_voice was rerun and is byte for byte the kept run.
  - Each pair agrees under steady().
- **Handed to you:** the whole harness of 85 breaks (estimated over an hour) and the verdict run.

## Limits first

Each row gives WF4b's reading, then mine in the final tree. Line numbers are README lines at c3d78cf, found by a Python search.

| item | WF4b | mine |
|---|---|---|
| L1 slow corner | stated 336 | stated, README line 374: "the slow corner only, and mismatch at it" |
| L2 one temperature | stated 336 | stated, 374: "no temperature or supply sweep" |
| L3 one kit | stated 369 | stated, 436: "deck.py takes the transistors of ihp-sg13g2 only" |
| L4 schematic | stated 332 | stated, 368: "Extracted layout: schematic only" |
| L5 ideal source; input load on the ring | a finding | **stated, 370-373**: "The ideal source has no output resistance, so the rotator's input load on the ring ... is neither seen nor reported" |
| L6 source edges | stated 334 | stated, 370: "edges a tenth of the period" |
| L7 ideal supply | stated 350 | stated, 396: "each instance has an ideal supply of its own" |
| L8 load 20 fF | stated 337 | stated, 375: "the larger of the declared load and 20 fF" |
| L9 noise, metastability | stated | stated, 390 and 395: "jitter and noise"; "not by a model of metastability" |
| L10 stand-in profile | stated 353 | stated, 399: "sized for the stand-in profile" |
| L11 step 4 ps | stated 326 | stated, 362: "Step: max step 4 ps" |
| L12 1.62 GHz | stated 84 | stated, 89: "Nothing at 1.62 GHz is judged" |
| L13 625 MHz | stated 25 | stated, 25: "and at 625 MHz (reported)" |
| L14 larger steps, faster updates | stated 339 | stated, 377: "Steps larger than declared, updates faster than once a period" |
| L15 declared rate and step held to no line | a finding | **stated, 379**: "The declaration itself is held to no line." |
| L16 6.6 MHz | stated 367 | stated, 434: "row F4's 6.6 MHz repeat" |
| L17 1a on the walk | stated 90 | stated, 95: "1a is held on the 8 steps of the walk" |
| L18 1c on 17 codes | stated 88 | stated, 93: "1c is the peak to peak over 17 codes" |
| L19 1c on o only | a finding | **stated, 187**: "for each of o0..o7 (not q at D=1)" |
| L20 1b last two edges | stated 181 | stated, 186: "the last two rising edges in the window agree within a quarter of a code" |
| L21 the wrap | stated 93-94 | stated, 98-99: "the wrap from 255 to 0 is drawn one run in eight" |
| L22 2a on the walk | stated 183 | stated, 188: "the walk at D=1" |
| L23 one boundary, 3 places | stated | stated, 98-99: "One octant boundary ... 3 strobe places" |
| L24 q at D=1, largest step | stated 341 | stated, 387: "Runts at D=1 under the declared largest step" |
| L25 runt | stated 191 | stated, 196: "shorter than a quarter of its own period" |
| L26 2b at K T + T/M | a finding (W11) | **stated, 383**: "Updates at exactly K periods apart in the steps run." |
| L27 falling edges | stated 344 | stated, 390: "Falling edges' spacing, duty cycle" |
| L28 3a at one code | stated 96-97 | stated, 101: "at D=2 and 4 at one code" |
| L29 3b six instances | stated (figure wrong) | stated, 103 and 105: "Three sigma, from six"; "0.48 and 1.49" |
| L30 a and a+2 | stated | stated, 108-109: "counted as mismatch" |
| L31 o over 18 | stated 99 | stated, 104: "(o: of all 18)" |
| L32 mismatch as the kit models it | stated 230 (partly) | stated, 235: "mm_ok 0 or 1 (the gate sets it anyway)" (partly, as before) |
| L33 0.5 crossings | stated 192 | stated, 197: "Edge times are the 0.5 crossings" |
| L34 3b never passed | stated 442 | stated, 509: "No factor meets the line at any D" |
| L35 release places | stated 94-95 | stated, 99-100: "two release places (one in the steps, one in the lanes)" |
| L36 4a at D=2, 4 | stated 187 | stated, 192: "the named state after a release (D=2 and 4)" |
| L37 latency and up-by are choices | stated | stated, 212: "the latency and up-by limits of the named state" |
| L38 two lanes 2 codes apart | stated 188 | stated, 193: "the second 2 codes later", now with what 4b does not resolve (E) |
| L39 whole-period slip at D=1 | not checked | **stated, 411**: "A whole-period slip at D=1. ... has not been checked: no test or run of this gate tries it" |
| L40 0b direction | a finding (W2) | **stated, 415**: "What 0b does not show." (B) |
| L41 two profiles, gate delay | stated 133 | stated, 138: "the slow gate delay 1.5 times longer" |
| L42 0d's files | a finding (W8) | **stated, 419**: "0d's files. 0d hashes the files the kit's .lib lines name" |
| L43 the generator writes the tree | stated 303 | stated, 335 and 337-340: "write into the repository"; "a later direct run of check.py reads ..." |
| L44 setsid, setpgid | setpgid a finding | **setpgid closed** (A.6); stated, 340 and 404: "leaves the generator's session (by starting a session of its own, setsid ...)" |
| L45 behaviour on the deciding run | stated 353-355 | stated, 400: "the lead's verifier, reading the parcel's generator" |
| L46 passives refused | stated 223-225 | stated, 228: "The netlist is read as subcircuits only" |
| L47 area and power | stated | stated, 444 and 397: "Area. Not judged"; "Power is reported, not judged" |
| L48 no passing control | stated 407 | stated, 474: "without a control that must pass" |
| L49 lines are allotments | a finding | **stated, 427**: "The lines are allotments, not measurements." |
| L50 seed | stated 20-21 | stated, 21: "run the gate many times, so the lead's deciding run draws its own seed" |
| L51 --lower | stated 34 | stated, 34: "It is a departure from PLAN" |
| L52 verdict never run whole | stated 77 | stated, 82: "not measured whole" |

Added by GF4R3:

| item | where |
|---|---|
| What the module self-check cannot see | stated, 275: "What the check cannot see" |
| The four pairs of choices | stated, 52-57: "pairs of choices are held to each other" |
| 4b's tolerance is wider than its offset | stated, 193 |

## A. W1, the forged pass

**1. Loading.**
- check.py changes `sys.path` nowhere.
- Started as `__main__`, it refuses before any further import (one FAIL 0a line, then `GATE F4: NOT PASSED`, exit 1) if `sys.path` holds:
  - an empty entry;
  - a relative entry that would be read as a directory;
  - an absolute entry inside the tree (as given or as its real path).
- One correction was needed:
  - **The problem:** the image's sys.path holds `'__editable__.kqcircuits-4.9.14.finder.__path_hook__'`. The first test run on 74eba82 (13 failures, 5 errors) came from the gate refusing it.
  - **The fix:** a relative entry now passes only if a path hook other than FileFinder claims it (`_read_as_a_directory`, check.py around line 29).
- The gate's own and the tree's modules are compiled from source by path through `load_file`, never from `__pycache__`. They are listed in `LOAD_FROM`: deck, measure, wave; sim/__init__, kits, phases, spice; spec/__init__, profile; plus check.py run as the script.
- README 263 onward lists the files.

**2. Early imports and the self-check.**
- Every standard module is imported at the head in every mode.
- `self_check` runs before the generator and again before the last line (and on the unexpected-error path). A module with a file outside Python's directories (as given and as real path) and outside the listed files is a FAIL 0a by name and file.
- A module imported after the generator, from Python's directories, is named on a note line. Since 5535f4e this also happens on the way out after an unexpected error.
- What the check cannot see is stated at README 275.
- I probed Python's directories in the image (00:33:21 to 00:33:51) and the result is in the README: 4 directories, 7943 walked as uid 1000, none writable.

**3. Tests (test_rule.py).**
- `PlantedCode.test_planted_standard_modules_are_never_run_by_the_gate` (277):
  - fake_gen mode "plant" plants queue, heapq, secrets, base64, hmac and binascii at the tree's top and in the gate's directory;
  - run in `--only 0`, the verdict, `--jobs 2` and `--lower`, with ngspice kept off PATH;
  - asserts that no 9z line appears, the last line is the gate's own (LOWER prefix allowed), the exit code is not 0, and there is no foreign-module FAIL and no late-import note.
- `test_a_later_run_in_a_tree_with_planted_compiled_files_runs_none_of_them` (342):
  - mode "pyc" plants a timestamp pyc with the source's time and size beside each gate file and each sim/spec file, sim/spice.py among them;
  - it also plants sitecustomize.py, usercustomize.py and a .pth at both places;
  - later runs (`--only 0` and `--lower`) run none of them.
- `test_a_gate_started_without_I_stops_before_it_imports_from_the_tree` (289).
- `test_a_foreign_module_is_a_fail_by_name_before_the_generator_and_before_the_last_line` (322).
- **Breaks:**
  - 60: modules imported through sys.path;
  - 61: load_file reads `__pycache__`;
  - 62: no refusal without -I;
  - 63: concurrent.futures.thread imported late;
  - 64: foreign_modules sees nothing;
  - 65: no check before the generator;
  - 66: no check before the last line.
  - All seven were caught by an assertion on 5535f4e.
  - My first break 63 (taking out the imports of secrets, base64, binascii and hmac) was missed. It was void: `numpy.random`, imported at the head, imports all four itself (checked on the desktop). It was replaced, and the comment at breaks.py around line 173 says why.

**4. Stated, not mended (README 335-340).**
- A later direct run of check.py reads check.py, deck/measure/wave, the sim/ and spec/ files, authority.json, the profiles and targets.json from the tree as they then stand. So a generator that rewrote check.py owns every later direct run.
- gates/run compares the gate directory's hash only for a registered gate, and this one is not registered. I took this from the brief and WF4b and did not re-read gates/run.

**5. Programs started by name.** Found by a Python search of `cells/rotator/gate/` and `sim/`:

| file:line | program | before or after the generator | could a parcel shadow it |
|---|---|---|---|
| check.py 619 (Popen) | `sys.executable` (absolute path) | starts the generator | no: not looked up on PATH |
| check.py 556 | `ctypes.CDLL(None)` (dlopen of the running program) | before | no: no lookup |
| sim/spice.py 67 (not mine) | `ngspice` by PATH | after | **Closed from the gate's side** (4c337d7): `simulator_dir()` resolves ngspice before the generator and fails 0a if the file or its directory is writable. In the image it is /foss/tools/bin/ngspice, in a root-owned drwxr-xr-x directory. After the generator, `os.environ["PATH"]` is set to that one directory. |
| tests (breaks.py 240, test_gate.py 116, test_rule.py 43/74/260/296) | `sys.executable` | not the gate | no |

- Tests: `test_a_simulator_in_a_writable_place_on_path_is_a_fail_of_0a` (190) and `test_the_simulator_of_the_image_is_in_a_place_the_user_cannot_write` (211).
- Break 84 was caught.
- **Not tested:** that PATH is narrowed after the generator. That needs a simulator run with a planted ngspice later on PATH.

**6. W7 and W8.**
- **W7, closed.** `group_members` matches the process group or the session id (fields 2 and 3 of `/proc/<pid>/stat`). Every match is killed by pid, and the message now says "group or session".
  - Test: `test_a_process_that_left_the_group_by_setpgid_is_stopped_and_fails_0a_by_name` (179).
  - Break 67 was caught.
  - setsid stays stated (README 340 and 404).
- **W8, stated (README 419-425).**
  - 0d hashes 5 files: .spiceinit, cornerCAP.lib, cornerMOShv.lib, cornerMOSlv.lib and cornerRES.lib.
  - Their .lib lines pull in 19 model files that are not hashed (sg13g2_moslv_mod, _parm, _stat, _mismatch and others).
  - It is safe today because all 24 files and their directory are read-only to uid 1000. My probe in the image (23:15 to 23:17) followed the .lib and .include lines from the 5 and checked each with os.access.

## B. W2

- `sizes_of` now returns numbers (`deck.value_of`) for w, l, ng and m in netlist order, with the model name.
- `sizes_changed` counts positions that differ, in either direction, plus the difference in transistor count.
- The PASS line and README 183 say what is held: "the sizes change with the profile: ... differ in w, l, ng or m (as numbers, in either direction)".
- What 0b does not show is at README 415: not growth, not how much; a one-nanometre change or an added transistor passes.
- Test `test_0b_compares_sizes_as_numbers_either_way` (test_gate 213):
  - 2u against 2.0u, and against 2e-6 with ng=1 m=1, gives 0;
  - mm_ok alone gives 0;
  - +1 nm and -1 nm on w, a change of l, ng or m, and an added transistor each give 1.
- Breaks 68 (compare as text) and 69 (only smaller sizes count) were caught.
- In the remade kept runs, 885 of 897 and 840 of 852 transistors differ as numbers, against the 887 and 842 that changed as text.

## C

**1. WF4b's breaks that went through, now tests and breaks.** All were caught by an assertion:

| WF4b break | test | harness break |
|---|---|---|
| S5 | test_gate `test_an_output_with_no_reset_state_that_stops_after_the_release_is_caught_by_name` (497); reset_case gained `stop_d1` | 70 |
| G1 | test_rule `test_the_generators_standard_input_is_dev_null` (222) | 71 |
| G3 | `test_a_generator_that_exits_1_with_its_files_written_fails_0a` (235) | 72 |
| G5 | `test_the_generators_output_goes_to_its_log_not_to_the_gates_stream` (243) | 73 |
| J1 | test_gate `test_each_instance_is_held_to_the_line_alone_wherever_it_stands` (575) | 74 |
| J2 | test_verdict `test_every_instance_reaches_3b_at_the_verdicts_own_call` (128) | 75 |
| D2 | test_gate `test_a_subcircuit_named_like_a_kit_model_is_refused` (202) | 76 |
| R2 | test_verdict `test_equal_levels_are_refused` (429) | 77 |
| R4/R5 | `ENDS`, the range ends typed as numbers, with `test_the_table_has_the_ranges_typed_here` (459) and `test_each_typed_end_on_both_sides` (463) | 78, 79 |

**2. W5.**
- `test_transistor_values_held_to_what_the_card_takes` (test_gate 175):
  - good: w=150u ng=2; w=200u ng=2 (100 um a finger); w=6400u ng=64; w=9.6u ng=64 (0.15 um a finger);
  - bad: w=200.2u ng=2; w=6400.1u ng=64; w=9.5u ng=64.
- My first version added the bad cases after the loop, so they were never tested. Break 80 then erred instead of failing. Both were mended: the cases now sit in the list, and a refused good value fails by assertion. Break 80 was caught on 5535f4e.

**3. W4.**
- breaks.py now runs `tests/run_named.py`. It writes each result by name to a file that it opens and closes for each result. The tests' printed output is not read, and the child's stdin, stdout and stderr are devnull.
- The baseline must count every test found as passed.
- The last line gives three counts. On 4c337d7: "28 of 30 breaks caught by an assertion, 1 only by an error or a vanished name, 1 missed (30 applied); baseline 132 of 132 tests passing twice".
- There is now a `--only N,M`.

**4. Tests added or changed, beside the code's rule.**

| test | cases | code's rule; members not covered |
|---|---|---|
| transistor values (gate 175) | above, plus the existing ends | `lo <= w/ng <= hi`; ng values between 2 and 64 other than those, l with ng>1 |
| subckt like a kit model (gate 202) | `sg13_lv_nmosx` refused; `inv1` taken | `model not in models and model.startswith("sg13")`; other sg13 names (e.g. `sg13g2_*`) |
| 0b by value (gate 213) | above | positional tuple compare + count difference; a model change and a removed transistor not tested apart; reordering counts as change (untested) |
| S5 (gate 497) | o3 a1, o0 b1, q5 a1, q7 b1 stopped at release + 6.5 T; one written and not stopped | D=1: o and q; D=2/4: o (o at D=2/4 is not in this test) |
| J1 (gate 575) | 4.5 at each of 6 positions, k=1, fails; 4.0 at the line passes | `over = [v not within line]`; NaN is handled by `finite()` elsewhere |
| J2 (verdict 128) | lengths [6, 6, 6, 18] at the verdict's own call | every tag passed; the `len < 2` branch is not reached |
| R2 (verdict 429) | three equal-level cases refused; two near-equal accepted | `v0 < v1 < v2` inside (0, 1) |
| ENDS (verdict 459, 463) | all 52 keys' ends typed; each end on both sides | CHOICE_RULES; levels skipped (covered by `test_levels_shapes`); the load, groups and order shapes are not in ENDS |
| pairs (verdict 479) | 12 cases: each pair at its edge and just over | the 4 PAIR_RULES; no other pair exists |
| setpgid (rule 179) | one child that left by setpgid | group or session match |
| simulator on PATH (rule 190, 211) | a writable temp directory first on PATH; the image's own | file or directory writable; PATH narrowing untested |
| stdin, exit 1, output (rule 222, 235, 243) | one case each | |
| PlantedCode (rule 277, 289, 322, 342) | above | `--long` not tried; pyc with `--jobs 2` not tried |
| Children scan (verdict 594) | unchanged; the one child without -I is written as a tuple | |

## D. W6

`PAIR_RULES` (check.py 520) is checked in `read_choices` and raises `Stop` with a line naming both keys, their values and the reason. It never reaches the unexpected-error line. The four pairs:
- `strobe_high_share` ≤ `code_hold_share`;
- `first_update_periods` ≤ `turn_lead_in_periods`;
- `reset_quiet_after_assert_periods` + 1 ≤ `steps_reset_hold_periods`;
- `turn_release_periods` + 1 ≤ `turn_lead_in_periods`.

They are stated at README 52-57, with cases on each side (verdict 479). Breaks 81, 82 and 83 were caught.

## E. W10 and W11, both stated

- **4b (README 193):** the quarter spacing is 25, 50 and 100 ps against a 6.25 ps offset. So 4b shows the two lanes come out of one reset in the same order and lane period, not that the second is 2 codes later. A lane that ignores its code passes.
- **2b (README 383):** updates come K T + T/3 apart (check.py 874 and 1003: `t += K * T + T / M`), never exactly K T. Not seen; "Who: nobody in round 1".

## F. Figures

| place | figure | source | redone |
|---|---|---|---|
| README 105; authority steps_why | 0.48 and 1.49 (was 0.49) | chi-squared(5) 1.1455 and 11.07 over 5 | 0.4786, 1.4880 (computed on the desktop) |
| authority mismatch_why | 0.781 and 1.211 (was 0.80 and 1.25) | 17.708 and 42.557 over 29 | 0.7814, 1.2114 |
| README 134 | `-I -B` | check.py 619 | agrees |
| README 187 | o0..o7, not q | check.py 1623 `"1c  the nonlinearity at o%d"` | agrees |
| README 193 | 25, 50, 100 ps; 6.25 ps | a quarter of D T/8 at T = 800 ps; 2 × 800/256 | agree |
| README 383 | K T + T/3 | check.py 874, 1003; 3 strobe places | agrees |
| README 419-425 | 5 hashed, 19 not, 24 read-only | probe in runs3/t2.txt | agrees |
| README 276-279 | 4 directories, 7943 walked, none writable | runs3/p1.txt | agrees |
| MACHINES | 278 s, 682 s; times | runs3/c1.txt (aibox clock minus 8 h) | agree |
| 0b lines | 885 of 897; 840 of 852 | kept runs | from the run |
| README 83 | "41 x 2 (steps)" | yours (below) | not redone |

WF4b's figures marked "not checked" (86's 5.582; 445's 6.540 and 10.351) were not redone either: no file of mine holds them.

## G. Runs

All on aibox through the GF4R3 start gate. Desktop clock throughout; aibox's clock reads 8 h ahead.

1. **74eba82 tests**, 23:11:58 to 23:13:07: "Ran 130 tests", "FAILED (failures=13, errors=5)". All came from the editable sys.path entry and the Children scan; mended in 6c19ee4.
2. **6c19ee4 tests plus kit probe**, 23:15:02 to 23:17:06: "Ran 130 tests", "FAILED (failures=2)": the `--lower` last line carries the LOWER prefix (mended). Kit probe as in A.6.
3. **4c337d7**, 23:17:52 to 23:46:27 (B1226):
   - tests twice, "Ran 132 tests" / "OK" each time;
   - ngspice at `/foss/tools/bin/ngspice`, in `drwxr-xr-x root root`;
   - breaks `--only 48,49,55,57,60-85`: "28 of 30 breaks caught by an assertion, 1 only by an error or a vanished name, 1 missed (30 applied); baseline 132 of 132 tests passing twice", "breaks exit 1".
4. **5535f4e**, 23:48:07 to 00:33:03 (B1236; both bookings released 00:33:18):
   - tests twice, "Ran 132 tests" / "OK";
   - breaks `--only 60,61,62,63,64,65,66,80`: "8 of 8 breaks caught by an assertion, 0 only by an error or a vanished name, 0 missed (8 applied); baseline 132 of 132 tests passing twice", "breaks exit 0";
   - controls:
     - voice 00:00:27 and 00:16:30, exit 1;
     - late 00:00:28 (278 s) and 00:16:31, exit 1;
     - jumps 00:05:07 (682 s) and 00:21:14, exit 1;
     - each pair SAME under steady();
     - last lines `GATE F4: NOT PASSED`.
5. **Python directories probe**, 00:33:21 to 00:33:51: "directories walked: 7943 writable directories: 0 writable .py/.pth/.so/.pyc files: 0".

The ledger GF4.md has an entry for each.

**Handed to you:**
- **The whole harness** (85 breaks, estimated about 65 to 70 minutes at about 45 s a break), at c3d78cf:
  `OPENPHY_ENV_HOST=aibox python -I -B env/run -- python3 -I -B cells/rotator/gate/tests/breaks.py`
- **The verdict run** (about 65 minutes, an estimate), at c3d78cf:
  `OPENPHY_ENV_HOST=aibox python -I -B env/run -- python3 -I -B cells/rotator/gate/check.py --ideal-standin`
  No `--seed`, so it draws its own. It is expected to fail 3b.

## Unverified

- The whole harness on the final commit, and the verdict run.
- PATH narrowing after the generator: no test runs the simulator with a planted ngspice.
- Planting under `--long`.
- L39, a whole-period slip at D=1.
- gates/run's hash rule, taken from the brief.
- The `--lower` unexpected-error path prints "LOWER GATE F4: NOT PASSED". That existed before this round and was left as is.
- The `-v` name count in run 3 printed 51 lines, because test output is broken up by the fake generator. "Same names" rests on the harness's by-file baseline: 132 passed twice.

## For the lead only

- **W5, the code half:** `cells/rotator/gate/deck.py` line 71: `    if not lo <= x["w"] / ng <= hi:`
- **W2, the missing words:** `cells/rotator/gate/README.md` line 138: "`profile_test_slower.json` (the slow gate delay 1.5 times longer, a fiction), and requires the sizes to change." The old line 178, "sizes follow the profile", is now README 183, rewritten under B.
- **W9, first item:** `cells/rotator/gate/README.md` line 83: "roughly that times N / 852. The planned lengths are 55 periods x 1 instance (turn), 41 x 2 (steps) and 16.6 x 18"
- **Break R1:** `cells/rotator/gate/tests/test_verdict.py` line 522: `("mismatch_instances_per_divider", 3, "must be even")):` (it was line 425 before GF4R3's tests were added above it).
