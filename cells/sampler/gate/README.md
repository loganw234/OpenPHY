# The gate of parcel F2: the sampler

This directory is the lead's. Parcel F2 builds what must pass it, may add its own tests under `cells/sampler/`,
and may not change anything here. Drafted by gate-writer GF2 in round 1, revised by GF2R on 2026-12-10 for the
rebuilt budget (`brief-GF-rev.md`), again by GF2R2 the same day after its verifier's report (`brief-GF2R2.md`,
`WF2-report.md`), by GF2R3 after the second verifier's (`brief-GF2R3.md`, `WF2b-report.md`), by GF2R4 after the third's
(`brief-GF2R4.md`, `WF2c-report.md`), by GF2R5 after the fourth's (`brief-GF2R5.md`, `WF2d-report.md`), and by GF2R6 on
2026-12-21, onto that day's shared code and gate A's profile (`brief-cellgates.md`), and once more the same day after two
verifiers' reports (`brief-GF2R6-mends.md`). Whether it is registered,
`gates/parcels.json` says.

Run it from the root of the repository, inside the pinned image (it needs ngspice and the kit):

```
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B cells/sampler/gate/check.py --profile profiles/ihp-sg13g2.json --jobs 4
```

It judges the generator `cells/sampler/generate.py`: `--work DIR` names another directory that holds a `generate.py`
(the default is `cells/sampler`), and `--profile` left out is `profiles/ihp-sg13g2.json`.

Its last line is `GATE F2: PASSED` or `GATE F2: NOT PASSED`; any other last line gives no pass. An error the gate does
not expect ends on a `FAIL    --` line of its own, cut and escaped, then `GATE F2: NOT PASSED`; no traceback is printed.
A command line the gate cannot read (an unknown option, `--draw 1.5`, `--jobs x`) ends the same way, on
`FAIL    --  the command line was refused: ...` and `GATE F2: NOT PASSED`, exit 1 (since GF2R3; before, argparse printed
its usage and exited 2 with no GATE line). Since GF2R4 the same holds for `-h` and `--help` (the gate prints no usage;
its options are the ones this section names), for a prefix of an option (`--dr`, `--tone`; only whole names are taken),
for a number written other than in the ASCII digits 0 to 9 (`1_000`, `+5`, `-5`, full-width or other scripts' digits;
since GF2R5 a digit of another script is refused in the last place too, WF2d-13), and for an option given twice
(`--jobs` too, since GF2R5, WF2d-12); `--jobs 0` ends on `FAIL    --  --jobs takes a whole number of 1 or more`.
`--only 0,1` runs some checks and gives no pass; `--only 0,1,2,3,4,5,6`, every check in the gate's order, is the whole
run and can give a pass (WF2d's row 34). `--jobs N` (default 1) is how many simulators run at once, each with one
thread. `--draw N` repeats a run's drawn quantities (below); a number outside `authority.json` `draw.seed_range` is
refused. A whole run of the passing stub took 246 s inside the gate on aibox with `--jobs 4` (`controls/pass.txt`; other
work was on the machine), and 650 s with `--jobs 1`. What it prints does not depend on `--jobs` but for the seconds on
its last line but one: those two outputs, of the same code on 2026-12-21, are the same under `gates/run`'s masking.

Signals. The gate catches twelve (`check.CAUGHT_SIGNALS`: SIGINT, SIGTERM, SIGHUP, SIGQUIT, SIGUSR1, SIGUSR2, SIGALRM,
SIGXCPU, SIGXFSZ, SIGVTALRM, SIGPROF, SIGPWR). However many of them come, and whenever between the gate's first line and
its last, the gate ends on one `FAIL    --` line that names one of them (of several that come together, not always the
one sent first), then `GATE F2: NOT PASSED`, and by that line the generator and everything it started are dead, but
after a refusal at `check.REAP_WITHIN_S`, which can leave some alive (rule (a), below). From
before the generator is started until the last process of its run is dead a signal is kept and not acted on
(`check.Held`); it ends the wait for the generator at once, and is raised when the processes are dead. No signal is
blocked for this: a blocked signal would stay blocked in the generator, which is started meanwhile. An exception that is
no error, such as KeyboardInterrupt, ends on the same two lines. Held by the class `SeventhRound` and by
`FifthRound.test_a_signal_from_the_generator_ends_on_the_gates_lines` (a generator that signals the gate, its parent,
with each of the twelve). Shown by GF2R6's runs on 2026-12-21 in the image: two signals together at a random moment of a
run of check 0, 40 pairs each of SIGTERM and SIGHUP, SIGHUP and SIGTERM, SIGINT and SIGTERM, and 520 single ones of the
twelve: all 120 pairs and 497 of the single ones ended so, with nothing of the run's alive at the last line, and the
other 23 came as the last line was written or after it. A signal changes nothing once the gate has marked its end
(`SIGNALS["raised"]`); one that comes after its last line is written and before that mark adds a `FAIL    --` line and
`GATE F2: NOT PASSED`, exit 1, even after `GATE F2: PASSED`
(`SeventhRound.test_a_signal_once_raised_is_not_raised_again`). On the code before, 59 of 60 such pairs
ended with a process of the generator's alive after the last line, or with a traceback and no last line. With `--jobs`
above 1 a signal that comes while simulators run is acted on when the decks already given out are done: with `--jobs 2`
and eight decks a verifier's SIGTERM took 101.7 s to end the gate. With `--jobs 1` it ends the running simulator at
once, but one that comes just as a simulator is being started may leave that simulator to run to its end. Every other
way the process can end prints no `GATE F2:` line and gives no pass: see "Ends that print no last line" under what this
gate cannot see.

`profiles/ihp-sg13g2.json` is gate A's profile of record, written by `tools/profile/write_profile.py`. The parcel's
run and the stubs' controls use it alike (since GF2R6; before, the controls used a stand-in kept in this directory).

## The verdict, and the named options

The verdict is at the lane clock of 6 Gb/s: `spec/targets.json` `rates.6g0.line_rate_gbps` over four (decision
D4: four data samplers, each at a quarter of the bit rate), 1.5 GHz, with `pass_lines.F2.resolve_within_ps`
(333.3 ps). The gate refuses to run if the line is not half that clock's period to within
`authority.json` `clock.match_within_ps`. This is the owner's "Hold to 6 if able, settling with 5 if unable"
(PLAN section 5) as the plan's row stands.

Two named options change what is run. Neither is the gate's pass:

- `--settling`: every check at the clock of `rates.5g0` (5.0 / 4 = 1.25 GHz), resolve within half its period
  (400 ps). Every check's line carries `[LOWER: settling line ...]`, and so does the count at the end; its last line is
  `GATE F2: no verdict (--settling, a LOWER line)` when every line is met, `GATE F2: NOT PASSED` otherwise. Whether
  1.5 GHz is out of reach is shown by a parcel's measured attempt that a verifier failed to break (PLAN section 5),
  not by this run.
- `--tone-off`: checks 1, 2, 3, 4 and 5 without the common-mode tone. The lines of these checks carry
  `[TONE OFF: no verdict]`, and the last line is `GATE F2: no verdict (--tone-off)` at best.

Both were run whole on the passing stub at d921f39 (GF2R6, aibox, 2026-12-21 12:08:41 to 12:15:56 -0700,
`--draw 1 --jobs 4`): `--settling` met its 21 lines in 294 s and `--tone-off` its 14 in 106 s; each ended on its
`no verdict` line, with exit 1.

No line can be given on the command line, and the stubs' controls run at the pass lines: there is no lower stub
line. (The first revision had one, `--stub-lines` at 450 ps, chosen after the old stub's figures were seen; it
was removed when the resized passing stub met 333.3 ps. Its one run is in GF2's ledger.)

## The lines, in one place

Every line is judged at the profile's slow corner (`corners.slow`: process section ss, 1.08 V, 125 C). The clock is 1.5
GHz with edges of 66.7 ps in checks 1 and 2 and in 5a's first line; checks 3 and 4 and 5a's second line run on the
stretched clock (the same low phase and edges, a longer high phase: "The checks", below). The 150 mVpp, 120 MHz
common-mode tone is on both inputs in every judged line but 5a's second, which has none: it runs freely in checks 1 and
2 and in 5a's first line, and is held at one phase in checks 3 and 4. The values are `spec/targets.json`
`pass_lines.F2`'s; how each is measured is in the table under "The checks".

| Check | What must hold | Value |
|---|---|---|
| 0a to 0d | the generator runs, and what it starts ends with it or within 2 s of it; the netlist is inside the allow-list; `--mismatch` gives the same circuit with every transistor varying; the declaration; the sampler's transistors follow the profile | refused by name, nothing simulated |
| 1 | both outputs past 0.9 and 0.1 of the supply after the clock's edge, at a differential input of 25 mV and of 50 mV either way (50 and 100 mVpp), at each end of the declared common-mode range, and still there one clock edge before the next edge | within 333.3 ps |
| 2 | the same at an input of 18.71 mV either way | within 333.3 ps |
| 3 | \|mean\| + 3 x (the 95 percent upper bound of sigma) of the offset of 40 mismatch instances, at each of four held phases of the tone | inside 45 mV |
| 4 | the response to a 3 GHz sine relative to DC, at each of the four phases | at least 0.7071 |
| 5a | the gate's own control: an input far below the smallest is not resolved in time on this sampler, and is resolved later, about when its measured neighbours on the sampler's own ladder were | below, "What 5a shows" |

Printed and not judged (`report` lines): the final input, the balance point and the memory of the last bit, the
regeneration ladder and time constant, the point figure of the offset and its move with the tone, the aperture, power,
kickback; noise is not run (check 6). No line holds the size, the power or the load the sampler puts on its clock.

## What the parcel must provide

- `cells/sampler/generate.py`, run as `python3 -I -B cells/sampler/generate.py --profile PATH --out DIR [--mismatch]`.
  It must write exactly two files into DIR and nothing else there: `sampler.spice` and `sampler.json`. It is given 120
  s, and what it starts may outlive it by 2 s (`interface.left_to_end_s`; since GF2R6's mends): a pool of worker
  processes is taken, and so is shared memory made and removed, though Python's own helpers for both (the resource
  tracker, the fork server) end a moment after the generator does. The gate goes on as soon as nothing is left; a
  process still alive after the 2 s is killed, and the netlist refused with its number
  (`SeventhRound.test_the_helpers_of_pythons_own_modules_are_taken`,
  `SeventhRound.test_a_process_that_ends_by_itself_within_its_time_is_taken`; by GF2R6 on 2026-12-21 in the image, 15
  runs each: a pool started by `spawn`, one by `forkserver`, and shared memory, all taken; a sleeper in a session of its
  own, a stopped process, and a chain of 20 sessions that ends in a sleeper, all refused by name). Its standard output
  and error go to a file beside DIR (`DIR.stdout.txt`), kept for a reader and never read for a result; the file's size
  is not bounded (a generator can fill the disk with it within its 120 s, and the gate then ends on an error of its
  own). It must exit with 0, or the netlist is refused by name, naming that file and the exit code, or the signal that
  ended the generator (`FifthRound.test_the_generator_runs_in_its_own_session_and_its_exit_code_is_held`,
  `WhatNoTestHeld.test_a_generator_ended_by_a_signal_of_its_own_is_refused_and_the_signal_named`). The two files must be
  regular files: a FIFO, a socket, a directory, a link, or a file the gate cannot read is refused by name, not opened
  (`check.regular_open`: looked at without following a link, opened with O_NOFOLLOW and O_NONBLOCK, and looked at again
  once open; `FifthRound.test_sampler_spice_that_is_no_regular_file_is_refused_by_name`,
  `WhatNoTestHeld.test_sampler_json_that_is_no_regular_file_is_refused_by_name`). So is a profile that is no regular
  file (`FifthRound.test_a_profile_that_is_no_regular_file_is_refused`). While the gate runs, leave its own directory,
  `spec/`, `sim/` and the tree's top alone: a `touch`, a file saved there, or a backup that makes hard links to the
  files ends the run NOT PASSED (below, "The generator").
- `sampler.spice`: subcircuits only (the allow-list below), the last named `sampler` with the pins
  `inp inn clk outp outn vdd vss`, in that order. With `--mismatch` it must be the same circuit with `mm_ok=1` on
  every transistor; without it, any `mm_ok`.
- `sampler.json`, exactly these entries (and `note` if wanted):
  `subckt` (`"sampler"`), `pins` (the list above), `supply` (`"core_v"`), `input_common_mode_v` (`[lo, hi]` in V,
  inside 0 and the slow corner's supply: the range of the input's mean common mode; the tone rides on it, so the
  instantaneous common mode reaches 75 mV beyond each end), `clock` (`{"low_v": 0, "high_v": "supply",
  "samples_on": "rise", "edge_ps_designed_for": N}`), `output_polarity` (`"outp high when inp is above inn"`).
- Behaviour: the decision is taken at the clock's rising edge; both outputs then go to full logic levels (outp high
  for inp above inn) and hold the decision until the next rising edge's decision is made (held: checks 1, 2 and 5a
  read both outputs a second time just before the next edge begins). Each output drives four of
  the profile's reference inverter (on SG13G2, sg13g2_inv_1, written as its two transistors, on a supply of its own).
