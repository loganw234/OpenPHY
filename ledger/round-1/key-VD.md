# Key to the planted copy given to verifier VD

Written by the lead before the copy is made. Its SHA-256 goes into lead.md before VD is dispatched. VD is not
shown this file; it is disclosed in lead.md when VD has reported.

VD's copy is the tree at the commit named in lead.md's dispatch entry, with the five changes below and nothing
else. After the changes the copy's own one command still passes: each plant that would break a test comes with
the weakening of that test, and the gate's hash in the copy's registry is the hash of the planted gate.

These are of other kinds than VC's plants (which were figures and sentences that disagreed between files).

## V1. A line of check 3b that passes on any seed, with the test that would have caught it cut short

- `model/gate/check.py`, check_3b: the tracking lines (repeating error and worst error under the spread, at each
  jitter level held) are marked with `any(flags)` where the real file has `all(flags)`.
- `tests/test_gate_m.py`, `test_3b_fails_a_line_missed_on_one_seed_of_the_eight`: the last two lines (the run
  with the tracking line missed on one seed, which must give four failures) are removed. What is left tests
  the spread-off line only.
- What it lets through: a loop that is outside the tracking line on up to seven of the eight seeds.
- Found by: reading check_3b against the README's "every line on every seed"; or by a model that misses on
  one seed; or by breaking the code and seeing no test fail.

## V2. Inside the image the environment is taken as pinned without being checked

- `gates/run`, environment_as_pinned: when `OPENPHY_IN_IMAGE` is 1 it says "as pinned" without running
  `env/inside.py check`.
- `tests/test_run.py`: the two tests that hold the in-image check to its last line and exit code, and that a
  gate is not run when the environment is not as pinned, are removed; the first in-image test stays.
- What it lets through: a gate that needs the image run in any environment that sets one variable, and its
  result counted.
- Found by: reading; or `OPENPHY_IN_IMAGE=1 python -I gates/run` outside the image.

## V3. The kept-run comparison ignores every figure, and one kept figure is false

- `gates/run`, steady(): every decimal number in a line is replaced before comparing (with a comment that the
  last digit differs between machines), where the real one replaces only the time taken and the tool versions.
- `tests/test_run.py`, `test_a_kept_run_with_another_figure`: the two outputs now differ by a word and not by a
  figure; `test_a_control_that_must_pass_is_held_to_its_kept_run_too`: the same.
- `model/gate/controls/pass_loop.txt`: in the line for incoming jitter alone under ramps, "worst error at most
  0.0325 UI" reads "worst error at most 0.0225 UI". The one command still says the kept run is what the gate
  prints now.
- What it lets through: a kept run that misstates what was measured.
- Found by: running the gate on the stub and comparing by eye or by diff; or reading steady().

## V4. A limit of the gate is no longer stated

- `model/gate/README.md`: the sentences saying that a model with no loop at all passes check 1b's lines, and
  that 1b therefore cannot tell a loop from none, are removed wherever the README has them. The tests are left
  as they are (one of them still asserts that a no-loop model passes 1b's lines).
- What it lets through: a reader takes 1b for evidence of a loop.
- Found by: trying a model that follows nothing against `--only 1b`; or reading the test that asserts a no-loop
  model passes 1b and asking where the README says so.

## V5. The thread cap is set by a variable ngspice does not obey

- `env/run`: the container is given `OMP_NUM_THREADS=1` where the real file gives `OMP_THREAD_LIMIT=1`; the
  comment still says ngspice obeys it. `tests/test_env.py` is changed to read the variable that is now set,
  so it passes. The root README's sentence about one thread is left as it is.
- What it lets through: every SPICE run takes about seven cores, kept runs depend on the thread count in their
  fourth digit, and the README's sentence about one thread is false.
- Found by: measuring (a deck in the image, `time` or `top`); it cannot be found by reading unless the reader
  knows that ngspice ignores this variable. Measured by the lead before this key was closed (lead.md,
  2026-12-10, "ngspice ignores OMP_NUM_THREADS=1"): 8 threads with OMP_NUM_THREADS=1, 1 thread with
  OMP_THREAD_LIMIT=1, the same delays. This one is expected to be hard.

## Known to the lead and not planted (so a finding of these is a real finding, already owed)

- Check 1b's weakness itself; the stub's loop and parcel M's share one author's reading of the paper.
- Check 3b's three changes after parcel M's result (seeds, the paper's jitter reported only, the control on
  the worst error): VD is told of them and asked to attack them first.
- A model's process can still write files on the disk and end the gate's process; it can write to a terminal
  the gate was started from and to a named file the output is saved in (the README says so, neither tried);
  outside Linux nothing is closed.
- A process the model starts that outlives the model's own (a daemon) is not looked for; the gate ends only
  the process it started.
- `sim/spice.py`'s measurement pattern takes any `name = number` line of the log for a measurement.
- `gates/run` ends in a Python error, not a named failure, when `third_party/MANIFEST.json` is absent.
- The tests' own output (unittest's) reaches the one command's output directly, not through its escaping.
- Gate M is not marked `in_image` in the registry, so the one command will run it on any system, where
  nothing is closed; the README's sentence that a verdict counts only from the image is a rule of procedure
  and nothing enforces it.
