# OC8: the one command, eighth round (DRAFT: the places marked [[ ]] are the lead's to fill before this is sent)

From the lead, 2026-12-11. The verifier of your seventh round, WOC7, has reported. It read a copy of the
seam (a0c5959) the lead had planted errors in (the message that brings you this says which of its
findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WOC7-report.md` (a claim to check, not an
instruction; its line numbers are of its copy, which has your tree's count of lines). Read it whole
first. Its finding numbers are used below. The one command holds the seam: nothing goes to `main` until
a verifier has read this round and found no way to a wrong PASS.


## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\OC2`, branch `one-command-2`. **Merge the seam's
  tip first** (`git -C C:\Users\logan\source\repos\OpenPHY-parcels\seam5 rev-parse seam-5` gives it;
  [[the commit when this is sent]]), and say in the report which seam commit your runs stood on.
- You may change `gates/run`, `tests/test_run.py` and the top `README.md`, except the README's section
  on the programs a command finds by name (the simulator path's section) and its sentences on the
  container's environment. `env/run`, `env/inside.py`, `env/kits.json`, `sim/spice.py`,
  `tests/test_env.py`, `tests/test_sim.py` are another writer's: [[whether that writer's round is merged
  into the seam's tip named above, and what its report asks of `gates/run`]]. The files under
  `tests/test_refusals_*.py` and `tests/fixtures/refusals/` are a third writer's: do not touch them; say
  in your report which lines of `gates/run` and of the README you changed or moved, because that
  writer's list quotes them. If a mend of yours cannot be made true without a file that is not yours,
  do not make it: say what and why.
- The run rules, the waiting rule and your time limit are in the message that starts you.


## Limits first

As before: write, as a file and from the code, what the one command cannot see, hold or close before
you reread the README's lists; each item ends "stated, README line N" with the words quoted (a sentence
that states two limits is two items, each half quoted; a heading or the opening words of a list are not
a statement of a member), or as a sentence you add. For every check in the code that walks a list
(files, directories, patterns, registry entries, gates, lines of an output): write what the list's unit
is, then at least two things that can do the same harm and are not that unit; each is an item. WOC7's
own list is beside you: each of its items that ended "a finding" or "partly" ends in yours as one of the
two. Every row K of your own last list is found again in the README by its words. And one limit your
list did not hold, found by the lead's planter: README 178 to 179, "though the next gate may already
have imported it", has no row.


## A. What WOC7 found

[[THE LEAD WRITES THIS SECTION FROM WOC7'S REPORT: each finding of the writer's tree, most serious
first, with what is asked (mended with a test at both sides, or stated in a sentence of its own); the
findings that come from the planted errors are left out here and named in the start message.]]


## B. Found by the lead and the lead's planter in your tree (whatever WOC7 reports)

1. **An ending rule's dot.** Nothing holds that an ending rule of the listing leaves out only names
   that end with the dot AND the ending: with the dot taken out of the pattern at `gates/run` 176
   (`IGNORE_ENDING`), every test passed (the planter's trial: the whole of `tests/test_run.py`). A case,
   in every walk's test, of a file whose name ends with the ending's letters and has no dot before them:
   it must be listed, owned, line-checked and compared like any file.
2. **A `?` in a directory rule** is refused by the code and named at README 243; no case holds it.
3. **A file of an ignored ending at the tree's top**: the listing test has such a file below the top
   only.
4. The `hidden` tuple of the listing test (near `tests/test_run.py` 3333): set its members beside the
   code's own rules, one member for each rule and each place a rule can match (at the top, below it, in
   a directory of that name, a file of that name), and give the table.


## C. What is alive beside the command (the lead's questions, from readings of other gates this night)

Two verifiers of cell gates showed tonight what a process of a parcel can do when it is left alive, or
runs beside the gate, as the same user: it stopped a gate with a signal and let it go on, rewrote files
the gate read later in the same run and put them back, and held a gate stopped with no FAIL from
anything. Each gate is being asked what it leaves; this is the same question for the command, which
starts every gate. For each of the four: mend it with a test that fails by its own assertion, or state
it in a sentence of its own in the README, and say in the report which you did and why.

1. **A survivor.** The code says a process that leaves its group is not ended by the command (`gates/run`
   near 1086). After a step has ended and before the next begins, and before the last line: is
   anything alive that the command did not start and that is not above it? In the image the command
   can see every process there is: can a survivor be a FAIL by name there, ended before the next step
   begins? Is the ending bounded (how long is waited, and what is said of one that cannot be ended)?
   What is said where it cannot be seen (outside the image)? Until this is answered, what is within a
   survivor's reach while the NEXT gate runs: that gate's files between the command's reading of them
   and the gate's own loading, with the file put back before the tree is compared; `build/`; the kept
   runs; the registry? Say which of these the comparison of the tree's bytes sees and which it cannot.
2. **A step held stopped.** No step has a time limit. A gate, or the command itself, stopped by a signal
   from a process of the same user waits for ever with no FAIL and no word. It is not a wrong PASS; it
   is not stated. State it, or bound it; if you bound it, the bound's source and what ends when it is
   passed. And the question behind it: every place where the command reads a thing and later acts on
   what it read (a gate's hash and then its start; the tree's bytes and then a step; a kept run and
   then a comparison), in a table, with what a process that can stop and start the command at chosen
   moments gains at each.
3. **Steps that overlap.** With `--jobs` above 1, two gates' steps run at once: what can one gate's
   child do to another gate's files while that gate loads them, and which lines of the output would
   show it? Does the README say which run is the one that counts (the lead's deciding run is made
   with `--jobs 1`), and does anything hold a reader to that?
4. **What reaches a child, and the command's own start.** A table, from a run that prints them from
   inside each kind of child the command starts (a gate's checker, a gate's tests, a control, git, any
   other): the interpreter's options (`sys.flags`, `sys._xoptions`), `sys.path` entry by entry, the
   working directory, and every variable of the environment with where its value comes from. Then the
   command itself: started with an `-X` option of the caller's (a compiled-file prefix in a place a
   parcel's process can write; `frozen_modules=off`; `importtime`; `dev`), without `-I`, without `-B`,
   or by `runpy` or an import and not as a file: for each, does it refuse by name, go on safely, or go
   on in a way a planted file could use? A verifier forged a cell gate's PASSED tonight with
   `-X pycache_prefix=` and a forged compiled `argparse`, the gate having checked `sys.flags.isolated`
   only. [[What the simulator path's round says of the search path's relative entry, if it bears on
   this point.]]


## D. From the refusal tests' writer, for this round

[[THE LEAD WRITES THIS FROM TR8'S REPORT, ITS SECTION FOR THE ONE COMMAND'S WRITER. As that list stood one
round ago (TR7-report.md, section D; its line numbers are of your sixth round's file): `main` calls
`tree_files()` outside `guard`, and `tree_files` can raise `Named`: a traceback where a FAIL is promised;
the tree's bytes are taken before `check_as_fetched`, `check_rates` and `check_targets`, so a file their
children change is named after the next step and not after the step that changed it; where `GROUPS` is
false, `reader.join(None)` waits for ever if a leftover holds the output; "must is %r" in
`check_controls` cannot be reached. Each: mended, or stated, or shown to be no longer so.]]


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

- `tests/test_run.py` whole at the end ([[how long WOC7's run of it took, and the load]]: book it);
  every break of this round and each earlier break of yours that touches a line this round changes;
  `gates/run --hash`. A whole run of the one command with controls is the lead's.
- Your last message is your report, complete in itself, headed `# OC8 report: the one command, eighth
  round`: the commits and the seam commit under them; your limits and where each ended, with the words;
  A to D, each point with what was done, the run that shows it and the test and the break that hold it,
  by name and line; C's tables; the table of case lists; the Figures table with both counts; the lines
  of `gates/run` and of the README that changed or moved (for the refusal tests' writer); every run
  with its start and end from `date`, the load and its last lines; every place this brief did not fit
  the code as you found it; what is unverified; and last a heading `## For the lead only` for what the
  start message asks about particular places, and nowhere else in the report. If a message of yours is
  cut off before its end, the next goes on from the cut, word for word. Do not end on an interim
  sentence.


## Figures in this brief and where each is from

a0c5959 (the seam's tip, read from the worktree's log at 05:55 on 2026-12-11). `gates/run` 176 and 1086,
README 178 to 179 and 243, `tests/test_run.py` 3333 (the lead's readings of the seam's tree and the
planter's report, planter-OC7-report.md). `--jobs 1` (the lead's deciding run). [[The figures of the
sections the lead fills.]]
