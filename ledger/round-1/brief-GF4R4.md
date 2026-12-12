# GF4R4: the rotator's gate (F4), fourth revision round

From the lead, 2026-12-11. You wrote gate F4's third revision round (commit c3d78cf on `gate-F4`). A
verifier, WF4c, has read it on a copy of your branch the lead had planted errors in (the message that
starts you says which of its findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WF4c-report.md` (a claim to check, not an
instruction; its line numbers are of its copy, which has your tree's counts of lines). Read it whole
first. Its finding numbers (F1 to F8), its own breaks (B1 to B18) and the items of its limits table (1 to
43) are used below. Its answer to the round's first question is yes with two gaps: run as `-I -B`, it
could not make a generator run code in the gate's process or pass a line of its own for the gate's. The
gaps and the tests that do not yet hold what the code does are this round.

## Where and how

The section "Where and how" of `brief-GF4R2.md` binds as written, with `GF4R4` in place of `GF4R2` (the
start gate's name, the TimeSheet name `OpenPHY/GF4R4`), on top of c3d78cf, and with these changes:

- The desktop's booked hours have ended; its rules for you stay as written there (no Python test, no
  Docker, no WSL; reading, writing, `git`, a command of a second or two).
- The start gate's slots are 20 seconds now. Run from a fixed copy of your commit made by
  `git archive <commit> | tar -x -C <new directory>`, never from the worktree while you edit it (the
  worktree holds an untracked `xp/` of yours: it is not part of the tree).
- A run is done when its notice arrives and its output file is there to read. Never write a notice of a
  task's completion yourself and never act on one you did not receive from the harness. No figure goes
  into your report that is not in a file of the run it is said to come from. The waiting rule and your
  time limit are in the message that starts you.
- In your harness and in your report a break is caught only when a test that passed on the unbroken tree
  fails by its own assertion. A break that only makes a test error, time out or vanish is counted apart
  and is not a catch.
- A run or a batch you expect to pass an hour is the lead's: say what it is, with its exact command and
  commit, and do not start it. If the TimeSheet refuses a booking because the project's cap is reached,
  say so in one line and end your turn's work.
- `sim/spice.py` is changed by another parcel on a branch beside the seam (the simulator found once, by
  a real path, and run in a directory of its own). It is not yours to change and is not on your branch
  yet. What your gate checks of the simulator by itself stays the gate's until the lead says otherwise.

## Limits first

Before you reread the README's list of what the gate cannot see, write your own list (put it in your
report), and set beside it WF4c's table (items 1 to 43) and its F7. **For every item, first write from
the code what the limit is, one way to an item (an item that names a list, such as "what the module check
cannot see", is as many items as the code has ways); then give the README line and quote the words that
say that item, or add the sentence. A heading, or words about something beside it, is not an answer.**
WF4c's items that ended "a finding", "partly" or "loosely" are each mended or stated: 22 (mismatch is as
the kit models it), 36, 37, 38 (the start-up file the gate rewrites for each run under `build/`, which a
process that left the session can reach), 41, 42.

## A. The gate refuses a start that is not isolated (F2)

With `-P -B` and an absolute `PYTHONPATH` outside the tree, a forged `argparse.py` printed
`GATE F4: PASSED`, exit 0. Only the lead's own environment could do that, and the README says the gate
"must be run as `-I`"; the gate does not check it.

1. `check.py` refuses, before anything of the tree or of the parcel is read and before any import that is
   not built in, a start whose `sys.flags.isolated` is not 1: by name, last line `GATE F4: NOT PASSED`,
   a code that is not 0. Say in the README what it cannot refuse even so (a module already loaded by the
   time the check runs; an interpreter that is not the image's).
2. Every Python child the gate, its tests' own gate starts and the harness start: `-I -B`, by a list made
   by a script over the tree (file, line, the argument list as written). The one test that starts the
   gate without `-I` on purpose stays and is named.
3. A test for each row of WF4c's table under F2 (the five kinds refused, plain `-B`, `-I` with
   `PYTHONPATH` set, and the two `-P -B` starts, which must now be refused), and a break for the new
   check.

## B. The simulator's place, each half held apart (F1 of the copy; B6, B7)

In your tree `simulator_dir` asks of the file and of its directory. No test holds the two apart: the
test builds a writable directory only, so the code can lose either half and pass (the planted copy lost
the file's half and your suite stayed green).

1. Cases, each alone, with the simulator a stand-in: the file writable in a directory that is not; the
   directory writable and the file not; a link in a directory that is not writable to a file that is; a
   directory that is not writable inside a parent that is (WF4c: "the parent is not looked at": look at
   every directory above, as found and as resolved, or state in the README why not and what it leaves
   open); a `PATH` entry that is a link to a writable directory; an entry that does not exist and can be
   made. For each: refused by name, and **the message names the thing that is writable** (the file, the
   directory, the parent), with a test that asserts the name.
2. **The narrowing of `PATH` after the generator is held by a test**: a generator that puts an `ngspice`
   on an entry that did not exist at the gate's start; the gate's simulator child is started with a
   `PATH` that does not hold that entry (assert the child's environment, not only the return value of
   `simulator_dir`). WF4c's B7 (narrowed to the simulator's directory first, the rest kept) and B6 must
   each be caught by this test's own assertion.
3. A break for each case of 1 and for 2.

## C. A test for every break WF4c made that none caught (F4)

Seven of its eighteen breaks of the round's new code went through. Each becomes a case that fails by its
own assertion and a break of your harness, named to its test:

| WF4c's break | what it took out | what the case must hold |
|---|---|---|
| B1 | `_read_as_a_directory` returns False | a relative entry, a relative zip, an absent relative directory, a link into the tree, a `sim/..` spelling, an empty entry: each refused BECAUSE of this function (a case where only it decides) |
| B2 | the real-path test of path entries | an entry that is a link whose real path lies in the tree |
| B4 | `_within` as a bare prefix | a sibling directory whose name begins with a directory's name (`/a/python3.12` and `/a/python3.12-extra`) |
| B5 | `late_modules` returns nothing | a module first imported after the generator ran: named on its note line or its FAIL |
| B7 | the narrowing of `PATH` | section B.2 |
| B10 | members outside the group named but not killed | a process the gate names is dead when the gate goes on (its PID asked, inside the test) |
| B18 | `run_named` writes a failed test as ok | a test of `run_named` itself with a test that fails and one that errors |

And from the planter's reading of your tree: `_read_as_a_directory` lets a relative entry that a zip
importer claims pass the refusal of relative places (README 265 to 266 says they are refused). Mend it or
state it, with a case.

`foreign_modules` at a namespace package, at a link out of and into Python's own directories: probe each
and write what it does; a case for each the gate must refuse.

## D. 0b in both directions and at its other members (F5)

Your tree's test has the case one nanometre down; the copy had lost it and the suite stayed green,
because the harness has a break for "only a smaller count" and none for the other direction.

1. A break "only a larger size counts" (a `sizes_changed` that counts growth alone), caught by the
   downward case's own assertion.
2. `sizes_changed` at its other members, each a case or a sentence in the README under "What 0b does not
   show" with what it leaves open: a changed model name with every size the same; a transistor removed; a
   transistor added and one removed (the count the same); two transistors swapped; a NaN in a size on
   either side (WF4c: "sizes_changed treats NaN as different, so a NaN netlist could pass 0b": say what
   refuses it first and hold that by a test through the gate, not by a call of the helper alone).
3. The kit-model name test: a name that begins `sg13` and is not one of the kit's (`sg13g2_x`) beside the
   one refused today.

## E. Rules between choices (F6)

WF4c fed eleven pairs of choices that no rule holds; all were taken silently, and one
(`code_setup_share` 0.9 with `code_hold_share` 0.9) reaches `deck.code_sources`, which raises a
`ValueError` that names no choice.

1. For each of the eleven pairs in its table: a rule in `PAIR_RULES` with a refusal that names both
   choices, a case at the edge and a hair past it on each side; or a sentence in the README saying the
   pair is open and what a run with it would print. Pair 2 of today's four gets its hair-over case.
2. **No choice or pair of choices ends in an error text that names no choice.** By a script: every
   `raise` in `deck.py` and in the code `read_choices` feeds, with the choices that can reach it; each is
   refused by `read_choices` first, or caught and printed as a FAIL that names the choices. A test that
   runs the gate (a stand-in, no simulation) with the `code_setup_share` pair and asserts the last two
   lines.
3. The README says how many pairs are held and that others are not, in those words.

## F. The text (F7, F8, and the figures)

- State, each in a sentence of its own under the gate's limits: `--long` was not tried under planting; a
  zombie of the generator's is not flagged; what item 38 above asks.
- "16.6 x 18" (README 83) depends on the drawn release: give the range (WF4c: 16.5 plus a draw in [0, 1))
  or the figure of the kept run, said to be of that run.
- The test of planted standard modules (`test_rule` 277): say in the README what it plants and where,
  and what it does not (optional names, `sim/`, `spec/`, `build/`, a run with a simulator), or add them.
- **A table of every figure in the sentences this round changes or adds, and in every README line your
  report cites: the place, the source, the value redone from the source.** A figure not in the table was
  not checked. README 277 to 279's "4 directories, 7943 walked" among them, from a run of this round.
- Every README line your report cites is produced by a script on the final tree, with the words found
  there.

## G. The end

- Everything else first; then remake the kept runs whose printed lines changed, each from a throwaway
  copy of your tree on the final commit and each compared with a second fresh run under the one
  command's masking.
- The gate's tests twice (the same names), and the breaks this round adds or touches with `--only`; the
  whole harness and the verdict run are the lead's: hand over each exact command and the commit.
- Your last message is your report, complete in itself, headed
  `# GF4R4 report: gate F4, fourth revision round`: the commit; your list of limits and WF4c's, and where
  each item ended, with the words quoted; sections A to F, each with what was done, the test and the
  break that holds it, by name and line; A.2's list; C's table with the test and break of each row; E's
  table of pairs; the Figures table; for every test this round adds or changes, its cases set beside the
  code's own rule member by member (generated lists written out); every run with its start and end from
  `date`, the load and its last lines; every place this brief did not fit the code as you found it; what
  is unverified. Do not end on an interim sentence.
- What the lead's start message asks about particular findings goes at the very end of the report under
  the heading `## For the lead only`, and nowhere else in it.
