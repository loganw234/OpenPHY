# GD11: gate D, eleventh round: the import-path guard held whole, the time's arithmetic, and tests that hold round 10's code

From the lead, 2026-12-11. You wrote gate D's tenth round (GD10, 250c81c on `gate-D4`). A verifier, WD10,
has read it on a copy the lead had planted errors in (the message that starts you says which of its
findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WD10-report.md` (a claim to check, not an
instruction; its line numbers are of its copy). Read it whole first. Its finding numbers (1 to 8), the
rows of its limits table and its breaks (g1 to g5 and the others, by the names its report gives) are used
below.

The lead's decision: GD10 goes into the seam as it is, at the seam's next merge, with WD10's findings
open. This round does not hold the seam. Its answer to round 10's first question stands as the lead reads
it: under `python3 -I -B`, or as `gates/run` starts it, no file a parcel can write became code of the
gate's process.

## A. The import-path guard, held whole (findings 2 and 3)

1. Finding 3 first, because it is a fault of the code and of the text together: G3 does not stop a
   relative entry of the import path that is a zip file, and the README (its lines 209 to 210 in WD10's
   copy) says a relative place stops the gate. WD10 shows it with `PYTHONPATH` and `-P` and with the
   image's own relative entry, and says it is latent today (no name asked of the import system after the
   first tool process, in three runs). Check each of those four statements in your tree before anything
   else. Then decide and say which: the guard stops EVERY relative entry, whatever it names (a directory,
   a zip file, a file that is neither, a path that does not exist), or the README says exactly which kinds
   it stops and which it lets by and why that is safe. The lead's leaning is the first: an entry is judged
   by its text, not by what stands there when the guard looks.
2. A table in your report, made from the code and not from memory: every kind of entry `sys.path` can
   hold when the gate starts (the empty string, `.`, a relative directory, a relative zip file, a relative
   name that does not exist, an absolute directory inside the tree, one outside it, one that is a link
   into the tree, an absolute zip file, a `bytes` entry, an entry that is not a string), what G3 does with
   each, and the test case that holds it. A kind with no case gets one or a word why not.
3. Finding 2's rest: the parts of G3 WD10 found held by no test (its breaks g1: the `""` and `.` entries;
   g3: no `realpath` on an absolute entry; g4: the tree's top taken one directory too deep) each get a
   test that fails by its own assertion when the part is taken out, and each of the three goes into the
   harness. The relative clause is held in your tree by ONE subTest (the lead's planter found the same):
   give it the cases of the table in 2, and make the test's list of cases not depend on the test
   process's own working directory (a loop that can yield nothing holds nothing: assert that it ran at
   least the cases the table names, by count and by name).
4. A hook on the path besides its entries: say in the README, in its own words, whether G3 looks at
   `sys.meta_path`, `sys.path_hooks` and `sys.path_importer_cache`, and if it does not, who could have
   changed them before the gate's first line under `-I -B` (the lead believes nobody; write what the
   code shows, not this sentence).

## B. The time's arithmetic (finding 4)

1. WD10: the worst-case time in the README leaves the three version checks out (its figure 118,500 s
   against the README's 117,600 s), where the README's lines 182 to 186 of its copy say they are in. Redo
   the sum from `authority.json`'s own values with a script kept under the gate's tests, and make the
   README's figure the script's, with each term named (how many of which step at which limit).
2. A test holds the sum: it computes the worst case from the same values the gate reads and compares it
   with the number the README gives, so the text cannot drift from the settings again. If the README
   gives the sum in more than one place, the test finds every place (by a Python search for the digits
   with and without a thousands separator) and the report lists them.
3. `WHOLE_LEAST` and `WHOLE_MOST` are each pinned to a number by a test (WD10: no test does, in your tree
   too): the number written out in the test, not built from the constant, and one case a hair to each
   side of each end taken through the real command line.

## C. Tests that hold round 10's own code (finding 6)

WD10 made 24 breaks of its own on the gate: 9 caught by an assertion, 1 a time-out, 14 missed. For each
of the 14 and for the time-out, by its name in the report: a test that fails by its own assertion, and
the break into the harness; or, for one you judge cosmetic, the break's text quoted and a sentence why no
behaviour a parcel or a reader could meet changes. The lead expects a test for at least these: the
signal `end_group` sends; `Signalled`'s base class (what catches it and what must not); the names of the
real-time signals; `tool_run` putting the signal mask back; the comparison of a tool's version with the
expected one (a hair to each side, and a version line of another shape); `realpath` on the programs
found by name; rule 10's default edge. A break that makes a test only err, time out or vanish is counted
apart and is not a catch.

## D. The harness's own tests (finding 7)

WD10's twelve breaks of `mutate.py` and `outcomes.py`: five missed by the harness's own tests. Each of the
five gets a test of the harness that fails by its own assertion, named in your report beside the break.
Then say, from the code, what else in those two files decides whether a break counts as caught, as
applied or as not run, and which test holds each such decision: a table, one row a decision.

## E. The text (finding 8, and what the lead adds)

1. Finding 8's four, each stated in the README in its own words or mended, your choice said: a tool
   starts with INT and QUIT at their defaults; monitor lines of other forms are ignored and not refused;
   a JSON key given twice, and a 5000-digit integer, end in G0 (say what the reader sees); SIGSTOP and its
   kin hold the gate with no verdict (who then sees it: the one command's time limit, or nobody).
2. The sentence the lead's planted copy had lost is in your tree and stays: what is killed on a system
   without process groups (your README near its line 177). It states two limits in one sentence. Make it
   two sentences, so that each can be found by its own words.
3. The count of test ids the README gives (WD10's finding 5 is of its copy; your tree's count is to be
   taken again after this round's tests are in, by the command the README names, and the README's number
   made that run's).
4. The Figures table, made by a script this time: every run of digits in every README line this round
   changes, written to a file by a script you keep beside the report's runs; each a row with its source
   (a kept run's line, the code, `authority.json`, an arithmetic of other figures) and the value redone,
   or a word why it is not a figure (a line number, a date, a name).

## Limits first

Before you reread the README's own limits, write your own list of what gate D cannot see as it will stand
after this round, from the code, one way to an item, as a file; put it in your report with the time it
was written. WD10's limits table is in its report: each of its rows and each of your items ends as
"stated, README line N" with the README's own words quoted for EACH item (a heading, or a sentence that
states another limit beside it, is not a statement of this one), or as a sentence you add. There is no
third answer. Every sentence of your own report, outside that table, that says what the gate cannot see,
hold, check or close is in the README in words of its own: quote them.

## Your own work can fail

For every point above, at least one break of your own, each caught by a named test that fails by its own
assertion. A table in your report: each test you add or change, its list of cases written out (where a
test builds its cases by a loop, a range, a slice or a comprehension, what that yields, member by member),
and the code's own rule beside it, with every member, bound and side that has no case named as such. Run
the gate's tests twice on the final tree and compare the names. The whole break run is past an hour: it
is the lead's; run the breaks this round adds or touches and hand over the whole run's exact command and
commit. The whole of the controls is the lead's run: run only the controls this round adds or whose kept
run changes, and say which.

## Where and how

The section "Where and how" of `brief-GD9.md` binds as written, with `GD11` in place of `GD9` (the
TimeSheet name `OpenPHY/GD11`), and with these changes:

- The worktree `gate-D4` is at 250c81c. Work on top of it. Merge nothing unless the message that starts
  you says so, and say in your report which seam commit your runs stood on.
- Only files under `rtl/` that are gate D's own, as before. No file of another writer.
- The desktop: `export OPENPHY_NO_DOCKER=1;` at the front of every command; no Docker, no WSL and no
  Python test there; only reading, writing, editing, git and a script of a second or two. From 06:00 the
  desktop is shared with other projects' booked work.
- Every run goes to aibox through the start gate under the name `GD11`, started with the Bash tool's own
  background start, one process of yours at a time; booked as `OpenPHY/GD11` when ten minutes or more and
  released when it ends. If a booking is refused because the project's bookings are at their cap, do not
  start the run: say so in one line and end your turn's work.
- No waiting on the desktop of any kind: no `sleep`, no `until`, no `while`, no repeated `date`, no
  reading of an output file to see whether it has grown. After a background start, say in one line what
  you wait for and end your turn's work.
- A run is done when its notice arrives and its output file is there to read. Never write a notice of a
  task's completion yourself and never act on one you did not receive from the harness. No figure goes
  into your report that is not in a file of the run it is said to come from. Times only from `date`.
- A run you expect to pass an hour is the lead's: give its exact command and commit.
- Scripts by the Write tool, never a here-document. Where a search decides something, search with
  Python: on this machine a `grep` that finds nothing is not proof.
- If you are not done by the time the message that starts you gives, commit what stands and report with
  what is left.

## Report

Your last message is the report (saved word for word), headed `# GD11 report: gate D, eleventh round`:
the commit, `git status` and the gate's hash from `gates/run --hash`; the seam commit; your list of limits
and where each ended, with the README's words quoted for each item; A to E, each point done or not and
why, with the test that holds it and the break that test catches, by name and line; the table of the
import path's entries (A.2); the sum's terms (B.1); the table of WD10's fifteen breaks and what became of
each (C); the table of the harness's decisions (D); the table of tests and cases; the Figures table and
the name of the script's file; the tests twice and the breaks you ran, with last lines, the commit and
where they ran, each with its start and end from `date` and the machine's load; every place this brief
did not fit the code as you found it; what is unverified. Then, under a last heading
`## For the lead only`, what the message that starts you asks. Do not end on an interim sentence.