- Sizes from the profile: no dimension may be a constant typed for one kit. The gate holds the least of this (check 0d):
  with both gate delays (and the chain delays, where the profile has them) doubled, the sampler as it is laid out must
  not hold the same transistors. They are counted by model, width, length and number of fingers (`check.laid_out`): a
  subcircuit's as often as it stands in the sampler, one with `m` copies as `m`, a size by its value (`0.5u`, `500n` and
  `5e-7` are one size, and an absent `m` or `ng` is 1). So a sampler of equal unit cells whose number follows the profile
  is taken, and one in which only the names of instances or subcircuits change, or the spelling of a size, is refused
  (since GF2R6's mends; until then the lines of the definitions were compared by their names, which did the opposite of
  both; `SeventhRound.test_0d_counts_the_sampler_as_laid_out_and_by_value`,
  `SixthRound.test_a_size_spelled_another_way_is_no_change_of_size`,
  `SixthRound.test_0d_refuses_sizes_that_only_change_their_spelling`). A gate delay should be taken from the profile's
  `chain_delay_ps` (gate A's measured chain; 111.63 ps at the slow corner of `profiles/ihp-sg13g2.json`).
- What the profile does not hold. `profiles/ihp-sg13g2.json` gives the corners, the core supply, the gate and chain
  delays, the metals and the names of the two low-voltage transistor models (`devices.inverter_nmos` and
  `inverter_pmos`). It gives no minimum length, no minimum width and no threshold-mismatch coefficient. A generator
  that needs one reads it from a data file of its own under `cells/sampler/`, each figure with its source in the kit;
  it does not read this directory (the stubs' three figures are in `authority.json` `stub_devices`, for the stubs).

## The allow-list, and what the gate does so that the parcel cannot speak in its voice

The parcel's netlist and generator run inside the gate's own tool runs, so the gate assumes they could print,
write files, or set what a file can set (lead.md, 2026-12-09 22:15).

- The netlist may hold only: comment lines (`*`), continuation lines (`+`), `.subckt NAME pins...` and `.ends`, one
  subcircuit after another; and inside them two kinds of line. An `X` line that names a transistor (`sg13_lv_nmos`,
  `sg13_lv_pmos`, `sg13_hv_nmos`, `sg13_hv_pmos`) gives its four nodes, the model, and parameters of the form
  `name=number` and nothing else. An `X` line that names a subcircuit defined earlier in the file gives one node for
  each of its pins and the subcircuit's name, and nothing more: a subcircuit takes no parameter, neither where it is
  used nor on its `.subckt` line. A `C` line is `Cname node node number`. Refused by name: every other card (`.control`,
  `.include`, `.lib`, `.option`, `.param`, `.global`, `.meas`, `.print`, `.save`, `.ic`, `.nodeset`, `.end`, `.model`,
  `.func`, ...), every other device letter (all sources, `B`, `E`, `F`, `G`, `H`, `R`, `L`, `D`, `M`, ...), the global
  node `0` or `gnd`, braces or expressions in a parameter, a line outside a subcircuit. Names are letters, digits and
  `_` only (a node called `net.1` is refused), and no name of the parcel's, of a subcircuit, a pin, a node, an element
  or a parameter, may begin with `g_`: those are the gate's own measurements' names. `netlist.py` holds the list whole,
  and `WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words` holds one case for every refusal in it.
- Read as ngspice reads it, or refused. Wherever ngspice's reading of the text could differ from the gate's, the
  line is refused by name: a line that begins with a blank; `;`, `$` or `//` anywhere outside a whole-line comment,
  continuation lines included; a continuation that does not directly follow the line it continues; a backslash
  anywhere; any character but printable ASCII, space and tab; a carriage return; `.ends` with more than a name after
  it; a token that ngspice reads specially (`params:`, a dotted name). Case does not matter to either reader.
  `tests/test_gate_f2.py` (class `ReadAsNgspiceReads`) holds one test for each.
- The simulator is never given the parcel's text. The gate writes the netlist again from what its reader took and
  puts that in every deck, so a line the reader did not understand cannot reach ngspice.
- The gate writes everything else in every deck: the kit's model lines and the corner (through `sim/spice.py`), the
  supplies, the clock, the inputs and the tone, the loads, the searches, every measurement, and its own `.control`
  block with `set num_threads=1` (no `run` in it: `sim/spice.py` runs ngspice with `-b`, and a `run` there prints
  every measurement twice).
- Every measurement the gate asks for is named `g_...`. `netlist.measures()` reads the log: a name asked for must
  appear once; a second line for a name, a name not asked for, a missing one, a `g_...=` line in any other form, or
  a value that is not a number (`nan`) is a refusal, and the check that needed the deck fails by name.
- The rule (a)(b)(c) (the lead, 2026-12-10). (a) Before the parcel's generator first runs, the gate has read
  `spec/targets.json`, `authority.json` and the profile, has written and read its second profile, and has hashed the
  kit's ngspice directory, which it hashes again after the last simulation. Each generator run is its own session, with
  no standard input, its standard output and error going to a file the gate never reads (a pipe the gate read until
  GF2R4). The gate is the subreaper of the generator's orphans (Linux `PR_SET_CHILD_SUBREAPER`): a process whose parent
  ends becomes the gate's child, never init's. How a run of the generator ends. Once it has exited, what it started has
  2 s to end by itself; the gate looks again and again, and goes on as soon as a look finds nothing (`check.let_end`).
  Then, or at once when the generator's 120 s are over or a signal has come, the gate kills the generator's session while
  the generator is not yet collected, and, by its number, every process that appeared while it ran and descends from the
  gate (found in `/proc`, those that left the session too; a PID taken again by a new process counts as new, by its start
  time), and goes on looking and killing until one
  look lists no such process at all, with no bound in rounds (`check.end_processes`, since GF2R5). Whose a process is,
  its line of parents says (`check.from_the_gate`, since GF2R6): `gates/run --controls --jobs N` runs several gates in
  one container, and until then this gate killed the other gates' processes that started meanwhile and refused the
  parcel for them. A process whose line leads elsewhere is left alone
  (`SixthRound.test_a_process_that_is_not_the_generators_is_left_alone`); one whose line was cut by a process ending
  while it was read is looked at again. Where the system would not make the gate the subreaper, every new process
  counts, as before. Each look comes before that round's kills, so every process found is named. A process stopped (T)
  or traced (t) counts as alive; a zombie or one that ended between the listing and its read counts as not alive but
  keeps the gate looking, since it may have forked a child the listing came too early to show, and a zombie of the
  gate's own is collected. A process alive after the 2 s is named and the netlist refused, as is a run stopped at the
  time limit and a generator that exits other than with 0. If something still keeps the gate looking after
  `check.REAP_WITHIN_S` (30 s), the netlist is refused by name, and nothing after it is judged; the line says which it
  was, naming up to five of each: processes still alive, processes whose line of parents was never read whole, or
  processes that ended and were not collected by their parent. Every one of these times, and the 120 s, is by a clock
  nobody can set (`time.monotonic`). So no process of the generator's is alive when the gate goes on, however its run
  ended, but after that refusal, which kills nothing more and can leave some alive; and the gate has looked for itself
  (`FourthRound.test_no_process_of_the_generator_outlives_it`, Linux only: a grandchild left on exit, on a signal, at
  the time limit, and one in a session of its own; since GF2R5
  `FifthRound.test_no_process_of_the_generator_is_alive_when_the_gate_goes_on`: a process stopped (T), woken in run 2 if
  it were left, a zombie under a live parent, chains of 1, 49, 50, 51 and 300 new sessions each forking the next and
  ending, a tree of 3 x 3 x 3; `test_a_traced_process_is_found`,
  `test_a_pid_taken_again_is_looked_at_and_one_kept_is_not`, `test_an_orphan_of_the_generator_becomes_the_gates_child`,
  `test_a_process_that_ended_between_two_looks_keeps_the_gate_looking`, `test_looking_stops_at_its_time_by_name`,
  `test_a_process_still_alive_past_the_time_is_a_refusal_of_the_generator`; and with signals at any moment
  `SeventhRound.test_two_signals_at_any_moment_of_the_generators_run_leave_nothing_of_it_alive`). What this cannot see:
  a generator's processes that fork faster than the gate looks can keep ahead of it, and then the run is refused by name
  at 30 s, never passed; what the generator leaves that is not a process (a shared-memory segment, a message queue, a
  timer, a file outside its output directory) is not looked for; a PID that wraps round the whole table during one look
  could hide a process from that look; and what a process wrote before it was killed stays written (below, the
  generator's writes to processes above the gate, through `/proc/<pid>/fd/1`). (b) Every line, on standard output or
  standard error, goes through `out()`, which writes any character that is not printable as an escape; a refusal message
  is cut to 400 characters. (c) On Linux, before the generator first runs, `prctl(PR_SET_DUMPABLE, 0)` must return 0 or
  the gate stops.
- Every Python process the gate starts is `python3 -I -B` (`check.PY`; `tests` class `Children` reads the command).
- `stubs/fail_speaks` writes the passing circuit with `.meas tran g_b0 param='0'` and `.print` inside the
  subcircuit. It is refused at 0a and nothing is simulated.

## The lines, read whole

`spec/targets.json` `pass_lines.F2` is read once, whole (`check.line_faults`). The keys the gate knows are, as
numbers above 0: `smallest_input_mv_pp`, `resolve_within_ps`, `offset_three_sigma_inside_mv`,
`metastability_final_input_max_mv`, `metastability_error_ratio`, `input_passes_ghz`; as a table:
`common_mode_tone_line` (`tone_mhz`, `tone_mv_pp`, `differential_eye_mv_pp` by rate, which must have the entry
`authority.json` `tone.eye_rate` names); as texts: `about` and the six notes; and `rests_on`, which must give a
reason for every line. A key absent, of the wrong shape (a text, a boolean, NaN, a negative number), or unknown, a
line without its reason, or a reason for a line the gate does not know, ends the gate on a `FAIL    --` line naming
the key, before anything is run. The clocks are read from `rates` the same way.

`authority.json` must hold every entry the code reads (`check.AUTH_KEYS`); a file without one is refused by name
before anything is run. Since GF2R3 each entry is also held to its kind and a range (`check.AUTH_RANGES`, a reason
for each end beside it), and a few to one another (the ladder's inputs distinct and at least `fit_min_points` of
them; `edge_of_search_mv` below `reach_mv`; `kickback.from_cycle` below `kickback.cycles`; `offset.seed_count`
times `offset.instances_per_seed` equal to 40, the only count the table of chi-squared beside it holds
(`chi2_0p05_39`, 39 degrees of freedom; 1 x 40 is taken: one deck of 40 instances, each drawing its own mismatch,
and check 3 holds that all 40 differ); `tone.locked_phases_deg` at least four phases, all different, and since GF2R5 spread round the circle, the
largest gap between neighbours, across 360 deg too, at most 90 deg; since GF2R5 each rate's `tone.offsets_deg` at
least four offsets, all different; `regeneration`'s balance search reaching past the offset line, below, and what it can
still be off by after its last step below `control_below_smallest.floor_v` (since GF2R6's mends);
`bandwidth.edge_of_search_mv` below what check 4's search can reach (since GF2R6's mends); and the
rates `clock.verdict_rate` and `settling.rate` each named in `spec/targets.json` `rates` and in `tone.offsets_deg`,
or the gate ends on a `FAIL    --` line before anything is run). GF2R3 also
held the valid low level below the valid high; their ranges ((0, 0.4] and [0.6, 1)) cannot meet, so that
relation could never fire, and GF2R4 took it out (`FourthRound.test_the_valid_levels_cannot_meet` holds the two
ranges apart). A value outside ends the gate on `FAIL    --  authority.json KEY is VALUE: it must be ...`
before anything is run. So `seed_count` 0 is named, not a division by zero; and a test (`Authority.test_a_whole_run_reads_nothing_outside_the_list`) records every
entry a whole run reads, under each named option, and fails if one is not on the list.

Every judged figure goes through one test for finiteness (`check.finite`), which prints a FAIL naming the figure.

## The common-mode tone

`pass_lines.F2.common_mode_tone_line` (PLAN section 12, A4): the sampler meets its lines with PCI Express's
common-mode tone on its inputs, 150 mVpp at 120 MHz, at the stressed eye's differential height, the tone's phase
against the sampling clock swept or argued worst. What the gate does:

- The tone is the same sine on both pins (`bench.tone_expr`), so it is common mode and the difference does not
  carry it. It is applied at the sampler's pins at its full 150 mVpp: what a front end between the receiver's pins
  and the sampler would make of it (attenuation, or conversion to a difference) is held by no line
  (`limits_of_this_budget.common_mode_at_pins`), and the gate does not model it.
- Checks 1 and 2 and the control 5a: the tone runs freely against the clock, from several phase offsets
  (`tone.offsets_deg` for the clock's rate, plus a base drawn for each run). The gate computes the tone's phase at
  every small-input sampling edge and holds the largest gap between them, per sign, to `tone.phase_gap_max_deg`
  (30 deg): at 1.5 GHz the four offsets leave at most 25.2 deg, at 1.25 GHz (`--settling`) the six leave 18.2
  deg (four there left 41.8 deg; the count per rate was chosen after the gate's own check showed that,
  `tone.offsets_note`). A peak that falls between two of them is met at no less than cos(15 deg) = 0.966 of its
  height.
- Check 3 (offset): a 16-edge search cannot follow a tone that moves between its edges, so each search holds the
  tone at one phase at every edge: within each clock period the common mode is the tone as it runs through that
  edge, and it starts again at the same phase in the middle of each low phase, while the sampler is in reset. Four
  phases are run: the two extremes of the tone's value (90 and 270 deg) and of its slope (0 and 180 deg). This is
  argued, not swept: over the few hundred ps in which a decision is taken the tone moves through at most about 15
  degrees, so the sampler sees a common mode and its slope, and these four are the ends of both. The restart in
  mid-low is a step of the common mode while the sampler is in reset: up to 77.3 mV at the slope phases (0 and
  180 deg) and 42.5 mV at the value phases, on the stretched clock whose period carries 72 deg of the tone (WF2's
  figure, rechecked by GF2R2 from `bench.search_input`: the window runs from 7.2 deg before the edge to 64.8 deg
  after it). It is a step no real tone makes; a sampler that does not recover from it within the low phase is
  penalised by the stimulus, and one whose offset it moves is measured with it.
- "At the stressed eye's differential height" is read two ways, and the gate runs both: check 1 is run at the
  smallest input of the contract (`smallest_input_mv_pp`, 50 mVpp), which is the harder, and at the stressed eye's
  height for the rate (`differential_eye_mv_pp."5"`, 100 mVpp), which is what the file's words say. The rate is 5
  Gb/s, the first rate, at the 6 Gb/s clock as at the settling clock: there is no 6 Gb/s entry (`tone.eye_rate_note`;
  GF2R's reading, the lead's to overrule).
- Check 4 (the input passes 3 GHz) carries the tone as check 3 does, held at each of the four phases, one deck and
  one line for each (the lead's ruling of 2026-12-10 on `rests_on.common_mode_tone_line`, "every F2 line met with it
  on"; the owner's to overrule). Measured by GF2R3 on aibox, `--only 4 --jobs 1 --draw 1` on the passing stub: 87 s
  with the tone against 23 s with `--tone-off` (the generator's three runs included in both); its decks are twice as long
  since GF2R6.

## The checks

The slow corner is the profile's `corners.slow` (on SG13G2 the process section `ss`, with the worst-case resistor
and capacitor sections, the lead's pairing in `sim/kits.py`; 1.08 V; 125 C). The clock is 1.5 GHz with the ideal
phase source's edge, a tenth of the period (66.7 ps), from 0 to the supply. A "stretched" clock has the same low
phase and edges and a high phase four half-periods long: a slow decision can finish on it, and until it does the
circuit cannot tell it from the 1.5 GHz clock. Inputs in checks 1 and 2 are absolute (from zero difference), so the
sampler's own balance point and memory count against it. The regeneration ladder and the control 5a are not: they
are placed about the sampler's own balance point, found by check 2's balance search (below).

| Check | What the gate does | Line |
|---|---|---|
| 0a-0d | Runs the generator three times (nominal, `--mismatch`, and a second profile with both gate delays doubled); the allow-list; the same circuit with every transistor at `mm_ok=1`; the declaration; the transistors of the sampler as laid out change with the profile. | Refusal by name; nothing is simulated after a refusal. |
| 1 | At each end of the declared common-mode range, with the tone at each offset: 16 cycles at the gate's clock, `+400 mV, -small, -400 mV, +small`, four times (each small input after a full-swing decision the other way), for small = 25 mV (the contract) and 50 mV (the stressed eye). Every cycle's outputs at the deadline must be on the right side of 0.9 and 0.1 of the supply, and again one edge time (66.7 ps) before the next rising edge's mid-crossing, so the decision holds to the next edge (`resolve.hold_read_edges_before_next`, added by GF2R2; since GF2R5 the gate stops by name before anything is run if the settings put that read at or before the deadline, `FifthRound.test_the_hold_read_must_come_after_the_deadline`); the slowest time to both outputs past those levels is printed. One line per end and size; one line for the tone's phase gap. | `resolve_within_ps` 333.3 ps; `smallest_input_mv_pp` 50; `common_mode_tone_line`; `authority.json` `tone.phase_gap_max_deg`. |
| 2 | The metastability line: check 1's pattern, with the tone at each offset, at an input of `metastability_final_input_max_mv` (18.71 mV) at each end of the range; every cycle must be valid at the deadline and held to the next edge, as in check 1, so the final input (the smallest input still resolved in time) is at most the line. The final input itself is reported, found between the line's input and the smallest with resolve time linear in the logarithm of the input (or marked extrapolated). Also reported: the balance point and memory, and the regeneration time constant from a ladder of 3.2 to 0.2 mV on the stretched clock with no tone (fit `t = a - tau ln(d + e)`). The balance point is found by one deck (`f2_balance`: stretched clock, no tone, middle of the range, one transient of 49 stretched cycles): for each sign, after a full-swing decision the other way, the input changing when check 1's, the ladder's and 5a's do (since GF2R6), a search of 24 steps from 64 mV, each 0.6 of the last (it reaches just under 64 mV; the last step is 0.20 uV, and what it can still be off by, 0.30 uV, is held below `floor_v`; 18 steps, the last of 4.33 uV, until GF2R6's mends). The ladder is placed about it, each side's inputs that side's balance point plus or minus the ladder's, and each ladder cycle is asked for the decision it must take there, not for its sign against zero (GF2R5, the lead's ruling A). A balance point at or beyond the offset line, 45 mV, of either sign places neither the ladder nor 5a: it is a FAIL of 5a by name (a `report 2` line when 5 is not run), and no fit is made. | `metastability_final_input_max_mv` 18.71 mV within `resolve_within_ps`. |
| 3 | Offset under mismatch: 40 instances (two decks of 20, seeds drawn, section `ss_mismatch`, every transistor `mm_ok=1`), each finding its balance point by a search inside one transient on the stretched clock (16 steps from 128 mV), at each of the four held tone phases. The gate holds \|mean\| + 3 x (the 95 percent upper bound of sigma, 1.232 s for 40) inside the line at each phase, and that all 40 differ; it reports the largest move of one instance across the phases. | `offset_three_sigma_inside_mv` 45 mV. |
| 4 | The input passes 3 GHz, with the tone held at each of the four phases of check 3 (one deck each, `f2_bandwidth_tone000` to `_tone270`): a 10 mV sine at 3 GHz at four phases to the clock edge, and one instance without it; each finds its balance point on the stretched clock (a whole number of the sine's periods), every test edge after one full-swing decision, the same way in all five (since GF2R6: before, the search's own last decision moved the point, by as much as the sampler remembers). The amplitude of the balance point's movement over the four phases, against 10 mV, is the response at 3 GHz relative to DC; each tone phase must meet the line, and the line says so when a point lies at the end of the search. The aperture is reported at the worst tone phase. | `input_passes_ghz` 3; at least `bandwidth.minus_3db` 0.7071. |
| 5a | The row's control "an input below the stated smallest must fail", inside the gate. Of one side, the worse (the side whose fit has the larger tau; the positive on a tie): its fit, its balance point and its sign. A fit with tau not above 0 (a flat ladder) is a FAIL by name. The input is the one that side's fit, as fitted (its balance term e included), says resolves `taus_after_line` (1) tau after the line: d_c = exp((a - t_d - tau)/tau) - e. Two fallbacks, each named in the line: if d_c is at or below 0 (e at or above the input plus term the fit places there), the fit places no input, and the control takes `fallback_of_smallest` (0.5) of the smallest; if d_c is at or above the smallest, the same. An input below `floor_v` is a FAIL by name; a negative input never reaches that test. Check 1's pattern with the tone at each offset at the middle of the range, its small inputs at both sides' own balance points moved by d_c the right way (`control_values`: +400 mV, x_n - d_c, -400 mV, x_p + d_c; the side chosen above sets d_c only), and each cycle is asked for the decision it must take about its own side's balance point (`control_signs`: +, -, -, + in each four), not for its sign against zero (since GF2R5; before, a cycle at x_p + d_c with x_p below -d_c was asked for a negative decision). On the gate's clock this shows only that check 1 fails (the lead's ruling, GF2R4): of the n cycles, k (at least 1) not valid the right way at the deadline; of those, how many completed both crossings later within the period and how many had not by the next edge, printed with the counts (`check.control_cycles`); "every one of the n small-input cycles is not valid at the line" is printed only when every one is (since GF2R5; before, the words were "is late", said also of cycles that had not crossed at all, and were printed at one short of every one, WF2d-2). A cycle still showing the previous cycle's decision, inside the valid levels or short of them, has not moved yet and is counted, not failed. Each of these is a FAIL of 5a by name: a cycle fully the wrong way (at either read), the wrong way of the decision it must take about its side's balance point, after a cycle that was itself not valid (a wrong decision; in check 1's pattern the cycle before a small cycle is a full-swing one, which is a FAIL by name of its own when not valid, so this fault is named beside that one and never decides alone, WF2d's F1); both crossings in time, the later at or before the deadline (WF2d-1 and WF2d-4), and then not valid at the deadline (made in time and not held); both crossings after the deadline and at or before the hold read, and then not valid the right way at the hold read (crossed late and not held, since GF2R5); valid at the deadline and not held to the next edge; a crossing missing though the decision was valid at the deadline or stands before the next edge; a crossing not a finite number or before its own edge; a read absent or not a finite number, at the deadline or before the next edge, whenever it is read; a full-swing cycle not valid. Whether the input decides late rather than never is the stretched clock's line, next. On the stretched clock, no tone, the same input on that side must resolve between the measured times of that side's nearest inputs above and below it (the ladder's five, and the smallest input run beside it), each end widened by a quarter of the fit's tau, or, when no input below it resolved, no earlier than the early end (since GF2R6; before, within a quarter of tau of the fit's prediction), and after the line (since GF2R5, in every case, the two fallbacks included: an input that resolves in time is no control of an input that must fail, whatever the fit says); its lateness against the smallest input is printed. Two report lines give what the fit predicts, at the control's input and at the smallest, against the measured times; no line holds the fit. | `authority.json` `control_below_smallest`. |
| 6 | Reported, no line: power at the gate's clock with the tone (mean current from the sampler's own supply over check 1's pattern); kickback (each input through 50 ohm and through 1 kohm, no tone, the largest differential and common-mode excursion of the pins from the source); noise, not run (ngspice-47's noise analysis needs an operating point a clocked comparator has not; its transient noise is experimental, FINDINGS 5). This departs from PLAN.md's row for F2, which says noise is reported with no pass line: the gate reports only that it was not run. | none |

The row's other control, "a stub with half the regeneration gain must fail", is `stubs/fail_half_gain`.

What 5a shows, and what it does not. Its first line shows that check 1 fails on this sampler at an input that the worse
side's fit places, and how many cycles are not valid in time; its second line, on the stretched clock, that the same
input then resolves, after the line, and about as late as the inputs next to it did. It does not show that check 1 fails
by a late decision rather than by none: two reads per cycle cannot tell those apart; it does not show where check 1
starts to fail, nor anything of the better side. Its input is far below the smallest: on the passing stub's kept run it
is 1.635 mV, about a fifteenth of the 25 mV (`controls/pass.txt`). So 5a shows that check 1 can fail at all on this
sampler; it does not show that check 1 starts to fail just below the line. The fit it rests on is good only near the
ladder's own inputs (3.2 to 0.2 mV): on the passing stub it predicts 123.0 ps at the smallest input against 273.0 ps
measured (5a's report line; WF2 found the same on the first revision's kept run), and it fits its own ladder with an rms
residual of 41.92 ps (`controls/pass.txt`). No line holds the fit (since GF2R6). Until then 5a's second line held the
control within a quarter of tau of the fit's prediction, and that could fail an honest sampler for the fit's own error:
the ladder is not a straight line in the logarithm of the input (it steps between 0.8 and 0.4 mV). The passing stub with
everything but its resets and keepers 1.5 times as wide passes this gate whole, and its control resolves 39.7 ps from
what the fit predicts, where the old rule's band was 32.2 (GF2R6, aibox, 2026-12-21, `--draw 1`;
`FourthRound.test_5a_takes_a_ladder_that_is_not_straight`). The rule was changed after such a result was seen (the stub
with its latch pairs 1.5 times as wide, 29.0 ps against 28.9, before the balance search was mended; with the mended
search that one is inside the old band too). With this rule and the finer search, seven sizings of the passing stub pass
checks 0, 1, 2 and 5a (GF2R6's run of twelve at d921f39, 2026-12-21 19:46:32 to 19:54:50 +0100, aibox,
`--only 1,2,5 --draw 1`): the stub itself; its input pair, its tail, or both, twice as wide; its latch pairs or its
first inverters 1.5 times as wide; and everything but the resets and the keepers 1.5 times as wide. Their controls
resolve 9.0 to 113.3 ps before the time the fit predicts, and the old band would have failed two of the seven: the last
named, and the first inverters, 113.3 ps against 61.6. Of the other five, the three with an offset are below; with the
input pair and the tail three times as wide the stub fails check 2 and passes 5a; with its reset transistors half as
wide it fails checks 1 and 2, and 5a for want of a fit. Three were run whole at the same commit (19:55:13 to 20:08:25
+0100) and end `GATE F2: PASSED`, 21 of 21: the pair and the tail twice as wide, the latch pairs, and everything but the
resets and the keepers. Under the old rule and the search of that day the first two failed on 5a alone.

The ladder and 5a about the balance point, measured (GF2R5, the lead's ruling A; aibox, in the image, 2026-12-11 13:22
to 13:35 +0100, `--only 1,5 --draw 1 --jobs 1`, 40 to 70 s each). Stand-ins: the passing stub with its `in1` or its
`in2` transistor wider by 1.2, 4, 13, 45, 60, 80 and 100 percent. Their balance points (after a negative / a positive
decision) ran from -0.71 / -1.41 mV to -36.67 / -37.51 mV on the one side and the same mirrored on the other; at each of
those the ladder resolved, a fit was made, and both lines of 5a passed (by the rule of that day), the stretched line
435.4 to 441.5 ps (after the line). Check 1 passed through 13 percent (balance points near 10.5 mV) and failed at 45
percent and beyond (30 mV and more), as an offset that large must. At 80 percent (-44.50 / -45.52 mV, and mirrored) and
100 percent (-51.05 / -52.38 mV) the balance point lies at or beyond the line and 5a is a FAIL by name, with no ladder
run. The passing stub itself: +0.376 / -0.376 mV (0.347 until GF2R6 moved the search's input to the ladder's time).
GF2R6 ran the range between on 2026-12-21, on the real profile and the final rules (`--only 1,2,5 --draw 1`): `in1`
wider by 65 and 75 percent and `in2` by 70, balance points -38.75 / -39.81, -42.66 / -43.84 and +41.87 / +40.75 mV; both
lines of 5a passed at all three, the stretched line 434.7 to 436.5 ps, and checks 1 and 2 failed at all three (the run
of twelve named above). So the ladder and 5a are placed and judged from 0 to 43.8 mV, and a point at or beyond 45 mV is
a FAIL by name; between 43.84 and 44.5 mV nothing was run. Every sampler that this file says passes is a sizing of one
circuit, the passing stub's. Of other kinds, four with a NAND pair as the output latch (GF2R6, 2026-12-21, checks 1, 2
and 5 of the code before its change to 5a) and a verifier's ten (six double-tail, four with a p-type input pair) were
run, and every one failed check 1 by its own design: no honest sampler of another kind has been seen to pass this gate.

