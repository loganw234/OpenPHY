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
under no owner, if a text file has a carriage return in it, if
an owning file is not what its script writes or uses a standing word outside `spec/standings.json`, or if a
registered parcel's gate does not pass. `python -I gates/run --controls` also runs each gate against its
stubs: those that must fail and one that must pass. A control counts only if the gate reached its verdict,
and its output must be the run kept beside the gate. `--controls=M,X` runs the controls of the named gates
only (ids as in `gates/parcels.json`; an id that is no registered parcel is refused before anything runs). A
run that leaves out any registered gate's controls is a part run: it gives no pass (exit code 3 if nothing
failed), and a line beginning `PART RUN:` says whose controls were run and whose were not; a gate whose
controls stopped part-way (or were stopped by a changed hash) counts as not run. `--jobs N` (N from 1 to 9999; only with `--controls` or
`--controls=...`, and refused otherwise or with `--hash`) runs the controls of up to N gates at the same time
(one gate's controls still one after another); each gate's output is held and printed whole, in the registry's
order, the same lines a run with `--jobs 1` (the default) prints, except where the walk of the gates stops (see
below: the results of controls that had started are printed after the FAIL that stopped it, and what they
found counts). The environment check is asked once, before
they start. Every run checks each control's entry in the registry, with or without `--controls`: a name that
is not blank once stripped and is no other control's of the same gate; a `must` of `pass` or `fail`; a kept run,
and the command's script, each a regular file inside the tree; every argument of the command that names a
file, a file or directory inside the tree. A path there is written from the tree's root with `/`: one that is
absolute, has a `..`, `.` or empty part, has a backslash, is a symbolic link, or whose real place is outside
the tree is a failure by name. An argument names a file when its value (the whole argument; for one beginning
with `-`, what follows its first `=`; a `-` argument with no `=` names nothing) holds a `/` or a `\`, or ends
with a dot, a letter and letters or digits (`absent.py` does; `1.5` and `3c` do not). The kept run's last line
that is not blank must be the verdict its `must` calls for. A control whose script is not a file inside the
tree is not run (one whose script is not there is run, and reaches no verdict). The gates a run owes are those
of the one reading of the registry: a registered gate whose directory is not there when its turn comes (its
controls, its own tests, or the gate itself), whatever was printed about it before, is a failure by name each
time, never dropped. A hash taken earlier is not trusted later: just before a gate's own tests, before each
of its controls, and before it is run on the parcel's work, its hash and the hash of its pass lines are taken
again and compared with the registry, and once more for every registered gate after the last step; a
difference is a failure naming the gate and the step, and that step is not run. A gate with no tests of its
own (and its hash unchanged) gets a line saying so. The lead's tests and a gate's own tests pass only if
unittest's own summary says OK, the exit code is 0, at least one test ran and not every one was skipped; the
line that says they pass gives how many ran and how many of them were skipped.

The judge runs from source, in three ways. First, `gates/run` imports nothing from the tree in its own
process: N, the band and the dividers of `spec/budget.py` are asked of a child process. Second, every Python
process the one command starts (the frame's, the budget's check, the lead's tests, a gate's own tests, a gate,
a control, the environment check, and on the far side of `env/run` the Python it starts in the image) runs with
`-I -B -X pycache_prefix=<dir>`, `<dir>` a fresh empty directory outside the tree made for that one process and
removed when it ends (in the image, a new name under the container's `/tmp`, which nothing has made); `env/run`
runs its own Python processes, on either side of `ssh`, so too. With the prefix, Python reads a module's compiled
file only under that directory, never from a `__pycache__` beside the source, so a compiled file under the tree
is not read, however often and by whatever process it is written there (measured in the image's Python 3.12.3
on 2026-12-10, and held by a test there). Third, at the start of a run and at every clearing (before every run
of a gate, each control included, before each gate's own tests and before the lead's tests), what Python
would load in place of a source is refused by name: found by experiment in the image's Python, a compiled
file (`.pyc`) outside a `__pycache__` (loaded where no source of its name is; refused whether one is or not),
an extension module (a name ending `.so`, as `.cpython-312-x86_64-linux-gnu.so`, `.abi3.so` and `.so`, or
`.pyd`; loaded before a source of the same name), and a package directory (with an `__init__` of any of those
kinds) beside a module of the same name (the package is loaded). Measured as not loaded in place of a source:
a `.pyc` beside its source, a `.pyo`, an `opt-` compiled file, a `.pth` file, a `.pyw` and a `.zip` in a
directory a module is imported from. The directories of fetched files are neither searched nor cleared: what is
in them is held byte for byte by their manifests. At the
start such a find stops the run (exit code 1, nothing that runs Python from the tree run); at a later
clearing it is a failure as any failure to clear is. The clearing stays: every compiled Python file in the tree
is removed at each of those points; under `--jobs` each gate's thread does the same before each of its
controls, while the others run: a file another thread or process removed first is passed over, and a
`__pycache__` directory that a file has just been written into is emptied and tried again three times, then
left, its new file removed by the next clearing. A symbolic link is removed, never followed. Any other error
(a file or directory that cannot be removed or listed) is a FAIL line naming the path and the error, exit code
1. Before the lead's tests or a gate's own tests, those tests are then not run and the run goes on. Before a
control or a gate, the walk of the gates stops there: in a serial run no control of that gate or of a later
one is run; under `--jobs` no control that has not started is started, in any gate, and a control that had
started finishes and its result is printed. What the three leave: a gate's own child processes are started
by the gate, not by the command; they do not inherit these flags, and what they read is the gate's to answer
for (within one control, a compiled file one of gate A's `write_profile.py` processes writes, without `-B`,
can be read by the next of them); and a file of the kinds refused that is written after a clearing, before
the child that would load it starts, is not seen.

Gates whose controls run at the same time must not write the same files. Read from their code on 2026-12-10, during its controls: gate M writes
nothing in the tree (it and its child process run with `-B`); gate A writes under `build/gate-A/`, and the
compiled files of each stub's `liberty.py` in `tools/profile/gate/stubs/<stub>/__pycache__/`, because it runs
the stub's `write_profile.py` without `-B` (`build/sim/gateA_*` only in its check 6, which the controls leave
out); gate X writes under `build/gateX/` only (its child processes run with `-B`); gate D writes nothing in the
tree (its scratch is a temporary directory outside it). No two write the same file. A gate registered later is
to be read for the same before it is run with others. `python -I gates/run --hash` is given alone (with any
other option it is refused, exit code 2, nothing run): it prints each gate's hash, the hash of its pass lines and
the hash of each manifest of fetched files, which the lead enters in the registry when one changes. Since every
Python process it starts runs with `-B`, `python -I -B gates/run` leaves no compiled file in the tree.

What it cannot show. A run without `--controls` runs no control, and can pass. A registered gate whose parcel's
work is not there yet is not run: a note says so, and the run can still pass. The registry
(`gates/parcels.json`) and `gates/run` itself are under no hash: they are the lead's, held by review and by
version control. A gate's run on a parcel's work has no kept run to be compared with: only its verdict and
exit code are read. A kept run is compared line by line with white space at the end of each line dropped, a
time written ` in N s` (N whole seconds) at the very end of a line masked, and a line that is, indentation
apart, nothing but `python` and a version (as `    python 3.12.3`) masked whole; a difference in those alone is
not seen, and every other difference is. A hash is taken again at each step's start and at the end: a gate's
file changed and changed back between two of those is not seen. A caller who sets `OPENPHY_IN_IMAGE=1` makes
the machine it runs on count as the image: the environment check and the gates that need the image are then run
there directly. Outside a git checkout the tree is listed by a walk that applies only some of `.gitignore`'s
rules: a line ending `/` (a directory of that name anywhere, or at the top if it begins `/`) and a line `*.ext`
(a suffix); a negation (`!`), a pattern with a `/` or a `*` elsewhere, and a plain file name are not applied.
What counts as tests passing is read from unittest's own summary and the exit code: a test that prints a
summary of its own (`Ran 635 tests ... OK`) and ends its process with exit code 0 is believed; the tests are
the lead's and the gate-writers' own code. A command argument that holds no `/` or `\` and has no ending (as
`absent`) is not taken for a file and is not checked. The refusal of what Python loads in place of a source is
of what was found in the image's Python 3.12.3 (and the `.pyd` of Windows); two names that differ only in case,
on a file system that does not tell them apart, are not looked for. The environment is checked once a run,
before the first gate that needs it. A file is checked for line endings as text unless its name ends in a known
binary type (`.png`, `.pdf`, `.gds`, `.gz` and the like) or a NUL byte is in its first 8192 bytes: a text file
under such a name, or with a NUL near its start, is not checked. The one command closes its own process to
other processes (so that what it runs cannot write into its output) on Linux only. Two of the tests under
`--jobs` ("a selection can never give a pass", "the environment is asked once") do not depend on controls
running at the same time and do not show that they did: the first because a part run is worked out after every
thread has ended, the second because the environment is asked before any thread starts; the tests of the
clearing under `--jobs` do show it.

It needs Python 3 (3.12 is what it has been run on) with numpy. It lists the tree with git when the tree is a
git checkout, and by walking it with `.gitignore`'s rules when it is not. Gates that need a simulator run
inside the pinned tool image, through `env/run`.

## Licence

Not yet chosen (PLAN O1). Until it is, nothing here is offered under any licence.
