# OpenPHY

OpenPHY is meant to become an open-source serial PHY, built as a generator: a designer gives it a process kit
and it gives back a lane. It aims first at PCI Express Gen2 (5 Gb/s) on open process kits, with adapters for
other protocols placed above one shared lane. In the owner's words (PLAN.md, section 1), it is to be "a fully
open source high speed PHY set, beginning with a unified SerDes aiming to allow different adapters to be placed
with it for different protocols", built "in such a way that it serves as a generator to allow designers to plug
in their PDK information to generate a compatible design".

The plan of record is [PLAN.md](PLAN.md). Read it first; nothing here outranks it.

## State, 2026-12-10

**No circuit of the PHY exists yet.** No parcel's work is in the tree: the one command reports each registered
gate as not run because its parcel's work does not exist, and the four cell parcels (`cells/`) are only reserved
in `gates/parcels.json`.

What exists:

- **The plan**, `PLAN.md`, approved by the owner on 2026-12-09. Its section 12 records what has changed since
  his approval, and he has not read it.
- **The surveys' findings**, `research/FINDINGS.md`: what two surveys of the field, the protocols, the open
  kits and the routes to silicon established, each item with its standing.
- **The budget and the targets.** `spec/budget.py` writes `spec/targets.json`, which holds every pass line of
  round 1, each with the words it rests on. The rest of `spec/` holds the other shared facts (the rates, the
  interface, the shape of a process profile and its loader).
- **The pinned environment**, `env/`: a tool image named by digest, the three open kits in it (IHP SG13G2,
  sky130A, gf180mcuD) with a hash of each kit file this project reads, and `env/run`.
