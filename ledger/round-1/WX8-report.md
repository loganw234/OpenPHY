Saved by the lead from verifier WX8's last message of 2026-12-11 (saved within minutes of its arrival, at the
time the ledger's entry for it gives), word for word. WX8 read a copy of gate X (calib/gate/) as its eighth
round ended (branch gate-X4, a271098) in which the lead had planted errors; the key to them (key-WX8.md) was
written and hashed in lead.md before the copy was planted, and the lead's scoring of this report against that
key is in lead.md. What it says of the planted lines is true of its copy, not of the writer's tree.
The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WX8 report: gate X after round 8

All runs were on aibox in the pinned image, through the start gate. The load beside the figures was 6.9 to 11.3 (`/proc/loadavg`, 12 processors, about 11 other OpenPHY bookings live). Bookings B1231 and B1237 are released. Times are the container's clock.

I ran:
- the suite twice;
- three controls against their kept runs;
- `gates/run --hash`;
- the late-import run with 3365 planted files;
- seven flow-misbehaviour modes and the signal cases;
- the netlist-size modes;
- the strict-reader and range probes;
- the PATH plant;
- 21 breaks by `--only`: 8 of the writer's and 13 of my own.

I only read: the tests I did not break, `tie.py`, and PLAN section 12 (not opened).

## Findings, most serious first

1. **Eleven of my thirteen breaks of the round's new code passed the whole suite uncaught** (`work/a/build/wx8_run2/breaks.txt`, "breaks: 10 of 21 caught by a failure"). The 8 writer breaks I chose were all caught by a failure. Each of my uncaught breaks was applied alone to a fresh copy:

   | Break | Change | What the missing test would need |
   |---|---|---|
   | `wx8_slack_negative` | `(1 + 1e-9)` to `(1 - 1e-9)` on the plate bound | a case exactly at the bound |
   | `wx8_normal_min_inclusive` | `abs(v) <= NORMAL_MIN` | a value exactly 2.2250738585072014e-308 |
   | `wx8_near_one_direction` | neighbour list built one way only | a resistor written in the other direction |
   | `wx8_pivot_1e100` | `PIVOT_RELATIVE` 1e-12 to 1e-100 | a network refused only just beyond 1e-12 |
   | `wx8_pivot_1e3` | `PIVOT_RELATIVE` 1e-12 to 1e-3 | a sound network between the two |
   | `wx8_kind_not_applied` | `out[k] = v` instead of `kind(v)` | a float written for an int key |
   | `wx8_still_not_said` | the second "still ran 10 s" FAIL removed | the `setpgid` case |
   | `wx8_closing_no_end_groups` | `end_groups()` removed from `closing()` | a test of `closing()` ending groups |
   | `wx8_realpath_dropped` | the real-path half of the `foreign_modules` test dropped | Debian's `sitecustomize` link in the self-check test |
   | `wx8_members_by_pgrp` | `fields[2]` instead of `fields[3]` | a child in another group of the same session |
   | `wx8_zombies_counted` | zombie skip removed | a zombie in the group |

   `wx8_members_by_pgrp` and `wx8_zombies_counted` may be equivalent for every flow the tests can make (a flow started with `start_new_session` has session equal to group), so I count them weakly. The first nine are real gaps. The README's "a figure at the bound is taken" (line 57) cites `test_the_plate_at_each_bound`, and that test has no case at the bound: its nearest are 67.2499 and 67.2501. My probe (`strict3.txt`) shows the gate does accept hand 67.25 with figure `67.2`, and hand 67.15 with `67.2`. The test cannot tell whether that still holds.

2. **`group_members` compares the session field, not the process group** (`check.py` 790: `int(fields[3]) == pgid`; the docstring says group). A child that calls `setpgid(0,0)` stays in the flow's session, so it is seen but `killpg` cannot reach it.
   - **Evidence:** mode `setpgid` (`wx8_run1/modes.txt`): the gate waited 10 s and printed `FAIL flow ... 1 process of its group still ran 10 s after the gate ended them`, then did the same again at `closing()`, 21 s in all. The child, `sleep 603`, was alive after the gate ended.
   - **README:** line 554 states only `setsid`; `setpgid` is not stated. The writer's `Leftovers` has no such case.

