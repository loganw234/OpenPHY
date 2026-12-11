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
  name (a `.git` deeper down, and the directories of fetched files, are walked too), and a symbolic link of any
  kind, a regular file with more than one link, a FIFO, a socket or a device is a FAIL naming each, and nothing
  more is run. A gate's hash covers every file under its directory, whatever its name (one ending `.pyc`, one in a
  `__pycache__` or under a `.git` included).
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
  `        python 3.12.3`) is masked whole; every other difference is seen.**

A path in the registry is written from the tree's root with `/`: one that is empty, absolute, has a `..`, `.` or
empty part, or has a backslash is a failure by name. An argument names a file when its value (the whole argument;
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
`__pycache__` directory that a file has just been written into is emptied and tried again three times, then left,
its new file removed by the next clearing. A symbolic link is named (R1) and neither followed nor removed. Any
other error (a file or directory that cannot be removed or listed) is a FAIL line naming the path and the error,
exit code 1. Before the lead's tests or a gate's own tests, those tests are then not run and the run goes on.
Before a control or a gate, the walk of the gates stops there: in a serial run no control of that gate or of a
later one is run; under `--jobs`, R5. Because the run ends with a clearing, `python -I -B gates/run` leaves no
compiled file in the tree that was written before its end.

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
loads code by other means (`exec`, `marshal`) is run. An empty directory is in no hash. `--hash` does not walk the
tree for R1: on a tree with a link under a gate it prints a hash that leaves out what is behind the link, and
on one with a FIFO under a gate it waits for ever on reading it (a run refuses either tree). A caller who sets `OPENPHY_IN_IMAGE=1` makes the machine it runs on count as the image: the
environment check and the gates that need the image are then run there directly. Inside the image `env/run`
starts the command under a login shell (`bash -lc`), so the image's own login files run before it; they are the
pinned image's. Outside a git checkout the tree is listed by a walk that applies only some of `.gitignore`'s
rules: a line ending `/` (a directory of that name anywhere, or at the top if it begins `/`) and a line `*.ext` (a
suffix); a negation (`!`), a pattern with a `/` or a `*` elsewhere, and a plain file name are not applied. What
counts as tests passing is read from unittest's own summary and the exit code: a test that prints a summary of its
own (`Ran 635 tests ... OK`) after unittest's and ends its process with exit code 0 is believed; the tests are the
lead's and the gate-writers' own code. A command argument that holds no `/` or `\` and has no ending by the rule
above (as `absent`, `Makefile`, `x.7z`) is not taken for a file and is not checked. The refusal of what Python
loads in place of a source, and R2, are of what was found in the image's Python 3.12.3 (and the `.pyd` of
Windows); two names that differ only in case, on a file system that does not tell them apart, are not looked for.
The environment is checked once a run, before the first gate that needs it. A file is checked for line endings as
text unless its name ends in a known binary type (`.png`, `.pdf`, `.gds`, `.gz` and the like) or a NUL byte is in
its first 8192 bytes: a text file under such a name, or with a NUL near its start, is not checked. The one command
closes its own process to other processes (so that what it runs cannot write into its output) on Linux only. Two
of the tests under `--jobs` ("a selection can never give a pass", "the environment is asked once") do not depend on
controls running at the same time and do not show that they did: the first because a part run is worked out after
every thread has ended, the second because the environment is asked before any thread starts; the tests of the
clearing and of R5 under `--jobs` do show it.

It needs Python 3 (3.12 is what it has been run on) with numpy. It lists the tree with git when the tree is a
git checkout, and by walking it with `.gitignore`'s rules when it is not. Gates that need a simulator run
inside the pinned tool image, through `env/run`.

## The programs a command finds by name

The rule: no gate and no command of the project runs code from a place a parcel's process can write. In the
pinned image a gate runs as uid 1000, whose home `/headless` (and `/headless/.local`) is mode 777, and the image's
login shell puts `/headless/.local/bin`, which does not exist, first on `PATH`. A parcel's process could make it and
put a program there named as a tool, and everything the gate started by name after that process would run it (the
simulator, which `sim/spice.py` started as `ngspice`, among them). Two mends, each standing alone:

- **`env/run`** sets, after the login shell's own, the `PATH` that `env/kits.json` pins beside the image's digest
  (`image.path`: the image's own `PATH` less `/headless/.local/bin`; 11 entries, each a directory root owns, mode
  755, or a link root owns in `/` to one). It refuses, with exit code 3 and nothing run, a pinned list that is
  missing, empty, or has an entry that is not absolute, holds a character other than a letter, a digit or one of
  `/ . _ + -`, or holds `..`. **`env/inside.py check`** then fails by name (`FAIL   path   ...`), before it looks at
  any tool, on a `PATH` entry that is empty or relative, does not exist, is not a directory, or that the user it runs
  as can write, itself or through a directory above it (as written or as resolved); it finds each tool on that
  `PATH` itself and runs it by the absolute path found, failing (`FAIL   tool ...`) one whose file or a directory
  above it the user can write.
- **`sim/spice.py`** finds the simulator once, when it is loaded (each gate that simulates loads it before its
  first process of a parcel's), and refuses each run by name (`SpiceError`) when none was found, when its file or a
  directory above it can be written, when a `PATH` entry ahead of the one it was found in is not absolute, does not
  exist, is not a directory, or can be written or made, when `LD_PRELOAD` is set, or when an `LD_LIBRARY_PATH` entry is not absolute or
  can be written or made. It starts the simulator by its absolute path, with a `PATH` of the entries that exist and
  cannot be written or made. It reads the kits' start-up files (`.spiceinit`) when loaded, and writes the deck,
  the start-up file and the log as new files, removing whatever was in their place (a link, say). Under the image's
  own `PATH` (not through `env/run`) every simulation is refused, since its first entry can be made.

"Can write" is either of: the access check says so (`os.access`, which counts groups and ACLs), or the user owns
it (an owner can change the mode). As root everything can be written, so as root both refuse.

### What this does not cover

- A process of a parcel's that is still alive while the gate goes on. Running as the same user, it can rewrite the
  deck or the start-up file between `sim/spice.py`'s writing and the simulator's reading of them, and any other
  file the gate writes and reads back. Stopping such processes is each gate's. For the simulator's new directory
  (below): such a process can list `/tmp`, find it, and write into it whatever its mode, since it runs as the same
  user. The listing before the start refuses what it put there by then; the listing after the end refuses what it
  left there and a change to the deck or the start-up file; neither sees a file it put there and took away again
  between the two listings, which the simulator may have read. It can also rewrite the copy under `build/sim/`
  after `run()` returns (no caller in the tree reads files there; `Result.workdir` names it).
- A gate that loads `sim/spice.py` after a parcel's process has run: the checks above still refuse a simulator or a
  `PATH` the parcel could have made, but a start-up file the parcel changed in the home before the load (one kit's,
  sky130A's, is `/headless/.spiceinit`, mode 666) would be the one taken. A kit whose start-up file could not be
  read at load is read at the run.
- Programs that gates start themselves by name (`calib/gate/check.py`, `calib/gate/fieldsolve.py`,
  `rtl/gate/check.py` through `shutil.which`): they are the gates' files. Under `env/run` they are found on the
  pinned `PATH`, which no parcel's process can add to; run any other way, they are not covered.
- Files a tool reads at start from a place the user can write, other than the simulator's start-up file: the
  home's other files (`.magicrc`, `.klayout/`, `.xschem/` and the like, all writable) are read by the tools that
  use them; `PYTHONPATH` in the image names `/headless/.local/...`, which `python3 -I` does not read. A login or
  interactive shell started after a parcel's process would read the home's `.bashrc` (mode 666) or a `.profile`
  the process made; no command of `env/run`, `env/inside.py` or `sim/spice.py` starts one then (`env/run`'s login
  shell is the container's first process, and `env/inside.py` no longer asks `bash` where a tool is).
- The tree itself, under `/foss/designs`, which a parcel's process can write: a gate that starts a Python child
  on a file of the tree after such a process runs that file as it is then. Holding a gate's files to what was
  registered is the gate's and `gates/run`'s (hashes, the clearing), not this.
- **The files a kit names by relative name: mended in `sim/spice.py`, within these limits.** The kits' files the
  deck reads are root's, but they name further model files by relative names (`cap_cmomf.lib`,
  `../../../../libs.ref/...`), and ngspice-47 in the image looks for each, before the kit's own, in its working
  directory, in the deck's directory and in the start-up file's directory (`SPICE_USERINIT_DIR`), and up to four
  levels above them (sky130A); one trace with each of the three moved alone showed each followed. Until SP1b all
  three were the run's directory under `build/sim/`, whose name (the run's name and the deck's hash) a parcel can
  work out, so a file a parcel's process put there or in the tree above it was read in place of the kit's. Now each
  `run()` makes a new directory (`tempfile.mkdtemp`, prefix `openphy-sim-`, mode 700, refused if inside the tree)
  and runs the simulator 8 levels below it (each level mode 700; the deepest a kit was seen to go is 4, the margin
  is 4 more), with the deck, the start-up file, the working directory and `SPICE_USERINIT_DIR` there. Directly
  before the start the new directory is listed whole: anything but what the call made (real directories of mode
  700 and two regular files with one link, all the user's) is refused by name and the simulator is not started.
  Directly after it ends it is listed again: a file the call did not write and the deck does not name in a line
  that writes one (`wrdata`, `write`, `wrs2p`), or a deck or start-up file changed since, is refused by name. The
  deck, the start-up file, the files the deck wrote and the log are then copied as new files into
  `build/sim/<name>-<hash>`, which the call empties or makes first (a link or a file there, or at `build/` or
  `build/sim/`, is removed, never followed), and the new directory is removed (also on a refusal; a run killed
  outright leaves it, mode 700, in the temporary directory). Tests: `tests/test_sim.py` `Apart` (a stand-in
  simulator that looks for six relative names, up to 8 levels up, from each of the three directories) and
  `ApartInTheImage` (the real simulator, files planted where it used to run). In the image, for the three kits'
  decks and a deck of standard cells each, every name looked for was under the new directory or in a place this
  user can neither write nor make, but for `/tmp` itself and the simulator's own scratch file in it, the home's
  `.ngspice_history` and `.terminfo` (below), and the process's own `/proc/self/statm`; none was under the tree.
  Files planted at every place the old way looked, before and after the
  gate's process loads `sim.spice`, and under `/tmp` and the home, did not change the figure. Not covered: a
  process of a parcel's still alive while the simulator runs (first item above); a kit whose relative names go up
  more than 8 levels (they would leave the new directory for `/tmp` and above); a kit that names a file by an
  absolute path a parcel's process can write; any machine but the pinned image.
- The kits' own files (found under `PDK_ROOT`, which root owns; `env/inside.py check` holds them to their
  manifests) and the simulator's own libraries and code models (under `/foss/tools`, root's). The simulator also
  looks in the home for `.ngspice_history` and `.terminfo` (absent in the image, and makeable), and makes its own
  scratch file in `/tmp`.
- Any machine but the pinned image, and a user who is root.

## Licence

Not yet chosen (PLAN O1). Until it is, nothing here is offered under any licence.
