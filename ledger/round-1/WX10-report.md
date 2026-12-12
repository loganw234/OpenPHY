Saved by the lead from WX10's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. WX10 is the verifier of gate X (calib/gate/) after its tenth round
(GX10), on a copy of the branch gate-X4 at 6c8e5a8 the lead had planted errors in. The key to the plants is
key-WX10.md (its hash stood in lead.md before the planting); the score and the lead's triage of its findings
are in lead.md. A claim, not evidence: none of its runs has been redone by the lead. The report's "&lt;",
"&gt;" and "&amp;" are as the message carried them.

I have everything I need. Writing the final report.

---

# WX10 report: gate X after round 10

Verifier WX10. My limits list was written from the code at **2026-12-11 08:10:53** (`date`), before any README limit was opened; the README's limits were first opened at **08:13:15** (`date`). This report is written at **2026-12-11 09:53:13** (`date`). All runs were on aibox, shared and loaded; the load is given beside every measured time. Booking B1406 is released.

## The brief's first question, answered first

**After round 10, can a flow have a program of its own started by the gate or by a program the gate starts, or leave a process running or a line in the stream when the gate has printed its last line? YES, on three counts** (all Group 1, detailed below):

1. A flow can plant a Python module (`msvcrt.py`) in a directory the image's `.pth` puts on `sys.path`; the **next** gate run in the same tree imports it (through `check.py`'s `import subprocess`), runs the parcel's code **inside the gate's own process**, and the gate exits **0 with a forged `GATE X: PASSED`** on a parcel that must fail. This is the WX9 hole re-opened through the import path instead of `PATH`; round 10 closed `PATH` but not this.
2. The gate's own `foreign_modules` self-check does **not** catch it: a planted module that raises `ModuleNotFoundError` after acting leaves nothing in `sys.modules`.
3. A signal (SIGTERM/SIGINT) landing during the field solve, before any flow (so `GROUPS` is empty), leaves the gate's own **FasterCap** child running/orphaned after the gate's last line — refuting round 10's new sentence that the gate's own FasterCap "is ended with the rest."

The `PATH` vector that WX9 found **is** closed: every `PATH` entry is refused by name before any program starts (verified, S4/S5).

---

# TABLES

## T0. Findings, at a glance