- **The one command**, `gates/run`, and its registry, `gates/parcels.json` (below).
- **The gates that will judge the first parcels**, each written before the work it judges:
  - *M*, `model/gate/`: drives the parcel's time-step model of the receiver's clock-recovery loop with a
    published loop's parameters, and holds it to that paper's calculated peaking and bandwidth and to two
    readings of its measured jitter tolerance.
  - *A*, `tools/profile/gate/`: holds the parcel's tool, which reads a kit's timing, layer and device files and
    writes its process profile, to table lookups worked by hand from the pinned files and to SPICE
    simulations of the kit's cells.
  - *X*, `calib/gate/`: holds each layout extractor, on SG13G2 and sky130, to hand figures for simple
    structures and to a field solver; and reports a gf180mcu ring oscillator predicted from its public
    extracted netlist against its measured fit.
  - *D*, `rtl/gate/`: holds 8b/10b coding, comma alignment and a pattern generator and checker in plain Verilog
    to a published 8b/10b table, and checks that the netlist Yosys writes prints what the source prints.

  Each gate's README says what it checks, what it cannot see, and how to run it. Who has read or verified a
  gate, the plan or the budget, and what was found, is recorded in PLAN.md section 12 ("What has and has not
  been checked") and in each gate's README; this file does not summarise it.

What is decided. The owner's two answers of 2026-12-10, quoted under O2 in PLAN.md section 5, with the lead's
question and the lead's reading of each beside them. On the first rate:

> Try for 5Gb/s, accepting 2.5 if unable

On the sampler's clock:

> Hold to 6 if able, settling with 5 if unable

The first kit for silicon is not decided (O2's other half is open). The licence is decided (below, and PLAN.md
section 12, A10).

What comes next is the plan's order (PLAN.md section 6, "Order"): parcels M, A, D and X build what must pass
their gates; the four cell parcels (the ring oscillator, the sampler, the output stage, the phase rotator and
dividers) start when A's SG13G2 profile has passed its seam test; then a second wave, the layout route and the
planner. Section 7 gives the later rounds, as intent only.

## How the work is done

Read this before anything else here is judged.

- **The text and code here are written by AI agents** (Anthropic's Claude models), working to the owner's
  direction and decisions, with nothing accepted on an agent's say-so: "No claim rests on an agent's say-so. A
  result is a gate's output, a file and line, or a source's own words." (PLAN.md section 8.) The owner's first
  message, quoted in section 1, points to his two method repositories as "how I prefer to work with AI";
  section 8 says what the plan takes from them. Asked which models the subagents use, he
  answered "Sonnet as default subagent, more complex work goes to Opus" (section 1).
- **A plan of record.** PLAN.md was read draft by draft by reviewers told to refute it, and the owner approved
  its seventh draft, whose last changes no reviewer read (section 11). It changes only through its section 12,
  which says what changed, whose each decision is, and what nobody has checked; a test,
  `tests/test_plan_amendments.py`, holds that section to the targets file and holds every approved line still in
  the plan word for word.
- **Gates written before the work they judge.** Each parcel's gate is the lead's, is run against a stub that
  must fail and one that must pass before the parcel starts, and may not be changed by the parcel (section 6,
  "The gates").
- **Verifiers told to refute, on copies with planted errors.** A verifier is given claims and files, not
  conclusions; the lead alters lines in what it hands over, writes the key first, and discloses it after the
  verifier reports (section 8).
- **A working record that is not in this repository.** The ledger is append-only, one file per author, stamped
  from the clock (section 8). It lives in `.ledger/`, which `.gitignore` keeps out of version control.

## Layout

| Place | What it is |
|---|---|
| `README.md` | This file. |
| `PLAN.md` | The plan of record, approved by the owner on 2026-12-09; section 12 holds the amendments since. |
| `LICENSE` | The text of the CERN-OHL-W v2. |
| `docs/` | `interface.md`, the lane's interface in words; `licence/`: the notice (`NOTICE`), the record of changes (`CHANGES.txt`) and CERN's guide to the licence. |
| `research/` | `FINDINGS.md`, the surveys' findings; `plan_numbers.py`, which computes the plan's figures, and its output `plan_numbers.txt`. |
| `spec/` | The owning files. Each shared fact lives in one of them: the rates, the interface, the shape of a process profile and its one loader, the budget and the targets it writes, and the answer to whether a layout extractor may be used. |
| `env/` | The tool image, pinned by digest, the three kits with a hash of each kit file this project reads (`env/manifests/`), and `env/run`, which runs a command inside that image with the network off and never pulls. It holds each program there to one OpenMP thread (ngspice otherwise takes about seven cores a run, for the same figures). `python -I env/run --check` says whether the environment is as pinned. With `OPENPHY_ENV_HOST=NAME` in front, the same command runs on another machine that has the image (the tree is copied there over ssh, what the command wrote comes back, nothing is left there). |
| `sim/` | The one SPICE runner, what each kit's models need to be read, the ideal eight-phase clock source, and a smoke test: `python -I env/run -- python3 sim/smoke.py`. |
| `model/` | Parcel M's gate (`model/gate/`), its authority, its stubs and the kept runs of its controls. |
| `tools/` | Parcel A's gate (`tools/profile/gate/`), the same. |
| `calib/` | Parcel X's gate (`calib/gate/`), the same. |
| `rtl/` | Parcel D's gate (`rtl/gate/`), the same. |
| `third_party/` | Files fetched from others and kept byte for byte, each listed in `third_party/MANIFEST.json` with its source, licence and hash; the manifest's own hash is in the registry. |
| `gates/` | The registry of parcels and the one command. |
| `tests/` | The lead's tests of the files above, and of the one command itself (each test breaks one thing in a copy of the tree and looks for the failure by name). |
| `.gitignore`, `.gitattributes` | What version control leaves out (among it `.ledger/` and `build/`, where runs write), and LF line endings for every text file. |

## How to run it

What is needed: Python 3 with numpy (3.12 is what the one command has been run on). Gates that
simulate need the pinned tool image, `hpretl/iic-osic-tools` at the digest in `env/kits.json` (about 4 GB, and
about 20 GB of free disk, PLAN.md section 2, item 9), in Docker; `env/run` uses it and never pulls it.

The commonest forms of the one command, from the root of the tree:

```
python -I gates/run                 everything: the tree, the registry, the lead's tests, the gates
python -I gates/run --no-tests      the same without the tests (gives no pass: exit code 3)
python -I gates/run --controls      also each gate's controls, against the kept runs
python -I gates/run --hash          each gate's hash, for the registry
python -I env/run --check           whether the tool image and the kits are as pinned
```

A first run prints the Python version, then one line for each check: `ok` for a check that holds (line
endings, the fetched files, the rates, the targets file against its script, the standings, the interface, the
registry), `FAIL` and the reason for one that does not, and `note` for what was not run and why. Today every
gate is noted as not run, because no parcel's work exists yet; a run with `--no-tests` on 2026-12-10 printed,
among its lines,

```
note  gate M not run: the parcel's work (model/loop.py) does not exist yet
```

and the same for gates A, X and D, and ended with a line beginning `part run (the tests were not run): no pass
given`, exit code 3. A run without `--no-tests` also runs the lead's tests under `tests/` and each gate's own
tests, and gives a pass only if nothing failed.

It has been run only on the owner's machines; the tree records no run anywhere else.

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

## What is not in this repository, and why

- **The working ledger** (`.ledger/`): the record of how the work was done, kept out of version control by the
  method (PLAN.md section 8, O3).
- **The reports behind `research/FINDINGS.md`** (the surveyors' and verifiers' reports), **the reviews of the
  plan**, and the other reports the plan cites by name (for example in section 12). The owner keeps them; the
  plan and the findings cite them by name, and those citations are not links to files here.
- **The specifications** whose figures the targets file cites (the PCI Express Base Specification and the USB
  3.2 Specification). They are their owners'. Only figures from them are here, each with its unit and where it
  stands, and a few short labels of their own.
- **The process kits and the tool image.** They are named and pinned in `env/`; whoever runs the gates that
  simulate must have the image.

This repository carries the project's working history, commit for commit, with its original authors, dates and
messages. The private research reports and a few machine-local strings (the name of the owner's computer and
paths into his user folder) have been taken out of every commit. Each commit's last message line,
`Original-commit: <hash>`, gives the hash it had in the private history, so a hash cited in the text is found
with `git log --grep=<hash>`. A commit of this history may not pass its own tests where a test read one of the
changed files.

## Licence

Copyright Logan W. 2026.

This source describes Open Hardware and is licensed under the CERN-OHL-W v2.

You may redistribute and modify this source and make products using it under the terms of the CERN-OHL-W v2
(https://cern.ch/cern-ohl). This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF
MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-W v2 for
applicable conditions.

Source location: https://github.com/loganw234/OpenPHY

That notice covers OpenPHY's own files: every file of this tree except the material of others, which
[docs/licence/NOTICE](docs/licence/NOTICE) lists item by item with the licence its own files state, or that
they state none. The same
notice stands at the head of that file. The licence's text is [LICENSE](LICENSE). CERN's guide to the licence is
[docs/licence/cern_ohl_w_v2_howto.pdf](docs/licence/cern_ohl_w_v2_howto.pdf), and changes are recorded in
[docs/licence/CHANGES.txt](docs/licence/CHANGES.txt).
