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
controls stopped part-way counts as not run. `--jobs N` (N from 1 to 9999; only with `--controls` or
`--controls=...`, and refused otherwise or with `--hash`) runs the controls of up to N gates at the same time
(one gate's controls still one after another); each gate's output is held and printed whole, in the registry's
order, the same lines a run with `--jobs 1` (the default) prints. The environment check is asked once, before
they start. Every run checks each control's entry in the registry (a name, a command whose files exist, a
`must` of `pass` or `fail`, a kept run that exists and ends with the verdict its `must` calls for), with or
without `--controls`. The gates a run owes are those of the one reading of the registry: a registered gate
whose directory is not there when its turn comes (its controls, its own tests, or the gate itself) is a
failure by name, never dropped. Before every run of a gate, each control included, before each gate's own
tests and before the lead's tests, every compiled Python file in the tree is removed, so what is judged is
run from source; under `--jobs` each gate's thread does the same before each of its controls, while the
others run: a file another thread or process removed first is passed over, and a `__pycache__` directory
that a file has just been written into is emptied and tried again three times, then left, its new file
removed by the next clearing. A symbolic link is removed, never followed. Any other error (a file or
directory that cannot be removed or listed) is a FAIL line naming the path and the error, exit code 1: the
walk of the gates stops there, and no control of that gate or of a later one is run. **A limit of `--jobs`
above 1:** one gate's control can leave a compiled file that another gate's control, running at the same
moment, imports before any clearing comes between them; the clearing cannot close that. So a run that
decides anything (a merge, a seam) is made with `--jobs 1`. Gates whose controls run at the same
time must not write the same files. Read from their code on 2026-12-10, during its controls: gate M writes
nothing in the tree (it and its child process run with `-B`); gate A writes under `build/gate-A/`, and the
compiled files of each stub's `liberty.py` in `tools/profile/gate/stubs/<stub>/__pycache__/`, because it runs
the stub's `write_profile.py` without `-B` (`build/sim/gateA_*` only in its check 6, which the controls leave
out); gate X writes under `build/gateX/` only (its child processes run with `-B`); gate D writes nothing in the
tree (its scratch is a temporary directory outside it). No two write the same file. A gate registered later is
to be read for the same before it is run with others. `python -I gates/run --hash` (given alone: with
`--controls` it is refused) prints each gate's hash, the hash of its pass lines and the hash of each manifest of fetched files, which the
lead enters in the registry when one changes. Every Python process the one command starts itself (the
budget's check, the lead's tests, a gate's own tests, a gate, a control, the environment check) runs with
`-I -B`, so `python -I -B gates/run` itself leaves no compiled file in the tree.

What it cannot show, besides the limit of `--jobs` above. A kept run is compared with what differs between
two honest runs taken out first: a time written as `in N s` at the end of a line, and a line that gives the
Python version; a difference in those alone is not seen. Within one control, what a gate's own child processes
write and read is theirs: the clearing comes before the control, not between the children of one gate, so a
compiled file one of gate A's `write_profile.py` processes writes (it runs without `-B`) can be read by the next
within the same control. A file is checked for line endings as text unless its name ends in a known binary type
(`.png`, `.pdf`, `.gds`, `.gz` and the like) or a NUL byte is in its first 8192 bytes: a text file under such a
name, or with a NUL near its start, is not checked. Two of the tests under `--jobs` ("a selection can never give
a pass", "the environment is asked once") do not depend on controls running at the same time and do not show
that they did: the first because a part run is worked out after every thread has ended, the second because the
environment is asked before any thread starts; the tests of the clearing under `--jobs` do show it.

It needs Python 3 (3.12 is what it has been run on) with numpy. It lists the tree with git when the tree is a
git checkout, and by walking it with `.gitignore`'s rules when it is not. Gates that need a simulator run
inside the pinned tool image, through `env/run`.

## Licence

Not yet chosen (PLAN O1). Until it is, nothing here is offered under any licence.
