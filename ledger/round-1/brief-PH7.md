# PH7: the tools for the public history, seventh round

From the lead, 2026-12-11. You wrote the sixth round of the tools for the public history (PH6; the nine
files of `C:\Users\logan\source\repos\OpenPHY-parcels\pubhist\tool\`). A verifier, WPH6, has read them on
a copy the lead had planted four errors in (the message that starts you says which of its findings come
from them). Its report is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WPH6-report.md` (a claim
to check, not an instruction; its line numbers are of its copy, which differs from your files in four
places). Read it whole first. Its finding numbers (F1 to F11), its items L1 to L59 and its breaks (O1 to
O16, O5b) are used below. Its desk scripts are in
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WPH6\work\wph6s\` and the
lists they made at the top of `...\verify\WPH6\work\` (read those files and nothing else of that folder:
the copies beside them hold the planted errors, and their `work\` directories hold the name file).

The tools are **not verified**, and nothing is pushed with them as they stand.

## A. The desktop step shows what the README says it shows (F2, F4, F9; L38, L41, L42, L47, L48; the planter's findings)

1. **G4 at verify-push.** Your line (runall.py 517) gives the check the private clone and the ref named;
   the verifier's copy had a planted fault there and its F1 is not of your files. But the planted fault
   passed every test and every one of the 325 breaks: nothing of yours holds that verify-push's G4 is
   against the tree of EXPECT-REF in the PRIVATE clone. A test that fails by G4 alone (a bundle whose
   every other guard holds and whose tree is not the named ref's), and the planted line as a break in
   your list.
2. **F2: verify-push runs no survey.** Data only the survey finds (text inside gzip, PDF streams, the
   kind `mark`) is not looked at on the desktop, and README 174 to 176 says "what is pushed is what was
   checked". Either the desktop step surveys the bundle's clone as the run on aibox does, or the README
   says in a sentence of its own, under step 3, that the survey is not run there and what follows from
   that (a bundle that the run did not make is never surveyed).
3. **F4: a `made` record and a bundle can stand after `runall.py` exits 4** (a later step failing after
   the push step). Either a failing later step takes the record back (to `stopped`, with the reason) and
   removes the bundle, or README 141 to 144 says so plainly and names what the lead must look at before
   the desktop step (the exit code of the run, not the record alone).
4. **F9**: the push step looks for `check: all seven hold` anywhere in the check's lines where the README
   says the check "must end" so; `check_bundle` reads the last line (the planter's finding: the two
   differ). One rule, in both places, with a test at a check whose line stands in the middle.
5. F11: the bundle is read three times between the check and the line that permits the push: say what
   ties the file pushed to the file checked (the printed SHA-256 and who compares it), or hold it.

## B. Forms that pass the rewrite, the seven guards and the survey unnamed (F3; L9, L10, L19, L29, L31 to L34)

Each row of the verifier's run 3 ended: rewrite exit 0, check exit 0, survey exit 0. Each is mended (the
form is found, with a test at both sides) or named in the README in a sentence of its own:

1. A drive form glued after `_` or another word character (`x_C--Users-zoe-src`), in a blob, at a blob's
   start, in a path and in a message: the `\b` of windows-dashed and of forbid pattern 3 does not match
   there, and README 232 to 233 puts no condition on what stands before the dashed drive form.
2. UTF-16 text inside gzip; gzip inside gzip; a PDF whose `%PDF-` is not at byte 0; a PDF filter other
   than Flate; a truncated gzip member. README 313 to 316 says "also looks inside gzip data" and "inside
   PDF Flate streams" with none of these conditions.
3. The machine name with its hyphen written otherwise (as `_`, left out, or percent-escaped). README 21
   to 22 names only the name split by another byte. Say first, by a script that prints true or false and
   nothing else, whether the real name holds a character that has such other spellings; then mend or
   state for the general case.
4. `-home--<name>` (two separators after `home`): named, or found.
5. The planter's findings: hashed short names of NTFS (`RE1A2B~1` and the like) are not refused and no
   line names them; the gzip header is held by a test at two offsets only, and nothing tests a blob with
   more than 64 headers.

## C. Text and exit codes (F6, F8; L24, L51 to L54, L59)

1. F6: `header_faults` searches the forbid patterns on the raw line only; `rewrite.py`'s docstring (17 to
   19) and README 331 to 332 say also once the NULs are taken out. Make the code do it or the two texts
   say what it does (G3 catches the case today: say that too).
2. F8: `-h` given as an option's value exits 7 in four scripts where README 18 says it prints the usage
   and exits 0 "in every script"; `breaks.py --run-one` alone and `breaks.py --breaks <missing file>` end
   in a traceback with exit 1; a missing `--machine-file` is a crash (check 3, survey 5) where README 26
   to 27 and 37 to 38 lead a reader to expect the refusal code. Each a refusal by name with the code the
   README gives, or the README made true; the CLI cases extended to them.
3. A break that could not be applied is counted as missed and the README does not say so (L59): say so.
4. Your report's slips (its "CLI case 30"; two cited lines one off): no file changes; the report of this
   round cites every line with its words.

## D. Tests that hold what the tools do (F5, and the breaks that passed)

1. Fifteen of the verifier's seventeen breaks passed. Those of your own files, each to get a test that
   fails by its own assertion and a place in your list of breaks: O1 and O2 (the leading-zero groups of
   users-escaped), O3 and O4 (a name that begins with a digit, in dashed-home and in windows-dashed), O6
   (the message stop read before the replacements), O7 (the path stop without its leading `/`: the
   planter found the same at rewrite.py 477), O8 (`git bundle verify` not run), O9 (the clone's refs not
   compared), O12 (GZIP_MAX 64 made 2), O14 to O16 (three members of the environment's list changed or
   dropped: `test_environment_built_from_its_list` uses a subset comparison and holds only HOME's
   value; hold every member and its value, and that nothing else is passed). O11 is harmless by the
   verifier's own word: say why in the report. O10 passed only because of a planted line (the message
   says which); O13 is the verifier's mend of the planted line.
2. `test_forbidden_pattern_stops_the_rewrite`'s docstring (1578 to 1579) claims a case the test does not
   have: give it the case.
3. `test_verify_push_record_lines`: a missing line is tried for `run-token` and `branch` only, a line
   given twice for `run-token` and `tip` only. Every line of the record on both counts, the list written
   out beside the record's own list of lines.
4. The cases the verifier's table of loops names as missing (RULES_FORBID_CASES: no three-underscore
   case for pattern 2, no digit-start case for any pattern; line 700: a missing object).
5. The Windows removal of the clones (chmod and onerror) has no test and has never been run: say so in
   the README where the desktop step is described, or test it where it can be tested.

## Limits first

Before you reread the tools' README: write your list of what the tools cannot see, hold or check as
they will stand after this round, from the code, one way to an item (in your report, with the time from
`date` at which it was written and at which the README was opened). Each item ends "stated, README line
N" with the sentence's first words quoted, or as a sentence you add. There is no third answer; a line
number without the words is not an answer; a heading or the opening words of a list are not a statement
of a member. A sentence that states two limits is two items. For every check in the code that walks a
list (objects, paths, patterns, layers, lines of the record, members of the environment): write what the
list's unit is, then at least two things that can do the same harm and are not that unit; each is an
item. WPH6's items L1 to L59 are checked again the same way: every row that ended "a finding" is mended
or stated.

## Your own work can fail

Breaks of your own for everything this round changes, each caught by a named test that fails by its own
assertion; a break that only makes a test error, time out or vanish is counted apart and is not a catch.
For every list of cases in a test you write or change: the code's own list beside it, the case for EACH
member, each bound and each side, generated lists written out; give that table. A table "Figures": every
figure in a README sentence, a comment or a docstring this round changes, with its place, its source and
the value redone; make the list by a script over the changed lines (every run of digits), give the
script's count beside the table's count of rows, and say of each figure the table leaves out why (the
verifier's script found 95 figures where your last report gave 112: say what your count is of). Every
README line your report cites, in any table, is cited with its words.

## Where and how

- The nine files are `C:\Users\logan\source\repos\OpenPHY-parcels\pubhist\tool\`. Round 6's files are
  kept by the lead (at `...\scratchpad\plant\PH6\tree\tool`, equal to yours by `diff -rq` at 05:31 on
  2026-12-11); you need not copy them. The rules of `brief-PH4.md` on the name file, the bundle and what
  may be printed bind unchanged: `work\machine-name.txt` is never printed, never `cat`, never on a
  command line, never in a file of yours or in your report (`<machine>` wherever you speak of it);
  `work\private.bundle` stays there and goes to aibox only through `env/run`.
- The run rules, the waiting rule and your time limit are in the message that starts you.

## The end and the report

Tests whole twice and the whole list of breaks on the final files; the bare push of `main` once more
(its token, the exit codes, which guards fail and how many paths: the verifier's run gave G4 alone, 34
paths, on the unpushed `main`, which is as it must be until the seam is merged). Your last message is
the report (saved word for word), headed `# PH7 report: the tools for the public history, seventh
round`: your list of limits and where each ended, with the words quoted; A to D, each point with what
was done, the run that shows it and the test and break that hold it, by name and line; the table of
forms (each of B's, in each of the four places, with what the rewrite, the check and the survey give);
WPH6's L rows with where each stands now; the table of case lists; the Figures table with both counts;
every run with its start and end from `date`, the load and its last lines; what is unverified. Then,
under a last heading `## For the lead only`, what the message that starts you asks. Do not end on an
interim sentence.

## Figures in this brief and where each is from

Nine files (the directory, listed by the lead). Four planted errors (the lead's key). F1 to F11, L1 to
L59, O1 to O16 and O5b, fifteen of seventeen, 325 breaks, the README and code line numbers, GZIP_MAX 64,
the exit codes 0 to 7, G4 with 34 paths, 95 and 112 figures (WPH6's report, of its copy; yours to find
again in your files). 05:31 (a `date` reading of the lead's).
