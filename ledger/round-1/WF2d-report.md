Saved by the lead from WF2d's last message of 2026-12-11 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WF2d is the verifier of gate F2 (the sampler's gate,
cells/sampler/gate/) after its fourth revision round (GF2R4), on a copy of the gate's branch the lead had
planted errors in. The key to the plants is key-WF2d.md (its hash stood in lead.md before the planting); the
score is in lead.md. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WF2d report: gate F2 after its fourth revision round

Gate F2 is not ready to enter. The worst problem is that a process the generator leaves behind can print `GATE F2: PASSED` after the gate's last line; I ran it, and the README and the writer's report both say this cannot happen. The kept runs and the writer's harness count do repeat exactly.

**Timing.** I wrote `work\my-limits.md` at 03:14:04 by its file time, then opened the README between 03:14:04 and 03:15:06 (the next `date`). I checked the README against my list afterwards.

**Runs.** Every run went to aibox through the start gate under WF2d, one at a time, all booked as OpenPHY/WF2d and released at once:
- **Run A** (B1300): the tests twice and the harness, released 03:42.
- **Run B** (B1312): probes, stand-ins and 16 breaks of my own, released 03:54:23.
- **Run C** (B1316): the hashes and three controls, released 04:25:10.

The container's clock reads UTC, seven hours ahead of the desktop. The loads in the tables are 1-minute loadavg; the container has nproc 1.

## Findings, most serious first

