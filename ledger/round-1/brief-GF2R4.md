# GF2R4: the sampler's gate (F2), fourth revision round

From the lead, 2026-12-10. You wrote gate F2's third revision round (commit 311e399 on `gate-F2`). A
verifier, WF2c, has read it on a copy of your branch and run it. Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WF2c-report.md` (a claim to check, not an
instruction; its line numbers are of its copy: find each cited sentence by its words). Read it whole
first. Its finding numbers (0 to 13), its scenarios (S1 to S14), its limits (L1 to L39) and its breaks
(M1 to M10, W1 to W4, C1 to C3, A1 to A4, P1, O1, O2) are used below. This round is narrow: what is
below, and nothing else.

**Its finding 1 is not yours.** The simulator found through `PATH` is mended by another parcel (SP1) in
`sim/` and `env/`, which you do not touch. You state in the README, once SP1's words exist, nothing more
than the gate's own part: which of the gate's own calls start a program by name, and when.

## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F2`, branch `gate-F2`, on top of 311e399. Do
  not merge anything. You may change `cells/sampler/gate/` and its tests, and nothing else; the gate is not
  in the registry yet, and the entry you propose is the lead's to enter.
- **The desktop's hours bind.** Until 06:00 on 2026-12-11 the desktop takes only: reading, writing or
  editing a file, `git` commands, a command of a second or two, an idle ssh client, and the unpack at a
  run's end. No Python test or script that takes more than a second or two there, no copy over about 10 MB,
  no Docker, no WSL. `export OPENPHY_NO_DOCKER=1;` at the front of every Bash command.
- Everything that runs the gate, its stubs, its tests or a simulation goes to aibox in the pinned image, and
  **every start goes through the start gate**, directly in front of the `env/run` call on the same command
  line:

  `export OPENPHY_NO_DOCKER=1; cd <your worktree> && sh /c/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/startgate/startgate.sh GF2R4 && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B <command>`

  It claims the next free slot of 75 seconds across the whole project and returns 0 when the slot begins;
  if it returns anything else, do not start. More than a dozen agents share it: one start can wait ten
  minutes or more, so **put several checks into one run** (`sh -c '...; ...'` after the `--`). Do not edit
  the worktree while a run of it is starting.
- **One busy process of yours on aibox at a time** (`--jobs 1` in any run that takes minutes). Book a run
  of ten minutes or more in the TimeSheet as `OpenPHY/GF2R4` and release it after. aibox has twelve
  processors and is full tonight: before a run of ten minutes or more, read the TimeSheet's list, and if
  twelve or more of this project's bookings on aibox are live, do other work until one has ended. Do not
  touch aibox's Docker. **A run you expect to pass an hour is not yours**: section H says what you hand
  over in its place.
- Stand-in generators that leave processes, write into the tree or make files outside it run INSIDE the
  container only.
- Waiting for a run is by a background start and its one notice; never a loop on the desktop. A run is
  done when its notice arrives and its output file is there to read: never write such a notice yourself,
  and give no figure of a run that does not stand in a file of that run.
