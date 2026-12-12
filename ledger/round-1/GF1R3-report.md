Saved by the lead from the writer's last message of 2026-12-11 (its notice came at 02:31; saved within
minutes, at the time the ledger's entry for it gives), word for word. The writer of gate F1 (the ring's
gate, `cells/ring/gate/`) reports its third revision round, GF1R3, under brief-GF1R3.md: commit b253255 on
branch gate-F1, on top of 0a07f3e. A claim, not evidence: the whole break harness on the final commit is
the lead's run and had not been made when this was saved. Its last section, "For the lead only", answers
the lead's start message about the lines planted in WF1b's copy and is cut from any verifier's copy, as is
the gate hash in "Registry entry". The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# GF1R3 report: gate F1, third revision round

**Outcome:** every section, A to F, is done on the desk. The tests pass twice on aibox. Fresh runs of all four controls match their kept runs line for line under `gates/run`'s masking, so no kept run was remade. One run is left to you: the break harness run whole on the final commit (about 94 min). My last whole run was one commit earlier; 6 of its breaks only made their tests err. I mended those six tests and the six breaks now pass a part run.

**Commit:** `b253255` on branch `gate-F1`, worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F1`, on top of 0a07f3e. The commits in order:
- `5f36992`, `479f39c`: sections A to E;
- `7f1ce2c`: PATH trimmed, and a test of mine fixed;
- `6963071`: six old tests made to fail by assertion, and `breaks.py --match`;
- `b253255`: the README's harness paragraph.

`check.py` last changed in `7f1ce2c`. Nothing merged. Booking B1223 is released (02:29). The ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF1R3.md`.

## Limits

### My list
Each ends "stated, README line N" with the line's first words.

| Item | Ending |
|---|---|
| L1 stage 0 stands for four stages | stated, 323: "When the four stages are one subcircuit, ring stage 0 stands for"; distinct stages at 326: "With four distinct subcircuits each is analysed" |
| L2 the eight sources are independent | stated, 335: "a stage's two outputs' noise in fact has a common part" |
| L3 one noise seed | stated, 339 "The transient is run with nominal devices (no mismatch) and one noise seed"; 394 "The sampling error of one noise seed" |
| L4 no mismatch in the jitter | stated, 410: "It is measured without mismatch" |
| L5 controls at about 74 times the density | stated, 376: "source's density, about 74 times the stage's own"; 506 "8a and 8b run at about 74 times it" |
| L6 8b shows linearity only; 8a holds the conversion to a factor of 2 | stated, 372: "What 8a and 8b show, and no more" |
| L7 the conversion is an unchecked model | stated, 408: "Nothing in this toolset checks the conversion" |
| L8 8n holds the reading, not the operating point | stated, 353: "It cannot hold the operating point" |
| L9 balanced point only | stated, 400: "the noise of the switched half-cycles is not seen" |
| L10 flicker left out | stated, 418: "Flicker noise is the one thing a lower edge touches" |
| L11 one rate, slow corner | stated, 512: "The jitter at ring frequencies other than 1.25 GHz" |
| L12 check 4 at one degree of freedom a seed | stated, 448: "one sd is pooled over the eight phases" |
| L13 mismatch per instance | stated, 478: "draws its own length (2 nm sd)" |
| L14 counts chosen after results were seen | stated, 155: "Lines chosen after results were seen say so" |
| L15 start-up from rest | stated, 526: "Start-up from rest: the gate kicks the ring" |
| L16 ideal supply; the load is a capacitor | stated, 515 "the supplies are ideal"; 519 "The interpolator: its load is a linear capacitor" |
| L17 / M4 the generator writes into the stream and the work files | stated, 269: "A generator's process can write into the stream above while the gate runs" |
| L17 not Linux | stated, 261: "Outside Linux there is no subreaper" |
| L17 writes anywhere in the tree | stated, 272: "write files anywhere under the mounted tree" |
| M1 what the self-check cannot see | stated, 207: "What the check cannot see: a module without a file" |
| M2 a process started outside the gate's tree survives | stated, 260/270: "process started outside the gate's tree of processes on the parcel's behalf" |
| M3 a reader relies on exit code and last line together | stated, 262: "So a reader relies on the exit code and the last line together" |
| M5 programs started by name | stated, 211: "The programs the gate starts by name are listed"; it continues with ngspice and `check.trusted_path` |
| M6 supplies at most 3.6 V (my choice) | stated, 126: "most 3.6 V, `check.SUPPLY_MAX_V`" |
| M7 noise step at most 10 ps | stated, 137: "`jitter.noise_step_ps` (at most 10 ps" |
| M8 the sources are not white | stated, 331–332: "so not white: its density falls as sinc^4(f x 10 ps)" |

