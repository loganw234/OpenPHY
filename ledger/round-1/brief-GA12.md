# GA12: gate A, twelfth round

From the lead, 2026-12-11. You wrote gate A's eleventh round (c01920b on `gate-A5`). A verifier, WA11, has
read it on a copy. Its report is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WA11-report.md` (a
claim to check, not an instruction; its line numbers are of its copy). Read it whole first. Its finding
numbers are used below. This round is narrow: what is below, and nothing else. The message that starts
you says which parts of that report are not of your tree.

## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5`, branch `gate-A5`, on top of c01920b.
  **Merge the seam's tip first** (`git -C C:\Users\logan\source\repos\OpenPHY-parcels\seam5 rev-parse
  seam-5` gives it; `git merge --no-ff <that commit>`), and say in the report which seam commit your runs
  stood on. The seam has moved since your last merge: `gates/run` now refuses a start without `-I` or with
  a compiled-file prefix (exit 2). Say whether anything of yours starts it otherwise.
- You may change `tools/profile/gate/` and its tests. `spec/`, `PLAN.md`, `gates/`, `env/`, `sim/` and
  everything else are the lead's or another writer's.
- The run rules, the waiting rule and your time limit are in the message that starts you.
- **Reproduce before you mend.** For each finding below, first a run of your own on your tree as it
  stands (after the merge) that shows it or does not; say which in your report. A finding you cannot
  reproduce is reported so, with what you ran, and not mended on the verifier's word.

## The lead's ruling on what the watch is (read this before A to G)

Eleven rounds have each found one more way round the watch (`run`), and each round has answered by naming
that way. That does not end. The README already calls the watch a tripwire; this round it says what that
means as **three classes**, at the head of "What the independence check is", in plain sentences a reader
cannot miss, and the lists under them are said to be examples and not the whole:

1. **The tool's code runs in the worker's own process, beside the watch.** It can change anything there:
   the watch's wrappers and hooks, the modules the worker uses to write its record (`json`, `open`), the
   record itself. A tool written to defeat the watch defeats it. The watch holds against a tool that
   does not try to.
2. **A start of Python is recognised from the command's text, by one pattern, and from the first lines
   of the file a command starts.** A spelling the pattern does not name (a variable, a quote, an escape,
   options written together, a link, a name made while the command runs) is not seen; and an honest
   command whose text holds the word where the pattern takes it is failed.
3. **What a process the tool left behind does after the worker has ended** is seen only as far as the
   code looks: say exactly how far, after A below.

Write the three in your own words, true of the code as it ends. From then on a new member of a class is
not a fault of the gate, and the next verifier is told so; what the gate must still never do, class or
no class, is in A, B and E: hang without a limit, end without its verdict where it says it gives one,
read or write through something a tool put in its way, or take a file from a place a parcel can write.

## Limits first

Before you reread the README's "What the gate does not check" and "What the independence check is", write
your own list of what gate A cannot show, as a file, from the code (put it in your report). Then go
through it item by item: **each item ends as "stated, README line N" with the words that stand there
quoted, or as a sentence you add. There is no third answer.** A row that names a list is as many items as
the code has ways, and a sentence that states two limits is two items, each quoted. WA11's table of limits
and its findings 1 to 8 are beside you: each of them ends in yours as one of the two.

## A. The record is not a file (findings 1 and 2)

A tool makes the record's path a FIFO and leaves a shell behind. With no writer the gate waits with no
limit and prints neither a FAIL line nor its verdict; with a writer the gate reads a clean record the
worker never wrote and prints PASS, every time.

1. What the gate reads as the worker's record is a regular file, opened without following a link and
   without blocking, with whatever else you can check of it cheaply (one name; written before the worker
   ended; its size as the worker's end left it): say what you check and what each check stops. Anything
   else at that path is a FAIL of `run` by name, with the verdict.
2. A table in your report, made by a script and then read: **every place where `check.py` or a file it
   loads reads, opens or waits on something a tool's process can make or hold** (the record, the
   outputs, a pipe, a lock, a directory listing), each with the limit that ends the wait and where that
   limit is from, or "none" and then mended. No read of the gate's may be without a limit.
3. The worker's leftovers: are they ended before the record is read or after? Is the ending bounded?
   What does the gate say of one that is still alive? Answer each from the code, and make README 748 to
   751 true: the window that is left, said without "short" and without "must watch" unless your run
   shows it.
4. Scenarios, each for the probe, a lookup and the profile command: a FIFO with no writer (the gate
   ends inside its limit with a FAIL line and the verdict); a FIFO with a writer of a clean record (the
   same FAIL); a link to a clean record elsewhere; a directory.

## B. The hand scripts take a file planted at the tree's top (finding 4)

`diagnose.py`, `loads.py` and `pex.py`, run with `-I -B`, import a `libref.py` planted at the top of the
tree: your last round's mend put the tree's top BEFORE the gate's directory, and the README and your
report say "last". Mend it so that no file at the tree's top, and none in any directory a parcel's
process can write, can stand in for a file of the gate's or of the standard library in any of the four
scripts; make the README's sentence true; and a test that plants `libref.py`, `json.py` and a module
each script imports from the gate's directory, at the tree's top, for each script. Say in one line how
the claim "last" came to be written without a run that showed it.

## C. What is judged (findings 5, 7 and 3, and three of the lead's)

1. **Finding 5 and the lead's own.** `os._spawnvef` called with the tool's own `func` is judged by
   `file` while the child runs the tool's code. And, read by the lead's planter in your tree:
   `fork_runs` takes the standard library's frame anywhere within 8 frames, so a tool that replaces
   `os.fork` or `pty.fork` with a function of its own could fork and run anything while judged as the
   harmless program. Judge a fork by its program only where the code that forks is the standard
   library's own, called as the standard library calls it; anything else is a fork. Or state it under
   class 1, with the reason. A case either way.
2. **Finding 7.** `${PY:-python3}`, `\python3`, `bash -lc`, `sh -ec` (unseen); `command -v python3`,
   `echo building the python bindings` (honest, failed). Each of the six ends in your report as mended
   with its case, or as an example under class 2. Mend one only where the change is small and fails no
   honest command you can think of; say which honest command each mend newly fails.
3. **Finding 3.** Named under class 1 (the worker's own modules replaced from inside).
4. **The `#!` line** (the lead's): no case holds that the WHOLE command reaches the reading of a started
   file's first lines. A case with a program started by a path longer than the cut made for printing,
   and one with such a path after `sh -c`; and the scenario's case "a file with no `#!` line" has the
   first line `print(1)`, which cannot fail if the `#!` test is dropped: give it a first line that
   would.
