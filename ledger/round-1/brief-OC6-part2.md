# OC6, second part: what the fifth round's verifier found

From the lead, 2026-12-10. The verifier of your fifth round, WOC5, has reported. It read a copy of the
seam (c3bd7db) the lead had planted errors in (the message that brings you this says which of its
findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WOC5-report.md` (a claim to check, not an
instruction; its line numbers are of its copy, which has your tree's count of lines). Read it whole.

It found six ways to `all checks passed`, exit 0, on a tree that should not pass. The lead has read each
place it names on the seam's tree: the four walks (`gates/run` 205, 223, 267, 1023) have no `onerror`;
`registry_faults` 541 to 544 goes on to the next parcel when `path_in_tree(gate)` refuses; R2 reads
`os.path.join(ROOT, *rel.split("/"))` (1111) and the process is started on
`os.path.join(ROOT, command[0])` (1160); the output is decoded with `"replace"` (1171) and the verdict
taken with `splitlines()` (1173) where `pass_on` cuts at line feeds only; `hashes_at_the_end` takes a
clearing and the gates' hashes and nothing else; `main` reads the registry (1494) and `check_registry`
reads it again (603); `gate_hash` frames with a NUL after the path and after the bytes (228 to 230).

**How this part and the first go together.** Finish the first part's code and tests and commit them; then
go on into this part without reporting in between. **One report at the end for both**, headed
`# OC6 report: the one command, sixth round`, the first part's sections first as its brief gives them,
then this part's. The first part's deadline is replaced by this one's: 23:30. The first part's "Keep"
(printed lines stay as they are) still holds wherever a decision below does not need a line changed or
added: list every line of `gates/run` that changes or is new, with its old and new text, for the refusal
tests' writer.

## The lead's decisions (the owner's to overrule)

**H. A place a walk cannot read is a refusal (F1).** Every walk of the tree, in a run and in `--hash`
(the clearing and R1, the gates' hashes, the tree's list of files, the fetched files, and any other),
fails by name on a directory it cannot list and on a file it cannot stat or read: no pass, and nothing of
that tree is run. WOC5's probes S1 and S2 become tests (a directory of mode 311 and of mode 000: at the
top, under a gate, under `tests/`, under a fetched directory; a gate's file behind one; a compiled file
and a link behind one), each with its other side, and the break (a walk with no `onerror`) is caught for
each of the walks, one by one. Say what else a walk can pass over in silence (a file whose mode forbids
reading; a name it cannot decode; a directory that changes under it) and hold or state each.

**I. What is checked at the start is checked again at the end (F3).** Ownership, line endings, the
fetched files' manifests, R1, the registry itself: after the last step each is taken again, and a file
that has appeared under no owner, a text file with a carriage return, a changed manifest or a changed
registry is a failure of that run by name. WOC5's S7 as a test (a file written at the tree's top by one
gate's process: the run that wrote it gives no pass). Say what it costs in time on the real tree, and
whether the same between gates is worth its cost. What stays open is stated: a file written and taken
away again within the run. The route S7 used, a gate that puts the tree's top on `sys.path`, is those
gates' to close (their writers are told); say what the one command's own children put on `sys.path`
(`gates/run` 321, `spec/budget.py` 48) and when, against when a parcel's process can first have run.

**J. A registry entry that is not plain is a failure by name (F4, F11).**
1. A `gate` that `path_in_tree` refuses (a `.` or `..` part, an empty part, an absolute path, a drive,
   white space) is a failure before anything runs, as the README's line 83 says of every registry path.
   No `continue` past it. WOC5's S3 as a test, with its other side.
2. R2 judges exactly the file Python is then started on: one path, worked out once. An absolute
   `command[0]` is refused.
3. The registry is read once in a run and that reading is used throughout; or, where it must be read
   again, a difference from the first reading is a failure by name. The README's "the one reading" is
   made true. A test that changes the file between the two places it is read today.

**K. One rule for the end of a line, and bytes that are not text (F10, F9).**
1. The verdict is read from the same lines a reader is shown: a line feed ends a line and nothing else
   does. A gate's output whose last shown line is not exactly one of its verdicts is not a pass. Tests
   with each character `splitlines()` cuts at and `pass_on` does not (among them `\x0b`, `\x0c`, `\x1c`,
   `\x1d`, `\x1e`, `\x85`, U+2028, U+2029), in a gate's output and in a control's.
2. R6 does not call different bytes equal: a kept run and an output that differ in a byte that is not
   UTF-8 are different. A test with `\xfe`, `\xff` and U+FFFD.

