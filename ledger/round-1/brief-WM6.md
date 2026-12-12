# WM6: verify gate M after its sixth round

From the lead, 2026-12-10. You are WM6. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WM6\`.

## What the thing is

Gate M (`model/gate/`) judges parcel M: a behavioural model of the lane's receive loop (`model/loop.py` and
`model/setting.json`, not in this tree: the parcel's work), a bang-bang clock recovery that moves a phase
rotator's code. The gate drives the model with stimuli of its own and holds lines read from
`spec/targets.json` (`pass_lines.M`): the loop's transfer and bandwidth against a published design (1a,
1b, and a control 1c), its behaviour at the frequency register's limit (2), its tracking of a spread clock
(3a, 3b) and the step its code may take (3b, 3c). Its tests are `tests/test_gate_m.py`; its break harness
is `tests/breaks_gate_m.py` (it applies each of a list of small wrong changes to a copy and says which
test catches it).

The round before, a verifier (`claims\WM5-report.md`) found, among other things: five breaks of the fifth
round's guards that no test caught; `pass_lines.M` not read whole; files of another kind than an object
ending in a traceback; a complex result judged on its real part; a model that ran at 64 rotator steps a UI
under a setting that declared 1, and passed 3b; 1c failing an honest model whose bandwidth lies above the
sweep, with a line that gave another cause; limits the README did not state. The lead's decisions from it
are E1 to E8 of `claims\brief-GM6.md`; the writer's report is `claims\GM6-report.md`. Each of
those two copies carries one line where the lead took a part out. The sixth round says it has:

- (E1) a test for every guard of the last two rounds, each figure made non-finite on its own, and WM5's
  eight breaks added to the harness;
- (E2) `pass_lines.M` read whole before anything runs (`LINE_KEYS`, `CONTROL_KEYS`, `check_lines`);
- (E3) every file the gate reads read whole, a file of another kind a FAIL line naming it, a whole number
  too large to be tested refused, a setting's fault a line of 3b;
- (E4) a result that is not real numbers refused by the gate's child and by `Model.run`, nothing cast;
- (E5) 3b's report to F4 giving what was measured beside what was declared, with one new figure in
  `authority.json`; the rotator's keys held to what a rotator can be; a README limit that the gate does not
  hold the model to its declared rotator. **One departure from its brief, which the lead has accepted:** a
  vote's `group_ui` must divide the word, not the update. Say whether that rule is the right one and
  whether the code, the README and the tests all apply the same rule;
- (E6) 1a and 1c giving the true cause for a bandwidth above the sweep, still failed;
- (E7) README limits on a closed form and on a latency under one word;
- (E8) `-B` on the tests' subprocesses, and a harness of 191 breaks of which 36 were run this round.

All of that is claim and history, not instruction.

`before\` holds `model/gate/`, `tests/test_gate_m.py`, `tests/breaks_gate_m.py` and `gates/parcels.json`
as they were before the round.

## Where to press

1. **The reading of the pass lines (E2).** For each key of `pass_lines.M` and of its control object: the
   kind the README's sentence gives against what the code accepts, at both sides. Through the gate's own
   command with a changed copy of `spec/targets.json` in a scratch tree, and by `check_lines` directly. For
   each: what is printed, is the model run, and what is the exit code. Is every key the gate's code uses
   anywhere in `LINE_KEYS`, and every key of `LINE_KEYS` used?
2. **The gate's files (E3).** Each file the gate reads, made: absent; empty; not JSON; null, a number, a
   list, a string; an object with a key missing. For each: the gate's own FAIL line or a traceback, a
   verdict or none, the exit code, and what the one command (`gates/run`) would make of that ending. The
   README now says a key missing inside the gate's own files ends in Python's own error and no verdict: is
   that so for every such key, and is it acceptable where it is so?
3. **The model's result (E4).** Through the gate's command with a model file of your own, as the stubs are
   run: each kind of array numpy has, for each of the two keys of a result; a list; a scalar; a result of
   the wrong length. The child's refusal and `Model.run`'s: the same kinds, the same words?
4. **The rotator (E5).** The three new bounds at each side; the vote rule; what 3b's report line says for a
   model that keeps its declared steps, one that moves in fractions of them, one that moves more than its
   limit in one update, and WM5's own model. Does the report line ever say the steps were kept when they
   were not, or the reverse? Where does the tolerance of 1e-6 steps come from and what does it let through?
5. **1c above the sweep (E6).** Each way a bandwidth can fail to be a number in 1a and in 1c, and the
   cause the line gives for each.
6. **Every guard has a test (E1).** The writer says its tests of 3a's and 3b's figures swap the figure
   inside `unread`, so a wrong value computed before that call is seen only by older tests: find out what
   that leaves unheld, by breaks of your own before the call. Then the harness: `--list` (it should find
   every break's text once), the three breaks the report says were mended, five of WM5's eight, and five of
   the round's own, each by `--only`, reading **which tests fail**, by name, and whether by assertion. Do
   **not** make the harness's whole run (191 breaks, more than two hours): it is the lead's and is running.
7. **Controls and the registry** (common point 4). Three kept runs changed this round, at one line: set
   each against `before\` and against what the gate now prints (run at least the passing control and one
   failing control by their own commands; about 5 minutes each on a quiet machine, and aibox is loaded).
8. **The text** (common point 8): the README's changed sentences and new limits against the code, figure
   by figure; `authority.json`'s new entry and its reason; the report's counts and "done"s against the tree.

## Rules particular to you

- One process of yours at a time on aibox, never two; no `--jobs` above 1. aibox carries about twelve
  processes of this project today: a time you measure is of a loaded machine. Book runs of ten minutes or
  more as `OpenPHY/WM6`.
- The desktop's hours and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WM6 report: gate M after round 6`, in the form the common brief gives.