5. **The word's right side** (the lead's): no break adds `.` to what ends the word. Add it; it must be
   caught by the case `cat python3.txt`.

## D. Signals (finding 8)

The tool's process can send the gate a signal (it is the gate's child's child and can find the PID).
SIGTERM and SIGKILL end the gate with no FAIL line and no verdict; SIGSTOP holds it with no limit.
README 521 names the signals as coming from whoever started the gate. State that a tool's own process
can send them, what the gate prints for each, and what bounds a stopped gate (read `gates/run`, which
is not yours to change, and say in a sentence how it reads a gate that ends by a signal with no verdict
and whether anything of its ends a gate that is stopped; if nothing does, say so: that goes to the one
command's writer through the lead).

## E. Values and output (finding 14)

1. `ok: 1` and `ok: "yes"` at the probe give a `FAIL run` line with an empty cause, and then, by the
   verifier, `PASS run`. Reproduce it. One check never prints both; the cause is named; say what the
   verdict was.
2. `value: true` is taken as 1 ps and `"1e3"` as 1000 ps. A figure is a number: a truth value or a
   string is refused by name. Cases for each, and for every other place a figure of a tool's is read
   (a table of those places).
3. The tool makes `output_<kit>.txt` a link and the gate writes the command's output through it. The
   gate never writes through a link or onto anything a tool put there: mend, with a scenario whose link
   points outside the gate's build directory, and a table of every file the gate itself writes with how
   each is opened.
4. `time_limits`: `standing` and `note` are not required by the code. Require them or say so in the
   README's table.

## F. Cases and breaks (findings 11, 12 and 13)

- **11.** "30 of 80" scenarios turn a raising object's exception into false; the verifier counts 26.
  Give the script that counts it and its output, or the corrected figure.
- **12.** Your round's break "the command is not split at =" is the same edit as the older "an option's
  value is not split off", in the same scenario. Put one in its place that adds coverage, or take it
  out and say so. Of the other two pairs, one line each on why they stay.
- **13.** Each break the verifier lists as missed and the README does not name gets a case that fails
  by its own assertion under that break, or goes to "Members of a rule held by no case" with the
  reason: `by_popen` matched by the name `_execute_child`; the `#!` line read from the first 60
  characters; `-c` taken only right after the shell; `got["ok"] == True` (a case with `ok: 1`: asked
  for last round, and the case you gave was `"no"`); the two time limits swapped; `END = sys.exit`
  and `complete` taken when truthy, each missed by `worker_record_is_whole`; a profile command's
  missing record not kept as unwatched, missed by `output_and_record_are_the_workers`.
- For every scenario you add or change, a row in your report: its cases written out beside the code's
  own list or rule, member by member, each bound and each side; where a scenario builds its cases by a
  loop, a slice or a range, write out what it yields.

## G. The search path (the verifier's paragraph after its tables)

`sys.path` of the gate, of the workers and of the hand scripts holds a relative entry of the image's
(`__editable__.kqcircuits-4.9.14.finder.__path_hook__`), and the workers' working directory is one the
parcel can write. Does a directory of that name, planted in the working directory of each of those
processes, load a module (try one each process imports late)? Show it by a run. If it does, mend it
(no relative entry is left on the path of any of them) with a test; if it does not, say why in a line
of the README.

## H. Text, kept runs, the end

- Every sentence of the README, a docstring or a comment that you change or add is true of the code as
  it ends. A table in your report of every figure in those sentences: the figure, where it stands, its
  source, the value redone at the end. Make the list by a script: every run of digits AND every number
  written as a word (one to twenty, twice, both, half, a dozen) in every README line that differs from
  c01920b's README, with the script's count beside the count of your rows.
- **Line numbers in your report are found by a script at the very end**, from the final files, by the
  words that stand there: last round three README lines were cited one to five lines off and every
  scenario line after 230 was 8 off.
- If a line the gate prints changed, remake the kept runs it touches **last**, from the final code,
  each from a throwaway copy of your tree and each compared with a second fresh run under the one
  command's masking: no line may differ. Say which you remade and which you left, and why a left one
  still holds. Book the remaking.
- Run, in batched runs on aibox: the scenarios you added or changed with their breaks (`one.py`),
  twice; the gate's own scenarios without breaks, twice; the anchor count; the harness's own tests.
  The whole suite with its breaks is the lead's run: give the exact command and the commit.
- `gates/run --hash` on the final commit; status clean; nothing pushed; `gates/parcels.json` untouched.
- Figures in this brief and where each is from: c01920b (your eleventh round's commit); README 521,
  748 to 751, 1053 to 1057 (WA11's report, lines of its copy: find them in your tree by their words);
  8 frames (the lead's planter, reading `fork_runs` in your tree); six spellings (finding 7: four
  unseen, two honest); 30 and 26 of 80 (finding 11); 60 characters, and the cut made for printing
  (finding 13 and your own code: give its length from the code); 1 ps and 1000 ps (finding 14); four
  hand scripts (finding 4 names three that fail and `gridpoint.py` that does not); three classes (the
  lead's ruling above); eleven rounds (the ledger).
- Your last message is your report, complete in itself, headed `# GA12 report: gate A, twelfth round`:
  the commits; your list of limits and where each ended, words quoted; the three classes as you wrote
  them, with their README lines; sections A to H, each with what you reproduced first, what was done,
  the scenario and the break that holds it, by name and line; A's table, E's two tables, F's rows, H's
  table of figures; every run with its start and end from `date` and its last lines; the new gate
  hash; every place this brief did not fit the code as you found it; what is unverified. Tables come
  before prose. Do not end on an interim sentence: if you are waiting for a run of your own, wait for
  it and report when it is done.
- What the lead's start message asks about particular places goes at the very end of the report under
  the heading `## For the lead only`, and nowhere else in it.
