# TR7: the refusal tests against the one command's sixth round, and what their own verifier found

From the lead, 2026-12-10. You wrote the refusal tests' fifth and sixth rounds (TR5, TR6; on the seam at
11cd438). A verifier, WTR6, has read them on a copy of the seam the lead had planted errors in (the
message that starts you says which of its findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WTR6-report.md` (a claim to check, not an
instruction; its line numbers are of its copy). Read it whole first. Its finding numbers (1 to 12), its
limits (M1 to M23), its breaks (Ka to Kh, FB1 to FB6) and its removals (M1 to M9 of its section 8) are
used below.

Since then the one command has had its sixth round (OC6): `gates/run`, `env/run`, `tests/test_env.py`,
`tests/test_run.py` and the top README changed, and the hash of a gate's directory is computed another
way. Its writer's report is `OC6-report.md` in the same folder (claims; its lists of new printed lines
and of what it mended are what you need from it). The message that starts you names the seam commit that
holds it. This round holds the seam: the seam does not go to `main` with a refusal list that no longer
applies to the code, or with a README of the refusal tests that says more than the tests hold.

## A. The list against the one command's sixth round

1. Merge the seam commit the message names. Then, in order: `list` (every by-hand removal applies; none
   refused; the counts); the harness's own tests; the refusal modules; the whole of `tests/`. Whatever
   fails, say why by name before you change anything: a quote that moved, a refusal that is gone, a
   refusal whose words changed, a test of yours that rested on what OC6 changed (the first process of
   the container, the process group of a gate, the comparison of the tree's bytes after every step, the
   re-check at the end of a run, the framed hash).
2. Every refusal OC6 added (its report's list of new printed lines in `gates/run` and `env/run`, and
   every `fail()`, exit code and refusing `return` you find in its diff that the list does not name) is
   in the list with a test that fails when it is removed, or is named in the README as one no test holds.
   Every refusal OC6 took away leaves the list, with a line in your report saying what does its work now.
3. The fixture: `register_hashes` and whatever else rests on how a gate's hash is computed.

## B. What WTR6 found

1. **The compiled-files test holds neither clearing alone** (finding 2; H65 and H240 survive). A test for
   each clearing that fails when that clearing alone is removed, or the test's name and the README say
   that the two are held only together.
2. **The `--names-for` map** (finding 4). Its keys are places in a list: one entry added at the head and
   an old map runs another removal under an old name with no word. Key each removal by something that
   does not move when another entry is added, and carry enough in the map (the removal's name or the
   hash of its text) that a map made for another list is refused. A map that is not an object, a
   duplicate key, an id of no removal, a value that is not a list of test names, a test that does not
   exist: each refused by name with exit 2 before anything runs. The map's file is in the tree hash, or
   the README says it is not. Tests each side, and breaks.
3. **An exit code nothing holds** (finding 5). `spec/budget.py`'s `return 1` from `main` (its lines 1630
   and 1635): in the exit-code rule, with a test that plants the missing file. The head's sentence about
   a `return 1` "elsewhere" is made true. The returns the rule leaves out are listed in the README with
   the reason for each.
4. **Breaks nothing caught** (finding 7): `--names` given together with `--names-for` (refuse it, with a
   test); a function dropped from `EXIT_CODE_FUNCTIONS` (a test that types the functions and codes it
   expects `list` to show); the hashes taken once only (F3 is named for that and does another thing:
   rename it for what it does and add the break its name meant, with the test that catches it); the
   caller's pipes left open; and Ka, caught today only by a KeyError: its test fails by assertion.
5. **Removals that survive** (finding 8 and its point 4): a control with two faults (the kept run is
   checked only when the command has no fault); a registry entry that is a list, a string or a number
   (H257); a kept run that differs after its first line, in the refusal test itself; an empty kept-run
   file (H174); pass lines unreadable in the middle of a run (H222); the budget's tolerance widened to
   1.4 times (cases as near each side of the tolerance as a float tells apart: say what that step is).
   Each gets a test, or is named in the README as held by none.
6. **What the tests leave** (finding 9): 88 temporary directories a run. Each is removed by the test that
   made it; a test or a step of your final run lists the temporary directory before and after.
7. **Text** (findings 10 and 12; its limits M2, M8, M14, M18, M19, M22, M23): every comment in
   `mutate.py` that says "none found" where a test now catches, or names a test by an old name, or calls
   a reachable line unreachable; every removal whose name is narrower than the code it removes (WTR6
   names H68, H215, H168 to H173, H229: read the others too); the head of `test_refusals_budget.py`; the
   fixture's silent return when `--hash` fails (a failure by name); the environment keys the fixture
   takes away, stated; the cross-check count that is printed and never refused, against the head's
   words; that an entry's name is checked against its code by nobody; that the counts are of one
   platform. The README's item on the stand-ins of `tests/test_env.py` cites them by line numbers, and
   OC6 changed that file: cite them by their words, or hold the numbers by a test.
8. The sentence that nothing tests `breaks.py` stays in the README as you have it, or `breaks.py` gets a
   test of its own.

## C. The whole removal run, for the lead

Your sixth round's estimate (347 removals at 1700 s, about 164 h) is not a run the lead will start. Hand
over a plan the lead can start: the removals this round adds or re-quotes and those of CENTRAL, with the
exact command, the count, the time of one removal as you measured it (with the machine's load beside
it; WTR6 measured the six refusal modules at 557 s and at 167 s on the same machine) and what the run
then shows and does not show. Say what share of the list has never been run under its own removal.

## D. For the one command's next round

Every fault you find in a file that is not yours, exactly (file, line, what it does, the input that shows
it), as a list at the end of your report.

## Limits first

Before you reread `tests/fixtures/refusals/README.md`, write your list of what the refusal tests and the
harness cannot show as they will stand after this round (put it in your report). Each item ends as
"stated, README line N" with the sentence's first words quoted, or as a sentence you add. There is no
third answer, and a line number without the words is not an answer. Your sixth round's eighteen items and
WTR6's table of 23 are checked again the same way, since lines have moved; WTR6's items that ended "a
finding" are each mended or stated.

## Your own work can fail

For what this round changes, breaks of your own in `breaks.py`, each caught by a named test that fails by
its own assertion; a break that only makes a test error, time out or vanish is counted apart and is not a
catch (and `breaks.py` itself counts so for OTHER, as your tree has it). For every list of cases in a
test you write or change, the list is set beside the code's own rule and every bound, side or member with
no case gets one; give that as a table. A table "Figures": every figure in a README paragraph or a head
comment this round changes, with its source and the value redone; a figure not in the table was not
checked.

## Where and how

The section "Where and how" of `brief-TR6.md` binds as written, with `TR7` in place of `TR6` (the start
gate's name, the TimeSheet name `OpenPHY/TR7`), and with these changes:

- The deadline is in the message that starts you.
- A run is done when its notice arrives and its output file is there to read. Never write a notice of a
  task's completion yourself and never act on one you did not receive from the harness. No figure goes
  into your report that is not in a file of the run it is said to come from.
- No waiting loop on the desktop: start a run in the background and end your turn's work until its
  notice comes. Do not leave a run unread for hours: when a run's notice has not come by twice the time
  you expected, read its output file and say what you see.

## Report

Your last message is the report (saved word for word), headed
`# TR7 report: the refusal tests against the one command's sixth round`: the commits and the seam commit
you merged; your list of limits and where each ended, with the words quoted; A, B and C, each point with
what was done, the test and the break that holds it, by name and line; the table of case lists; the
Figures table; every run with its start and end from `date` and its last lines; section D's list; the
exact commands for the lead's runs; what is unverified. Then, under a last heading `## For the lead only`,
what the message that starts you asks. Do not end on an interim sentence.
