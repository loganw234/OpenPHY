Saved by the lead from OC's message of 2026-12-10 (received about 04:43), word for word, by a script from the
session's transcript. OC is the writer of the one command's two new options (controls of named gates only;
several gates' controls at once). Not yet read by a verifier.

Both options are in gates/run and committed as 67283c0 on branch `one-command-controls`, in `C:\Users\logan\source\repos\OpenPHY-parcels\oc-controls` (local, not pushed). That commit ends with the Fable line, because it was made before your correction; I left it as you asked. The whole test file passes on aibox, and 31 of 33 deliberate breaks were caught. Item 3 was already done on this branch, so I added nothing for it.

**1. What changed.** Only gates/run, tests/test_run.py (16 new tests, class `SomeGatesAndManyAtOnce`) and the README paragraph on the one command changed. In the help text, the existing first line is kept, a second usage line is added, and the two options read:
- `--controls=ID[,ID...]`: "run the controls of the named gates only (ids as in gates/parcels.json; an id that is no registered parcel is refused before anything runs). A run that leaves out any registered gate's controls is a part run: it gives no pass (exit code 3 if nothing failed), and a line of its own says which gates' controls were run and which were not."
- `--jobs N`: "run the controls of up to N gates at the same time (default 1). The controls of one gate still run one after another; each gate's output is held and printed whole, in the registry's order, the same lines a run with --jobs 1 prints. The gate of each parcel whose work exists still runs alone, after them."

**2. The part-run rule.**
- **The line above the verdict:** `PART RUN: the controls of gate M were run; the controls of gates A, X were not run: their kept runs were not checked in this run`
- **Nothing failed:** the last line is `part run (the controls of gates A, X were not run): no pass given (N notes)`, exit 3.
- **Also `--no-tests`:** the last line is `part run (the tests were not run; the controls of gates A, X were not run): no pass given (N notes)`, exit 3.
- **Something failed:** the PART line, then `N FAILED`, exit 1.
- **What "not run" means:** every registered gate whose controls did not run to the end. A gate that was named but never reached is listed as not run.
- **Refusals:** `gates/run refused: ...; nothing was run`, exit 2. This covers an unknown id, a reserved id such as D, an empty id, `--controls` given twice (or `=` mixed with plain `--controls`), a registry that cannot be read, and `--jobs` that is not 1 to 9999 or is given twice.
- **Unchanged:** plain `--controls`, a run without it, every existing line and every exit code.
- **Tests that hold it:** `test_a_selection_of_gates_can_never_give_a_pass` is the one you asked for: every control correct and the lead's tests passing gives exit 0 with `--controls` and with `--controls=X,M,A`, and exit 3 with `--controls=M` and with `--controls=M,A --jobs 2`. The PART line, the other last lines, the not-reached case and the refusals each have a test of their own in the new class; they are listed in the ledger.

**3. Parallel runs.**
- **Output, failures and notes:** each gate's control set runs in its own thread, and everything it prints or finds is held. It is then printed and counted in the registry's order. If a set raises an error, the run stops at the same place a serial run would.
- **`environment_as_pinned`:** asked once, by the main thread, before any set starts. Its output is held and printed where a serial run prints it, just before the first gate that needs the image. A lock is a second guard.
- **`clear_bytecode()`:** runs once before the sets start, never while one is running, because deleting `__pycache__` under another gate's live run could fail. So between two controls of the same gate in a parallel run, compiled files are not cleared again, unlike a serial run. Only the gates' own hashed code and stubs run then, under `-B`.
- **Parcel work:** the gate of each parcel whose work exists still runs alone, after all the sets, with the tree cleared first as before. Calls through env/run outside the image are kept as they were, and two at once do not collide.
- **The tree:** from reading their code, gate M writes nothing, gate A writes `build/gate-A/` and `build/sim/gateA_*`, and gate X writes `build/gateX/`. Neither writes into what the other one hashes or guards. So no two registered gates disturb each other, and nothing needed to be serialized or refused. gates/run cannot detect this for gates registered later; the README says each new gate must be read for it.
- **Wall times on aibox, whole command including all tests:** 2171 s for `--controls=M,X` with `--jobs 1`, 1828 s with `--jobs 2`, and 1708 s for `--controls=M --jobs 1`. All three exit 3, every control is as it must be, and every kept run matches. The `--jobs 1` and `--jobs 2` outputs are identical except seven per-control times. Sharing the machine slowed gate M by about 7% and gate X by about 24%.

**4. Tests.** There are 16 new tests. The whole file ran on aibox, in the image: "Ran 90 tests in 297.146s", OK. I have no desktop count or time, because on your word I stopped my two desktop runs and released booking B0981. Everything was rerun on aibox under booking B0982, now released. The first aibox run had two failures, both my own wrong note count in the new tests, which I fixed.

Breaks caught: 31 of 33. They cover the default of `--jobs`, each comparison, every place the part-run verdict is decided, output order, held failures and errors, the timing and placement of the environment check, clearing compiled files, and each refusal. Two were not caught:
- Clearing compiled files before every run inside the threads: this is a race that no test can make fail reliably.
- Removing the lock on the environment check: it only backs up the early check, whose own breaks were caught.

**5. Outside my files.**
- Item 3 was already done in commit e04c5e0. gates/run gives no Python error when `third_party/MANIFEST.json` is absent: I checked a plain run, `--hash`, `third_party/` gone, and an empty or invalid manifest.
- The Python error you saw probably comes from gate X: `calib/gate/check.py` line 243 reads the manifest without checking it exists, so gate X's controls would crash. gates/run then reports "reached no verdict". That gate is not mine to change.

**6. Not done, and believed but not measured.**
- Gate A was never run at the same time as another gate. That A and X do not collide is from reading their code, not from a run.
- I have not ruled out Magic or KLayout writing to a shared home directory when they run at once in one container.
- With five more slow gates, I expect `--jobs` to be limited by the slowest gate and by aibox's 6 cores.

The ledger has both entries, including what was cut and rerun: `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\OC.md`.