The edge sampler has no metastability line (`pass_lines.F2.edge_sampler_note`): the line of check 2 is the data
sampler's. The cell is the same; the gate prints that the line stands for a ratio of `metastability_error_ratio`
by the lead's conversion (`metastability_note`), and holds only the figure.

What "the input passes 3 GHz" means here, and the other readings: (a) the gate's: the decision's response to a sine
at 3 GHz relative to DC, no more than 3 dB down; (b) the bandwidth of a tracking input network, which a StrongARM
does not have; (c) an aperture time, printed from the same measurement as the width of a rectangular window with
the same loss; (d) a 3 GHz sine of the smallest amplitude resolved in time at its crest, which (a) and check 1
together imply and the gate does not run.

## The gate's own lines and counts

Besides `pass_lines.F2`, these entries of `authority.json` are read by the code (`check.AUTH_KEYS`, every one
required: a file without one is refused by name). Each has its reason in `authority.json`. A test
(`Readme.test_the_readme_lists_every_entry_and_no_other`) holds this list to `AUTH_KEYS` both ways.

- `interface.generator_timeout_s`: 120 s for each run of the parcel's generator.
- `interface.left_to_end_s`: 2 s, how long what the generator started may outlive it before the gate kills it and
  refuses the netlist.
- `netlist_rules.transistor_models`: the four SG13G2 transistor models the allow-list admits.
- `clock.verdict_rate`: `6g0`, the rate whose lane clock (line rate over four) is the verdict's clock.
- `clock.bit_periods_per_clock_period`: 4 (decision D4).
- `clock.match_within_ps`: 0.1 ps, how near half the clock's period the resolve line must be.
- `clock.stretched.high_in_half_periods`: 4, the stretched clock's high phase.
- `settling.rate`: `5g0`, the clock of `--settling` (a LOWER line, never a verdict).
- `tone.eye_rate`: `5`, the entry of `differential_eye_mv_pp` that gives check 1's second input.
- `tone.offsets_deg.6g0`: four phase offsets of the free tone at 1.5 GHz (chosen after a run was seen; the figures in `tone.offsets_note`).
- `tone.offsets_deg.5g0`: six at 1.25 GHz (the same).
- `tone.phase_gap_max_deg`: 30 deg, the largest gap allowed between the tone's phases at the small inputs' edges.
- `tone.locked_phases_deg`: the four held phases of checks 3 and 4.
- `resolve.valid_high_of_supply`: 0.9 of the supply.
- `resolve.valid_low_of_supply`: 0.1 of the supply.
- `resolve.load.count`: four reference inverters on each output.
- `resolve.load.n_w_um`: 0.74 um.
- `resolve.load.n_l_um`: 0.13 um.
- `resolve.load.p_w_um`: 1.12 um.
- `resolve.load.p_l_um`: 0.13 um.
- `resolve.full_swing_v`: 0.4 V, the full-swing input between the small ones.
- `resolve.repeats`: 4 repeats of check 1's four-cycle pattern.
- `resolve.input_step_ps`: 20 ps, how long the input takes to change, from the middle of each low phase.
- `resolve.hold_read_edges_before_next`: 1 edge time; when the decision is read the second time (added by GF2R2).
- `regeneration.ladder_mv`: 3.2 to 0.2 mV, the ladder the fit is made from.
- `regeneration.fit_grid_steps`: 400.
- `regeneration.fit_grid_reach`: 0.9 of the smallest ladder input, the reach of the fit's balance term.
- `regeneration.fit_min_points`: 3.
- `regeneration.balance_reach_mv`: 64 mV (8 mV until GF2R5): the search must reach past the offset line, 45 mV.
- `regeneration.balance_ratio`: 0.6; 0.5 or more (since GF2R6's second mends: below 0.5 a step can pass over points
  that no later step comes back to, and the search can be off by more than the guard on `floor_v` holds).
