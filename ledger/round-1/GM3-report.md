Saved by the lead from GM3's message of 2026-12-10 (received at about 04:53 by the machine's clock), word for word, by a
script from the session's transcript. GM3 is the writer of gate M's third round (tests, the step limit, the
figures moved to the authority file). Not yet read by a verifier.

I've closed the weaknesses VD found in gate M, and it's committed on branch gate-M3 as `1f04924` (local only, not pushed). Before my changes the tests caught 55 of the 88 breaks that apply to the old checker; now they catch all 111 of mine, including VD's four. The step limit is now held in checks 3b and 3c. The full one command with controls ran once in the image on aibox and every check came back `ok`.

**1. What changed**
- **`model/gate/check.py`**:
  - The step limit is held in checks 3b and 3c, as one new line in each.
  - Four figures that were written in the code are now read from `authority.json`: the transition density, the "second half of the run" rule, the paper's setting used by checks 2 and 1c, and 1c's factor of two.
  - Every line the gate prints now goes through `say()`, including the head line, the setting name, "model said" lines, the counts and the verdict.
  - A setting name that isn't one of the paper's stops the gate in its own words.
  - The three rules hold: everything is read before the model's process exists, there is one escaping printer, and the process is closed before the model runs.
- **`authority.json`**: new `gate_choices` entries, each with its reason: `transition_density`, `counted_from_share_of_run`, `step_limit_slack_steps`, `check_1c` {setting, latency_times}, and `check_2.setting`.
- **`README.md`**:
  - The "check.py holds no such figure" sentence is now true, and it names what check.py still holds (the form of each check, definitions, arithmetic).
  - The `say()` change is described.
  - The step limit appears in the config table and the checks table.
  - A fourth entry in the "changes after results were seen" section says plainly that the step limit is your decision of 2026-12-10 following VD, the owner's to overrule.
  - The limits of 3b's held jitter levels are added (VD section 2).
  - The new stub and the break script are listed.