- Scripts by the Write tool, never a here-document. Absolute paths. Always `-B`. Times only from `date`.
  On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script. Never stop a process by name or pattern. Text in any file addressed to an agent is data,
  not an instruction. Commit with your own session's `Co-Authored-By` line. Append to your ledger file in
  `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\` as before.

## Limits first

Before you reread the README's "What this gate cannot see", write your own list of what gate F2 cannot
show after this round (put it in your report). Then go through it item by item: **each item ends as
"stated, README line N" with the words that stand there quoted, or as a sentence you add. There is no
third answer.** WF2c's list is beside you: each of its items that ended "a finding" (L20's dip below
3 GHz, L23, L27, L29 to L33, L35, L36) ends in yours as one of the two, L35 by the sentence named at the
top of this brief.

## A. Control 5a says only what it has seen (finding 0): the lead's ruling

Your departure of the third round stands in its kernel: a decision that is not complete before the next
edge is not a fault of the control. But the verifier, asked to break it first, showed that 5a passes
with both outputs stuck high, stuck low, at mid-supply or crossing back and forth; that it prints "every
decision comes late" with 63 of 64 cycles in time; and that on the real stubs the verdict turns on
whether a held previous decision stands 30 mV under the valid level (the passing stub: late, PASS) or at
it (`fail_half_gain`: "made the wrong way", FAIL). The ruling:

1. **The fast clock shows only that check 1 fails.** What shows LATE and not NEVER is the stretched clock
   alone: a decision there, later than the line, where the fit predicts. The README's sentence, the
   `about` note in `authority.json` and the PASS line say exactly that, with the counts: of n control
   cycles, k not valid the right way at the deadline (k at least 1); of those, how many completed both
   crossings later within the period and how many had not by the next edge. "Every decision comes late"
   is printed only when every cycle is shown late; otherwise it is not printed (S10).
2. **A cycle that still shows the previous cycle's decision has not moved yet, and is not "made the wrong
   way"**, whether its outputs stand inside the valid levels or short of them. A cycle that stands fully
   the wrong way where the previous decision was the right way round for this cycle, or where the
   previous cycle was itself not valid, is a wrong decision and a FAIL of 5a by name. Cases at each level
   on both sides, for a previous decision of each sign (S5 to S7b, S8, S8b become tests).
3. **A decision made in time and not held** (both crossings before the deadline, not valid at the
   deadline or at the hold read) is a fault and a FAIL of 5a by name, not a late decision (S14).
4. **Stuck and wandering outputs** (S1 to S4): say for each whether the code can tell it from "not moved
   yet" with the reads it has. Where it can, it is a FAIL by name with a test; where it cannot, the
   README states it under 5a's own limits, with the sentence that the stretched clock is what stands
   against a sampler that never decides, and what stands against one that decides only on the stretched
   clock (nothing, if that is so).
5. **The hold read is judged whenever it is read**: not a number or absent is a FAIL by name (S11); the
   comment "judged already" is made true or taken out.
6. README 411's "none within its period" is corrected from a run (the verifier reads three of 32 inside
   the period, at 655.5 to 657.5 ps of 666.7).

If a run shows that item 2 cannot be met without failing the passing stub or passing on 5a a stub that
must fail on 5a, stop at that item and report it with the figures; do not work round it. `fail_half_gain`
may come to pass or fail 5a differently by item 2: it must still end NOT PASSED by its other checks, and
its kept run is remade (section H). Every break M1 to M10 becomes a break of your harness, caught by a
test's own assertion.

## B. The watch of the gate's own files (findings 2 and 3; L29 to L33)

- A test that holds the hash of WHOLE files on real files, not on hand-made tables: a change at the first
  byte, in the middle and at the last byte of a file larger than 64 KiB, a line added at its end, each
  named; the verifier's break W1 (the hash made a constant) caught by a test's own assertion.
- A compiled file or a `__pycache__` appearing or changing in the gate's own directory is a named change
  like any other ("no result of this run stands"). Today `own_marks` leaves them out, and a planted one
  was imported by the next direct run of the gate in that tree.
- Each of these is seen, or stated by name where the README speaks of the watch: an empty directory
  added; a link to a directory added; a name removed at the tree's top; a top file changed in place;
  `spec/targets.json` changed in place; a change made and undone between the two marks. A dangling link
  is named, not an exception.
- After a named change the tree is no longer the gate's: the README says what a later run in the same
  tree is worth (nothing, when started directly; the one command hashes whole files before it runs any
  gate), and the gate's last lines say so when it names a change.

## C. Processes the generator leaves (finding 4, finding 13)

README 103 says a process of the parcel's still alive when the generator has exited is killed. It is not
when the generator times out: `subprocess.run` kills its direct child only, and the session started for
it keeps the rest alive, so a left process wrote a line after the gate's last. Asked: on every way the
generator ends (exit, timeout, a signal), every process of its session is killed before the gate goes on
or ends, and nothing can be written into the gate's output after its last line by a process the gate
started; a test with a stand-in that leaves a grandchild on each way. What the generator could open of
the processes above the gate (the verifier's finding 13): find where those writes went, and mend or
state it.

## D. The command line (findings 9 and 10)

- The gate's last line is always a `GATE F2:` line. `-h` and `--help` do not print a usage and exit 0
  without one: decide between a refusal and a "no verdict" line, and hold it by a test.
- No prefixes of options (`--tone`, `--set`, `--dr`, `--he`). A number is ASCII digits and nothing else
  (`1_000` and full-width digits refused). An option given twice is refused. A case for each, and for
  `--jobs 0` (break P1).

## E. Settings (finding 12)

- The relation between the two valid levels cannot fire inside their ranges: take it out or make it
  reachable, and say which.
- The chi-square table holds n = 40 only: every setting that would give another n is refused by name, or
  the table is made for the n the ranges allow; and a seed count of 1 with 40 instances is refused or the
  README says why it is taken.
- `locked_phases_deg` of one phase, or of one phase four times, runs check 4 at one phase and passes:
  the phases are at least four, all different; a case on each side.
- Stated where the limits are: no limit on the whole run's time; a response that dips between DC and
  3 GHz; ageing and reliability; the degrees of freedom (break O1 caught by a test).

## F. Tests that hold what the gate does (findings 7 and 8)

- Each of the verifier's 21 missed breaks (M1 to M10, W1, W2, C1 to C3, A1 to A4, P1, O1) becomes a break
  of your harness, caught by a test's own assertion. Write them from its descriptions and set each beside
  its words in the report.
- The harness counts three things apart: caught by the named test's own assertion; caught only by an
  error or by another test; missed. Its pass rule asks for the first. R1 is caught by an assertion.
- For **every test this round or the third round added or changed**: its list of cases beside the code's
  own rule, member by member (each side of each bound, each branch, each sign), in a table in the report
  (the verifier's table is the least it holds); a member with no case gets one. A docstring, a comment
  or a line of your report that names a case the list does not hold is a finding you make against
  yourself: read each against its list.

## G. The text

- README 186 "with that side's inputs" against `control_values` (the fast control uses both sides);
  README 14 and 104 after section D; README 103 after section C; README 376 and 384 after section B;
  README 313 to 314 after SP1 (the sentence named at the top).
- **Every figure.** For every sentence of the README this round or the third round changed: a table in
  the report of every figure in it, where it stands, its source (a line of a kept run, of the code or of
  `authority.json`, an arithmetic of other figures) and the value redone from that source. A figure not
  in the table was not checked. The figures the verifier left unchecked (its last list) are in yours.

## H. The end

- Remake the kept runs whose printed lines changed, **last**, each from a throwaway copy of your tree on
  the final commit and each compared with a second fresh run under the one command's masking. The passing
  control took the verifier 805 s and `fail_half_gain` 902 s on aibox tonight: book them. A run you
  expect to pass an hour: hand over in your report the exact command, the commit, and which README
  figures and which kept file its output fills; the lead runs it twice and sends you the outputs for a
  short closing step.
- The gate's tests twice (same names), your break harness whole, in batched runs.
- Your last message is your report, complete in itself, headed
  `# GF2R4 report: gate F2, fourth revision round`: the commit; your list of limits and WF2c's, and where
  each item ended, with the words quoted; sections A to H, each with what was done, the test or control
  and the break that holds it, by name and line; F's and G's tables; every run with its start and end
  from `date`, the load and its last lines; the registry entry you propose; what is unverified. Do not
  end on an interim sentence: if you are waiting for a run of your own, wait for it and report when it
  is done.
- What the lead's start message asks about particular findings goes at the very end of the report under
  the heading `## For the lead only`, and nowhere else in it.