### WF1b's table, G1 to P2, beside it
- **G1–G10:**
  - G1 stated, 517 "Layout: everything is on schematic".
  - G2 stated, 577 "`profiles/*.standin.json` are the gate-writer's stand-ins".
  - G3 stated, 516 "The regulator: D12's options are ideal supplies".
  - G4 stated, 519.
  - G5 stated, 528 "After the first failed check".
  - G6 stated, 68 "The claimed option is the one F1 is held to".
  - **G7 (was a finding) is mended and stated:** 250 "so a process that left the session and its parent (a double fork with `setsid`) becomes the gate's child", and 254 "**What the stream holds**".
  - G8 stated, 289 "prints each option's predicted stage delay and frequency".
  - G9 stated, 529 "5c sees only that the".
  - G10 stated, 277.
- **R1–R4:**
  - R1 stated, 525 "which can only make reach fail".
  - R2 stated, 524 "a hole narrower than 100 mV".
  - R3 stated, 145 `proposed_pass_lines.min_swing_of_supply.value`.
  - R4 stated, 499 "the **typical** corner is not run at all".
- **S1–S8:**
  - S1 stated, 523.
  - S2 stated, 521.
  - S3 stated, 445 "so the nominal run is the".
  - S4 stated, 448.
  - S5 stated, 411.
  - S6 stated, 484.
  - S7 stated, 511.
  - S8 stated, 510.
- **J1–J14:**
  - J1 stated, 512.
  - J2 stated, 505.
  - J3 stated, 316 "each distinct stage at its balanced point".
  - J4 stated, 335.
  - **J5 (was a finding) is stated:** 331–332 "so not white: its density falls as sinc^4(f x 10 ps), down to 0.164 …". `count_note` and the `noise_sources` docstring now say the same.
  - J6 stated, 418.
  - J7 stated, 339.
  - J8 stated, 408.
  - J9 stated, 372.
  - J10 stated, 353.
  - J11 stated, 420 "The proposal: the band".
  - **J12 (was a finding) is mended:** guarded at most 10 ps (`check.NOISE_STEP_MAX_PS`, check.py 401), with the reason at README 137 and in `authority.json` `jitter.noise_step_note`.
  - J13 stated, 381 "PASS only when the upper bound of the rms is at or under half the line".
  - J14 stated, 374 (the hand model).
- **P1–P2:**
  - P1 stated, 303 "Reported, no pass".
  - P2 stated, 68.

## A. Nothing a parcel's process can write is code to the gate

**A.1, loading by path.** The gate changes `sys.path` nowhere.
- `load_file` (check.py 72) compiles each file from its source.
- The files are listed in `LOAD_FROM` (64): spec, spec.profile, sim, sim.kits, sim.spice, bench.
- A package gets an empty search path.
- A load failure is a FAIL by name with exit 1 (`LOAD_FAILS`).
- The tests take `bench` from `check.bench`.

**A.2, imports and the self-check.**
- Python's modules are imported at the head of check.py, before the first generator. That includes `encodings.unicode_escape` (37), which WF1b saw imported late.
- `foreign_modules` (106) and `self_check` (126) run directly before the first generator (1439) and before the last line, in `verdict()` and in the unexpected-error path. Each finding is a FAIL by name.
- Run P put an import hook on 0a07f3e in six modes, including `--only reach`, which simulates. No import came after the first generator. On the new tree there were none either, and no (A) lines.
- README 186–211 ("What the gate runs as code") says what the check cannot see.

**A.3, tests (`tests/test_isolation.py`):**
- `test_the_gate_puts_nothing_on_sys_path` (72).
- `test_a_compiled_file_beside_a_gate_file_is_not_read` (82): a valid `.pyc` with the source's time and size beside each of the six files.
- `test_modules_planted_by_the_generator_are_not_run` (99): `encodings.unicode_escape` plus ten standard names, `sitecustomize.py`, `usercustomize.py` and a `.pth`, at the tree top and in the gate directory.
- `test_nothing_is_imported_after_the_first_generator` (158): five modes, one of them a line the gate must escape.
- `test_a_foreign_module_is_a_fail_by_name` (191): one module held before the generator, one imported after it.
- `test_foreign_modules` (217).

