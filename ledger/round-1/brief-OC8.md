# OC8: the one command, eighth round

From the lead, 2026-12-11. The verifier of your seventh round, WOC7, has reported. It read a copy of the
seam (a0c5959) the lead had planted errors in (the message that brings you this says which of its
findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WOC7-report.md` (a claim to check, not an
instruction; its line numbers are of its copy, which has your tree's count of lines). Read it whole
first. Its finding numbers are used below. The one command holds the seam: nothing goes to `main` until
a verifier has read this round and found no way to a run that passes, or names nothing, where it should
fail by name. This round is narrow: what is below, and nothing else; no new mechanism.


## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\OC2`, branch `one-command-2`. **Merge the seam's
  tip first** (`git -C C:\Users\logan\source\repos\OpenPHY-parcels\seam5 rev-parse seam-5` gives it;
  a0c5959 when this was written), and say in the report which seam commit your runs stood on.
- You may change `gates/run`, `tests/test_run.py` and the top `README.md`, except the README's section
  on the programs a command finds by name (the simulator path's section) and its sentences on the
  container's environment. `env/run`, `env/inside.py`, `env/kits.json`, `sim/spice.py`,
  `tests/test_env.py`, `tests/test_sim.py` are another writer's, whose round is still out: do not touch
  them; if its report asks anything of `gates/run`, a message from the lead will follow. The files
  `tests/test_refusals_*.py` and `tests/fixtures/refusals/` are a third writer's, whose round is also
  still out: do not touch them; say in your report which lines of `gates/run` and of the README you
  changed or moved, because that writer's list quotes them. If a mend of yours cannot be made true
  without a file that is not yours, do not make it: say what and why.
- The run rules, the waiting rule and your time limit are in the message that starts you.


## Limits first

As before: write, as a file and from the code, what the one command cannot see, hold or close before
you reread the README's lists; each item ends "stated, README line N" with the words quoted (a sentence
that states two limits is two items, each half quoted; a heading or the opening words of a list are not
a statement of a member), or as a sentence you add. For every check in the code that walks a list
(files, directories, rules of `.gitignore`, registry entries, gates, lines of an output): write what
the list's unit is, then at least two things that can do the same harm and are not that unit; each is
an item. WOC7's own list (L1 to L29, R1 to R10, C1 to C3, M1 to M5, E1 to E4) is beside you: each of
its items that ended "a finding" ends in yours as one of the two. Every row K of your own last list is
found again in the README by its words, by a script, with the script's count beside your table's. And
one limit your last list did not hold, found by the lead's planter: README 178 to 179, "though the next
gate may already have imported it", has no row.


## A. What WOC7 found in your tree

1. **A `.gitignore` that is not UTF-8 (its finding 1).** `ignore_rules` raises `UnicodeDecodeError`,
   which is not `Named`; `tree_unchanged` catches `Named` only; two of its callers in `main` are under
   no guard (after the start's checks, and in `run_tests`): a byte appended by a child of the budget's
   check, or by the lead's tests, ended the run in a traceback with no FAIL line. Where it is guarded,
   the FAIL says "an entry is missing or has the wrong shape", which is untrue of a file that is not
   UTF-8. Every way the reading of `.gitignore` can fail (not UTF-8, a NUL, a directory, a link, a FIFO,
   unreadable, gone between the look and the open) is a FAIL line that says what is wrong, at EVERY
   place the listing is made: a table of the places (each call of the listing and of `tree_unchanged`,
   with what guards it) beside the ways. Its breaks M1 (the run goes on after a failed listing) and M3
   (only `Named` caught) passed your test: a case for each that fails by its own assertion, at a place
   after the first listing too.
2. **White space around a rule (its finding 5; its L10 to L12).** `line.strip()` lets `' *.py'`,
   `'\t*.md'`, a no-break space in front and a form feed behind stand for the bare rule: `' *.py'` hid
   every `.py` file, and a whole run with an unowned CRLF `.py` file gave no FAIL. git reads `' *.py'`
   as a pattern that begins with a space. A rule is read as its bytes stand: a line that is not exactly
   one of the three shapes (white space before it, after it, a BOM, a line separator in front) is a
   FAIL by name, or the README says in a sentence of its own exactly what is stripped and why that hides
   nothing git would list. Say which, and hold it with cases on both sides (the trailing-space rule of
   git, a `\ ` escape, a comment with a space in front).
3. **A `.git` at the tree's top (its findings 7, 8 and 12; its L3).** A top `.git` of any kind is
   passed over unnamed (a link to another directory, a FIFO, a socket, an empty directory), and a
   process made `.git/zz.py` at the top in the middle of a run: no FAIL. The README says "a directory,
   or a worktree's file". Decide and make it so: a top `.git` that is neither a directory nor a regular
   file is a FAIL by name; and a top `.git` that was not there at the first listing, or whose kind has
   changed since, is a FAIL by name at the next comparison. What stays open (files written into a `.git`
   directory that was there from the start) is stated in a sentence of its own. Its break O3 (the
   pass-over of a top `.git` file removed) passed both tests: a case that holds it.
4. **`.gitignore` changed in the middle of a run (its finding 9; its L13, L14, L16, L18).** A rule
   added by a process is named only as ".gitignore was changed", and the files the new rule hides are
   left out of the end's checks (299 files against 413). The run fails each time; what it says is less
   than what happened. Either every later listing of the run uses the rules as they stood at the first
   listing (so that what a new rule would hide is still listed, owned, line-checked and compared), or
   the README says in a sentence of its own that after `.gitignore` has changed the later checks see
   only what the new rules leave.
5. **The registry (its findings 10 and 11; its R1 and R3).** A key given twice is never seen (the last
   value is taken): a FAIL by name, or stated. A wrong-shaped field outside R3's fields gives a FAIL
   that names neither the gate nor the entry: name them, or make README 68's promise say what it covers.
   A gate that does not exist: say in the README that its entries are not looked at.
6. **Text (its finding 12 and points 4 and 5).** The comparison of the tree's bytes takes in neither a
   file's mode nor an empty directory, and README 213 says so only of the hash. The guard on
   `test_no_file_but_a_regular_one_is_ever_opened` now also requires Linux: say in the report that the
   test runs on no other system, and why that is right. Of a failing run of the tests only the last 40
   lines are shown, and in the verifier's run those were all a test's own prints, the failure's text not
   among them: true to the README; say in the README that the failure's own lines may not be among
   them, or show the head as well.
7. Its M4 (if `note_the_tree` fails, no later comparison is made): stated, or mended.


## B. Found by the lead and the lead's planter in your tree

1. **An ending rule's dot.** Nothing holds that an ending rule of the listing leaves out only names
   that end with the dot AND the ending: with the dot moved out of the group at `gates/run` 176
   (`IGNORE_ENDING`), every one of the 177 tests passed. A case, in every walk's test, of a file whose
   name ends with an ending's letters and has no dot before them (`sim/catalog` beside `*.log`): it
   must be listed, owned, line-checked and compared like any file.
2. **A `?` in a directory rule** is refused by the code and named at README 243 to 244; no case holds it.
3. **A file of an ignored ending at the tree's top**, and a `__pycache__` at the top: the listing test
   has each below the top only.
4. The `hidden` and `listed` tuples of the listing test (`tests/test_run.py` 3330 to 3333): set their
   members beside the code's own rules, one member for each rule and each place a rule can match (at
   the top, below it, a directory of that name, a file of that name), and give the table.


## C. What is alive beside the command: a table and its sentences, no new code

Two verifiers of cell gates showed tonight what a process of a parcel does when it is left alive as the
same user: one stopped a gate with a signal, rewrote files the gate read later in the same run, and let
it go on; the gate judged the forged files good. Your README states the pieces one by one (203 to 204,
a file changed and put back; 210, a process left running; 217, no time limit; 278 to 279, signals; 291
to 292, a process that left its group). What it does not say is what they come to together.

1. **A table**: for a process that a gate's or a control's child starts and that has left its group,
   alive while the NEXT step runs: each thing within its reach (the next gate's files between the
   command's hash of them and that gate's own loading; a file of the lead's the next gate imports;
   `build/`; the kept runs; the registry; `.gitignore`; the fetched directories; the run's output; the
   command's own process), which check of the command sees a change there and at which step, and which
   change-and-put-back no check sees. Beside each row the README's sentence, by its words. Then ONE
   sentence added to the README that says the sum plainly, in the place where a reader decides what a
   pass is worth. Add to the table every place where the command reads a thing and later acts on what
   it read (a gate's hash and then its start; the tree's bytes and then a step; a kept run and then a
   comparison), with what a process that can stop and start the command at moments it chooses gains
   there.
2. **For the lead, in the report and not in the code**: what it would take to make a survivor a FAIL by
   name inside the image, where the command can see every process there is (after each step, anything
   alive that the command did not start and that is not above it): how many lines, what could make it
   fail falsely, what it could not see. The lead decides after this round whether it is built.
3. **Steps that overlap.** With `--jobs` above 1 two gates' steps run at once, and one gate's child can
   change another gate's files while that gate loads them. Found in the README by its words, or a
   sentence added; and a sentence on which run is the one that counts (the lead's deciding run is made
   with `--jobs 1`).
4. **What reaches a child, and the command's own start.** A table, from a run that prints them from
   inside each kind of child the command starts (a gate's checker, a gate's tests, a control, the lead's
   tests, any other): `sys.flags`, `sys._xoptions`, `sys.path` entry by entry, the working directory,
   and every variable of the environment with where its value comes from. Then the command itself,
   started with an `-X` option of the caller's (a compiled-file prefix in a place a parcel's process
   can write; `frozen_modules=off`; `importtime`; `dev`), without `-I`, without `-B`, or by `runpy` or
   an import and not as a file: for each, does it refuse by name, go on safely, or go on in a way a
   planted file could use? A verifier forged a cell gate's PASSED tonight with `-X pycache_prefix=` and
   a forged compiled `argparse`, that gate having checked `sys.flags.isolated` only. A start the
   command should not go on from is a refusal by name with a test, or is stated.


## D. From the refusal tests' writer

That writer's round is still out; its report will hold a list for you, and the lead sends it on when it
comes. As the list stood one round ago (TR7-report.md, section D; its line numbers are of your sixth
round's file), each to be mended, stated, or shown to be no longer so: `main` calls `tree_files()`
outside `guard`, and `tree_files` can raise `Named` (your commit e260b4e speaks to it: say where it
stands with A.1's table); the tree's bytes are taken before `check_as_fetched`, `check_rates` and
`check_targets`, so a file their children change is named after the next step and not after the step
that changed it; where `GROUPS` is false, `reader.join(None)` waits for ever if a leftover holds the
output (README 221 to 222 states it: say so); "must is %r" in `check_controls` (WOC7's point 5 says the
line is now reached).


## Your own work can fail

Breaks of your own for everything this round changes, each caught by a named test that fails by its own
assertion; a break that only makes a test error, time out or vanish is counted apart and is not a catch.
For every list of cases in a test you write or change: the code's own list beside it, the case for EACH
member, each bound and each side, generated lists written out; give that table. A table "Figures": every
figure in a README sentence, a comment or a docstring this round changes, with its place, its source and
the value redone; make the list by a script over the changed lines (every run of digits), give the
script's count beside the table's count of rows, and say of each figure the table leaves out why. Every
README line your report cites, in any table, is cited with its words. A list you make by a script is
gone through whole: every entry a row or a word beside it.


## The end and the report

- `tests/test_run.py` whole at the end (WOC7's run of it: 177 tests in 1496 s, the load 27.62 at its
  start and 8.72 at its end: book it); every break of this round and each earlier break of yours that
  touches a line this round changes; `gates/run --hash`. A whole run of the one command with controls
  is the lead's.
- Your last message is your report, complete in itself, headed `# OC8 report: the one command, eighth
  round`: the commits and the seam commit under them; your limits and where each ended, with the words;
  A to D, each point with what was done, the run that shows it and the test and the break that hold it,
  by name and line; A.1's table; C's tables and C.2's answer; the table of case lists; the Figures table
  with both counts; the lines of `gates/run` and of the README that changed or moved (for the refusal
  tests' writer); every run with its start and end from `date`, the load and its last lines; every
  place this brief did not fit the code as you found it; what is unverified; and last a heading `## For
  the lead only` for what the start message asks about particular places, and nowhere else in the
  report. If a message of yours is cut off before its end, the next goes on from the cut, word for
  word. Do not end on an interim sentence.


## Figures in this brief and where each is from

a0c5959 (the seam's tip, read from the worktree's log at 05:55 on 2026-12-11). `gates/run` 176; README
68, 178 to 179, 203 to 204, 210, 213, 217, 221 to 222, 243 to 244, 278 to 279, 291 to 292;
`tests/test_run.py` 3330 to 3333 (the lead's readings of the seam's files at 05:56 and 06:05, and
WOC7's report for 68 and 213). 177 tests, 1496 s, the loads 27.62 and 8.72, 299 and 413 files, 40
lines, the finding numbers and the rows L, R, C, M, E (WOC7's report; of its copy). e260b4e (your
branch's log, read at 06:05). `--jobs 1` (the lead's deciding run).
