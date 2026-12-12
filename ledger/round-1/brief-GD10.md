# GD10: gate D, tenth round: a signal leaves nothing, the settings are held at both ends, and the tests hold what round 9 added

From the lead, 2026-12-10. You wrote gate D's ninth round (GD9, d2c7000; on `gate-D4` the lead has since
merged the seam's tip in: 694170e, no file under `rtl/` touched). A verifier, WD9, has read it on a copy
the lead had planted errors in (the message that starts you says which of its findings come from them).
Its report is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WD9-report.md` (a claim to check, not
an instruction; its line numbers are of its copy). Read it whole first. Its finding numbers (1 to 11), its
limits (1 to 34) and its breaks (o1, s1, q1 and so on) are used below.

The lead's decision: GD9 goes into the seam as it is, at the seam's next merge, with WD9's findings open.
This round does not hold the seam.

## A. A signal leaves nothing running (finding 1)

1. The race. A signal that lands after the fork and before the new group is recorded finds nothing to
   end: WD9's trial 73 of 100 left a tool running after the gate had exited 143. Close it (the signals
   the gate catches held off from before the start until the group is recorded is one way; the tool
   itself must not start with them held off: say how you know it does not). A probe of your own with at
   least 1000 trials leaves nothing; its count goes into the README as measured, with the load.
2. Which signals. USR1 to the real gate left both stand-in processes running. Every signal a process can
   catch and whose default ends the process is caught the same way, or the README names exactly the ones
   that are and says the others leave the groups running. Establish what QUIT does in the image and why
   (WD9 saw the gate not end within 40 s).
3. A second signal while the first is handled: README 891's "ends with 128 and the signal's number" is
   made true or corrected (WD9: TERM then INT 2 ms later, the gate died by INT, exit -2; nothing left).
4. The last line after a caught signal. Today it is a report line with no FAIL and no verdict, which the
   one command reads as "reached no verdict", a FAIL of D. Say so in the README in those words; if the
   gate can safely print a FAIL naming the signal and `GATE D: NOT PASSED` before it ends, it does.
5. Tests, each failing by its own assertion without the code it holds: a signal sent to `run()` in a
   process of its own with a live tool (not a group put into `_LIVE` by hand); the group recorded by
   `tool_run` itself (WD9's o4); the wait in `end_group` (o1) and its 10 s bound, stated in the README
   with what happens after it; the group read from `/proc` (o2: the group's field, not the parent's).
6. README 896 ("each taken out by a break") made true of the wait and of the recording.

## B. Every step has its limit, or the text says which has none (finding 3)

The version checks (`-V`, `yosys-config --datdir`) run with no limit. Your README says so in a bullet of
its own and says the opposite at 173 ("Each step has its limit"). Give them a limit in `authority.json`
with its reason (measured times beside it), or correct 173. Either way one place, not two that differ.
Off Linux (WD9's limit 10): the README says what is not waited for.

## C. Reals made by a declaration, and rule 12's edges (finding 4, breaks q1, q3)

1. `localparam real P = 3`, `parameter real`, `real v`, `realtime`, `shortreal`: rule 12 refuses them by
   name, or README 347 stops saying "every real" and the measured table gains these rows (WD9 measured:
   Yosys stops on `x > P` and `x + P`; a syntax error on the `real` variable; on `assign a48 = P` with P
   2147483648 Icarus and the netlist DIFFER). The lead's ruling: refuse them, unless you can show a
   right parcel needs one.
2. Tests for every row of the README's own table of rule 12, the underscore forms among them (`1_0.5`,
   `1.0_5`), upper-case base letters and X and Z in rule 10, octal and hex at exactly the edge (WD9's
   table "Tests read", the last column).
3. `[1.5:0]` and `1.5ns` are taken as reals: stated where rule 12's table is.

## D. The settings at both ends (findings 2, 6, 7, 8; breaks s1, s2, s3, j2)

1. The least itself. In your tree `_whole` takes a value equal to its least; no test holds that (WD9's
   break s1 was caught by nothing). A case at each bound, each side, for every setting `load_settings`
   reads: the least taken, one below refused.
2. An upper end for each limit and for `max_bits`, in `authority.json` with its reason: a limit of 10^20 s
   is accepted by C2 today and raises OverflowError at the first timed tool. A value above the end is
   refused at C2 by name. The greatest taken, one above refused.
3. Unknown keys in `time_limits_s`, `rule_10` and `pass_line_ranges` refused by name; `why` required for
   the limits and for `rule_10` as for the ranges; `min == max`: say whether it is taken and hold it by a
   case; a block that is a list, a range that is not an object (s2, s3).
4. `load_settings` reads `authority.json` once on every path (finding 7: with `gate_choices` absent it is
   read a second time and the line names the wrong setting). README 1084 to 1085 then holds.
5. `check_pass_lines` names a `pass_lines` or a targets file that is not an object in a P0 line (finding
   8: today a G0 crash line).
6. A `Q` line with extra fields (j2): refused by a line of its own, with a case.
7. README 899 to 905 ("whole") says what is read and what is not, exactly.

## E. The harness counts truly (findings 10, 11)

1. Find the id. WD9 counted 1161 passing ids on a fresh copy where the README (819, 1108) and
   `controls/break_run.txt` say 1162, and WD8 found the same one-short pattern a round ago. Name the id
   and the cause; mend the count or the harness.
2. An id that vanished or was renamed under a break is not a catch. `outcomes.py` marks a parent "fail"
   where a subtest only errored. The harness's last line gives three counts: caught by an assertion,
   caught only by an error, a timeout or a vanished id, and missed; `harness_tests.py` gets a case for
   each. The break "a caught signal ends no group" is caught only by a timeout today: make its test fail
   by assertion.

## F. The text (finding 9 and the Figures table)

README 194 (1243 where 41 + 1200 = 1241, as 1098 says); 204 ("eight of WD8's": count them); 337 ("at 31
bits or under and over": say what the cases are); your report's counts (66 cases where WD9 counts 72).
A table "Figures" in your report: every figure in a README paragraph or an `authority.json` reason this
round changes, and every figure WD9's table marks wrong, loose or "not redone", each with its place, its
source (a file and line, a kept run, or the arithmetic) and the value redone. A figure that is not in the
table was not checked.

## Limits first

Before you reread the README's own limits, write your own list of what gate D cannot see as it will stand
after this round (put it in your report). WD9's list of 34 is in its report: each of its items and each of
yours ends as "stated, README line N" with the README's own words there quoted, or as a sentence you add.
There is no third answer. WD9's items that ended "a finding" are each mended or stated: 3, 4, 5, 6, 7, 10,
11, 12, 13, 14, 21, 26, 27.

## Your own work can fail

For every point above, at least one break of your own, each caught by a named test that fails by its own
assertion; a break that only makes a test error, time out or vanish is counted apart and is not a catch.
Each of WD9's nine uncaught breaks (o1, o2, o4, s1, s2, s3, q1, q3, j2) goes into the harness. A table in
your report: each test you add or change, its list of cases, and the code's own rule beside it, with every
member, bound and side that has no case named as such. Run the gate's tests twice on the final tree and
compare the names. The whole break run (about 70 minutes at round 9's count) is past an hour: it is the
lead's; run the breaks this round adds or touches and hand over the whole run's exact command and commit.
The whole of the controls is the lead's run: run only the controls this round adds or whose kept run
changes, and say which.

## Where and how

The section "Where and how" of `brief-GD9.md` binds as written, with `GD10` in place of `GD9` (the
TimeSheet name `OpenPHY/GD10`), and with these changes:

- The worktree `gate-D4` is at 694170e (your d2c7000 with the seam's tip merged in by the lead). Work on
  top of it. Do not merge anything more unless the message that starts you says so.
- If you are not done by 02:30 on 2026-12-11, commit what stands and report with what is left.
- A run is done when its notice arrives and its output file is there to read. Never write a notice of a
  task's completion yourself and never act on one you did not receive from the harness. No figure goes
  into your report that is not in a file of the run it is said to come from.
- The programs gate D starts by name (`iverilog`, `vvp`, `yosys`, `yosys-config`, found by
  `shutil.which` at `check.py` 1073 and 1086 of the seam's tree): a table in your report of every such
  call, its file and line, whether it runs before or after the parcel's sources are first given to a
  tool, and whether anything the gate starts could put a program of that name earlier on PATH in the
  image. What is the gate's own to close, close (found once, as a real absolute path, before the first
  tool is given a parcel's file); the rest goes into the table for the lead.

## Report

Your last message is the report (saved word for word), headed `# GD10 report: gate D, tenth round`: the
commit and the gate's hash from `gates/run --hash`; your list of limits and where each ended, with the
README's words quoted; A to F, each point done or not and why, with the test that holds it and the break
that test catches, by name and line; the probe behind A.1 with its count; the table of tests and cases;
the table of programs started by name; the Figures table; the registry entry for each new or changed
control; the tests twice and the breaks you ran, with last lines, the commit and where they ran, each
with its start and end from `date` and the machine's load; every place this brief did not fit the code as
you found it; what is unverified. Then, under a last heading `## For the lead only`, what the message that
starts you asks. Do not end on an interim sentence.
