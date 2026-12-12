Saved by the lead from the one command's writer's last message of 2026-12-10 (saved within minutes of its
arrival, at the time the ledger's entry for it gives), word for word. OC6 is the sixth round of the one
command (gates/run, env/run and their tests) on the branch one-command-2. These are the writer's claims;
what the lead measured of them, and what a verifier found, is in lead.md. The writer says itself that
nothing has been run on its last two commits and that the whole test files were not run on the final tree.
The last section, "For the lead only", answers the lead's question about lines planted in an earlier
verifier's copy and is cut from the copy the next verifier is given. The report's "&lt;", "&gt;" and
"&amp;" are as the message carried them.

# OC6 report: the one command, sixth round

Both parts are committed. The whole-file final runs were **not done**. On the last commits (b87a8bd and 391223b), nothing at all has been run.

- Pass 1 ran `tests/test_run.py` whole. It printed nothing for 3 h 17 min, and I stopped it at 22:59. Why it stalled is not found.
- The two whole-file runs on the final tree were **not done**.
- The new code and tests for your E.1 and I cases have **not been run anywhere**.

The I change runs a check after every gate step in `gates/run`, so it should be run before the seam takes it.

## Commits (branch `one-command-2`, base c3bd7db, not pushed)
- 1d7e5bc: first part (A–G).
- 47abc23: second part (H–P).
- f615b9c: README line breaks; a missing space in `gates/run`.
- c69d425: README sentences for M9 and M11.
- b87a8bd: E.1 test for your gate X case, plus README. **Never run.**
- 391223b: I, the tree's bytes compared after every step, plus its test and README. **Never run.**

The working tree is clean. My scratch scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\oc6-scratch\`.

## The runs (start and end times from `date`, -0700)

| Run | Command | Start / end | Load | Last line |
|---|---|---|---|---|
| 1 | `env/run -- sh tests/oc6_run1.sh` | 19:07:52 / stopped by me about 19:12 | 11.07 | stopped (see `oc6-run1-stopped.txt`) |
| 2 | `env/run -- sh tests/oc6_run2…` (part 1) | about 19:08 / 19:20:17, exit 1 | 15.99 at start, 12.88 at C.2 | the walks control's `FAILED`; then a C.2 kill run 19:20–19:21 that is invalid (copied a half-edited tree, J1) |
| 3 | `env/run -- sh -c 'exec sh tests/oc6_run3.sh'` on 47abc23 plus the cleanup fix | 19:26:45 / 19:39:50, `EXIT 137` (C.2 kill, by design) | 9.26 at start, 12.72 at breaks, 9.87 at C.2 | `FAIL  gate M, control 'walks': the kept run … is not what the gate prints now` |
| pass 1 | `env/run -- sh tests/oc6_final.sh 1` on f615b9c | 19:40:20 / stopped by me 22:59 (TaskStop of my own task) | 8.68 | test_env whole: `Ran 25 tests in 46.906s`, `OK (skipped=1)`; test_run whole: started 19:42, no output after that |

- Run 3's output is saved whole at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\oc6-run3.txt`. In it:
  - test_env whole: Ran 25, OK (skipped=1).
  - 26 named test_run tests: 17 errors, from two faults in the tests themselves:
    - 16 are the walk test's cleanup;
    - 1 is a test named under the wrong class.
  - Both were fixed after the copy was taken. Neither fix has been run since.
- Pass 1's output is at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\oc6-pass1-stopped.txt`. Its test_run output went to `/tmp` inside the container and is lost, so I cannot say which test stalled.
- Bookings: B1171 ran out at 20:50. B1177 (19:37–23:00) was released at 22:59:52.

## Runs handed to you (each likely under an hour, but test_run.py stalled once)
Stand on commit 391223b, the final tree. Start gate as OC6, then:
1. `OPENPHY_ENV_HOST=aibox python -I env/run -- sh -c 'python3 -I -B tests/test_env.py -v; python3 -I -B tests/test_run.py -v'`. Twice, comparing the test names.
2. The breaks for the last two commits: `oc6_breaks.py none E1 E3 I2 I3 I4 I5`. It is in `oc6-scratch\`; copy it into `tests/` first.

Run 1 also locates the stall: `-v` prints each test's name before the test starts.

## Part 1, decisions A–G

**A. Means taken: the container's first process closes itself.**
- The entry is no longer bash with a `cat` watcher. It is a Python process 1 (`TIED` in `env/run`) that:
  - calls `prctl(PR_SET_DUMPABLE,0)` before starting the command;
  - stops with exit 125 if it cannot;
  - gives the command stdin `/dev/null`;
  - watches its own fd 0.
- The other means, exec-ing the command as process 1, would leave no watcher and nothing to kill the command when the client goes. That breaks B.

A process started by a gate, before and after (C.2 on aibox, plus Tied tests):

| Way tried | Seam (bash entry) | Now |
|---|---|---|
| `/proc/<pid>/fd` and `/proc/<pid>/task/*/fd` of process 1 and of the one command | process 1's opened; mark written (break A0, `/proc/544/fd/1`, `fd/2`) | "not listed (Permission denied)" for every process |
| `/proc/<pid>/mem` for writing | opened, in other same-uid processes (run 2: "MEMORY OPENED FOR WRITING"; ptrace scope appears to be 0) | "refused, Permission denied" for process 1, the one command (19) and every other process |
| `/dev/stdout`, `/dev/stderr`, `/dev/fd/0-2`, `/dev/pts/ptmx` | written | written, but they are the walker's own `/dev/null`; no mark reached the output |
| `/dev/console`, `/dev/tty` | absent / no device | same |
| Input pipe held open (would stop the tie) | it held the run (break A0: `None != 143`) | 143, command stopped (`test_a_process_below_the_command_cannot_hold_the_containers_input_open`) |
| Signal | — | "may be sent a signal". To the command: SIGTERM gives 143, SIGINT 130, SIGHUP 129, SIGKILL 137. Process 1 survives SIGTERM, INT, HUP, USR1 and KILL ("there after it: True"). C.2 kill: the one command killed, **`EXIT 137`** |

- What a signal can still do: end the run with a code that is not 0, or hold it with SIGSTOP.
- No signal makes the code 0: `test_a_signal_from_below_the_command_never_makes_the_exit_code_0` covers six signals, to the command and to the entry.
- Stated at README 234–242: "process 1 of a container ignores every signal sent from inside it, so no process a gate starts can make the run's exit code 0".
- What stays open (README 244+): a terminal; an output file a parcel can name; `CAP_SYS_PTRACE`; a command that is not the one command.

**B. The tie.**
- `test_the_watcher_stops_the_command_when_its_input_ends`: the client going away ends the command. Caught breaks B2 and B4.
- `test_the_watcher_gives_the_command_an_empty_input_and_its_own_exit_code` and `test_the_entry_passes_the_commands_bytes_in_their_order_and_its_exit_code`: exit code passed on. Caught B1 and B3; B5 is caught by the signal test.
- The bytes-and-order test also holds order and bytes.

**C.1.** `test_a_process_below_the_command_cannot_put_a_byte_into_the_runs_output` puts a walker grandchild under a stand-in start. The old bash entry is caught by the mark itself (break A0: `b'OC6-MARK-…' unexpectedly found`).

**C.2.** The real container was run through `env/run` on aibox (run 3, kill mode, 19:39:43–19:39:50, load 9.87). The output is condensed here, with nothing left out in substance; it is whole in `oc6-run3.txt` from line 605.
- The usual start checks were `ok`, plus the note on kits without a profile.
- For each of PIDs 1, 19 (the one command), and 68, 84, 92, 94, 102, 108, 110, 116, 118, 132, 134, 220, 387, 465, 470, 472, 480, 486, 488, 494, 496, 510, 512, 540, 546, 547, 551, 552, 554, 563, 567, 573, 576, 612 and 822, the walker reported:
  - `fd: not listed (Permission denied)`
  - `task/<tid>/fd: not listed (Permission denied)`
  - `mem: refused, Permission denied`
  - `may be sent a signal`
- Devices: `/dev/stdout` and `/dev/stderr` (`/proc/self/fd/1,2`) opened and a marked line written; `/dev/pts/ptmx` and `/dev/fd/0,1,2` (`/dev/null`) the same; `/dev/console` "No such file or directory"; `/dev/tty` "No such device or address"; `/dev/fd/3` none.
- Signals to process 1: SIGTERM, SIGINT, SIGHUP, SIGUSR1 and SIGKILL were each sent, and each time `process 1 there after it: True`.
- Last lines: `GATE M: NOT PASSED` / `ok gate M, control 'walks': not passed, as it must` / `FAIL … kept run … not what the gate prints now` / `EXIT 137`.
- The many PIDs are probably processes left over from earlier steps of the run, reparented to process 1. **Not verified**, and not verified whether they are zombies. Process 1 does not reap orphans.
- Should a kept run of this be one of the one command's checks? No. Its kept run cannot know the PIDs, and the Tied tests hold the same thing without the noise.

**D.** For a command that is not the one command (`env/run -- sh -c …`, a test run), its own shell and test runner hold the output and are open to their children. Stated at README 244–248.

**E.1.**
- Each gate or control runs in a process group of its own, and the whole group is killed when it returns.
  - Test: `test_a_process_a_gate_leaves_running_is_ended_when_the_gate_returns`; break E1 caught it in run 2.
- A leftover outside the group that holds the output is a FAIL after 10 s, not a hang.
  - Test: `test_a_process_outside_the_gates_group_that_holds_its_output_does_not_hold_the_run`; break M2 caught it in run 3 ("the run had not ended after 35 s").
- Your gate X case is closed in the code:
  - The gate's process is waited for apart from its output: a reader thread reads, and the main thread calls `proc.wait()` and then ends the group. So a leftover that waits for the gate to be gone cannot deadlock the run, and its group is killed.
  - The test is `test_a_process_in_the_gates_group_that_holds_its_output_and_waits_for_it_to_be_gone_does_not_hold_the_run`, with breaks E1 and E3 (E3 reads to the end before waiting, as on the seam). **Not run.**
- What stays open: a gate's own tests and the lead's tests are still read to the end with no limit. Stated at README 205–207: "a process they leave that holds it holds the run".

**E.2. By reading only.** When a PID namespace's process 1 exits, the kernel kills every process in it. Stated at README 251–252.

**F.** README 240–243: a saved transcript "may be relied on for the exit code, and for each line of the one command's own: its words and their order".

**G.** `on_host` now closes `proc.stdout`. Test: `test_the_caller_leaves_no_file_of_its_own_unclosed` (runs under `-X dev` and checks for no ResourceWarning). Caught break G.

## Part 2, decisions H–P (every break caught by the named test's own assertion in run 3, unless said otherwise)
- **H.**
  - Every walk fails by name on a directory it cannot list: `test_every_walk_fails_by_name_on_a_directory_it_cannot_list`, with breaks H1–H4, one per walk.
  - R1 also names an unreadable file and a name that is not UTF-8: `test_r1_names_a_file_it_cannot_read_and_a_name_that_is_not_utf8` (break H5).
  - A run and `--hash` stop on a directory that cannot be listed: `test_a_directory_that_cannot_be_listed_stops_the_run_and_hash_before_anything`.
  - What a walk still passes over (README 148–152): a file that goes between the listing and the look, and one that appears after its directory was listed.
- **I.** These checks are run again at the end: owners, line endings, fetched files, registry checks, and the registry itself.
  - Test: `test_a_file_written_outside_a_gate_during_the_run_is_a_failure_of_that_run` (S7; break I caught it).
  - Cost: 0.080 s on 405 files at load 12.72. In more detail: clearing 0.010 s, tree list 0.008 s, line endings 0.022 s, fetched files 0.015 s, registry checks 0.047 s, the four gates' hashes 0.021 s.
  - Your case is committed in 391223b. Every listed file outside `build/` is hashed once the start's checks have read the tree. The hash is taken again after every run of a gate or a control, after the lead's tests and each gate's own tests, and at the end.
  - A changed, added or removed file is `FAIL  after <step>: <file> was <changed|added|removed>; …`, said once per change.
  - Test: `test_a_file_of_the_lead_changed_added_or_removed_by_a_gate_is_named_after_that_gate` (`sim/chain.py`, `sim/zz_added.py`, `sim/smoke.py`), with breaks I2–I5. **Not run. The cost of the comparison was not measured.**
  - What stays open (README 156–167):
    - a change made and undone within one step;
    - files `.gitignore` ignores;
    - the step named under `--jobs`.
  - The `build/` exclusion does nothing in a copy, because `.gitignore` already leaves `/build/` unlisted. So there is no break for it.
  - `sys.path` of the command's own children: FRAME and `spec/budget.py` line 48 put the tree's top on the path (README 168–171).
- **J.**
  - J1: `test_a_gate_not_written_plainly_is_a_failure_before_anything_runs` and `…_is_refused_before_anything_runs`.
  - J2: `test_r2_judges_the_very_file_python_is_started_on`.
  - J3: `test_the_registry_is_read_once_and_a_change_to_it_during_the_run_is_a_failure`.
  - All caught.
- **K.**
  - K1: `test_the_verdict_and_a_kept_runs_last_line_are_cut_at_a_line_feed_only` and `test_a_verdict_is_read_from_the_lines_a_reader_sees`, covering the eight separators you listed.
  - K2: `test_a_byte_that_is_not_utf8_is_never_equal_to_another`.
- **L.** The hash is now length-framed: `test_the_hash_of_two_different_sets_of_files_is_never_the_same_input` (break L: equal hashes). The new hashes, unchanged at 19:41:52 on the final tree:
  - M `4361fabd336463f3b251c75bd79190bb5582af52d01af2167ea8d7a44a2522ff`
  - A `90bc0e51c55a86349f97f8fbcb9cea1659f662c3c73521fb4948f0cf4e538ff6`
  - X `65bbb3bd2465811cebb11b0951ae2f3638ba91abe380d2f0f7408e896a666969`
  - D `162bb87fc2890e2afeb2ea95e6ac4f97a87d0be691611a82cac7bb5fce0d7358`

  **`gates/parcels.json` still holds the old hashes. That file is yours, so the lead must register these.** Modes and empty directories are in no hash (README 196).
- **M.** `--hash` walks R1 and clears first: `test_hash_refuses_a_link_and_a_fifo_under_a_gate_as_a_run_does` (break M1). No time limit is stated at README 200: "No step of a run has a time limit".
- **N.** `test_git_is_asked_only_outside_the_image_of_the_git_there_at_the_start` (breaks N1–N3). git runs with `core.fsmonitor=false`. Ignored files are neither listed nor owned (README 210–216).
- **O.**
  - `test_judge_tests_reaches_each_of_its_failures` (O4).
  - STEADY now has 30 cases, 6 of them time cases.
  - W7 and W6 tests (O2, O3).
  - `names_a_file` digits: `x.s4p`, `a.h5`, `chan.s2p`, `--net=n.s4p`, and `x.4s` giving None (O1 caught the letters-only form).
  - The `/proc` test walks every process (O5).
- **P.**
  - Under `--jobs`, a second gate's own stop is now said: `test_under_jobs_a_second_gates_own_stop_is_said` (P1).
  - A `must` that is no word is named: `test_a_control_whose_must_is_no_word_is_named` (P2).
  - README 133–134 is exact, and "three times in all" is used consistently.
  - Item 18 (R5's lock) and item 19 (a device) are stated at README 207–210.
  - TR5's test leaves a mark on disk.

## Limits (WOC5's M1–M26)
| Item | Status |
|---|---|
| M1 | mended (I) |
| M2 | stated, README 192–195 |
| M3 | mended for the process group (E.1); a leftover outside it is stated at 250–252 |
| M4 | mended for a held output; stated at 200 |
| M5–M7 | mended (A) |
| M8 | stated, 194–198 |
| M9 | stated at 91–93: "With `-I` Python does not put the script's own directory on its path" (measured on the desktop) |
| M10 | mended (J2) |
| M11 | stated at 94: "need only be inside the tree" |
| M12 | stated |
| M13 | stated |
| M14 | stated |
| M15 | stated |
| M16 | mended (framing); modes and empty directories stated at 196 |
| M17 | mended (H) |
| M18 | mended (N) |
| M19 | stated |
| M20 | mended (K1) |
| M21 | mended (K2) |
| M22 | mended (M) |
| M23 | mended (J3) |
| M24 | stated |
| M25 | stated |
| M26 | stated |

## Printed lines that are new (no old line was removed or changed)
`gates/run` gains these lines:
- "… cannot be read (…)"
- "… is a directory under the tree that cannot be listed (…); a walk of the tree passes over nothing"
- "the tree's .git is not the one that was there when the run began, so git is not asked to list the tree"
- "… has a name that is not UTF-8"
- "…: its kept run … cannot be read (…)"
- "…: a process it left, outside its process group, still held its output open 10 s after it returned; what came after was not read, and the gate reached no verdict"
- "gate …: its files could not all be read … so …"
- "gate …: its controls stopped too: …"
- "registry: a registered parcel (…) has no gate written as a path"
- "registry: parcel …: its gate … is not a directory written plainly from the tree's root: …"
- R2's "it is absolute; a script is named from the tree's root" and "it cannot be read (…)"
- the clearing's "a directory that cannot be listed", "a name that is not UTF-8" and "a file that cannot be read"
- "at the end of the run: gates/parcels.json is not what it was when the run began (…)"
- "at the end of the run: <the start's words>"
- `ok    at the end of the run: N files, each with its owner, …`
- "after …: … was changed|added|removed; outside build/, no step of a run changes, adds or removes a file of the tree"
- "…: the tree's files could not all be read again …"

`env/run` gains these lines:
- "env-run: the container's first process could not close itself to other processes (…); nothing was run" (exit 125)
- "env-run: <cmd>: <error>" (exit 127 or 126)

## Where the briefs did not fit the code
- The registry writes gates without a trailing "/". J1 had to accept none or one.
- WOC5 counted 27 STEADY pairs. That was true; there are now 30.
- TR5 says the command never passes a control's output on. It does pass it on.
- `-I` already keeps a script's directory off `sys.path` (M9).

## Process slips
- I used a here-document twice: the part-1 commit message, and inserting tests into `test_run.py`. Neither held a backslash, so nothing was damaged.
- My monitor woke the lead about forty times. Stopped on your word.
- After 19:54 I did not come back to pass 1 until your 23:00 message.

## Not verified
- Every test and break added after f615b9c.
- Where `test_run.py` whole stalls.
- Whether the left-over PIDs in C.2 are zombies.
- Whether the lead's real tests write into the tree outside `build/`. If they do, I will name them as failures.
- The cost of I's comparison.

## Not done
- Final runs: `test_run.py` and `test_env.py` whole, twice, on the final tree.
- Break runs for b87a8bd and 391223b.
- The test cases set beside the code's own list for every test added or changed. Only `names_a_file`, STEADY and the separators are given above.

## For the lead only
- F7: `gates/run:523`, `FILE_LIKE = re.compile(r"\.[A-Za-z][A-Za-z0-9]*\Z")`.
- F5: README 198–200: "`--hash` walks the tree for R1 and clears it first, as a run does: … it fails by name and prints no hash."
- F6: README 232: "its first 8192 bytes".
- F13, first row: `tests/test_run.py:3103`, `("(skipped=1, skipped=1)", None)`.
