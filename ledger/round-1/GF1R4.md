# GF1R4: gate F1, fourth revision round (ledger)

Brief `brief-GF1R4.md`, read whole at 04:54:21 on 2026-12-11. Worktree `OpenPHY-parcels/gate-F1`, branch `gate-F1`.

## 2026-12-11 04:56 -0700 | seam-5 merged

`git merge seam-5` (a0c59599a7b31b969374f7ae21233c023a07a942) on b253255: merge commit a57f687, no conflict.

## 2026-12-11 05:09:41 -0700 | limits list, written from the code before the README was opened

Written from check.py, authority.json and the merged sim/spice.py as they stand at 4c64d44 (the round's first
commit). The README was not opened this round before this entry. One way to an item.

What the generator leaves (A); the unit of the look's list is a process /proc shows whose line of parents leads to
the gate.
- K1 a process that is not a descendant of the gate (another container, the host, a process an earlier run left,
  a process another user's or the image's daemon starts) is not looked at.
- K2 a process that forks faster than the gate looks and kills outlives the look until leftover_s; the run is then a
  FAIL (B), NOT PASSED.
- K3 a process still alive when that FAIL is printed may write after the gate's last line.
- K4 outside Linux (no /proc) there is no look at all.
- K5 while the generator itself runs it is alive by design: it can do anything its user can until it ends.
- K6 lines printed before a (B) FAIL stay in the stream; the verdict is NOT PASSED.
- K7 zombies are not alive and are not counted.
- K8 the note's count is the number of distinct pids the gate killed.
Same harm, not a process of the list:
- K9 a file the generator left that a later reader trusts (the simulator reads the home: .ngspice_history, .terminfo).
- K10 data the generator put in a pipe, socket or FIFO a non-descendant holds.
- K11 a process of another container or of the host writing the mounted tree (build/ among it).
- K12 threads: they die with their process (no further item).

What the generator can do to the gate (B).
- K13 SIGSTOP to the gate: the gate stops, no time limit, no last line.
- K14 SIGKILL to the gate: no last line; the exit status is the signal's; what the generator left then lives on.
- K15 a part run (--only) has no budget of time; the registered run's is gates/run's, if any.

The start (C); the unit of the check's list is a member of sys.flags (and -X, -W, pycache_prefix).
- K16 the flags are read after the start's code has run (sitecustomize, a planted module): that code ran.
- K17 a flag the running Python does not have (safe_path before 3.11) is not read.
- K18 imported (the tests), the gate does not check its start (SELF_CHECK).
- K19 a module dropped from sys.modules between the two looks is not seen (L5).
Same harm, not a flag:
- K20 a different interpreter (sys.executable) or a wrapper named python3.
- K21 LD_PRELOAD or LD_LIBRARY_PATH of the gate's own process (python's loader).

The kit's files (D); the unit is a file named on a .lib, .include or .inc line, followed from the kit's own.
- K22 compared once, before the verdict: a change put back between the two looks is not seen.
- K23 a file named otherwise (an OSDI module loaded by the start-up file's pre_osdi, a code model, a file a
  parameter names) is not followed.
- K24 a quoted path with a space, or a path built from a parameter, is not followed.
- K25 the simulator's own start-up and code models (spinit, under /foss/tools) are not hashed.
- K26 the start-up file in the home is hashed as a file; the simulator runs on the copy sim/spice.py took at load.

Guards (F); the unit is a value of AUTHORITY_NUMBERS, a supply option, a netlist list.
- K27 each far side the gate does not bound (the table) can make a control weaker without a FAIL.
- K28 the bounds are typed in check.py, not in authority.json.
- K29 only three pairs are held in order.
- K30 an option named core_regulated is required.
- K31 refused parameter names are PARAMS_NEVER only; the allow-list decides the rest.
- K32 the given line is matched to the row's within 1e-9 (L44).
Same harm, not a value of the list:
- K33 a value of authority.json the gate reads that is not on the list (texts, the lists of names).
- K34 spec/targets.json's lines (their own guard, line_faults).