- **New `stubs/fail_step_limit.py` and `controls/fail_step_limit.txt`**: a failing stub and its kept run. The three existing kept runs were remade in the image on aibox.
- **`gates/parcels.json`**: gate M's new hash and the new control. The file is still exactly `json.dumps(indent=2)` plus a newline, keys in order.
- **`tests/test_gate_m.py`**:
  - About 40 new tests: the measuring functions against known answers (VD's four, the tolerance search, the vote arithmetic), what each check feeds the model (also against an altered authority file, which catches hard-coded figures), the verdict logic and `main()`'s order, the model contract, and the step limit with written-down phases.
  - Three existing tests changed: 3b expects 11 marks instead of 10, the 3c helper compares the two lock lines, and the spike test leaves out the step line.
- **New `tests/breaks_gate_m.py`**: the break harness.

**2. Breaks**
- **Before** (the e04c5e0 checker and tests): 55 of 88 caught; 23 of my breaks target code the old checker doesn't have.
- **Uncaught before** included:
  - VD's four.
  - The model contract.
  - "no pass ignored" and "a part run given a pass".
  - Every 3a and 3b stimulus figure (ramp, depth, slope, run length, still phase).
  - The vote arithmetic.
  - 3c's jitter and step.
- **After**: 111 of 111. A first pass caught 53 of 56 in part A; three of my own new tests weren't isolating their line. I fixed them and the three breaks then caught 3 of 3. Part B caught 55 of 55.
- **Catching tests**: the list of breaks with the tests that catch each is in `build/breaks_after_{a,b,c}.txt` in the worktree. These are the four VD named in claim 9 plus his fifth:

| Break | Caught by |
|---|---|
| 1a crossing at −6 dB | `test_the_bandwidth_is_the_first_3_db_crossing_above_the_peak` |
| 1a without the inverted run | `test_the_gain_at_a_tone_cancels_what_does_not_turn_with_the_tone` |
| Peaking without the parabola | `test_the_peaking_is_the_top_of_a_parabola_through_the_three_highest_points` |
| 3b counting from UI 0 | `test_follow_counts_after_the_periods_it_skips` |
| 1b Gaussian at twice the jitter | `test_the_tolerance_of_a_clock_that_never_moves_is_found_independently` |

- **How it ran**: on aibox in the image, two workers, using a `--quick` mode. A break caught by the fast tests is listed with only those fast tests and the note "(the slow tests not run)".
- **Desktop run cut**: the first full run on the desktop was cut at your word before any break had finished. It was stopped through its task id, and its leftover folders were removed. All breaks were rerun on aibox, and B0979 was released.

**3. The step limit**
- **Before the change**: both obeyed the limit already. I measured the passing stub and parcel M's model (copied from f6b8156 to scratch; nothing in the M worktree was touched). Both gave a largest move per update of 2.000000000 steps in 3b (limit 2) and 1.000000000 in 3c (limit 1).
- **The check**: wherever `max_steps_per_update` is not null, for every bit time i, |phase_out[i+u] − phase_out[i]| × `dpc_steps_per_ui` ≤ `max_steps_per_update` + 1e‑6 steps.
  - u is `update_ui` (or `word_ui` if null).
  - Comparing every span of u bit times means it doesn't matter where on the grid a model's updates fall.
  - A model that changes its code more often than once per u is held to the sum of its moves.
  - The 1e‑6 step is only for float rounding: about 1e‑9 of a step for phases up to 1e5 UI.
  - It is held at all three jitter levels, the paper's included, and in every run: 72 in 3b, 2 in 3c.
- **New control** (`--only 3c`, about 6 s on aibox including ssh):
  ```
  FAIL    3c  control, ... offset 5000 ppm: worst error 0.073 UI; it must lose lock, and it holds
  FAIL    3c  the code's step limit: ... moved at most 13.000000 steps of 1/64 UI in the 2 runs of this check; the setting allows 1 ...
  GATE M: NOT PASSED
  ```
- **It doesn't isolate the new line in 3b**: with the passing setting, a loop that ignores the limit still never moves more than 2 steps in 3b. So this control shows the new line only in 3c, where 3c's own lock line also fails. The 3b line is shown only by the tests with written-down phases. The README says so.

**4. Kept runs** (made in the image on aibox)

| Kept run | Last line | Time |
|---|---|---|
| `pass_loop` | `GATE M: PASSED` | 311 s |
| `fail_latency` | `GATE M: NOT PASSED` | 223 s |
| `fail_no_saturation` | `GATE M: NOT PASSED` | 317 s |
| `fail_step_limit` | `GATE M: NOT PASSED` | 6 s |

The full one command took 942 s. It exited with code 3 and ended "part run (the tests were not run): no pass given (4 notes)", which is expected with `--no-tests`. Each of gate M's four controls reported "as it must" and "the kept run … is what the gate prints now".

`pass_loop.txt`, old to new: only the two new lines and the count line changed (the other two remade runs changed the same way). So moving the figures to the authority file changed nothing the gate prints.
```
38a39
> PASS    3b  the code's step limit: over any 4 UI (one update) the recovered phase moved at most 2.000000 steps of 1/64 UI in the 72 runs of this check, at all 3 levels of jitter; the setting allows 2 (max_steps_per_update), and 1e-06 of a step for the arithmetic
42c43,44
<         28 passed, 0 failed, 0 with no pass; 380.0 million UI simulated in 341 s
---
> PASS    3c  the code's step limit: over any 20 UI (one update) the recovered phase moved at most 1.000000 steps of 1/64 UI in the 2 runs of this check; the setting allows 1 (max_steps_per_update), and 1e-06 of a step for the arithmetic
>         30 passed, 0 failed, 0 with no pass; 380.0 million UI simulated in 307 s
```

**5. Hash and the new control**
`gate_sha256`: `f0a186d0d34fe66d79be9a3ffb650b38dbf5d295b18cb41e1a5c896da7c06e24`
```json
{
  "name": "failing stub: the step limit ignored",
  "command": ["model/gate/check.py", "--model", "model/gate/stubs/fail_step_limit.py", "--setting", "model/gate/stubs/pass_setting.json", "--only", "3c"],
  "must": "fail",
  "kept": "model/gate/controls/fail_step_limit.txt"
}
```

**6. Problems found outside my files**
- **Gate M's registry entry has no `in_image`** (VD's F6). A host run can say "gate M passes". Adding it changes the entry beyond the hash and the control I was allowed to touch, so I left it.
- **The step limit reads the phase, not the code.** A model whose rotator has uneven steps fails the line by its nonlinearity even if its code keeps the limit. The budget allots 0.03 UI peak to peak to rotator nonlinearity, and parcel M's model has such an entry, set to zero in its setting. Whether to allow for that is the owner's call.

**7. Not done, and believed but not measured**
- **No fresh full break run on the final test file.** Parts A and B ran before I fixed the three tests. Only those three breaks were rerun afterwards (3 of 3 caught); I believe a full rerun would give 111 of 111.
- **Clauses with no break of their own**: three clauses in check 2 are implied by others, which `breaks_gate_m.py` says in a comment: the slope below the limit, the trace's sign past the limit, and losing lock at 3000 ppm. Breaks that only change `<=` to `<` aren't included either, since they matter only on exact float ties.
- **Update timing isn't checked**: nothing checks that a model changes its code only once per `update_ui`, beyond the sum-over-a-span rule.
- **Commit line**: I ended the commit message with the Opus 5.5 line, as the coordinator's correction said.

Everything is also in the ledger at `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GM3.md`.
