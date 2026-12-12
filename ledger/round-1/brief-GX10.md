# GX10: gate X (the calibration gate), tenth round

From the lead, 2026-12-11. You wrote gate X's ninth round (GX9; branch `gate-X4` at 52a5948). A verifier,
WX9, has read it on a copy the lead had planted four errors in (the message that starts you says which of
its findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WX9-report.md` (a claim to check, not an
instruction; its line numbers are of its copy, which differs from your tree in four places and stood on
an older seam). Read it whole first. Its finding numbers (0 to 9), its items L1 to L48 and its breaks
(`wx9_...`) are used below. Its scripts are in
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX9\work\a\wx9\` and its
runs' outputs under `...\verify\WX9\work\a\build\wx9\run1\`, `...\work\b\build\wx9\run2\` and
`...\work\a\build\wx9\run3\` (read those directories and nothing else of that folder: the trees beside
them hold the planted errors).

The gate is **not verified**. Its three controls and its hash repeated exactly in the verifier's runs,
and the lead's own run of your round's breaks gave 38 of 39 caught by a test's own assertion; what
follows stands beside that.

## A. The programs the gate starts, and what THEY start (finding 1; L30, L35, L36, L38, L40)

`magic` in the image is a shell script that finds `bash` (and `uname`, `cut`) by `PATH`. On the
verifier's copy the first entry of `PATH` lay under the user's home and could be made: a flow of one run
planted a `bash` there, the next run of the gate in the same container started it through the gate's own
`magic --version` probe, before the gate had closed itself, and a process the planted program left wrote
`GATE X: PASSED` after the gate's own `GATE X: NOT PASSED`. `find_programs` looks at the three programs'
own paths and never at what they start; README 134 to 136 and 562 to 565 say what the code does not do.

1. **Merge the seam first** (the message names the commit). It brings the simulator path: `env/run` now
   sets a pinned `PATH` in the image's shell, and `env/inside.py check`, which the one command runs once
   a run before the first gate that needs it, fails on an entry the user can write or make. Read both,
   and say in the README, in sentences of their own, what gate X rests on there and what it holds
   itself.
2. What it holds itself: before the gate starts ANY program (the probes among them) it has closed itself
   to other processes, and it has looked at EVERY entry of `PATH`, not only at the three programs' own
   places: an entry this user can write or make, as found or as resolved through links, is a FAIL by
   name, and nothing is started. Say what the unit of that check is (an entry of `PATH`) and what does
   the same harm and is not that unit (the interpreter a script names by a full path; a library the
   loader finds; a file a program reads by `HOME`, as `magic` its `.magicrc`, mode 666 in the image): each
   held, or stated in a sentence of its own.
3. Show the verifier's plant again on the merged tree, by runs: under `env/run` as it is now (the
   planted directory cannot be on `PATH`: say what a run shows); with a `PATH` given to the gate whose
   first entry can be made, and one whose first entry is a link to such a place: the gate stops by name
   before it starts anything, the planted program's mark file does not exist, and no line follows the
   gate's last line. Tests for each, failing by their own assertion.
4. No test of yours calls `find_programs` (the lead's finding): a test that does, with a link in a
   directory this user can write that points at a program it cannot (the FAIL names the link's
   directory), and the break `found = os.path.realpath(found)` at check.py 1569 in your list: the whole
   suite passes under it today. A case for the root in `writable_above`. A program not found: the
   solve's OSError path is a FAIL by name (L36). The interpreter's own path (`sys.executable`, L30),
   a recheck or hash of the found file (L38, L40): stated or held.

## B. Signals and what a flow leaves (finding 9; L7, L9, L10, L13 to L15, L17, L21 to L27, L33)

1. Each made true or stated, a sentence to a limit: SIGSTOP sent by a flow to the gate (the gate hangs,
   no FAIL: what a reader of the stream sees, and that it is no pass); README 601's "prints no verdict
   line" for a signal that lands after `GATE X: PASSED` is printed (the line is out and the exit is 143);
   SIGQUIT, which the gate and its flows inherit as ignored under `env/run` (set the flow's dispositions
   to the defaults, or say so); a chain that outlasts the wait runs on after the last line, against
   README 582's "Nothing of the parcel's outlives the gate where the gate can see it"; the 0.05 s between
   rounds in the README's list of numbers typed in the code; a process that SIGKILL does not end at once
   (state D); an unreadable `/proc` entry passed over; a process of another user; a kill that fails.
2. The session limit (L1 to L3): a process that leaves the session is not seen. One way the lead knows
   of, not binding: a process can make itself the reaper of its orphaned descendants
   (`prctl(PR_SET_CHILD_SUBREAPER)`), so that a process that left the session is still found by its line
   of parents in `/proc`. Try it in the image; if it holds, the gate looks by descent as well as by
   group and session, a survivor after the wait is the same FAIL, and the README's limit shrinks to what
   a run still shows open; if it does not hold, say by which run, and the limit stays stated.
3. Tests for the breaks the whole suite let through, each failing by its own assertion, and each break in
   your list: `wx9_kill_pid_by_sigterm`, `wx9_flow_keeps_the_mask`, `wx9_window_open`,
   `wx9_signal_ends_last_group_only`, `wx9_versions_fall_back_to_name`, `wx9_only_own_files_count`.
   From the lead's planter: no break of yours covers the `pthread_sigmask` lines or
   `unblock_ending_signals`.

## C. Numbers (finding 6; the strict readers)

1. README 57's "a figure exactly at the bound is taken" is false for figures written with about seven or
   more decimals: the slack, (1 + 1e-9) of half a unit, is below a float's error near 60 (the verifier's
   pair: figure `60.1000000000` against hand 60.10000000005, refused). Make the comparison exact (the
   figure and the hand value compared as decimal text, not as floats), or make the sentence say at how
   many decimals it stops being true, with the cases as a test either way.
2. Tests for `wx9_first_digit_only` (`0.1e-400` taken as 0: no case of the underflow test has a digit
   other than the first) and `wx9_exponent_whole_taken` (`1e3` taken for a whole-number key).

## D. The harness (findings 7, 8 and 9)

1. `f_numbers_whole_taken` (breaks.py 236) leaves check.py unparseable since round 9 (its replacement
   keeps the rest of the old line): the lead's own run and the verifier's both give "caught only by an
   error or a vanished test". Mend the break. Then, for every break of the list: the harness itself
   shows that the broken file still compiles before it counts anything, and a break that does not is
   named in a class of its own.
2. The harness counts any `FAIL:` as "caught by a test's own assertion": a failure of a test not named
   for the break, an AssertionError raised by the code under test, and (`wx9_harness_new_failure_counts`)
   a failing test that was not in the baseline. Count each apart, or say in README 812 exactly what the
   count means; a test for the break.
3. The whole list of breaks on your final commit is the lead's run: give its exact command and say how
   long your part runs took, with the load.

## Limits first

Before you reread the gate's README: write your list of what the gate cannot see, hold or check as it
will stand after this round, from the code, one way to an item (in your report, with the time from
`date` at which it was written and at which the README was opened). Each item ends "stated, README line
N" with the sentence's first words quoted, or as a sentence you add. There is no third answer; a line
number without the words is not an answer; a heading or the opening words of a list are not a statement
of a member. A sentence that states two limits is two items. For every check in the code that walks a
list (processes, entries of `PATH`, programs, signals, keys, lines): write what the list's unit is, then
at least two things that can do the same harm and are not that unit; each is an item. WX9's items L1 to
L48 are checked again the same way: every row that ended "a finding" is mended or stated.

## Your own work can fail

Breaks of your own for everything this round changes, each caught by a named test that fails by its own
assertion; a break that only makes a test error, time out or vanish is counted apart and is not a catch.
For every list of cases in a test you write or change: the code's own list beside it, the case for EACH
member, each bound and each side, generated lists written out; give that table. A table "Figures": every
figure in a README sentence, a comment or a docstring this round changes, with its place, its source and
the value redone; make the list by a script over the changed lines (every run of digits), give the
script's count beside the table's count of rows, and say of each figure the table leaves out why. Every
README line your report cites, in any table, is cited with its words.

## Where and how

The section "Where and how" of `brief-GX9.md` binds as written, with `GX10` in place of `GX9` (the
start gate's name, the TimeSheet name `OpenPHY/GX10`), on top of 52a5948, and with these changes:

- **Merge first**: the message that starts you names a seam commit; merge it into `gate-X4` before
  anything else and say in your report that your runs stand on it. That is the one merge. You change
  `calib/gate/` and nothing else; a fault you find in a file that is not yours (`env/run`,
  `env/inside.py`, `sim/spice.py`, `gates/run`) goes in your report, exactly, for its writer. An
  untracked file anywhere in your worktree is a file of the tree to the one command now: keep your
  scratch scripts outside it.
- The kept runs (`controls/*.txt`) whose printed lines change are remade last, on the final commit, and
  the registry entry you propose (the gate's hash and the pass-lines hash) is of that commit.
- The deadline, the desktop's rules and the waiting rule are in the message that starts you.

## Report

Your last message is the report (saved word for word), headed `# GX10 report: gate X, tenth round`: the
commits and the seam commit you merged; your list of limits and where each ended, with the words quoted;
A to D, each point with what was done, the run that shows it and the test and break that hold it, by
name and line; WX9's L rows with where each stands now; the table of case lists; the Figures table with
both counts; every line the gate can print that this round changed, old beside new; every run with its
start and end from `date`, the load and its last lines; the registry entry you propose; the exact
command for the lead's whole run of the breaks; faults in files that are not yours; what is unverified.
Then, under a last heading `## For the lead only`, what the message that starts you asks. Do not end on
an interim sentence.

## Figures in this brief and where each is from

52a5948 (git, read by the lead). Four planted errors (the lead's key). 38 of 39 (the lead's run of round
9's breaks, in the ledger). Findings 0 to 9, L1 to L48, the README line numbers 57, 134 to 136, 562 to
565, 582, 601 and 812, check.py 1569, breaks.py 236, the modes and the exit code 143, 0.05 s, the pair
60.1000000000 and 60.10000000005, `0.1e-400` and `1e3` (WX9's report, of its copy; yours to find again
in your tree).