PATH (F11); the unit is an entry of PATH.
- K35 an entry that is a link, or below a link, or below a directory the gate's user can write, is dropped.
- K36 a kept directory made writable later, or a program in it rewritten, is the image's matter.
Same harm, not a PATH entry:
- K37 LD_LIBRARY_PATH and the like (sim/spice.py's, not the gate's).
- K38 an absolute program path the gate starts (sys.executable for the generator).
- K39 run as root, every directory is writable to os.access: PATH is cut to nothing and the simulator is not found.

Endings and the rest.
- K40 --only naming no part is refused (exit 2).
- K41 the interrupt path stops the descendants and prints its line; it does not hash or self-check (L46).
- K42 a pass share not above 0 is refused by name.

## 2026-12-11 05:11 -0700 | run A read (aibox, start gate GF1R4, one process; under ten minutes, not booked)

Commit 4c64d44, 05:09:41 to 05:11:04. Measured: Python 3.12.3 in the image, sys.flags as `-I -B` give them,
start_faults empty; PATH kept drops /sbin and /bin (links to /usr/sbin, /usr/bin), keeps /foss/tools/bin;
kit_files 25 for ihp-sg13g2 and 321 for sky130A, none missing; 145 tests, one failure (the README's list without
generator.leftover_s, the README not yet edited); breaks.py --list: 315 breaks, 2 not applied (texts mended in 285a729).

## 2026-12-11 05:13 -0700 | run B started

Booked B1341 (aibox, shared, 05:13 to 06:33, OpenPHY/GF1R4) after the list showed 7 of the project's bookings live.
Commit 285a729: tests twice, the start-up file probe, the crash demonstrations, breaks.py part run (R4 A, R4 C and the
older breaks changed), then fail_speaks and fail_slow fresh.

## 2026-12-11 06:07 -0700 | run B read; B1341 released 06:05:32; run C started

Run B, commit 285a729, 05:14:00 to 05:58:17, then the controls to 06:05:10. Measured: tests twice, 145 each, OK both
(65.7 s, 67.3 s). Start-up file probe: /headless/.spiceinit mode 666, held at load; a marker appended after the load
did not reach the run's start-up file, which equals the copy taken at load; the file was put back. Crash
demonstrations W17 and W18: both ERRED ONLY (0 caught, 2 erred). Part run 28 breaks: 24 caught by assertion, 3 erred
(the three LookOrder breaks: the test used str.index), 1 missed (the tree-not-followed break, aimed at a test the
subreaper makes pass). The harness's baseline was 144 tests against 145: a ResourceWarning printed inside one test's
result line hid it. fail_speaks 17/17 lines, 10 s; fail_slow 25/25 lines, 389 s; both the same under steady().
Mended in 315d88e. Booked B1360 (06:05 to 07:05) for run C (part run of 32 breaks on 315d88e).

## 2026-12-11 06:45 -0700 | run C read; B1360 released 06:45:08; run D started (desktop held from 06:25)

Run C, commit 315d88e, 06:06:20 to 06:44:56. Measured: baseline 145 tests twice, the same; 32 breaks: 30 caught by
assertion, 0 erred, 2 missed: "R4 E: a time-out counted as a miss" (the clause held nothing: a time-out's result
names no test, so its aimed tests are gone; the clause and its break were taken out) and "R4 F11: a link kept on
PATH" (the test's link sat in a writable directory, which the parent rule drops too; a case of a link in a fixed
directory, /sbin and /bin in the image, added). Mended in b87be2a. The lead's hold on the desktop (06:25 to 09:00)
read: the figures and limits scripts go into run D. Booked B1375 (06:45 to 07:45) for run D on b87be2a.

## 2026-12-11 07:14 -0700 | run D read; B1375 released 07:14:06; the report

Run D, commit b87be2a, 06:46:16 to 07:14:00. Measured: tests twice, 145 each, OK (65.8 s, 64.5 s); breaks.py --list
314 breaks, 0 not applied, 43 named R4; part run of 25 (every upper side, the noise step's, the link break): 25 caught
by assertion, 0 erred, 0 missed. The figures script found 128 figures in the round's added lines (14 of them in code
lines its docstring test took for docstrings); the limits finder found all 55 items. Final commit b87be2a. Left for
the lead: the whole harness and fresh fail_unequal and pass_ring.
