Saved by the lead from WF2c's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WF2c is the verifier of gate F2 (the sampler's gate,
cells/sampler/gate/) after its third revision round, on a copy of the gate's branch the lead had planted
errors in. The key to the plants is key-WF2c.md; the score is in lead.md. The reading was made with the
lead's message of 22:19 asking for a table of figures. The report's "&lt;", "&gt;" and "&amp;" are as the
message carried them.

# WF2c report: gate F2 after its third revision round

I ran everything on aibox through the start gate with `--jobs 1`, one busy process at a time. There were four runs:

- **Run 1** (desktop 21:26 to 21:51)
- **Run 2** (21:51 to 22:00)
- **Run 3** (22:01 to 22:19)
- **Run 4** (22:21 to 22:23)

Run 3 started at 22:01. Its booking, B1207, was made at 22:03:46, so for those two minutes it ran unbooked; that was a slip of mine. Bookings B1194, B1203 and B1207 are all released. In both trees and in every run's output, `__pycache__` lists are empty.

All work files are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF2c\work\`:
- scripts: `a\wf2c_scripts\` and `b\wf2c_scripts\`
- outputs: `b\build\wf2c2\`, `a\build\wf2c3\` and `b\build\wf2c4\`
- my notes: `draft*.md`

## Findings, most serious first

**0. (Point 1, the departure in 5a; it comes first as the brief asks.) The departure is real, and the README states only part of it.**

README 186 states the departure: "A crossing missing because no decision was made before the next edge is a late decision". It also names the brief's rule it replaces.

What the code (`missing_crossings`, C 911-933) actually counts as "late" is wider than that sentence. It is any missing crossing unless one of two things holds:
- the deadline read is valid the right way, or
- a read is *fully* the wrong way.

I wrote every small control cycle's reads by hand in whole runs (run 2, `fake.txt` 2-36). 5a **PASSED** with all of these:
- S1 both outputs high
- S2 both low
- S3 both at mid-supply
- S4 oscillating
- S5 the wrong way at 0.2/0.9 V
- S5b the wrong way a hair inside each threshold
- S7b the wrong way 1 nV inside the thresholds
- S8b the right way 1 nV short of the levels with no crossing
- S11 hold read NaN with the deadline read invalid; `judge_resolve` reads the hold read only when the deadline read is valid, so the comment "judged already" at C 927 is untrue. This cannot be reached through `netlist.measures`, which refuses `nan`.
- S14 every decision made in time, then fallen back to mid by the deadline

5a **FAILED** with these: S6 (fully wrong), S7 (wrong exactly at the thresholds), S8 (right way at the thresholds, crossing missing), S9 (every crossing in time) and S12 (hold read fully wrong).

The PASS sentence is not checked cycle by cycle.
- In S10, 63 of 64 cycles are valid and in time and one is never made. The gate printed: "1 of 64 cycles are not valid at 333.3 ps and every decision comes late".
- C 1347 requires only that there are no other faults and that worst > td.
- The about note in `authority.json` says "every crossing finite and later than the line". The code does not check that.

What still holds:
- Every cycle counted "late" is a cycle that check 1 fails.
- The stretched-clock line (C 1359-1370) fails a sampler that never decides on the stretched clock.

So 5a still shows that an input below the smallest fails check 1. What it no longer proves is "by resolving late".

On the real passing stub (run 2, `sim_pass.txt`, ngspice with reads of the waveforms):
- All 32 small control cycles are truly late. At the deadline the outputs hold the previous decision at 0.93-0.94 V / -0.03 V, 30-40 mV short of valid, and they move after about 420 ps.
- 3 of the 32 complete both crossings at 655.5, 656.8 and 657.5 ps. That is inside the 666.7 ps period, so README 411's "none within its period" is not exact.
- With the tone off the result is the same: 8 of 16.

On `fail_half_gain` (run 2), all 32 control cycles hold the previous decision fully (1.10/0.01 V at the deadline, 1.07/0.00 V at the hold read) and never flip. 5a FAILs them as "made the wrong way". With the tone off it is the same (8 of 8), so the tone does not cause it.

The verdict turns on whether the old level sits 30 mV under 0.972 V (counted late, PASS) or at it (counted a fault, FAIL). S7 and S7b show that edge.

**1. The simulator is taken from PATH, and the parcel can put its own `ngspice` ahead of the kit's (run 3, `path.txt`).**
- `sim/spice.py:67` runs `["ngspice", "-b", "deck.spice"]` by name.
- In the image the user is uid 1000, and PATH[0] is `/headless/.local/bin`: "exists=False … absent but creatable: True". The real ngspice is at PATH[1], `/foss/tools/bin`.
- My hostile copy of the `pass` stub's generator created that directory and wrote an `ngspice` wrapper there. The wrapper logged its call, then exec'd the real one.
- The gate then ran that wrapper for its simulations: "the parcel's ngspice ran: -b deck.spice". Check 1 still passed, 9 of 9.
- A wrapper that rewrites the log could write any `g_...` value. I did not build a forged PASSED end to end; I showed that the parcel's program runs as the gate's simulator.
- README 313-314 says ngspice's binary and spinit "are not [hashed], and in the pinned image they are not writable by the user the gate runs as". That is true of the files. Which file runs, though, is decided by PATH, so that argument does not hold.

**2. The watch reads only the first 64 KiB of each file, and a change past that lets a later run in the same tree pass (run 4, `watch.txt`).**
- `own_marks` hashes `f.read(1 << 16)` (C 372). `check.py` is 87749 B and `tests/test_gate_f2.py` is 88391 B.
- Not seen: changes at byte 65536, at byte 76000, at the last byte, a line appended, and a change to a large added file past 64 KiB. Seen: a change at byte 0 and at byte 65535.
- A generator that rewrote `check.py`'s verdict lines past 64 KiB was not named in its own run. The next run of `fail_speaks` in the same tree then ended "0 passed, 2 failed … `GATE F2: PASSED`", exit 0.
- When the same edit is at the head, it is named ("changed cells/sampler/gate/check.py; no result of this run stands"). The edit stays in the tree, though, and the next `fail_speaks` run again printed PASSED.
- README 376 says "The gate hashes every file of its own directory", and README 384 says "the files of the gate's own directory are [seen]".
- What limits the harm: gates/run hashes whole files when it reads the registry (`gates/run:509`), before any control runs, so its next reading would refuse. A direct run of the gate does not.
- The tests do not cover this. Break W1 replaced the hash with a constant and none of the 125 tests failed (finding 7).

**3. `.pyc` files and `__pycache__` are not watched, and a planted one is imported by a later direct run (run 4).**
- A generator planted `__pycache__/bench.cpython-312.pyc`. The next `fail_speaks` run printed "PASS    4   PLANTED PYC / GATE F2: PASSED".
- Also not seen: an empty directory, a symlink to a directory, a name removed at the top, a top file changed in place, and `spec/targets.json` changed in place.
- A dangling symlink makes `own_marks` raise FileNotFoundError.
- `gates/run`'s `clear_bytecode` (`cleared()` at gates/run:795) and env/run's exclusions limit the harm. No README line states this exclusion; I found it only in `own_marks`' docstring.

**4. Nothing is killed when the generator times out (run 4).**
- With `generator_timeout_s` set to 5, the gate ended "FAIL 0a refused: the generator did not finish in 5 s … GATE F2: NOT PASSED".
- After that, a process the generator had left wrote "PASSED (written by a process the generator left, after the gate ended)" into the same output.
- At C 436-437, `subprocess.run` kills only its direct child, and `start_new_session` means the grandchildren survive.
- README 103 says: "a process of the parcel's still alive when the generator has exited is killed".
- A PASSED cannot be forged this way, because the exit code is 1 and gates/run checks both the exit code and the last line (804-814). The left process can, however, change the last line, which turns a NOT PASSED into no verdict.
- Under env/run the container ends when its bash ends (env/run 60-62).

**5. The README stub table carries a wrong figure.** README 411's 3 GHz row reads "0.979, 0.955, 0.954, 0.962". `controls/pass.txt:46` reads 0.926, and the writer's report :120 also has 0.926.

**6. A stated limit was dropped, and the line the writer cites does not hold it.**
- The before-README (334-335) read: "Kickback onto a neighbouring sampler on the same input: each instance has its own source; the four samplers of D4 sharing a pin are not run together."
- That text is absent from the tree's README; a Python search found nothing.
- The writer's report :42 says "stated, README line 349 'Kickback onto a neighbouring sampler'". README 349 reads: "- Kickback: each input through 50 ohm and through 1 kohm, no tone, at the middle of the range; the largest".
- The limit itself is still true: each instance has its own source.

**7. The tests are thin around 5a, the watch, check 4 and the settings (run 2, `breaks.txt`).**
- I made 24 breaks of my own. Every one applied, and 21 were missed by all 125 tests:
  - M1-M10: 5a and `missing_crossings`
  - W1 (own_marks a constant) and W2
  - C1-C3: check 4's line strict, report taken at the best phase, every check-4 tone held at 0 deg
  - A1-A4
  - P1 (`--jobs 0` accepted)
  - O1 (n rather than n−1 degrees)
- Caught: W3, W4 and O2.
- The writer's report :223 claims a hold-read case "low at 0.1 exactly". `test_hold_thresholds_at_equality` (1298) has no such case, and break M9, which makes that threshold strict, passes all tests.
- The README's testing paragraph (436-437) says "at each threshold at equality on both sides".

**8. The harness counts ERROR as caught.** `break_gate.py` matches `^(FAIL|ERROR)` (248), and its docstring rule 3 says "fails or errs". I remade the 17 WF2b breaks:
- Caught by assertion in the named test: 12 (J1, J2, J3, J5, F1, F2, F3, O1, S1, S2, D1, H1).
- R1 is caught only by an ERROR of its named test.
- For J4, O2, L1 and L2 my file cut the list of failing names. Run 1's harness says each was caught by its named test.
- My script's labels ("OTHER TEST ONLY") are wrong, because of how it matched test names. I classified them by hand.

**9. `-h` and `--help` print argparse's usage and exit 0 with no GATE line (run 3, `options.txt`).** So do the prefixes `--he` and `-h`. README 14 says the last line is PASSED or NOT PASSED. README 104 says every line goes through `out()`.

**10. Abbreviations and odd numbers are accepted (run 2, run 3).**
- Argparse prefixes are accepted: `--tone` becomes `--tone-off`, `--set` becomes `--settling`, `--dr` becomes `--draw`.
- `--draw 1_000` and full-width digits ("１２") are accepted and the run PASSED.
- A repeated `--only` takes the last one: `--only 0 --only 0,1,2,3,4,5,6` gives PASSED.
- `--jobs 0` and `--jobs -3` are refused (exit 1).
- None of these can make a failing sampler pass.

**11. Minor text errors.**
- README 186 says "with that side's inputs". The fast control uses both sides (`control_values` C 782-786: xn−dc and xp+dc).
- The writer's report :91 says "`deck_control` … uses that side's balance point and sign". Only the stretched part does.
- The writer's report :209 cites "README lines 21–23". That text is now at 24-26.
- The writer's report :174 gives fail_small_pair 1004 s. The kept run says 1003 s.

**12. Minor settings findings (run 2, every authority end fed to a whole run).**
- The relation valid_low < valid_high can never fire: [0.6,1) against (0,0.4].
- The chi² table holds only n = 40. `seed_count 1 × instances 40` PASSED.
- `locked_phases_deg [0]` and `[0,0,0,0]` PASSED, so check 4 can run at one phase.
- Every other end failed closed or passed as its range allows.
- There is no limit on the whole run's time.
- These are stated nowhere: a response that dips between DC and 3 GHz, ageing and reliability, and a name removed at the top.

**13. The generator could open fd 1 and fd 2 of three processes above the gate.** It could not open the gate's own; that was refused because the gate is closed by `prctl`. The written lines did not appear in the gate's output or in env/run's stream. I did not find where they went.

Not findings:
- The `pwl_input` settle default: every caller passes `su.step`.
- The WF2b ramp is mended.
- No module is first imported after the generator, at `--jobs 1` and `--jobs 2`.
- The stdlib, platstdlib and purelib directories are not writable.

## Limits

Each item ends "stated at", with the README's (R) words, or "a finding". C is `check.py`.

| # | Limit (my own list, written before I read the README's) | Ended |
|---|---|---|
| L1 | Slow corner only | stated at R 303: "Corners: only the profile's slow corner (ss, 1.08 V, 125 C) is run" |
| L2 | One kit; the default profile absent | stated at R 307: "the allow-list admits only the four `sg13_*` transistor models"; R 24: "names `profiles/ihp-sg13g2.json`, which does not exist until parcel A delivers it" |
| L3 | Ideal supply | stated at R 315: "The sampler's supply: ideal." |
| L4 | One temperature, one supply | stated at R 303-304: "other supplies and other temperatures are not" |
| L5 | Checks 3, 4, 5a and the fit at mid common mode only | stated at R 332: "the control 5a run at its middle only" |
| L6 | The common-mode range is the parcel's | stated at R 332-333: "The range itself is the parcel's to declare." |
| L7 | Tone phases between those run | stated at R 325: "gaps of up to 25.2 deg at 1.5 GHz"; R 351: "(argued, not swept, as in check 3" |
| L8 | Tone applied at the pins | stated at R 322-324: "The gate applies the tone at the sampler's own pins at its full 150 mVpp" |
| L9 | Balance point, ladder, fit and stretched line with no tone | stated at R 364: "the balance point found with no tone"; R 186: "On the stretched clock, no tone" |
| L10 | Eye height from the 5 Gb/s row | stated at R 162-163: "there is no 6 Gb/s entry" |
| L11 | `--settling` gives a report only | stated at R 38-40: "`GATE F2: no verdict (--settling, a LOWER line)`" |
| L12 | Ideal clock | stated at R 316: "the clock has no jitter" |
| L13 | Ideal input sources | stated at R 317-318: "the inputs are ideal voltage sources at the pins" |
| L14 | Reference load | stated at R 320: "the load is four reference inverters and nothing for wiring." |
| L15 | No noise figure | stated at R 300: "Noise of any kind … no figure (check 6)" |
| L16 | Metastability at 18.71 mV only | stated at R 339-341: "A sampler slower at an input in between is not seen." |
| L17 | tau not held; fit quality not judged | stated at R 397: "held by no line, and the fit is not checked for quality." |
| L18 | 40 instances, a statistical bound | stated at R 334: "Offset statistics: 40 instances." |
| L19 | The kit's mismatch model is trusted | stated at R 311: "the gate trusts the kit's transistor and mismatch models" |
| L20 | 3 GHz read at one frequency | stated in part at R 351: "one reading of four"; a dip below 3 GHz: a finding (minor) |
| L21 | Power and kickback not held | stated at R 187: "Reported, no line" |
| L22 | 5a does not show where check 1 starts to fail | stated at R 191-192: "it does not show where check 1 starts to fail" |
| L23 | What 5a counts as late | stated in part at R 186: "A crossing missing because no decision was made before the next edge is a late decision"; stuck, oscillating, wrong-way-short-of-the-levels and the S10 case: a finding (finding 0) |
| L24 | 5a's input is placed from a balance point found with no tone | stated at R 363-364 |
| L26 | Schematic only | stated at R 320: "Layout: schematic only" |
| L27 | Ageing, reliability, ESD | a finding (minor) |
| L28 | 0d is weak | stated at R 386: "only \"at least one size changes when the gate delays double\" (0d)" |
| L29 | The watch reads 64 KiB of each file | a finding (finding 2): R 376 says "hashes every file" |
| L30 | `.pyc` and `__pycache__` not watched | a finding (finding 3) |
| L31 | At the top, only added names are seen | stated in part at R 383-384: "A change at the top that replaces a file without adding a name is not seen either"; a name removed at the top: a finding (minor) |
| L32 | A change made and undone between the marks | a finding (minor) |
| L33 | An empty directory, or a symlink to a directory, added | a finding (minor, run 4) |
| L34 | Writes come back through env/run | stated at R 381-383: "it is an input of later runs" |
| L35 | Which ngspice runs is decided by PATH, and the parcel can write ahead of the kit's | a finding (finding 1); R 313-314 argues the opposite |
| L36 | A process left after a generator timeout | a finding (finding 4): R 103 "is killed" |
| L37 | Resolved means both outputs past 0.9/0.1 | stated at R 182 (check 1's row) |
| L38 | The hold read is taken at one instant | stated at R 342-343: "A glitch between those two instants that recovers is not seen" |
| L39 | One pattern | stated at R 337: "memory is tested one cycle back" |
| before R 334-335 | Kickback onto a neighbouring sampler | a finding (finding 6) |

Each line the writer's limits table (claims\GF2R3-report.md 26-73) cites holds the words it cites, except one. :42 cites "README line 349 'Kickback onto a neighbouring sampler'", and line 349 reads "- Kickback: each input through 50 ohm and through 1 kohm, no tone, at the middle of the range; the largest".

## Figures

Each figure stands in a README paragraph the round changed (I diffed the README against `before\gate-7c52555`: 86 lines changed, 185 numbers) or is cited by the writer's reports.

| Where | As written | Source | My value |
|---|---|---|---|
| R 20 | 867 s | controls/pass.txt "21 passed, 0 failed; in 867 s" | 867 ✓ |
| R 185 | 10 mV, 3 GHz, 0.7071, four phases | authority amplitude_mv 10.0, minus_3db 0.7071, locked [0,90,180,270] | ✓ |
| R 186 | 1 tau; 0.5; a quarter of tau | taus_after_line 1.0; fallback_of_smallest 0.5; agree_within 0.25 | ✓ |
| R 186, 411 | 1.584 mV | fit arithmetic (sim_pass dc 1.58433) | ✓ |
| R 260 | 1e-6 mV | offset.same_within_mv 1e-06 | ✓ |
| R 283 | 10 ps step | C `step=10.0` (6 places) | ✓ |
| R 349 | 50 ohm, 1 kohm | kickback.source_ohm [50, 1000] | ✓ |
| R 365 | 1.6 to 2.9 mV | kept 1.584 / 1.714 / 2.872 | ✓ |
| R 411 | 21 of 21; 281.7/254.3/287.3/249.2; 18.71; 296.9/305.5; 24.55-35.05; 254/262 uW | pass.txt 12-31 | ✓ |
| R 411 | 0.979, 0.955, 0.954, **0.962** | pass.txt:46 | **0.926 ✗** |
| R 411 | 438.0 against 456.5 | pass.txt 5a line; my sim | 438.0 / 456.5 ✓ |
| R 411 | "none within its period" | my sim of the same deck | 3 of 32 within (655.5-657.5 ps) ✗ |
| R 412 | 13/8; 350.6/377.8; 377.9/404.8; 1.714; 605.6/719.5 | fail_half_gain.txt; my sim; my run 3 | ✓ |
| R 413 | 8/13; 45.47-49.48; 0.683/0.659/0.299/0.839; 2.872 | fail_small_pair.txt; by hand 2.873 | ✓ |
| R 447 | 101 breaks | my run 1 "101 of 101" | ✓ |
| R 452 | 125 tests twice | my run 1 | ✓ |
| R 17 | exit 1 on a refused command line | run 2 options | ✓ (`-h` exits 0: finding 9) |
| Writer :120 | 0.926 | pass.txt:46 | ✓ |
| Writer :174 | 1004 s | fail_small_pair.txt | 1003 ✗ |
| Writer :209 | README 21-23 | README | 24-26 ✗ |
| Writer :193-205 | pass_lines_sha256 | my computation | matches ✓ |
| Hand | check 2 final inputs 9.35 / 12.02 mV; aperture at 0.926 | kept; arithmetic | ✓ (71.6 against 71.5 kept) |

## The 9 common points and the 10 points of my brief

What I ran and what I only read:

- **Point 1 (5a's departure).** Read: C 856-933 and C 1300-1373, R 186, the about note. Ran: 15 written-down scenarios as whole runs, 9 direct calls of `missing_crossings`, and 2 ngspice decks with reads of the waveforms (pass and fail_half_gain), each with the tone and without (64 + 64 + 16 + 16 cycles).
- **Point 2 (the rest of 5a).** Redid three kept runs by hand: all match. The tie: exact, and ±1e-12 ps; the stubs' two fits are identical, so the tie rule decides on every stub run. The fallbacks at dc = 0 and dc = A: not tried (the writer says the same).
- **Point 3 (the watch).** Ran 23 file changes against `own_marks`, 3 whole hostile-generator runs (tail, head, pyc), the /proc injection, the left process, the symlink start and the PATH probe.
- **Point 4 (check 4).** Read `deck_bandwidth` and the `--tone-off` ending; redid the aperture. Broke it 3 ways; all 3 were missed by the tests.
- **Point 5 (settings).** Fed 108 authority ends and 15 relations to whole runs; checked `same_within` at q in 4 cases and `offset_figure` in 7 cases.
- **Point 6 (tests and harness).** Ran 125 tests twice with the same names, and the harness once (101/101). Ran 24 breaks of my own and the 17 WF2b breaks again.
- **Point 7 (kept runs).** `pass`, `fail_speaks` and `fail_half_gain` are each steady-equal to their kept runs (49, 11 and 49 lines). `fail_small_pair` I did not rerun.
- **Point 8 (limits).** The table above, and the writer's cited lines (1 wrong).
- **Point 9 (what prints PASSED).** 28 option sets with canned figures, 10 more as processes, 3 default or missing-profile commands. Only the full check list and ordinary option values print PASSED.
- **Point 10 (text).** 6 text errors, listed under findings 5, 6, 9 and 11.

Common points:
1. Non-finite values: read, and probed with S11 and direct calls.
2. Values: 59 authority keys at their ends.
3. Lines read whole: read only.
4. Kept runs and the registry entry: pass_lines_sha256 matches. My gate hash is `18b65f5ec2794ac9…cea4` over 17 files; the writer's was taken out of my copy.
5. Children run as `python3 -I -B`: read. ngspice is found by PATH (finding 1).
6. Tests: ran.
7. Errors: ran the default command, a missing profile and a timeout.
8. Text: see point 10.
9. Reach: late imports, /proc, the left process, pyc, the 64 KiB tail, uid and PATH, all ran.

Times and load:
- Run 1: pass 805 s (load about 7-14); harness 616 s (load 11); tests 31 s ×2 (load 13-14).
- Run 2: breaks 268 s (load 11.7).
- Run 3: fail_half_gain 902 s (load 10.6).
- Run 4: watch 56 s (load 9.2).

## Functions probed

| Function | Inputs tried |
|---|---|
| `missing_crossings` | both reads mid; deadline or hold fully wrong; wrong exactly at the levels; right exactly at the levels; deadline NaN; hold NaN, inf or absent |
| 5a block | S1-S14 (above) |
| 5a side | exact tie; ±1e-12 ps |
| `own_marks` / `own_changes` / `finish` | 23 changes (bytes 0, 65535, 65536, 76000, last byte, appended line, large file, removed file, renamed file, empty dir, pyc ×2, symlinks ×3, top added, top removed, top changed in place, `spec/` changed, a file replaced by a dir) |
| `run_generator` | 5 s timeout with a grandchild left behind |
| `close_path` | started through 2 symlinks |
| `spice.run` | the parcel's `ngspice` placed ahead in PATH |
| `auth_faults` + `main` | 108 ends, 15 relations |
| `offset_figure` / same_within | 11 cases |
| Parser / `main` | 38 argv sets, including `-h`, `--he` and prefixes |

## Tests read, each list of cases beside its rule

| Test | Code's rule | Cases | Missing |
|---|---|---|---|
| hold_thresholds_at_equality (1298) | hhi ≥ 0.9 Vdd and hlo ≤ 0.1 Vdd | high at 0.9; 1 nV under; at the low level; low 1 nV over | **low at 0.1 exactly** (claimed; M9 is missed) |
| deadline_thresholds_at_equality (1309) | same, at the deadline | positive cycle at each threshold and 1 nV past | negative cycles |
| 5a_agreement_on_both_sides (1349) | \|t1−pred\| ≤ 0.25 tau | ±0.2, ±0.3 tau | 0.25 exactly (M5 missed) |
| 5a_a_decision_not_made…wrong_way (1406) | `missing_crossings` | unresolved passes; hold read wrong fails | wrong at the deadline (M1), at equality (M3), short of the levels, stuck, S10 |
| 5a_falls_back… (1380, 1389) | dc ≤ 0 or dc ≥ A | one each | dc = 0 and dc = A exactly (M6 missed) |
| 5a_passes_only_by_a_late_decision (1394) | other / NaN / in time give FAIL | nan, missing-while-valid, hold, in_time | the "before" kind (M10 missed) |
| own_changes_are_named (1667) | dict comparison | hand-made dicts | `own_marks` on a changed file (W1 missed) |
| hostile_generator (1650) | added names | 39 names | content changes, tail, pyc |
| options_not_whole_numbers (1499) | refusal | 1.5, abc, x | `--jobs 0` (P1 missed), `-h` |
| values_held_to_one_another (1572) | relations | 3 | valid_low/high (cannot fire), ladder length (A2 missed) |

## What I did not check

- `fail_small_pair`: not rerun.
- A forged PASSED built end to end through a fake ngspice.
- Where the /proc writes landed.
- Whether env/run brings `__pycache__` back.
- The fallbacks at exact equality in whole ngspice runs.
- README 21-22 (1115, 828 and 918-972 s), 167-168 (87 s and 23 s), 355 (25 mV), 413's 0.125 width, 0.957 and 0.667 (GF2R2's kept runs, not in my folder), 418 (run B's times), 444 (39 modules), 452 (10m51s), 453-455 (97 of 98, 95, 68, 67), and R 412-413's phase counts ("two phases", "three phases"), which I did not count.
- Checks 3, 4 and 6 in ngspice beyond the kept runs.
- `--settling` in a real run.
