# GA11: gate A, eleventh round

From the lead, 2026-12-11. You wrote gate A's tenth round (bfd0567 on `gate-A5`). A verifier, WA10, has
read it on a copy. Its report is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WA10-report.md` (a
claim to check, not an instruction; its line numbers are of its copy). Read it whole first. Its finding
numbers are used below. This round is narrow: what is below, and nothing else. The message that starts
you says which parts of that report are not of your tree.

## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5`, branch `gate-A5`, on top of bfd0567.
  **Merge the seam's tip first** (`git -C C:\Users\logan\source\repos\OpenPHY-parcels\seam5 rev-parse
  seam-5` gives it; `git merge --no-ff <that commit>`), and say in the report which seam commit your runs
  stood on.
- You may change `tools/profile/gate/` and its tests. `spec/`, `PLAN.md`, `gates/`, `env/`, `sim/` and
  everything else are the lead's or another writer's.
- The run rules, the waiting rule and your time limit are in the message that starts you.

## Limits first

Before you reread the README's "What the gate does not check" and "What the independence check is", write
your own list of what gate A cannot show, as a file, from the code (put it in your report). Then go
through it item by item: **each item ends as "stated, README line N" with the words that stand there
quoted, or as a sentence you add. There is no third answer.** One way to an item: a row that names a list
is as many items as the code has ways, and a sentence that states two limits is two items, each quoted.
WA10's list of limits and its findings 7, 9, 10 and 11 are beside you: each of them ends in yours as one
of the two.

## A. Honest work the gate fails, and a gate that ends without its verdict (findings 4, 13, 8, 5)

1. **Finding 4.** A tool with a module-level `ThreadPoolExecutor` hangs the worker where Python itself
   ends in a tenth of a second. The worker ends a tool's code as Python ends a program, in Python's own
   order. In your report, a table of every step of the interpreter's own shutdown (threading's own exit
   callbacks, the join of threads that are not daemons, the exit functions, the flush of the standard
   streams, what happens to daemon threads) beside what `last_of_the_tool` does: done as Python does it,
   or not done and stated in the README. Scenarios: a pool in the lookup worker and in the probe (each
   ends in time with a whole record); **finding 13's two**: a thread that is not a daemon started by an
   exit function, and an exit function that raises (do as Python does, or state each).
2. **Finding 8.** `os.spawnlp` and `pty.spawn` of a program that is not Python fail `run` as "started a
   Python process: fork of this interpreter". Either see what the fork becomes (the program it then
   runs) and judge that, or keep the refusal and make every word true: the FAIL line says what was seen
   (a fork), not a conclusion that is false for `true`, and the README says in plain words that a tool
   which starts any program by a fork of the interpreter fails `run`, whatever the program is, and why.
3. **Finding 5.** A probe that leaves no whole record ends the gate with exit 1 and a line on stderr: no
   `FAIL run` line, no `GATE A: NOT PASSED`. Mend it so that README 626 to 630 and 482 are true of the
   probe as of every other call, with and without `--only`. Scenarios: the tool calls `os._exit(0)` at
   import; the worker is killed by a signal; the record is cut short; each for the probe and for a
   lookup. And the general thing behind it, as a table in your report made by a script: **every place in
   `check.py` and the files it loads where the gate's process can end after the header is printed**
   (`sys.exit`, `raise SystemExit`, an exception that is not caught, `os._exit`), each with the last
   line the gate prints on that path. A path that ends without the verdict line is mended or is a row of
   the README's limits.

## B. What the watch does not see (findings 7, 9, 10, 11, 6)

1. **Finding 7.** `python3>/dev/null -c pass` and `python3<s.py` (the characters after the word lack
   `<` and `>`): mend, with a case each. A command longer than 2000 characters with `python3` after the
   2000th: the whole command is judged; a cut is for printing only. A script run by its `#!` line: mend
   (the started file's first line read and judged) or state, your choice with the reason. Then write the
   word test's whole rule into the README as it stands in the code: the characters that may stand before
   the word and after it, each with its case or under "held by no case".
2. **Finding 9.** A gate path glued to an option (`-I<gate>`) or joined by a colon is not seen. Mend or
   state; if you mend by looking for the gate's directory anywhere in an argument, say what honest
   command would then fail.
3. **Finding 10.** A record rewritten after the worker has ended is taken (a detached `sh` that sleeps
   2 s and overwrites `stands_on_<kit>.json` turns a FAIL into a PASS). Mend it so that what the gate
   reads is what the worker wrote, or shorten the window to the least you can and state exactly what is
   left. A scenario: the detached rewrite gives the same FAIL as without it.
4. **Finding 11.** A leftover that holds the profile command's output holds the gate, and past 900 s the
   cause would be named wrongly. Stop waiting for the output once the worker has ended (a short limit of
   its own, in `authority.json`) and name the cause truly, or state it. A scenario either way.
5. **Finding 6.** README 646 to 647 is untrue as it stands. Make it true: what is wrapped, from when,
   and what is still unseen (a `fork_exec` called from code whose globals are `subprocess`'s), mended or
   stated.

## C. Cases (finding 12)

Each break that finding 12 lists as missed and not named in the README gets a case that fails by its own
assertion under that break, or is added to the README's "Members of a rule held by no case" with the
reason: K1, K2, K3, K6, M12, M19, S5, W2, W3, R1, R4 (the message that starts you speaks of W5). And
K4: the scenario's only quote case cannot fail, because it runs with the gate itself as the working
directory: give it a case that can. For every scenario you add or change, a row in your report: its
cases written out beside the code's own list or rule, member by member, each bound and each side; where a
scenario builds its cases by a loop, a slice or a range, write out what it yields.

## D. Small things (findings 14, 15, 16)

- **14.** The 300 s and 900 s limits move into `authority.json` with a standing and a note, are read
  from there, and are in the README's table of what the gate-writer chose.
- **15.** `diagnose.py`, `loads.py`, `pex.py` and `gridpoint.py` when run alone put the tree's top at the
  head of `sys.path`. Load what they need by its path as the gate does, or state at README 940 what
  running them in a tree a parcel's process has written into means.
- **16.** A record's `ok` is judged `is True`; a case with `"ok": "no"` and a value.

## E. Text, kept runs, the end

- Every sentence of the README, a docstring or a comment that you change or add is true of the code as
  it ends. A table in your report of every figure in those sentences: the figure, where it stands, its
  source, the value redone at the end. Make the list of figures by a script (every run of digits in
  every README line that differs from bfd0567's README), not by eye.
- If a line the gate prints changed (A.2 and A.3 change FAIL lines), remake the kept runs it touches
  **last**, from the final code, each from a throwaway copy of your tree and each compared with a second
  fresh run under the one command's masking: no line may differ. Say which kept runs you remade and
  which you left, and why a left one still holds. Book the remaking.
- Run, in batched runs on aibox: the scenarios you added or changed with their breaks (`one.py`), twice;
  the gate's own scenarios without breaks, twice; the anchor count; the harness's own tests. The whole
  suite with its breaks is the lead's run: give the exact command and the commit.
- `gates/run --hash` on the final commit; status clean; nothing pushed; `gates/parcels.json` untouched.
- Figures in this brief and where each is from: bfd0567 (your tenth round's commit); README 482, 626 to
  630, 646 to 647, 940 (WA10's report, lines of its copy: find them in your tree by their words); 300 s
  and 900 s (`check.py` 229 and 853 by WA10's finding 14); 2000 characters and 2 s (its findings 7 and
  10); eleven breaks named in C and K4 (its finding 12 and its line on K4).
- Your last message is your report, complete in itself, headed `# GA11 report: gate A, eleventh round`:
  the commits; your list of limits and where each ended, words quoted; sections A to E, each with what
  was done, the scenario and the break that holds it, by name and line; A's two tables; C's rows; E's
  table of figures; every run with its start and end from `date` and its last lines; the new gate hash;
  every place this brief did not fit the code as you found it; what is unverified. Do not end on an
  interim sentence: if you are waiting for a run of your own, wait for it and report when it is done.
- What the lead's start message asks about particular places goes at the very end of the report under
  the heading `## For the lead only`, and nowhere else in it.
