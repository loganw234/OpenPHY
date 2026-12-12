# TR4: the refusal harness, fourth round

From the lead, 2026-12-10. For the writer of the refusal tests and the harness that removes refusals
(TR3's agent, resumed). **The base is the seam branch `seam-5` at 4f3df7b** (the one command's third round
merged, 2026-12-10 10:06). On that commit `python -I -B tests/fixtures/refusals/mutate.py list` ends:
"automatic by file: spec/profile.py 52, spec/extractors.py 11, gates/run 99, sim/spice.py 5, env/run 7,
spec/budget.py 27, spec/pad.py 8; manual not applying: 26" and "346 removals, 320 distinct texts, 26
central; none refused" (the lead's run on the desktop). The one command's writer reports one quoted line
moved by its round: the entry "run_one: compiled files are cleared before a gate is run" quotes
`'    clear_bytecode()\n    cmd = PY'` and the code now reads `'    cleared()\n    cmd = PY'`; it found no
other quoted text among those it changed, and its last commit (`PY` now carries `-B`) moved none. Its two
reports are `OC3-report.md` and `OC3-final-report.md` in the ledger folder: read them for what the round
added.

Your branch `tests-refusals-3` was merged into the seam at 3358a72 (your ea2ed22). Since then the seam has
taken the budget's sixth round and the one command's third round. Start: a new branch `tests-refusals-4`
cut at the base commit, in your worktree or a new one beside it (never switch another checkout).

Hours and rules: as in the message that resumes you. Every run of ten minutes or more is booked. One busy
process on aibox unless that message says otherwise.

## What is owed

1. **The by-hand list applies again, every line.** On the seam `mutate.py list` reports by-hand lines that
   no longer apply (25 before the one command's third round, 26 after; its writer's count: 137 by hand, 62
   of them in `gates/run`). For each: quote the present code, or, where the refusal itself is gone, remove
   the entry and say so in the file with the commit that took the refusal out. Zero "not applying" at the
   end, and `list` refusing nothing.
2. **The one command's third round.** Its writer reports the lines it moved (TO FILL: the list). Beyond
   those, every refusal that round added has a removal and a named test that catches it: the FAIL for a
   compiled file that cannot be cleared; the FAIL for a gate whose directory has gone at its turn; each
   fault `check_controls` names (no name, a command that is not a list of words, a script or path
   argument absent, `must` neither pass nor fail, a kept file absent, a kept file's last line not the
   verdict); `--jobs` over the cap, with a leading zero, with a trailing newline; `--hash` with
   `--controls`. Where a test of that writer's already catches the removal, name it in the CENTRAL list;
   do not write a second.
3. **H59, H60, H61** (a gate's line, a FAIL message, an ok message left unescaped): a test each, shown
   failing under its removal.
4. **H15** is caught in a whole run, not only in a run limited to its test. Say what you changed to make
   that so (a limit by name for that removal, a shorter copy), and what the change costs in what the run
   can see.
5. **F8, `spec/profile.py`** (the lead's file; you may edit it for this and nothing else): finiteness is
   checked before order in `Quantity.__init__`, so a NaN in a range is refused as not finite, by name.
   A test that fails with the order put back. The profile's other tests still pass.
6. **The record's header:** the machine line says it is a container and names the image; the date is
   printed in UTC and says so. **The old kept runs** that `--prior` refuses for want of a tree line: remove
   them, with a sentence in the README of the fixtures saying which records are kept and from which
   commit.
7. **The tests that had no before-and-after** (your own list: the registry-cannot-be-checked tests and the
   inside-the-image test): each shown failing under its removal.
8. **The command for the whole removal run** on the base commit, with `--tests all` (the one command's own
   tests pass on the seam now, so NOT CLEAN should be gone: show the unbroken run's last lines). Measure
   one `gates/run` removal with `--tests all` and give the estimate for the whole run at one, two and
   three workers. The whole run is the lead's and may run overnight; do not start it.

## Rules the verifiers' findings have made

- A test named for something fails for it: show each new test failing under the removal or break it is
  named for. A removal that makes a test error out is not caught unless a named test that passed on the
  unbroken tree now fails (your own rule: keep it).
- The unbroken run is made twice and its test names compared before any removal run is believed: a name
  that changes between runs (a temporary path in a subtest's name) made every break of another harness
  look caught this morning.
- Every Python process the harness or a test starts carries `-I -B`. No `__pycache__` is left in the
  tree by a run: test it.
- What the harness cannot see, written as your own list before you reread the README's: each item ends
  "stated, <file> line N" or as a sentence you add. No third answer.

## Report

Your last message, headed `# TR4 report: the refusal harness, fourth round`: the commit; each numbered
point, done or not and why; `list`'s counts; every run with where it ran and its last lines, and the
name of every test that failed or errored in any run; the breaks' count with its baseline line; your
list of limits and where each ended; what is not done or not run. An interim sentence as the last
message loses the report.
