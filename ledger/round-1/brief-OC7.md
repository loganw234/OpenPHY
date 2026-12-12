# OC7: the one command, seventh round

From the lead, 2026-12-11. The verifier of your sixth round and its mend, WOC6, has reported. It read a
copy of the seam (97a6c3e) the lead had planted errors in (the message that brings you this says which
of its findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WOC6-report.md` (a claim to check, not an
instruction; its line numbers are of its copy, which has your tree's count of lines). Read it whole
first. Its finding numbers are used below. This round is narrow: what is below, and nothing else.

## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\OC2`, branch `one-command-2`. **Merge the seam's
  tip first** (`git -C C:\Users\logan\source\repos\OpenPHY-parcels\seam5 rev-parse seam-5` gives it;
  97a6c3e when this was written), and say in the report which seam commit your runs stood on.
- You may change `gates/run`, `tests/test_run.py` and the top `README.md`, except the README's section
  on the programs a command finds by name and what that does not cover (the simulator path's section)
  and its sentences on the container's environment. **Another writer is changing `env/run`,
  `env/inside.py`, `env/kits.json`, `sim/spice.py`, `tests/test_env.py`, `tests/test_sim.py` and that
  README section at the same time on another branch: do not touch those.** WOC6's finding 1 (the
  home's Python directories) and the signal break of its finding 6 are that writer's and not yours. If a
  mend of yours cannot be made true without one of those files, do not make it: say what and why.
- The run rules, the waiting rule and your time limit are in the message that starts you.

## Limits first

As before: write, as a file and from the code, what the one command cannot see, hold or close before
you reread the README's lists; each item ends "stated, README line N" with the words quoted (a sentence
that states two limits is two items, each half quoted), or as a sentence you add. WOC6's own list L1 to
L29 is beside you: each of its items that ended "a finding" or "partly" ends in yours as one of the two.
And one comparison more, because a reading has just missed it: **every sentence of your own earlier
reports (OC6, OC6b) that says what the command cannot see, hold or close is found in the README by its
words**, in a table.

## A. Files that are listed nowhere (finding 5, and what is left of finding 4)

A `.git` directory below the top, and a directory named `.ledger` anywhere, are passed over by the
listing: a process wrote files with CR line ends into `sim/.git/` and into a new top-level directory's
`.ledger/`, and the run named nothing; no owner, no line-end check, no comparison. Decide and make it
so, in the image's walk and under git alike: a `.git` below the top is a failure by name (nothing in
this tree may have one) or is listed and compared as any directory; what `.gitignore` leaves out is left
out only where `.gitignore`'s own pattern says (a name anchored at the top is not left out below it).
Then the README names, one by one, every name and pattern a file can still hide under (each an item),
and says what a hidden file can and cannot become (it is not listed, owned, line-checked or compared;
can a gate or a test be made to load it?). A case for a deeper `.git` in every walk's test.

## B. A registry that crashes the command (finding 7)

A `kept` or an argument holding a NUL, or a name of 5000 characters, ends the run in a traceback where
the README promises "each fault a FAIL line naming the gate and the entry". Every fault of the registry
is a FAIL line: go through `registry_faults` and `path_in_tree` for every call that can raise on a
string the registry gives (`os.lstat`, `os.path` functions, `open`, `int`), in a table with the input
that raises it. Cases: a NUL, a name too long, a lone surrogate, in each field that holds a path.

## C. The listing under git (finding 9)

Outside the image the listing is git's (`ls-files ... --exclude-standard`), which also obeys
`.git/info/exclude`, the user's `core.excludesFile` and every nested `.gitignore`: a process can hide a
file it adds by adding a `.gitignore` beside it, for this run and every later one, and README 223's "as
outside git" is not true. Make the two listings one (the tree's own walk and the top `.gitignore`'s
rules in both, git asked only for what only git knows), or keep git's and fail by name on any ignore
rule that is not the top `.gitignore`'s; say which and why. `git` is found by name through `PATH`
outside the image: state it with the other things that are the caller's machine.

## D. Tests that do not hold their code (finding 6)

Each of these breaks left every named test passing; each gets a case that fails by its own assertion
under it: the verdict line stripped of every white space (no test ends a verdict with a form feed, a
no-break space or a vertical tab, which must NOT be dropped); the end's check of the fetched files
taken out of `checked_again`; `O_NOFOLLOW` taken out of the open (the look before it hides the break:
a case where only the flag can refuse); no comparison of the tree's bytes after a gate's own tests.
And the root guard on the test that takes a file's read permission away (WOC6's finding 10: the
`skipUnless` stands on a helper, not on the test).

## E. Text made true (findings 8, 10, 11)

- A gate's output is printed with no mark, so a gate can print whole lines that read exactly like the
  command's own (`ok    gate M passes`, `all checks passed (0 notes)`). The lead's decision: state it
  plainly where the README says what the output can be trusted for: only the LAST line and the exit
  code are the command's beyond doubt; any line before the last may be a gate's, whatever it says.
- The limit of 10 s on a held-open output holds only where the groups hold (Linux, Python 3.11 or
  later): say so in the sentence that gives the limit.
- Only the last 40 lines of a failing test run are shown: say so.
- "No file of the tree is opened by `gates/run` unless it is a regular file" is true of `gates/run`'s
  own reads; its children (the tests it starts, a gate's Python, the budget's child) open files of the
  tree with plain opens, guarded only by the clearing before the step: say so.

## The end and the report

- `tests/test_run.py` whole at the end (about 27 minutes on the loaded machine: book it); every break
  of this round and each earlier break of yours that touches a line this round changes, each caught by
  a test's own assertion (a break that only makes a test err is not a catch); `gates/run --hash`.
  A whole run of the one command with controls is the lead's.
- For every test you add or change: its cases beside the code's own rule, member by member; where it
  loops over a list, a slice or a range, what the loop yields written out.
- A table of every figure in a sentence you change or add: the figure, where it stands, its source, the
  value redone; its list made by a script from the README lines that differ from the seam's.
- Figures in this brief and where each is from: 97a6c3e (the seam's tip, read from the worktree's log at
  03:01); README 223 (WOC6's finding 9, a line of its copy); 10 s, 40 lines, Python 3.11 (its finding
  10); 5000 characters (its finding 7); 27 minutes (its run 1: 172 tests in 1559 s); L1 to L29 (its own
  list).
- Your last message is your report, complete in itself, headed `# OC7 report: the one command, seventh
  round`: the commits and the seam commit under them; your limits and where each ended; A to E, each
  with the test and the break that holds it by name and line; B's table; the tables above; every run
  with its start and end from `date`, the load and its last lines; every place this brief did not fit
  the code as you found it; what is unverified; and last a heading `## For the lead only` for what the
  start message asks about particular places, and nowhere else in the report.
