# OpenPHY

An open-source serial PHY, built as a generator: a designer gives it a process kit and it gives back a lane.
The plan of record is [PLAN.md](PLAN.md). Read it first; nothing here outranks it.

## State

Round 1 has begun. No circuit exists yet. What is in the tree is the plan, the research behind it, and the
files every parcel of round 1 shares.

| Place | What it is |
|---|---|
| `PLAN.md` | The plan of record, approved by the owner on 2026-12-09. |
| `research/` | The surveys' verified findings, the reports behind them, the reviews of the plan, and the script that computes the plan's figures. |
| `spec/` | The owning files. Each shared fact lives in one of them: the rates, the interface, the shape of a process profile and its one loader, the budget and the targets it writes, and the answer to whether a layout extractor may be used. |
| `env/` | The tool image, pinned by digest, the three kits with a hash of each kit file this project reads (`env/manifests/`), and `env/run`, which runs a command inside that image with the network off and never pulls. It holds each program there to one OpenMP thread (ngspice otherwise takes about seven cores a run, for the same figures). `python -I env/run --check` says whether the environment is as pinned. With `OPENPHY_ENV_HOST=NAME` in front, the same command runs on another machine that has the image (the tree is copied there over ssh, what the command wrote comes back, nothing is left there). |
| `sim/` | The one SPICE runner, what each kit's models need to be read, the ideal eight-phase clock source, and a smoke test: `python -I env/run -- python3 sim/smoke.py`. |
| `model/gate/` | Parcel M's gate, its authority, its stubs and the kept runs of its controls. |
| `third_party/` | Files fetched from others and kept byte for byte, each listed in `third_party/MANIFEST.json` with its source, licence and hash; the manifest's own hash is in the registry. |
| `gates/` | The registry of parcels and the one command. |
| `docs/` | The interface in words. |
| `tests/` | The lead's tests of the files above, and of the one command itself (each test breaks one thing in a copy of the tree and looks for the failure by name). |

## The one command

```
python -I gates/run
```

It fails by name if the tree and the registry disagree, if any file of a gate (code or data) has changed
without the registry changing, if a parcel's pass lines or the manifest of fetched files have changed without
the registry changing, if a file under `third_party/` (whatever its name) is not the listed file, if a file sits
under no owner, if a text file has a carriage return in it, if an owning file is not what its script writes or
uses a standing word outside `spec/standings.json`, or if a registered parcel's gate does not pass.
`python -I gates/run --controls` also runs each gate against its stubs: those that must fail and one that must
pass. A control counts only if the gate reached its verdict, and its output must be its kept run, a file under
the gate. `--controls=M,X` runs the controls of the named gates only (ids as in `gates/parcels.json`; an id that
is no registered parcel is refused before anything runs). A run that leaves out any registered gate's controls
is a part run: it gives no pass (exit code 3 if nothing failed), and a line beginning `PART RUN:` says whose
controls were run and whose were not; a gate whose controls stopped part-way (or were stopped by a changed hash)
counts as not run. `--jobs N` (N from 1 to 9999; only with `--controls` or `--controls=...`, and refused
otherwise or with `--hash`) runs the controls of up to N gates at the same time (one gate's controls still one
after another); each gate's output is held and printed whole, in the registry's order, the same lines a run with
`--jobs 1` (the default) prints, except where the walk of the gates stops (see R5 below): there the results of
controls that had started are printed after the FAIL that stopped it, and what they found counts; and a control
of any gate, an earlier gate's too, that had not started is not run, where a serial run would have run it, and
its gate counts as not run. The environment check is asked once, before they start. `python -I gates/run --hash`
is given alone (with any other option it is refused, exit code 2, nothing run): it prints each gate's hash, the
hash of its pass lines and the hash of each manifest of fetched files, which the lead enters in the registry when
one changes; a registry or a file it cannot read is a FAIL line by name, exit code 1.

Its rules, each held by a test in `tests/test_run.py`:

- **R1. Under the tree there are regular files and directories, and nothing else.** At the start of a run and at
  every clearing the whole tree is walked, passing over the tree's own top-level `.git` and nothing else of that
  name (the directories of fetched files are walked too), and a symbolic link of any kind, a regular file with
  more than one link, a FIFO, a socket, a device, or a `.git` below the top (a directory or a file: nothing in this
  tree has one) is a FAIL naming each, and nothing more is run. A gate's hash covers every file under its
  directory, whatever its name (one ending `.pyc`, one in a `__pycache__` or under a `.git` included).
