Saved by the lead from WF4c's last message of 2026-12-11 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WF4c was the verifier of gate F4 (cells/rotator/gate/) after
its third revision round, reading a copy of the branch gate-F4 that held errors the lead had planted
(key-WF4c.md, hashed in the ledger before planting). These are the verifier's findings; the scoring against
the key and what the lead does with each finding are in lead.md. The report's "&lt;", "&gt;" and "&amp;" are
as the message carried them.

# WF4c report: gate F4 after its third revision round

Clock: 00:55 to 02:08 on 2026-12-11 (from `date`). Every run went to aibox through the start gate under the name `WF4c`. Run 1 started 00:59 and was done by 01:07. aibox was heavily loaded (the lead says near 11 of 12), so times below are of a loaded machine; I did not measure the load myself. Bookings B1256 and B1266 are released.

What I ran:
1. `probes/p1.py` (twice, the first time partly spoiled).
2. `probes/p4.py` (choices, planted modules with and without a simulation, two controls).
3. `probes/p2.py` (18 own breaks).
4. `probes/p5.py` (harness breaks 60 to 85).

The whole harness, the verdict run and `--long` were not started. Everything else I only read. All results are in `work\a\build\` and `work\b\build\`. `tree\` was not edited.

## Answer to point 1

**Run under `-I -B`, I could not make a generator run code of its own in the gate's process or have a line of its own taken for the gate's verdict.** I planted about 300 standard-library names plus about 45 optional names in eight places, in four modes (`--only 0`, `--jobs 2`, `--lower`, verdict start), and once with a real simulation. No planted module was imported and no `9z` line appeared.

Two gaps stay open:
- **A start that is not `-I` is not refused by flag.** An absolute `PYTHONPATH` outside the tree is accepted and counted as Python's own directory. With `-P -B` and `PYTHONPATH=/tmp/wf4c/abs_writable`, a forged `argparse.py` printed `GATE F4: PASSED` and exited 0 (finding F2).
- **A process that left by `setsid` is still not seen.** The README states this. My `setsid` survivors were alive 25 s later.

Before registration, show:
- (a) that `check.py` refuses a start whose `sys.flags.isolated` is not 1;
- (b) a test and a break for the file-writable branch of `simulator_dir`;
- (c) a test and a break for the narrowing of PATH after the generator;
- (d) a test and a break for relative and link entries and for `_within`;
- (e) the whole harness and the verdict run on the final commit, which are the lead's.

## Findings, most serious first

**F1. `simulator_dir` never looks at the simulator file, only its directory.**
- Where: `check.py` lines 607-612. The loop `for p in (exe, d): if os.access(d, os.W_OK)` tests `d` both times.
- Run: `s3_simdir.txt`.
- Readings:

| case | result |
|---|---|
| file 0777 in a 0555 directory | accepted, `(dir, None)` |
| symlink in a 0555 directory to a writable file | accepted |
| 0555 directory and 0555 file inside a writable parent | accepted (the parent is not looked at) |
| writable directory | refused, but the message names the file (`.../d4/ngspice`) as the writable place when the cause is the directory |

- README 281-283 says "fails 0a if that file or its directory is writable". That is false for the file.
- Test `test_rule.py` 190 builds a writable directory only, so no test holds the file branch.
- Not exploitable in today's image: `/foss/tools/bin/ngspice` is uid 0, mode 755, in a root-owned directory.

**F2. The gate does not check that it was started with `-I`.**
- Where: `check.py` lines 46-52. Only tree, empty and relative entries are refused. An absolute entry outside the tree becomes `PYTHON_DIRS`.
- Run: `s2_noI.txt`.

| start | result |
|---|---|
| `-P -B`, `PYTHONPATH` an absolute writable directory holding `argparse.py` | rc 0, forged `PASS 9z` and `GATE F4: PASSED` |
| `-P -B`, `PYTHONPATH=/tmp/wf4c`, the tree's parent | accepted, rc 2 |
| relative zip, relative absent directory, link into the tree, `sim/..` spelling, empty entry | refused |
| plain `-B` | refused |
| `-I` with `PYTHONPATH` set | ignored, rc 2 |

- Only the lead's own environment could set this, not the parcel. README 263-266 says "must be run as `-I`" but not that other starts are accepted.
- A one-line `sys.flags.isolated` check would close it.

**F3. A wrong figure in the README: line 193 says "2 T/256 = 6.52 ps".**
- 2 x 800 / 256 = 6.25 ps. The writer's own report says 6.25. The README line has the digits swapped.

**F4. Seven of my 18 breaks of the round's new code went through. Each of the 11 caught was caught by an assertion.** Run: `p2/summary.txt`.

| break | what it took out | result |
|---|---|---|
| B1 | `_read_as_a_directory` returns False | missed |
| B2 | real-path test of path entries | missed |
| B4 | `_within` as a bare prefix | missed |
| B5 | `late_modules` returns nothing | missed |
| B7 | PATH narrowed to the simulator directory first, rest kept | missed |
| B10 | members outside the group named but not killed | missed |
| B18 | `run_named` writes a failed test as ok | missed by the tests; `breaks.py` then printed NOT CAUGHT and exit 1 for breaks 1 and 2, so the harness cannot be fooled silently |

- B6 (no PATH narrowing, `simulator_dir` returns no directory) was caught only because `test_the_simulator_of_the_image_is_in_a_place_the_user_cannot_write` asserts the return value. The narrowing itself is still held by no test.
- The README does not state that relative or link entries have no test.

**F5. The 0b test has no downward case, and the writer's report says it has.**
- `test_gate.py` lines 213-223: `+1 nm` is `w=2.001u`, and the other cases are `l` 0.14, `ng` 2, `m` 2. All go upward.
- Report C says "+1 nm and -1 nm on w". There is no -1 nm case.
- The comment "up or down" is wrong. Harness break 69 is "only smaller count", which the upward cases do catch. No break covers "only larger count".
- Untested and stated: a changed model, a removed transistor, a reordering.

**F6. Pairs of choices that no rule holds** (`g_choices.txt`, `read_choices`, all accepted silently):

| pair | note |
|---|---|
| `reset_quiet_after_assert_periods` 200 with `reset_hold_periods` 1 | long run's reset |
| `release_offset_periods` 200 with `lead_in_periods` 1 | long run |
| `release_offset_periods` 200 with `runt_lead_in_periods` 1 | long run |
| `release_offset_periods` 200 with `spacing_lead_in_periods` 1 | long run |
| `reset_run_periods` 1 with `reset_latency_periods_max` 8 | long run |
| `code_setup_share` 0.9 with `code_hold_share` 0.9 | reaches `deck.code_sources`; also 0.99/0.99/0.99 with `strobe_high_share` |
| `max_step_ps` 10 with `stimulus_edge_ps` 50 | accepted |
| `runt_share_of_period` 0.49 with `interval_tolerance_share` 0.12 | accepted |
| `walk_half_codes` 16 | accepted |
| `mismatch_sigmas` 6 with 2 instances | accepted |
| `lanes_offset_codes` 128 with `reset_lane_offset_codes` 255 | accepted |

- The `code_setup_share` pair gives a `ValueError` "updates 1.2 ps apart leave no room" from `deck.code_sources`, which means a bad choice ends on an error text that names no choice. I called `code_sources` directly. I did not run the whole gate to see its last line.
- The README names four pairs and does not say that others are open.
- Pair edges: the test has the edge and a just-over case for pairs 1, 3 and 4. Pair 2 has equality plus 1.5/1 and 5/4, but no hair-over case.

**F7. The README does not state, though the writer's report does or the code shows:**
- `--long` was not tried under planting.
- No test holds the PATH narrowing.
- There is no test for relative or link entries.
- 0d aside, the `.spiceinit` in `build/sim/<run>/` is rewritten by the gate for each run. A `setsid` survivor could reach it, and the existing "can still write under build/" sentence only loosely covers it.

**F8 (minor). The `lanes` length in README line 83.**
- "16.6 x 18" depends on the drawn release. The planned figure is 16.5 + a draw in [0,1) = 16.5 to 17.5.

## Limits

My list is `work\my-limits.md`, 43 items. Quotes are from `tree\` README. Lines were opened by `work\chk_lines.py`; every row below was found at its line unless noted.

| my item | ended | words at the line |
|---|---|---|
| 1, 2 corner, temperature, supply | stated 374 | "the slow corner only, and mismatch at it; no temperature or supply sweep" |
| 3 schematic | stated 368 | "Extracted layout: schematic only" |
| 4 one kit | stated 436 | "deck.py takes the transistors of ihp-sg13g2 only" |
| 5 ideal source, input load | stated 370-373 | "The ideal source has no output resistance, so the rotator's input load on the ring" |
| 6 edges | stated 370 | "edges a tenth of the period" |
| 7 supply | stated 396 | "each instance has an ideal supply of its own" |
| 8 noise, metastability | stated 390, 395 | "jitter and noise"; "not by a model of metastability" |
| 9 1.62 GHz | stated 89 | "Nothing at 1.62 GHz is judged" |
| 10 625 MHz | stated 25 | "and at 625 MHz (reported)" |
| 11 1c on 17 codes | stated 93 | "1c is the peak to peak over 17 codes" |
| 12 1a on the walk | stated 95 | "1a is held on the 8 steps of the walk" |
| 13, 14 boundary, strobe places | stated 98-99 | "One octant boundary ... 3 strobe places" |
| 15 K T + T/3 | stated 383-384 | "Updates at exactly K periods apart in the steps run" |
| 16 2a on the walk | stated 188 | "the walk at D=1" |
| 17 runt definition | stated 196 | "shorter than a quarter of its own period" |
| 18 falling edges | stated 390 | "Falling edges' spacing, duty cycle" |
| 19 one code at D=2, 4 | stated 101 | "at D=2 and 4 at one code" |
| 20 six instances | stated 103 | "Three sigma, from six" |
| 21 a and a+2 | stated 108-109 | "counted as mismatch" |
| 22 mismatch as the kit models it | partly, 235 | "mm_ok 0 or 1 (the gate sets it anyway)" |
| 23 release places | stated 99-100 | "two release places (one in the steps, one in the lanes)" |
| 24 4b weak | stated 193 | "not that the second is 2 codes later" (the line carries the wrong 6.52, F3) |
| 25 whole-period slip | stated 411 | "has not been checked: no test or run of this gate tries it" |
| 26 declaration not held | stated 379 | "The declaration itself is held to no line." |
| 27 larger steps | stated 377 | "Steps larger than declared, updates faster than once a period" |
| 28 6.6 MHz | stated 434 | "row F4's 6.6 MHz repeat" |
| 29 power and area | stated 397, 444 | "Power is reported, not judged"; "Area. Not judged" |
| 30 allotments | stated 427 | "The lines are allotments, not measurements." |
| 31 0b | stated 415 | "What 0b does not show." |
| 32 0d | stated 419-425 | "0d hashes the files the kit's .lib lines name ... 19 model files ... that 0d does not hash" |
| 33 detects stimulus | stated 399-400 | "A circuit built to pass this stimulus only" |
| 34 setsid | stated 340, 404 | "start a process that leaves the generator's session (by starting a session of its own, setsid" |
| 35 later direct run | stated 337-340 | "so a generator that rewrote check.py owns every later direct run" |
| 36 `-I` not checked by flag | **a finding (F2)** | README 263-266 says "must be run as `-I`" and names only tree and relative entries |
| 37 PATH narrowing untested | **a finding (F7)** | README 283 states the narrowing; the missing test is stated only in the report |
| 38 `.spiceinit` rewrite | loosely, 342 | "a deck, a raw file or a log under build/", which does not name the start-up file |
| 39 no passing control | stated 474 | "without a control that must pass" |
| 40 verdict never run whole | stated 82 | "not measured whole" |
| 41 `--long` under planting | **a finding (F7)** | not found |
| 42 long-run pairs open | **a finding (F6)** | "Four pairs" only (52-57) |
| 43 seed | stated 21 | "so the lead's deciding run draws its own seed" |

**The writer's L1 to L52 plus the three added**, each opened by script:
- L1 to L3, L5 to L9b, L11 to L36, L38, L40, L41, L43, L45, L46, L48 to L52, X1, X2: the quoted words stand at the cited lines.
- Quoted wording differs only by markup or a line break, and the limit is stated there, for L4 (368), L10 (399), L42 (419), L44 (340-341), L47 (444, 397) and L43b (337-340).
- L37 (212): "the latency and up-by limits of the named state" is in the config paragraph, not a limit sentence. It says the limits are choices, which is the limit.
- L39 (411): the quote is two lines away because of the wrapped bullet.
- X3 (193): the 4b tolerance sentence is there, but its figure 6.52 is wrong (F3).

**Compared with `before\` README**: the changed lines hold every old limit sentence I searched for. I did not read the whole before-README against the tree line by line; I read the diff's added lines and my item search.

**WF4b's W1 to W11**:

| finding | status |
|---|---|
| W1 | mended in code (load by path, early imports, `self_check`); tests `PlantedCode` (277, 289, 322, 342); breaks 60-66 caught |
| W2 | mended (`sizes_of`, `sizes_changed`); the test has no downward case (F5) |
| W3 | tests and breaks 70-79 made, all caught by assertion (breaks 70 to 79 in my p5 run) |
| W4 | mended: `run_named.py`, three counts, `--only`; my B18 check is shown above |
| W5 | mended; test 175 holds both sides at 100 and 0.15 um a finger; no `ng=0` case, but `LIMITS` refuses it |
| W6 | four pairs held (verdict 479); others open (F6) |
| W7 | mended, break 67 caught; `setsid` stated |
| W8 | stated 419-425 |
| W9 | figures redone, see the table below |
| W10 | stated 193 (the figure in that line is wrong) |
| W11 | stated 383 |

## The nine points

1. **Not finite.** `finite()` is judged first. Break B17 (NaN as finite) is caught by `Finite.test_a_judged_figure_that_is_nan_fails_by_name`. `sizes_changed` treats NaN as different, so a NaN netlist could pass 0b; `deck.transistor_fault` refuses it first in today's code. I did not feed NaN through the gate.
2. **Values.** `gate_choices` holds 52 ranged keys and every typed end agrees with `CHOICE_RULES` (`test_the_table_has_the_ranges_typed_here` passes; breaks B15, B16 and 78, 79 caught). Pair gaps are in F6.
3. **Lines read whole.** I did not rerun the tests on this beyond the suite run. The suite passed (item 6).
4. **Kept runs** (`p1`, `p4`, each against its kept run under `steady()`):

| control | result |
|---|---|
| `fail_voice` | rc 1, 10 lines, identical to its kept run, and identical between two runs |
| `fail_late_divider` | rc 1, 323 s, 24 lines vs 24, same |
| `fail_edge_jumps` | rc 1, 682 s, 24 lines vs 24, same |

   The 0b counts agree with the kept runs: 885 of 897 in my plant run of the late stub and 897 transistors; the 840 of 852 line stands in the kept run and in my edge-jumps run. I did not redo them from the stubs' netlists by script.
5. **Children.** Every Python child I met was `-I -B`. The one without `-I` is the test's own, written as a tuple. I did not scan the tree after a run; `build/` came back as outputs. Not checked beyond that.
6. **Tests.** The suite ran twice: 132 tests, OK each time, the same 133 result lines (`count` plus 132 `ok`). Breaks 60 to 85 by `--only`: 26 of 26 caught by assertion, 0 by error only, 0 missed, 1216 s on aibox at the load above. This reproduces the writer's 8 of 8 on the breaks I reran by their numbers. My own 18 breaks: 11 caught, 7 missed (F4). Detail on the three kinds: caught by assertion 11; "caught" only by error or vanished name 0; missed 7.
7. **Unexpected error.** With no simulator on PATH the verdict start ended on `the gate stopped on an error it does not expect: FileNotFoundError ... 'ngspice' ... GATE F4: NOT PASSED`. Not tried for the other causes.
8. **Text.** F3 and F8 above, and the figure table below.
9. **What the parcel's process can reach.**
   - *Modules loaded late.* The gate imports everything it uses at the head. The plant run with a real simulation (`--only 0,4a`, 313 s) imported no planted module, and no late-import note appeared. In `p0_plant.txt` and `ps_plant_sim.txt` the planted log holds only the "planted in 8 places" line; the `IMPORTED` lines in other logs came from my own stub's `sys.path` insert of the tree top, not from the gate. The second round in a planted tree failed 0a because of that artifact of my stub, not the gate.
   - *Left-behind processes.* The cases below are `s5_left.txt`; the verdict start was in `p0_plant.txt`.

| case | gate's result |
|---|---|
| setpgid child | 0a FAIL by name and pid, rc 1 |
| grandchild | 0a FAIL by name and pid, rc 1 |
| child that left by `setsid` | not seen, rc 2; still alive 25 s later |
| grandchild via `setsid` | named FAIL, rc 1 (the child is in the group) |
| setpgid child then its own `setsid` child | named FAIL, rc 1 |
| zombie | not flagged, rc 2 |
| late writer through `/proc/<gate>/fd/1` | inconclusive: the gate had already gone (FileNotFoundError) |

   - *PATH.* A generator-planted `ngspice` on a PATH entry that did not exist at the gate's start was not run during a real simulation (`s9`, `ps_plant_sim`: shim ran False in both). So PATH narrowing works today, though no test holds it.
   - *Later runs.* The README states that the generator can rewrite `check.py` and own later direct runs (337-340). I confirmed the statement is there, not the effect.

## Functions probed (inputs tried)

| function | inputs |
|---|---|
| `simulator_dir` | file 0777 in dir 0555; symlink to a writable file; dir 0555 inside a writable parent; writable dir; PATH entry a link to a writable dir; an early PATH entry that does not exist; `:.:` entries with cwd lacking `ngspice` |
| `_read_as_a_directory` and the path refusal | relative zip, absent relative directory, link into the tree, `sim/..` spelling, empty entry, tree's parent, absolute writable directory; `-P -B` starts |
| `group_members` and `generate` | setpgid child, grandchild, `setsid` child, `setsid` grandchild, setpgid then `setsid`, zombie, late writer |
| `sizes_changed` | same, +1 nm, two reordered, one added, swapped plus one added, empty/empty, empty/one, NaN in both |
| `read_choices` / `PAIR_RULES` | the 14 pair cases of F6 |
| `foreign_modules`, `_within`, `late_modules` | read; tested only through breaks B3, B4, B5 |

I did not probe `foreign_modules` at a namespace package, a link out of or into Python's directories, or a sibling directory beginning the same name (B4 shows no test holds that).

## Tests read, with the code's own list beside each

| test | cases | rule and what has no case |
|---|---|---|
| `test_rule` 190 (writable simulator) | a writable temp directory first on PATH | code: file or directory writable; **no case for a writable file in a read-only directory, none for a link, none for a writable parent** |
| `test_rule` 211 | the image's own simulator | return value only; no narrowing case |
| `test_rule` 179 (setpgid) | one child | group or session; no `setsid` case in the gate's own tests (README states it); no grandchild |
| `test_rule` 277 (planted standard modules) | names queue, heapq, secrets, base64, hmac, binascii at the tree's top and the gate's directory; arguments `--only 0`, none (verdict), `--jobs 2`, `--lower`; PATH `/nonexistent` so no simulation | no optional names, no `sim/`, `spec/` or `build/` planting, no case with a simulator |
| `test_rule` 289 (no `-I`) | `-B` start; script directory in the path | no case of a relative, link or outside-absolute entry; B1 and B2 missed |
| `test_rule` 322 (foreign module) | `when` before and after | `foreign_modules` with `_within`; no sibling prefix case (B4) |
| `test_rule` 342 (pyc, `sitecustomize`, `.pth`) | later runs `--only 0` and `--lower` | no `--jobs 2`, no verdict (stated) |
| `test_gate` 175 (transistor values) | bad: w=1e3, 0, m=1000000, m=0, ng=100000, w=0.149u, 100.1u, l=0.129u, 10.01u, 0.29u/ng=2, ng=65, m=65, ng=1.5, m=2.5, mm_ok=2, as, ad, ps, pd, plus 200.2u/ng=2, 6400.1u/ng=64, 9.5u/ng=64; good: 0.15u, 100u, l=10u, 0.3u/ng=2, 64u/ng=64, m=64, mm_ok=1, 1e-6, 150u/2, 200u/2, 6400u/64, 9.6u/64 | `lo <= w/ng <= hi` and `LIMITS`: every bound has a case on both sides; no `ng=0`, no `ng` negative |
| `test_gate` 202 (kit-model name) | `sg13_lv_nmosx` refused, `inv1` taken | startswith("sg13"): no other prefix such as `sg13g2_` |
| `test_gate` 213 (0b by value) | same value 2u and 2.0u; 2e-6/ng=1/m=1; mm_ok; w 2.001u, l 0.14u, ng 2, m 2 each count 1; one added counts 1 | **no downward case; no model change, no removed transistor, no reorder** |
| `test_verdict` 429 (equal levels) | `[.3,.3,.7]`, `[.3,.7,.7]`, `[.5,.5,.5]` refused; `[.3,.30001,.7]`, `[.3,.69999,.7]` taken | `v0<v1<v2` inside (0,1): covered |
| `test_verdict` 459, 463 (ENDS) | all 52 keys' ends, each end inside, outside and on it, by a loop over the table (`levels` skipped, held by two other tests) | equal to `CHOICE_RULES` at the table level; the load, groups and order shapes are not in ENDS |
| `test_verdict` 479 (pairs) | 12 cases: strobe 0.5/0.5 T, 0.51/0.5 F, 0.75/0.5 F; first 4/4 T, 1.5/1 F, 5/4 F; quiet 2/3 T, 2.01/3 F, 5/3 F; release 3/4 T, 3.01/4 F, 30/4 F | each pair at its edge and over; pair 2 has no hair-over case; no other pair (F6) |

## Figures

| where | figure as written | source | redone |
|---|---|---|---|
| README 105 | 0.48, 1.49 | chi-squared(5) .05 and .95 quantiles (1.1455, 11.07), over 5, root | 0.4786, 1.4880 |
| `authority.json` mismatch note | 0.781, 1.211 | chi-squared(29) 17.708, 42.557 over 29, root | 0.7814, 1.2114 |
| README 107 | 2.04 at six | (N-1)/sqrt(N) | 5/2.449 = 2.041 |
| README 122-123 | one run in seventeen | 0.058 in the 6, 0.50 row, k = 1.5 | 1/0.058 = 17.2 |
| README 125-126 | 4.000, 8.000, 16.000 ps at 1.25 GHz; 6.000 ps | 0.02 x D x T/4 and 0.0075 x T, T = 800 | 4, 8, 16; 6.0 |
| README 90 | 3.086, 6.173, 12.346 ps; 4.630 ps at 1.62 GHz | the same at T = 617.28 | 3.086, 6.173, 12.346; 4.630 |
| README 193 | 25, 50, 100 ps | a quarter of D T/8, T = 800 | 25, 50, 100 |
| README 193 | 2 T/256 = 6.52 ps | 2 x 800 / 256 | **6.25 (F3)** |
| README 83 | 55 periods x 1 | `turn_lead_in` 4 + 17 codes x H 3 | 55 |
| README 83 | 41 x 2 | 3 + 0.5 + run 13 + segments 21.67 + tail 3 | 41.17 |
| README 83 | 16.6 x 18 | 3 + draw + run 13; 3 x 6 instances | 16.5 + draw; 18 (F8) |
| README 421-423 | 5 hashed, 19 not, 24 | 5 + 19 | 24 |
| README 277-279 | 4 directories, 7943 walked | the run `runs3/p1.txt` | not in my folder; taken from the writer, not redone |
| MACHINES, report B | 885 of 897 and 840 of 852 | kept runs | lines found in the kept files; 885 of 897 seen again in my run; 840 of 852 seen in the edge-jumps run's control |
| MACHINES | 278 s, 682 s | writer's runs | mine: 323 s and 682 s on a loaded machine; not a mismatch |
| report | 132 tests | my two suite runs | 132, twice |
| report | 26 breaks (60 to 85), 8 of 8 earlier | my `--only 60..85` run | 26 of 26 caught |

## Not checked

- The whole harness (85 breaks), the verdict run, `--long`, and any start of the gate with `--long` under planting.
- The kept runs' own line for a whole-gate run with a `setsid` writer: my late-writer probe was inconclusive.
- A full read of before-README against tree-README line by line.
- Whether the `code_setup_share` pair really ends on the unexpected-error line (I called `deck.code_sources` directly, not the gate).
- `_within` and `foreign_modules` at links and namespace packages.
- The gate with `ng=0` or NaN fed through a generator.
- 0b's greatest change that fails: not run.
- Children scan of the tree after a run; Python's own directories being unwritable (taken from the README and the writer, not rerun).
- Timing: my loaded-machine times of 323 s and 682 s agree with the writer's 278 s and 682 s only roughly for the late-divider control.

Absolute paths: results in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF4c\work\a\build\p1\` and `...\work\b\build\p2\`, `p4\` and `p5\`; my limits list at `...\WF4c\work\my-limits.md`.