**F1 (point 1's answer): what 5a's first line refuses that check 1 passes.**

The wrong-decision rule never refuses a sampler on its own. My probe (a) ran the rule's two conditions on cycle 1 and cycle 3, at each read, fully wrong, at the thresholds and a hair inside:
- When the previous cycle was valid, every case gives PASS (counted "never").
- When the previous cycle was not valid, the wrong decision is always named beside "a full-swing cycle not valid at the deadline", which fails anyway.
- R 391–393 hints at this ("arises only on a full-swing cycle, which fails when not valid whatever it shows"). R 202 still lists it as a FAIL by name.

What the first line does refuse:
1. **k = 0:** every control cycle in time. Probe (d): `FAIL(k=0)`.
2. **Faults only at the control's input:**
   - made in time and not held, at 333.299 / 333.2999990 / 333.3 ps; 333.300001 ps and later count as "later";
   - valid at the deadline and not held;
   - a crossing missing though the decision stands;
   - a NaN or absent read at either read.
3. **An honest sampler with a systematic offset larger than d_c. This one is not stated anywhere.** "Small" cycles are chosen by the sign of the absolute input against the previous cycle (C 1005). A control input `x_n - d_c` with the same sign as the preceding full swing is judged as a full-swing cycle, so a sampler that decides correctly against its own balance point fails it.
   - Probe (d): "x_n - d_c = +0.8 mV ... the sampler decides negative" gives FAIL, "a full-swing cycle not valid at the deadline", 16 times.
   - The ladder uses the same sign rule (C 718), so such a sampler usually does not even reach the first line.
   - **Run B, offset stand-in** (in1 4 % wider, so balance point −3.1074 / −3.8045 mV; `--only 1,5`, exit 1 in 70 s, load 13.26):
     - check 1 PASS in all four cases (287.3 / 255.7 / 297.5 / 253.2 ps);
     - then "positive side: too few of the ladder's inputs resolved to fit (3.2 mV 397.7 ps, 1.6 mV none, ... none)";
     - then `FAIL 5a control not run: there is no regeneration fit` and `GATE F2: NOT PASSED`.
   - A 3.1 mV offset is far inside the 45 mV line (`spec/targets.json` 403), so this refuses a sampler that meets every line. My Python search of the README for "sign of", "too few", "no regeneration fit", "systematic" and "balance point beyond" finds no statement of it.

The second line, by reading C 1468–1527:
- In the fit case the prediction is t_d + tau, so the band is t_d + 0.75 tau to t_d + 1.25 tau. A sampler that resolves d_c in time on the stretched clock is outside the band and fails, so the first line's k = 0 case is backed twice.
- In the two fallback cases the band is not held to lie after the deadline.
- Break WF2d-5 (band also accepting `t1 > tA`) was caught by its named test.

On wording: "every one of the N small-input cycles is late" is printed when every small cycle is not valid, including cycles counted "never". Probe (c) shows "later 0 never 32 → every one ... late"; the kept fail_half_gain run also has 0 later and 32 never. R 202 says it is printed "only when every one is" late, while the same row separates "later" from "had not by the next edge". The README claims more than the code does here.

**F2: a process the generator leaves can write `GATE F2: PASSED` after the gate's last line.** Run B, survivor probe, inside the container only:
- What happens:
  - Generator run 1 forks S, which calls setsid and stops itself (state T).
  - `alive()` (C 434) counts only R, S and D, so S is neither found nor killed.
  - S is then in generator run 2's `before` set, so run 2's end_processes never looks at it, and run 2 sends it SIGCONT.
- S's trace: "run 2 found S 173 in state T and sends SIGCONT", "S 173 runs ...; gate gone", "S wrote into /proc/170/fd/1".
- Opening that descriptor for writing truncated the run's output file. `gate_survivor.txt` now holds only `GATE F2: PASSED <- WF2d probe: ...` and the wrapper's own last line; every line of the gate is gone.
- S was gone at the end (its recorded PID was checked).

This refutes:
- R 112–113: "So nothing of the generator's runs after its run, and nothing of it can write into the gate's output after the gate's last line";
- R 443–444: "such a write can only come before the gate's next line and never after its last";
- the writer's C 203: "Every process of the generator's is dead before `run_generator` returns".

Under a pipe, S's line would land after the gate's last line, and the registry reads only the last line.

**F3: the gate can end without a `GATE F2:` line, or never end.** All in Run B, inside the container:
- **SIGINT from the generator:** a traceback ending `KeyboardInterrupt`, exit 130, no GATE line. `entry` catches only `Exception`. This refutes R 15 ("no traceback is printed") and R 22 ("Every way the gate ends, its last line is a `GATE F2:` line").
- **SIGSTOP:** the gate was held until my 90 s limit killed it (exit 137, no GATE line).
- **A FIFO as `sampler.spice`:** blocked, killed at 90 s (exit 137).
- **A FIFO at the tree's top:** blocked after 0d at the closing watch, killed at 90 s.
- **A FIFO under `spec/`:** `own_marks` did not return in 20 s.

R 458 states there is no whole-run time limit, but nothing states that the parcel can block the gate for ever. My Python search finds no "FIFO", "named pipe" or "blocks". R 413–415 says links are "never followed or opened", but a FIFO is opened.

**F4: the watch misses replacements at the top and links on its bases.** Run B, `probe_watch`; each change below gave "NOTHING NAMED":
- the top's `tools/` replaced by a link to an identical copy;
- the top's `tools/` replaced by a file;
- the top's `README.md` replaced by a directory;
- the base `sim/` replaced by a link to an identical copy;
- `cells/` (the gate's parent) replaced by a link to an identical copy;
- a file's mode changed, nothing else;
- a file's times changed, nothing else;
- a change under `env/` (this one is stated at R 424).

R 412–416 says each link is marked "by where it points ... never followed or opened" and "lists the names at the top". None of the bulleted cases is stated. The cause is that `own_changes` drops names without "/", and the walk follows its bases.

Two more results:
- The `link_top` gate run ended `part run (0), no pass given`, exit 1, with no watch line.
- A mode-000 file under `sim/` makes `own_marks` raise PermissionError.

These were named correctly:
- files of 1 MiB, 1 MiB + 1 and 3 MiB changed at the last byte;
- an empty file added, then given a byte;
- a file replaced by a directory, and a directory by a file;
- a link changed in place, removed, and made to point at itself (this confirms what the writer only believed, at its line 490);
- a name that is not UTF-8;
- additions under `spec/` and at the top.

**F5: the text overclaims in five places.**
- **R 427–429** says "`gates/run` hashes whole files before it runs any gate, so a changed gate or input is seen there". On this branch `gate_hash` covers the gate directory and `pass_lines`, not `sim/` or the rest of `spec/`. The FAIL line's sentence has the same problem (C 1615).
- **R 108** ("its output read by the gate") and **R 439–440** ("standard output and error are a pipe the gate reads") are stale. The output goes to `out.stdout.txt` and is never parsed (C 509–512).
- **A weakened limit.** `before\`'s README said "Only the kit's ngspice directory is hashed...; ngspice's own files (its binary and spinit) are not". The tree drops this, and it is still true (`kit_paths`, C 492–498).
- **R 413–415** ("never followed or opened") is untrue for FIFOs and for linked bases (F3, F4).
- **R 202** on "every one ... late" (F1).

**F6: the round's code has test gaps.** My 16 breaks (Run B, exit 1 in 224 s, load 12.26): baseline 153 tests, 153 passed, same names twice. 3 caught by their named test's own assertion, 1 caught only by others, 12 missed. Each missed break below is a code change no test fails on:

| # | Break | Result |
|---|---|---|
| WF2d-1 | `tc < su.td` instead of `<=` | missed: no case at the deadline exactly |
| WF2d-2 | "every one" printed when invalid ≥ small − 1 | missed: no 31-of-32 case |
| WF2d-3 | not held judged on small cycles only | named test passes; caught by `ThirdRound.test_5a_passes_only_by_a_late_decision` |
| WF2d-4 | made in time judged by `min(th, tl)` | missed |
| WF2d-5 | band also accepts `t1 > tA` | caught by its named test |
| WF2d-6 | the watch hashes the first MiB only | missed: T 1888 uses 102400 bytes |
| WF2d-7 | links at the top not marked | missed |
| WF2d-8 | a link marked "link", not its target | missed |
| WF2d-9 | one round of killing, not 50 | missed |
| WF2d-10 | `found = set()` (the writer's taken-out break) | missed |
| WF2d-11 | `start_new_session=False` | missed: R 108 "its own session" is held by nothing |
| WF2d-12 | `--jobs` given twice taken | missed |
| WF2d-13 | the last digit of a number held by `isdigit` | missed (`--draw 5٣`) |
| WF2d-14 | `n_off % 40` | missed: T 2038 has no 80 or 120 case |
| WF2d-15 | a pair with v0 ≤ v1 | caught by its named test |
| WF2d-16 | harness: stray stderr in `place_control` | caught by its named test (see point 6) |

On WF2d-10: nothing holds the pre-kill recording now. The "exit" case passes because killpg's victims are still seen in the loop. Whether `found` is recorded before or after the kill is a race, so "cannot be told from the code" is about right, but it is untested.

**F7: settings take values the README does not describe.**
- Locked phases [0, 0.001, 0.002, 0.003] are taken. They are held distinct, not spread; R 139 says only "all different".
- `tone.offsets_deg.6g0` [0, 0, 0, 0] is taken, though R 245 says "four phase offsets".
- `clock.verdict_rate` 'nosuch' is taken by the settings check and stopped only at run time by `rate_clock_ghz` (C 330–332). That ends on a FAIL line, so it is not a pass.
- 40 and "at least four" are numbers typed in the code, but both are stated (R 136–139).

**F8: smaller points.**
- `alive()` treats state t (traced) and T as dead, which is the root of F2.
- A recycled PID in `before` is never looked at.
- The output file has no size limit (read, not probed).

## Limits table

I opened the README lines by script. Q means the README's words.

| # | Item from my list (code) | Where |
|---|---|---|
| 1 | A small cycle fully wrong after a valid cycle is counted "never" | stated at R 390: Q "all three are counted as not moved yet, and none fails" |
| 2 | Wrong-decision fault never decides alone | stated weakly at R 391–393: Q "arises only on a full-swing cycle, which fails when not valid whatever it shows"; R 202 still calls it a FAIL: a finding (F1) |
| 3 | Mid-supply at both reads counted "never" | stated at R 400: Q "stuck both high, both low or at mid-supply ... reads as not moved yet" |
| 4 | Late crossings, then falling back before the hold read, counted "later" | a finding: probe (b) "both crossings late (400 ps), then fully wrong at the hold read → PASS"; R 399–401 states wandering only as Q "wandering that crosses both levels after the deadline reads as late" (partial) |
| 5 | A glitch through both levels after the deadline counts as "later" | stated at R 401 (same words) |
| 6 | One output stuck counts as "never" | a finding: probe (c) "outp stuck high ... PASS"; no README words (search "one output" finds only R 506/508, the tests) |
| 7 | k = 1 of 64 passes | stated at R 202: Q "k (at least 1)" |
| 8 | "every one ... late" includes "never" | a finding (F1) |
| 9 | Sign rule on small cycles | a finding (F1) |
| 10 | 5a at mid common mode only | stated at R 202: Q "at the middle of the range" |
| 11 | One input only | stated at R 210: Q "it does not show where check 1 starts to fail" |
| 12 | One side only | stated at R 210–211: Q "nor anything of the better side" |
| 13 | No tone on the stretched clock | stated at R 202: Q "On the stretched clock, no tone" |
| 14 | Only crossing times asked on the stretched clock | a finding: no README words on validity or hold reads there |
| 15 | Band t_d + 0.75 to 1.25 tau; fallback band not held after the deadline | first half stated at R 202: Q "within a quarter of tau, early or late"; the fallback half is a finding |
| 16 | Residual reported, not held | stated at R 216: Q "The agreement line of 5a holds the fit only at the control's input" |
| 17 | The ladder's sign rule removes rungs, giving no fit | a finding (F1, Run B) |
| 18 | Only gate directory, spec, sim and top files hashed | stated at R 423–425: Q "anything outside those places, such as `env/`" |
| 19 | Replacements at the top unseen | a finding (F4) |
| 20 | Bases and parents as links followed | a finding (F4); R 414–415 says Q "never followed" |
| 21 | Mode and times unseen | a finding: no README words (Python search) |
| 22 | Change made and undone | stated at R 422–423: Q "a change made and undone between its two marks" |
| 23 | Change after the final mark | a finding: not stated |
| 24 | FIFO blocks the watch | a finding (F3) |
| 25 | Unreadable file raises | a finding: not stated |
| 26 | `build/` not watched | stated at R 425: Q "anything under `build/` outside the generator's own output directory" (the output directory itself is not stated) |
| 27 | PID window: another process blamed; a recycled PID | a finding: R 109 says only Q "every process that appeared while it ran" |
| 28 | Stopped, traced or zombie not "alive" | a finding (F2) |
| 29 | After 50 rounds, not shown dead | a finding: not stated |
| 30 | `sampler.*` as a FIFO blocks | a finding (F3) |
| 31 | Signals: SIGINT, SIGSTOP, SIGKILL | a finding (F3); R 15 and R 22 say the opposite |
| 32 | Writes through `/proc/<pid>/fd/1` above the gate | stated at R 441–445 for lines among the gate's; after the last line, a finding (F2) |
| 33 | Output file unbounded | a finding: not stated (read only) |
| 34 | `--only` with all checks is a whole run | stated at R 22: Q "`--only 0,1` runs some checks and gives no pass" (only the first half) |
| 35 | Default profile absent | stated at R 29: Q "does not exist until parcel A delivers it" |
| 36 | 40 and four typed in the code | stated at R 136–139: Q "equal to 40, the only count the table of chi-squared beside it holds"; Q "at least four phases, all different" |
| 37 | Phases distinct, not spread | a finding (F7) |
| 38 | Rate caught only at run time | a finding (minor; ends on a FAIL) |
| 39 | No relation between the hold read and the deadline | a finding: R 259 gives the value only |
| 40 | Check 6 reports only | stated at R 203: Q "Reported, no line" |
| 41 | tau not held | stated at R 468 (writer's item 13): Q "held by no line" |
| 42 | Check 2's final input extrapolated | stated at R 199: Q "(or marked extrapolated)" |
| — | ngspice binary and spinit not hashed | a finding: dropped from `before\` (F5) |

**The writer's 41 items (lines 24–64) and WF2c's list (lines 72–83).** At the lines I printed for 5a, the watch, the processes and the text, the quoted words are present (R 202, 207–219, 385–405, 408–430, 439–446). Three of those cited lines claim more than the code does: R 412–416 / R 413 (F4, F3), R 439–445 (F2) and R 427 (F5).

## Per point

**Common brief:**
1. **Non-finite values:** NaN or absent at each read is named (probe a: 16 cases). Probes covered all members.
2. **Values:** see F7. The settings probe took 39 values; refusals name the key.
3. **Lines:** read, not probed this round.
4. **Kept runs (Run C, from mktemp copies, `--draw 1 --jobs 1`)**, compared under `steady()` with my desktop script `cmpC.py`:
   - fail_speaks: 11 of 11 lines the same, 0 s;
   - pass: 49 of 49 the same, 998 s, load 9.15;
   - fail_half_gain: 49 of 49 the same, 814 s, load 5.55.
   - `pass_lines_hash` ea01c0c8… matches the proposed entry. My `gate_hash` is b647768c83654383a54450a79b95b235c7254f6f0551003d93f16f332b03342d; the entry's value was masked in my copy, so I could not compare it.
5. **Children:** no `__pycache__` after either test run (Run A). The `find` in Run C printed nothing either.
6. **Tests and harness (Run A):** tests run twice, 153 OK both times, same names. Harness exit 0 in 1713 s at load about 12.5, printing "145 of 145 breaks caught by the named test's own assertion; 0 ...; 0 missed", which matches the writer. My own breaks are in F6.
7. **Unexpected errors:** the parse probe found no command line without a GATE line. The exceptions are signals and FIFOs (F3).
8. **Text and figures:** see F5 and the figures table.
9. **What the parcel can reach:** F2, F3 and F4. Modules loaded late: read only. The gate prints "sys.path: 3 entries ... taken off" (seen in Run B's output).

**My brief:**
1. 5a: see F1 and probes (a)–(d).
2. The watch: see F4.
3. Processes: see F2, F3 and WF2d-9 to 11.
4. **Command line:** 41 command lines, each exit 1 with `GATE F2: NOT PASSED` last. No check spoke where refused. `--only 0,0` and `--only ' 0, 1,...'` are taken.
5. Settings: see F7.
6. Tests and harness: see F6 and the tables.
7. Kept runs: see common point 4.
8. Limits: see the table above.
9. **What can print PASSED:** no option or pair did (parse probe). F2's survivor writes the text itself. The default command's profile is absent (R 29).
10. Text: see F5 and the figures.

## Table: functions probed

| Function | Inputs tried |
|---|---|
| `control_cycles` | 76 written cases, all listed in `probe_cc.txt`:<br>(a) cycles 1 and 3, previous valid or not, fully wrong / at the thresholds / a hair inside, at the deadline, hold and both, NaN or absent in each of 8 reads and the previous cycle's 2 reads;<br>(b) crossings at 333.299 / 333.2999990 / 333.3 / 333.300001 / 333.301 / 333.31 ps, one crossing absent, late then wrong, late then mid;<br>(c) both high, both low, stuck after cycle 0, mid-supply, previous decision, one output stuck, wrong then right with no crossing, late crossings, late then back;<br>(d) k = 0, 31 of 32, n = 72 pattern, balance point beyond d_c |
| `auth_faults` | 39 values in `probe_settings.txt`, at each bound and each side |
| `mark_of`, `own_marks`, `own_changes` | 25 changes in `probe_watch.txt` |
| `options`, `whole_number` | 41 command lines in `probe_parse.txt` |
| `run_generator`, `end_processes`, `alive` | survivor (fork, setsid, SIGSTOP, SIGCONT), SIGINT, SIGSTOP of the gate, FIFO output, FIFO and link at the top |
| check 1 and 5a on a real netlist | offset stand-in, `--only 1,5` |

## Table: tests read, cases beside the code's rule

| Test | Cases | Rule member with no case |
|---|---|---|
| T 1754, made in time | 300.0, 333.29 (fault); 333.31, 400, 650 (later) | tc = td exactly; one crossing early and one late (WF2d-1 and 4) |
| `test_5a_with_one_cycle_late...` | 1 of 64 | invalid = small − 1 (WF2d-2) |
| `test_cc_other_faults` | not held on small cycles | not held on a full-swing cycle (WF2d-3) |
| T 1888, whole-file watch | 102400 B at byte 0, 76000, last, appended | over 1 MiB (WF2d-6) |
| T 1912, watch names | `.pyc`, empty directory, top file, spec, removal, link to a directory, dangling link | top-level link; link retargeted; top replaced by a file or directory; base as a link (WF2d-7, 8, F4) |
| T 1980, processes | exit, setsid, SIGKILL, timeout | stopped child; fork faster than a scan; no new session (WF2d-9 to 11, F2) |
| T 2010, command line | `-h`, `--help`, `--he`, `--tone`, `--set`, `--dr`, `1_000`, `１２`, `+5`, `--draw=`, `--jobs 0`, `--only` twice, `--draw` twice | `--jobs` twice; non-ASCII last digit (WF2d-12, 13) |
| T 2038, offset count | 2×20, 1×40, 4×10 taken; 3×20, 2×21, 1×39 refused | 80, 120 (WF2d-14) |
| T 2045, locked phases | four, five, [0], four equal, three, a repeat | near-equal phases; −0.0 |

The full list of test loops is in `work\loops.txt` (233 loops, 126 over a literal, range, slice or bound name). The rows above are the round's tests. I did not write a word beside each of the other loops.

## Table: figures, sources and values redone

| Where | Figure | Source | Redone |
|---|---|---|---|
| R 482 | 281.7 / 254.3 / 287.3 / 249.2; 296.9 / 305.5; 24.55–35.05; 0.979 / 0.955 / 0.954 / 0.926; 254, 262; 1.584; 32 / 3 / 29; 438.0 / 456.5; 21 of 21 | `controls/pass.txt` | all match; Run C repeats the file |
| R 483 | 14 / 7; 350.6 / 377.8; 377.9 / 404.8; 605.6 / 719.5; check 3 at 45.62 and 59.10 | `fail_half_gain.txt` | match; Run C repeats |
| R 484 | 9 / 12; 46.13, 49.48, 45.47 (43.80 passes); 0.683 / 0.659 / 0.299 / 0.839; 2.872; 629.1 / 623.6 | `fail_small_pair.txt` | match (not rerun) |
| R 200 | 1.232 | sqrt(39 / 25.695) | 1.232 |
| R 217 | 30.8 | 0.25 × 123.19 | 30.8 |
| R 218 | 96.5 | 0.25 × 386.2 | 96.5 |
| R 212 | 1.584 mV, "about a sixteenth" of 25 | arithmetic | 1/15.8 |
| writer 440 | 805 s and 902 s | WF2c report lines 256 and 258 | match |
| proposed entry | `pass_lines` ea01c0c8… | Run C | match |

The script `work\readme_cmp.txt` lists 326 runs of digits in 124 changed lines. The rows above are those I redid. I did not write a word beside each of the rest.

## What I did not check, and ran versus read

- **Not checked:**
  - a deck limit or `pass_lines` key absent (common point 3);
  - modules loaded late;
  - disk fill;
  - the PID-window blame case;
  - fail_small_pair rerun;
  - SP1;
  - the 326-entry figure list item by item;
  - PLAN rows.
- **Run on aibox:**
  - the tests twice and the harness;
  - the probes cc, settings, watch and parse;
  - the stand-ins: survivor, SIGINT, SIGSTOP, both FIFO cases, link at the top, offset;
  - my 16 breaks;
  - the hashes;
  - the controls fail_speaks, pass and fail_half_gain.
- **Read only:** everything else above, including the second line's band and the fallbacks of 5a, and `bench.py`.

Files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF2d\work\`:
- `my-limits.md`, `loops.txt`, `readme_cmp.txt`, `cmpC.py`, `limits_find.py`;
- `a\wf2d\` (probes, stubs, `my_breaks.py`, `runA.sh`, `runB.sh`, `runC.sh`);
- `a\build\wf2d\outA`, `outB` and `outC` (every run output quoted above).
