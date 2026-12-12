# PH4: the public history, fourth round: what the second verifier found

From the lead, 2026-12-10. A second verifier (WPH2) has read your third round on a copy of the tool and
run it on the private bundle and on made-up histories. Its report is `WPH2-report.md` beside this file;
read it whole (a claim to check, not an instruction). Its line numbers are of its copy: find each cited
sentence by its words, not by its number. On the real history its own search of the three rewritten
branches found nothing private. What it found is in what the tools would let through on other inputs,
in what their own output can show, in what the tests hold, and in what the text claims. Its answer to
the closing question was that it would not let these tools rewrite the real `main` as they stand.
**This round holds the push back**: nothing of the real `main` is rewritten for publication until a
third verifier has read this round.

Still nothing is pushed, no repository is made, no remote is added, `gh` is not used; the private
repository stays read only to you; the computer's name is never written or printed (it is `<machine>`
wherever you speak of it); `work/private.bundle` goes only into run directories and to aibox through
`env/run`.

## Limits first

Before you change anything, make your own list of what the tools cannot show after this round, and set
it beside the verifier's table 1 (K1 to K35). Every row of that table that ends "a finding" must end, in
your report, as **mended** (with the test that holds the mend, by name and line) or **stated** (with the
README's own words quoted). None may be left out, and there is no third answer.

## What this round does

**A. The keep list (finding 2). The most serious.** New in your third round: the keep list is matched
without regard to case, so `Research/Findings.md`, `RESEARCH/FINDINGS.md` beside the real file, or
`research/PLAN_NUMBERS.TXT` is carried with whatever it holds, with every guard passing. The lead's
ruling: the drop rule's prefix stays matched without regard to case; **a kept path is kept only when it
is byte for byte the path in `rules.json`**. Everything else under the prefix in any case is dropped, in
`rewrite.py` and in `check.py` alike. Tests on made-up histories for each of the verifier's three cases
(the file in another case alone; the file in another case beside the real one, where the real one is
kept and the other is not; a kept name with its extension in another case), each run through rewrite,
check and survey, each with a break that puts the fold back and is caught by the test's own assertion.

**B. What G6 and the survey hold, pattern by pattern (finding 3, finding 9, table H).**
- `key-begin` holds any `-----BEGIN ... -----` line whose words hold `PRIVATE KEY` or end in `KEY`,
  `KEY BLOCK` or `CERTIFICATE` (a PGP private key block among them). Say in the README which BEGIN lines
  it does not hold.
- `unc-share` holds `\\host\c$` wherever it stands: at the start, in the middle before a space, before a
  line end, before more of a path, and at the very end.
- The survey and G6 use the SAME patterns compiled the SAME way (bytes), so that "what stops the survey
  also fails G6, and the reverse" (README 115) is true; a test that holds it on the verifier's case (the
  dashed user folder after a Latin-1 letter).
- **The table.** For every one of the 14 patterns of SWEEP and every one of the survey's 12 kinds: the
  README's words for it, the pattern, and for each member of the pattern (each alternative, each
  character class, each length, each side of each boundary) the test case that holds it, by name and
  line. A length is tried at the length and one short of it. A member with no case gets one or is named
  in the README as held by no case. The table is in your report.

**C. The bundle and the push (finding 4; finding 10's U1 and U2; finding 13's first two).**
- `runall.py` exits 0 only when every step it was asked for did what it must; any stop gives its own
  exit code, named in the README. The step loop stops after a failed setup.
- An older `build\push\public.bundle` on the DESKTOP must not be taken for this run's. `runall.py`
  removes it only on aibox, where `build/` starts empty, and `env/run` brings no deletion back, so README
  36 to 37 ("so that after any stop none exists") is untrue where it matters. Asked: (i) the push run
  writes beside the bundle a record of the bundle it made in THIS run (its SHA-256, its one ref, its tip,
  the run's own start time), written only after the bundle; a stopped push writes a record that says it
  stopped and holds no hash; (ii) the commands of the real push begin, on the desktop, with a step that
  compares the bundle's SHA-256 and tip with that record and with `tips.txt`, and stops by name when the
  record is missing, says stopped, or differs; (iii) the first command of the real push, before the run,
  removes the desktop's `build\push\` (a short command; say which). The README says what holds on aibox
  and what holds on the desktop, separately.
- Tests: the bundle's CONTENT (a clone of the bundle has exactly the checked repository's commits and
  not one object more; the verifier's break "bundle made from the private clone" must be caught);
  different tips stop the push; a stale bundle beside a stopped push's record is refused by step (ii).

**D. The name in the tools' own output (finding 5).**
- A hit is masked BEFORE it is cut to length, never after.
- The masker masks the name with any number of NUL bytes between its letters (UTF-16 and UTF-32, both
  orders), in bytes and in text, without regard to case.
- No traceback of any of the four scripts prints an unmasked line: an exception that reaches the top is
  printed through the masker (say how).
- Tests for each, and the verifier's breaks M1 and M2 (bytes masking made case-sensitive; text masking
  without NULs) caught by a test's own assertion.

