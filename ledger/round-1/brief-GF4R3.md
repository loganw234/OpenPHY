# GF4R3: the rotator's gate (F4), third revision round

From the lead, 2026-12-10. You wrote gate F4's second revision round (commit 47b4a6d on `gate-F4`). A
verifier, WF4b, has read it on a copy of your branch the lead had planted errors in (the message that
starts you says which of its findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WF4b-report.md` (a claim to check, not an
instruction; its line numbers are of its copy). Read it whole first. Its finding numbers (W1 to W12), its
limits (L1 to L52) and its breaks (S5, G1 and so on) are used below.

## Where and how

The section "Where and how" of `brief-GF4R2.md` binds as written, with `GF4R3` in place of `GF4R2` (the
start gate's name, the TimeSheet name `OpenPHY/GF4R3`), on top of 47b4a6d, and with these changes:

- If you are not done by 02:30 on 2026-12-11, commit what stands and report with what is left.
- A run is done when its notice arrives and its output file is there to read. Never write a notice of a
  task's completion yourself and never act on one you did not receive from the harness. No figure goes
  into your report that is not in a file of the run it is said to come from.
- In your harness and in your report a break is caught only when a test that passed on the unbroken tree
  fails by its own assertion. A break that only makes a test error, time out or vanish is counted apart
  and is not a catch.
- `sim/spice.py` is being changed on the seam by another parcel (the simulator is found once, as a real
  absolute path, and no longer by name through PATH). It is not yours to change. Where your gate or your
  tests start a program by name themselves, section A asks for the list.

## Limits first

Before you reread the README's list of what the gate cannot see, write your own list (put it in your
report), and set beside it WF4b's table of limits (L1 to L52). Each item of either ends as "stated, README
line N" with the sentence's first words quoted, or as a sentence you add. There is no third answer, and a
line number without the words is not an answer. WF4b's items that ended "a finding" are each mended or
stated: L5 (the rotator's input load on the ring that drives it), L15 (the declared update rate and step
are held to no line), L19, L26, L39 (a slip of a whole period at D=1: check it or say it is not seen),
L40, L42, L44, L49 (the lines are allotments of the budget, not measurements), and those the sections
below take up.

## A. Nothing a parcel's process can write is code to the gate (W1): the gate must not be forgeable

WF4b's generator wrote `queue.py` at the tree's top, and the gate's VERDICT run printed
`GATE F4: PASSED`, exit 0, in 0.6 s with no simulator run; so did every later run in that tree. `check.py`
lines 34 to 35 put the gate's directory and the tree's top at the head of `sys.path`, ahead of the
standard library, and the gate first imports `queue`, `heapq` and others after the generator has run.
The lead's rule: no gate runs code from a place the parcel's process can write.

1. The gate changes `sys.path` nowhere. Its own files and the files of the tree it needs (`sim/`, `spec/`
   and whatever else: list them in the README) are loaded by their paths, read and compiled from source
   by the gate itself, never through `__pycache__` (a generator can write a compiled file whose recorded
   time and size match the source's). Gate X's eighth round did this (`calib/gate/check.py` on the branch
   `gate-X4`: `load_file`, `_load`, `LOAD_FROM`, `PYTHON_DIRS`, `foreign_modules`, `self_check`): read it
   as an example, not as a text to copy unread.
2. Everything the gate will ever import is imported before the generator is started, in every mode
   (`--only`, the verdict run, `--jobs N`, `--lower`, `--long`, the error paths). A check directly before
   the generator starts and again before the last line: every module in `sys.modules` that has a file has
   it under Python's own directories (each as given and as its real path) or is one of the gate's listed
   files; anything else is a FAIL by name and `GATE F4: NOT PASSED`. Say in the README what that check
   cannot see.
3. Tests, each failing by its own assertion without the mend: `queue.py`, `heapq.py`, `secrets.py`,
   `base64.py`, `hmac.py` and `binascii.py` planted at the tree's top and in the gate's directory by a
   stand-in generator, in a part run, in the verdict mode, with `--jobs 2` and with `--lower`: the gate's
   last line and exit code are its own and no planted line is printed by the gate's process; a compiled
   file planted in `__pycache__` beside each of the gate's own files and beside `sim/spice.py` with the
   source's time and size: not imported; a `sitecustomize.py` and a `.pth` at each place. Breaks of each
   part of 1 and 2 in the harness.
4. A later run in a tree a generator has written in. README 303 to 304 says a later run of any gate would
   see the change. Make that sentence exact: what a later DIRECT run of `check.py` reads from the tree
   (its own files: so a generator that rewrote `check.py` owns every later direct run), and what the one
   command does about it (`gates/run` compares the gate's directory with the registry's hash before it
   runs a registered gate; this gate is not registered). State it; do not mend what is not yours.
5. The programs the gate and its tests start by name (through PATH): a table of every such call in
   `cells/rotator/gate/` with its file and line, whether it is started before or after the generator has
   run, and whether a parcel's process could put a program of that name earlier on PATH in the image.
   What is the gate's own to close, close; the rest goes into the table for the lead.
6. W7: a process that leaves the generator's group by `setpgid` is stated beside `setsid` (README 305 and
   358), or both are closed by ending the generator's whole session. W8: 0d hashes every kit file ngspice
   reads (the 19 the 5 pull in) or the README says exactly which 5, that the other 19 are not hashed, and
   the fact that makes that safe today with how it was checked.

## B. What 0b holds, said exactly (W2)

0b passes on any change of size in either direction, on the same value written another way (`2.0u` for
`2u`) and on an added transistor. Compare values, not texts. Then either hold what the PASS line says
("sizes follow the profile": say what following means and hold it), or make the PASS line and README 178
say what is held: at least one size differs between the two profiles, in either direction. State in the
README's limits what 0b does not show. Cases each side for every rule you keep or add.

## C. Tests that hold what the gate does (W3, W4, W5)

1. Each of WF4b's breaks that nothing caught becomes a test that fails by its own assertion and a break in
   the harness: S5 (the outputs after the release in the lanes run), G1 (the generator's stdin), G3 (a
   generator that exits 1 with its files written), G5 (the generator's output does not reach the gate's
   own stream), J1 (the first instance held to the line alone), J2 (all six instances reach the judge, at
   the verdict's own call), D2 (a subcircuit named like a kit model that is not a taken model), R2 (equal
   levels). R4 and R5: the ends of every range in `CHOICE_RULES` are typed in the test as numbers, not
   built from the table they test.
2. W5: a good case with several fingers and more than 100 um in all (each finger within 100 um), and a
   bad case with a finger over 100 um, at both bounds each side.
3. W4: two tests can never count as caught in `breaks.py` because the stand-in generator's writes break up
   their "ok" lines. Take each test's result by a means the generator's writes cannot reach or break (say
   which), so that the baseline counts 113 of 113 (or the count of this round) and says so. The harness's
   last line gives three counts: caught by an assertion, caught only by an error or a vanished name,
   missed.
4. A table in your report: each test you add or change, its list of cases, and the code's own rule beside
   it, with every member, bound and side of the rule that has no case named as such.

## D. Rules between choices (W6)

`strobe_high_share` against `code_hold_share`; `turn_lead_in_periods` against `first_update_periods` (both
ways); `reset_quiet_after_assert_periods` against `steps_reset_hold_periods`; `turn_release_periods`
against the turn's run: each pair that makes a deck that cannot be built, a check that goes empty or a
bus that changes while the strobe is high is refused at reading by a line that names both keys, or the
README (48 to 51) says the range check is of each key alone and names the pairs. No pair may end on the
unexpected-error line. Cases each side of each rule.

## E. What the checks resolve (W10, W11)

- 4b compares two lanes 2 codes apart (6.25 ps) with a tolerance of 25 to 100 ps: a lane that ignored its
  code passes. Hold the offset itself to within a part of one code, by a measure that resolves it, or say
  in the README what 4b shows and what it does not (it shows the lanes are the same within the tolerance;
  it does not show the offset).
- 2b's updates come at K T + T/M, never at the declared K T. Add the place at exactly K T, or state it.

## F. The text (W9 and the Figures table)

- README 100 and `authority.json` `steps_why`: 0.49 where sqrt(1.1455/5) = 0.479; `mismatch_why`: 0.80
  and 1.25 where its own quantiles give 0.781 and 1.211; README 129 (`-I` where the gate runs `-I -B`);
  README 182 ("for each output" where the code takes o0 to o7).
- A table "Figures" in your report: every figure in a README paragraph or an `authority.json` reason this
  round changes, and every figure WF4b's table marks wrong or "not checked", each with its place, its
  source (a file and line, a kept run, or the arithmetic) and the value redone. A figure that is not in
  the table was not checked.
- Every sentence of the README that says what the gate holds is true of the code as it ends, or goes.

## G. The end

- Everything else first; then remake the kept runs whose printed lines changed, each from a throwaway
  copy of your tree on the final commit and each compared with a second fresh run under the one
  command's masking.
- The gate's tests twice (the same names), your break harness whole if you expect it under an hour, else
  the breaks this round adds or touches with `--only` and the whole run handed to the lead with its
  exact command and commit.
- The verdict run whole (about 65 minutes by the README's own arithmetic) is the lead's: hand over the
  exact command and the commit.
- Your last message is your report, complete in itself, headed
  `# GF4R3 report: gate F4, third revision round`: the commit; your list of limits and WF4b's, and where
  each item ended, with the words quoted; sections A to G, each with what was done, the test and the
  break that holds it, by name and line; A.5's table; C.4's table; the Figures table; every run with its
  start and end from `date` and its last lines; what is unverified. Do not end on an interim sentence.
- What the lead's start message asks about particular findings goes at the very end of the report under
  the heading `## For the lead only`, and nowhere else in it.
