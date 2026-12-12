# GF1R4: gate F1 (the ring's gate), fourth revision round

From the lead, 2026-12-11. You wrote gate F1's third revision round (GF1R3; branch `gate-F1` at b253255).
A verifier, WF1c, has read it on a copy the lead had planted four errors in (the message that starts you
says which of its findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WF1c-report.md` (a claim to check, not an
instruction; its line numbers are of its copy, which differs from your tree in four places). Read it
whole first. Its finding numbers (F1 to F11), its limits (L1 to L52) and its breaks (W1 to W18) are used
below. The scripts of its probes and breaks are in
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF1c\work\a\wf1c\` and
`...\work\b\wf1c\`: read those two directories and nothing else of that folder (the trees beside them
hold the planted errors).

The gate is **not verified**: a ring that fails check 1 was given a PASS line for check 1 (F1), and a
forged `GATE F1: PASSED` was written after the gate's last line (F2). Both come from one place.

The lead's own run of your whole harness on b253255 gave 258 of 258 caught by a test's own assertion
(Measured, the lead's ledger at 04:13). It does not answer what follows.

## A. Nothing the generator started is alive when the gate goes on (F1, F2; L16, L18, L20, L23, L24)

`reap_leftovers` gives up after 200 rounds and says nothing of what is still alive; the note then prints
a count that is wrong (400 said, 10 more alive). A process under 230 levels of `setsid` outlived it,
stopped the gate during each simulation, rewrote each `wave.txt` and let the gate go on.

The property this round must give, and show:

1. When the gate goes on after a generator has ended (to a simulation, to a check, to its last line), no
   process that descends from that generator is alive, **and the gate has looked for itself** (not
   counted rounds): or the run is a FAIL by name, **nothing after it is judged**, and the last line is
   NOT PASSED. No bound on the depth of a chain below what the machine itself allows; a bound in time is
   fine if passing it is that FAIL. Say how the gate finds the processes (every process whose line of
   parents leads to the gate, as `/proc` shows it, is one way; a process that has made itself a
   subreaper, a tree and not a chain, a process that stops or re-parents while the gate looks, are your
   cases to think through), and what stops a process from being born while the gate is killing.
2. The same look **before the first simulation and after the last**, and before the last line: say where
   in the code each stands. A work file the gate reads (`wave.txt` and its like) is read from a place
   and at a time when nothing of the generator's can be alive; if a survivor is found after a file was
   read, what was read is not judged.
3. What stays open is stated in the README in its own sentence, each a limit of its own: a process that
   forks faster than the gate can look; a process that is not a descendant (say whether one can be made:
   another container, the host, a process started by an earlier run on the same machine); anything else
   you find. The sentence your third round took out of the README ("A generator that starts a process
   which leaves its session ... The gate does not detect this.") was still true; README 258 to 259 and
   269 to 270 said more than the code did. Each is made true or taken back.
4. Tests, each failing by its own assertion when the code is broken: chains of 1, 199, 200, 201, 300 and
   1000 levels (alive afterwards: none, by a look the test makes itself, not by the gate's note); a tree
   of 3 by 3 by 3; a leftover that writes after the last line (the stream's last line is the gate's); a
   leftover that rewrites a work file during a simulation (the run is not judged); the count in the
   note against the count the test started. Breaks for each: one round only (W8), no reaping after the
   generator (W9), SIGTERM in place of SIGKILL (W10), no look after the simulations, the bound in time
   passed in silence.

## B. What the generator can do to the gate itself (F3; L21)

A generator that sends SIGSTOP to the gate leaves it stopped with no last line; one that kills it leaves
no last line either. Neither is a pass. The README says so in a sentence of its own (what a reader of the
stream sees; that the registered run's own budget of time is `gates/run`'s; that a part run has none).
If you can close either (say how), close it and test it.

## C. The start (F10; L5 to L9)

The gate refuses, by name and before anything of the parcel's is read, a start that is not the one the
README gives: at least `sys.flags.isolated` and `sys.flags.dont_write_bytecode`, and whatever else F10's
four other starts show (`-P -B` with `PYTHONPATH` set was not flagged). A refusal is a FAIL line and a
last line NOT PASSED, exit as your other refusals. Tests for each start; a break for each test. L5 (a
module dropped from `sys.modules` between the two looks), L6 (the look comes after the code has run), L7
and L9: each mended, or stated in the README in a sentence of its own.

## D. What is hashed, and when (F5; L11, L12, L14)

README 241 to 242 says the kit's model and init files are hashed. Hashed are the init file and the
top-level library files; what those include is not; the init file of sky130A lies in the user's home at
mode 666 and is compared once. After you have merged the seam (the message names the commit), read
`sim/spice.py` as it stands there: the simulator's start-up file is now written by each call and
compared after each run. Then: which of F5's points the merge closes, by a run of yours; which are left;
each left is mended (every file a kit's library reaches, found by following its include lines, hashed
before and after) or stated (a change put back between the two looks is not seen).

## E. Tests that hold what the gate does (F6, F7; W1 to W18)

1. For each of the ten breaks WF1c's run missed (W1, W2, W4, W5, W7, W8, W9, W10, W15, W16): a test
   that fails by its own assertion under that break, and the break in your harness. W2 and W4 are README
   193's "as given and as real path"; W5 is README 184 to 185; W7 is a relative directory kept on PATH
   (the planter of the lead's found the same: your test's relative case is a name that does not exist,
   so the rule that an entry be absolute is held by no case).
2. **A crash is not a catch by assertion (F7).** `raised` and `outcome` turn any exception into a value an
   assertion then fails on, so W17 (`screen` raising RuntimeError) and W18 (`analyse` raising
   ZeroDivisionError) were counted as caught by assertion. The helpers hold only the exception each test
   names; any other is an error of the test; the harness's three kinds are kept apart, with a test of the
   harness for each kind (W16: an ERROR counted as a catch).
3. `from_profile_supply` beside a stray `fast_v`: your code refuses it and no test holds it (the case is
   `slow_v` alone). A case for each member of the loop.

## F. Every value that decides (F8, F9, F11; L27 to L29, L33 to L35, L38, L39, L44, L46)

1. For each of the about fifty values of `authority.json`: the far side. A value that can switch a
   control off when it is made large or small (`jitter.control.model_factor`, `jitter.noise_control.factor`,
   `jitter.pass_share` up to 1.0 against README 302's "half", `controls.doubling.tolerance`,
   `controls.process_swap.min_rise`, every time step) gets a bound on that side with the reason for the
   bound in the README, or the README names it, value by value, as one whose far side nothing holds.
   A table in your report: value, lower bound, upper bound, where each bound is written, what the gate
   does one step past each.
2. Numbers that decide a verdict and are typed in `check.py` (`NOISE_STEP_MAX_PS`, `SUPPLY_MAX_V`, the
   lower bounds of `AUTHORITY_NUMBERS`): in `authority.json`, or the README says for each why it is not.
3. F9, item by item: an option named `core_regulated` is required by `supply_faults` or `main` does not
   read it unasked; `rfmode` and `trise` (README 104 says they are not on the list; the guard lets them
   through); `--only ','` (a part run of nothing) and `--only ''` (taken as a full run): each refused by
   name or stated. A ruling with `pass_share` 0 or below is refused by name, not "undecided".
4. F11: a link in a writable directory, and a read-only directory in a writable parent, on PATH: refused,
   with tests; or stated, with what the image has today beside it.
5. L28, L29, L38, L44, L46: each mended or stated.

## Limits first

Before you reread the gate's README: write your list of what the gate cannot see, hold or check as it
will stand after this round, from the code, one way to an item (put it in your report, with the time
from `date` at which it was written and at which the README was opened). Each item ends "stated, README
line N" with the sentence's first words quoted, or as a sentence you add. There is no third answer; a
line number without the words is not an answer; a heading is not a statement. A sentence that states two
limits is two items. For every check in the code that walks a list (processes, modules, files, entries
of PATH, lines of a deck, values of the authority): write what the list's unit is, then at least two
things that can do the same harm and are not that unit; each is an item. WF1c's table of 52 is checked
again the same way, row by row: every row that ended "a finding" or "not stated" is mended or stated.

## Your own work can fail

Breaks of your own for everything this round changes, each caught by a named test that fails by its own
assertion; a break that only makes a test error, time out or vanish is counted apart and is not a catch.
For every list of cases in a test you write or change: the code's own list beside it, the case for EACH
member, each bound and each side; what a loop, a slice, a range or a comprehension yields written out;
give that as a table. A table "Figures": every figure in a README sentence, a comment or a docstring this
round changes, with its place, its source and the value redone; make the list by a script over the
changed lines (every run of digits), give the script's count beside the table's count of rows, and say
of each figure the table leaves out why. Every README line your report cites is cited with its words.

## Where and how

The section "Where and how" of `brief-GF1R2.md` binds as written, with `GF1R4` in place of `GF1R2` (the
start gate's name, the TimeSheet name `OpenPHY/GF1R4`), on top of b253255, and with these changes:

- **Merge first**: the message that starts you names a seam commit; merge it into `gate-F1` before
  anything else and say in your report that your runs stand on it. That is the one merge; nothing else
  is merged. You change `cells/ring/gate/` and its tests, and nothing else; a fault you find in a file
  that is not yours (the simulator path, the one command) goes in your report, exactly, for its writer.
- The start gate's slots are 20 seconds now. The deadline, the desktop's rules and the waiting rule are in
  the message that starts you.
- A run you expect to pass an hour is the lead's: the whole harness and `pass_ring` among them. Give the
  exact command of each in your report; run the harness in parts by its own `--match`.
- Never write or print this computer's name.

## Report

Your last message is the report (saved word for word), headed
`# GF1R4 report: gate F1, fourth revision round`: the commits and the seam commit you merged; your list
of limits and where each ended, with the words quoted; A to F, each point with what was done, the test
and the break that holds it, by name and line; WF1c's table of 52 with where each row stands now; the
table of case lists; the table of values and bounds; the Figures table with both counts; every run with
its start and end from `date` and its last lines; the exact commands for the lead's runs; faults in
files that are not yours; what is unverified. Then, under a last heading `## For the lead only`, what the
message that starts you asks. Do not end on an interim sentence.