**Breaks** (`breaks.py`, "GF1R3, section A"): 12.
- The tree put back on `sys.path`.
- Import by name.
- Python's own loader (which reads `__pycache__`).
- unicode_escape not preimported.
- A late `xml.dom.minidom` import.
- The tree on `sys.path` plus a late `csv`.
- No check before the generator.
- No check before the last line.
- Three faults in `foreign_modules`.
- A writable directory kept on PATH.

**A.4, programs started by name through PATH.** Run Q found that the image runs as uid 1000. No directory on PATH or `sys.path` is writable by it, but the first PATH entry, `/headless/.local/bin`, does not exist.

| File:line | Program | Before / after first generator | Could a parcel's process shadow it? |
|---|---|---|---|
| check.py 606 (`run_generator`) | generator via `sys.executable` (/usr/bin/python3), full path | at the generator | No: full path, not writable |
| sim/spice.py 67 | `ngspice` by name, PATH from `os.environ` | after | It could have, by creating `/headless/.local/bin/ngspice`. **Closed by the gate:** `check.trusted_path` (206), set at 1438 before the first generator, keeps only directories that exist and that the user cannot write. The call itself is in sim/spice.py, which is another parcel's: yours |
| tests/test_isolation.py 249 (Leftovers) | `/bin/sh`, full path | test only | No (it was `sh` by name in my draft; closed) |
| every other test and breaks.py | `sys.executable` | — | No |

## B. What the stream holds (finding 1)

**The mend.**
- `prctl(PR_SET_CHILD_SUBREAPER)` is set with rule (c) (check.py 199). `close_process`'s printed line is kept, so the kept runs do not change.
- `reap_leftovers` (239) runs after each generator (635), before the last line (1375), and on the error and interrupt paths.
- A note is printed only when something was stopped.
- README 254–270 states:
  - who can write into the stream, and when: the generator and its children, while it runs, through the parent's `/proc/<pid>/fd/1`;
  - that after the last line nothing of the parcel's is alive on Linux, except a process started outside the gate's tree;
  - that outside Linux there is no subreaper;
  - that the exit code is the gate's own;
  - that a reader relies on exit code and last line together, never the text alone.

**Test:** `Leftovers.test_a_leftover_cannot_write_after_the_last_line` (249) is WF1b's `inject_stub` (a double fork with `setsid`) as a test. It passed in runs Q and R. Its two breaks (no subreaper; no reaping) were caught in run Q.

## C. Guards (findings 5, 6, 8)

**New guards** (each a FAIL by name):
- `supply_faults` (496) covers `order`, `slow_v` ≤ `fast_v`, each value above 0 and at most 3.6 V, `also_reported_at_slow_v`, the standings, and `from_profile_supply` given alone.
- `netlist_faults` (544) covers the four lists: not empty, distinct plain names, and the parameter lists without `as ad ps pd nrd nrs mm_ok`.

**README.** README 118–150 now lists every line with its full path, including both `max_step_factor`s, the supply options and the netlist lists. `Guards.test_the_readme_lists_every_one` holds that list against the code's.

**Texts.** `jitter.about` now states the ruling (half / twice / REFUSED) and all four controls including 8n. `count_note` and the `noise_sources` docstring now state sinc⁴.

**Tests:**
- `AUTH_EDGES` gets non-whole cases (W11).
- The ordered pairs are typed in the test as `ORDERED_PAIRS` (W12).
- `test_supply_options_on_each_side` and `test_netlist_lists_on_each_side`.

**Breaks:** 24 for section C. They include W11 (five) and W12, the noise-step guard, and a value dropped from the code's list.

## D. Tests and breaks