- **R2. What the command hands to Python as a script is source text.** Just before each run of a gate's command or
  a control's script, the file is read and refused by name unless it is a regular file, decodes as UTF-8, holds no
  NUL byte, and begins neither as a compiled file does (two bytes, then a carriage return and a line feed) nor as
  a zip does (`PK` and 3 4, 5 6 or 7 8); that run is not run, a FAIL says why, and the walk goes on.
- **R3. A gate's own command is held as a control's is, and both live under the gate.** Before anything runs, the
  first word of every registered gate's `command` and of every control's `command`, and every `kept`, must be a
  regular file under that gate's own registered `gate` directory (and so under its hash), and every other argument
  that names a file must be a file or directory inside the tree; a registry that does not meet this is refused,
  each fault a FAIL line naming the gate and the entry, exit code 1, nothing run.
- **R4. An expected failure is not a pass.** The lead's tests and a gate's own tests pass only if unittest's last
  count is followed by `OK` alone or `OK (skipped=N)`, the exit code is 0 and not every test counted was skipped;
  `expected failures` or `unexpected successes` beside `OK` is a FAIL that says which, and the line for tests all
  skipped gives unittest's two counts and no more. A kept run that is not UTF-8 is a FAIL by name.
- **R5. Under `--jobs`, seeing that the walk has stopped and starting a control are one step.** Every stop of the
  walk of the gates (a failure to clear, or an entry that stops it) is marked under one lock, and a control's
  process is started under the same lock only if no stop is marked; so no control starts after a stop, in any
  gate, and a control that had started finishes and its result is printed and counts.
- **R6. A kept run is compared with what the gate prints line by line, lines ending at a line feed only; at the end
  of each line a space, a tab and a carriage return are dropped, and no other character; a time written ` in N s`
  (N ASCII digits) at the very end of a line is masked; and a line that is, whole, eight spaces, `python`, one
  space and a version of ASCII digits and dots (two numbers at least) with nothing after (as gates print
  `        python 3.12.3`) is masked whole; every other difference is seen.** A byte of the output that is not UTF-8
  is compared as itself (never as U+FFFD). A gate's verdict is read from the same lines a reader is shown: the last
  that is not blank, cut at line feeds only, a space, a tab and a carriage return dropped from its ends and nothing
  else; a kept run's last line is read so too.

