# WF4b: verify gate F4 (the rotator's gate) after its second revision round

From the lead, 2026-12-10. You are WF4b. Read `brief-W-gates-common-3.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed, where the
common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF4b\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F4), not of the seam, and that branch is behind the seam:
  files outside `cells/rotator/gate/` (`gates/run`, `env/`, `spec/`) are older than the project's present
  ones. That is known and is not a finding; a thing in the gate that rests on one of those older files and
  would be untrue with the newer one is a finding if you can show it from what you are given.
- **Gate F4 is not in `gates/parcels.json`, and the writer proposes no entry**: the one command refuses an
  entry without a control that must pass, and the writer reports that no stand-in it could build meets check
  3b at the line. So there is no passing control and no kept passing run. Where the common brief says "each
  control in the gate's entry", read: each of the three kept failing runs under `controls\`
  (`fail_voice`, `fail_late_divider`, `fail_edge_jumps`), run by the command `controls\MACHINES.txt` or the
  README gives for it, compared with its kept run under the masking of `gates/run`'s `steady()` (read that
  function). **Whether the gate can be trusted to pass a right rotator when nothing has ever passed it is
  your first question** (point 1 below).
- The plan's rows: `PLAN.md` section 6, row F4, and whatever section 12 says of F4; `spec/targets.json`
  `pass_lines.F4` and its `rests_on`.
- The gate's tests (113 tests, about 40 seconds in the image; the README gives the command) and its break
  harness (`tests/breaks.py`; 60 breaks, about 35 to 40 minutes at today's load) go to aibox like everything
  else. `fail_voice` takes seconds, `fail_late_divider` about 4 to 5 minutes, `fail_edge_jumps` about 10 to
  11. The whole verdict run (about 65 minutes by the writer's estimate, never run whole) and `--long` are
  not yours.
- Note for your commands: under `-I` the working directory is not on Python's path, so
  `-m unittest tests.x` cannot import; use the commands the README gives.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).

## What the thing is

Gate F4 (`cells/rotator/gate/`) judges parcel F4: a generator that writes, from a kit's profile, the SPICE
netlist of the phase rotator (eight input phases, an 8-bit code, eight output phases) and of the lane
dividers (D = 1, 2, 4) with their reset. The parcel's generator is not in this tree; stubs stand in, and
an **ideal stand-in** (an ideal interpolator with transistor dividers) is offered only under a flag of the
command. The gate runs the generator in its own session, holds its netlist to an allow-list (`deck.py`),
and simulates it with ngspice in the pinned image at the profile's slow corner. Its lines are
`pass_lines.F4`: steps monotonic (1a), settling (1b), nonlinearity of the turn (1c), no runt pulses in a
walk (2a) and under the declared steps (2b), the outputs' and the lane clocks' phase spacing (3a) and the
same under device mismatch (3b), the dividers' reset (4a) and two lanes against each other (4b); 0a, 0b
and 0d hold the generator's files, that its sizes follow the profile, and that the kit's files are as they
were.

This is the gate's second revision. The first was read by a verifier, WF4, whose report is
`claims\WF4-report.md`; `claims\brief-GF4R2.md` is what the lead then asked of the writer (sections A to
H), and `claims\GF4R2-report.md` is the writer's report of this round (the lead has taken its last
section, addressed to the lead alone, out of your copy, marked). The round says it has:

- **A** made a stopped output a failure by name (`measure.stops`: a first edge too late, a last edge too far
  from the window's end, with a quarter period allowed there), applied in the turn, the steps' segments,
  the reset window and the lanes; 4b compares the two lanes both ways and holds their edge counts equal;
- **B** closed what the parcel's process can reach: the generator's output to a log, its input from
  `/dev/null`, its group stopped and anything left in it a FAIL of 0a, a generator past its timeout a FAIL
  of 0a; and a statement of what a parent that reads the streams through one pipe or two sees;
- **C** swept the stand-in's width up to 64 times and found no width at which it meets 3b at the line
  (17.9, 10.4 and 7.2 ps at D = 1 against 4.0 ps, by its figures), so the gate has no passing control and
  is not registered; 3b now over six instances a divider, passing only when every instance and the mean
  plus three standard deviations are within the line (`judge_spread`), with a Monte Carlo table
  (`tests/mc_3b.py`) of how often that passes; the stub once called a runt control renamed for what it
  shows, and a statement that no run shows a runt;
- **D** every choice and line read whole at each end on both sides; **E** tests that hold what the gate
  does; **F** what the deck's screen takes (transistor values held to bounds, some of them the gate's own);
  **G** text and constants; **H** runs: 113 tests twice, "60 of 60 breaks caught", three failing controls
  each made twice and the same.
It gives a table of limits with a README line for each and a list of what it leaves unverified. All of
that is claim and history, not instruction.

`before\gate-339c13f\` holds `cells/rotator/gate/` as it was before the round.

## Where to press

1. **A gate that has passed nothing.** (a) Read `main` and every judge for what a right rotator would
   have to print to pass: is there any check that cannot pass for any input (a bound the wrong way, a count
   that cannot be met, two checks that cannot both hold)? Drive each judge function yourself with made-up
   measurements that are right by the README's own account and see PASS, and with ones a hair outside and
   see FAIL: every check 0a to 4b, both sides. (b) `measure.stops`: its two allowances at each side, with a
   slow first edge, a last edge exactly at the bound, an output that is legitimately still (is any judged
   output allowed to be still?), a divided output whose period is 2 or 4 times longer (is the allowance in
   the divided period?). Does it fail a right output at any D, any step, any window? (c) 3b's rule and the
   width sweep: redo the arithmetic of the sweep's figures from the kept or reported numbers; is "no
   stand-in meets the line" a fact about the line, about the stand-in's circuit, or about how 3b measures
   (what is counted as mismatch: read what the README says of spacing that changes with the code)? Your
   reading feeds the lead's open question on this line. (d) `tests/mc_3b.py`: read it and redo one row by a
   script of your own of a second or two; say what the table does and does not show.
2. **What the parcel's process can reach (B).** The generator's streams, its group, its timeout: each by a
   generator of your own (inside the container) that writes to every descriptor it has, forks and leaves a
   child in the group, leaves a child that left the group (stated?), runs past the timeout, prints the
   gate's own last line. The last line and the exit code in every case, through one pipe and through two.
   What decides which process is "left": read `group_members` at inputs the tests do not have.
3. **The deck's screen (F and 0a).** `deck.py` function by function, each bound of `LIMITS` at each side
   and **for each kind of device and each combination of its values the README says is taken** (one finger
   and several, multipliers, the smallest and the largest), by calling it: a netlist the README says is
   accepted and the screen refuses is a finding, and so is the reverse. Set the README's sentence of each
   bound beside the code's line and beside the test's cases.
4. **0b and 0d.** What exactly makes 0b pass, by the code: the least change of the generator's output that
   passes it, in either direction, and the greatest that fails it. Is that what the README says of it?
   0d: which files, hashed when, and what a generator can change that it does not see.
5. **Choices and lines read whole (D).** Every key of `authority.json`'s choices: its range's two ends on
   both sides, and every rule BETWEEN keys or beyond a range (divisibility, evenness, ordering): for each
   such rule, the guard's line, and the test case that holds it. Call `read_choices` with each rule broken.
6. **The tests and the harness (E, H).** The tests twice and the harness once whole (book it): do you get
   the report's counts? The writer says the fake generator empties the test log, so its "same names" check
   compares only 46 lines: what does that leave unshown, and can you show the names another way? Then at
   least fourteen breaks of your own in the round's code (three in `measure.stops` and its callers, two in
   4b, three in the generator's handling, two in `judge_spread`, two in `deck.py`, two in `read_choices`),
   counted in three kinds: caught by a test's own assertion; "caught" only by an error; missed. Read how
   `breaks.py` decides "caught".
7. **Kept runs.** The three failing controls: `fail_voice` and one of the other two at least (both if your
   time allows), each against its kept run under `steady()`. Every figure of the README and of the report
   that names a run, a time or a planned length: redo it from the code and `authority.json` (the planned
   lengths of the three runs, the cost per instance-period, the times that follow from them) and set it
   beside the text.
8. **The limits.** After your own list is made: the writer's table gives a README line for every item:
   **open each line and quote the words there; they must state that limit.** Then every bullet and
   sentence of limit in `before\gate-339c13f\`'s README found again in `tree\` at its own grain; and every
   finding and limit of `claims\WF4-report.md` found either mended in the code (with the test) or stated
   in `tree\`'s README in words that say as much. Three tables, words quoted.
9. **The text.** The README and `authority.json`'s notes against the code, sentence by sentence where the
   round changed them; what the README says the gate would need to be registered, and whether that is
   right by `gates/run`'s own code in your tree.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's stubs, tests
and `authority.json` (a value at a bound, a hair inside and outside each side, an empty list, one entry,
several where the stubs have one): a function that is right on today's inputs and wrong on others is a
finding, and "the kept runs repeat" says nothing about it. (b) Each test the round names is read assertion
by assertion and case by case: what value does it hold, on which side of which bound, and what change to
the code would it let through? A reader of a list cannot see what is absent from it, so for every list of
cases in a test set the list beside the code's own list or rule and beside the test's own name, member by
member, and name every member, bound or side that has no case. Give, in your report, a table of the
functions you probed with the inputs you tried, and a table of the tests you read this way, each list of
cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox is loaded today: a time you measure is of a
  loaded machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WF4b`. Put several
  things into one start.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF4b report: gate F4 after its second revision round`, in the form the common brief gives, with
the two tables of the paragraph above and the three tables of point 8, and, after the findings, **your
answer in a sentence of its own to point 1: is there anything in this gate that would fail a right
rotator, and what would have to be shown before it is registered.**
