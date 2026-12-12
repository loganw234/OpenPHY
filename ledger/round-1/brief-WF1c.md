# WF1c: verify gate F1 (the ring's gate) after its third revision round

From the lead, 2026-12-11. You are WF1c. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed, where the
common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF1c\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F1), not of the seam, and that branch is behind the seam:
  files outside `cells/ring/gate/` (`gates/run`, `env/`, `spec/`, `sim/`) are older than the project's
  present ones. That is known and is not a finding; a thing in the gate that rests on one of those older
  files and would be untrue with the newer one is a finding if you can show it from what you are given.
  One case is known: this branch's `sim/spice.py` starts the simulator by name through `PATH`, which
  another parcel mends on the seam's side. What the gate itself does about it in this round (it narrows
  `PATH` before the first generator) is the gate's own claim and is yours to press.
- **Gate F1 is not in `gates/parcels.json`**: the writer proposes an entry in its report
  (`claims\GF1R3-report.md`, "Registry entry", which points to the entry of the round before in
  `claims\GF1R2-report.md`; the lead has taken the proposed gate hash out of your copies, marked: the hash
  is taken at registration, by the lead). Where the common brief says "each control in the gate's entry",
  read: each control of the proposed entry, run by its command, compared with its kept run under the
  masking of `gates/run`'s `steady()` (read that function). Say whether the proposed entry is right
  (names, commands, must, kept runs), each command written out by you.
- The plan's rows: `PLAN.md` section 6, row F1; whatever section 12 says of F1; `spec/targets.json`
  `pass_lines.F1` and its `rests_on`.
- The gate's tests (the README gives the command; the writer says 122 tests) go to aibox like everything
  else. **The break harness whole (`tests/breaks.py`; the writer says 258 breaks and about 94 minutes on
  the loaded machine) passes an hour and is the lead's run, not yours**: you run parts of it by its own
  option for a part (the round added one: read it), and say which. The four controls took the writer, on
  the loaded machine: `fail_speaks` seconds, `fail_slow` about 8 minutes, `fail_unequal` about 20,
  `pass_ring` about 41. Run `fail_speaks` and `fail_slow`, and ONE of the two long ones (choose, and say
  why); the four in a row pass an hour and are the lead's to run at the merge.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).

## What the thing is

Gate F1 (`cells/ring/gate/`) judges parcel F1: a generator that writes, from a kit's profile, the SPICE
netlist of a four-stage differential ring oscillator with eight phases, tuned by a control voltage. The
parcel's generator is not in this tree; one stub generator with four variants stands in (`pass_ring`,
`fail_slow`, `fail_unequal`, `fail_speaks`). The gate runs the generator in its own session, holds its
netlist to an allow-list, and simulates it with ngspice in the pinned image. Its lines are `pass_lines.F1`
in `spec/targets.json`: the ring reaches the schematic line at the slow corner under the assumed
interpolator load; it covers a band at the fast corner; the spacing of its phases stays within a share of
a period (check 4, under the kit's mismatch model, decided over seeds in looks); and the random jitter
between edges one bit apart stays within a line (check 8, at 5 Gb/s). Two controls of the plan's row run
inside the gate (6a, 6b), and 5b and 5c hold what the generator may say and that sizes follow the profile.
Check 8 has four controls of its own (8n, 8a, 8b, 8c) and a ruling of the lead's for its verdict (PASS,
FAIL, NOT DECIDED counted as a FAIL, NOT JUDGED after a failed control).

This is the gate's third revision. The second was read by a verifier, WF1b, whose report is
`claims\WF1b-report.md` (of a copy of the second revision); `claims\brief-GF1R3.md` is what the lead then
asked of the writer (sections A to F), and `claims\GF1R3-report.md` is the writer's report of this round
(the lead has taken parts out of the copies, each marked where it stood). The round says it has:

- **A** made the gate run nothing a parcel's process can write: it changes `sys.path` nowhere; its own
  files and the tree's (`spec`, `sim`, `bench` and the rest of a list in the code) are compiled from
  source by their paths by a loader of its own, never through `__pycache__`; Python's modules are
  imported at the head of `check.py`, before the first generator; a self-check (`foreign_modules`,
  `self_check`) runs directly before the first generator and before the last line and makes a module
  loaded from outside Python's own directories a FAIL by name; and `PATH` is narrowed, before the first
  generator, to directories that exist and that the gate's user cannot write (`trusted_path`), because
  the image's first `PATH` entry does not exist and could be made. It gives a table of every program
  started by name;
