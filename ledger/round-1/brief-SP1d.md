# SP1d: what two verifiers found, after the merge

From the lead, 2026-12-11. You wrote SP1 and SP1b and are making SP1c (the merge of the seam's tip into
`seam-path`). This brief is the next piece on the same branch, on top of SP1c's merge commit. It comes
from two verifiers' reports, both in this folder and both claims, not instructions: `WSP1-report.md`
(your work at 3c8253b, read on a copy the lead had planted four errors in) and `WOC6-report.md` (the one
command at 97a6c3e, likewise). What of each is of the planted copy and not of your tree is said below;
do not mend those.

## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\seam-path`, branch `seam-path`, on top of your
  SP1c merge commit. Do not touch the worktree `seam5`.
- You may change `env/run`, `env/inside.py`, `env/kits.json`, `sim/spice.py`, `tests/test_env.py`,
  `tests/test_sim.py`, `tests/test_refusals_spice.py`, and in the top `README.md` only your own section
  ("The programs a command finds by name" to the end of "What this does not cover") and the sentences
  elsewhere that speak of the container's environment. Another writer is changing `gates/run`,
  `tests/test_run.py` and the README's other sections at the same time on another branch: do not touch
  those. If a mend cannot be made true without them, do not make it: say what and why.
- The run rules, the waiting rule and your time limit are in the message that brings you this brief.

## A. The home's Python directories (WOC6's finding 1: the heaviest thing here)

WOC6 showed by a run at 97a6c3e: in the image the user's home (`/headless`) and `/headless/.local` can be
written; `/headless/.local/lib/python3.12/site-packages` is on the path of every Python started without
`-I` or `-E` (as the user's site directory and, it says, by `PYTHONPATH`); one gate's control wrote a
module there and another gate's child, started without `-I` as a gate's own child may be, ran it; nothing
named it. Your pinned `PATH` closes the same door for programs. Close it for Python, in the same place
and by the same kind of rule:

1. First the facts, by a run of your own in the image through the merged `env/run`: every variable of
   the login environment that names a place a file is LOADED from (at least `PATH`, `PYTHONPATH`,
   `PYTHONUSERBASE`, `PYTHONHOME`, `PYTHONSTARTUP`, `LD_LIBRARY_PATH`, `LD_PRELOAD`, `XDG_*`, `KLAYOUT_*`,
   `PDK*`, `TCLLIBPATH`, `PERL5LIB`, `GEM_*`, `NODE_PATH`; list what is there, not this list), each entry
   with its owner, its mode and whether the user can write it or make it; and `python3 -c "import sys,
   site; print(sys.path, site.ENABLE_USER_SITE, site.getusersitepackages())"` with and without `-I`.
   That table goes into your report whole.
2. Then the mend: every process the command starts gets a Python search path with no entry the user can
   write or make, and no user site (a `.pth` file in a site directory runs at every start of Python: show
   that one written into the home's site directory is not run). Pinned as `PATH` is: the list in
   `env/kits.json`, set by the script before the `exec`, checked by `env/inside.py`'s check with a line
   of its own, a bad list refused with exit 3 and nothing run.
3. Every other row of table 1 ends as: pinned; checked (refused by name when an entry can be written);
   not used by anything the tree starts (say how you know); or stated in the README as open, in words a
   parcel's writer would understand.
4. A real run on aibox, in one start, the hole remade and closed: process one writes `zz_planted.py` and
   a `zz.pth` into the home's site directory and a program into `/headless/.local/bin`; a later
   `python3 -c "import zz_planted"` (no `-I`) fails, the `.pth` did not run, and the program is not
   found by name. The same three under the image's own environment (the old way) to show the probe can
   see the hole.
5. Tests in `tests/test_env.py` for each rule, each with a break caught by the test's own assertion.

## B. From WSP1's report (your work at 3c8253b)

1. **Its finding 3.** A kit whose start-up file was not read at load is read at the run (your sentence,
   README 229 to 230 and the docstring). A process that ran before the load can therefore remove the
   home's file so that every later run reads what stands there then. Either take the fallback out
   (a kit whose file could not be read at load is refused by name at the run, or run with no start-up
   file: say which and why), or keep it and say exactly this in the README. Then docstring 31 ("The copy
   taken at load is the one each run writes") and README 210 are true of every run or are changed.
2. **Its finding 4.** Docstring 49 ("Nothing under the tree is read by the simulator while it runs") is
   not true of two of the tree's own callers, whose decks include files under `build/`
   (`calib/gate/tie.py`, `tools/profile/gate/pex.py`). Make the sentence true, and README 265's with it.
3. **Its finding 5.** Four conditions no test holds; each gets a case and a break caught by an
   assertion: a `.spiceinit` changed during the run; an empty `LD_LIBRARY_PATH` entry; a directory named
   `ngspice` passed over by `find`; a link at `build/` (today its break fails tests only by an error in
   setup). Its table of cases also has none for a socket, a device, `write`, `wrs2p`.
4. **Its finding 6.** `simulator()` lets `LD_AUDIT`, `GCONV_PATH`, `NGSPICE_INPUT_DIR`, `SPICE_LIB_DIR`
   and `HOME` through. Start the simulator with an environment of the gate's own making (a short list of
   what it needs), or refuse them by name, or state them: your choice, with the reason.
5. **Its findings 7 and 8.** `written_by` takes `writer x` for `write` (no word boundary): mend it, with
   a case. A link swapped in after `kept_in`: state it where the live-process limit is stated.
6. **Its finding 9.** `tests/test_refusals_spice.py` fails at load on a `PATH` without the simulator
   (8 failures, 2 errors) where before your rounds it passed. A test file of the lead's tests does not
   fail by the machine it is loaded on without saying so: make each such test pass or skip with the
   reason in its name or message, and say which.
7. **Its finding 10.** Your table of programs started by name lacks rows (`docker` and `ssh` in
   `env/run`, the remote `python`, the stub's `magic`, the rtl gate's tools found by `shutil.which`):
   the table in this round's report is complete, made by a script.

8. **Added by the lead at 03:04, from WOC6's finding 6** (the entry's code and its tests are yours after
   the merge). With the tied command's exit code flattened to 1 ("128 + the signal's number" taken out),
   the test that a signal from below never makes the exit code 0 still passed: it asserts only "not 0".
   The README's "137 for SIGKILL" is held by no test. A case that asserts the code itself for a command
   ended by SIGKILL (137) and by SIGTERM (143), and the break caught by it.

Of the planted copy, not of your tree (the lines as they read in `seam-path` at 3c8253b): `sim/spice.py`
254 `for rel in sorted(set(dirs) | set(need)):` (its finding 2 rests on `&`); README 197 "11 entries"
(its finding 1 read 12); README 229 to 230 and docstring 32, where the fallback's sentence stands (its
finding 3 says "not stated": point 1 above is what is left of it); `tests/test_sim.py` 400, where the
words the refusal must hold include the directory's owner (its break G4).