3. **The gate catches no signal and a flow's group survives the gate being killed** (`wx8_run1/sig.txt`). Against a flow blocked with `sleep 607`: SIGTERM left it alive (gate rc -15) and SIGHUP left it alive (rc -1). The SIGINT case is inconclusive; the gate was killed at my 20 s cap, rc -9, and the sleeper was left. I did not test the code path of a signal landing just after a flow's start.
   - **README:** says only "a killed gate prints no verdict and does not exit 0" (line 560); that processes are left running is unstated.
   - **Inside the container:** the container teardown hides it, but under any caller that keeps the container the flow keeps running.

4. **Programs started by name are an open route across runs, and the README does not state it** (`wx8_run3`, `run3.out`).
   - **PATH:** its first entry, `/headless/.local/bin`, does not exist, but `/headless/.local` is writable by the gate's user (`facts.txt`).
   - **Run 1 of the pair:** a flow wrote `magic`, `FasterCap` and `ngspice` there.
   - **Run 2, same container, `--only inputs`:** the marker file shows all three planted programs ran.
   - **Where the gate starts them:** `tool_versions` runs all three before any flow. `fieldsolve.solve` (FasterCap, whose figures decide SG13G2 (c) and (d)) runs in `part_solve`, also before the flow.
   - **Within one run:** I found no bare-name start after a flow's first process, so a single run is closed. Across runs in one container (`gates/run --controls`, if it shares one) a planted `FasterCap` could stand in for the gate's field solve.
   - **`tie.py`:** starts `ngspice` through `sim/spice.py`, by name, before the ring flow.
   - **Not run:** I did not run the planted `FasterCap` through the solve to a verdict.
   - **README:** line 96 says the children "none of them Python" and nothing about PATH.

5. **README text that is false or unsupported:**
   - Line 338: `tool_probe_timeout_s` is "(1 to 3000)". The code (`NUMBER_KEYS`), the test's `NUMBER_RANGES` and my probe (3600 accepted, 3601 refused) all say 3600.
   - Line 748: "138 since round 8". `BREAKS` has 140 entries (104 before the round plus 36 new; counted by `ast`).
   - The writer's N5 ("group-id reuse") cites README 559 with the words "were the system to give that id again". They are not at 559 or anywhere in the README (searched with Python). Group-id reuse at `end_groups` is a stated-nowhere limit.

6. **`spice_value(signed=True)` takes underflow as 0.** `1e-400`, `1e-330` and `1e-324a` return `0.0` (`strict.txt`). The docstring and README line 145 say `1e-400` is refused as not positive and finite; that holds only unsigned. Signed is used only for the published ring netlist, whose hash is held, so there is no live exposure.

7. **Smaller points:**
   - `numbers_of` takes `2.0` for an int key (`1.0` gives `1`). The README says "whole where it must be", so this is arguably fine, but the test list has no such case.
   - `numbers_of` does not validate `"what"`.
   - `effective_r` called directly with a value of 0 or infinity raises `ZeroDivisionError`, not `Unsolved`. Unreachable through `read_rc_netlist` (values must be positive finite).
   - The pivot rule refuses sound networks. A series of 1e-3 and 1e9 ohm (span 1e12) gives `Unsolved`; 1e-2 and 1e9 gives an answer 3.6e-6 off the exact one. The README states that it can refuse. The kits' own `wire_r` netlists are one resistor, two nodes, least pivot over largest conductance 1 (`pivot4.txt`), so they are nowhere near it.
   - The ranges in `NUMBER_KEYS` have no stated reason or "measured" text anywhere. README line 652 says authority.json numbers are "the gate's own" but not that the ranges are the writer's choice.

## What did not fail

- **Suite:** 196 tests OK twice, in 124.3 s and 122.4 s. The 196 test names are identical between the two runs (`suite1.txt`, `suite2.txt`).
- **Tree listing:** the listing is identical before and after (`list_before` / `list_after_*`). No `__pycache__` was left.
- **Hash:** `gates/run --hash` gives X `64d25f1b…f9...` (gate) and `0cdc07c7…` (pass_lines), equal to the registry in my copy.
- **Controls against kept runs:** `pass` 91 lines, `fail_gap` 110 and `fail_sideoverlap` 93, 0 lines differing under `steady()` (`cmpkept.py`). Verdicts: PASSED, NOT PASSED, NOT PASSED.
- **Late imports:** with 3365 planted files, every standard-library name plus `sitecustomize`, `usercustomize` and `gdstk`, in 12 places, the full pass control ran in my process (`late4.txt`). It ended `GATE X: PASSED`, exit 0, with zero modules first imported after the flow's first process, `foreign_modules()` empty, and no marker written.

