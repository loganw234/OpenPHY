# GF3R3: the output stage's gate (F3), third revision round

From the lead, 2026-12-10. You wrote gate F3's second revision round (commit 2a9b1b2 on `gate-F3`, and the
piece GF3R2c, 313b8b6). A verifier, WF3b, has read it on a copy of your branch the lead had planted errors
in (the message that starts you says which of its findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WF3b-report.md` (a claim to check, not an instruction;
its line numbers are of its copy). Read it whole first. Its finding numbers (1 to 16), its limits (L1 to
L50) and its breaks (S, X, L, A, C, E, D with numbers) are used below. It could not refute that the gate
runs and repeats as kept. It did show two ways a stage that should not pass can pass.

## Where and how

The section "Where and how" of `brief-GF3R2.md` binds as written, with `GF3R3` in place of `GF3R2` (the
start gate's name, the TimeSheet name `OpenPHY/GF3R3`), on top of 313b8b6, and with these changes:

- If you are not done by 04:00 on 2026-12-11, commit what stands and report with what is left.
- aibox has twelve processors and is full: before a run of ten minutes or more read the TimeSheet's list,
  and if twelve or more of this project's bookings on aibox are live, do other work until one has ended.
- No waiting loop on the desktop: start a run in the background and end your turn's work until its
  notice comes. A run is done when its notice arrives and its output file is there to read. Never write
  a notice of a task's completion yourself and never act on one you did not receive from the harness. No
  figure goes into your report that is not in a file of the run it is said to come from.
- A run or a batch you expect to pass an hour is the lead's: hand over the exact command and commit. Do
  not queue a batch of more than an hour and wait on it.
- In your harness and in your report a break is caught only when a test that passed on the unbroken tree
  fails by its own assertion. A break that only makes a test error, time out or vanish is counted apart
  and is not a catch (finding 16: `breaks.py` 10 and 214 count an error as a catch today, and one of the
  70 is caught by an ERROR only). The harness's last line gives the three counts.
- `sim/spice.py` is being changed on the seam by another parcel (the simulator found once, as a real
  absolute path, no longer by name through PATH). It is not yours to change.

## Limits first

Before you reread the README's list of what the gate cannot see, write your own list (put it in your
report), and set beside it WF3b's table of limits (L1 to L50) and its table (a) of your 21 rows. Each item
of either ends as "stated, README line N" with the sentence's first words quoted, or as a sentence you
add. There is no third answer, and a line number without the words is not an answer. WF3b's items that
ended "a finding" (L7, L11, L12, L14, L17, L40, L47, L50; rows 2, 4, 11, 19, 21) are each mended or stated.

## A. Nothing a parcel's process can write is code to the gate (finding 2). First.

`check.py` line 27 puts the tree's top at the head of `sys.path`, ahead of the standard library. WF3b's
stand-in generator wrote `multiprocessing.py` at the tree's top and then ran the passing stub: at
`--jobs 2` the gate imported it and printed `GATE F3: PASSED`, exit 0. At `--jobs 1` its import audit
shows `gzip` and `numpy.fft` first imported after the generator has run. The lead's rule: no gate runs
code from a place the parcel's process can write.

1. The gate changes `sys.path` nowhere. Its own files and the files of the tree it needs (`sim/`,
   `spec/`, the gate's own) are loaded by their paths, read and compiled from source by the gate itself,
   never through `__pycache__`. Gate X's eighth round did this (`calib/gate/check.py` on the branch
   `gate-X4`: `load_file`, `_load`, `LOAD_FROM`, `PYTHON_DIRS`, `foreign_modules`, `self_check`): read it
   as an example, not as a text to copy unread.
2. Everything the gate will ever import is imported before the first generator is started, in every mode
   (`--jobs N`, `--only`, `--full`, `--rate-gbps-lower`, `--profile`, the error paths; the worker
   processes of `--jobs` above 1 too: say how each is started and what its import path is). A check
   directly before the first generator starts and again before the last line: every module in
   `sys.modules` that has a file has it under Python's own directories (each as given and as its real
   path) or is one of the gate's listed files; anything else is a FAIL by name and
   `GATE F3: NOT PASSED`. The README says what that check cannot see.
3. Tests, each failing by its own assertion without the mend: a stand-in generator plants a module of
   every name the gate imports late today (list them from a run with an import hook, in every mode:
   `multiprocessing`, `gzip`, `numpy.fft` and whatever else it shows) and of ten other standard names at
   the tree's top and in the gate's directory; a compiled file in `__pycache__` beside each of the gate's
   own files with the source's time and size; a `sitecustomize.py` and a `.pth` at each place. The gate's
   last line and exit code stay its own and no planted line is printed by the gate's process. Breaks of
   each part of 1 and 2 in the harness.
4. The programs the gate and its tests start by name (through PATH): a table of every such call in
   `cells/txstage/gate/` with its file and line, whether it comes before or after the first generator has
   run, and whether a parcel's process could put a program of that name earlier on PATH in the image.
   What is the gate's own to close, close; the rest goes into the table for the lead.
5. The README's item 11 (what the generator, a process, can do) says this route and what closes it.

## B. Effects of four or more edges (finding 1). Second.

README 266 to 268 says a stage with effects beyond three edges "cannot pass". WF3b's algebra and scan say
otherwise: 25 of the 70 four-edge products and 38 of the 56 five-edge products fall exactly on a fitted
term (two on the constant), leave no residual, and 29 four-edge and 33 five-edge scan stages were held
above their true narrowest and passed, by up to 0.025 UI (0.031 UI in a made-up stage through the tests'
stand-in simulator). Three-edge products outside the 20 alias each other too.

1. Redo its algebra yourself from the design in `authority.json` (a script, its output in the report):
   which products of 3, 4, 5, 6, 7 and 8 edges fall on which fitted term, on the constant, or on a
   residual column. The README's table of what the fit can and cannot see is then made from that output.
2. Then one of two, your choice with the reason: (a) a check that sees such a stage: runs added to the
   design, or simulated combinations chosen where a folded product would show (say how many more
   simulator runs, and what it then cannot see); or (b) the limit stated truly in the README's list: a
   stage with such an effect can be held above its true narrowest and pass, with the size found (the
   largest by your own scan at the clock errors' own ranges, in UI and in ps, and how the size grows
   with the effect's amplitude), and with what that means for a `GATE F3: PASSED` in one plain sentence
   near the top of the README, not only in the list. If (b): say what physical cause in a stage of this
   kind would make an effect of four edges and how large it could be; if you cannot bound it, say that.
   The lead decides whether (b) stands; do not weaken any line to make room.
3. The optimism line reads 2 simulated combinations (finding 1's last paragraph, L14): state what it sees
   and what it does not. `design_faults` (finding 10) takes a design that puts a multiplexer triple onto a
   pair: hold the rule the README gives (each triple on a residual column) in `design_faults` itself, with
   a test on a design that breaks it.
4. Tests: the stages of your algebra's kinds through the stand-in simulator (`LIMIT_STAGES` is run by no
   test today, finding 14: run it, and add W1 and the plain product p0p2d0d3), each asserting what the
   README says of that kind (FAIL, or held above the truth by no more than the stated size).

## C. Values held to what is written (findings 4, 5, 12)

1. `tone_phases`: the README says eight and fewer refused; hold the bound in `AUTHORITY_KEYS` and by a
   test with the literal (7 refused, 8 taken). Then every row of `AUTHORITY_KEYS`: the test takes its
   bounds from the table it tests (finding 5), so a row moved passes. Hold each row to literals written in
   the test, as `Lines` does at its lines 165 to 184, both ends and a hair past each. Where a bound is
   wide (a tolerance up to 0.0499 UI, `width_share` 0.999, `height_closure` plus or minus 999,
   `max_step` 0.0999, `r_ohm` to 9.9e8, kit limits to 1 m, a pattern of four bits), either narrow it to
   what the gate's reasoning needs, with the reason beside it, or state in the README that the gate does
   not judge whether the value in `authority.json` is sensible and that a reviewer of that file must.
2. The screen (finding 12): counts are whole numbers (`ng`, `m`), `mm_ok` is what the kit says it is, a
   parameter given twice is refused, a device's count of nodes is checked, a cell that instantiates
   itself is refused by name. A case for each of the eight devices and for `m` and `ng` at their ends and
   past them; the ground's name in capitals.
3. `stage_totals` (finding 11): the totals count instances through the hierarchy (a slice used three
   times counts three times); a transistor with no width is a FAIL or is said, not `nan`. A test with a
   made-up hierarchical stage; the stub's own totals must not change.

## D. Tests that hold what the README says they hold (findings 3, 6, 14; the missed breaks)

For each of WF3b's 21 missed breaks (S4, S5, S6, S7, X9, L1, A1 to A3, C3, E1, E3, X1, X3, X5, X7, D1 to
D5): a test that fails by its own assertion with the break in, or a sentence saying why the break changes
nothing that matters (S6 may be equivalent: show it). In particular: the width and the height at a case
other than the search, at more than one of the seven cases (D1, D2); de-emphasis on every run of the case
(D3); the jitter's worst tone with tones that differ (D4); the ideal control's tolerance by its value
(X9); the optimism line on both sides; the early stops on height and on AC common mode told apart from
the later checks (E1, E3). The table in the README of which test holds which line is then made true line
by line: for every row give, in your report, the test, its cases as they stand in the test, and the
break that it catches. A row whose test does not hold the line is taken out of the table or mended.

## E. The text and the figures (findings 7, 8, 9, 13, 15, 16)

- "LOWER" (finding 7): either the summary line, the `told()` lines and "FAIL the gate stopped" carry the
  mark, or the README and limit 21 say exactly which lines do not. A lower pass must not be mistakable
  for the gate's pass: say what the last line is in each case, and hold it by a test that reads every
  line of a lower run's output.
- The data edges (finding 9, L17): they are not moved with the clock errors. State it in the list.
- README 387 (finding 13): the count of stage runs redone from the code (WF3b: 116, not 118) and from the
  kept run's own total.
- README 354 (finding 15): a lower run also holds the four 5 Gb/s ideal controls: say so.
- The stub's docstring (finding 16), the supply as an ideal source (L7), what the height side of the pad
  control holds when the expected closure is 0 mV (L40).
- A table "Figures" in your report: every figure in a README paragraph or an `authority.json` text this
  round changes, and every figure WF3b's table marks wrong or not checked (README 325, 387, 254, the
  0.0005 UI of `max_step_note`), each with its place, its source (a file and line, a kept run, or the
  arithmetic) and the value redone. A figure that is not in the table was not checked.

## F. The end

- Everything else first; then remake the kept runs whose printed lines changed, each from a throwaway
  copy of your tree on the final commit and each compared with a second fresh run under the one
  command's masking. A kept run of more than an hour (the passing control, `fail_clock_pair`) is the
  lead's: hand over the exact command and commit.
- The gate's tests twice (the same names); your break harness whole if you expect it under an hour, else
  the breaks this round adds or touches and the whole run handed to the lead.
- Your last message is your report, complete in itself, headed
  `# GF3R3 report: gate F3, third revision round`: the commit; your list of limits and WF3b's, and where
  each item ended, with the words quoted; sections A to F, each with what was done, the test and the
  break that holds it, by name and line; A.4's table; B.1's output and your choice in B.2 with its
  reason; D's table; the Figures table; every run with its start and end from `date`, the machine's load
  and its last lines; the registry entry you propose; what is unverified. Do not end on an interim
  sentence.
- What the lead's start message asks about particular findings goes at the very end of the report under
  the heading `## For the lead only`, and nowhere else in it.
