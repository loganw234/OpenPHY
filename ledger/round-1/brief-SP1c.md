# SP1c: the simulator path's work brought onto the seam's tip

From the lead, 2026-12-11. You wrote SP1 and SP1b (branch `seam-path`, commit 3c8253b, which stands on
11cd438). The seam has moved since: `seam-5` is at 97a6c3e and holds the one command's sixth round, which
rebuilt what the container runs first. The two do not merge by themselves. A verifier is reading your
work at 3c8253b now; what it finds comes to you later and is not this brief. This brief is the merge
alone, so that it is not waiting when the verifier reports.

## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\seam-path`, branch `seam-path`. Merge the seam's
  tip into it: `git merge 97a6c3e` (a merge commit, no rebase: 3c8253b stays an ancestor). The lead tried
  the merge without a worktree at 02:35: it stops in `env/run` (two regions) and `tests/test_env.py` (one
  region), and everything else merges by itself, the top `README.md` among it. Do not touch the worktree
  `seam5`.
- You may change the files SP1 and SP1b changed (`env/run`, `env/inside.py`, `env/kits.json`,
  `sim/spice.py`, `tests/test_env.py`, `tests/test_sim.py`, the top `README.md`) and nothing else. If the
  merge cannot be made true without a change elsewhere (`gates/run`, `tests/test_run.py`, a gate), do not
  make it: say what and why.
- The run rules, the waiting rule and your time limit are in the message that starts you.

## What the two sides are

- **The seam's side** (the one command's sixth round; `OC6b-report.md` and `OC6-report.md` in this folder
  are its writer's claims, not instructions): the container's entry is a login shell that at once
  replaces itself (`ENTRY`: `exec python3 -I -B ... -c "$1" env-run "${@:2}"`) with Python running `TIED`
  as process 1: it closes itself to other processes of the same user before the command exists (prctl,
  not dumpable; exit 125 if it cannot), starts the command with an empty input of its own, and a thread
  watches the container's input and stops the command when that input ends. The docker arguments end
  `"-lc", ENTRY, "env-run", TIED] + inner`.
- **Your side**: `in_image_script(path)` puts `PATH=<the list env/kits.json pins>; export PATH; ` in
  front of a `TIED` that was a shell line (with `cat`, `kill` and `sleep` in a watcher of its own), and
  refuses a list that is not one (exit code 3, nothing run). The docker arguments end
  `"-lc", script, "env-run"] + inner`.

## What must be true after the merge

1. **Both properties at once, each still held by its own tests.** The container's first process is the
   seam's Python `TIED`, closed to other processes before the command exists, with the seam's exit codes;
   AND every program found by name inside the container is found on the pinned list and nowhere else:
   the `python3` of `ENTRY` itself, the command (`argv[0]` of what `TIED` starts), and everything the
   command starts later. Nothing of the image's login shell's own `PATH` survives into process 1.
2. **A table in your report** of every program found by name from the moment docker starts the entry
   until the command runs (the login shell's own files included: what do they start, before `PATH` is
   pinned, and can anything a parcel's process wrote be there at that moment: the container is new at
   each start, the tree is mounted), with the `PATH` in force at each.
3. **A pinned list that is not one is still refused** with exit code 3 and nothing run, and the
   refusal's text is still true.
4. **The text is true of the merged code**, sentence by sentence: `env/run`'s own docstring and
   comments, `in_image_script`'s docstring (it speaks of "the watcher's own commands": the seam's watcher
   starts none), `env/inside.py`, and the top `README.md` wherever either round wrote about the entry,
   the watcher or `PATH` (the README merged without a conflict: that says nothing about whether its two
   rounds' sentences now agree; set them side by side). A table of every figure in a sentence you change.
5. **The tests.** `tests/test_env.py` holds the whole of what docker is given after `-lc` (the script
   with its `PATH`, `"env-run"`, `TIED`), by one assertion on the whole list, and the stand-in the seam's
   tests use for the container's entry (`tests/test_env.py` near line 241 on the seam's side:
   `["/bin/bash", "-c", run.ENTRY, "env-run", run.TIED]`) runs what the container would run: if it cannot
   carry the pinned `PATH` on the machine the test runs on, say exactly what of the real entry no test
   then runs. Every test of either side that leans on `ENTRY`, `TIED` or `in_image_script` is listed in
   your report with what it holds after the merge.
6. **Breaks**, each caught by a test's own assertion (a break that only makes a test err is not a
   catch): the `PATH` pin taken out of the script; the pin put after the `exec`; `ENTRY` used without the
   pin in the docker arguments; the shell `TIED` put back; the refusal of a bad list taken out. And your
   own breaks K1 to K24 of SP1b that touch the files the merge changed, run again.
7. **A real run** through `env/run` on aibox from a fixed copy of the merge commit, in one start: what
   process 1 is (its command line), that it cannot be read by another process of the same user (as the
   seam's own tests show it), the `PATH` the command sees (equal to the pinned list, entry by entry), and
   that a directory made at the old first entry of the login shell's `PATH` with an `ngspice` in it is not
   found by `sim/spice.py` nor by a plain `ngspice` started by name.

## Runs and the end

- `tests/test_env.py` and `tests/test_sim.py` whole, twice (the same names). `tests/test_run.py` whole
  once (the seam's side has 172 tests there and it took about 27 minutes on the loaded machine: book it).
  `tests/test_refusals_spice.py` and `tests/test_chain.py` once. Say for each the count and the last line.
  Anything you expect to pass an hour is the lead's: give the exact command and the commit.
- Limits first, as before: write what the merged entry cannot hold before you reread the README's list,
  and end each item "stated, README line N" with the words quoted, or add the sentence.
- Your last message is your report, complete in itself, headed
  `# SP1c report: the simulator path on the seam's tip`: the merge commit and any commit after it; how
  each conflict region was resolved and why; points 1 to 7, each with the test and the break that holds
  it by name and line; the two tables; every run with its start and end from `date`, the load and its
  last lines; every place this brief did not fit the code as you found it; what is unverified.