| # | Group | One line |
|---|---|---|
| F1 | 1 | `.pth` import-path plant → forged `GATE X: PASSED` on a must-fail parcel; README 95-96 is false |
| F2 | 1 | `foreign_modules` does not catch a module that raises after acting; report A.1 claim defeated |
| F3 | 1 | FasterCap orphaned when a signal lands mid field-solve; README 677-678 false |
| F4 | 2 | README 701 prose "gave 129"; the writer's own figure table and 128+2 say 130 |
| F5 | 2 | Report lists only the harness's last line as changed; the per-break `NOT CAUGHT`/`NOT RUN` lines and new suffixes are unlisted |
| F6 | 2 | Suite has no test that `.` is refused as a `PATH` entry (my `o11` missed); none that the reaper header tracks real SUBREAPER state (my `o08` missed) |
| F7 | 2 | The output-to-a-file refusal is reached only after the three version probes have started |
| F8 | 2 | The leftover pid list is cut to 10; README 657 writes "(pid ...)" and does not state the cap |
| F9 | 2 | `BASH_ENV`/`ENV` (magic's `env bash` shell start-up) do the same harm as a `PATH` entry and are unstated |
| F10 | 2 | The dropped sentence "caller waits as long as that process holds the pipe" is not kept (718-719 keeps only the write-after part) |
| F11 | 2 | Citation nits: report P2 quotes "and that is not a zombie" (README 645: "process that is not a zombie"); H1 cites 928, words at 929 |
| F12 | 2 | README 149 "13:42 container time" for run 1 — the container is UTC; doubt it was not 12:42 |

## T1. Every process the gate starts before its first flow, in order (point 3; from `ctl2_audit_out.txt`, R3)

| Order | argv[0] (absolute) | args | cwd |
|---|---|---|---|
| 1 | /foss/tools/bin/magic | `--version` | gate cwd |
| 1a | (inside magic, a bash script) | `uname`, `cut` by PATH, then `exec $TCL_MAG_DIR/magicdnull -nowrapper --version` | gate cwd |
| 2 | /foss/tools/bin/FasterCap | `-bv` | gate cwd |
| 3 | /foss/tools/bin/ngspice | `-v` | gate cwd |
| 4-13 | /foss/tools/bin/FasterCap | `cross.txt -b -m… -t1e-6 --report=report.json` (10 solves: round, plate10, plate5, wire×2, wide10, wide5, pair×2, …) | build/gateX/solve/<name>/ |
| 14+ | /usr/bin/python3 | `-I -B <flow> offers …` — the first flow | build/gateX/offers |

All of 1-13 run **after** `protect()` (DUMPABLE) and `become_subreaper()` and **after** the `PATH` check. Nothing starts before the gate has closed itself or checked `PATH`. The output-to-a-file refusal, however, is reached only at step just after the probes begin (F7).

## T2. The names the gate's programs start by name, and where each is looked for (point 1)

| Program the gate starts (abs path) | What it starts by name | Looked for in |
|---|---|---|
| magic (`#!/usr/bin/env bash`) | `bash` (via `/usr/bin/env`, absolute) | PATH |
| magic | `uname`, `cut` | PATH |
| magic | `magicdnull` | absolute `$TCL_MAG_DIR/magicdnull` — not by name |
| FasterCap (`-bv` and solves) | nothing by name (trace: opens only `cross.txt`) | — |
| ngspice (`-v`) | nothing by name in the probe | — |

Every name above (`bash`, `uname`, `cut`) is on `PATH`, and round 10 refuses every writable/makeable `PATH` entry before any program starts (S4/S5). So this vector is **closed**. `magicdnull` is by absolute path (L-covered).

## T3. What does the same harm and is not a `PATH` entry (point 2), each with how it ended

| Item | Held by | How it ended for me |
|---|---|---|
| Interpreter a script names by full path + its parents | gate (`writable_above(sys.executable)`); round 10 checks the interpreter | refused as expected (S4) |
| **`.pth` relative name on `sys.path`** → a planted module | **NOT held by the gate at run time** (env/inside.py check once/run; `foreign_modules` evadable) | **F1/F2 — forged PASS** |
| Loader vars `LD_PRELOAD`/`LD_AUDIT`/`LD_LIBRARY_PATH` | env/inside.py check only, not at gate start | unstated for the bare gate (L2) |
| `HOME` start-up files (`~/.magicrc`, `~/.spiceinit`, `~/.FasterCap`) | not held by the gate | not read on today's inputs (S3); unstated (L3) |
| cwd start-up files (`./.magicrc`, `./.spiceinit`) | not held | not read today (S3); unstated |
| **Shell start-up `BASH_ENV`/`ENV`** (magic's `env bash`) | not held | **F9 — unstated** |
| Other program env (`TCLLIBPATH`, `CAD_ROOT`, `SPICE_LIB_DIR`…) | not held | unstated (L6) |
| Program the field solver/simulator starts by name | PATH-held only | none started by name today (T2) |
| Found program changed between check and start | held only via "place this user cannot write"; not re-hashed | stated at 183-184 |

## T4. Functions I probed and the inputs I tried (S-sections, R2/R3)

| Function | Inputs tried | Result |
|---|---|---|
| `writable_above` | `/`, `/a/b`, `/proc/self/root/usr/bin`, `/proc/1/root/tmp`, lexical `..`, dangling link, link→link, own-555 dir | `/`→None; `/proc/1/root/tmp` **raised PermissionError** (unexpected-error path, not a named FAIL); `/proc/self/root/usr/bin`→`/proc/self` (over-refusal); `..` covered by realpath half only (L12) |
| `find_programs` | `/usr/bin`, `/`, PATH unset, entry=file, relative `bin`, `.`, `/proc/self/cwd`, `/dev/shm`, empty, trailing-empty, makeable, link-to-makeable, parent-writable, absent-under-unwritable | each makeable/relative/`.`/empty → refused by name before any program; file-entry and `/usr/bin/../bin` accepted; absent FasterCap → FAIL by name; magic/ngspice absent → no FAIL |
| `can_write` (os.access or owner) | 555 own dir, root dir anyone-can-write, sticky `/tmp` | as stated (555 counts, sticky refused) |
| `path_faults` | the above PATH variants | 0 programs started in every refused case (traces) |
| `group_members`/descent | field-solve window (GROUPS empty), post-flow | descent used only when SUBREAPER and GROUPS non-empty (L21) |
| `text_of` / plate Decimal compare | 0-15 decimals near 1/60/1000 each side of each bound | behaves as README 56-62 (see T6) |
| strict reader | `0.01e-400`, `+1e-400`, spaces, 5000-digit, `1e3`/`1E1`/`60.0`/`6e1`/`true`, ` 60`, `-0` | exponent/space/long/whole-key/sign all refused; ` 60`→taken; `-0`→range-refused |

## T5. Each test's cases, member by member, beside the code's own list (point 4/6)

| Test | Code's own list/rule | Test's cases | Match? |
|---|---|---|---|
| `Programs10.test_every_entry_of_path` (3357) | each PATH entry refused as-written and as-resolved | `(d, made)` the entry itself | covers entry; `.` not among them → **F6 gap** |
| `Programs10.test_find_programs_with_a_link…` (3438) | `bin`, `link` first | two firsts | covers link vector |
| `Programs10.test_the_interpreter` (2965) | magic/FasterCap/ngspice tuples | 3 names | covers |
| `Programs10.test_owned_counts_and_writable_counts` | owner OR access | mode 555 own, root anyone-write | covers (R2 S0) |
| `Programs10` not-found (3413-3414) | magic/FasterCap not found not started; 2 "not found" lines | `["/as/found/ngspice"]` | covers |
| `Members10.test_by_descent` (3204) | `BELOW, -5, 7` | 3 group ids | covers descent |
| `Members10.test_a_process_that_left_the_session…` | leaver found below gate | 1 | covers |
| `Signals10.test_the_flow_starts_with_its_own_signals` (3305) | `ENDING + (SIGQUIT,)` | each of 4 | covers |
| `Signals10.test_the_window_is_closed…` (3285) | `ENDING` | each of 3 | covers |
| `StrictBounds.test_the_plate_at_each_bound` (3456-3469) | signed/unsigned exponent, whole keys | `0.1e-400…`, `0.0e-400/00/-0.000`, `1e3/2E0/1.0e3` | covers |

## T6. Figures in the README's changed lines, by script (`lists.py`): 169 changed lines, 209 figures

| README | Figure in prose | Source | Redone |
|---|---|---|---|
| 60 | 60.1 vs 60.05, float diff 0.05 + 4.3e-15 | arithmetic | 0.05 **exactly** in decimal; taken (round 10 compares text) |
| 61 | 60.0499999999 / 60.04999999 refused | test | diffs 0.0500000001, 0.05000001 > 0.05 ✓ |
| 61 | 67.2 vs 67.25 taken | test | 0.05 at bound ✓ |
| 62 | 10-decimal pair ±neighbours | test | bound 5e-11; 5e-11 taken, 6e-11/5.1e-11 refused ✓ |
| 145/188 | mode 555 | test | as stated ✓ |
| 149 | run 1 "13:42 container time" | run 1 | **F12 — UTC doubt** |
| 180 | mode 666 | env | both 666, uid 0 ✓ |
| 185 | uid 1000 | run | 1000 ✓ |
| 439 | 0.5 × 10^-d | code | 5 × 10^-(d+1) ✓ (same value) |
| 448-449 | 10 s; 0.05 s | `END_WAIT_S`; `end_group` | 10; 0.05 ✓ |
| **689/701** | 128+n; **129** | WX9 run 1 | **128+2 = 130 — F4** |

Counts (script): 169 README changed lines, 209 figures (digits + number-words).

## T7. The report's "stated"/citation lines, by script (`cites.py`): 67 lines

All 67 report "stated at …"/citation lines were set beside the README text at the cited line. 65 land correctly. Two miss (F11): **P2** quotes `"and that is not a zombie"` but README 645 reads `"process that is not a zombie"`; **H1** cites **928** but the quoted words begin at **929**. Count (script): 67 lines, 2 mismatched.

## T8. Test loops, by script (`lists.py`)

| File | for-loops in file | in round's changed lines |
|---|---|---|
| tests/test_gate.py | 225 | 23 |
| tests/breaks.py | 49 | 12 |

## T9. Limits L1-L42 against the README (each "stated at" or "a finding")

| L | Limit | Status |
|---|---|---|
| L1 | script's shebang interpreter by abs path + parents not looked at | stated at 174 |
| L2 | loader vars not looked at by gate | a finding (unstated for bare gate; L2/F-adjacent) |
| L3 | HOME start-up files not held | stated at 179 |
| L4 | cwd start-up files; FasterCap solve dir persists | a finding (cwd files unstated) |
| L5 | BASH_ENV/ENV not looked at | **a finding (F9)** |
| L6 | other program env not looked at | a finding (unstated) |
| L7 | relative `.pth` name → module runs in gate before line 1 | **a finding (F1/F2)**; 163-165 claims it is held but is evadable |
| L8 | found program changed after check, not re-hashed | stated at 183-184 |
| L9 | program solver/sim starts by name — PATH only | stated at 449 (indirect); covered |
| L10 | PATH entry not-exist under unwritable dir passed; file-entry passed silently | a finding (file-entry unstated) |
| L11 | can_write = access + owner; sticky refused | stated at 145-146 |
| L12 | writable_above abspath lexical `..` | a finding (covered only by realpath half; unstated) |
| L13 | interpreter: executable + parents only, not stdlib dirs | stated at 174/185 context |
| L14 | gate without env/run: no PATH-order pin | stated at 162 (rests-on) |
| L15 | before protect(): module load, argparse, load_json | partly; Python start-up (L7) before all — a finding |
| L16 | become_subreaper in main() after module load | a finding (fork during load not below reaper; unstated) |
| L17 | probes run for every --only mode | stated at 692 context |
| L18 | leaver adopted by another reaper not found | stated at 711-712 |
| L19 | double-fork race between /proc reads | a finding (unstated) |
| L20 | parent-ending process found only via reaper | stated at 644 ("reaper … where that failed") |
| L21 | descent used only when SUBREAPER and GROUPS non-empty | **a finding (F3 root)** — field-solve window has GROUPS empty |
| L22 | SIGSTOP/SIGTSTP stops gate, no FAIL | stated at 692 |
| L23 | signal after verdict → 128+n | stated at 695-696 |
| L24 | SIGKILL: no verdict, processes left | stated at 688 |
| L25 | kill that fails (EPERM) passed over | stated at 714 |
| L26 | state D not ended in END_WAIT_S | stated at 708-709 |
| L27 | >10 leavers: only 10 pids printed | **a finding (F8)** — count printed, cap unstated |
| L28 | unreadable /proc entry passed over | stated at 716 |
| L29 | SIGQUIT defaulted for flow; other ignored sigs not | stated at 690; others a finding |
| L30 | gate's own probe/FasterCap ended only at closing() | **a finding (F3)** — not ended on a signal mid-solve |
| L31 | process holding gate's stdout writes after last line | stated at 718-719; the "caller waits" half **not kept (F10)** |
| L32 | plate compared as decimal text; bound 5×10^-(dec+1) | stated at 56-57, 439 |
| L33 | text_of with no kept text uses repr(float) | stated at 185 (report) |
| L34 | catch = FAIL last frame in tests/; movable by quoted traceback | stated at 928-929; movability a finding |
| L35 | import-time NameError counted as errored not "no compile" | stated at 924/928 |
| L36 | non-.py breaks not compiled | a finding (unstated) |
| L37 | only 20 breaks run this round | stated at 923-924 (claim) |
| L38-L42 | plan-row rests_on (perimeter, 7 seeds, ring, sky130 plate, SG13G2 wire) | not this round; L38/L40 stated at 183 |

---

# FINDINGS

## Group 1 — a wrong verdict, a false pass, a crash/hang, or a sentence untrue about what is checked, on an input an honest parcel or an ordinary mistake produces

**F1 — A flow plants a Python module on the import path; the next gate run forges `GATE X: PASSED`.**
The image's kqcircuits editable finder installs a **relative** name, `__editable__.kqcircuits-4.9.14.finder.__path_hook__`, on every Python's `sys.path` via a `.pth`. It resolves against the gate's cwd (the tree top). A run-1 flow writes `msvcrt.py` into a directory of that exact name at the tree top (the guard check — "files the gate rests on … are as they were" — does not cover a newly-created top-level directory, so run 1's guard **PASSED**). On run 2 in the same tree, `check.py` line 34 `import subprocess` → `subprocess` imports `msvcrt` → the planted module runs **inside the gate's process**. Confirmed by the marks: `b'python3\x00-I\x00calib/gate/check.py\x00--flow…--seed\x0025\x00'` — the gate's own cmdline. The planted code replaced `sys.exit` and `os._exit(0)` after printing a forged line, so the must-fail `fail_overclaim` control went from **exit 1 / `GATE X: NOT PASSED`** (before) to **exit 0 / last line `GATE X: PASSED`** (after). This re-opens the WX9 hole through the import path; round 10 closed `PATH` but not this. **README 95-96 is false:** "no file in the tree is found by a name the gate or the standard library imports, at the start or late." (Run R3, 03:53-04:00 UTC, load 5.3-6.6; `pth.txt`, `pth_ctl_after.txt`.)

**F2 — `foreign_modules` does not catch the plant.** Report A.1 / README 163-165 claim the gate's own `foreign_modules` self-check "refuses a module loaded from elsewhere." The planted module raises `ModuleNotFoundError(name='msvcrt')` **after** acting, so nothing stays in `sys.modules`; the self-check sees nothing. `env/inside.py check` flags the relative `.pth` entry, but it runs **once per one-command run before the first gate**, not between two separate gate invocations in the same tree, and the gate itself prints the forged PASS regardless (`pth.txt` run 2 exit 0).

**F3 — FasterCap orphaned by a signal during the field solve.** SIGTERM or SIGINT to the gate during the field solve — **before any flow, so `GROUPS` is empty** — leaves the gate's own FasterCap child running with ppid 1 after the gate exits (143/130), with no FAIL naming it (alive at 0.5 s; a zombie by 3 s; I ended it by its recorded pid). **README 677-678 is false:** "the field solve's FasterCap running when the signal lands, are ended with the rest." Root cause L21/L30: descent/`below` is consulted only when `SUBREAPER` and `GROUPS` are non-empty, and the gate's own children are ended only at `closing()`, which the signal pre-empts. (Run R2 S8.)

## Group 2 — everything else

**F4 — README 701 "gave 129".** README 701 reads "(WX9 run 1: SIGTERM then SIGINT gave 129)." 128+2 = **130**, and the writer's own figure table (report S189) says it redid 130 from WX9 run 1 (WX9 report line 165 is 130). The prose figure is wrong.

**F5 — changed-line list incomplete.** The report lists only the harness's **last line** as changed. The round also added the per-break `NOT CAUGHT: caught only by an error, a vanished test or a failure not a test's own` line, the `NOT RUN: … does not compile` line, and new FAIL suffixes — none listed. (My `printdiff.py`: 23 print/refuse lines changed in `check.py`, 21 in `breaks.py`.)

**F6 — two test-coverage gaps.** My batch-23 run (R3) caught 13 of 16 of my own breaks by a test's own assertion, with `h1` correctly `NOT RUN (does not compile)`; **2 missed**: `o11_dot_entry_taken` (code changed to accept `.` as a `PATH` entry — no test asserts `.` is refused, though the live gate does refuse it, S5) and `o08_header_always_reaper` (`reaper = True` instead of `bool(SUBREAPER)` — no test asserts the header tracks the real subreaper state). The round's own 10 named breaks were all caught (R1).

**F7 — output-to-a-file refusal after the probes.** The refusal of stdout/stderr redirected to a file is reached only after the three version probes have already started (T1). An honest run never redirects, but the ordering means the probes run before that guard.

**F8 — pid list cut to 10, cap unstated.** The leftover FAIL lists only 10 pids when more leave (S7: 40 leavers, 10 pids, count printed). README 657 writes "(pid ...)" and does not state the 10 cap.

**F9 — `BASH_ENV`/`ENV` unstated.** magic runs through `#!/usr/bin/env bash`; a non-interactive bash reads `$BASH_ENV`. Neither it nor `ENV` is looked at by the gate, and neither is stated (T3). Same harm as a `PATH` entry.

**F10 — a dropped sentence.** README 718-719 keeps the "writes into that pipe … comes after the gate's own last line" half, but the round-9 sentence "the caller waits as long as that process holds the pipe" is not kept.

**F11 — citation nits.** Report P2 quotes "and that is not a zombie"; README 645 reads "process that is not a zombie." Report H1 cites 928; the quoted words begin at 929.

**F12 — run-1 timestamp.** README 149 says run 1 was at "13:42 container time." The container is UTC. I could not re-derive this with certainty; flagged with doubt.

---

# PROSE, point by point

**1. The last reading's hole, made again.** The `PATH` vector is **closed**: with a makeable first entry, a link to one, empty, relative, `.`, parent-writable, `/proc/self/cwd`, `/dev/shm` — each refused **by name before any program** (traces show 0 programs started), and the FAIL's cause is the true one (S4/S5). File-entry and `/usr/bin/../bin` are accepted (harmless). PATH unset → only the FasterCap-not-found FAIL. But the equivalent hole survives through the **import path** (F1/F2): the plant's mark file *was* made, inside the gate's process, and a forged line *did* follow the gate's last line.

**2. Same harm, not a `PATH` entry.** See T3. Open and unstated: the `.pth` module path (F1), `BASH_ENV`/`ENV` (F9), loader vars (L2), HOME/cwd start-up files (not read today but unheld), other program env (L6).

**3. Order at start.** T1. Nothing starts before the gate closes itself or checks `PATH` — **except Python's own start-up import path**, which is before `main()` entirely (L7/L15). The output-file guard is reached only just after the probes begin (F7).

**4. `find_programs`/`writable_above`.** T4. `writable_above('/proc/1/root/tmp')` **raises PermissionError** — as a PATH entry this is an unexpected error, not a named FAIL. `/proc/self/root/usr/bin` → `/proc/self` (over-refusal). `/`→None. The round's `Programs10` tests were read assertion by assertion (T5) and are sound except for the `.`-entry gap (F6).

**5. Signals and leftovers.** Each README limit has its run or its sentence (T9: L18/711, L22/692, L23/695, L24/688, L25/714, L26/708, L28/716). The session limit holds for a leaver adopted by another reaper (711-712). The new gaps: FasterCap mid-solve (F3), the 10-pid cap (F8), and the movable last-frame (L34).

**6. The six + two breaks.** R1 (15:13-15:43 UTC, load 3.06→6.12): all ten the round names were caught by their named tests — `wx9_versions_fall_back_to_name`, `wx9_only_own_files_count`, `wx9_kill_pid_by_sigterm`, `wx9_flow_keeps_the_mask`, `wx9_window_open`, `wx9_signal_ends_last_group_only`, `b10_gate_keeps_the_mask`, `b10_flow_unblock_dropped`, `o03_subreaper_option_off`, `o09_quit_not_defaulted`. Plus 16 of my own in R3 (F6). At least twelve of my own in all.

**7. Numbers.** The plate compares as decimal text; 0.05-at-bound taken, 0.0500…1 refused, the 10-decimal pair at bound 5e-11 behaves exactly as README 56-62 (T6). Strict readers refuse exponent-for-whole-key, sign, spaces, over-long, and `0.01e-400`; ` 60` is taken, `-0` range-refused. **No finding in C** — the "beyond by 1e-30" strict rows I first saw were my own 28-digit-Decimal artifact, not the gate's; the gate reads the hand with its text.

**8. The harness.** `h1_does_not_compile` was correctly `NOT RUN (does not compile)` (SyntaxError at check.py line 1613). Four count-ways reached: own-assertion (13 breaks), code-raised AssertionError (`h2`), errors-only (`h3`), does-not-compile (`h1`). README 923-929 describes the four ways; "caught" does not judge which test — correct, but the last frame is movable by quoted traceback (L34). F5: the changed harness lines beyond the last line are unlisted.

**9. Kept runs and the registry.** Three controls re-run by their registered commands and compared as the one command compares (masking " in N s" and the `python ` line): `fail_gap` (103 s, load 7.12), `pass` (81 s, load 6.61), `fail_overclaim` — **0 differing lines** each against the kept runs, except `pth_ctl_after.txt` which has the planted `GATE X: PASSED` appended (F1, expected). The hash matches the registry (X `15d63678…`, pass_lines `0cdc07c7…`). Baseline suite: **239 tests OK** twice (132.7 s, 135.1 s; 108.8 s on the unchanged copy), same names, none skipped.

**10. What rests on files that are not the gate's.** The bare gate (`bash -lc`, login PATH `/headless/.local/bin` first) refused by name (the PATH entry, and FasterCap not found). Without `env/run` the gate holds its own `PATH` check and the file-guard, but **not** the PATH-order pin, the loader, HOME, or the `.pth` import path (F1). `sim/spice.py` reads `/headless/.spiceinit` (mode 666) when loaded — the report notes this unverified; I did not re-run it.

---

# WHAT I DID NOT CHECK

- The double-fork race (L19) and a kill that fails against a live other-user process (L25) — stated, not run.
- SIGSTOP and a signal after PASSED — from reading, not run (as the writer also notes).
- The field-solve `.spiceinit` (666) write-in-one-run / loaded-again path — unverified.
- The 182 breaks not run this round (the lead's whole-list run, over an hour, is not mine).
- `run 1`'s exact container clock (F12) — I could not re-derive it.

---

**Verdict for the lead:** gate X after round 10 has **three Group-1 holes** (F1-F3), of which F1/F2 (the `.pth` import-path forged PASS) is the serious one and is the WX9 class re-opened by a different door; the `PATH` door itself is shut. The nine Group-2 items are mostly report/README accuracy and two test-coverage gaps. Numbers (C) and the kept-run/registry checks (9) are clean.

Files behind this report (all absolute): `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX10\work\my-limits.md`, `…\work\b\build\wx10\pth.txt`, `…\pth_ctl_after.txt`, `…\b23.out`, `…\ctl2_fail_gap.txt`, `…\ctl2_pass.txt`, `…\work\lists.txt`, `…\work\cites.txt`, `…\work\b\wx10\pth_flow.py`, `…\work\b\wx10\mybreaks.py`.