- `regeneration.balance_steps`: 24 (18 until GF2R6's mends); after the last step the search can be off by 0.30 uV, which
  must be below `floor_v`.
- `offset.reach_mv`: 128 mV.
- `offset.ratio`: 0.6.
- `offset.steps`: 16.
- `offset.edge_of_search_mv`: 120 mV; beyond it an instance counts at the reach and check 3 fails.
- `offset.seed_count`: 2.
- `offset.instances_per_seed`: 20.
- `offset.chi2_p`: 0.05; `chi2_z` must be its normal quantile (checked since GF2R2).
- `offset.chi2_z`: -1.6449.
- `offset.chi2_0p05_39`: 25.695, the table value the formula must match.
- `offset.chi2_match_within`: 0.01 (relative).
- `offset.same_within_mv`: 1e-6 mV; two instances no further apart than this are the same, and check 3 fails: a distance between two offsets, not a rounding step (a `round(x, 6)` in the code until GF2R2, rounding steps until GF2R3).
- `bandwidth.amplitude_mv`: 10 mV.
- `bandwidth.phases`: 4.
- `bandwidth.whole_periods_within`: 1e-9.
- `bandwidth.minus_3db`: 0.7071.
- `bandwidth.reach_mv`: 64 mV, the reach of check 4's search, past the offset line and the sine together (16 mV until GF2R6).
- `bandwidth.ratio`: its ratio.
- `bandwidth.steps`: its steps.
- `bandwidth.edge_of_search_mv`: 63 mV; check 4's line says how many of its points lie beyond it, at the end of the
  search. It moves no verdict.
- `control_below_smallest.agree_within`: 0.25 of tau, how far outside its two measured neighbours' times 5a's control may resolve.
- `control_below_smallest.floor_v`: 2 uV, the smallest control input the gate places.
- `control_below_smallest.taus_after_line`: 1 (in the code until GF2R2).
- `control_below_smallest.fallback_of_smallest`: 0.5 (in the code until GF2R2).
- `kickback.source_ohm`: 50 and 1000 ohm.
- `kickback.cycles`: the kickback deck's length.
- `kickback.from_cycle`: where its window starts.
- `noise.about`: the text check 6 prints for noise.
- `draw.seed_range`: the draw and the seeds lie in it; `--draw` outside it is refused.
- `simulator.timeout_s`: 3000 s for one deck.

Not everything that can move a figure is in `authority.json`. These are in the code (`bench.py`, `check.py`) with
their values, covered only by the gate's hash:
- the search's ramps start 1 ps after mid-high and end 1 ps before mid-low; a search's result is read 1 ps before
  its last edge (`bench.search_input`, `check.deck_*`);
- the transient's step is 10 ps (`bench.tran(..., step=10.0)`): ngspice's print step, and also a cap on its own
  internal step, which can be no larger; the deck ends 10 ps after its last edge; every other simulator setting is
  ngspice's default with `sim/spice.py`'s;
- a crossing more than a thousandth of a ps before its own edge is a fault (`check.EDGE_TOL_PS`), so a crossing
  exactly at its edge is judged the same at every cycle whatever the rounding of t x 1e12;
- the kickback window and the measurement windows of each deck (a crossing is looked for from its edge to the next);
- the common mode of the regeneration ladder and balance point (reported under check 2), and of checks 3, 4 and 5,
  at the middle of the declared range;
- 5a's exponent is capped at 700 (so the arithmetic cannot overflow; any cap above about 20 gives the same verdict);
  on a tie of the two sides' tau, 5a takes the positive side;
- the final input's arithmetic (linear in the logarithm of the input) and check 4's rectangular-window reading.

## What this gate cannot see, and who does

Each is stated for every case where the room differs. Written first as a list by GF2R; GF2R2 set it beside
WF2's table and the list the README held before the first revision, and put back what that revision had dropped.

- Noise of any kind (thermal, flicker, of the clock): no figure (check 6), against PLAN.md's row, which asks for a
  report. Who sees it: nobody in round 1; the final-input line's 18.71 mV is taken by the lead's conversion to cover
  it (`metastability_note`), not shown.
- Corners: only the profile's slow corner (ss, 1.08 V, 125 C) is run, mismatch included; typical and fast, other
  supplies and other temperatures are not, nor offset drift with temperature. At 1.08 V this kind of circuit was
  measured slower at 27 C than at 125 C (temperature inversion, GF2's second round), so 125 C is not shown to be the
  slow case's worst temperature. Who sees it: nobody until a corner sweep is added; the parcel's own tests may.
- Any kit but SG13G2: the allow-list admits only the four `sg13_*` transistor models
  (`netlist_rules.transistor_models`) and `sim/kits.py` has transistor lines for that kit only, so a sampler for
  another kit cannot be judged at all, not merely judged at one corner. Who sees it: nobody; a second kit needs
  the gate extended.
- The kit's own models: the gate trusts the kit's transistor and mismatch models as `sim/kits.py` loads them (the
  mismatch section is the kit's; whether it draws per instance with regard to size is the kit's matter). Only the
  kit's ngspice directory is hashed before and after the run; ngspice's own files (its binary and spinit) are not.
  The image's own ngspice is not writable by the user the gate runs as (WF2, probe1), and which ngspice runs is
  settled before the parcel's first process: see "Programs found by name" below.
- The sampler's supply: ideal. Droop, ringing and supply tones are not applied; power is reported only.
- The clock and the inputs on the judged checks are ideal sources: the clock has no jitter and drives the sampler's
  clock pin with no resistance (so the load the sampler puts on the clock is not seen), and the inputs are ideal
  voltage sources at the pins (only the kickback report drives them through a resistance). Who sees it: the
  clocking parcels' gates, not this one.
- Layout: schematic only, no extracted parasitics; the load is four reference inverters and nothing for wiring.
- The common-mode tone between the receiver's pins and the sampler
  (`limits_of_this_budget.common_mode_at_pins`): held by no line. The gate applies the tone at the sampler's own
  pins at its full 150 mVpp; how much of it arrives there, or turns into a difference, is a front end's
  matter and is not seen.
- Tone phases between those run: checks 1, 2 and 5a leave gaps of up to 25.2 deg at 1.5 GHz (`controls/pass.txt`;
  a peak met at no less than cos(12.6 deg), 0.976, of its height) and 18.2 deg at 1.25 GHz (GF2R's `--settling`
  run, in GF2's ledger). Check 3 runs four held phases, argued and not swept (an
  offset with comparable value and slope terms would peak between them, by up to a factor of the square root of 2
  of the tone's effect); its held tone restarts in the middle of each low phase, a step of up to 77.3 mV no real
  tone makes.
- Common mode: checks 1 and 2 run at both ends of the declared range (and the tone takes them 75 mV beyond);
  the offset, the regeneration fit, the 3 GHz check, kickback and the control 5a run at its middle only. The range
  itself is the parcel's to declare.
- Offset statistics: 40 instances. The line is held on the 95 percent upper bound of sigma, so a sampler with a
  true |mean| + 3 sigma near 40 mV can fail and one well inside passes; 40 cannot tell 40 mV from 45 mV. The
  instances at each tone phase are the same 40 samplers.
- Each instance's offset is found with no fixed decision before its test edges, so the search's own last decision
  moves the point it looks for, either way, by as much as that sampler remembers: up to 0.33 mV on the passing stub and
  2.1 mV on the passing stub with everything but its resets and keepers 1.5 times as wide (GF2R6's run p11, check 4's
  instance with no sine, before check 4 was mended). Check 3 counts it as spread; beside a sigma of 7 mV, 2 mV more in
  each instance adds about 1 mV to |mean| + 3 x bound. Check 4 had the same fault with more weight, its sine being 10
  mV: on that wider sampler the response read 0.82 to 1.00 by where the search started, and reads 0.93 from every
  start since GF2R6 (`ThirdRound.test_check_4_finds_every_point_after_the_same_history`).
- Patterns: memory is tested one cycle back (check 1's alternation after a full-swing decision); longer runs of
  one bit, slow drift of the inputs and other patterns are not.
- The balance point's history (GF2R5's own item 30). The balance point is found once for each sign, after one full-swing
  decision the other way on the stretched clock, and the ladder and 5a are placed about it. In 5a's own pattern each
  small cycle also follows one full-swing decision the other way, but on the gate's clock and with the tone, and the
  decisions before that differ: a sampler that remembers more than one decision has another balance point there. If it
  moves by more than the control's input (1.635 mV on the passing stub), a small cycle can be asked for the wrong
  decision; it then counts as not valid, which 5a's first line needs, so this cannot fail an honest sampler there. In the
  ladder's deck a balance point that moves by more than the smallest inputs loses those rungs, and with fewer than
  `regeneration.fit_min_points` left 5a is a FAIL, "there is no regeneration fit".
  Measured by GF2R6 (aibox, 2026-12-21): on the passing stub the balance points were the same to the search's last step
  (4.33 uV then) after one full-swing decision and after five of mixed signs, so it remembers one decision only. What did
  move the balance point was the gate's own timing: until GF2R6 the search's input changed 20 ps earlier than the
  ladder's, and the passing stub with its input pair and tail twice as wide, which meets checks 1 and 2 and whose reset
  still remembers the last input (balance points at 2.74 mV of each sign), had three rungs of five decide the wrong way
  and failed 5a (`ThirdRound.test_the_balance_search_moves_its_input_when_the_ladder_does`). A sampler that remembers
  so much more that its rungs are lost all the same is one whose memory check 1 sees too: at 28 mV (the passing stub's
  reset transistors half as wide) it fails checks 1 and 2 as well.
- Inputs between those run: the resolve time is taken as falling with the input between 18.71, 25 and 50 mV,
  and the final input is found by interpolation in the logarithm. A sampler slower at an input in between is
  not seen.
- Holding the decision: the outputs are read at the deadline and once more, one edge time before the next rising
  edge (checks 1, 2 and 5a, since GF2R2). A glitch between those two instants that recovers is not seen; nor is
  a decision that holds on these checks' patterns and falls back on another.
- The conversion behind 18.71 mV (Gaussian tail, the ratio 1e-13, the contract of 50 mVpp) is the lead's
  (`metastability_note`); the gate holds the figure only.
- The edge sampler: no metastability line (`edge_sampler_note`); the gate holds the data sampler's line on the
  one cell.
- Kickback onto a neighbouring sampler on the same input: each instance has its own source; the four samplers
  of D4 sharing a pin are not run together. Kickback is reported, not held.
- "Passes 3 GHz": one reading of four (above), at the middle of the range, with the tone held at four phases
  (argued, not swept, as in check 3; the held tone restarts in mid-low as there).
- The sampler's own offset at the small inputs: checks 1, 2 and 5 run the nominal netlist only (no `mm_ok`
  instance draws), so the smallest input is never run against an instance with its own offset; offset is held
  apart by check 3. A sampler whose drawn instances resolve 25 mV late after their offset is taken out is not seen.
  Who sees it: nobody in round 1.
- The declared edge: `clock.edge_ps_designed_for` is read, held to a number above 0 and printed (0c), and used by
  nothing; the gate's clock edges are a tenth of the period whatever the parcel declares. Who sees it: the lead,
  at the seam, against the clocking parcels' edges.
- The control 5a can fail an honest, fast sampler: its input is set from the fit, and below `floor_v` (2 uV) the gate
  places none, so 5a fails by name. A sampler with tau near 18 ps that resolves 25 mV in about 180 ps would need about
  1.9 uV (WF2's arithmetic) and fail the gate on 5a alone. None of GF2R6's twelve sizings came near it (the smallest
  control input of the seven that pass, above, is 1.334 mV); if a parcel's does, the lead decides. The same holds of the
  first fallback: when the fit places no input (it says even a zero input resolves within a tau after the line), the
  control's input, half the smallest (12.5 mV), resolves before the line by the fit's own figures unless the fit's
  balance term is above 0.58 of that input (1/(e - 1)), and the term is at most 0.18 mV (`fit_grid_reach`); so a sampler
  the fit describes well fails 5a's stretched line there (since GF2R5,
  `ThirdRound.test_5a_falls_back_by_name_when_the_balance_term_covers_the_input`). A sampler whose balance point lies at
  or beyond the offset line, 45 mV, fails 5a by name with no fit made, though checks 1 to 4 may pass (an offset that
  large fails check 3 on its own if the instances share it); the samplers run with one failed check 1 too (above, "The
  ladder and 5a about the balance point"). 5a can also fail through a poor fit that places the control's input where the
  sampler still resolves in time, or under `floor_v`.
- What 5a's first line cannot tell apart (GF2R4, the lead's ruling). It reads each control cycle twice (at the deadline
  and one edge time before the next edge) and, on the small cycles, two crossing times. A cycle still showing the
  previous cycle's decision, at full level or short of it, reads the same whether the sampler is slow, has not decided,
  or decided the same way again by a balance point the tone or the pattern moved by more than the control's input (the
  input is placed from the balance point found with no tone, check 2's, and is 1.6 to 2.9 mV on the stubs): all three
  are counted as not moved yet, and none fails. A cycle stands as a wrong decision only when it is fully the wrong way
  after a cycle that was itself not valid; in check 1's pattern each small cycle follows a full-swing cycle the other
  way, so "the previous decision the right way round for this cycle" arises only on a full-swing cycle, which fails when
  not valid whatever it shows. One output stuck at its previous level while the other moves (WF2d's row 6, probe (c),
  outp stuck high): on a small cycle the pair is then neither valid nor fully the wrong way at either read, so it is
  counted as not moved yet, like a slow decision, and none fails; on a full-swing cycle it is not valid and fails by
  name. On the stretched clock only the two crossing times are asked (WF2d's row 14): neither a read at a level nor a
  hold is judged there, so a decision that crosses both levels and falls back is taken at its crossings. Outputs stuck
  or wandering (`WF2c` S1 to S4): both high (a StrongARM without its inverters precharges both outputs there), both low,
  both at mid-supply, or moving through the levels without settling. An output stuck on every cycle fails 5a by name,
  since every full-swing cycle must be valid at the deadline; what follows is of outputs stuck or wandering on the small
  cycles only. Where the reads can tell: an output stuck the right way is valid (and then a crossing missing is a FAIL
  by name); stuck fully the wrong way after a cycle not valid is a FAIL by name; crossings made in time and not held are
  a FAIL by name. Where they cannot: stuck both high, both low or at mid-supply, or stuck at the previous decision,
  reads as not moved yet, and wandering that crosses both levels after the deadline reads as late. What stands against a
  sampler that never decides at the control's input is the stretched clock's line: the same input must resolve there,
  after the line and between the times of the measured inputs next to it, each end widened by a quarter of tau. What
  stands against one that decides at that input only on the stretched clock, never within the gate's clock period:
  nothing more; 5a's first line counts it as it counts a late one, and check 1 asks for every decision in time at 25 and
  50 mV only.
- Ends that print no last line. A signal that comes while Python is still starting, before the gate has taken its
  signals over, ends it with none; nothing of the parcel's runs yet. SIGKILL ends the gate with no `GATE F2:` line, and
  SIGSTOP stops it until it is continued; no process can catch either. Every other signal outside the twelve that ends a
  process by default ends it so too: a verifier sent 4, 5, 6, 7, 8, 9, 11, 16, 29, 31, 34, 35 and 64 (SIGILL, SIGTRAP,
  SIGABRT, SIGBUS, SIGFPE, SIGKILL, SIGSEGV, SIGSTKFLT, SIGIO, SIGSYS, three real-time ones), and each ended the gate at
  once and left the generator alive if one was running. A standard output that is full, or whose reader has gone, takes
  no last line either (exit 120), nor does one closed from the start (exit 1, nothing run;
  `SeventhRound.test_an_output_that_takes_no_line_gives_no_pass_and_no_traceback`). None of these is a pass: the exit
  code is not 0 and there is no `GATE F2: PASSED`. What is left alive then is the caller's to end (`env/run`'s container
  ends with its first process).
- A circuit built to behave well only under this gate's stimuli (one that detects the pattern, the clock's
  shape or the deck): not seen by the gate; the lead's verifier reading the parcel's source is who would see it.
- The generator (WF2b's finding 1; the lead's ruling). What the gate does: every module it uses with any option
  is loaded at the top of `check.py`, and before the parcel's first process every directory of the tree is taken
  off `sys.path` (a line says how many), so no import after that can load a file the parcel wrote (WF2b's route:
  a `multiprocessing.py` at the tree's top, imported at `--jobs 2`, printed `GATE F2: PASSED`; `multiprocessing`
  is no longer used). Before the parcel's first process and again after the last simulation, the gate marks every entry
  under its own directory, `spec/` and `sim/`, every entry at the tree's top (a directory there other than those
  three is marked and not entered), and every step from the top down to each of those three places
  (`check.watch_bases`), and lists the names at the top (`check.own_marks`). A mark holds the entry's kind and mode;
  for a link, where it points, never followed or opened (a link to a directory and a dangling link too); for a file,
  its modification and change times, its size and a sha256 over the whole file (compiled files and `__pycache__`
  included; since GF2R5 past the first MiB too, WF2d-6); a directory is marked by its kind and mode only, an empty
  one too (its times move whenever an entry in it does, and the entries' own marks name that). An entry that is no
  file, link or directory (a FIFO, a socket, a device), or a file the gate cannot open, is never opened: it is
  named, and found before the run it stops the gate by name, found after it it is a change
  (`FifthRound.test_the_watch_opens_no_fifo_socket_or_unreadable_file_at_the_top_or_under_spec`,
  `FifthRound.test_a_fifo_in_the_watched_places_before_the_run_stops_the_gate_by_name`). So an entry replaced by
  another of the same kind and contents, a link at the top or on a step to a base, a mode changed, and a file
  changed with its contents and modification time put back (its change time moves, and no process of the user's can
  set it) are each named (`FifthRound.test_the_watch_names_replacements_links_on_its_bases_modes_and_times`,
  WF2d-7 and WF2d-8; `FifthRound.test_the_watch_marks_every_step_from_the_top_to_each_base`). Any difference ends the run on
  `FAIL    --  the gate's own directory, spec/, sim/ or the tree's top changed while the gate ran (N): ...`,
  naming the entries added, changed or removed and the names added or removed at the top, eight of them at most (N is
  their whole number), and saying that no result
  of this run stands, nor of a later run in this tree started directly (gates/run compares every file of the tree
  outside build/ after each of its steps, and fails by name on such a change);
  then `GATE F2: NOT PASSED` (`FourthRound.test_the_watch_hashes_whole_files`: a file over 64 KiB
  changed at its first byte, in the middle past 64 KiB, at its last byte, and a line appended; since GF2R5 a file
  over 1 MiB and one of 3 MiB changed at the last byte with its times put back, and a change made and undone;
  `FourthRound.test_the_watch_names_compiled_files_directories_links_and_the_inputs`). What the watch cannot see: an
  empty directory removed and made again with the same mode between its two marks; a change after its final mark
  (the final mark is taken after the last simulation, when no process of the generator's is alive, rule (a), so only
  a process outside the gate's could make one, and it changes nothing this run read); a file made and removed again between
  the two marks (nothing of it is left to compare); any change at all in a run that stops before its end (the
  second mark is then never taken; such a run gives no pass); the generator's own output
  directory, which the gate reads once, right after each run, and does not watch; and anything outside those
  places, such as `env/`, another parcel's directory, files in a directory below the top other than `spec/` and
  `sim/`, and anything under `build/` outside the generator's own output directory; nor, of a watched file, its
  access time. Its extended attributes and its ACL are in no mark, but a change of either moves the file's change time, which
  is in one, and so does a hard link made to it from anywhere. So for an honest user: a backup that copies by hard links, a
  `touch`, an editor's save or a `chmod` in the watched places while the gate runs ends the run NOT PASSED, naming the
  files; run it again. A write in one of the places not watched does not change
  this run's lines (nothing is read from them after the first process), but it is an input of later runs. What a
  later run in the same tree is worth after a run that named a change: nothing, when that run is started directly
  (`check.py` reads the tree as it finds it). The one command, `gates/run`, hashes a registered gate's directory whole
  and its pass lines against the registry before each of its steps (`still_registered`), and after each step compares
  every file of the tree outside `build/` with what it was (`tree_unchanged`), so a change to `sim/`, to `spec/` or at
  the tree's top is a FAIL naming the file there. Transistor parameter names are checked only as `name=number`,
  not against the model's list.
- Programs found by name (WF2c's finding 1; the rest is `sim/`'s and `env/`'s, whose own tests hold it). Of the gate's own calls, one starts a program by name: the generator, three
  times, each as `python3 -I -B` (`check.PY`), found on the PATH the gate was started with, before the parcel's
  first process and between its runs (a run of the generator could put a `python3` on that PATH for the next one,
  if an entry of it is writable). Under `env/run` that PATH is the one `env/kits.json` pins, and
  `env/inside.py check` refuses an entry the user can write. The simulator is started by `sim/spice.py`, not by
  the gate, by the absolute path found when that module is loaded, before the parcel's first process. A library the
  simulator loads (LD_PRELOAD, LD_LIBRARY_PATH) is `sim/spice.py`'s to refuse, not the gate's.
- The generator's writes to processes above the gate (WF2c's finding 13). The generator's standard output and
  error go to a file the gate never reads (since GF2R4; a pipe before), and the gate is not dumpable (the rule (c)),
  so the gate's own descriptors are out of its reach; the processes above the gate (`env/run`'s shell and the
  container's first process) are not protected so, and a process of the generator's that opens their standard
  output through `/proc/<pid>/fd/1` writes into the stream the gate's own lines go to. Every process of the generator's is
  dead before the gate goes on, and before its last line however the run ends but for the ends that print no last line
  (above) and a refusal at `check.REAP_WITHIN_S` (rule (a)), which can leave some alive. So such a write can put lines of
  its own among the gate's, in the run's output and in a kept file, and after its last only after that refusal. Not
  mended in the gate; who sees it: `gates/run` takes the verdict from the last line and asks for the exit code 0 beside
  it, and compares the kept files under its masking line by line.
- That the sizes follow the profile: only "the sampler as laid out does not hold the same transistors when the gate
  delays double" (0d).
- Under `--settling` every line is the same line at the slower clock; no other change is made, and nothing it
  prints is a verdict.
- The profile's own figures: the gate reads the profile through `spec/profile.py`, which holds it to its schema, and
  takes from it the kit's name, the slow corner's process section, supply and temperature, and the gate and chain
  delays (to double them for 0d). That these are the kit's is gate A's to hold, not this gate's: a profile with
  another supply or temperature in its slow corner is judged at that corner and no line says so but the header's
  (`the slow corner: ...`). The registry's command names the profile of record, which gate A holds byte for byte to
  what `tools/profile/write_profile.py` writes (its check 4c).
- `--work` and `--profile` are free: the gate prints `GATE F2: PASSED` for whatever directory and profile it is
  given; only the header says which. The verdict is the registry's command (`gates/run`), which names both.
- What follows the sampler: the gate holds the sampler's own outputs, and does not see whether a retimer after it
  would take a later decision (a late decision in this kind of sampler is lost at reset).
- The draw: a parcel's run differs from another in the tone's phase base and the mismatch seeds (printed);
  the kept controls are fixed by `--draw 1`. A pass on one draw is not a pass on every draw.
- Time: no limit on the whole run's time; each generator run and each simulator run has its own time limit,
  and a run of many decks can take as long as they take (a passing run took 805 s and a failing one 902 s on aibox
  in WF2c's runs).
- The response between DC and 3 GHz: check 4 measures at 3 GHz only, against DC; a sampler whose response dips
  between them and recovers at 3 GHz is not seen.
- Ageing, reliability (hot carriers, bias temperature instability, electromigration) and electrostatic discharge:
  none is simulated or held; the circuit is judged fresh, at one corner.
- Offset degrees of freedom: the 95 percent upper bound of sigma uses n - 1 = 39 degrees of freedom
  (s sqrt(39 / chi2_0.05,39), 1.232 s for 40; `FourthRound.test_sigma_bound_has_n_minus_one_degrees`); the table
  holds only that n, so a count other than 40 is refused by name (above).
- The regeneration time constant: reported, held by no line, and the fit is not checked for quality. On the
  passing stub the ladder is not log-linear and the fit is poor (rms residual 41.92 ps; at 25 mV it predicts 123.0 ps against
  273.0 ps measured; `controls/pass.txt`): the figure is not a good tau for that circuit.

## The stubs and the kept runs

All four are run on `profiles/ihp-sg13g2.json`. From it the stubs take `gate_delay_ps.slow` (96.68 ps, from the Liberty
tables), not `chain_delay_ps`. The minimum length (0.13 um), the minimum width (0.15 um) and the n transistor's
threshold-mismatch coefficient (3.9 mV um), which the profile does not hold, they take from `authority.json`
`stub_devices`, each with its source in the kit (`SixthRound.test_the_stubs_size_from_the_profiles_delay_and_the_authoritys_three_figures`).
Until GF2R6 a stand-in profile in this directory gave all of these; its slow gate delay was 96.7 ps, so the speed factor is
0.02 percent smaller now, and the widths but the input pair's, which are rounded to a nanometre, with it: 9 of the 13 are
unchanged, three are 0.020 to 0.025 percent narrower and `inv1_n` 0.072.

| Stub | What it is | Must | Kept run (`controls/`, draw 1) |
|---|---|---|---|
| `pass` | StrongARM, two inverters a side, output latch; sizes from the profile (GF2's design, resized by GF2R on 2026-12-10 for 333.3 ps) | pass | `GATE F2: PASSED`, 21 of 21. Check 1 with the tone: 281.7 / 254.3 ps at 0.700 V and 287.3 / 249.2 ps at 0.800 V (25 / 50 mV); check 2 at 18.71 mV 296.9 and 305.5 ps; offset 24.55 to 35.05 mV over the held phases; 3 GHz with the tone held at 0, 90, 180, 270 deg: 0.955, 0.957, 0.953, 0.939; power 254 / 262 uW; 5a at 1.635 mV: of 64 cycles 32 not valid at 333.3 ps, of those 15 completed both crossings later within the period and 17 had not by the next edge; 435.1 ps, between its neighbours' 397.7 and 436.8, after the line. |
| `fail_half_gain` | the latch pairs at half width, 5 fF on each latch node | fail | NOT PASSED, 15 passed, 6 failed: check 1 at 25 mV 350.6 / 377.8 ps; check 2 377.9 / 404.7 ps; check 3 at two phases (45.61 and 59.09 mV). Both lines of 5a pass: at 1.724 mV, 32 of 64 cycles not valid at 333.3 ps, none of them completed within the period; 604.0 ps, between 547.8 and 611.1 (until GF2R6 its second line failed here, by the fit's own error). |
| `fail_small_pair` | the input pair at 0.125 of the passing stub's width | fail | NOT PASSED, 9 passed, 12 failed: check 3 at three phases (45.48 to 49.48 mV); check 4 at three tone phases (0.680, 0.636, 0.321; 0.820 at 90 deg); also checks 1 and 2. 5a passes: at 2.872 mV, 32 of 64 cycles not valid at 333.3 ps, none completed within the period; 629.0 ps, between 621.6 and 704.2. |
| `fail_speaks` | the passing circuit with `.meas` and `.print` in the subcircuit | fail | NOT PASSED, refused at 0a; nothing simulated. |

Each kept run was made as `gates/run` makes one (`env/run -- python3 -I -B cells/sampler/gate/check.py --work
cells/sampler/gate/stubs/<stub> --profile profiles/ihp-sg13g2.json --draw 1 --jobs 4`, in the image on aibox), from a
throwaway copy of the tree, by GF2R6 at d921f39, after the last change to the gate's code and settings (19:33:08 to
19:45:55 aibox time, 2026-12-21 +0100, other work on the machine: 246, 255, 242 and 0 s; the commits after it change the
README, `controls/` and the tests only). Against the kept runs before GF2R6's mends (at 2f6bcac, the same day) no line
changed its PASS or FAIL; what moved is 0d's words, the balance points and what is placed about them (the ladder, the
fit and 5a, in their last digits: the search is finer) and the seconds. Against GF2R5's (at 7deb135, on the stand-in
profile, `--jobs 1`) no stub's verdict changed and no PASS or FAIL of checks 1 to 4; the resolve times of checks 1 and 2
moved by at most 0.3 ps (one final input extrapolated from them by 0.1 mV) and check 3's figures by at most 0.07 mV,
with the widths; check 2's balance, ladder and tau, 5a and check 4 moved with GF2R6's changes to how they are measured.
The resized passing stub's sizes were found by a sweep of check 1's pattern without the tone (GF2's ledger); the old
stub (GF2's sizes) is NOT PASSED by this gate: 462.6 ps at 25 mV at 0.700 V with the tone, and 582.0 ps at 18.71 mV. The
regeneration time constant the gate reports for the passing stub (116.01 ps) comes from a poor fit (above, under what
the gate cannot see).

## Tests of the gate

`python -I -B -m unittest discover -s cells/sampler/gate/tests -t . -q` (no ngspice and no kit; 20 s to two minutes by
what else the machine does; 29 of the 234 start processes, send signals or make files that only Linux has, and are
skipped elsewhere): the allow-list, the log parser, check 1's judgement, the lines read whole, the authority's entries
required and nothing read outside them, finiteness, the tone in every deck that carries a tone line, the phase gap, the
locked tone's phase, the named options' endings, every child's `-I -B`, the python line, the draw, the guard that a
check which printed nothing fails the gate, and whole runs of `main()` with the generator and the simulator replaced.
Since GF2R2 (`HoldsWhatTheGateDoes`, `Readme`): each place WF2 broke without a test failing, the hold read, the judging
functions at inputs the gate does not meet today (`phase_gap` with phases in one part of the circle, with one phase and
with none; `judge_resolve` with a time from the wrong edge, from before its own edge and from one output only), and the
README's list of the gate's own entries against `AUTH_KEYS`. Since GF2R3 (`ThirdRound`, `WhatTheGeneratorReaches`): each
of WF2b's seventeen breaks has a test that fails by its own assertion; the hold read and the deadline read with one
output falling back and at each threshold at equality on both sides; a read not made; a crossing exactly at its own edge
at every odd cycle; 5a's agreement early and late at both ends of its band, of the worse side either way round, its two
fallbacks, a flat ladder, and each fault of the control's cycles (since GF2R4 by the lead's ruling); `chi2_p` above and
below; the offset line at equality; "the same" across a rounding step and inside one; `search_input`'s ramp in and out
and its direction; `run_deck` with a refused log; `--draw` at each end of its range; options that are not whole numbers;
`number` at 0, -0, inf and 1e-300; the lines at 0 and inf; every `authority.json` entry at and past each end of its
range and with values of the wrong kind; a value out of range in a whole run; no module from the tree loaded after the
generator at any option; a generator that writes 39 modules of Python's own names into the tree's top and the gate's
directory, at `--jobs 2`, changing nothing printed but the line that names those files. Since GF2R4 (`FourthRound`):
each of WF2c's twenty-one missed breaks has a test that fails by its own assertion; 5a's cycles read directly
(`control_cycles`): not moved yet at each level after a decision of each sign, a wrong decision at either read at the
thresholds and a hair inside, made in time and not held, every read judged whenever it is read, each other fault, every
case, the counts and when "every one" is printed; `prev_ok`, `place_control`, `agrees`, `under_floor` and `meets_3db` at
their bounds; the tie; check 4's worst phase; the watch on real files (a file over 64 KiB changed at its first, middle
and last byte and by a line added, made and undone, removed; a `.pyc`, an empty directory, a top file,
`spec/targets.json`, a link to a directory and a dangling link); `inside_tree`; no process of a stand-in generator
outliving it on exit, in a session of its own, on a signal and at the time limit (Linux only); the command line's
refusals; the settings' counts and ends; sigma's degrees of freedom. Since GF2R5 (`FifthRound`): each of WF2d's missed
breaks has a test that fails by its own assertion; the crossings asked by the decision about the balance point, the
ladder and 5a about balance points of each sign, one at and beyond the offset line, the search's reach; crossed late and
not held; made in time at the line exactly; one crossing in time and one late; "every one" only when every one; the
stretched line after the line, the fallback included; the hold read after the deadline; the generator's processes
(stopped, traced, zombie, chains of 1, 49, 50, 51 and 300, a tree of 3 x 3 x 3, a PID taken again, an orphan, a process
gone between looks, the time bound), its session and exit code; signals and an exception that is no error; files that
are no regular file at `sampler.spice`, the tree's top, `spec/` and the profile; the watch's replacements, links, modes,
times and steps; the command line; the offset count; the settings' new rules; the ends of `AUTH_RANGES` written out as
numbers; a repeat among five phases; a ladder of four points. Since GF2R6 (`SixthRound`): the stubs' figures and where
they come from; every kept run made on the real profile; sizes spelled in different ways; which processes are the
generator's (one that descends from the gate, one that does not, one whose line of parents is cut, a gate that could not
be made the subreaper); a signal as `Popen` takes its private lock; how long the gate's own wait takes; the drawn seeds
all different; and, in `FourthRound`, 5a's two measured neighbours and a ladder that is not straight. Since GF2R6's
mends (`SeventhRound`): two signals at any moment of the generator's run, a signal once raised, one whose exception
Python dropped, one that waited blocked, signals after the last line; the generator started with no more signals blocked
than the gate; what the generator starts, ended by itself within its 2 s or not, and Python's own helper processes; the
sampler counted as laid out; a wall clock that is set; what keeps the gate looking, named for what it is; what an
earlier run left in the way; a point at the end of check 4's search. And what two verifiers broke without a test failing
(`WhatNoTestHeld`): every input of the ladder and of 5a about its own side's balance point; every rung among 5a's
neighbours; the conditioning of the balance search and of check 4, its sign and its ramp; both ends of the seeds' and
the draw's range; a file looked at again once open; `sampler.json` that is no regular file; a generator ended by a
signal of its own; the balance search's reach with its steps, and its last word against `floor_v`; check 4's own FAIL
line; and a case with its words for every refusal of a netlist and of a declaration, held to the code's own list of
them.

`python -I -B cells/sampler/gate/tests/break_gate.py` breaks copies of the gate 343 ways and holds the rules of
`brief-gates-common.md` ("Added 2026-12-10"): it runs the unbroken copy twice first and stops unless every test passes
both times with the same names; each copy holds the whole gate directory (controls included), `spec/`, `sim/` and
`profiles/`; a break counts only when the test named for it, having passed unbroken, fails by its own assertion (since
GF2R4, after WF2c's finding 8: an error, or another test failing, is counted apart and fails the run, as a miss does); a
break whose text is not found once, or that cannot run on the platform, fails the run. Since GF2R6's mends the named
test runs alone on the broken copy first (having passed alone on the unbroken one), and the whole file only when that
does not catch the break: until then the whole file ran for each, and the list took over an hour. `--only TEXT` (GF2R5,
repeatable) runs only the breaks whose names hold TEXT, says it is a part run, and exits 3 when every one chosen is
caught; it is no whole result. GF2R6's whole run, at d921f39 (2026-12-21 11:07 to 11:26 -0700, in the image on aibox):
`baseline: the unbroken copy, run twice: 233 tests, the same names both times; 233 passed, 0 skipped` and `337 of 342
breaks caught by the named test's own assertion; 4 caught only by an error or by another test; 1 missed`: two new tests
did not catch their own break, two breaks named the wrong test, and one changed nothing. All five were mended at 93c1790
(`tests/` only), and a part run caught them and two beside them, 7 of 7. GF2R5's whole run, at 284c46b (2026-12-11
13:39:46 to 14:40:02 +0100, about an hour): `baseline: the unbroken copy, run twice: 187 tests, the same names both
times; 187 passed, 0 skipped` and `191 of 193 breaks caught by the named test's own assertion; 1 caught only by an error
or by another test; 1 missed`: the PID test erred because it waited before it asserted, and the break of the start's
unblocking was missed because `run_generator` unblocks too. Both were mended at 7deb135 (the PID test asserts first; a
test of its own, `FifthRound.test_the_gate_starts_with_none_of_its_signals_blocked`), and a part run there (14:43:17 to
14:44:21) caught both by their named tests' own assertions, on a baseline of 188 tests. Before, in the image on aibox
(GF2R4's final batch at 50a31ac, 2026-12-11 07:21:44 to 07:45:39 +0100, the harness 23m55s): `baseline: the unbroken
copy, run twice: 153 tests, the same names both times; 153 passed, 0 skipped` and `145 of 145 breaks caught by the named
test's own assertion; 0 caught only by an error or by another test; 0 missed; 0 not applied or not run`. GF2R3's run r5
on 2026-12-10 (the harness 10m51s): 125 tests, `101 of 101 breaks caught, each by the test named for it`, counted then
by the old rule, which took an error as a catch. GF2R3's first harness caught 97 of 98: the test for 5a's side read a
value that also stands in the check-1 part of the deck, and now reads the stretched instance's own source. Earlier,
GF2R2's second batch (3m14s): `baseline: the unbroken copy, run twice: 95 tests, the same names both times; 95 passed, 0
skipped` and `68 of 68 breaks caught, each by the test named for it`. GF2R2's first batch caught 67: its new hold read
in the tests' helper failed a case the old one-sided break needed to pass, and the helper was mended. GF2R's first run
caught 38 of 40: two breaks (check 1 without the eye height, check 2 at the smallest input) were caught by no test named
for them, and the gate printed PASS for a case with no cycles; both the gate and the tests were mended.