| Test (file) | Cases | Code's rule beside it |
|---|---|---|
| `Check8.test_a_failed_8b_stops_the_judgement` (rev 630) | 8b's source at twice its density: 8a, 8c and 8n PASS, 8b FAIL, the verdict NOT JUDGED | `ok_all &= ok` after `scale_ok` |
| `Check8.test_a_failed_control_stops_the_judgement` | 8a, 8c, 8n ×2 (unchanged) | 8b now covered above |
| `Check8.test_the_rulings_numbers_come_from_authority_json` | pass_share 0.2 makes 0.2 ps NOT DECIDED; fail_multiple 1.01 makes 0.75 ps FAIL | W16 |
| `Check8.test_8n_factor_comes_from_authority_json` | ref ×1.05 fails at factor 1.02, passes at 1.1 | W17 |
| `Jitter.test_noise_control` | on 1/f; the float above and below it; on f; the float below and above it; 0.85; on 1/f²; plus ×1, ×1.05, /1.05, ×2, ×0.5, NaN | `1/factor <= ratio <= factor`, both edges closed |
| `Jitter.test_jitter_verdict` | previous cases; a figure just above 0 passes; refused at figure 0, a negative figure, lower bound 0, line 0, a negative line; pass_share equal to, above, and just below fail_multiple | `jitter_refusal` (1030): each of figure, lower bound, upper bound and line not above 0, and pass_share ≥ fail_multiple. **The upper bound ≤ 0 alone has no case of its own** |
| `Jitter.test_floor` | 0 passes, a negative floor fails, plus earlier cases | `number(floor, at_least=0)` |
| `Decisions.test_cover` | NaN lowest, NaN highest, both NaN, an infinite highest, ends just past and on the band | `number()` on both ends |
| `Decisions.test_mismatch_guard` | one NaN sd, all NaN | `all(number)` |
| `Decisions.test_distinct_stages_are_not_pooled` | 4 same; each of 4 positions distinct; all distinct | `spacing_pooled` (966), W9 |
| `Decisions.test_the_second_look_has_new_seeds` | seeds typed: (1,3,4), (5,10,10) | `look_seeds` (971), W10 |
| `Jitter.test_noise_sources` | another tag at the same node and seed: \|r\| < 0.1, and the values differ | W5 |
| `Jitter.test_the_jitter_run_carries_its_seeded_sources` | the deck's first value on p0 is worked out from seed 7 typed in the test | W6 |
| `Endings.test_no_jobs`, `Endings.test_an_unknown_part` | exit 2 plus the guard's own line, and no "stopped on an error" | W13 |
| `UnexpectedError` test | exit 4 | `UNEXPECTED_EXIT` (142) |
| `Endings.test_a_part_run` | `--only generator`: exit 3 and its last line | W14 |
| The six tests run Q showed only erring under their breaks: `Prediction.test_good`, `Screen.test_case_does_not_hide_a_card`, `Screen.test_top_level_instance_refused`, `Analyse.test_too_few_cycles`, `Check8.test_distinct_stages…` | assert on the outcome (`raised` / `outcome` helpers) | — |
| `Guards` (AUTH_EDGES) | adds 3.5, 10.0, 10.5, 40.0, 1.5, 1.0, True, 13.0, 2.0 as non-whole and wrong-kind values; noise step 10.000001 and 200 | integer guards; `NOISE_STEP_MAX_PS` |

**Harness counting.** The harness now counts ERROR, time-out and vanishing apart from catches, and its last line gives the three counts. Section D adds 20 breaks.

## E. Text

- README 601–603 now reads "0.453 of the line (0.5 / 1.103…)".
- The noise step is guarded at most 10 ps, with its reason.

| Place | Figure | Source | Redone |
|---|---|---|---|
| README 601–603 | ×0.916 to ×1.103; 0.453 | `rms_bounds(1,157,0.95)` | 0.91570, 1.10306; 0.5/1.10306 = 0.45329 |
| README 331–332, `count_note`, bench docstring | 0.996 at 2.5 GHz, 0.5 near 32 GHz, 0.164 at 50 GHz, 0 at 100 GHz | sinc⁴(f·10 ps) | 0.99590, 0.49756 (32 GHz), 0.16426, 0 |
| check.py 493 comment | 3.6 V (3.3 V + 10 % = 3.63, rounded down) | arithmetic | 3.63 |
| Tests: 8n edges | 1/1.1, 1/1.21 | arithmetic | 0.90909, 0.82645 |
| Test W16 | 0.2 ps: upper bound 0.2206 > 0.2×0.569 = 0.1138 → NOT DECIDED; 0.75 ps: lower bound 0.6868 > 1.01×0.569 = 0.5747 → FAIL | `rms_bounds` | as written |
| Test 8b | ratio 2√2 = 2.83 against 2, outside 10 % | sqrt | 2.8284 |
| WF1b: finding 3 window | see the last section | — | — |
| WF1b: README 570 lower bound | 0.01475 | kept `fail_unequal` | matches (see the last section) |
| WF1b: README "0.46" (loose) | now 0.453 | above | 0.45329 |
| WF1b, not checked: 54 devices a stage; sweep GHz; sky130A 0.7166–1.593; effective dof 2.66/2.60/2.53 | — | simulator | reproduced by today's fresh `pass_ring` (65 lines, the same as the kept run under masking) |
| WF1b, not checked: phase noise −117.8 dBc/Hz | 10·log10(7.33·kT/P·(f0/Δf)²), 398.15 K, 38.2 mW, 1.25 GHz, 1 MHz | formula | −117.83 |
| J12: 0.74 of the rms at a 200 ps step | WF1b's script | — | **not redone** |