A path in the registry is written from the tree's root with `/`: one that is empty, absolute, has a `..`, `.` or
empty part, or has a backslash is a failure by name. A gate's path so too (it may end with one `/`; one holding
white space, or naming no directory, is a failure too), before anything runs, and the registry is read once a run:
every check and the walk use that reading, and a change to it during the run is a failure at its end. The script a
command names is worked out once, and R2 judges the file Python is then started on; an absolute one is refused.
With `-I` Python does not put the script's own directory on its path (measured on 2026-12-10 in Python 3.12.15 on
the desktop: `json.py` beside a script is not imported in its place), so a module of the tree shadows a standard
one only in a process that puts the tree on its own path (below); a gate's process that does is the gate's. A
file a control's other arguments name need only be inside the tree: one outside the gate's directory is under no
hash of that gate. An argument names a file when its value (the whole argument;
for one beginning with `-`, what follows its first `=`; a `-` argument with no `=` names nothing) holds a `/` or a
`\`, or ends with a dot, an ASCII letter and ASCII letters or digits (`absent.py` does; `1.5`, `3c`, `x.7z` and
`absent.pý` do not). Every run also checks each control's entry: a name that is not blank once stripped and is no
other control's of the same gate, compared stripped; a `must` of `pass` or `fail`; and a kept run whose last line
that is not blank is the verdict its `must` calls for. The gates a run owes are those of the one reading of the
registry: a registered gate whose directory is not there when its turn comes (its controls, its own tests, or the
gate itself), whatever was printed about it before, is a failure by name each time, never dropped. A hash taken
earlier is not trusted later: just before a gate's own tests, each of its controls, and its run on the parcel's
work, the tree is cleared and then its hash and the hash of its pass lines are taken again and compared with the
registry, then its script is read (R2), then its process is started (R5); at the end of the run the tree is
cleared once more and every registered gate's hashes are taken again. A difference is a failure naming the gate
and the step, and that step is not run. A gate with no tests of its own (and its hash unchanged) gets a line
saying so.

The judge runs from source, in three ways, beside R1 and R2. First, `gates/run` imports nothing from the tree in
its own process: N, the band and the dividers of `spec/budget.py` are asked of a child process. Second, every
Python process the one command starts (the frame's, the budget's check, the lead's tests, a gate's own tests, a
gate, a control, the environment check, and on the far side of `env/run` the Python it starts in the image) runs
with `-I -B -X pycache_prefix=<dir>`, `<dir>` a fresh empty directory outside the tree made for that one process
and removed when it ends (in the image, a new name under the container's `/tmp`, which nothing has made); `env/run`
runs its own Python processes, on either side of `ssh`, so too, and `env/inside.py` starts its one Python child
(the version check) so too. With the prefix, Python reads a module's compiled file only under that directory,
never from a `__pycache__` beside the source, so a compiled file under the tree is not read by those processes,
however often and by whatever process it is written there (measured in the image's Python 3.12.3 on 2026-12-10,
and held by a test there). Third, at the start of a run and at every clearing (before every run of a gate, each
control included, before each gate's own tests, before the lead's tests, and at the end), what Python would load in
place of a source is refused by name: found by experiment in the image's Python, a compiled file (`.pyc`) outside
a `__pycache__` (loaded where no source of its name is; refused whether one is or not), an extension module (a name
ending `.so`, as `.cpython-312-x86_64-linux-gnu.so`, `.abi3.so` and `.so`, or `.pyd`; loaded before a source of the
same name), and a package directory (with an `__init__` of any of those kinds) beside a module of the same name
(the package is loaded). Measured as not loaded in place of a source: a `.pyc` beside its source, a `.pyo`, an
`opt-` compiled file, a `.pth` file, a `.pyw` and a `.zip` in a directory a module is imported from. Found by
experiment in the image's Python 3.12.3 (2026-12-10) for R2, given a path as its script it runs: a compiled file
under any name (`.py`, `.txt`) whose magic number is its own; a zip under any name holding `__main__.py` or
`__main__.pyc`; text with a zip after it (the zip's code runs); a directory holding `__main__.py`; and text that
is not UTF-8 under a coding line. R3 refuses the directory (it is not a regular file) and R2 the others (a zip's
headers hold NUL bytes, so text with a zip after it holds them too). The directories of fetched files are walked
for R1 and neither searched nor cleared otherwise: what is in them is held byte for byte by their manifests, and
they are compared by whole path components (`third_party2/` is not `third_party/`). At the start a find of R1 or
of the third way stops the run (exit code 1, nothing that runs Python from the tree run); at a later clearing it
is a failure as any failure to clear is. The clearing stays: every compiled Python file in the tree outside the
fetched directories is removed at each of those points; under `--jobs` each gate's thread does the same before
each of its controls, while the others run: a file another thread or process removed first is passed over, and a
`__pycache__` directory that a file has just been written into is emptied and tried, three times in all, then left,
its new file removed by the next clearing. A symbolic link is named (R1) and neither followed nor removed. Any
other error (a file or directory that cannot be removed or listed) is a FAIL line naming the path and the error,
exit code 1. Before the lead's tests or a gate's own tests, those tests are then not run and the run goes on.
Before a control or a gate, the walk of the gates stops there: in a serial run no control of that gate or of a
later one is run; under `--jobs`, R5. Because the run ends with a clearing, `python -I -B gates/run` leaves no
compiled file in the tree outside the fetched directories that was written before its end: every walk names a
directory it cannot list, so none is passed over (below).

Every walk of the tree (R1's and the clearing, the gates' hashes, the tree's list, the fetched files') fails by name
on a directory it cannot list and on a file it cannot read: no pass, and at the start nothing of that tree is run.
R1 names too a file whose mode forbids reading and a name that is not UTF-8. A file or directory gone between the
listing of its directory and the look at it is passed over (another clearing took it); one that appears in a
directory after that directory was listed is not seen by that walk, and is by the next. No file of the tree is
opened by `gates/run` unless it is a regular file: every read (the registry and the other JSON files, `.gitignore`,
`docs/interface.md`, a kept run, a script R2 judges, the line endings, the manifests, the hashes and the comparison
of the tree's bytes) looks at the name without following a link, opens it without following a link and without
waiting (a FIFO opened so returns at once), and looks again at what it opened; a link, a FIFO, a socket, a device
or a directory there is a failure by name, never a wait. So a FIFO that takes a regular file's place between a
walk's listing and its open is named, not waited on. That is of `gates/run`'s own reads only: the processes it
starts (the lead's tests and a gate's own tests, which unittest finds and loads; a gate and a control, with the
modules and data they open; the frame's and the budget's children; `env/inside.py`, which reads `env/kits.json`
and the manifests) open files of the tree with plain opens, guarded only by the clearing just before their step
(R1 then finds the tree holds nothing but regular files and directories); a FIFO put in place after that
clearing, by a process still running, can make one of them wait. `env/run` reads two files of the tree itself
(`env/kits.json` and the command it carries) the same way; it copies the tree to another machine with `tar`, which stores a FIFO
or a link as what it is without opening it: the far side's unpacking (its `data` filter) refuses a FIFO or a
device, and a link that stays inside the tree arrives as a link, which the run there names (R1). What stays open
there: `tar` looks at a file and then opens it, so a FIFO that takes a regular file's place in between makes that
copy wait. After the last step, what
was checked at the start is checked again: the registry is still the reading the run was judged by, and the tree is
listed again and its owners, its line endings, its fetched files and the registry's checks are taken again; a
failure the start did not give is a failure of that run, `at the end of the run: ` and the start's words (on the
tree as it stood on 2026-12-10, 405 files, that took 0.08 s; it is not done between gates). Between gates the
bytes are compared: once the start's checks have read the tree, the hash of every listed file outside `build/` is
taken, and after the start's other checks (the frame's and the budget's children run from the tree), after every
step that runs a process of a gate (its own command or a control) or of tests (the lead's, a gate's own), and at
the end, it is taken again; a file changed, added or removed is a FAIL naming the file and the
step after which it was seen (`after gate M, control 'fail 0': sim/chain.py was changed; ...`), so a file of the
lead's (`sim/`, `spec/`, `tests/`, `env/`) changed by one gate's parcel is named before the end, though the next
gate may already have imported it. What stays open: a file changed and changed back within one step (what a gate
leaves in its process group is ended when it returns, so a change after that is by a process outside the group, or
by the command's own); a file under a name the listing leaves out (below, "What the listing leaves out"), which is
not listed; and under `--jobs` the step named, which is the one after which the change was seen, not always the
one that made it. The one command's own children put the tree's top on `sys.path`: the frame's (`gates/run`, `FRAME`) and
`spec/budget.py` (its line 48), each run after the first clearing and before the lead's tests or any gate, so
before any parcel's process can have written into the tree; a gate that puts the tree's top on its own `sys.path`
imports what is there when it runs, which is that gate's to close.

Gates whose controls run at the same time must not write the same files. Read from their code on the seam at
ae11624 (2026-12-10), during its controls: gate M writes nothing in the tree (it and its child process run with
`-B`); gate A writes under `build/` (each tool process's working directory, `build/gateA_tool_*`, and
`build/sim/gateA_*` in its check 6, which the controls leave out) and no compiled file: it runs `toolworker.py`
with `-I -B`, which runs a stub's `write_profile.py` by `runpy` in its own process; gate X writes under
`build/gateX/` only (its child processes run with `-B`); gate D writes nothing in the tree (its scratch is a
temporary directory outside it). No two write the same file. A gate registered later is to be read for the same
before it is run with others.

What it cannot show. A run without `--controls` runs no control, and can pass. A registered gate whose parcel's
work is not there yet is not run: a note says so, and the run can still pass. The registry
(`gates/parcels.json`) and `gates/run` itself are under no hash: they are the lead's, held by review and by
version control. A gate's run on a parcel's work has no kept run to be compared with: only its verdict and exit
code are read. A difference in a kept run that R6 masks (a final time, the interpreter's line, a space, tab or
carriage return at a line's end) is not seen. A hash is taken again at each step's start and at the end: a gate's
file changed and changed back between two of those is not seen. Nor is one changed within a step, after its hash
is taken and before the gate's process reads it, and put back after. What a Python process the command
does not start itself runs without the prefix: a gate's own child processes, the children of the lead's tests and
of a gate's own tests (those of `tests/test_gate_m.py`, read at ae11624, run with `-I -B` and no prefix) and the
check `tools/profile/gate/check.py` makes of `env/inside.py`; such a process can read a compiled file written under
the tree since the last clearing, and what it reads is the gate's or the test's to answer for. A file of the kinds
R1 or the third way refuses that is written after a clearing, before the process that would meet it starts, is
not seen; nor is a process that one of those starts and leaves running, which can write into the tree after the
run's last clearing. R2 judges the script handed to Python and nothing that script then loads (that is the
prefix's and the clearing's), and it holds a script to being text, not to being what it should be: UTF-8 text that
loads code by other means (`exec`, `marshal`) is run. A file's mode and an empty directory are in no hash; each
file goes into its gate's hash as the length of its path, the path, the length of its bytes and the bytes, so no
two different sets of files give the same hash input. `--hash` walks the tree for R1 and clears it first, as a run
does: on a tree a run refuses (a link or a FIFO under a gate, a directory that cannot be listed) it fails by name and
prints no hash. No step of a run has a time limit: a gate, a test or a control that never ends holds the run (the
lead's own tests, `tests/test_run.py` and `tests/test_env.py`, end any child they start that has not ended in 300 s
and fail by name). Where process groups hold (Linux, Python 3.11 or later), a
process a gate or a control leaves behind, outside its process group, that holds the gate's output open does not:
10 s after the gate's process has returned that gate's step is a failure by name, with no verdict; elsewhere the
gate's output is read to its end with no limit, so such a process holds the run. The gate's own
process is waited for apart from its output, so it is reaped as soon as it returns: a process left in its group
that holds its output, or that waits for the gate to be gone, is ended then, and what it would have written after
the gate's last line is not read (a test with each kind of leftover). A gate's own tests and the lead's tests are
not so held: they run in no process group of their own, their output is read to its end before their process is
waited for, with no limit, so a process they leave that holds it holds the run. Of a run of tests that does not
pass, only its last 40 lines are shown (behind `    | `); what it printed before them is not. R5's lock is held
by reading: no test fails with the lock taken out and the look at the stop kept (the window between the two is too
short to be hit). A device under the tree is named by R1 in a test that fakes what `lstat` says; no test makes one
(it needs root). The tree is listed by one walk, in the image and outside it, in a git checkout or not: `git` is
never run, so no ignore rule but the top `.gitignore`'s is obeyed (not a `.gitignore` below the top, which is a
file like any other, nor `.git/info/exclude`, nor a user's `core.excludesFile`), and a file git tracks that the
top `.gitignore`'s rules leave out is not listed.
A caller who sets `OPENPHY_IN_IMAGE=1` makes the machine it runs on count as the image: the
environment check and the gates that need the image are then run there directly. Inside the image `env/run`
starts the command under a login shell (`bash -lc`), so the image's own login files run before it, in the
container's first process before it closes itself; they are the pinned image's. That shell then becomes (the same
process) the Python that watches the container's input, and that process closes itself to other processes before
the command is started.

What the listing leaves out. The walk reads three shapes of rule in the top `.gitignore`, and any other (a `!`, a
path with a `/` inside it, a plain name, a pattern with `*`, `?` or `[` elsewhere, `.` or `..`) is a FAIL by name
and nothing of the tree is listed: `name/` and `/name/` leave out a directory of that name at the tree's top only,
never below it; `*.ending` leaves out a file of that ending anywhere. With the `.gitignore` of today, a file can
hide under these names and no others, each one by one:
- `.git` at the tree's top (a directory, or a worktree's file); a `.git` anywhere below the top is refused by R1;
- `__pycache__`, a directory of that name anywhere (it is left out whatever `.gitignore` says; the clearing
  removes every one outside the fetched directories before each step);
- `.ledger/` at the top (`.ledger/` in `.gitignore`); a `.ledger` below the top is listed;
- `build/` at the top (`/build/`); a `build` below the top is listed; the comparison of the tree's bytes leaves out
  `build/` at the top too, and only it;
- `__pycache__/` at the top (`__pycache__/`; already left out above);
- a file whose name ends `.pyc`, `.raw` or `.log`, anywhere (`*.pyc`, `*.raw`, `*.log`).

A file so hidden is not listed: it has no owner, its line endings are not checked, it is in no comparison of the
tree's bytes, and a change to it is never named, but under a gate's directory, whose hash takes in every file
whatever its name. Can a gate or a test be made to load it? Not by the one command: unittest discovers only
`test*.py`, and every Python process the command starts reads no `__pycache__` (the prefix). A process the
command does not start itself, without the prefix, can load a compiled file from a `__pycache__` written since the
last clearing; a gate's code can read a hidden file by name, or put `build/` on its path (a module a gate's process
writes under `build/` is one): that is the gate's, its code under its hash. What
counts as tests passing is read from unittest's own summary and the exit code: a test that prints a summary of its
own (`Ran 635 tests ... OK`) after unittest's and ends its process with exit code 0 is believed; the tests are the
lead's and the gate-writers' own code. A command argument that holds no `/` or `\` and has no ending by the rule
above (as `absent`, `Makefile`, `x.7z`) is not taken for a file and is not checked. The refusal of what Python
loads in place of a source, and R2, are of what was found in the image's Python 3.12.3 (and the `.pyd` of
Windows); two names that differ only in case, on a file system that does not tell them apart, are not looked for.
The environment is checked once a run, before the first gate that needs it. A file is checked for line endings as
text unless its name ends in a known binary type (`.png`, `.pdf`, `.gds`, `.gz` and the like) or a NUL byte is in
its first 8192 bytes: a text file under such a name, or with a NUL near its start, is not checked.

What its output can be trusted for. The one command closes its own process to other processes on Linux only, and
in a container started by `env/run` the process above it (the container's first, which watches its input) is
closed too (tests in `tests/test_env.py`, class `Tied`): a process a gate or a control starts, of the same user,
cannot reach the run's output through `/proc` or a device file, nor open the memory of either process for writing.
It can still send either a signal (they are of the same user): the one command then ends with a code that is not 0
(137 for SIGKILL), whatever it printed last, or stop it (SIGSTOP), which holds the run; process 1 of a container ignores every signal sent from inside it,
so no process a gate starts can make the run's exit code 0. A transcript saved by whoever started the run,
outside the container (from `env/run`'s own output, or that of ssh or Docker), may be relied on for the exit code
and for the last line, and only those are the command's beyond doubt. A gate's output is printed whole, with no
mark, between the command's own lines: what the gate's processes wrote into it, the gate's own children included,
is printed as theirs, and they can print whole lines that read exactly as the command's own (`ok    gate M
passes`, `all checks passed (0 notes)`). So any line before the last may be a gate's, whatever it says. Not
covered: a person watching at a terminal, where a process can write to the terminal itself (on a machine with no
container, or with `OPENPHY_IN_IMAGE=1`); output saved to a file that a parcel's process can name and write (a
file under the tree, or under `/tmp` inside the container); a process with the right to trace others (root with
`CAP_SYS_PTRACE`, which Docker does not give by default); and a command that is not the one command (`env/run --
sh -c '...'`, a run of the tests), whose own processes (the shell, the test runner) hold its output and are open
to their children unless they close themselves. When a gate's or a control's process returns, every process left in
its process group is ended (Linux, Python 3.11 or later); one that left the group (`setsid`) is not, and can go on
while later gates run, as can one started by the lead's tests. Inside a container, everything left is ended when
the container's first process ends.

Two
of the tests under `--jobs` ("a selection can never give a pass", "the environment is asked once") do not depend on
controls running at the same time and do not show that they did: the first because a part run is worked out after
every thread has ended, the second because the environment is asked before any thread starts; the tests of the
clearing and of R5 under `--jobs` do show it.

It needs Python 3 (3.12 is what it has been run on) with numpy. It lists the tree by walking it with the top
`.gitignore`'s rules, in a git checkout or not, and never runs `git`. Gates that need a simulator run
inside the pinned tool image, through `env/run`.

## Licence

Not yet chosen (PLAN O1). Until it is, nothing here is offered under any licence.
