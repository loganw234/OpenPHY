Saved by the lead from GM5's message of 2026-12-10 (saved at 10:34 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. GM5 is gate M's writer in its fifth round
(brief-GM5.md, on gate-M4, resumed after the quiet window); this is its final report.

# GM5 report: gate M, fifth round, complete

**Final state:** commit **`5120e10`** on `gate-M4`, on top of `58992d6`, which is on top of 2f49414. `git status` is clean. Final gate hash from `python -I -B gates/run --hash` on the desktop: **M d584157d94db148ad0291dbfb2be14d4c569e962bb7319ccb65ba42cc93e2687**. That is the same as at `58992d6`, because this session changed only tests. Pass lines: e52a24da8cb0505de18c65b7b057b87c18bb0f5ec17cae8a0210861379deed53.

Bookings B1041 (09:53–10:40) and B1055 (10:40–10:55) were both released at 10:33. Nothing of mine is running anywhere. The ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GM5.md`.

Every run below went to aibox in the image, one process at a time.

## Before the quiet window (commit 58992d6; unchanged since)

**The four plants are absent from my tree:**
- README line 236 says "one rotator step and the dither: 0.01562 + 0.02 = 0.0356 UI".
- check.py line 70 has `invalid="warn"`.
- test_gate_m.py line 1172 has `half[:5]`.
- README line 298 has "- A warning's cause."

**A. Figures the gate cannot read:**
- New function `unread()`. Each judged figure is tested with `np.isfinite`. One that is not finite gets a FAIL naming it, and never a PASS. It covers:
  - 1a and 1c: peaking and bandwidth;
  - 1b: the tolerance;
  - 2: slope, worst error, trace mean and largest, the gap, mean error;
  - 3a: the settled error;
  - 3c: the worst error.
- In 3b, each flag also requires `readable`, and one FAIL line counts the runs that could not be read.
- Step sums now use `np.maximum`, since Python's `max` dropped a NaN.
- 1c no longer counts a NaN bandwidth as a miss.
- Where a non-finite figure could PASS before:
  - 1c, on a NaN bandwidth or an infinite peaking or bandwidth;
  - 3b's control;
  - 3c's "must lose";
  - a NaN step sum.
- Tests added: divide, overflow and invalid each heard; complex-dot overflow; a model of zeros; each check's non-finite figure. The README states exactly what is heard (not underflow) and what the finite test catches.

**B. Boundaries:**
- Check 2's lost-lock line at 1.001 and 0.999 of the measured worst error.
- A move in the first update and one in the last.
- The slack at +0.99e-6 (passes) and +1.01e-6 (fails).
- WM4's six breaks: all caught by failing tests, 6 of 6 (07:53–07:59).

**C. The setting's keys:** `SETTING_KEYS` requires ten keys, each of its kind:
- `word_ui`, `update_ui`, `latency_words`, `dpc_steps_per_ui`;
- `phase_gain`, `freq_gain`, `freq_limit_steps_per_word`;
- `max_steps_per_update` (null is refused);
- `detector`, `decimation`.

A key missing or of the wrong kind gives a FAIL line in 3b naming it.

**D. The README:**
- Parcel M's model is recorded as measured by the sum.
- It says 8 lines of a model's printing are shown, then a count.
- New section on the setting's keys.
- Eleven limits added, each placed against my own list (the table is in the earlier report).
- USB's bounded jitter now points at `rates.5g0.by_protocol.USB.incoming`. The gate's code reads no bounded jitter.

**E. Controls:** all five were run by their registry commands against the kept runs, masking only " in N s":

| Control | Lines | Differing | Exit |
|---|---|---|---|
| fail_step_limit | 7 | 0 | 1 |
| fail_step_dither | 7 | 0 | 1 |
| pass_loop | 45 | 0 | 0 |
| fail_latency | 45 | 0 | 1 |
| fail_no_saturation | 45 | 0 | 1 |

No kept run changed, so none was remade.

## This session

**1. The new breaks.** I ran 26 by `--only`: GM5's 18 plus the 8 old breaks whose texts I had rewritten. Command: `breaks_gate_m.py --jobs 1 --quick`, 09:53–10:20.
- Result: unbroken 120 pass (138 s); `25 of 26 breaks caught; 1653 s`, exit 1.
- **Not caught: "1c: no crossing taken for a miss (as before GM5)".** As written it only added `or math.isnan(bw)`, and `unread()` makes that unreachable, so no test could catch it.
  - Mended by making the break do what its name says: restore 1c as it was before GM5 whole (the bandwidth taken out of `unread()`, plus the `isnan` miss).
  - No break was taken out.
- **"GM5: a key left out not refused" was caught only by an error (KeyError).** I mended the keys test so that case fails by assertion.
- Rerun of those two, 10:21–10:25: `2 of 2 breaks caught; 205 s`, exit 0.
  - The 1c break is caught by `test_1a_1b_and_1c_fail_a_figure_they_cannot_read` and `test_1c_passes_only_when_the_doubled_latency_misses_a_line` (both failed).
  - The keys break is caught by `test_the_setting_must_hold_every_key_the_gate_and_the_call_read_each_of_its_kind` (failed).
- The other 24 were each caught by failed tests, as listed in the ledger.

**2. Tests on the final tree, 10:25–10:28:** `Ran 120 tests in 178.275s`, `OK`.

**3. Parcel M against the gate as it now is.** Parcel M's files are only on branch `parcel-M`, at f6b8156; that is the head. `model/` there holds `loop.py`, `setting.json`, `link/`, `analysis/` and `tests/`.

The gate reads `model/setting.json` and hands it to `loop.py`, which imports only `math` and numpy. Each of the ten keys, by reading:

| Key | Parcel M gives | Kind required | Holds |
|---|---|---|---|
| `word_ui` | 20 | whole number, at least 1 | yes |
| `update_ui` | 4 | null or whole number | yes |
| `latency_words` | 2 | whole number | yes |
| `dpc_steps_per_ui` | 64 | finite number above 0 | yes |
| `phase_gain` | 0.02 | finite number above 0 | yes |
| `freq_gain` | 0.0015 | finite number above 0 | yes |
| `freq_limit_steps_per_word` | 8 | null or number above 0 | yes |
| `max_steps_per_update` | 2 | whole number, at least 1 | yes |
| `detector` | `{"kind": "bang-bang"}` | object with a kind | yes |
| `decimation` | `{"kind": "boxcar"}` | boxcar, vote or gain | yes |

Its extra `lane` key is the model's own; the gate neither requires nor refuses it.

It is not only the passing control that exercises the keys check. I ran parcel M's `loop.py` and `setting.json` from f6b8156 through the whole gate, 10:28–10:33, from an untracked scratch copy that I removed afterwards:
- `30 passed, 0 failed, 0 with no pass; 380.0 million UI simulated in 297 s`, `GATE M: PASSED`, exit 0;
- step limit 2.000000 in 3b and 1.000000 in 3c.

Parcel M's files need no change.

In the registry, though, the only runs that touch the keys check are the controls (`pass_setting.json`). Parcel M is not merged to seam-5, so its own setting is not checked by any registered run until it is merged.

**4. Hash and commit:** done, as at the top.

## The whole break run (yours)
From the worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-M4`, at 5120e10:

```
export OPENPHY_NO_DOCKER=1; OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tests/breaks_gate_m.py --jobs 1 --quick --out build/breaks.txt
```

- Its last line should read `160 of 160 breaks caught; N s`, with exit 0.
- If any break's text were not found, the line would carry "(k not applied to this tree)" and the exit would be 1.
- I expect it to pass an hour. From this session's rates (about 16 s per break caught by the fast tests, about 140 s where only check 3b's slow tests catch it), my rough estimate is about 2 hours.

## Unverified
- The 134 breaks I did not run this round, as a whole (your run).
- Parcel M's setting is checked here only on f6b8156's files, not on a seam merge.