## F. Runs (aibox, each start through the start gate, booked as B1223)

1. **P** — 23:15:00 to 23:22:41. Import hook, new tree then 0a07f3e. Last lines: speaks `GATE F1: NOT PASSED`; `--only` modes `part run`; reach on 0a07f3e took 302 s. No late imports either way.
2. **Q** on `479f39c` — 23:32:30 to 23:33:44. The path probe ran. Tests: 121 run, one subtest ERROR from a fault in my own test (precedence). The harness stopped at its baseline (exit 2).
3. **Q** on `7f1ce2c` — 23:40:00 to 01:14:09. Tests: 122 OK twice. Harness:
   - "baseline: 122 tests, 122 passed …";
   - "252 of 258 breaks caught … 0 not applied; 122 of 122 tests that passed have a break";
   - "breaks: 252 caught by an assertion, 6 made an aimed test only err, time out or vanish (not caught), 0 missed".
4. **R** on `6963071` — 01:15:40 to 01:48:11.
   - Tests: 122 OK twice.
   - Part run of the six: "6 of 6 … 6 caught by an assertion, 0 … 0 missed (a part run)".
   - Fresh controls against the kept runs, under `steady()`:
     - fail_speaks 6 s, 17 = 17 lines;
     - fail_slow 508 s, 25 = 25;
     - fail_unequal 1190 s, 41 = 41.
     - Each exit 1, last line `GATE F1: NOT PASSED`, stderr empty.
5. **pass_ring** fresh run on `b253255` — 01:48:41 to 02:29:33. Exit 0, 2452 s, last line `GATE F1: PASSED`, 65 = 65 lines, the same.

No kept run's lines changed, so none was remade; `controls/` is unchanged.

**Yours (over an hour):** the harness whole on the final commit:
`export OPENPHY_NO_DOCKER=1; cd <worktree> && git checkout b253255 && sh …/startgate/startgate.sh <name> && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B cells/ring/gate/tests/breaks.py`
I expect 258 caught by an assertion, 0 erring and 0 missed.

## Registry entry (b253255)
- gate_sha256 `d782bd64802b74f68878fcffbaf05dc9c368c640c8568f1e32204d2d83cebeef`
- pass_lines_sha256 `6c9baaf0c6fd15e659e333a8680b29853ab31ffa51716f83dcd970e6c40dba02` (unchanged)
- Command and controls are as in GF1R2's entry: `cells/ring/gate/check.py --more-reports`, and each stub with `--more-reports`.
- Made by `scratchpad\GF1\entryR2.py` using `gates/run`'s own hash functions.

## Unverified
- **No whole harness run on the final commit.** The last whole run (on `7f1ce2c`) had 6 erring breaks; their tests were changed since, and only a part run covers them.
- **Some new tests did not fail on the old code.** The planted-module test and the import-hook test pass on 0a07f3e too: run P found no import a parcel could shadow after the generator in the modes tried. They hold the mend through breaks only.
- **Some new tests were not run against 0a07f3e.** The `sys.path` and `.pyc` tests should fail there by their assertions, but I did not run them on it.
- **The README list test.** `test_the_readme_lists_every_one` reads backticked dotted paths in one paragraph. A path written there without backticks would not be seen.
- **The upper bound alone at ≤ 0** in `jitter_refusal` has no case of its own.
- Whether `/headless` is writable was not probed. `trusted_path` makes it moot for PATH.
- WF1b's 0.74 at 200 ps was not redone.
- The README and test changes after `6963071` were not run in the image. Only the README's harness paragraph changed after it, and the fresh pass_ring run was on `b253255`.

## For the lead only
- **Finding 3:** check.py line 1045, `    return number(ratio) and 1.0 / factor <= ratio <= factor, ratio`. Its tests are in `test_noise_control`: on 1/factor, the floats either side of it, on factor and either side of it, 0.85, and 1/factor².
- **Finding 4:** README line 570, `  0.01367, 0.01475, 0.01539 against 0.0075); the gate stops.`
- **Finding 9, the README half:** README line 332, `   its density falls as sinc^4(f x 10 ps), down to 0.164 of the asked density at 50 GHz and 0.996 at 2.5 GHz`. My half is mended: `authority.json` `count_note` and the `bench.noise_sources` docstring now state sinc⁴ with these figures.
- **Finding 2, the 8a half:** tests/test_revision.py line 619, `        for name, sim, part in (("8a: the conversion three times the model", FakeSim({0: density_for(0.2, 3.0)}, ratio=3.0), "8a "),`. The 8b case is `test_a_failed_8b_stops_the_judgement` at line 630.
