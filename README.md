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
failed), and a line beginning `PART RUN:` says whose controls were run and whose were not. `--jobs N` runs the
controls of up to N gates at the same time (one gate's controls still one after another); each gate's output
is held and printed whole, in the registry's order, the same lines a run with `--jobs 1` (the default) prints.
The tree is cleared of compiled files once before they start, and the environment check is asked once, before
them. Gates whose controls run at the same time must not write the same files: read from their code on
2026-12-10, gate M writes nothing in the tree, gate A writes under `build/gate-A/` and `build/sim/gateA_*`, and
gate X under `build/gateX/`. A gate registered later is to be read for the same before it is run with others.
Before any gate runs, every compiled Python file in the
tree is removed, so a gate, its stubs and the work it judges are run from source. `python -I gates/run --hash`
prints each gate's hash, the hash of its pass lines and the hash of each manifest of fetched files, which the
lead enters in the registry when one changes.

It needs Python 3 (3.12 is what it has been run on) with numpy. It lists the tree with git when the tree is a
git checkout, and by walking it with `.gitignore`'s rules when it is not. Gates that need a simulator run
inside the pinned tool image, through `env/run`.

## Licence

Not yet chosen (PLAN O1). Until it is, nothing here is offered under any licence.
