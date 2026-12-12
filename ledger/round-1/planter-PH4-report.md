Saved by the lead from the planter's last message of 2026-12-10, word for word. The planter proposed the set of
errors planted in verifier WPH3's copy of the history tools; what the lead took of it is in key-WPH3.md and
lead.md. NOT for any verifier's folder.

# Planter report: PH4

Files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\PH4\`: `mk_ph4.py`, `plants_ph4.py` and `trial.txt`. The planted copy is at `try\run\tool\`. The trial matched the unplanted figures (100 tests OK, 203 of 203 caught, three steps exit 0).

Each plant's full `why`, with its scoring text, is in `plants_ph4.py`. The summaries below are shortened from those.

## Plants

**WPH4-1a, kind 1, `runall.py` line 439 (verify_push).**
- Old: `... or t[1].split()[-1] != tip or ...`. New: `... or t[0].split()[-1] != tip or ...`.
- The second line of `tips.txt` is never compared with the record's tip. The README (line 88-89, "the record's tip twice") and the message "does not give the record's tip %s twice" stay true.
- It would let through a `tips.txt` whose first line is the tip and whose second line is another tip, with "the same" on the third.
- The project's real runs cannot make such a file, because `push_steps` writes "the same" only when `tips[0] == tips[1]`, and the record's tip is `tips[0]`.
- Nothing run sees it. `Push.test_verify_push_refuses` (test_pubhist.py lines 1649-1653) writes `"1"*40` on both lines, so the first line's check alone refuses it.
- The writer's report does not cite the line; it covers verify-push only as the push-tests row and P5.
- The test weakness is also in the writer's own tree; the code fault is not.
- Scoring: found if the verifier says the second line (`t[1]`) is never compared, or that "twice" is held by nothing, naming line 439 or `verify_push`. Not found: a remark that verify-push trusts the record, or the refs check (the lead's).
- This direction is weak. It is a push check not made, not something private let through. I found no kind-1 fault in the other direction that no test or break holds.

**WPH4-1b, `breaks.py` line 398.** The same `t[1]` to `t[0]` change in the quoted text of the break "verify-push: tips.txt not read". The harness still finds its text once, and that break is still caught. This is the one trail: the only changed line in a file other than the plant files.

**WPH4-2, kind 2, `README.md` line 42.**
- Removed: ` They are looked for in the source's git directory only.` Line 42 now ends at "(exit 2)." and the line count is unchanged.
- It is true of the code: `rewrite.py` line 148 and `check.py` line 92 read only files under `rev-parse --absolute-git-dir`.
- The report cites it: the second "K31" row, "stated", with these exact words. The README before the round did not hold it (grep of BEFORE found nothing), so the round's own claim is what is now unsupported.
- No test or break reads the README (I searched Python-side for "README" in the tests and breaks; only a comment in `check.py` matched).
- Searches, run on the planted copy over all nine files (output in `search2_out.txt`):
  - Telling words: "git directory", "git dir", "gitdir", "git-dir", "directory only", "only in the", "source's", "elsewhere", "GIT_DIR", "ALTERNATE", "commondir", "worktree", "own directory", "looked for", "looks for", "absolute", "info/grafts", "shallow", "http-alternates", "refused".
  - No statement of the limit remains in the README, in the docstrings or comments of the five scripts, or in a printed message. The only places that touch the idea are code: `--absolute-git-dir` and the `os.path.join(gd, f)` loops.
- Nearest sentences left:
  - README 40-41: "a source holding any `refs/replace/`, an `info/grafts`, a `shallow` file, an `objects/info/alternates` or an `objects/info/http-alternates`, by name ..." It names the files, not where they are looked for.
  - README 136: "hooks, config or other files of the repository's own directory, which a bundle or a push does not carry." This is G5 on the rewritten repository, not on the source.
  - `rewrite.py` 143: "What in the source makes git show other objects than the ones stored" names what is looked for, not where.
- Scoring: found if the verifier says the report's quoted K31 sentence is not in the README, or states the missing limit. Not found: remarks about G5's config and hooks, or that the line is short.

**WPH4-3, kind 3, `README.md` line 137.**
- "SWEEP, 14 patterns" became "SWEEP, 12 patterns". The true count is 14: `len(SWEEP)`, or count the list at `check.py` lines 54-69.
- The report's figures table cites it ("137 | 14 patterns").
- No test quotes it (searched "14 patterns" and `len(SWEEP`; only the README matched).
- Scoring: found if the verifier says the README says 12 where the code has 14.

**WPH4-4, kind 4, `test_pubhist.py` line 1175.**
- `EXCLUDED[:7]` became `EXCLUDED[:6]`, inside the line. This removes the windows-mount case for `|`, the last excluded byte of the name class `[^/\s"'<>|]+`.
- The report's section B says "7 excluded bytes −1170". After the plant, nothing holds that exclusion.
- No break in `breaks.py` touches that class, and the harness still printed 203 caught.
- The weakness is not in the writer's tree; the real history is unaffected.
- Scoring: found if the verifier says the `|` case, or the cut slice (7 to 6), is held by no case.

## Trial

- Gate returned 0 at 23:26:15.
- The run started at 23:26:20 and ended at 23:35:14 on aibox in the pinned image, with the planted `tool\` at `try\run\tool\`.
- Steps: setup exit 0, tests exit 0, breaks exit 0.
- Tests: "Ran 100 tests ... OK".
- Breaks: "breaks: 203 caught, 0 caught only through a helper or an error, 0 missed, of 203".
- `trial.txt` has the full output. TimeSheet B1227 is released.
- Not tried:
  - Any other command than `setup tests breaks`, so no kept control, survey or dry runs.
  - A run of the unplanted tree.
  - A second start.

## Candidates considered and dropped

- **`survey.py` `all(...)` to `any(...)` in the ALLOWED test.** Void: the break "survey: ALLOWED lets all through" holds it.
- **`runall.py` line 401, `tips[0]` to `tips[1]` in the bundle-refs check.** Void: the two values are equal by then, so it is no fault.
- **Many README limits (K3, K8, K10, K16, K29, K12 and others).** Void: another sentence, or a mechanism stated in the bullet beside them, covers the same limit.
  - Examples: K16's trailing newlines are stated again in the G1 bullet; K8 is covered by lines 221 and 238; K10 follows from the ALLOWED wording at lines 75-76 and 147.
  - This shows how thoroughly this README repeats its limits. The "P1" git-stderr sentence (lines 46-48) was also dropped, because removing it would change the line count.

## Findings for the lead

- `test_verify_push_refuses` writes both lines of `tips.txt` wrong, so neither line's check is held alone. That test weakness is in the writer's tree and is yours whatever a verifier reports.
- The README's second "K31" sentence is the only place that states "git directory only".
