# SP1e: the simulator path and the container's environment, a mend round after WSP2

From the lead, 2026-12-11. You wrote the simulator path's merge and its two mends (SP1c, SP1d; branch
`seam-path` at 37fe692). It is merged into the seam (`seam-5` at a0c5959), unverified. A verifier, WSP2, has
now read it on a copy the lead had planted four errors in (the message that starts you says which of its
findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WSP2-report.md` (a claim to check, not an
instruction; its line numbers are of its copy, which differs from your tree in four places). Read it
whole first. Its finding numbers (F1 to F10), its items L1 to L40 and its breaks W1 to W12 are used
below. Its scripts lie at the top of
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WSP2\work\` and its runs'
outputs under `...\verify\WSP2\work\a\build\wsp2\` (read those files and nothing else of that folder:
the trees beside them hold the planted errors).

The path is **not verified**, and the seam does not go to main with F1 open.

## A. No Python in the container runs a parcel's code before its own first line (F1; L11b, L11d, L20b to L20d)

What the verifier's runs show (not redone by the lead): the image puts a RELATIVE name on every Python's
search path (`__editable__.kqcircuits-4.9.14.finder.__path_hook__`, from a `.pth` of the image), and the
image's own start-up module imports `apport_python_hook`, which under `-I` no entry before the relative one
holds. A directory of that name at the tree's top, holding that module, is therefore run at the start of
every `python3 -I` whose working directory is the tree's top, before the script's first line: the
container's first process while it can still be traced, `gates/run`, each gate's checker and
`env/inside.py check` itself; a plant that takes its own directory away is seen by nothing. Your report
listed the case as "not tried" and said the danger was "only for children started without `-I`"; the run
shows the opposite.

1. **The property.** In a container started by `env/run`, no Python that anything starts there (with `-I`
   or without, in any working directory, by the entry, by a command, by a gate or by a gate's child) has
   on its search path, when it starts, an entry the container's user can write or make. A relative entry
   is one: it is made in whatever directory the Python is started in. The container's first process is
   shown first, and it must not rest on a check that is itself a Python started the old way.
2. How is yours. The lead's reading of two ways, neither binding: (i) the entry's own Python started with
   `-S` as well (no site, so no `.pth` and no start-up module; it needs the standard library alone), and
   that process, before it starts the command, makes sure by READING and not by importing that no `.pth`
   of the image's site directories gives an entry that is relative or writable; (ii) the image's `.pth`
   that gives the relative name hidden for the whole container by an empty read-only file mounted over it
   in `docker()`'s own arguments, with the first process looking that the mount took before it starts
   anything. Say what each tool of the image loses by your way (the editable package the `.pth` serves),
   by a run.
3. `env/inside.py check` fails by name on a relative entry of any Python it probes whether or not a
   directory of that name stands there (today it fails only while one stands, and README 361 to 363 says
   so of a plant that chooses to stay). The names a start asks for on its own (`apport_python_hook`;
   `msvcrt` by whoever imports `subprocess`; `_wmi`): each shown not to be found in any place the user can
   write, by the verifier's `-vv` trace made again.
4. Shown by runs, each with the plant lying in the mounted tree BEFORE the container starts and, again,
   with a plant that takes itself away: the first process; `gates/run --hash`; one gate's checker;
   `env/inside.py check`; a Python without `-I`; a Python started in `build/` and in a directory reached
   through a link. The plant's mark file must not exist after any of them. Tests for each that can run in
   the image, failing by their own assertion under a break that puts the entry back.
5. **`gates/run` is not your file** (its writer's round has just ended and is with a verifier). If the
   property cannot be had from your files alone, do not change `gates/run`: say exactly which of its
   lines would have to change and how, and the lead takes it to its writer. The same holds for any
   gate's own start of a Python child.
6. The README's sentences at 357 to 363 and the writer's-report claims above are made true, and what
   stays open is stated, each limit in a sentence of its own (a Python of another image; a tool's
   embedded Python, as klayout's, with what a run shows of its path).

## B. What a deck can make the simulator do (F4; L27c, L29, L37, L38)

A file of the tree that a deck includes ran a shell command inside the simulator
(`INCLUDED TREE FILE with .control shell: ran`). README 395 to 397 says such a file is "read where they
are". Refuse it, or state it: that an included file is code to the simulator (it can run a command, load
a library by `pre_osdi` or `codemodel`, `source` other files), whose files those are today (the two
callers the README names), and what holds them (their gates' hashes, by what the one command does: read
it on the merged seam). A measurement printed by `echo` or by an included file (L37) and the log's
failure words (L38): each stated or held.

## C. The checks that judge the environment (F7, F8, F9; L3c, L7, L15c to L15g, L16, L20f, L20h, L21a, L21b)

1. F7: `python_faults` takes the probe's printed line whatever the probe exits with. A probe that does
   not exit 0 is a fault by name; with section A, say in the README what a probe can still be made to
   say.
2. F8: `loader_faults` and `simulator()` name some variables and let others through (`GCONV_PATH`,
   `LOCPATH`, `NLSPATH`, `GLIBC_TUNABLES`, `OMP_TOOL_LIBRARIES`, `TMPDIR`, `TZ`). README 315 frames the
   refused list as the variables that name something the loader or the simulator reads. Either the list
   is made from a stated rule and the rest refused or pinned, or the sentence says exactly which are
   refused and that the others pass as they are; the verifier asks for the list of what ngspice itself
   reads from its environment: give it from a run (`strings`, `ltrace` or the like inside the image) or
   say it was not got.
3. F9: under a small environment the image's login files started `tr`, `cat`, `uname` and `id` by name
   from the home's directory, planted copies ran, and `/bin/python3` ran the home site's files. Your
   report's "Planted ran: none" is true only of docker's own environment and a new container: make the
   trace again under docker's own environment, and make the README's sentence say on what it rests.
4. F10 and the rows that ended "a finding": `pinned_list` (a trailing `/`, duplicates, `/`, `//`,
   `/usr/./bin`, `/tmp`, the home's directory, 3000 entries: each refused or stated); the entry's
   compiled-file prefix named with the shell's own process number, 1 in every container (L7); a tool's
   start-up file in its working directory when that is the tree (L3c: say whether any gate's `magic`
   runs there); `measures_of('tpd = 1.2.3')` raising IndexError; the four rows missing from `starts.md`;
   README 366's sentence on `klayout -v` and an autorun macro against your own report's "not shown".

## D. Tests that hold what the code does (F6, and the planter's findings of your own tree)

For each break of WSP2's that passed and is of your own tree (W1, W2, W3, W4, W6): a test that fails by
its own assertion under it, and the break in your list. From the lead's planter, of your own tree: no
test changes the deck or the start-up file to a text of the SAME length (your test appends); no test
holds `strays`' "(missing)"; the test of bad characters in a pinned entry (tests/test_env.py near 861)
has no backtick, backslash, newline or trailing slash; no case of `written_by` has a tab, a carriage
return or quotes. For every list of cases in a test you write or change: the code's own list beside it,
the case for EACH member, each bound and each side, generated lists written out; give that table.

## Limits first

Before you reread your README section: write your list of what this path cannot see, hold or check as
it will stand after this round, from the code, one way to an item (in your report, with the time from
`date` at which it was written and at which the README was opened). Each item ends "stated, README line
N" with the sentence's first words quoted, or as a sentence you add. There is no third answer; a line
number without the words is not an answer; a heading or the opening words of a list are not a statement
of a member. A sentence that states two limits is two items. For every check in the code that walks a
list (entries of a path, modules, files, variables, lines): write what the list's unit is, then at least
two things that can do the same harm and are not that unit; each is an item. **Where the README states a
limit as a list of members (the places the environment names that the user can write; the variables
refused; the home's files): write the members from a run first, every one the run shows, and set EACH
beside the README's list.** WSP2's items L1 to L40 are checked again the same way: every row that ended
"a finding" is mended or stated.

## Your own work can fail

Breaks of your own for everything this round changes, each caught by a named test that fails by its own
assertion; a break that only makes a test error, time out or vanish is counted apart and is not a catch.
A table "Figures": every figure in a README sentence, a comment or a docstring this round changes, with
its place, its source and the value redone; make the list by a script over the changed lines (every run
of digits), give the script's count beside the table's count of rows, and say of each figure the table
leaves out why. Every README line your report cites, in any table, is cited with its words.

## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\seam-path`, branch `seam-path`, on top of
  37fe692. **Merge first**: the message that starts you names a seam commit; merge it before anything
  else and say in your report that your runs stand on it. Nothing else is merged; nothing is pushed.
- You may change `env/run`, `env/inside.py`, `env/kits.json`, `sim/spice.py`, `tests/test_env.py`,
  `tests/test_sim.py`, and in the top `README.md` only your own section ("The programs a command finds
  by name" to the end of "What this does not cover") and the sentences elsewhere that speak of the
  container's environment. **Not** `gates/run`, `tests/test_run.py` or the README's other sections (the
  one command's writer's), and **not** `tests/test_refusals_spice.py` nor any other
  `tests/test_refusals_*.py` (another writer is re-quoting them against the seam now): if a test there
  fails because a line of yours changed, do not mend it; your report lists, word for word, every line
  your code can print or refuse with that this round changed or added, with the old words beside the
  new.
- The run rules, the waiting rule and your time limit are in the message that starts you.

## Report

Your last message is the report (saved word for word), headed
`# SP1e report: the simulator path, a mend round after WSP2`: the commits and the seam commit you merged;
your list of limits and where each ended, with the words quoted; A to D, each point with what was done,
the run that shows it and the test and break that hold it, by name and line; what your way costs each
tool of the image; WSP2's L rows with where each stands now; the table of case lists; the Figures table
with both counts; the list of changed printed lines, old beside new; every run with its start and end
from `date`, the load and its last lines; what must change in files that are not yours; what is
unverified. Then, under a last heading `## For the lead only`, what the message that starts you asks. Do
not end on an interim sentence.

## Figures in this brief and where each is from

37fe692, a0c5959 (git, read by the lead). Four planted errors (the lead's key). F1 to F10, L1 to L40, W1
to W12, the README line numbers 315, 357 to 363, 366, 395 to 397, the test line 861 and the package
version 4.9.14 (WSP2's report, of its copy; yours to find again in your tree). 3000 entries (WSP2's F10).
