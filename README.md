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
| `env/` | The list of kits; later, the pinned tool image and each kit file's hash. |
| `gates/` | The registry of parcels and the one command. |
| `docs/` | The interface in words. |
| `tests/` | The lead's tests of the files above. |

## The one command

```
python -I gates/run
```

It fails by name if the tree and the registry disagree, if a gate has changed without the registry changing,
if a file sits under no owner, if a text file has CRLF line endings, or if a registered parcel's gate does not
pass. `python -I gates/run --controls` also runs each gate against a stub that must fail and a stub that must
pass.

It needs Python 3 with numpy and nothing else. Gates that need a simulator run inside the pinned tool image,
which `env/` will name.

## Licence

Not yet chosen (PLAN O1). Until it is, nothing here is offered under any licence.
