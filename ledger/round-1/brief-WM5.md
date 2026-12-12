# WM5: verify gate M after its fifth round

From the lead, 2026-12-10. You are WM5. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WM5\`.

## What the thing is

Gate M (`model/gate/`) judges parcel M: a behavioural model of the lane's receive loop (`model/loop.py` and
`model/setting.json`, not in this tree: the parcel's work), a bang-bang clock recovery that moves a phase
rotator's code. The gate drives the model with stimuli of its own and holds lines read from
`spec/targets.json` (`pass_lines.M`): the loop's transfer and bandwidth against a published design (1a,
1b, and a control 1c), its behaviour at the frequency register's limit (2), its tracking of a spread clock
(3a, 3b) and the step its code may take (3b, 3c). Its tests are `tests/test_gate_m.py`; its break harness
is `tests/breaks_gate_m.py` (it applies each of a list of small wrong changes to a copy and says which
test catches it).

The round before, a verifier (`claims\WM4-report.md`) found, among other things: check 1c printed PASS on a
peaking of infinity and a bandwidth that was not a number; Python's `max` let a not-a-number step sum
through; a setting that left out `max_steps_per_update` was read as one with no limit; boundaries no test
held; limits the README did not state. The fifth round (`claims\brief-GM5.md` is what the writer was asked;
`claims\GM5-report.md` its report at a stop part-way; `claims\GM5-final-report.md` its final report) says it
has:

- added `unread()`: every figure a line judges is tested for finiteness after the arithmetic and before the
  line, and one that is not finite is a FAIL naming it, never a PASS; in 3b each flag also needs the run's
  figures readable; the step sums go through numpy's maximum;
- made 1c fail, not "miss", on a bandwidth with no crossing;
- required ten keys of the parcel's setting, each of its kind (`SETTING_KEYS`), a missing or wrong one a
  FAIL line of 3b; `max_steps_per_update` may no longer be null;
- added tests at the boundaries WM4 named, and tests that each kind of floating-point trouble is heard;
- added eleven limits to the README and a section on the setting's keys;
- run 26 new or rewritten breaks (25 of 26 caught, then two mended and 2 of 2), the gate's 120 tests, the
  five controls against their kept runs, and parcel M's own model through the whole gate.

All of that is claim and history, not instruction.

`before\` holds `model/gate/`, `tests/test_gate_m.py`, `tests/breaks_gate_m.py` and `gates/parcels.json`
as they were before the round (commit 2f49414).

## Where to press

1. **Finiteness, figure by figure.** For every line the gate can print as PASS, name each figure the
   verdict rests on and say whether `unread()` (or `readable()`, or the comparison's own form) covers it.
   Then try it, through the gate's own way of taking a model (a model file run by the gate's command, as
   the stubs are) and by the gate's functions with made-up arrays: a recovered phase with one not-a-number
   early, one late, in the counted half and outside it; infinities of each sign; a frequency trace that is
   not finite while the phase is; a model that returns the wrong length, the wrong type, a complex array,
   an integer array. For each: what is printed, and can any line of that check still read PASS? What does
   the README's own sentence say is **not** seen ("the finite test reads the figures a line judges, not
   every number on the way to them"): find a case of it and say whether it matters.
2. **The setting's keys, each at its boundary.** For each of the ten keys: the kinds the README's section
   and `SETTING_KEYS`' words allow, against what the code accepts. Try, for each: the key absent; null;
   a boolean; a string of a number; zero; a negative; not-a-number and infinity; a float where a whole
   number is asked; a list. And for the two keys that are objects, each of their kinds with its own value
   missing or wrong. Say for each what the gate prints. A value the words refuse and the code accepts, or
   the other way, is a finding. Does an extra key (the parcel's has `lane`) change anything?
3. **1c.** The control must miss 1a's lines. What exactly now makes it PASS, FAIL, or give no verdict?
   A model whose doubled latency leaves no 3 dB crossing in the sweep: is failing it right, or does it
   fail an honest model?
4. **The step limit after `np.maximum`.** `steps_moved` at the ends of a trace (the round added a test);
   a sum that is not a number in 3b and in 3c; the slack's boundary.
5. **The round's tests, each against its name.** For every test the round added or changed (the diff of
   `tests/test_gate_m.py` against `before\`), read it against its name and docstring, at the boundary and
   on both sides. Then the breaks: make the two breaks the final
   report says were mended ("1c: no crossing taken for a miss (as before GM5)" and "GM5: a key left out
   not refused") by `--only`, and five of the other 24, and read **which tests fail**, by name, against
   what the report says catches each. Do **not** make the harness's whole run (160 breaks, about two
   hours): it is the lead's and is running.
6. **Controls and the registry** (common point 4): the five controls, each by its own command, against its
   kept run. The round says no kept run changed: is every kept run still what the gate as it now stands
   prints? (About 5 minutes each for the three long ones on a quiet machine; aibox is loaded today.)
7. **Parcel M's model.** The final report says the parcel's own files (not in your tree) passed the whole
   gate, 30 lines. You cannot run them. Say what in the tree does and does not bear that claim out (the
   passing stub and its setting; the README's sentence on the measurement by the sum).
8. **The text** (common point 8): the README's new section and its changed sentences against the code; the
   two reports' counts and "done"s against the tree.

## Rules particular to you

- One process of yours at a time on aibox, never two; no `--jobs` above 1. aibox carries about twelve
  processes of this project today: a time you measure is of a loaded machine. Book runs of ten minutes or
  more as `OpenPHY/WM5`.
- The desktop's hours are in the message that starts you.

## Report

Headed `# WM5 report: gate M after round 5`, in the form the common brief gives.
