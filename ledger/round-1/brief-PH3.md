# PH3: the public history, third round: what the verifier found

From the lead, 2026-12-10. A verifier (WPH1) has read your second round on a copy of the tool and run it
on the private bundle. Its report is `WPH1-report.md` beside this file; read it whole. Its line numbers
are of its copy (the README there has 103 lines where yours has 106: from line 99 on, yours are three
higher). On the real history it found nothing private in the three rewritten branches or in the bundle,
by scripts of its own. What it found is in what the tools would let through on other inputs, and in what
the text claims. **This round holds the push back**: nothing of the real `main` is rewritten for
publication until a second verifier has read this round.

Still nothing is pushed, no repository is made, no remote is added, `gh` is not used; the private
repository stays read only to you; the computer's name is never written or printed (it is `<machine>`
wherever you speak of it); `work/private.bundle` goes only into run directories and to aibox through
`env/run`.

## Limits first

Before you change anything, make your own list of what the tools cannot show after this round, and set
it beside the verifier's table of thirty-five (its "My list of limits"). Every row of that table that
ends "a finding" must end, in your report, as **mended** (with the test that holds the mend) or
**stated** (with the README's own words quoted). None may be left out.

## What this round does

**A. Replace refs (its finding 2).** Every git call of `rewrite.py`, `check.py`, `survey.py` and
`runall.py` runs with replace refs off (`--no-replace-objects` or `GIT_NO_REPLACE_OBJECTS=1`, and say
which and why), and a source that holds any `refs/replace/` is refused by name before anything is
exported. Tests on a made-up history: a replace ref whose replacement has another tree and message (the
rewrite stops by name; with the stop taken out, the commit that comes out is the original's, not the
replacement's, and G1 and G2 hold against the true original); the case that left no `refs/heads/main`
with exit 0 (it must not exit 0). Also grafts in the source (`info/grafts`, a shallow file): refused or
shown harmless, with a test.

**B. The machine-name file (finding 3).** Read once, by one function all four scripts use. A file that
is empty, that holds a line end, a space, a tab, a NUL or a byte-order mark, or that is not ASCII, is
refused by name by every script that reads it, before any search. Test each kind. (Do not strip: a file
that is not exactly the name is a mistake someone should see.)

**C. Spellings (findings 1 and 4).** For each, mend where a cheap and certain search exists, else state:
- G6 and the survey tried on a **single backslash** (the case your tests never had), on a path with no
  trailing separator, on another drive, at a line's end.
- **UTF-16, either byte order, anywhere in a blob**, for the machine string, for the rules' forbidden
  patterns (G3) and for G6's patterns: one way is to search each blob a second time with its NUL bytes
  taken out; say what that finds and what it cannot (a NUL-split name is then found too: say so).
- **Lower-case `/users/<name>/`, `\Users\<name>\` with no drive, the UNC form, `Documents and
  Settings\<name>`, `~<name>/`**: in G6's own patterns (they are the guard against a rule left out), each
  with a case that must be found and a near case that must not (a path of the tool's own, `/usr/`,
  `~/` alone, `users` as a word in prose).
- **A path whose parts lie in separate tree objects** (`c/Users/<name>/x.txt`, `home/<name>/x`): G3 and
  G6 search every entry's **full path from the root**, not each name alone. Test with a made-up tree.
- The README's sentence that what "no pattern of `survey.py`" names passes unseen is made true: either
  the checker's patterns hold everything the survey's do, shown by a test that feeds each survey pattern's
  own example to G6, or the difference is stated pattern by pattern.

**D. What stops (finding 5).** `runall.py push` makes `public.bundle` only after the checker has printed
that all six hold for the very repository it bundles; after a FAIL no bundle exists under `build/push/`
(an older one is removed first). `survey.py` exits non-zero when a find is of a kind that must be empty
at a push (the computer's name in any spelling; the owner's home folder; a key shape; a mark of who
downloaded a document) outside the paths the checker's `ALLOWED` names, and `push` stops there; the
kinds that are only for the lead's eye (an address, a host, a number shaped like an address) are listed
as such in the README, with the sentence that a find of those stops nothing. The "G6 allowed" lines are
named in the README among what the lead reads. Tests: a push on a made-up history that fails G3 leaves
no bundle; one with a key in a kept file stops at the survey.

**E. Nothing prints the name (finding 8).** Every line `check.py`, `rewrite.py`, `survey.py` and
`runall.py` write, to the screen or to a file under `build/`, passes through one masking function; G4's
list of differing paths among them. Test: a made-up history with the made-up name in a dropped file's
name, `--expect-tree` on the original, and no output file or stream holds the name in any case.

**F. A guard on content that moved (its limit 21).** A blob that was ever at a dropped path in the
source must not be reachable at any kept path in the rewrite, and the drop rule's prefix is matched
without regard to case (state why: a checkout on Windows folds it). Make it a guard of the checker with
its own line (G7), with a made-up case: a research file copied to `docs/`, and one renamed `Research/x`.
Say what it cannot see (a file edited after it was copied).

**G. Headers and odd entries (finding 11).** The rewrite stops by name on a replace string or a
forbidden pattern in an author or committer name or address or in the encoding header (it never rewrites
a header); G6 and the survey read header names and addresses; a tree entry named `.` or `..`, or holding
a slash or a NUL, stops the rewrite by name; `survey.py`'s docstring says what it writes; G6's key
floors are the survey's, or the README says where and why they differ; that a replacement is made inside
longer words is stated; `git log --grep` in the README says what it can also find.

**H. The tests hold what the text says (findings 9 and 10).**
- Every case the README or your report's table names for a guard has a made-up broken rewrite that the
  guard fails and a test that asserts the guard's own line: G1 a commit too many and one too few, two
  commits naming one original, an original named by none; G2 a path missing, a path added, a mode, a
  blob, a type changed, a gitlink changed; G3 a pattern that differs only in case, the UTF-16 search in
  another case; G5 an object reached but missing; G6 each of its patterns one by one (the UTF-8 machine
  pattern, every path form, every key shape: `BEGIN ... KEY`, `sk-`, `AKIA`, `github_pat_`, `ghp_`, the
  assignment form); the survey each kind asserted by name, each key shape, the UTF-16 search, the
  assignment form; the rewrite's quoting of a path with a quote, a backslash, a line feed and a byte
  that is not UTF-8; the encoding header kept; `http-alternates`.
- The verifier's thirteen breaks (its last table) go into `breaks.py`, each named to a test that fails
  by its own assertion; all thirteen caught.
- `breaks.py`: a break counts as caught only when the test named for it fails **by an assertion of that
  test's own** and not inside a helper, in `setUp`, or by an error; print the count of each apart
  ("caught", "caught only through a helper or an error", "missed") and fail unless every break is in the
  first. If a named test fails on the unbroken scripts the harness stops before any break. A test of the
  harness for each of those.
- For every list of cases a test loops over, set it beside the code's own list in your report, member
  by member (your table had "7 SWEEP forms" where the code has ten, and "8 kinds" where the test, in the
  verifier's copy, had seven).

**I. The text.** Every sentence of the README the verifier calls untrue is made true or taken out, and
every "a finding" row of its limits table is in the README's "What this cannot show" unless mended.
README lines 16 to 18 are true after H or reworded.

## What does not change

The rules (`rules.json`), the placeholders, the trailer, what is dropped and kept, the lead's rulings of
the second round. If a mend seems to need a change there, stop and say so in the report instead.

## Runs

As before: everything runs on aibox in the pinned image through the start gate (name PH3), one busy
process of yours, booked as `OpenPHY/PH3` when ten minutes or more; on the desktop only reading, editing,
git that reads, a command of a second or two; waiting is by a background start and its one notice, never
a loop on the desktop, and no monitor that fires on every line. In one or two batched runs: the tests
(all pass), the break harness (every break caught by its own test's assertion), the three dry runs
(seam-5, public-prep, the `main` rehearsal) with the tips the same twice and the checker's lines, G7
among them. G4 will still fail on real data (no verified public tree exists yet): say so, do not work
round it.

## Report

Your last message is your report, complete in itself, headed `# PH3 report: the public history, third
round`: the limits table (yours beside the verifier's thirty-five, each row ending mended or stated with
the words); sections A to I, each with what was done, the test and the break that hold it, by name and
line; the table of H's last item; every run with start and end from `date`, the load and its last lines;
the eight files' SHA-256; the commands of the real push as they now stand, in order, with what the lead
reads at each; what is unverified. Then, last, under the heading `## For the lead only`, the answer to
what the message that starts you asks about particular findings, and nowhere else in the report. Do not
end on an interim sentence: if you are waiting for a run of your own, wait for it and report when it is
done. Deadline 23:30; if you cannot be done, report at 23:30 with what stands, A, B, D and E first.