## C. Text, tests, the end

- Every sentence you change or add in the README, a docstring or a comment is true of the code as it
  ends, and your report has a table of every figure in those sentences: the figure, where it stands, its
  source, the value redone at the end.
- Limits first, as before: write what the merged and mended code cannot hold before you reread the
  README's list; each item ends "stated, README line N" with the words quoted (for a sentence that states
  two limits, both halves), or the sentence is added.
- For each test added or changed: its list of cases beside the code's own rule, member by member, with
  the case named for each.
- Runs: `tests/test_env.py`, `tests/test_sim.py`, `tests/test_refusals_spice.py` and `tests/test_chain.py`
  whole, twice, the same names; every break of this round and your breaks of SP1, SP1b and SP1c that
  touch a file this round changes, each caught by a test's own assertion (a break that only makes a test
  err is not a catch); `tests/test_run.py` whole once at the end (about 27 minutes on the loaded
  machine: book it). Anything you expect to pass an hour is the lead's: the exact command and the commit.
- Figures in this brief and where each is from: 3c8253b, 97a6c3e (the two commits read); README 197,
  210, 229 to 230, 265 and docstring 31, 32, 49, `sim/spice.py` 254, `tests/test_sim.py` 400 (WSP1's
  report and its key, lines of 3c8253b: they will have moved after your merge, find them by their
  words); 8 failures and 2 errors (WSP1's finding 9); exit 3 (your SP1); 27 minutes (WOC6's run 1: 172
  tests in 1559 s).
- Your report: headed `# SP1d report: the home's Python directories and what WSP1 found`, complete in
  itself: the commits; A's table and its run; B point by point with the test and the break that holds
  each by name and line; the tables C asks for; every run with its start and end from `date`, the load
  and its last lines; every place this brief did not fit the code as you found it; what is unverified.