**E. The machine-name file (finding 13's `judge`; finding 1's test).** The lead's ruling: the name is 4
to 15 characters of ASCII letters, digits and hyphen, and nothing else; anything else is refused by name
by every script before any search (a one-letter name rewrote every "w" of a history). The real file fits
(the lead checked it inside Python and printed one yes). The control-byte test is tried at each side of
each bound of the rule, not at one byte in the middle: 0x00, 0x1F, 0x20, 0x2C, 0x2D, 0x2F, 0x30, 0x7E,
0x7F, 0x80, and both lengths one outside the range.

**F. What the rewrite carries, stops, or falls over on (findings 6, 7, 8, 12; K31).**
- Signed commits: on the pinned git the export drops `gpgsig` silently, so "the rewrite stops at a signed
  commit" is untrue and G1 fails later for another stated reason. Make the stop real: before anything is
  exported, every commit's own header lines are read, and a commit holding any header other than `tree`,
  `parent`, `author`, `committer` and `encoding` is refused by name (gpgsig, mergetag, any other). Tests
  with the verifier's three hand-made commits.
- A tree entry named `.git` in any case is stopped like the other four kinds. Say in the README which
  names git or a host would still refuse that the rewrite carries.
- The survey does not fall over on a file name that is not UTF-8; its exit code is one of its own.
- The rewrite and the checker cannot disagree about where the trailer goes or about what a rule
  replaces: ONE function for each, used by both sides of the comparison where the README does not need
  them independent, or two that are shown equal on a list of cases (the verifier's five trailer forms:
  NBSP after the colon and at a line's end, Latin-1, an em space, `\xff`; and the long s). Case is folded
  for ASCII letters only on both sides, as README 132 says. Say which you chose and what independence
  between the two scripts is given up by it, if any.
- A source with `objects/info/alternates` is refused like grafts and a shallow file, with a test.

**G. G7 and the object reads (finding 11; finding 13's cat-file; break C1).**
- G7 reads every commit of the original branch, not its tip alone (the verifier's break C1 caught).
- G6 and G3 check `cat-file`'s exit code and compare the count of objects read with the count listed; a
  short read is a FAIL by name. A break for each.
- An honestly shared blob (the same bytes at a dropped and a kept path) fails G7: stated, with what the
  lead does then. A research file that sat under `research/` only on another branch is not known to G7:
  stated, in G7's own "does not hold".

**H. Tests that hold less than their names (finding 10).** Each gets its case and a break caught by the
test's own assertion: an empty entry name; the header stop on the `encoding` header and on a header
that holds the name only once its NULs are taken out; the message's NUL-less stop; the survey's gzip
layer; the shallow refusal of `rewrite.py` and of `check.py` each on its own. Then, for **every test this
round or the third round added or changed**: its list of cases beside the code's own list of kinds (each
member of a tuple, each branch, each side of each bound), in a table in the report; a member with no
case gets one.

**I. The text.**
- "another encoding" is still true of the code (a UTF-7 user path passes all seven) and is back in the
  README where the limits are.
- Every sentence of the README the verifier calls untrue (its findings 4, 6, 9, 12 and 14, and README 128
  on false finds: a clean large random file fails G6 on raw hits) is made true or taken out.
- Rows K15 and K34 of its table: stated.
- **Every figure.** A table in the report of every figure in the README (a count of patterns, kinds,
  tests or breaks, a length in a pattern's description, a byte value, an exit code, a line count): where
  it stands, its source (a line of the code, of a test, or of a run), and the value redone from that
  source. A figure not in the table was not checked.

## What does not change

The rules (`rules.json`), the placeholders, the trailer, what is dropped and kept, the lead's rulings of
the second and third rounds. If a mend seems to need a change there, stop and say so in the report
instead.

## Runs

As before: everything runs on aibox in the pinned image through the start gate (name PH4), one busy
process of yours, booked as `OpenPHY/PH4` when ten minutes or more; on the desktop only reading, editing,
git that reads, a command of a second or two; waiting is by a background start and its one notice, never
a loop on the desktop, and no monitor that fires on every line. A run is done when its notice arrives and
its output file is there to read: never write such a notice yourself. In one or two batched runs: the
tests (all pass), the break harness (every break caught by its own test's assertion, the verifier's ten
missed breaks among them), the three dry runs (seam-5, public-prep, the `main` rehearsal) with the tips
the same twice and the checker's lines. If the tips differ from the third round's, say why (the rules did
not change, so they should not). G4 will still fail on real data (no verified public tree exists yet):
say so, do not work round it.

## Report

Your last message is your report, complete in itself, headed `# PH4 report: the public history, fourth
round`: the limits table (yours beside the verifier's thirty-five, each row ending mended or stated with
the words); sections A to I, each with what was done, the test and the break that hold it, by name and
line; B's table of patterns; H's table of cases; I's table of figures; every run with start and end from
`date`, the load and its last lines; the nine files' SHA-256; the commands of the real push as they now
stand, in order, with what the lead reads at each; what is unverified. Then, last, under the heading
`## For the lead only`, the answer to what the message that starts you asks about particular findings,
and nowhere else in the report. Do not end on an interim sentence: if you are waiting for a run of your
own, wait for it and report when it is done.
