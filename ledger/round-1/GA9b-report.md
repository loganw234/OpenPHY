Saved by the lead from GA9b's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GA9b is the small
mend of gate A's ninth round after its merge onto the seam, by the round's writer, on the branch gate-A5. Its
claims are claims until a verifier has read them. Its last section, "For the lead only", is cut from any copy
given to a verifier. The report's "&gt;", "&lt;" and "&amp;" are as the message carried them.
# GA9b report: gate A, the mend after the merge

The mend is done: commit **712f332** on gate-A5, one commit directly on the seam's **eb69df1**. Nothing was pushed or merged.

## What failed on the seam
The scenario `nothing_the_parcel_writes_is_imported` judged the break "the environment check runs in the tree's top again" only by what that check's child loaded. On the seam, `env/inside.py` starts that child with `-I`, so nothing planted loads even when the gate runs the check in the tree's top. That is why the break was missed there.

## The changes
I ran `git merge seam-5` (a fast-forward to eb69df1) at 20:25. Every change is under `tools/profile/gate/`, and `gates/parcels.json` is untouched.

1. **The break is now held** (`tests/more_scenarios_e.py`). The test no longer depends on what `env/inside.py` does in its own child.
   - Lines 644–650 and 659: the audit hook's `subprocess.Popen` event now records the argument list and working directory of the first process the gate starts.
   - Lines 712–722: the scenario now also asks that this process is `env/inside.py`, and that its working directory is set and is neither the tree's top nor under it. It prints one more line saying so.
   - Lines 670–672: the docstring says the same.
   - Line 728: the break's label is cut to "the environment check runs in the tree's top again". Its text and its anchor are unchanged.

2. **README lines 522–528** now say what is so on the seam:
   - the child carries `-I -B -X pycache_prefix=/tmp/openphy-pycache-<random>`;
   - the gate still starts the check in an empty directory of its own, as a second guard;
   - the scenario holds that by the working directory the gate gives the first process it starts, not by what that process's child loads.

   **README lines 534–535** add that condition to "Held by".

3. **The look for anything resting on files outside the gate.**
   - **What I looked at:**
     - the diff from 37910aa to eb69df1 of `spec/profile.py`, `spec/targets.json`, `spec/budget.py`, `gates/run`, `env/run` and `env/inside.py`;
     - a Python search of the whole gate directory for mentions of them: `inside.py`, `gates/run`, `env/run`, `budget`, "high to low", "not a finite number", `steady`, `pycache`, "section 9" and "without -I".
   - **What was untrue, now mended:**
     - README 618 said the ninth control was "not yet registered in `gates/run`". It is now named as registered in `gates/parcels.json` at eb69df1.
     - README 650–651 said "eight controls … `gates/run` registers". It now says nine, listed, in `gates/parcels.json`.
     - README 652 gave the flags `gates/run` starts a control with as `python3 -I -B`. On the seam they are `python3 -I -B -X pycache_prefix=/tmp/openphy-pycache-<random>` (`image_python`).
     - `check.py` 473–474: the comment over `check_env` repeated the "without `-I`" claim; it is mended. Only the comment changed.
   - **Still true, left alone:**
     - `gates/run`'s `steady()` keeps the same two masks, which `printed_forms_are_the_masked_ones` and `kept_same.py` rely on.
     - The `spec/profile.py` change (finiteness checked before order) touches no message the gate tests.
     - The `targets.json` change is to a `rests_on` text and the X parcel's text; A's pass lines are unchanged.
     - The gate does not use `spec/budget.py`.
     - The `env/run` changes touch no README sentence of the gate's.

## The run
There was one start through the start gate as GA9, booked as B1185 (released at 20:39). It ran on aibox from **04:31:21 to 04:39:25 CET** (20:31:21 to 20:39:25 MST), with load 11.41 at the start and 13.19 at the end.
- **anchors:** "449 breaks, 71 scenarios; 449 anchors found exactly once; 0 faults".
- **`tests/one.py nothing_the_parcel_writes_is_imported`:**
  - "as it is: True". The first process the gate started was the environment check, "in /tmp/gateA_env_v9rdstju, outside the tree True".
  - "caught the tree's top is put back at the front of the path".
  - "caught the environment check runs in the tree's top again". Under this break the first process ran "in /foss/designs, outside the tree False".
  - "caught an import inside a function that runs late".
  - "breaks: 3 judged: 3 caught, 0 missed, 0 anchor, 0 typing, 0 raised, 0 no baseline (0 skipped for want of the image): every break caught"; "one.py exit 0".
- **baseline:** "baseline: 71 of 71 scenarios hold on the gate as it is (0 skipped for want of the image)"; "Ran 8 tests in 295.542s"; "OK"; exit 0.
- **`gates/run --hash`** on the committed tree (git status clean):
  - **A `2627313f4cfc3f9d3f3c152581ac48ab905117167d00382b17289953a6822f1c`**
  - A pass_lines `399cdafe12aef4089ffedfdedfe40dddf60e976f8574cf44b9ce69b8d3db9fe6`

## Not verified
- The whole suite with all 449 breaks was not run.
- No control was re-run. The kept runs' lines do not depend on the README, the comment or the scenario, but that is reasoning, not a run.
- The scenario judges only the first process the gate starts, which is the environment check. A later process given a directory inside the tree would not be caught by this condition.

## Weaknesses left for the next round
- `check.py`:544 (1b's 2e-5) still has no break.
- `check.py`:1307's comment describes `steady()`'s mask of the python line loosely ("a line that begins 'python '"). The seam masks only a whole line of eight spaces, "python" and a version.

## For the lead only
I did no new search for the four planted places this time, and the mend touched none of them. What I reported for them at 37910aa stands.
