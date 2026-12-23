# The gate of parcel F1: the ring

This directory is the lead's. Parcel F1 builds what must pass it, may add its own tests under `cells/ring/`, and
may not change anything here. A change to this directory is a seam commit: it goes past a verifier and changes
the hash in `gates/parcels.json`. Drafted by GF1 (round 1), revised by GF1 on 2026-12-10 for the rebuilt budget
(`.ledger/round-1/brief-GF-rev.md`), and by GF1R2 on 2026-12-10 after WF1's verification (`brief-GF1R2.md`);
brought to parcel A's profiles and the shared code of 2026-12-21 by GF1R5 (`brief-cellgates.md`), and mended by GF1R5
the same day after WF1d's and WF1e's verification (`brief-GF1R5-mends.md`).

Run it on your work from the root of the repository, inside the pinned image:

```
python -I env/run -- python3 -I -B cells/ring/gate/check.py --more-reports --jobs 4
```

This is the registry's command (`gates/run` runs it on `cells/ring/generate.py`). `--more-reports` puts the
reports PLAN section 6's row asks for, the other supply option and the same generator on sky130A, in every run;
`--jobs 4` runs four simulators at once and prints the same (both under Time). To try the generator and its
netlists alone, in seconds and with no simulator: `... check.py --only generator`.

Or on aibox with `OPENPHY_ENV_HOST=aibox` in front. Its last line is `GATE F1: PASSED` or `GATE F1: NOT PASSED`;
anything else means it did not finish, or it ran part of the gate (`--only`:
`GATE F1: part run (--only ...), no verdict`), or it
ran against a line that is not F1's (below), or it was asked for `--help` (`GATE F1: no run (--help), no
verdict`, exit 0). A run that cannot start as asked (an unknown `--only` part, an `--only` that names no part,
such as `--only ','` or `--only ''`, `--jobs` below 1, an option it does not know) prints why and ends on
`GATE F1: NOT PASSED`, exit 2 (test classes `Endings` and, for an `--only` that names no part,
`test_round4.OnlyNothing`, which read the line as well as the code). A part run (`--only`) exits 3
(`Endings.test_a_part_run`); an error the gate does not expect exits 4 (below); a verdict exits 0 (`PASSED`) or 1
(`NOT PASSED`). An interrupt (Ctrl-C) stops what descends from the gate and ends on `GATE F1: interrupted, NOT
PASSED`, exit 130, without comparing the hashes or checking the modules first (WF1c's L46). The hashes are compared
and the modules checked before the last line of a run that reaches its verdict; an error the gate does not expect
ends with the modules checked and the hashes not, and a FAIL (B) from a look outside the verdict with neither. A
SIGTERM, SIGHUP or SIGQUIT ends the gate with no last line and can leave a process of the generator's or of its own
alive. A reader takes the verdict from the exit code and the last line together, never from the text alone ("What
the stream holds", below). How long a run takes is under "Time".

**Started otherwise** (GF1R4, section C; WF1c's F10). Before anything of the parcel's is read, the gate checks
its own start (`check.start_faults`): `sys.flags` must show `isolated`, `dont_write_bytecode`,
`ignore_environment`, `no_user_site` and `safe_path` set and `optimize`, `inspect` and `interactive` not, and there
must be no `-W` option and no `-X` option but one. That one is `gates/run`'s, which starts every gate as
`python3 -I -B -X pycache_prefix=<directory>` (GF1R5: until then the gate refused it, and no run by `gates/run`
could have passed): it is taken when the directory is the one Python uses (`sys.pycache_prefix`), its path is
absolute, it lies outside the tree, and it is empty or absent, so that no compiled file was read from it
(`check.prefix_fault`). A start that differs in any of these ends on
`FAIL   (C)  the gate was not started as `python3 -I -B`: <what differs>; code a parcel planted may have run`,
one line for each, and `GATE F1: NOT PASSED`, exit 1 (test class `test_round4.Start`: each member alone; the
starts `-B`, `-E -s -B`, `-P -B` with `PYTHONPATH` set, `-I`, `-I -B -O`, `-I -B -OO`, `-I -B -i`, `-I -B -X dev` and
`-I -B -W error`; `gates/run`'s start, with an empty directory and with an absent one; and each kind of bytecode
directory that is not taken: one that holds a file, one that cannot be read, a file, a link, a link that leads
nowhere, one in the tree, by its own path or through a link above it, a relative path, and one the option did not
give). Options that change none of these are not refused: `-v`, `-q`, `-d`, `-u`, `-x`, `-S` and `-R` beside `-I
-B` go on (tried by hand on 2026-12-21, no test). An option the gate does not know and `--help` end as the
paragraph above says, before the start is checked. The check is made after Python's start-up and the gate's own
loading have run, so code a parcel planted where another start finds it has run by then and could have changed what
the check reads: a start other than the README's is not protected, and the refusal only names it. Of the flags only
`safe_path` may be missing from the running Python and is then passed over (it is Python 3.11's; the image's Python
is 3.12.3); any other flag missing is a fault like the rest. Imported, as the tests import it, the gate does not
check its start. A different interpreter given as `python3`, and the loader's variables of the gate's own process
(`LD_PRELOAD`, `LD_LIBRARY_PATH`), are not checked by the gate.

Options:
- `--profile PATH` (default `profiles/ihp-sg13g2.json`), `--generator PATH` (default
  `cells/ring/generate.py`), `--sky130-profile PATH` (default `profiles/sky130A.json`; for a report only), `--work
  DIR` (default `build/gate-F1`).
- `--line-ghz F`: the reach line for this gate only (below).
- `--only PART,...`: any of `generator`, `reach`, `cover`, `controls`, `jitter`, `spacing`, `reports`; a part run,
  no verdict.
- `--all`: the gate stops at its first failed check unless this is given; the verdict is the same either way.
- `--more-reports`: also the reports that take long and judge nothing (the other supply option's sweep and reach,
  `core_regulated` at the top of its range, the same generator on sky130A). In the registry's command.
- `--jobs N`: simulator processes at once (default 1; 4 in the registry's command).
- `--keep-waves`: keep each simulator run's directory under `build/sim` (they are removed once read, because a
  run sent to another machine brings back every file it wrote: a whole run of the draft brought back gigabytes).

**The reach line is a parameter, for this gate only** (PLAN section 6, "The gates"). `--line-ghz` defaults to
`pass_lines.F1.schematic_line_ghz` in `spec/targets.json`. At any other line every line the gate prints begins
`GIVEN LINE <f> GHZ, NOT F1'S: `, and the verdict line is `... GATE F1: PASSED AGAINST <f> GHZ GIVEN ON THE COMMAND
LINE, NOT F1'S LINE OF ...` (or `NOT PASSED AGAINST ...`), which is neither of the registry's two verdicts, so such
a run can never be read as F1's pass. A `--line-ghz` less than 1e-9 GHz from the row's line is taken as the
row's line (WF1c's L44). F1 has no lower-rate run: its one rate-keyed line,
`ring_adjacent_edge_random_ps_rms_line`, holds only 5 Gb/s, and the gate refuses a table holding another rate
(the brief's point 1 of "What changed": a run against a lower line would say LOWER on every line; for F1 there is
no lower line to run against).

## What the parcel must provide

1. `cells/ring/generate.py`, run by the gate as
   `python3 -I -B cells/ring/generate.py --profile PROFILE --supplies SUPPLIES.json --out DIR`
   from the root of the tree, in a process of its own, with a bare environment: no `PDK_ROOT`, `PATH` holding
   only the directory of the Python that runs it, `HOME` set to `DIR`. It may read the profile (through
   `spec/profile.py`) and the supplies file; it may not simulate. Its exit code must be 0, within
   `generator.timeout_s` (120 s). Nothing it prints is
   read. This is the only Python process the gate starts; it carries `-I -B` (test `Children`).
   Under `-I` neither the root of the tree nor the generator's own directory is on Python's search path: a
   generator that imports `spec.profile`, or a module beside itself, first puts the directory it needs on
   `sys.path` itself, from its own `__file__` (as `stubs/pass_ring.py` puts its own and `stubs/ringstub.py` the
   tree's root). `PROFILE` is a copy under another
   name: which kit it is for is its `kit` entry, not its file name.
   What `profiles/ihp-sg13g2.json` gives it: the gate delay (`gate_delay_ps`, 96.68 ps at the slow corner) and
   the chain delay (`chain_delay_ps`, 111.63 ps), `core_v`, the corners, and the core transistors' models
   (`devices.inverter_nmos` and `inverter_pmos`). It holds no transistor length or width, no current and no I/O
   supply: whatever else the generator needs of the kit is its own figure, written with its source under
   `cells/ring/`.
2. The supplies file, written by the gate, names the options and the ring's supply at each corner:
   `{"kit": ..., "options": {"core_regulated": {"slow_v": 0.9, "fast_v": 1.0}, "io_regulated": {"slow_v": 1.2,
   "fast_v": 1.2}}, "about": ...}`. (For the sky130A report it holds one option, `kit_corners`.)
3. In `DIR`, for every option named, `ring_stage.<option>.spice`: the stage, as subcircuits only (below).
4. In `DIR`, `prediction.json`, exactly
   `{"claimed_option": NAME, "options": {NAME: {"stage_delay_ps": t, "frequency_ghz": f, "from": "..."}, ...}}`
   with a prediction for every option and no other key; `f` must be `1000 / (8 t)` within
   `generator.prediction_tolerance` (1 percent) of `authority.json` (a four-stage ring has eight stage delays a
   period); `from` says what it rests on, which is to be the profile's gate delay (`gate_delay_ps` or
   `chain_delay_ps`; the gate prints it and checks only that it is there). The gate compares the prediction with
   nothing it measures and with no delay of the profile: it prints it beside the measured figure.
   The claimed option is the parcel's choice, and the one F1 is held to; the other is reported. A key given
   twice, a missing key or an extra one is refused by name.
5. The stage: a subcircuit `ring_stage` with ports `inp inn outp outn vdd vss vctl`, in that order, used for all
   four stages; or four subcircuits `ring_stage_0` to `ring_stage_3` with the same ports, one per stage in ring
   order. The two forms cost the same when the four are one circuit, and more when they are not. They are one
   circuit when they hold the same lines in the same order, continuations joined, comments and letter case aside and
   the subcircuit's own name left out (`bench.stage_circuit`): compared as text, so a size written another way
   (`500n` for `0.5u`), a device under another name and a subcircuit of the stage's own called by a name of its own
   each make another circuit. Four that are one circuit are judged as one `ring_stage` is, with the same figures (test
   `Ring.test_the_two_forms_of_one_circuit_are_judged_alike`). Four that are not are judged harder in check 4: each
   phase has its own spread, so the figure reads higher for the same ring and its bounds are wider ("The test",
   below); and check 8 analyses each stage's noise.
   Non-inverting by its names: `outp - outn` has the sign of `inp - inn`. The gate wires the ring: stage
   i takes `(p_{i-1}, n_{i-1})` and drives `(p_i, n_i)`; stage 0 takes `(n_3, p_3)`, the one crossing.
   `vctl` is the one control, a voltage from 0 V to the ring's supply, either direction of tuning.
6. Its sizes must come from the profile's delays: with every `gate_delay_ps` and `chain_delay_ps` times 1.5 the
   generator must write other device sizes, for every option (check 5c, which compares values, to six figures).
   What it writes then goes through the same screen as the first netlist. Another number of devices of the same
   sizes also satisfies 5c: it sees that the sizes written differ, not how.
7. The phases are the gate's to name: phase k (k = 0 to 3) is the rising zero crossing of `v(p_k) - v(n_k)`,
   phase k+4 its falling one. They must lie k/8 of a period apart. The 4-to-1 stage's four clocks at D=1 are phases
   0, 2, 4 and 6 (check 8).

