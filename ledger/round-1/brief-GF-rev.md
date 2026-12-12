# The four cell gates (F1 to F4), revised for the rebuilt budget

From the lead, 2026-12-10 (rewritten in the morning's quiet window, after the budget's sixth round and its
verifiers; it replaces the draft written after the budget's second round, whose figures are no longer the
file's). **The base is the seam branch, `seam-5`, at 87e1856** (the budget's sixth round and the plan's
amendments; the seam has not yet had its deciding run, so it may move under you: the one command's third
round and the four first gates' new rounds are still to be merged into it, none of which touches a cell
gate's files or lines; you will be told when to merge again). Every key this brief names was checked by a
script against `spec/targets.json` at that commit on 2026-12-10 at 09:58. One agent per gate (Opus: a gate
that drives a circuit simulator and holds a line to picoseconds is the complex kind). Read with
`brief-gates-common.md` (all of it, and its section "Added 2026-12-10") and `brief-gates-cells.md`, both
in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`.

**This brief names keys, not figures.** Where a figure stands here it is to help you find the key; the file
is what your gate reads, and if the two differ the file is right and you tell the lead.

## What changed under the gates

1. **The owner's two answers** (in PLAN.md, section 5, with the lead's readings): the cell parcels are built
   for and judged at **5 Gb/s at the slow corner**; 2.5 Gb/s is accepted only on a parcel's measured attempt
   that a verifier told to refute has failed to break. The sampler is held to 1.5 GHz (333.3 ps), settling at
   1.25 GHz (400 ps) on the same standard. So a gate's verdict is at 5 Gb/s. A run against the lower line is
   a named option, says LOWER on every line it prints, and is never the gate's pass.
2. **The budget was rebuilt over six rounds** on the specifications the owner gave (`spec/budget.py` writes
   `spec/targets.json`). Its sums were recomputed by two verifiers. What a gate reads is
   `pass_lines.<its id>`, read whole, never a figure typed into the gate. Every key has its reason, its
   standing and who decided it under `rests_on`. `limits_of_this_budget` lists what the budget cannot show
   (33 sentences). PLAN.md's section 12 repeats the main figures and says which decisions are the lead's.
3. **The profile** carries a measured gate delay from gate A (`chain_delay_ps`, the SPICE delay of the kit's
   own cell chain at each corner). A cell gate that needs "a gate delay" takes it from the profile, not from
   a figure of its own. Your stand-in profile stays until parcel A's exists, and must carry the same key.
4. **The one command** takes `--controls=ID` (a part run, never a pass) and `--jobs N`. A registry entry may
   say `"in_image": true`, and every cell gate's does. After its third round a plain run also checks every
   control's entry: a name, a command whose files exist, a `must` of `pass` or `fail`, and a kept file whose
   last line is the verdict `must` calls for. A kept run is compared with a fresh one with only two things
   masked: `" in N s"` at a line's end, and the whole line that begins `python `. So a time is printed in
   that form or not at all, and nothing but the interpreter goes on the `python ` line.

## What the verifiers of gates A, M, X, D and of the one command found

Each of these was a real fault in a gate this week. Do not repeat them; your verifier will look for each.

1. **A figure that is not finite must fail by name.** NaN compares false with everything, and Python's
   `max(0.0, nan)` is 0.0. Gate M could PASS on a NaN bandwidth. Every judged figure goes through one test
   for finiteness that prints a FAIL naming the figure.
2. **A value that decides a verdict lives in `authority.json`**, with its reason and who decided it, and the
   code refuses a file without it. A tolerance, a count ("at least 4"), a number of seeds or sweeps typed as
   a constant in the code is covered by the gate's hash but is invisible as a line. The README lists the
   gate's own lines; it does not say "nothing else is a line" unless that is true.
3. **Kept runs must reproduce.** Make them last, from the final code, and compare each with a second fresh
   run under the one command's masking: no line may differ. Two of gate A's could not be reproduced because
   of a time printed in another form.
4. **Every Python process the gate starts carries `-I -B`.** A test reads each child's command.
5. **A test named for something must be able to fail for it.** Show each new test failing under the break it
   is named for. A break that makes a test error out (not fail by assertion) is not caught unless a named
   test that passed before now fails.
6. **A break run whose test names change between runs proves nothing** (gate D's trial run counted every
   break as caught because a subtest was named by a temporary path). Run the unbroken suite twice and
   compare the names.
7. **What the gate cannot see is written before you reread your own README.** Write your own list first (put
   it in your report), then go through it: each item ends as "stated, README line N" or as a sentence you
   add. There is no third answer. Say it per corner and per case where the room differs: gate A's README
   gave the tightest corner's room as if it were every corner's.
8. **A line chosen after the results were seen says so**, in `authority.json` and in the README, with the
   figures that were seen.

## For every one of the four

1. Start: merge the base into your gate's branch (a merge, no rebase; never switch another checkout).
2. **Lines read whole.** `pass_lines.<id>` is read once, every key the gate uses is named in a list, a key
   that is absent or of the wrong shape ends the gate on a FAIL line of its own that names the key (not a
   traceback), and a key the gate does not know is a FAIL too. Gate A is the pattern
   (`tools/profile/gate/check.py`, the function that reads the lines).
3. **The break harness** meets rules 1 to 5 of the common brief's added section. Three of the four harnesses
   were found wanting by an audit (`audit-break-harnesses.md`): F1's has no baseline and counts an exit code;
   F2's leaves `controls/` out of the copy; F3's rewrites the real `check.py` in place; F4's counts an exit
   code. Mend yours, run it whole on the final file, and report "N of N" with its baseline line.
4. **An error the gate does not expect** ends on the gate's own FAIL line with the error's text cut and
   escaped, never in Python's traceback.
5. **Time.** State, measured on aibox with one process: how long a parcel's whole run takes, and how long the
   controls take under `gates/run --controls` with `--jobs 1` (the deciding run of a seam is made that way).
   The aim: a whole run under 30 minutes, all the controls under 60. F1's draft has controls of 2000 to
   2600 s each: that is hours for one gate. Where the gate cannot meet the aim, cut what is run (fewer
   seeds, fewer cases, a shorter pattern), say exactly what the cut costs in what the gate can resolve, and
   keep the longer run as a named option that gives no verdict of its own. Runs of ten minutes or more are
   booked in the TimeSheet; the hours in which nothing of ours may run or finish are in the message that
   starts you.
6. **What the gate cannot see**, in the README, with who does see it (point 7 of the section above).
7. Kept runs are made as `gates/run` makes them (with `-B`, in the image), and the registry entry you
   propose (hash, controls, `in_image`) is in your report; the lead enters it.

## F1, the ring

- **A new pass line**: `ring_adjacent_edge_random_ps_rms_line` (at 5 Gb/s), measured as
  `ring_adjacent_edge_note` says: the RMS of the difference between neighbouring edges' displacements.
  `ring_adjacent_edge_report` shows where it comes from: it is what PCI Express's pulse-width total limit
  leaves the ring with the clock's edge band fully used and the output stage at its allotment. The band and
  the number of cycles (`limits_of_this_budget.ring_measurement`) are the lead's assumptions, **and you are
  asked to argue them**: say what band a jitter between neighbouring edges needs (the lead suspects the
  band's upper edge is too low for it), what count gives what uncertainty in an RMS, and what you propose.
- **Whether the tools can give it at all is open**, and the plan says so (D15; F1's row reports phase noise
  as experimental; section 12, A3). So: build the measurement the best way the simulator and the kit's
  models allow (say which: a noise analysis turned into timing, or a transient with noise), and build a
  control that shows what it can resolve: a known noise source added to the ring must move the figure by the
  amount a hand model, written first, predicts, within a factor stated beforehand in `authority.json`. Then
  report plainly whether the measurement can tell the line from twice the line. The gate prints the check
  as judged; the lead decides on your report whether it stays a pass line or becomes a report, and tells
  the owner. Do not make a figure up, and do not pass a check the measurement cannot resolve.
- From the draft's own report, to settle in the gate and say in the README: the phase spacing came out near
  0.0067 of a period against a line of 0.0075 and could not be decided at 30 seeds (how many seeds decide
  it, or what statistical test is used and at what confidence); the kit's mismatch model draws per instance
  without regard to size (what that means for the spacing check); the 0.9 V option's reach on the stub.
- Its other lines are unchanged. Finish the draft as briefed.

## F2, the sampler

- **A new condition on every line**: `common_mode_tone_line` and `common_mode_tone_note`. The sampler meets
  its lines (`smallest_input_mv_pp`, `resolve_within_ps`, the offset line, the metastability line) with the
  tone on its inputs' common mode, at the stressed eye's differential height for the rate. Do what the note
  says about the tone's phase. A run with the tone off is a named option and gives no verdict. What the tone
  becomes between the pins and the sampler is held by no line (`limits_of_this_budget.common_mode_at_pins`):
  say so in the README.
- `metastability_final_input_max_mv` is the line (its reasoning is in `metastability_note`);
  `smallest_input_mv_pp` is the contract the gate drives the sampler with; `resolve_within_ps` stands at
  333.3 with the step down to 400 as (1) above says. The edge sampler has no metastability line
  (`edge_sampler_note`).
- Whatever the gate held from its own figure for these is dropped for the keys.

## F3, the output stage

- **The eye-width line is per case**: `eye_width_min_ui_simulated[rate][level][capacitance]`, both ends of
  `capacitance_pf`. The gate must not crash when a line is absent: absent is a named FAIL.
- **The clock errors are applied at their worst**, as `edge_band_note` and `clock_error_combinations` say:
  each of the four phases' spacing error (`applied_phase_spacing_ui_pp[rate]`) and each of the four clocks'
  duty error (`applied_duty_cycle_ui_pp`: a range peak to peak, so half of it either way; the draft applied
  twice that) at either end of its range. That is 256 combinations, 128 with one phase as the reference. You
  may apply a subset only if you show, from your circuit, which clock edge sets each bit's boundaries and
  why the subset holds the worst case. That showing goes in the README and in your report in full: no line
  of the budget judges it, so your verifier will (`limits_of_this_budget.subset_showing`). An error shared
  by the four clocks only shifts the eye and tests nothing.
- **The stage's data-dependent closure** (`tx_stage_data_dependent_ui_pp[rate]`) is held through the
  eye-width line, as `tx_stage_data_dependent_note` says. Keep the draft's ideal-stage control: the gate's
  own measurement of an ideal source with no clock error must give 1 less the pad's loss for that case
  (`pad_loss_and_band_by_case`), within a tolerance stated beforehand in `authority.json`; a gate whose
  measurement itself eats eye fails this control and gives no verdict.
- **The stage's jitter that is not data-dependent** is held to `tx_stage_uncorrelated_ui_pp_allotted`,
  measured exactly as `tx_stage_uncorrelated_note` says: each supply tone on, against a run with the supply
  clean, at eight or more phases of the tone; each crossing's displacement, largest less smallest; the worst
  tone taken; no mean taken out; plus 2Q times the random part from noise over the note's band, or from a
  transient with noise over the note's count of crossings. The sum is held to the allotment and printed
  beside `tx_stage_uncorrelated_ui_pp_line[rate]` (what the protocol's limits leave; a report). A run with
  no tone, with fewer phases or with no noise does not pass. The README states what this cannot show (the five sentences of PLAN.md section 12
  under A5, each of which is also a limit in the targets file).
- **Height, swing, de-emphasis and common mode are lines**: `eye_height_min_mv`; `swing_full_mv_pp` (a
  window, measured as `swing_note` says); `deemphasis_window_db[rate][level]` (measured as `deemphasis_note`
  says; the gate's own tolerance in `authority.json` goes); `ac_common_mode_max_mv_pp[rate]`. The 6 dB cases
  at 2.5 Gb/s are simulated for the eye and are not PCI Express cases: the de-emphasis window has no entry
  for them, and the gate says so and does not invent one.
- **Reported, no line**: the idle common mode; return loss; the smallest lone pulse for each case at 5 Gb/s
  (the narrowest one-UI pulse between opposite neighbours, at the pad, crossing to crossing).
- The passing control at 5 Gb/s is owed. If no stage of yours meets the 5 Gb/s lines at the slow corner,
  the gate's pass branch is shown at the lower line and said so; report the best 5 Gb/s figure you reached,
  what limits it, and what you tried. That report goes to the owner as it stands.

## F4, the rotator and dividers

- Its lines are unchanged. A whole run of about eight hours is not a gate a parcel can use: cut it as (5)
  says, and say what the cut run can no longer see.
- No stub passed (the transistor dividers). The passing control is owed, or the report of F3's last point.

## Report

Your last message, headed `# GF<n> revision report`: the commit; each numbered point above and each point
of your gate's section, done or not and why; your list of what the gate cannot see and where each item
ended; the times measured; the break run's baseline and count; the proposed registry entry; every place
this brief did not fit the gate or the targets file; what is unverified. An interim sentence as the last
message loses the report.