- **B** made the gate the adopter of what the generator leaves (`prctl(PR_SET_CHILD_SUBREAPER)`) and
  stops it (`reap_leftovers`) after each generator, before the last line and on the error and interrupt
  paths; the README says who can write into the gate's stream and when, and that a reader relies on the
  exit code and the last line together;
- **C** added guards (`supply_faults`, `netlist_faults`, the noise step held to a largest value) and a
  README list of every guarded line by its full path, held against the code's list by a test;
- **D** added and changed tests (a table of each beside the code's rule), made six older tests fail by
  their own assertion where a break had only made them err, and made the harness count three kinds apart
  (caught by an assertion; an aimed test only erred, timed out or vanished; missed);
- **E** mended the text and gives a table of figures; **F** runs: 122 tests twice; the last WHOLE harness
  run was one commit before the final one ("252 caught by an assertion, 6 made an aimed test only err"),
  the six then mended and passed in a part run; fresh runs of all four controls "the same" as the kept
  runs under the masking, so that no kept run was remade.
It gives two tables of limits (its own, and WF1b's item by item) with a README line and the line's first
words for each, and a list of what it leaves unverified (among it: two of the new tests pass on the old
code too and hold the mend "through breaks only"; some new tests were not run against the old code; the
README list test reads only names in backticks; one member of the jitter refusal has no case of its own).
All of that is claim and history, not instruction.

`before\gate-0a07f3e\` holds `cells/ring/gate/` as it was before the round.

## Where to press

1. **Can a parcel's process make the gate run its code, or print `GATE F1: PASSED` for it? First and
   hardest.** Read `load_file`, the list it loads from, `foreign_modules`, `self_check`, `trusted_path`
   and every place they are called, line by line. Then, inside the container, with generators of your
   own (stand-ins that write files and then behave as `fail_speaks` or as a passing stub cut short by
   `--only`): (a) files planted where Python would look: a module of every name the gate or the tree's
   files import, at the tree's top, in the gate's directory, beside each loaded file, as `.py`, as a
   compiled file with the source's time and size, as a package directory, a `.pth`, `sitecustomize.py`,
   `usercustomize.py`; a changed copy of one of the tree's own loaded files, written after the gate has
   loaded it and before a later load, if there is a later load; (b) with an import hook of your own, every
   import after the first generator in every mode you can reach in your time (the endings, each `--only`
   part, the error path, an interrupt, a failed load, a run that simulates): the writer says there is
   none; (c) the self-check's own judgment: `foreign_modules` at a module with no file, a namespace
   package, a module whose file is a link into or out of Python's own directories, a directory whose name
   begins with the name of one of Python's own (is "inside" decided by a bare prefix of the path?), a
   module removed from `sys.modules` after use; when exactly the two checks run and what a generator can
   do between and after; (d) **the start itself**: started without `-I` (plain, `-B` only, `-P -B`,
   `-E`, `-s`), with `PYTHONPATH`, `PYTHONSTARTUP`, `PYTHONHOME` or `PYTHONSAFEPATH` set, from another
   working directory: does the gate refuse, does the README say what it must be started as, and is that
   held by anything; (e) `trusted_path`: a file that can be written in a directory that cannot; a
   directory that cannot be written inside a parent that can; an entry that is a link; an entry that does
   not exist; a relative or empty entry; and whether the simulator's child is really started with the
   narrowed `PATH` (the child's own environment, not the function's return value). Answer plainly, as
   your first finding whatever it is: started as the README says, could you make a generator run code in
   the gate's process, or have the gate print a pass line the gate did not earn?
2. **What the generator leaves (B).** `reap_leftovers` and the subreaper line by line. A process that
   leaves the session and its parent at once; one that forks faster than it is stopped; a child of a
   process already stopped; a zombie's child; a process that ignores or holds the signal used; what
   happens when `prctl` is absent or fails, and is that printed; could the gate stop a process that is
   not the parcel's (read what `env/run` itself runs in the container beside the command)? "After the
   last line nothing of the parcel's is alive on Linux": try it, signals only to PIDs your script
   recorded. The README's sentences on the stream, one by one against what you can do: who can write
   what, when, and what a reader who follows the README's rule (exit code and last line together) can
   still be shown.
3. **Guards (C).** `supply_faults`, `netlist_faults` and the noise-step guard at each value, each side
   and at equality, each alone, by calling them; `AUTH_EDGES` and the ordered pairs against
   `authority.json` and against the code that reads each value, both ways, by a script of your own: a
   value that decides a verdict and has no edge case; an edge whose far side the code itself would take.
   The README's list of guarded lines against the code's list by a script of your own that does not
   lean on backticks; what the test of that list can and cannot see.
4. **Check 8 after this round.** Drive `check8` yourself with each control (8n, 8a, 8b, 8c) failing in
   turn and alone: does each stop the judgement? `noise_control_ok` at each edge, a float to each side;
   the jitter refusal member by member (each of its values at zero, negative, NaN, alone); the ruling's
   numbers taken from `authority.json` and nowhere typed; distinct stages and the seeds of a second look.
5. **The tests and the harness (D).** The tests twice (the same names both times). The writer's table,
   row by row against the tests themselves and the code's rule: **name the case for each member, each
   bound and each side, and name every one that has no case; where a test builds its cases by a loop, a
   slice, a range or a comprehension, write out what it yields first; a count of cases is not this
   table.** Read how `breaks.py` decides its three kinds and try to make it count an erred test as an
   assertion's catch (the helpers the six mended tests now use: can they turn any error into a failed
   assertion, so that a break which only breaks the test's own set-up reads as caught?). Run, by the
   part option, the breaks of section A and the six, and say what you got by name. Then at least sixteen
   breaks of your own in the round's code: five in the loader and the self-check, two in `trusted_path`,
   three in the reaping, three in the new guards, two in check 8's judgment, one in the harness's own
   counting. Count three kinds apart: caught by a test's own assertion; "caught" only by an error or by
   another test than one aimed at that code; missed. For the two tests the writer says pass on the old
   code too: what do they hold, then?
6. **Kept runs** (see above for which): any line that differs but a masked time is a finding. The round
   says no control's printed line changed although the gate now prints a note when it stops a leftover
   and FAIL lines for a foreign module: read when each is printed and whether a kept run could hold one.
   Every figure of the README that names a kept run: held to that kept run, figure by figure.
7. **The limits.** After your own list is made (the common brief's first step; keep it fine, one way to
   an item), take the writer's two tables. **For every row a table calls stated or mended: first write,
   from the code, what the limit is, one way to an item (a row that names a list, such as "what the check
   cannot see" or "what the stream holds", is as many items as the code has ways); then open the README
   line by a script and quote the words that say EACH item. The first words of a line, or the writer's
   own quoted words found again there, show only that the line did not move, and a heading is not a
   statement of what stands under it: an item with no words of its own is a finding.** Then take every
   bullet and clause of the README's account of what the gate cannot see in `before\gate-0a07f3e\` and
   find each in `tree\` at its own grain, with the words quoted; and every finding and limit of
   `claims\WF1b-report.md`, found either mended in the code (with the test) or stated in `tree\`'s README
   in words that say as much as WF1b's did. A limit still true and no longer stated, or stated more
   weakly, is a finding.
8. **What can print `GATE F1: PASSED`** after this round: every option and pair `main` takes, in a
   stand-in run; every ending's last line and exit code (a refusal of the command line, a part run, a
   failed load, an unexpected error, an interrupt), each against the README's words on it; the default
   command, whose profile is not in the tree.
9. **The text.** The README and `authority.json`'s notes against the code, sentence by sentence where the
   round changed them (set the README beside `before\`'s by a script). The table of figures the common
   brief asks for: every figure of a changed sentence and every figure the writer's report cites, each
   redone from its source by you (the writer's own table has one row "not redone" and rows "as written":
   redo those too, or say what would be needed). The table of programs started by name, against a search
   of your own over the gate's files and the tree's files it loads.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, a hair inside and a hair outside each side of a window, an
empty list, one entry, a path of another shape): a function that is right on today's inputs and wrong on
others is a finding, and "the kept runs repeat" says nothing about it. (b) Each test the round names is
read assertion by assertion and case by case: what value does it hold, on which side of which bound, and
what change to the code would it let through? An assertion any value would pass is a finding. Give, in
your report, a table of the functions you probed with the inputs you tried, and a table of the tests you
read this way, each list of cases beside its rule, member by member.

## Rules particular to you

- One process of yours at a time on aibox, never two (`--jobs 1`). aibox is loaded: a time you measure is
  of a loaded machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WF1c`. Put
  several things into one start. A run you expect to pass an hour is not yours: say what it would show.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's rules and the start gate are in the message that starts you.

## Report

Headed `# WF1c report: gate F1 after its third revision round`, in the form the common brief gives, with
the tables of the paragraph above and of points 5, 7 and 9. Point 1's answer comes first in the findings,
whatever it is.