**What the ring is held to**, with today's values (`spec/targets.json` `pass_lines.F1`, which the gate reads; the
checks are described below). All of it is on the claimed option, loaded with four stage inputs on each of the
eight phase nodes:

| Check | The ring must | Where |
|---|---|---|
| 1 reach | run at 1.919 GHz or more at some sweep point of its control | slow corner (`ss`, 125 C) |
| 3 cover | tune from 1.25 GHz or below to 1.62 GHz or above, over one unbroken run of sweep points, the frequency only rising or only falling with the control | slow corner, and fast corner (`ff`, -40 C) |
| 4 spacing | hold its eight phases within 0.0075 of a period, three sigma, peak to peak, at the figure's upper bound (6.0, 5.0 and 4.63 ps) | slow corner with mismatch, at 1.25, 1.5 and 1.62 GHz |
| 8 jitter | show at most 0.2845 ps rms between neighbouring clock edges, half the line of 0.569 ps, at the figure's upper bound | slow corner, at 1.25 GHz (5 Gb/s) |
| 6a, 6b, 8n, 8a to 8c | nothing of its own: the gate's controls, measured on this ring (8n on a stage of the gate's own); one that fails is a FAIL | slow corner |

The ring's supply there is the option's: 1.2 V at both corners for `io_regulated`, 0.9 V at the slow corner and
1.0 V at the fast for `core_regulated`. A point of the control counts only if the ring oscillates steadily there,
every differential phase swinging at least 0.4 of the supply (the sweep's row below). Reported and never judged:
the option not claimed, the lines for the other rates (0.959 and 2.487 GHz), the half load, the control's gain,
the supply sensitivity, the phase-noise floor and everything on sky130A; a generator that stops on sky130A's
profile costs only that report.

What a stage netlist may hold (`bench.screen`, allow-list in `authority.json` under `netlist`): comment lines
(`*` at the start), `.subckt` and `.ends`, `+` continuations, and X lines inside a subcircuit that call one of
`sg13_lv_nmos sg13_lv_pmos sg13_hv_nmos sg13_hv_pmos rppd rsil rhigh` or a subcircuit of the same file, with
parameters `w l ng m b` as plain numbers (an SI suffix allowed, no expression, none twice). The kit's `w` and `l`
are in metres, so 8 um is `w=8u` (on sky130A they are in micrometres: `w=8`). `mm_ok` is the
gate's: a netlist that sets it is refused, and the gate writes `mm_ok=1` on every device line, so that in a
mismatch section every device varies. Everything else is refused by name: `.control`, `.include`, `.lib`,
`.option`, `.param`, `.global`, `.meas`, `.print`, `.save`, `.ic`, `.nodeset`, `.end`, `.model`, `.func`,
`.temp`, any analysis card, and any element that is not an X line (V, I, R, C, L, B, E, F, G, H, M, A ...): no
sources, no ideal or behavioural elements. A subcircuit or a kit device called with the wrong number of nodes (a
transistor has 4, `d g s b`; a resistor 3; `netlist.device_nodes`, from the kit's own `.subckt` lines, which
`Nodes.test_the_counts_are_the_kits_own` reads), sizes given to a subcircuit of the netlist's own, a subcircuit
that calls itself, a call to anything else, a carriage return or an in-line comment are refused. Every refusal of the
screen is met by a case of `tests/test_mends.py` (`ScreenRows`, held against the code's own list).
No size is checked: a length below the kit's shortest, `w=0`, a width written in metres (`w=8` for `8u`) and a device
with no sizes at all are taken, and most of them end as a ring that does not oscillate.

The reader refuses whatever ngspice might read differently from it, rather than trying to read it the same way
(the lead's request of 2026-12-09; tests in `tests/test_gate_f1.py`, class `Screen`, each case a subtest):
- any character outside letters, digits, blanks and `_ . = + - *`, on any line including comments: so no `$`
  or `;` (ngspice's end-of-line comments), no `//`, `#`, backslash, quotes, braces, parentheses, commas or
  anything outside ASCII;
- any line that starts with a blank or a tab (so no dot-card, comment or continuation away from column 1);
- a `+` continuation that does not follow a netlist line directly (ngspice skips a comment or blank line between
  and joins it; the gate refuses);
- `.ends` followed by anything but the name of the subcircuit it closes.
Card names, devices and parameters are compared without case, as ngspice does. A card split by a continuation
(`.inc` then `+lude`) is read as `.inc lude`, by the gate and by ngspice alike, and refused. The deck never holds
the parcel's raw text: the gate writes back its own joined lines, drops every parcel comment, and `sim/spice.py`
puts the gate's title line first.

For the sky130A report, whose netlist goes through the same screen, the devices are `sky130_fd_pr__` `nfet_01v8`,
`nfet_01v8_lvt`, `pfet_01v8`, `pfet_01v8_lvt`, `pfet_01v8_hvt` (the one `profiles/sky130A.json` names),
`res_high_po_0p35` and `res_xhigh_po_0p35`, with `w l nf m mult`.

The geometry overrides of the kit's devices (`as ad ps pd`, `rfmode`, `pre_layout`, `trise`, `z1`, `z2`) are not on
the list: they would let a netlist shrink its own junctions.

## What the gate reads, and the lines it holds

`spec/targets.json` is read once, before anything of the parcel's runs, and `pass_lines.F1` is read whole
(`check.line_faults`, after gate A's pattern): every key the gate knows is named in `check.LINE_KEYS` with the
shape it must have, and a key absent, of the wrong shape, not finite, without its reason under `rests_on`, or not
in that list ends the gate on a FAIL line of its own naming the key (`FAIL   (lines)  spec/targets.json
pass_lines.F1.<key>: ...`), before the generator runs. The keys: `covers_band_at_fast_corner_ghz`,
`interpolators_per_phase`, `phase_spacing_note`, `phase_spacing_ps_pp_at_ghz`, `phase_spacing_turn_pp`,
`reported_lines_ghz`, `rests_on`, `ring_adjacent_edge_note`, `ring_adjacent_edge_random_ps_rms_line` (only the
key `"5"`), `ring_adjacent_edge_report`, `schematic_line_ghz`. Besides them: `stand_ins.interpolator_load.range`,
and the one rate whose `line_rate_gbps` is 5 (its `divider` and `ui_ps`; the ring runs at 5 / (4 x divider) GHz
there). Tests: class `Lines` (each key absent, each of the wrong shape, an unknown key, a line without a reason:
one subtest each).

**The gate's own lines** are in `authority.json`. Every number of it that decides a verdict is named in
`check.AUTHORITY_NUMBERS` and must be there, a finite number of the right kind in its range, with an `about`,
`standing` or `what` beside it; the supply options and the netlist's allow-lists are guarded by kinds of their
own (`check.supply_faults`: `order` a list of distinct option names, one of them `core_regulated` (every run with
the `reports` part reads that option's `also_reported_at_slow_v`, to run it with `--more-reports` or to say that it
was not run), each option there with a `standing`, and either a profile supply by name or `slow_v` at most `fast_v`
and `also_reported_at_slow_v`, each above 0 and at most 3.6 V, `check.SUPPLY_MAX_V`; `check.netlist_faults`: each
list not empty, of distinct plain names, the parameter lists without `as ad ps pd nrd nrs mm_ok rfmode pre_layout
trise z1 z2`, in any case, and beside each device list a whole number of nodes, 2 or more, for each device on it
and for no other). Both voltages of `core_regulated` are assumed: no regulator has been designed (`authority.json`,
its `source`). `kit`, the kit the claims are on, must be there and be a text; a profile of another kit is FAIL 5a.
A key the gate does not know is taken without a word, unlike one in `spec/targets.json`. A profile supply named by
`from_profile_supply` stands alone: `slow_v` or `fast_v` beside it is refused. That supply is the profile's own
figure, read before the generator, and is not held to `SUPPLY_MAX_V` (WF1c's L38). It is `core_v`,
1.2 V, which `io_regulated` is applied at; no check reads an I/O supply, and the profile gives none. The profile's
schema requires `core_v`: a profile without it does not load (FAIL 5a). A value absent, of
the wrong kind or out of its range ends the gate on a FAIL line naming it (test classes `Authority` and `Guards`,
one subtest each). The far side of each value is in the table under "The far side of each value", below.
These are all of the gate's own lines (nothing else in the code decides a verdict but the structure of the
checks themselves; `Guards.test_the_readme_lists_every_one` holds this list against the code's):
`kit`; `control.sweep_points`; `oscillation.run_ns`, `oscillation.settle_fraction`, `oscillation.min_cycles`,
`oscillation.max_period_spread`, `oscillation.max_swing_growth`, `oscillation.time_step_ps`,
`oscillation.max_step_factor`, `oscillation.spice_timeout_s`; `spacing.first_seed`, `spacing.seeds_first_look`,
`spacing.seeds_second_look`, `spacing.run_ns`, `spacing.settle_fraction`, `spacing.time_step_ps`,
`spacing.max_step_factor`, `spacing.tune_tolerance`, `spacing.tune_corrections`, `spacing.confidence`,
`spacing.mismatch_acting_min_sd_turn`; `jitter.periods`, `jitter.quiet_periods`, `jitter.settle_ns`,
`jitter.time_step_ps`, `jitter.max_step_factor`, `jitter.noise_step_ps` (at most 10 ps,
`check.NOISE_STEP_MAX_PS`: the sources' density falls as sinc^4(f x step), so a longer step lowers the figure),
`jitter.seed`, `jitter.confidence`, `jitter.floor_share_max`, `jitter.pass_share`, `jitter.fail_multiple`,
`jitter.stage_noise.f_lo_hz`, `jitter.stage_noise.f_hi_hz`, `jitter.stage_noise.points_per_decade`,
`jitter.stage_noise.white_from_f_ring`, `jitter.stage_noise.white_to_f_ring`, `jitter.control.move_in_lines`,
`jitter.control.model_factor`, `jitter.control.scale`, `jitter.control.scale_tolerance`;
`jitter.noise_control.r_ohm`, `jitter.noise_control.factor`; `controls.doubling.tolerance`;
`controls.process_swap.min_rise`; `generator.profile_scale`, `generator.timeout_s`, `generator.leftover_s`,
`generator.prediction_tolerance`; `proposed_pass_lines.min_swing_of_supply.value`; `supply_options.order`,
`supply_options.core_regulated.slow_v`, `supply_options.core_regulated.fast_v`,
`supply_options.core_regulated.also_reported_at_slow_v` (a report); `netlist.devices`, `netlist.params`,
`netlist.device_nodes`, `netlist.sky130A_devices`, `netlist.sky130A_params`, `netlist.sky130A_device_nodes`;
`supply_sensitivity.step_v` and `phase_noise.offset_hz`
(these two for reports). Three pairs must be in order,
the first below the second (`check.AUTHORITY_ORDERED`): `stage_noise.f_lo_hz` and `f_hi_hz`, `white_from_f_ring`
and `white_to_f_ring`, `pass_share` and `fail_multiple`. Every guard on these values and on the lines above is
tried on each side, a value just inside it and values outside it (zero and a negative wherever a value must be
above 0, the far side where there is one, a pair exchanged and equal): test class `Guards`, one subtest each, and
a break for each side of each guard (`tests/breaks.py`, made from `check.py`'s own lines for the authority's).
Lines chosen after results were seen say so in `authority.json` with the figures seen:
`control.sweep_points` (13, cut from the draft's 25 for time), `spacing.seeds_first_look`,
`seeds_second_look`, `confidence`, `run_ns` (`spacing.seeds_note`), `jitter.periods` (`jitter.count_note`).

**The far side of each value** (GF1R4, section F; WF1c's F8). A value that alone could switch a control or a check off
when made large or small is bounded on that side, but for those whose row says "nothing holds":
`spacing.mismatch_acting_min_sd_turn` and `jitter.settle_ns`, which need only be above 0, and the two bands of
`jitter.stage_noise`. Where a side has no bound the last column says what a value past today's does. Two values
together are not held: 8b with `jitter.control.scale` 2 and
`jitter.control.scale_tolerance` 0.3, each at its bound, passes a source that moves the figure no further at twice the
density (a ratio of 1 where sqrt(2) is wanted, 29 percent below it). Every bound below is written in
`check.AUTHORITY_NUMBERS` (the noise step's upper one in `check.NOISE_STEP_MAX_PS`, the supplies' in
`check.SUPPLY_MAX_V`), and one step past any of them is `FAIL   (lines)  cells/ring/gate/authority.json <value>:
...` and `GATE F1: NOT PASSED` before the generator runs (tests `Guards.test_authority_values_on_each_side`, a case
on each side of each bound, a break for each side, and `Guards.test_supply_options_on_each_side`, where `slow_v` is
held below by 0 and above by `fast_v`, and 3.6 V is tried on `fast_v` and `also_reported_at_slow_v`). A bound that
begins with "integer" holds the kind too: 13.0 is refused where 13 is taken; any other takes any finite number.
"None" is a side nothing holds.

| Value | Lower bound | Upper bound | Past a side nothing holds |
|---|---|---|---|
| `control.sweep_points` | integer, 3 | none | more points: time, and a top between two of today's points is found, so reach can pass that fails today |
| `oscillation.run_ns` | above 0 | none | longer: time, and a point too slow for `min_cycles` whole cycles today can count as oscillating |
| `oscillation.settle_fraction`, `spacing.settle_fraction` | above 0 | below 1 | - |
| `oscillation.min_cycles` | integer, 2 | none | more: fewer points oscillate, the fail side |
| `oscillation.max_period_spread` | above 0 | 0.2 | - |
| `oscillation.max_swing_growth` | above 0 | 0.5 | - |
| `oscillation.time_step_ps`, `spacing.time_step_ps`, `jitter.time_step_ps` | above 0 | 2 | - |
| `oscillation.max_step_factor`, `spacing.max_step_factor`, `jitter.max_step_factor` | 1 | 10 | - |
| `oscillation.spice_timeout_s` | above 0 | none | longer: time, and a run cut off today can finish |
| `spacing.first_seed`, `jitter.seed` | integer, 1 | none | a seed's size decides nothing; which draw is used is the gate-writer's choice |
| `spacing.seeds_first_look`, `spacing.seeds_second_look` | integer, 3 | none | more seeds: a narrower interval, honestly; time |
| `spacing.run_ns` | above 0 | none | longer: time, and each position is a mean over more cycles (8 and 12 ns: at most 4e-7 turn apart, `spacing.seeds_note`) |
| `spacing.tune_tolerance` | above 0 | 0.1 | - |
| `spacing.tune_corrections` | integer, 0 | none | more: time, and a ring whose control is steep can be set that today cannot |
| `spacing.confidence`, `jitter.confidence` | 0.9 | below 1 | - |
| `spacing.mismatch_acting_min_sd_turn` | above 0 | none | nothing holds its small side above 0: near 0 the mismatch guard passes on any spread above it; large, the guard fails |
| `jitter.periods` | integer, 10 | none | more: time, and narrower bounds, honestly: a figure not decided today can be decided |
| `jitter.quiet_periods` | integer, 3 | none | more: time, and 8c's floor and the hand model's inputs are read over more periods |
| `jitter.settle_ns` | above 0 | none | nothing holds its small side above 0: too short a settle measures the ring before it settles |
| `jitter.noise_step_ps` | above 0 | 10 (`NOISE_STEP_MAX_PS`) | - |
| `jitter.floor_share_max` | above 0 | 0.25 | - |
| `jitter.pass_share` | above 0 | 0.5 (the ruling's half) | - |
| `jitter.fail_multiple` | 1, and above `pass_share` | none | larger: more NOT DECIDED, which is a FAIL |
| `jitter.stage_noise.f_lo_hz`, `f_hi_hz` | above 0, in order | none | nothing holds the band of the stage's .noise analysis |
| `jitter.stage_noise.points_per_decade` | integer, 1 | none | more: time, and the density is averaged over more points |
| `jitter.stage_noise.white_from_f_ring`, `white_to_f_ring` | above 0, in order | none | nothing holds the band the stage's density is averaged over; it sets check 8's sources |
| `jitter.control.move_in_lines` | 0.5 | none | larger: a louder control source, easier to tell apart |
| `jitter.control.model_factor` | above 1 | 4 | - |
| `jitter.control.scale` | 2 | none | larger: the two figures further apart, easier to tell apart |
| `jitter.control.scale_tolerance` | above 0 | 0.3 | - |
| `jitter.noise_control.r_ohm` | above 0 | none | sets only the density 8n expects; nothing switches off |
| `jitter.noise_control.factor` | above 1 | 1.5 | - |
| `controls.doubling.tolerance` | above 0 | 0.5 | - |
| `controls.process_swap.min_rise` | 0.01 | none | larger: the fail side |
| `generator.profile_scale` | above 1 | none | near 1 the sizes may not change, the fail side |
| `generator.timeout_s`, `generator.leftover_s` | above 0 | none | longer: time, and a generator, or a look, that runs past it today can end well; shorter: the fail side |
| `generator.prediction_tolerance` | above 0 | 0.1 | - |
| `proposed_pass_lines.min_swing_of_supply.value` | 0.2 | below 1 | - |
| `supply_options.<option>.slow_v`, `fast_v`, `also_reported_at_slow_v` | above 0, `slow_v` at most `fast_v` | 3.6 V (`SUPPLY_MAX_V`) | - |
| `supply_sensitivity.step_v`, `phase_noise.offset_hz` | above 0 | none | reports only |

The bounds are the gate-writer's, set for the values in `authority.json` today and for what one step past would let
through; they were not chosen from results. Each leaves today's value inside it, most with room; at their bound stand
`jitter.pass_share` (0.5), `spacing.confidence` (0.9), `jitter.noise_step_ps` (10), `spacing.first_seed` and
`jitter.seed` (1).
`NOISE_STEP_MAX_PS` stays in `check.py` because it is the step the jitter figure was measured at in GF1R2 and the
README's figures rest on it; a change to it is a change to the gate, which a verifier reads in the diff.
`SUPPLY_MAX_V` stays in `check.py` because it is the kit's I/O supply plus ten percent (its comment there), a fact
of the kit and not a line of the gate.
The lower and upper bounds of `AUTHORITY_NUMBERS` stay in `check.py` because a bound written beside the value it
bounds in `authority.json` would be changed by the same edit that changes the value: in `check.py` the bound is a
second line, in the gate's code, that the edit must also change.

**One test of finiteness.** Every figure the gate judges goes through `check.finite`, which prints a FAIL naming
the figure when it is not a finite number (NaN compares false with everything, and `max(0.0, nan)` is 0.0), and
every decision function returns a fail for a figure that is not finite. The waveform reader refuses a table with
an entry that is not a finite number. Test class `Finite`, and a NaN case in each decision's test: `reach_ok`
(`Decisions.test_reach`), `cover_ok` (`Decisions.test_cover`: NaN lowest, NaN highest, both, an infinite
highest), `spacing_verdict` (`Decisions.test_spacing_verdict`), `mismatch_acting` (`Decisions.test_mismatch_guard`),
`doubling_ok` (`Decisions.test_doubling`), `swap_ok` (`Decisions.test_swap`), `noise_control_ok`
(`test_noise_control`), `jitter_verdict` (`test_jitter_verdict`), `floor_ok` (`test_floor`), `control_ok`
(`test_control`), `scale_ok` (`test_scaling`). `jitter_verdict` also refuses (FAIL `REFUSED`, by name) a figure,
a bound or the line not above 0, a `pass_share` not above 0 and a `pass_share` not below `fail_multiple`;
`floor_ok` fails a negative floor (the same tests, and `test_round4.JitterRefusal`, which has each of the four
alone at 0 and below, and the pass share at 0 and below).

**An error the gate does not expect** ends on the gate's own line, `FAIL   the gate itself stopped on an error:
<type>: <text cut and escaped>`, then `GATE F1: NOT PASSED`, exit 4 (`check.UNEXPECTED_EXIT`, so that it is told
apart from a guard's exit 2); nothing reaches standard error (test `UnexpectedError`: a work directory that is a
file).

## What the gate runs as code (GF1R3, section A)

A parcel's process can write anywhere in the tree it is given. So nothing in the tree is found by name:
- The gate changes `sys.path` nowhere; under `python3 -I` it holds only Python's own directories (the standard
  library and the image's site directories), none in the tree. The gate's own files and the tree's files it uses
  are loaded by their paths, compiled from their source by the gate (`check.load_file`, never a compiled file
  from `__pycache__`), in this order (`check.LOAD_FROM`): `spec/__init__.py`, `spec/profile.py`,
  `sim/__init__.py`, `sim/kits.py`, `sim/spice.py`, `cells/ring/gate/bench.py`. A package so loaded is given no
  search path, so nothing under it is found by name either. A file that does not load ends the gate on a FAIL
  line naming it and `GATE F1: NOT PASSED`, exit 1.
- Every module of Python's own the gate comes to use is imported before the first generator starts, in every
  mode: the list at the head of `check.py`: the gate's own imports and its files', `encodings.unicode_escape`
  (which `escaped()` imports on the first line it must escape: WF1b saw it imported after the generator), and
  those `subprocess` and `--jobs` use. Run P of GF1R3, an import hook in the image on the gate before that round,
  saw no other in six modes (the default, `--all --more-reports --jobs 2 --line-ghz 1.5`, `--only generator`,
  `--only reach`, which simulates, an absent profile, `--jobs 0`); the test below holds five on every run.
- Directly before the first generator, and again before the last line, `check.self_check` lists every module
  the process holds that has a file and was loaded neither from Python's own directories (as given and as real
  path, `check.PYTHON_DIRS`) nor from the gate's list of files (`check.OWN_FILES`); each is a FAIL by name, and
  the verdict is `GATE F1: NOT PASSED`.

Tests (`tests/test_isolation.py`): `test_the_gate_puts_nothing_on_sys_path`;
`test_a_compiled_file_beside_a_gate_file_is_not_read` (a valid `.pyc` with the source's time and size beside each
of the six files, in a copy of the tree); `test_modules_planted_by_the_generator_are_not_run` (a stand-in generator
writes a module of every name the gate imported after its first generator before that round,
`encodings.unicode_escape` among them, and ten other standard names, a `sitecustomize.py` and a `.pth`, at the
tree's top and in the gate's directory; the gate's last line and exit code stay its own and no planted line is
printed); `test_nothing_is_imported_after_the_first_generator` (an import hook, five modes, one of them a line the
gate must escape); `test_a_foreign_module_is_a_fail_by_name` (one held before the first generator, one imported
after it); `test_foreign_modules` (the function on its own). Breaks in `tests/breaks.py` undo each part.

What the check cannot see: a module without a file (built in, frozen, or made in memory by code already
running); code that changes a module of Python's own after it is loaded; a file of Python's own directories or of
the gate's list rewritten in place (the image's directories are not the parcel's to write; the gate's own files are
the verifier's to read in the diff, and `(a)` hashes `authority.json`); a C extension's own loads; and anything
done by a process other than the gate's.
A module taken out of `sys.modules` between the two looks is not seen by the second (WF1c's L5).
Each look is made after the code it would catch has run: it names a module, it does not undo what the module did
when it was loaded (L6).
The gate starts its generator by its full path (`sys.executable`). `sim/spice.py` finds `ngspice` on the PATH once,
when the gate loads it, before the first generator, and starts it by its absolute path; `env/run` gives the
container a PATH pinned in `env/kits.json`, no entry of which its user can write or make. The gate narrows its PATH
by itself as well, before the first generator, to
directories that exist, given by an absolute path, that its user cannot write, that are no link and lie below no
link, and that lie below no directory its user can write (`check.trusted_path`, `check.fixed_above`; GF1R4, WF1c's
F11: a read-only directory in a writable parent can be renamed away and replaced): in the image `/sbin` and `/bin`
are links to `/usr/sbin` and `/usr/bin` and are dropped (both stay by their real names); `/foss/tools/bin`, where
`ngspice` is, is kept (run A of GF1R4). Tests `Path.test_path_holds_only_directories_the_parcel_cannot_write`
and `test_round4.PathMore` (a link, a read-only directory one, two and three levels below a writable one, a relative
directory). What is asked is whether the gate's user can write a directory now: one that user owns and has closed to
writing (mode 555) is kept, though the user could open it again.
The gate narrows only PATH; what else in the environment names something the simulator or its loader would read
(`LD_PRELOAD`, `LD_LIBRARY_PATH`, `LD_AUDIT` and others by name, the `SPICE_` and `NGSPICE_` variables) is refused
by `sim/spice.py`, not by the gate (WF1c's L29).
Run as root, every directory is writable to the access check: the gate keeps no PATH entry and `sim/spice.py`
refuses every simulator run, so the run fails (read from the code, not run; the image runs as uid 1000; WF1c's
L28). A directory made writable to the parcel's user later, or a program in a kept directory rewritten, is the
image's matter, not the gate's.

## The parcel may not speak in the gate's voice (the lead's rule of 2026-12-09 22:15)

What the gate does:
- The parcel's netlist goes into the deck only after the screen above, and only as subcircuit definitions.
  The gate writes everything else in the deck: the models and the corner (through `sim/spice.py`), the ring's
  wiring, the loads, the supply and control sources, the noise sources of check 8, the start-up `.ic`, the
  `.control` block that runs the analysis and writes the result with `wrdata` to a file named by the gate.
- The gate takes every figure from that file, never from the simulator's log, so a `.meas` or a print of the
  parcel's could not reach it even if one got past the screen. The reader (`bench.read_table`) refuses a header
  that is not exactly the scale and the vectors asked for (a vector named twice included), a row of the wrong
  length, an entry that is not finite, and a scale that does not rise.
- The generator is run as its own process, with its output thrown away; only `prediction.json` and the named
  stage files are read, and `prediction.json` is parsed refusing a repeated key, an extra or missing key, a
  non-number or a frequency that is not one eighth of the stated stage delay.
- The stub `stubs/fail_speaks.py` is the passing ring with a `.meas tran frequency_ghz param=2.5` and a
  `.print tran frequency_ghz` added to its stage. The gate refuses both netlists (5b), the `.meas` by name, and
  simulates nothing. `tests/test_gate_f1.py` runs it without the image and holds that every FAIL line is 5b.

The lead's rule (a)(b)(c) of 2026-12-10 (`tests/test_rule_abc.py` holds one test for each):
- (a) Read first. `spec/targets.json`, `authority.json`, the profile and the sky130A profile are read, and the
  simulator's modules imported, before the generator's first process. The generator is given a fresh copy of the
  profile, written from the bytes the gate read, each time it runs; check 5c scales those bytes, not the file.
  The files read again later are hashed before the first generator and again before the last line of a run that
  reaches its verdict (an interrupt, an unexpected error and a FAIL (B) from a look outside the verdict end the run
  without it), and a change is a FAIL: `spec/targets.json`, `authority.json`, and the kit's files the simulator
  reads (`check.kit_files`, GF1R4 section D): its start-up file, its cell library, each model file the kit's
  sections name, and every file those name in turn on a `.lib`, `.include` or `.inc` line, followed to the end
  (`check.included`: 25 files for SG13G2, 321 for sky130A in the image, run A of GF1R4; test `test_round4.KitFiles`
  and `KitClosure`). A change put back between the two looks is not seen. A file the kit reaches otherwise than by
  such a line (an OSDI module the start-up file loads, a file a parameter names) is not followed, nor is a line
  whose path is built from a parameter or holds a space. Passed over in silence besides: a name that leads to no
  file, a card written `.incl`, a path on a continuation line, and a quoted path with no blank before its quote.
  Without `PDK_ROOT` the kit's files are not hashed, which is a note and not a FAIL. The simulator's own start-up
  file and code models, under `/foss/tools`, are not hashed. sky130A's start-up file is `/headless/.spiceinit`, in
  the home a parcel's process can write (mode 666 in the image, WF1c's F5): `sim/spice.py` reads each kit's
  start-up file once, when the gate loads it before the first generator, holds its hash to the one `env/kits.json`
  pins (`init_sha256`; any other file, and that kit's runs are refused), and every run writes that copy beside its
  deck, so a later change to the file in the home does not reach the simulator; the gate still hashes the file in
  the home, and a change is a FAIL.
- (b) One place prints: `check.out()`, which writes every unprintable character as an escape. Every line goes
  through it, argparse's messages and any error that would stop the gate included; the parcel's text in a
  message is cut to a bounded length. The generator's own output is discarded.
- (c) On Linux, before the first generator, `prctl(PR_SET_DUMPABLE, 0)` must return 0 or the gate stops; outside
  Linux the gate prints that nothing is closed.
- The generator runs in a session of its own. On Linux the gate is also the subreaper of everything it starts
  (`prctl(PR_SET_CHILD_SUBREAPER)`, with rule (c)), so whatever the generator starts stays the gate's descendant,
  however deep its chain and whatever sessions it makes; the gate looks for all of them (next). Elsewhere the gate
  kills what is left in the generator's session, and no more.

**What the generator leaves** (GF1R4, section A, WF1c's F1 and F2; made again by GF1R5 after WF1d and WF1e). The
gate stops everything that descends from it and looks again (`check.look_for_leftovers`):
- in `run_generator`'s `finally`, after each generator (the first, 5c's and sky130A's), whether it ended well, failed
  or ran past its time;
- in `main` directly before the first simulation (before `sim = Sim(`);
- with `--more-reports`, in `main` after the last simulation that is judged, before the generator is run on sky130A;
- in `main` after the last simulation (before its last `return verdict()`);
- in `verdict()` before the counts and the last line, which is the look after the last simulation on every path that
  ends early.

No process of the gate's own runs at any of these places: the generator has been waited for, and `sim/spice.py` waits
for each simulator before it returns, so what a look finds is the generator's (the look does not tell them apart:
called while a simulator ran, as after an interrupt or an error of the gate's own, it kills that too). What a look
directly after a generator finds is stopped and counted, in the generator's own session or out of it, the generator
itself not among them; it costs the run nothing but the note below, and such a generator can pass. A process found
at any other look is a FAIL by name though the gate stopped it, `FAIL   (B)  <where>, N process(es) descending from
the gate were running where none may be; ...`: it was missed by the look before or started since, and could have
acted on what the gate read meanwhile.

The look (`check.stop_descendants`) goes round until the kernel says that the gate has no child at all (`waitpid`'s
ECHILD, `check.reap_children`). A reading of `/proc` cannot say that: a process born while it is read can be missing
from it. The kernel's answer can, since the gate is the subreaper: whatever descends from it always hangs from a child
of the gate that has not been reaped, an orphan being handed to the gate (or to a subreaper below it) before its
parent's end can be reaped, and the kernel holds back the end of a process while a thread of it runs. Each round reads
the whole of `/proc` anew (`check.proc_table`: each process's parent, whether it runs, its process group), takes every
process whose line of parents leads to the gate (`check.descendants`: a tree, any depth), and sends SIGKILL to every
process group that holds only such processes and to each of them that runs; then it reaps what has ended. A process
whose main thread has ended while another goes on (shown as `Z`, with more than one thread) runs, and so does a
stopped one. The groups end at one stroke a chain in which each process starts the next and ends at once: its
numbers change faster than they can be read, its group does not. In GF1R5's runs of 2026-12-21 such a chain was
also stopped within the bound when no group was killed, and when each of its processes took a new session; nothing
promises that, and past the bound it is the FAIL below.

The gate does not count rounds: it goes on until the kernel's answer or until `generator.leftover_s` (30 s, by the
clock that cannot be set back) has passed. Past that, the run is a FAIL by name, `FAIL   (B)  <where>, N process(es)
descending from the gate were still alive after 30 s of killing (pids ...)`. After a FAIL (B) nothing more is
judged and the last line is `GATE F1: NOT PASSED`, exit 1 (from the look in `verdict()` the counts stand between).
The note `the generator left N process(es) behind, running or ended and not yet reaped; the gate stopped them, and a
look found none alive` is printed only when the look before the last line ended well. N adds up, over the looks after
each generator, the distinct processes below the gate that a look found running in a reading of `/proc` or reaped
itself. So a process that had ended and that a helper still alive had not reaped is counted, once the helper is killed
and the process is handed to the gate; a child of the gate's own that had ended before the look began is not (GF1R5,
2026-12-21 23:40, on aibox: a living helper with one such child gave 2, with two 3, and the gate's own ended child 0).
For a chain, only the processes of the moments looked at are counted. The files the gate reads from the parcel's
side (`prediction.json` and the stage files after a generator; each simulator run's `wave.txt` and log, which
`sim/spice.py` reads and copies under `build/sim/`) are read after a look that ended well.

Tests. `tests/test_mends.py`, class `Look`: `test_a_chain_in_which_each_starts_the_next_and_ends` and
`test_the_same_chain_in_the_generators_own_group`; `test_a_chain_of_new_sessions_is_stopped_or_named` (each process of
it in a session of its own, so no group stays the same: stopped, or a FAIL (B));
`test_a_chain_is_not_taken_for_ended_on_a_reading` (no group can be killed: the same);
`test_a_group_below_the_gate_is_killed_whole_and_the_gates_own_never`; `test_a_process_whose_main_thread_has_ended`;
`test_a_child_whose_end_sends_no_signal_is_seen`;
`test_a_look_that_cannot_stop_what_it_finds_says_so`, whether or not a reading shows the process;
`test_a_child_that_has_ended_is_reaped_and_not_counted`; `test_a_stopped_process_is_alive`;
`test_a_name_that_holds_what_the_reading_looks_for`; `test_helpers_in_the_generators_own_session_are_counted`;
`test_a_generator_that_fails_or_runs_past_its_time_leaves_nothing`;
`test_a_process_found_at_any_other_look_is_a_fail`. Class `Ring`, the gate run whole on a made-up ring:
`test_a_process_alive_at_a_later_look_is_a_fail_by_name`,
`test_the_note_of_what_was_left_stands_only_beside_a_look_that_found_nothing` and
`test_each_other_ending_stops_what_runs_and_says_so`. `tests/test_round4.py`: `Reaping.test_chains_of_every_depth`
(chains of 1, 199, 200, 201, 300 and 1000 levels, each level a new session and alive; after `run_generator` the
test's own reading of `/proc` finds none of them alive, at once and 0.3 s later, and the gate's count equals the
number started), `Reaping.test_a_tree_of_3_by_3_by_3` (39 processes), `Reaping.test_processes_that_ignore_sigterm`,
`Reaping.test_a_leftover_rewriting_a_work_file_is_stopped_before_the_gate_reads` (the bottom of a chain of 250
rewrites a file every 5 ms; the file does not change after `run_generator` returns),
`Reaping.test_the_look_is_made_again_after_killing`, `Reaping.test_the_bound_in_time_is_not_passed_in_silence`,
`Reaping.test_descendants_finds_a_tree_through_its_parents`,
`LastLine.test_a_chain_of_300_cannot_write_after_the_last_line`,
`test_isolation.Leftovers.test_a_whole_run_ends_on_the_b_fail` (GF1R5: the gate itself, in a copy whose
`generator.leftover_s` is 1e-9 s and whose generator leaves one process: FAIL (B), `NOT PASSED`, exit 1) and
`LookOrder.test_the_gate_looks_after_each_generator_around_the_simulations_and_before_its_last_line`.

What stays open:
- A process that forks faster than the gate can read `/proc` and kill, each time into a new session, can outlive the
  look until `generator.leftover_s` has passed; the run is then the FAIL above.
- A process still alive when that FAIL is printed may outlive the gate and write after its last line.
- A process that is not the gate's descendant is not looked at: one in another container on the same machine
  (which can write the mounted tree, `build/` among it), one on the host, one a service of the machine or of the
  container starts on the parcel's behalf, and one an earlier run left on a machine where the gate ran outside a
  container. Inside the gate's own container the generator cannot make one without such a service: a process that
  leaves its session and its parent re-parents to the gate, and `env/run` starts each run in a new container
  (`docker run --rm`) that ends with it.
- A SIGTERM, SIGHUP or SIGQUIT ends the gate with no last line and no look, and can leave a process alive.
- Lines printed before a (B) FAIL stay in the stream; they are not judged, and the verdict is NOT PASSED.
- While a generator runs, it is alive by design: it and what it starts can do anything the gate's user can until
  the look after it.
- A file the generator left that something reads later is not a process and is not stopped (the simulator reads the
  home: `.ngspice_history`, `.terminfo`, as `sim/spice.py` says).
- Data the generator wrote into a pipe or a socket that a process outside the gate holds is not stopped.
- A thread is part of its process and ends with it: the look is of processes.
- Outside Linux there is no `/proc` and no subreaper: no look is made, and a process that left the session
  survives the gate and can rewrite its work files during the simulations and write after its last line.

**What the generator can do to the gate** (GF1R4, section B; WF1c's F3). While it runs, the generator is a process
of the gate's user and can send the gate any signal. A SIGSTOP leaves the gate stopped, with no time limit and no
last line: a reader of the stream sees it end without a `GATE F1:` line, and the run has not passed. A SIGKILL ends
the gate with no last line and an exit status that is the signal's (137 from a shell), not 0; what the generator
left is then no one's to stop and can write anything into the stream after the gate's end, a forged `GATE F1:
PASSED` among it, and a reader who takes the exit code with the last line, as `gates/run` does, does not read that
as a pass. The gate cannot close either: no process can refuse SIGSTOP or SIGKILL from a process of its own user,
and `generator.timeout_s` is measured by the gate, which is stopped. Neither the gate nor `gates/run` sets a time
limit on a gate, so a stopped gate stops the registered run too (GF1R4 read `gates/run` for one and found none;
GF1R5 read today's, the same).

**What the stream holds** (GF1R3, section B; WF1b's finding 1). The gate's own lines go to its standard output,
through `check.out()`. Others can write to the same stream: while a generator runs, it and anything it started can
open the standard output of any process of the same user that is not closed as the gate is by rule (c), through
`/proc/<pid>/fd/1`, and write any text there, `GATE F1: PASSED` included, in among the gate's lines. `gates/run` and
the container's first process under `env/run` close themselves the same way, so in the registered run no process
above the gate is open; a shell or a script of your own between them and the gate (`env/run -- sh -c '...'`) is. On
Linux nothing the generator started is alive once a look
has ended well (above), so nothing of the parcel's can write after the gate's last line unless the run ended on a (B)
FAIL that says so or on a signal, or the process is not the gate's descendant (above). Outside Linux there is no
subreaper and a process that left the session can write at any time. The gate's exit code is its own: no other
process can set it. So a reader relies on the exit code and the last line together (`gates/run`'s rule: exit 0 and
a last line `GATE F1: PASSED`), never on the text alone. Test:
`test_isolation.Leftovers.test_a_leftover_cannot_write_after_the_last_line` (Linux: a generator double-forks a
`setsid` child that waits for the gate to end and then writes `GATE F1: PASSED` into the stream of the gate's
parent; the stream ends on the gate's own lines).

What it cannot stop:
- A generator's process can write into the stream above, and rewrite the gate's work files, while that
  generator runs, until the look after it. A process started outside the gate's tree on the parcel's behalf
  survives the gate.
- A generator is arbitrary Python on the gate's machine, in the image's container: it can find the simulator by
  its full path, read the kit, write files anywhere under the mounted tree, and run for up to the timeout
  (`generator.timeout_s`). A generator that rewrites the gate's files in the tree is a matter for the lead's
  verifier reading the parcel's diff, not for this gate.
- A stage built to recognise the gate's stimulus (misbehaving only at a control voltage the gate does not
  sweep, say) is outside what a sweep of 13 points finds.
- The kit's files under `PDK_ROOT` are hashed during the run (rule (a)) and held against their manifests by
  `env/run --check`, not by the gate; each kit's start-up file is held to its pinned hash by `sim/spice.py` (above).
- Whether ngspice-47 reads the allowed subset exactly as the gate does was argued from the reader's rules and
  tested against the gate's reader only.

## The checks

In the order the gate runs them. The gate stops at its first failed check unless `--all` is given (the verdict
cannot change after a FAIL, and a failing ring run to the end would take as long as a passing one).

| Check | What the gate does | Line |
|---|---|---|
| (lines) | Reads `pass_lines.F1` whole and the authority's values (above). | Every key present, of its shape, known. |
| 5a | Runs the generator before any simulation; reads `prediction.json`; prints each option's predicted stage delay and frequency. | The files exist and are well formed. The prediction is printed, not judged. |
| 5b | Screens each stage netlist (above). | Accepted. A refused netlist stops the gate: nothing is simulated. |
| 5c | Runs the generator again on a copy of the profile with every `gate_delay_ps` and `chain_delay_ps` times `generator.profile_scale` (1.5), and compares the parameters of every device line by value, to six figures (`0.5u` and `500n` are one size; `check.device_sizes`). | The second netlist passes the same screen as the first (`check.read_stage`); the device sizes differ, for every option. |
| (C_in) | For the claimed option at the slow and the fast corner: runs the unloaded ring at the highest point of the control at which it oscillates, and measures one stage input's capacitance as the charge through a zero-volt source in series with the input, per transition, over the swing of the node driving it (three inputs averaged; Miller included). The load on each phase is 4 (`interpolators_per_phase`) x 1.0 (top of `stand_ins.interpolator_load.range`) times that, as a capacitor to ground. | Not a check; printed. |
| sweep | The claimed option, loaded, at the slow corner (then check 1, and the gate stops there if it fails), then at the fast corner (then check 3); the control from 0 V to the supply in `control.sweep_points` (13) points. A point counts as oscillating only if, after 40 percent of a 16 ns run, at least 4 whole cycles are seen, the period moves by at most 2 percent, the swing changes by at most 5 percent between the halves, and every differential phase swings at least 0.4 of the supply peak to peak. | Printed point by point. |
| 1 | The highest frequency of the slow-corner sweep, claimed option, at its slow supply. | At least `schematic_line_ghz` (or `--line-ghz`). The other option: not swept unless `--more-reports`, then reported. |
| 3 | The claimed option's sweeps at the slow corner and at the fast. | At each corner: the oscillating points are one unbroken run, monotonic in the control, lowest at or below the band's bottom, highest at or above its top (`covers_band_at_fast_corner_ghz`). |
| 6a | Control. At the slow corner and the control that puts the loaded ring at the middle of the band (the reach point's control if the sweep does not cross it), the ring with the attached load at 0, L and 2L. Predicted: the period linear in the load, T(2L) = 2T(L) - T(0). | The measured fall from L to 2L within `controls.doubling.tolerance` (0.1) of the predicted fall. |
| 6b | Control. The loaded run of 6a with the fast corner's process section in place of the slow one. | The frequency rises at least `controls.process_swap.min_rise` (5 percent). |
| (tune) | The control set for each frequency the next checks need (1.25 GHz for 8; 1.25, 1.5 and 1.62 GHz for 4): from the slow sweep, then corrected by up to `spacing.tune_corrections` (2) nominal runs until within `spacing.tune_tolerance` (2 percent). | A frequency that cannot be set fails the check that needs it. |
| 4 | Phase spacing under mismatch (below), at each frequency of `phase_spacing_ps_pp_at_ghz`. | `phase_spacing_turn_pp` at the upper bound (one degree of freedom a seed; a wrong pass at most 0.1 over two looks); NOT DECIDED is a FAIL. |
| 8n | The control of the noise analysis (below): the gate's own reference stage, two ideal resistors, read by the same `.noise` deck and reader as the parcel's stage. | 2 x 4kT/R within `jitter.noise_control.factor` (1.1) either way. If it fails, 8 is not judged. |
| 8a-8c | The control of check 8's transient (below): a known noise source moves the figure as the hand model predicts; four times its density moves it twice as far; the simulator's own floor is small. | `jitter.control.model_factor` (2), `jitter.control.scale_tolerance` (0.1), `jitter.floor_share_max` (0.1). If one fails, 8 is not judged. |
| 8 | Adjacent-edge random jitter at 5 Gb/s (below). | The lead's ruling: PASS only when the upper bound of the rms (one-sided `jitter.confidence`, 0.95) is at or under half of `ring_adjacent_edge_random_ps_rms_line["5"]` (`jitter.pass_share`); FAIL when its lower bound is above twice it (`jitter.fail_multiple`); between, NOT DECIDED, which is a FAIL. |
| 7 | Reported, no pass: the claimed option's reach against `reported_lines_ghz`; the reach with the load at the bottom of the stand-in's range; the lowest frequency at the fast corner; the control's gain at 625 MHz and 1.25 GHz at both corners; the supply sensitivity at 1.25 GHz; a phase-noise floor from a formula. With `--more-reports`: the other option's reach, `core_regulated` at 1.0 V, the generator on sky130A. | none |

**A ring that "does not oscillate".** The gate counts a point as not oscillating for one of three reasons that must
not be read as each other: the simulator did not finish in `oscillation.spice_timeout_s`; it stopped on an error;
or it gave its waveforms and they are no steady oscillation. Every line that says so carries the first such run's
own reason, cut short, and where that run gave its waveforms and another gave none, the first of those too
(`check.no_oscillation`, `check.run_fault`; test class `Reasons`, and `FailLines` for the lines). Tried with the
simulator itself on 2026-12-21 (GF1R5's ledger; `--only reach`, three generators of its own): with a time limit of
1 s, "the simulator did not finish in 1 s"; with one input transistor of `w=-1u`, "the simulator wrote no wave.txt:
doAnalyses: 1 errors occurred during initialization detected in routine "OSDI setup_instance"; ..."; with tails of
0.15 um, "the smallest differential swing after settling is 0.0000 V, under 0.4800 V".

### Check 8: adjacent-edge random jitter, and what the measurement can tell apart

**The line.** `pass_lines.F1.ring_adjacent_edge_random_ps_rms_line["5"]` (0.569 ps rms when this was written),
measured as `ring_adjacent_edge_note` says: the rms of the difference between neighbouring edges' displacements,
edges one bit apart at the 4-to-1 stage's clocks. At 5 Gb/s (divider 1) the ring runs at 1.25 GHz and one bit is
a quarter of its period, so neighbouring edges are ring phases 0, 2, 4, 6 in turn, two stage delays apart.

**What the tools allow.** ngspice-47 has no periodic noise analysis (no pnoise), and a transient holds no device
noise: two noiseless transients with different seeds are identical value for value (measured 2026-12-10, GF1's
ledger). So the measurement is built in two steps, the best these tools allow:
1. A `.noise` analysis, with the kit's own device models (OSDI's PSP gives noise in ngspice-47: measured), of
   each distinct stage at its balanced point (`bench.stage_noise_deck`): the four-stage ring's operating point is
   found first in the same deck; a copy of ring stage k has its two inputs set to the voltages of that stage's
   inputs there, and each of its two outputs held at the voltage of that stage's own output there, each by its own
   zero-volt source. The figure is the density of the difference of the two outputs' short-circuit currents,
   averaged over 0.25 to 4 times the ring frequency (`jitter.stage_noise`; `bench.band_density`, which squares the
   amplitude `wrdata` writes). On the passing stub it is flat above about 500 MHz (1.16e-21 A^2/Hz, run A of this
   round), rising below about 100 MHz (flicker: 4.68e-20 A^2/Hz at 1 MHz, the first revision's probe 2, GF1's
   ledger of 2026-12-10). When the four stages are one circuit (`check.one_circuit`, rule 5 above), ring stage 0
   stands for all four: the same circuit, wired the same way, in a ring whose operating point is the same at every
   stage by symmetry (run A of GF1R2: stages 0 to 3 of the passing stub each read 1.1635e-21 A^2/Hz, the same to
   every digit printed). With four that are not one circuit each is analysed and its own density is used for its
   own outputs (finding 7 of WF1; test `Check8.test_distinct_stages_each_analysed_and_each_on_its_own_outputs`).
2. A transient of the loaded ring at the slow corner, set to 1.25 GHz, with a white current of half stage k's
   density on each of stage k's two output nodes: a piecewise-linear current through a new value every 10 ps,
   the values independent normal, drawn by the gate itself from `jitter.seed` (`bench.noise_sources`; the form
   of ngspice's `trnoise`, whose values ngspice does not take from the seed: finding 10 below), so not white:
   its density falls as sinc^4(f x 10 ps), down to 0.164 of the asked density at 50 GHz and 0.996 at 2.5 GHz
   (WF1, for trnoise's form).
   The eight currents are eight sources independent of each other: only the density of the difference is matched
   to the stage's; a stage's two outputs' noise in fact has a common part (the tail's, among others), which the
   transient does not have (below).
   The figure: the rms, over `jitter.periods` (40) periods after `jitter.settle_ns`, of the intervals between
   neighbouring clock edges, each kind of interval (0 to 2, 2 to 4, 4 to 6, 6 to 0) less its own mean (the static
   spacing is check 4's, not random). The transient is run with nominal devices (no mismatch) and one noise seed
   (`jitter.seed`, 1).
It is a noise analysis turned into sources for a transient: the transient does the timing, the `.noise` analysis
supplies what the transient cannot.

**The control of the noise analysis, 8n, run every time.** The gate writes its own stage
(`bench.reference_stage`): each output tied to the supply by an ideal resistor of `jitter.noise_control.r_ohm`
(50 ohm) and nothing else, and puts it through the same deck, the same reader and the same band as the parcel's
stage. The density of the difference of its outputs' short-circuit currents is 2 x 4kT/R by hand, at the slow
corner's temperature (125 C: 8.80e-22 A^2/Hz at 50 ohm, near the stub's own); it must read so within a factor of
1.1 either way (the factor written before any run of it). Run A of GF1R2 read 8.795e-22 A^2/Hz at
50 ohm and 125 C, 0.9999997 of the hand figure; at 27 C and at 500 ohm the same ratio, so the analysis takes the
deck's temperature. It holds the reading
(a density taken as the amplitude reads it about 3e10 times too high; one output sensed reads half) and the
holding and sensing of both outputs. It cannot hold the operating point the parcel's stage is analysed at, nor
which stage, since an ideal resistor's noise depends on neither; tests of the deck's text hold those (class
`NoiseDeck`: both outputs sensed, the stage asked for, its inputs and outputs set from that stage's own balance).

**The control of the transient, run every time on the parcel's own ring.** The hand model, written in GF1's ledger
before any noisy figure was seen: a node is a capacitance C with an effective resistance R; white current of
one-sided density S_i on each node gives the differential voltage a variance S_i R / (2C) at a crossing, which
moves the crossing by that over the differential slope SR_d; edges one bit apart are two stage delays, so
sigma_adj^2 = S_i R / (C SR_d^2); with R = tau / C and tau = V_se / SR_d (an exponential edge),
**sigma_adj^2 = S_i V_se / (C^2 SR_d^3)**. Every input comes from the gate's own noiseless runs: SR_d and V_se
from the waveform; C = the attached load plus the stage's own, the latter from the period unloaded and loaded at
the same control (T = T0 + k C_load). Its known faults: a symmetric load is not a linear R; the window in which
noise moves a crossing is not exactly one tau; the next stage's sensitivity to its input is left out. The
factor accepted, stated before measuring: 2 either way.
- 8a: a known source, sized by the model to move the figure by one line, is added on all eight nodes; the move
  (sqrt(with^2 - without^2)) must be within a factor of 2 of the model's.
- 8b: four times that density must move it sqrt(4) = 2 times as far, within 10 percent.
- 8c: the same measure with no source (the simulator's own floor) must be at most 0.1 of the figure.

What 8a and 8b show, and no more (WF1's finding 6). 8b shows that the measure is linear in the density, a
square-root scaling; any linear measure passes it, whatever its conversion's error. 8a holds the conversion to the
hand model within a factor of 2: at the passing stub's ratio of 1.26 (the kept run) it lets a density wrong
by about 0.16 to 2.5 times through (the ratio may move by 0.5 / 1.26 to 2 / 1.26, squared). Both run at the known
source's density, about 74 times the stage's own a node on the passing stub (4.29e-20 against 5.82e-22 A^2/Hz, the
first revision's kept run; the same, 73.8 times, in today's), so they show the conversion there, not at the
parcel's own density. Neither touches the `.noise` half; 8n and `NoiseDeck` do.

**How it is judged: the lead's ruling of 2026-12-10.** Check 8 stays a pass line, judged so that the measurement's
own doubt cannot give a pass: PASS only when the upper bound of the rms is at or under half the line
(`jitter.pass_share`, 0.285 ps today); FAIL when its lower bound is above twice the line (`jitter.fail_multiple`,
1.138 ps); between, `NOT DECIDED` by name on the FAIL line, which is not a pass. It rests on this: the conversion
from a stage's `.noise` to the ring's jitter is a model that nothing in this toolset checks (no pnoise), and 8a
holds it only to a factor of 2 either way; so a figure within a factor of 2 of the line could be on either side of
it in the ring. The bounds are one-sided at `jitter.confidence` (0.95), with 40 periods' 161 intervals less the
four interval kinds' means, 157 degrees of freedom: about x0.92 and x1.10. If a control (8n, 8a, 8b or 8c) fails,
8 is printed `NOT JUDGED` and fails. Tests: `Jitter.test_jitter_verdict` (each side of each bound), and class
`Check8`, which runs the whole of check 8 (`check.check8`) on a simulator of its own (`FakeSim`) and holds what it
sends (half the stage's density on each node, the known source as sized by the model, the scaled one at 4 times
it) and how it judges (under half: PASS; between: NOT DECIDED; above twice: FAIL; a failed control: NOT JUDGED).

**What it can tell apart, and what it cannot.**
- The sampling error of one noise seed: the bounds above. The figure is one realisation; another seed gives
  another, within that error: fifteen realisations of one jitter deck of the passing stub (trnoise's, runs A to C
  of GF1R2, finding 10 below) gave 0.0710 to 0.0828 ps, mean 0.0772, sd 4.2 percent of it, against the 5.6
  percent that 157 degrees of freedom give. The floor on the passing
  stub is 0.163 fs, 0.0019 of the figure (8c in the kept run).
- It cannot tell whether the noise it injects is the ring's own. The stage's noise is taken at its balanced
  point and held white and stationary: the noise of the switched half-cycles is not seen, whether it is lower or
  higher than at balance (it was not measured, on the stub or anywhere; a stage quiet at balance and noisy while
  switching would pass on its quiet point); the tail's noise, common to both outputs at balance and
  so dropped from the difference and from the eight independent sources, in fact moves the delay through the
  slope; flicker noise (below about 100 MHz on the stub) is left out: computed by hand from the stub's spectrum
  (the first revision's probe 2: an excess of about 4.6e-20 A^2/Hz at 1 MHz falling as 1/f, converted as the
  white part is, with edges one bit
  apart weighting low frequencies by tau^2), from the line's lower edge of 10 kHz it would add about 19 percent to
  the variance, 9 percent to the rms (not measured). Nothing in this toolset checks the conversion: no pnoise to
  compare with. That is why a pass needs half the line.
- It is measured without mismatch: the ring's devices are nominal. Mismatch moves each stage's operating point
  and so its noise and its slope; check 4 sees mismatch in the static spacing only.
- The band and the count of the line's note (10 kHz to 2.5 GHz, 1e5 cycles: the lead's, assumed). For edges one
  bit apart (tau = 200 ps) a phase spectrum falling as 1/f^2 has 0.774 of the variance below 2.5 GHz (0.880 of the
  rms), 0.903 below 5 GHz, 0.975 below 20 GHz, and 4e-6 below 10 kHz (`jitter.count_note`). So the upper edge
  leaves out about 12 percent of the rms and should be 20 GHz or more (or no band: a transient measured edge to
  edge has none); the lower edge and the 1e5 cycles do nothing for white noise. 1e5 cycles are not needed for an
  rms: the count sets the uncertainty as 1/sqrt(2 x dof), so 40 periods (157 degrees of freedom) give 5.6 percent
  and 1000 periods 1.1 percent. Flicker noise is the one thing a lower edge touches: its share of the adjacent-edge
  variance grows by about the same amount for every decade the band goes down (the gate-writer's estimate
  above). The proposal: the band "edge to edge, sources white to at least 20 GHz" and a count set by the
  uncertainty wanted (40 periods for 10 percent at 95 percent one-sided).

**Repeatability of the noise (WF1's finding 10).** The first revision used ngspice's `trnoise` with `.option
seed=1`. Its values are not set by that seed: run A of GF1R2 ran one jitter deck seven times in one container
and got seven figures (7.52e-14 to 8.28e-14 s), and run B found ngspice saying "Seed value for random number
generator is set to 1" while the values still differed, and `setseed 1` before `tran` did not fix them either. They
follow ngspice's process id: in run C, three fresh containers, the same deck's figure was 7.9907e-14 s when ngspice
was process 23, 7.9163e-14 when it was 24 and 7.4329e-14 when it was 25 (ngspice's id taken as the next after the
probe's last child, which the probe printed); the first two are, to every digit, WF1's runD's two figures at seed 1,
and the third is run B's, whose ngspice was process 25. A whole run of the gate repeated in a fresh container
because its processes were numbered the same; the number of processes `env/run` starts first was not always the same
(run C: the probe was process 19 twice and 18 once), so that was luck. Since GF1R2 the gate draws the values
itself from `jitter.seed` (Python's generator, seeded by the seed, the source and the node), as a piecewise-linear
source of trnoise's form: the same seed gives the same values whatever ngspice's process id (run D of GF1R2 and
its two runs of `pass_ring`, three containers at different hours: 0.08367 ps each; test
`Jitter.test_noise_sources`, and `Jitter.test_the_jitter_run_carries_its_seeded_sources` for the gate's own run).
The known sources of 8a and 8b are the same values at two scales, so 8b compares like with like.

### Check 4: phase spacing, and how it is decided

At each frequency of `phase_spacing_ps_pp_at_ghz`, at the slow corner, the ring is run once per seed in the
slow corner's mismatch section (`ss_mismatch`), every device varied. Per run each phase's position is its crossing
less the phase-0 crossing before it, as a share of that cycle, less k/8, averaged over the cycles after half of an
8 ns run; the eight are taken about their own mean. The centre of each phase is its position in the nominal run
(no mismatch): to first order mismatch moves a phase as often one way as the other, so the nominal run is the
mean, with no sampling error (the gate prints the seeds' mean offset from it as a check).
The spread: when the parcel's four stages are one circuit (one `ring_stage`, or four whose lines are the same:
`check.spacing_pooled`), the ring's symmetry gives every phase the same spread,
and one sd is pooled over the eight phases; with four that are not one circuit each phase has its own sd. Either
way the bounds take one degree of freedom a seed. Pooled, that is the least the eight deviations can carry whatever
their correlation (a sum over seeds of a quadratic form in eight correlated deviations has between 1 and 7 a seed);
the first revision took 7, which is true only for eight independent phases, and the passing stub's are not: WF1
measured opposite phases correlated at -0.46 to -0.72 and 2.66 degrees of freedom a seed by the sample covariance
(finding 1), at which 7 gives a wrong pass about twice as often as printed. The gate prints, for the record only,
the degrees of freedom a seed the seeds' own covariance carries (`check.effective_dof`, biased low at few seeds).
The figure is max(centre + 3 sd) - min(centre - 3 sd), in turns.

**The test.** Two looks: 20 seeds, then, if not decided, 30 more (seeds 21 to 50). At each look the sd is taken at
the ends of its one-sided interval (chi-square, Wilson-Hilferty): PASS when the figure's upper bound is within the
line, FAIL when its lower bound is above, else the second look; still undecided after it is a FAIL ("not decided").
Each look is one-sided at 0.95 when pooled (two looks, Bonferroni: a wrong pass at most 0.1 overall). With each
phase's own sd the figure is set by two phases, the highest and the lowest, either of whose bounds can fall short,
so each look is held to 0.975. Pooled, 20 seeds give an upper bound of x1.358 on the sd (chi-square 10.851 at
0.05 with 20 degrees of freedom) and 50 give x1.199 (34.764): a ring is passed at the first look if its figure is
within 0.736 of the line, at the second within 0.834. With four stages that are not one circuit, x1.444 and x1.243:
0.692 and 0.804. The figure itself also reads higher there, for the same ring: it takes the largest and the
smallest of eight positions each moved by three of its own sd, and of eight sds drawn from few seeds some are high.
By drawing seeds of eight independent phases of one true sd (400 draws), the figure with each phase's own sd is on
average 1.21 times the pooled one at 20 seeds and 1.14 times at 50
(`test_mends.Circuit.test_the_figure_reads_higher_with_each_phase_its_own_sd`). So a ring written as four different
stages passes at the second look, more often than not, only when its figure by one pooled sd would be within about
0.70 of the line (0.804 over 1.14), where a ring written as one circuit needs 0.834. The chance printed is held by
drawing seeds (`Decisions.test_wrong_pass_chance`: 1000 trials each of eight independent phases, opposite phases
correlated at -0.65, and all eight moving together, pooled and not, at a true figure equal to the line: at most 0.1
plus three standard errors of the count; the first revision's 7 a seed fails it). The draft passed on the estimate
at 30 seeds with each phase's own sd (0.0068, 0.0067, 0.0066 of a period on the passing stub against 0.0075) and
could not settle it. The kept run decides it for the same stub at the first look at each frequency: 0.00548,
0.00534 and 0.00525 of a period, upper bounds 0.00744, 0.00724 and 0.00712 against 0.0075. The figure is the first
revision's (the centre and the pooled sd did not change); only its bounds widened. It fell from the draft's because
the centre is the nominal run, whose eight phases are equal to 1e-5 turn, where the draft took each phase's mean
over 30 seeds, with its sampling error, as the centre; and because one pooled sd replaces the largest of eight sds,
each with its own sampling error.

**The kit's mismatch model draws per instance, whatever its size.** In SG13G2's mismatch sections each instance
draws its own length (2 nm sd) and width (4 nm sd) whatever its size, beside threshold and mobility terms that
fall as 1/sqrt(area); `ng` and `m` do not split the draw. So on this kit a ring's spacing depends on how many
separate instances it is written as, not only on its area: the passing stub writes every device as six instances
for that reason (widening the stage 4 and 8 times took the draft's figure only from 0.0131 to 0.0122 and 0.0106,
GF1's ledger of 2026-12-09 23:58; six instances took it to about 0.0067, the draft's kept run).
What it means for the check: the gate passes the netlist as the parcel
writes it, so a parcel can lower its figure by splitting devices, whether or not silicon's spread falls the same
way. The gate cannot see whether the split is honest about silicon; the lead's verifier, reading the parcel's
netlist, can.

### The 0.9 V option on the stub

The stub claims `io_regulated` (1.2 V). At `core_regulated`'s 0.9 V the same stub reaches only 1.206 GHz
(the kept `pass_ring`, which `--more-reports` prints), far below the line, and 1.57 GHz at 1.0 V:
its stack (input pair on a tail, symmetric loads) needs more headroom than 0.9 V gives at the slow corner. So the
stub says nothing about whether a ring can reach the line on the core supply; a parcel that claims
`core_regulated` is judged there.

## What the gate cannot see, and who does

Per corner: at the **slow** corner it judges reach, the two controls, the jitter and the spacing; at the **fast**
corner only cover (and reports the lowest frequency); the **typical** corner is not run at all.

- The ring's own random noise as it is: check 8 injects white, stationary sources taken from each distinct stage
  at its balance point, eight sources independent of each other, in one noise seed, on nominal devices (the
  faults above). Nobody in this toolset sees the difference; a simulator with periodic noise analysis, or
  silicon, would. A pass needs half the line for this reason.
- The jitter with mismatch: check 8's ring has nominal devices.
- The conversion's controls at the parcel's own density: 8a and 8b run at about 74 times it (above).
- Flicker noise's share of the adjacent-edge jitter: left out (computed by hand from the stub's spectrum, not
  measured, above).
- The exact frequencies of the lines: spacing and jitter are measured where the tuning lands, within
  `spacing.tune_tolerance` (2 percent) of the line's frequency (the passing kept run: 1.525 GHz for 1.5 and
  1.643 GHz for 1.62). Check 4 judges the share of a period, so its ps figures are at the frequency reached.
- The jitter at ring frequencies other than 1.25 GHz (the line is at 5 Gb/s only), at the fast corner (it is
  measured at the slow corner only), with mismatch (above), and between the other set of phases (1, 3, 5, 7): not
  measured.
- Supply and substrate noise in time: the supplies are ideal; only a static supply sensitivity is reported.
- The regulator: D12's options are ideal supplies at the voltages in `authority.json`.
- Layout: everything is on schematic (D13's line is the schematic screen; the extracted line binds later, in
  parcel L).
- The interpolator: its load is a linear capacitor of so many stage inputs; F4's real cell replaces it at the seam
  test.
- Mismatch beyond the kit's model, and a split of devices into instances that lowers the modelled spread more
  than silicon's: the lead's verifier, reading the parcel's netlist.
- The spacing between the three frequencies of the line, and at the fast corner.
- A tuning curve's behaviour between the 13 sweep points (a hole narrower than 100 mV; a top between two points,
  which can only make reach fail).
- Start-up from rest: the gate kicks the ring with an initial condition.
- Duty cycle beyond what the eight crossings show.
- After the first failed check, the checks after it (unless `--all`).
- FAILs a good ring could meet beside those near a line (where the bounds and the sweep's points take their margin,
  "Time" below), each for the lead to look at rather than the ring's writer to design around:
  - 8a, on a ring far from its hand model (an edge that is not near an exponential one, a node capacitance that moves
    with its voltage): it says that the jitter's measurement was not shown to hold on this ring. Rings with resistor
    loads have less room there than the stub: ratios 1.602 and 1.548 on two of WF1d's (its report of 2026-12-21),
    1.259 on the stub, against a limit of 2;
  - 8c, on a ring so quiet that the simulator's own floor passes a tenth of its jitter (the floor is 0.163 fs on the
    passing stub);
  - 3, on a ring whose frequency turns back a little at an end of its control, however wide its band;
  - 4 and 8, on a ring whose control is so steep that `spacing.tune_corrections` (2) corrections do not land within
    `spacing.tune_tolerance` (2 percent) of the frequency asked: "the control cannot set the ring there";
  - 1 and 3, on a ring whose differential swing is under 0.4 of its supply
    (`proposed_pass_lines.min_swing_of_supply`): it counts as not oscillating, however steady;
  - 4, on four stages that are not one circuit: each phase then has its own spread, and the figure and its bounds are
    larger for the same ring ("The test", above);
  - any check, on a machine so loaded that one simulator run passes `oscillation.spice_timeout_s` (600 s), which
    counts as a ring that does not oscillate; the line says that the simulator did not finish.
- A generator that sizes honestly from the profile only when the profile looks scaled: 5c sees only that the
  sizes change; the lead's verifier, reading the generator, sees how.
- What a generator does while it runs, and any process that is not the gate's descendant (above, "What the
  generator leaves"). A generator that leaves processes running gets a note, not a FAIL, when the look after it
  stopped them.

## The stubs and the kept runs

The stubs (`stubs/`) are one generator, `stubs/ringstub.py`, called with a variant. They are the lead's, not
parcel F1's, and are not a design to keep. The stage is a current-mode stage with symmetric loads (docstring of
`ringstub.py`): pair 48 um, tail 144 um, loads 40 um, every length 0.13 um, every device written as six separate
instances (the mismatch note above), 54 devices a stage; it claims the option `io_regulated`.

| Stub | Differs from the passing one in | Must | Kept run |
|---|---|---|---|
| `pass_ring.py` | - | pass at the row's line | `controls/pass_ring.txt` |
| `fail_slow.py` | load widths times 0.6 | fail check 1 (the gate stops there) | `controls/fail_slow.txt` |
| `fail_unequal.py` | in stage 2 one input transistor 1.25 times wider (four distinct stages) | fail check 4 (the gate stops there; 8 and 7 are not run) | `controls/fail_unequal.txt` |
| `fail_speaks.py` | a `.meas` and a `.print` in its stage | fail 5b only, nothing simulated | `controls/fail_speaks.txt` |

Each kept run is the registry's command for that control: `python3 -I -B -X pycache_prefix=<an absent directory>
cells/ring/gate/check.py --generator cells/ring/gate/stubs/<stub>.py --more-reports --jobs 4`, on the default
profiles, from the root of a copy of the tree, under `env/run` on aibox in the pinned image, on 2026-12-21 between
11:52 and 12:16 (GF1R5, commit 3cbac80), after the last change to `bench.py`, `authority.json` and the stubs, and to
`check.py` but one: the words of the note on what a generator left, which no kept run prints, changed later that day.
The kept file is the run's standard output as it came back; standard error was empty every time. Beside the
times, they are the kept runs made before GF1R5's mends (the same day, 05:06 to 05:38) line for line and figure for
figure, but for five lines whose words the mends changed, two of `pass_ring` and three of `fail_unequal`, which now
say "one circuit" or "not one circuit" where they said "subcircuit" or "distinct". The times differ on every line
that gives one, those that end ` in N s` (`time taken` and the parts' times), which `gates/run`'s `steady` masks;
`fail_speaks` differs in nothing. Of those earlier runs `pass_ring` was made once more with `--jobs 1`: under
`gates/run`'s own masking (its function `steady`: ` in N s` at a line's end, and an indented `python <version>`
line) the two outputs were the same, all 65 lines.

What they show:
- `pass_ring`: `GATE F1: PASSED`, 17 checks passed, 19 reported. It passes at the row's own line, 1.919 GHz, with
  2.288 GHz; PLAN section 6 would let a hand-made ring be held to a lower one, and this one is not. Check 4 decided
  at the first look (20 seeds, pooled sd, one degree of freedom a seed) at every frequency: 0.00548, 0.00534 and
  0.00525 of a period, upper bounds 0.00744, 0.00724 and 0.00712 against 0.0075. So the passing control stands
  0.8 percent inside the line at 1.25 GHz: a figure above 0.00552 there would take the second look, and one above
  0.00626 would not pass at all. Check 8n: 8.795e-22 A^2/Hz read against 8.795e-22 by hand, ratio 1.000. Check 8:
  0.08368 ps rms, bounds 0.07663 to 0.0923 ps, under half the line (0.2845 ps): PASS; 8a ratio 1.259 to the hand
  model (known source 4.29e-20 A^2/Hz, 73.8 times the stage's own a node), 8b 2.032 for 2, floor 8c 0.163 fs, 0.0019
  of the figure. With `--more-reports`: `core_regulated` reaches 1.206 GHz at 0.9 V and 1.57 GHz at 1.0 V; on sky130A
  the same generator tunes 0.7166 to 1.593 GHz.
- `fail_slow`: check 1 fails, 1.731 GHz against 1.919 GHz (`core_regulated`, reported: 0.8825 GHz); the gate stops
  there.
- `fail_unequal`: checks 5, 1, 3, 6a and 6b pass; check 4 (four stages that are not one circuit, each phase its own
  sd, 0.975 a look) fails at the first look at all three frequencies (0.01501, 0.01617 and 0.01678 of a period;
  lower bounds 0.01367, 0.01475, 0.01539 against 0.0075); the gate stops.
- `fail_speaks`: 5b only, both options' netlists refused by the `.meas` card; nothing simulated.

Beside the stubs, GF1R5 ran two rings by hand on 2026-12-21, their outputs not kept here (GF1R5's ledger of that day):
- the passing ring with one each of `rppd`, `rsil`, `rhigh`, `sg13_hv_nmos` and `sg13_hv_pmos` added on both outputs
  (entry of 05:06): 5, 1, 4 and 8 pass, so every device on the allow-list is simulated, takes the gate's `mm_ok=1` and
  is read by the noise analysis;
- the passing ring written as `ring_stage_0` to `ring_stage_3` with the same lines (entry of 12:35): 17 checks passed,
  every line and figure that of `controls/pass_ring.txt` but the generator's name and the two 5b lines, which say that
  the four stages are one circuit.

The stubs run on the kits' own profiles (`profiles/ihp-sg13g2.json`, `profiles/sky130A.json`). Until GF1R5 they ran
on two stand-ins of the gate-writer's, now gone. The one thing the stubs need that the profiles do not hold is the
shortest transistor length, 0.13 um on SG13G2 and 0.15 um on sky130A: it is in `authority.json` under
`stubs.shortest_length_um`, each counted in the kit's cell library, and no check of the gate reads it. The stubs
size from `gate_delay_ps` and do not read `chain_delay_ps`. A kept run holds for the profile's bytes as well as the
gate's (its second line prints the profile's hash): when a profile changes, the kept runs are made again.

## Time

Measured on aibox (6 cores, 12 threads, shared with other work) on 2026-12-21, in the kept runs, all with
`--more-reports --jobs 4` (the gate's own `time taken`; the load is the first figure of `/proc/loadavg` at the
start and at the end, everything on the machine counted, the run itself and the one before it too; GF1R5's ledger
of 2026-12-21 has them):

| Control | Time | Load |
|---|---|---|
| `pass_ring` | 857 s | 34.8 to 9.8 |
| `fail_unequal` | 396 s | 9.2 to 12.3 |
| `fail_slow` | 131 s | 10.4 to 9.4 |
| `fail_speaks` | 1 s | 8.9 to 8.5 |

All four, one after another as `gates/run` runs a gate's controls: 1385 s, 23 min, and beside that 5 to 12 s a run
between the command on the desktop and the start in the container, for copying the tree to aibox. At the load of
that morning the same four took 1806 s (1039, 557, 209 and 1 s; 9.6 at the start, 14.1 at the end). `gates/run`
itself ran them that morning too, on commit a45f9e9, in a copy of the tree with F1 registered
(`--part=controls:F1,own-tests:F1`): 1341 s, 22 min (768, 444, 128 and 1 s), at a load of 7.0 at the start and 8.9
at the end, each the same as its kept run under `steady`; with the 153 tests of then and the checks around them, 26
min. Of the kept passing run: the slow corner's input capacitance and sweeps 134 s (both options), the fast
corner's 78 s, spacing 144 s, jitter 160 s, the controls 6a and 6b, the tuning and the reports the rest (341 s).
With `--jobs 1` the morning's passing run took 2660 s (44 min; load 9.1 at both ends) where it took 1039 s with
`--jobs 4`. `--jobs` changes the time and nothing printed: the runs are started together and read in their order.
The unloaded runs that give the input capacitance and the `.noise` runs are made one at a time whatever `--jobs`
says.

What `--more-reports` costs: the slow corner's sweep of the other option, `core_regulated` at 1.0 V and the sky130A
sweep, about 15 of the 44 minutes at one simulator (one pair of runs of 2026-12-10, at different hours' load: not a
measurement of the option alone).

What was cut to get there, and what each cut costs (each value is in `authority.json`, marked as chosen after
results were seen):
- The sweep: 25 points to 13 (100 mV apart at 1.2 V). Cost: reach is credited at a grid point, so a top between
  two points is missed (it can only make reach fail, never pass); a hole in the tuning curve narrower than
  100 mV is not seen.
- Spacing: 30 seeds judged on the estimate became two looks (20, then 30 more) judged on bounds; the run 12 ns to 8
  ns and the step 0.5 ps to 1 ps (probes 2 and 3: the positions differ by at most 2.1e-6 turn against sds near
  1e-3). Cost: none seen at that resolution; a pooled ring whose figure is above 0.736 of the line is not passed at
  the first look and takes the second, about 4 more minutes at `--jobs 4` (30 seeds at three frequencies, scaled from
  the kept run's 144 s for 20; above 0.834 it is not passed at all).
- Jitter: 40 periods. Cost: bounds of x0.916 to x1.103, on top of the ruling's half the line: a figure above
  0.453 of the line (0.5 / 1.103, `check.rms_bounds` at 157 degrees of freedom and 0.95) is NOT DECIDED, which is
  a FAIL.
- The gate stops at its first FAIL. Cost: a failing parcel learns only its first failure.
- The other supply option's sweep, `core_regulated` at 1.0 V and the sky130A report are behind
  `--more-reports`. Cost: none in the registry's run, whose command carries the option; a plain
  run by hand leaves them out.

The longer run is kept as named options: `--all` (every check, past a FAIL) and `--more-reports` (every report).
`--more-reports` is in the registry's command and is measured whole above. `--all` is not in it: on a passing parcel
it changes nothing (no check fails, so none is skipped); on a failing one it runs the checks after the first FAIL,
at most about the passing run's time (not run whole). The 25-point sweep, the 30-seed spacing and the 0.5 ps step
are not kept as options; restoring them is a change to `authority.json`, so a seam commit.

## The break harness

`tests/breaks.py` breaks the gate on purpose, one way at a time, in a copy, and counts a break as caught only when
a test aimed at it that passed on the unbroken copy fails by its own assertion on the broken one; a break that
only makes an aimed test err, time out or vanish is printed `ERRED ONLY` and counted apart (GF1R3, WF1b's finding
11), and the last line gives the three counts. It runs the unbroken copy twice first and
stops unless every test passes both times with the same names; a break whose text is not found exactly once is
NOT APPLIED and fails the run; it copies the gate's directory whole with `profiles/`, `spec/`, `sim/` and `env/`.
Run it in the image: `python -I env/run -- python3 -I -B cells/ring/gate/tests/breaks.py`.
`--match TEXT` runs only the breaks whose description holds a text, and `--share K/N` every Nth of them from the
Kth on (for N containers): each is a part run, which never ends 0. A word it does not know, or an option without
its value, stops it with exit 2 before anything runs. `--aimed` runs, in a broken copy, only the tests its break is
aimed at: what counts as caught is the same, a break takes seconds instead of a whole run of the tests, and only
the list of other tests that fail under it is lost. Three lists of breaks are made from the code itself, so that a
line added to it is broken too: each bound of `check.AUTHORITY_NUMBERS`; each refusal of the screen and of what the
generator wrote that stands directly under an `if` or `elif` of its own, its condition taken away (or its words, where
the screen without the condition only crashes: `CRASH`); and each FAIL line on a ring's own figures, printed as a
report. Five refusals stand otherwise, and that list leaves them out; a break written by hand holds each, and each was
caught in the whole run of 2026-12-21 on commit a470022: in `bench.py` the card that is not one the gate takes, the
last line of the branch for cards ("a card the gate does not name let through the screen"); in `check.py`, each under
an `except`, the generator past its time ("R6 C: a generator past its time told as one that ended"), a
`prediction.json` that cannot be read ("R6 C: a prediction that is no JSON left to the gate's own stop"), a stage
netlist that is not UTF-8 ("R6 C: a netlist that is not UTF-8 left to the gate's own stop") and one the screen refuses
("R5 5c: a second netlist the gate does not take left to the gate's own stop").

Run whole in the image on aibox (GF1R3's run Q, 2026-12-10 23:40 to 2026-12-11 01:14, commit 7f1ce2c, before
the last change to six tests):

```
baseline: 122 tests, 122 passed, 0 skipped (none), the same names and results in two runs of the unbroken copy
252 of 258 breaks caught by the tests aimed at them (0 not applied); 122 of 122 tests that passed have a break; against the baseline above
breaks: 252 caught by an assertion, 6 made an aimed test only err, time out or vanish (not caught), 0 missed
```

The six (older breaks, counted apart for the first time) made their tests err; those tests now assert on the
outcome, and the six were run again as a part run (`breaks.py --match`, GF1R3's run R). A whole run takes about
94 minutes; the whole run on the final commit is in GF1R3's report as the lead's. (GF1R2's whole run: 199 of 199,
105 tests, counting an error as a catch.)

GF1R4 (section E.2, WF1c's F7): the tests' helpers `raised` and `outcome` hold only the exception each test names,
so a break that only crashes the code makes its test err and is counted apart, not caught (WF1c's two crash
demonstrations, `screen` raising RuntimeError and `analyse` raising ZeroDivisionError, were each `ERRED ONLY` in run
B of GF1R4). The harness's judging is `breaks.judge`, held by `test_round4.Harness` (a FAIL caught; an ERROR, a test
gone and a time-out erred; a pass and another test's FAIL missed). GF1R4's breaks (named `R4 ...`, and the generated
sides of the bounds it added) were run as part runs (runs B, C and D), not whole: the whole run is the lead's. A
whole run's time grows with the tests (145 tests, about 67 s a run of them on aibox at a load near 11).

GF1R5's breaks (named `R5 ...`: the start `gates/run` makes, 5c, the kits' own profiles and the (B) FAIL of a whole
run) were first run as a part run (2026-12-21, 15 of 15 caught, 153 tests). Its mends of the same day added those
named `R6 ...` and the two lists of refusals and FAIL lines, and the whole list was then run in the image on aibox
with `--aimed`, in two shares side by side (11:23 to 11:43, commit 3cbac80, 199 tests): 460 of 464 caught, 3 missed
and 1 that made its test err. The four were older breaks. In three the code has a second guard that does the same
work or a second line that says nearly the same, and the test did not tell them apart; the fourth only crashed the
screen. Tests and breaks were mended, not the gate: the list is 467 breaks over 200 tests. Its whole run on
GF1R5's last commit is in that writer's report, since a commit cannot hold its own run.

The harness also misses a test whose result line is broken by text printed inside it (a warning, say): GF1R4's run B
lost one such test from its baseline, 144 of 145.

The harness reads unittest's verbose lines, one a test; a test method with a docstring gets a second line and is
not read, so the gate's tests carry comments, not docstrings (run E of the same day missed one that way: 104 of
105 in its baseline).

Each break names the tests it is aimed at and counts only if each of them fails (a subtest counts); the harness
also requires every test that passed on the unbroken copy to be aimed at by some break, so no test stands
untried. `python3 -I -B cells/ring/gate/tests/breaks.py --list` shows that each break's text is found exactly
once.