## Point 1: sys.path and plants

Facts under `python3 -I -B` in the container (`facts.txt`), user uid 1000:

| `sys.path` entry | Exists | Writable or creatable |
|---|---|---|
| `/usr/lib/python312.zip` | no | no (`/usr/lib` not writable) |
| `/usr/lib/python3.12` | yes | no |
| `/usr/lib/python3.12/lib-dynload` | yes | no |
| `/usr/local/lib/python3.12/dist-packages` | yes | no |
| `/usr/lib/python3/dist-packages` | yes | no |
| `__editable__.kqcircuits…path_hook__` (relative) | no | no directory |

- **Under `gates/run`:** I did not start it as `gates/run` starts it; the controls ran by the registered command.
- **`PYTHON_DIRS`:** the five absolute entries, all root-owned.
- **Compiled-file plants:** not run. `load_file` compiles source and reads no `.pyc` (read in `check.py` 83–85).
- **`foreign_modules` limits stated by the README (111–116):** removed from `sys.modules`; a C extension's code; a module with no file; what a flow does in its own process. Not stated: a module whose `__file__` a module sets itself; a real path leaving Python's directories through a link (the code takes `realpath` of the file, so a link out is foreign, but a link in is Python's).

## Point 3: what a flow leaves (gate-level modes, `modes.txt`)

All with a flow that exits 3 at `offers` after its action:

| Mode | Result |
|---|---|
| `sleep` (child, same group) | ended; FAIL names it; 1.8 s |
| `grand` (two grandchildren) | ended; FAIL names 2; 1.5 s |
| `spin` (forker for 20 s) | ended; 1.7 s |
| `timeout` (limit 3 s via a scratch copy of authority.json) | ended; FAIL "did not finish in 3 s"; 3.4 s |
| `setsid` | left alive; no FAIL about it (stated, README 554) |
| `setpgid` | not killed; 10 s wait, FAIL twice (finding 2) |

- **`/proc` writes** (`run1.out`): a flow wrote `GATE X: PASSED` lines through `/proc/<ancestor>/fd/1`. They reached the run's output between the gate's header and the real `NOT PASSED` line. The gate's own entry was denied. Exit code 1.
- **After the gate:** a `setsid` flow holding the shell's stdout wrote `GATE X: PASSED` after the gate's `NOT PASSED`, so the run's last line was forged.
- **The one command's verdict:** not shown, because I did not run `gates/run` with a flow of mine.
- **README 538–560 vs what I found:** they match for the `/proc` ancestors and for `setsid`. The `setpgid` and signal cases are not in them.

## Point 4: strict readers and ranges

- **Whole numbers:** 306 to 308 digits taken, 309 and 310 refused, both signs. `-0` taken; `1e309` and `-1e309` refused; `NaN` and `-Infinity` refused. `1e-400` loads as 0.0 and `5e-324` is taken as is. A repeated key, a trailing character, a BOM, 100000-deep nesting, a missing file, a directory and bad UTF-8 are each a named `Refused`.
- **Not tried:** leading zeros (not valid JSON anyway).
- **Plate decimals:** `67.2` and `67` are accepted against hand 67.2262. `67.20`, `67.0`, `6.72e1`, `67.2E0`, `0.0`, `-67.2` and `true` are refused; `67.` is not JSON.
- **At the bound:** hand 67.25 with figure `67.2` taken, and hand 67.15 with `67.2` taken. Hand 67.1499 with `67.2` refused.
- **`numbers_of`:** all ten ranges refused one step below the low end and one step above the high end. Absent key, extra key, extra entry key, missing or blank `why`, number-valued `measured`, a list or no `numbers`, and an entry that is a bare number are each refused by name.
- **Test list vs code:** the test's `NUMBER_RANGES` equals `NUMBER_KEYS` by an equality assertion, so it cannot drift silently; none of README, code or test fixes the README's wrong 3000.

## Point 5: causes named truly

- `spice_value` probe: `4.9e-324`, `5e-309`, `1e-308`, `1e-290a` and `2.2250738585072011e-308` are refused as not normal. `2.2250738585072014e-308` and `2.2250738585072015e-308` are taken.
- `effective_r` against my own `Fraction` solve:
  - 29 hand-made networks gave the right result or the named cause. Two refinements: `value nan` gave `Unsolved`; `a == b` returns `1.0` for the single-resistor probe, since `a` and `b` are the node names in the probe (the function's own rule returns `None`, so my row for it is not a reachability test).
  - Parallel at 1e-3 and 1e9 is right. Series at 1e12, 1e13, 1e14 and 1e-9/1e9 are `Unsolved`.
  - 400 random networks with disconnected parts: reach agreed in all 400; one value differed by 1.4e-9 relative, accepted.

## Point 6: size limits and reach (`modes.txt`, `strict3.txt`)

- **Bytes:** 999999 and 1000000 taken; 1000001 refused, by name, through the gate.
- **Lines:** 20000 taken; 20001 refused. A last line with no newline at 20000 is taken. Blank lines count.
- **Nodes:** a chain of 1000 is solved and 1001 is refused by name, through the gate and the function.
- **Timing:** the hub network at 100, 200 and 300 nodes took 0.1, 0.4 and 1.4 s (load 10.1). A chain of 1000 took 0.63 s. I did not run the complete graph the README's 340 s extrapolates from, so that figure stands unchecked.

## Point 7: tests and harness

- **Breaks:** 21 by `--only` (baseline 196 tests, 116.4 s). The 8 writer breaks I chose, each caught by the named test: `b_group_not_ended` (3 tests), `a_self_check_end_off` (`SelfCheck.test_before_the_last_line`), `c_numbers_texts_unheld`, `d_result_unchecked`, `e_memory_unnamed`, `f_plate_tolerance_06`, `f_stage_oserror_words`, `f_harness_only_error_not_said`. Of my 13: `wx8_end_wait_zero` and `wx8_timeout_no_end` caught; the rest are in finding 1.
- **Not done:** I did not make five of the writer's breaks again (the writer's "45 of 45" and "8 of 8" are unrepeated beyond these 8). I did not run ten of the 36 new breaks.
- **Harness:** `hit = [b for b in failed if b in seen]`, so a test that vanishes is neither a catch nor flagged. `Harness` has no test for a vanished test. I did not run a break that makes tests vanish.

## Point 8: controls and registry

- `made.txt` says round 8, commit 23ddbfa, ten control runs and ten second runs. I matched its first-run times against the writer's table (`pass.txt` 21:57:59 to 21:59:47, and so on).
- I did not re-make the other seven controls.
- The 74 kept files under `controls/breaks/` are unchanged since round 6, as the README says (line 749).

## Point 9: limits and text

The writer's cited lines for L1 to L24 and N1 to N15, opened with a script:

- **Quoted words found at the cited line:** all except two. L8 sits at 622–623 across a wrap (the writer cites both), and N5 is absent (finding 5).
- **Two cited lines carry the words on the wrap:** L23 at 35–36 and N10 at 49–50. N1's words sit at 111–112.
- **Before's limit sentences against the tree's:** the changed sentences are the part-run (35–37), `strict.load_json` (49, 144), the plate figure (53–59), and the `/proc` paragraph (526–560). All earlier limits are still present. The old line "the gate's output is closed to the parcel's processes" is now correctly "own process".

## Point 2: programs started by name

| Program | File and line | Before or after the flow's first process |
|---|---|---|
| `magic`, `FasterCap`, `ngspice` (version probes) | `check.py` `tool_versions`, called from `run` | before |
| `FasterCap` | `fieldsolve.py` 85, via `part_solve` | before (part order: inputs, solve, extract) |
| `ngspice` | `sim/spice.py` 67, via `tie.py` | before, in `tie.py`'s own order; `--ring` runs the prediction after |
| the flow's own `python3 -I -B` | `check.py` `run_part_process` (`sys.executable`, absolute) | after, not by name |

I planted all three names in `/headless/.local/bin` (finding 4). `sim/spice.py` as it stands in the tree starts `ngspice` by bare name.

## Tables

**Functions probed:** `spice_value` (46 tokens, both signs); `_whole`/`load_json` (306 to 310 digits and 13 other forms); `decimals_of` (9 forms plus Python float, bool, int, `1e22`); `Lines` plate check (29 figure/hand pairs); `numbers_of` (10 keys, 14 values each, 10 entry shapes); `effective_r` (31 hand networks plus 400 random); `read_rc_netlist` (bytes and lines at the limit ±1, no trailing newline, limit 0, `None`); `foreign_modules` (read only); `group_members`/`end_group`/`end_groups`/`run_part_process` (7 modes plus 3 signals). Details are in the sections above.

**Tests read, with their list of cases beside the code's rule** (the ones that stood out):

| Test | Its cases | The code's rule | Missing |
|---|---|---|---|
| `test_the_plate_at_each_bound` (19) | each side of ±0.5×10^-d at 0, 1, 2, 7 decimals; exponent, 0, negative, `true` | `abs(hand-fig) > 0.5*10**-dec*(1+1e-9)` | a case exactly at the bound |
| `test_whole_numbers_at_the_bound` | 308 and 309 digits, both signs | `len(text.lstrip("-")) > 308` | none |
| `test_a_subnormal_value_is_refused_by_name` | `4.9e-324`, `1e-310`, `2e-308` refused; `2.3e-308` taken | `abs(v) < NORMAL_MIN` | `NORMAL_MIN` itself and a value just below it |
| `test_each_range_both_sides` | each of ten ranges, lo/hi taken, one step outside refused | `lo <= v <= hi` | an int key written as a float |
| `Sizes.test_*_both_sides` | bytes, lines, nodes at the limit and one past | `> max_*` | none; no test at the actual `authority.json` values |
| `Leftovers` (4) | sleeping child, grandchild holding the log, child at the limit, none | `group_members` by session | `setpgid`, `setsid`, the second FAIL, `closing()`, plural count, a zombie |
| `Causes8.test_a_network_the_solve_cannot_hold` | one network, ratio 1e600 | `PIVOT_RELATIVE = 1e-12` | any network near 1e-12 |
| `SelfCheck` (5) | a foreign module among six sound ones; the file list; start; `closing`; not the gate's process | `foreign_modules` | the `sitecustomize` link, a module with no file |
| `ImportPath` (10+1) | two names at start, `ctypes`, `struct`, `sitecustomize`, `.pth`, each at two places | no `sys.path` change | none; it holds trivially |
| `Harness` (5) | failed, errored and passed baselines; an error alone; a FAIL with an error | `main` | a vanished test |

**Figures:**

| Where it stands | Figure as written | Source | Value I redid |
|---|---|---|---|
| README 338 | tool probe range 1 to 3000 | `check.py` `NUMBER_KEYS`, probe | 1 to 3600 (3601 refused) |
| README 748 | 138 breaks | `ast` count of `BREAKS` | 140 |
| README 343 | 340 s at 1000 nodes | 22.01 s × (1000/400)³ | 343.9 s (I did not run it) |
| README 347 | 43 numbers in `check.py`, 22 in `strict.py` | `ast`, type and value, bools excluded | 43 and 22 |
| README 54 | 67.2262 is 0.026 from `67.20` | 67.2262 − 67.20 | 0.0262 |
| README 144 | 308 digits taken, 309 refused | `_whole` | confirmed by run |
| README 304 | 67.226 | 8.8541878×4.1/(0.96−0.42) | 67.226 |
| Report | 196 tests, same names twice | `suite1/2.txt` | 196 each, names equal |
| Report | breaks: 45 of 45; 8 of 8 | not repeated beyond 8 | not checked |
| `made.txt` | pass 21:57:59 to 21:59:47 | read only | not re-run |

## What I did not check

- The writer's 36 new breaks beyond the 8 I ran; five of the writer's breaks again; the whole harness (the lead's).
- `gates/run` with a flow of mine, so the one command's verdict.
- A planted `FasterCap` carried through the solve to a verdict.
- A signal that lands just after a flow's start, and SIGINT conclusively.
- Compiled-file plants.
- The 1000-node worst case (a complete graph) and the other seven controls against their kept runs.
- PLAN section 12's row for X.

Files are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX8\work\` (my limits are in `my-limits.md`; run outputs are in `a\build\wx8_run1` through `wx8_run3` and `a\build\wx8`).