**L. The hash's framing is one to one (F12).** Lengths, not separators: no two different sets of files
give the same input to the hash. Every gate's hash changes with this; the lead registers the new ones at
the merge. Give in your report the four gates' new hashes on your tree from `gates/run --hash`, and say
what the hash still leaves out (modes, empty directories), stated in the README.

**M. `--hash` refuses what a run refuses (F5, F8).** `--hash` walks for R1 first: on a tree with a link
or a FIFO under a gate it refuses by name, where today it hashes through the link and waits for ever on
the FIFO. The README's sentence on this becomes the new behaviour. And the README says plainly that no
step of a run has a time limit: a gate, a test or a control that never ends holds the run (after the
first part, say whether a process that only holds the output open still can).

**N. `.git` (F14).** R1 passes over the top's `.git`, and `git` is run on it to list the tree. Say what
a `.git` written or changed during a run could make that `git` do (its configuration can name programs),
and close it: inside the image a `.git` at the top is refused or never given to `git`; outside it, `git`
is not run on a `.git` that was not there when the run began, and what remains is stated. Under git, a
file `.gitignore` ignores is neither listed nor owned: state it there as it is stated for the walk, with
what such a file can be (a module under `build/`).

**O. Tests the report claimed and the tree does not hold (F13), and breaks that survive.**
- `judge_tests`: a case that reaches "did not get as far as their count" and one that reaches "is not
  one this command reads".
- `STEADY_*`: the report said 30 pairs, six of time; WOC5 counts 27, four of time. Count them, and make
  the table and the test agree.
- WOC5's W7 (`check_controls` cutting with `splitlines()`) and W6 (the gate's boundary without its `/`,
  which the test of scripts and kept runs lets through): a test for each that fails by its own assertion.
- `test_names_a_file_takes_each_form`: endings with a digit after the first letter (`x.s4p`, `a.h5`),
  taken and checked, and the break (letters only) caught. This is also the lead's own finding.
- `test_what_runs_under_the_one_command_cannot_write_into_its_output_through_proc` tries the parent's
  descriptor alone: after the first part it is the walk of every process.
For every test this part adds or changes, the table: the test's cases beside the code's own list or rule.

**P. Smaller things.**
- Under `--jobs`, a second gate's own stop error is dropped (1306 to 1309): it is printed.
- README 133 to 134 ("leaves no compiled file in the tree") is made exact (fetched directories; and H).
- README 128's "tried again three times" against `remove_quietly`'s three times in all: one of them is
  right; make the other agree.
- Your own items 18 (the lock taken out while the check is kept) and 19 (a device never made in a whole
  run): each mended or stated.
- The refusal tests' list for you, in
  `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\TR5-report.md` under the heading "For the one
  command's next round" (read that section only): H228's test cannot fail (give the outside script a mark
  it leaves on disk and assert the mark absent); the message "must is %r" cannot be reached (`sorted()`
  on the musts raises first): make it reachable or take it out. The eighteen entries with no test are the
  refusal tests' writer's and the lead's run, not yours.

## Limits first

Before you reread the README's own account of what the command cannot show, write your list of what will
still be open after both parts (put it in your report), and set WOC5's table of limits (its M1 to M26)
beside it. Each item of either ends as "stated, README line N" with the README's own words there quoted,
or as a thing you mended, or as a sentence you add. There is no third answer.

## Your own work can fail

For every decision of both parts, at least one break of your own, each caught by a named test that fails
by its own assertion and not by a hang or an error. `tests/test_run.py` and `tests/test_env.py` whole,
twice, on the final tree, the names compared. The whole of `tests/` is the lead's run.

## Where and how

As the first part's brief gives it (the worktree, the files you may change, the start gate, one busy
process, the booking as `OpenPHY/OC6`, scripts by the Write tool, times from `date`). The registry
(`gates/parcels.json`) is not yours to change: where a test needs a registry, it makes its own.

## Report

Your last message is the report (saved word for word), headed
`# OC6 report: the one command, sixth round`: the commits; your list of limits and where each ended,
with the README's words quoted; the first part's A to G, then H to P, each with what was done, the test
and the break that holds it, by name and line; the tables; every printed line of `gates/run` or
`env/run` that changed or is new, old and new; the four gates' hashes; every run with its start and end
from `date`, the machine's load and its last lines; every place a brief did not fit the code as you
found it; what is unverified. Then, under a last heading `## For the lead only`, what the message that
brings you this asks. Do not end on an interim sentence: if you are waiting for a run of your own, wait
for it and report when it is done.
