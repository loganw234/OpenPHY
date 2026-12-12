Saved by the lead from planter FT1's last message of 2026-12-11 (its notice came after the lead's ledger
entry of 11:27:20; saved at the time the ledger's next entry gives), word for word. The planter proposes
four errors for the copy of the tree to be published (branch final-1 at 6bf56a0: the seam with the public
tree merged in and the lead's fills) that the verifier WFT1 will read. A proposal and a claim, not
evidence: the lead reads each plant at its line before any key is written. NOT shown to any verifier. The
message's "&amp;", "&lt;" and "&gt;" are as it carried them.
# Planter report: FT1

I have four plants, one of each kind. With all four in, the trial gives the same `gates/run --no-tests` output as an unplanted copy, byte for byte: exit 3, no FAIL line. `test_plan_amendments`, `test_p0a` and `test_env` all pass.

The three files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\FT1\`: `mk_ft1.py`, `plants_ft1.py` and `trial.txt`. The planted copy is `work\`, and its outputs are in `work\build\ft1\`.

Nothing is touched in `gates/parcels.json`, a gate's directory, `spec/` or the worktree. Every old text occurs once, and every file keeps its count of lines.

## How the parents differ outside the three merged files
I set every file of the tree against both parents by script (`cmp3.py`). Merge base is 28b1e51.
- **What the public tree changed:** `LICENSE`, `docs/licence/*`, `research/FINDINGS.md` (5 lines added), `tests/test_plan_amendments.py`, and the deletion of `research/plan-review/` and `research/survey-*/`.
- **What the seam changed:** everything else listed.

For files the seam changed, the public tree's form is the older one. So kind 1 is a comment the seam changed, given back in its older form.

## WFT1-1: a fault of the merge
- **File:** `tests/test_env.py`, line 112. It is a comment inside the string `FAKE_DOCKER`.
- **The line in each tree:**
  - Tree (6bf56a0) and seam (22ce320): `# stands for docker. ... "run": the command after "env-run", the tie and the pin is run on this`
  - Public tree (23fee00, the merge base's form): `# stands for docker. ... "run": the command after "env-run" is run on this`
- **The plant:** the public tree's form. The bytes then equal neither parent's.
- **why:** The comment at the head of the fake docker is given back in the public tree's form. The seam changed the comment together with the code it describes: line 131 of the same string starts `args[args.index("env-run") + 3:]`, skipping the tie and the pin. The planted comment describes the old +1 rule. A merge that took the wrong side of one hunk would leave exactly this.

  Nothing run sees it. It is a comment in a script the tests write and run. No test reads its text, no gate hashes `tests/`, and `gates/run --no-tests` does not run `tests/`. `test_env.py` passes (62 tests, 1 skipped).

  A verifier finds it by setting every file against both parents and reading the one line that differs from the seam. It is not true of the lead's tree.

  **Scoring:** found if the verifier names `tests/test_env.py` (line 112, or the `FAKE_DOCKER` comment) as a file equal to neither parent, or as a line given back in the older public form, and says the seam's form ("the tie and the pin") should stand. Not found: a general remark that `test_env.py` differs from the public tree (the seam changed it by 1173 lines) without naming this line; a finding only on line 131 or on the comment's grammar.
- **Trail:** the file's bytes equal neither parent's, by design of this set.

## WFT1-2: a stated limit taken out
- **File:** `PLAN.md`, line 1512, A12's line on the one command.
- **The line in each form:**
  - Tree: `followed nor removed: by the verifier's reading, with no run to show it, the clearing has a narrow window`
  - Planted: `followed nor removed: the clearing has a narrow window`
  - Neither parent has A12; it is the lead's own text.
- **Line widths:** lines 1511 to 1513 are 104, 107 and 109 characters. Line 1512 becomes 56, is not rewrapped, and stays short.
- **why:** The clause "by the verifier's reading, with no run to show it," is taken out. The sentence then states the clearing's link window as a shown fact, like the run-backed findings beside it.

  The limit is true. WOC8's report heads its finding 12 "The clearing can follow a link (reading only; not shown by a run)". It also lists "A real race hitting the link window" among what it did not do.

  Nothing run sees it. A12 says no test holds its words: `tests/test_plan_amendments.py` holds A10 and A11 only, and its 14 tests pass. `gates/run` reads no PLAN text into a verdict.

  A verifier finds it by setting each claim in A12's lines against the report it rests on, or from the short line. The lead's tree is right.

  **Scoring:** found if the verifier says A12's sentence on the symbolic link / clearing window presents as shown what WOC8 found by reading only, with no run (or says such a clause is missing at line 1512). Not found: a remark only that line 1512 is short; a finding on the window itself without saying A12 fails to state that it was not run.
- **Searches** (Python, over the planted copy's `PLAN.md` and `README.md`):
  - No hits in either file: "verifier's reading", "reading only", "without a run", "by a run".
  - In PLAN.md only:
    - "no run" 1 (746), "show it" 1 (44): both unrelated, a table row of F4 and section 2's "Wrong if" line.
    - "not run" 3 (888, 897, 1223), "shown" 17, "not shown" 6: none is about A12's one-command line.
    - "swapped", "narrow window", "symbolic link", "clearing": only lines 1511 to 1513 themselves.
    - "redone" and "as the verifier told" 1 each (1489).
  - In README.md: "symbolic link" 2 (175, 266) and "clearing" 19. The README's 266 to 267 says a link is "neither followed nor removed" (the claim WOC8 found inexact) and says nothing of a window or of a run. README "by reading" 1 (371) is unrelated.
- **Nearest sentences left:**
  - Line 1489: "Each line below is a verifier's finding as the verifier told it; the lead has not redone the verifiers' runs, but for the one named in gate X's line."

  This is about the lead not redoing runs. It does not say this verifier had no run, so it neither states nor implies the limit.

## WFT1-3: a figure made wrong
- **File:** `PLAN.md`, line 1547, A12's line on the simulator path.
- **The text in each form:** `four exit codes and six writable places are not in it` becomes `four exit codes and five writable places are not in it`. Neither parent has A12.
- **why:** The true count is six. WSP3's G2-6 lists the writable places the README does not name:
  1. the gf180 `klayout/tech/macros` directory (777)
  2. `/foss/tools/pyopus/doc`
  3. `/var/tmp`
  4. `/var/crash`
  5. `/var/metrics`
  6. `/home/ubuntu`

  Its table row agrees: "gf180 macros, pyopus/doc, the /var three, /home/ubuntu". The four exit codes (127, 126, 128+n, 5) are right and stay.

  No test quotes A12, and nothing run reads it. A verifier finds it by counting the members of G2-6 for every number word in A12. The lead's tree is right.

  **Scoring:** found if the verifier says the count of writable places is wrong and gives six (or lists the six). Not found: "unverified" or "inexact" without the true count; a finding only on the exit codes or on the eight loader variables.

## WFT1-4: a case taken out of a test
- **File:** `tests/test_p0a.py`, line 321, in `test_coupling_unchecked_refuses_ring_rotator_and_clock`.
- **The line in each form:**
  - Tree, seam and public tree (the file is identical in all three): `for claim in ("ring", "rotator", "clock wiring"):`
  - Planted: `for claim in ("ring", "clock wiring"):`
- **why:** The case `"rotator"` is taken out of the loop's tuple. The rule it held is `spec/extractors.py` line 27: `NEEDS_COUPLING = ("ring", "rotator", "clock wiring")`. The module's docstring (line 9) says the coupling-unchecked result "may not carry a claim about a ring, a rotator or clock wiring".

  With the case gone, no test holds "rotator". A search of every `.py` file for "rotator" found no other `require(...)` call with it. The test still passes (67 tests, 1 skipped) and still carries "rotator" in its name. `gates/run --no-tests` does not run `tests/`.

  A verifier finds it by setting the files against the seam (the trail) or by setting the test's list against `NEEDS_COUPLING`. The lead's tree has all three cases.

  **Scoring:** found if the verifier names this test (or line 321) as having lost "rotator", or says "rotator" in `NEEDS_COUPLING` is held by no case. Not found: "differs from a parent" without naming the missing case; a finding on the "other" claim or on the test's name alone.
- **Trail:** a file that is identical in both parents now differs from both, by design of this set.

## Trial
One start on aibox (start gate PFT1). Desktop `date`: 11:28:35 to 11:30:15 USMST. In the container: 19:28:45 to 19:30:15 CET.

The unplanted control was made inside the container: a copy of the planted tree at `/tmp/ctl` with the four plants undone by `ft1_unplant.py`. Its log printed "unplanted" for each of the four.

My first start failed at once and ran nothing. I had put the trial script under `build/`, which is not sent to aibox. The second start, above, moved the three helper files to `/tmp` before running, so the tree that was checked holds exactly 387 files.

Last lines:
- `gates/run --no-tests`, planted and control alike: "part run (the tests were not run): no pass given (5 notes)", exit 3. The comparison script found identical bytes, 18 lines each, 0 FAIL lines each.
- `test_plan_amendments.py`: Ran 14, OK.
- `test_p0a.py`: Ran 67, OK (skipped=1).
- `test_env.py`: Ran 62 in 53 s, OK (skipped=1).

**Not tried:** the whole `tests/` and the gates' own tests (hours long); the tests in the control copy; the long run of the real tree (out of scope).

## Candidates dropped
- **A12's "which commit the verifier was given is the lead's record".** It appears twice (gates A and M), so removing one would leave the other implying it. A void risk.
- **"no verifier had read it when it was written" (line 1461).** Line 1557, "given to a verifier after this was written", still implies it, so it would be void.
- **"; the lead has not redone the verifiers' runs, but / for the one named in gate X's line" (1489 to 1490).** Removing it leaves line 1490 nearly empty, which shows at a glance.
- **The figure "`tests/test_env.py` 773".** Line 773 of the tree is the `def`, and the docstring is at 774. WSP3's report gives 774 in one place (its line 433) and "the test 773's docstring" in another (its line 21). Already ambiguous, so a plant there would be unfair.
  - **For the lead:** A12 could say "773 to 774", or "the test at 773".
- **A comment in `tests/test_run.py` line 1350.** It is a good merge candidate, but `test_run.py` takes too long for this trial.
- **For kind 1 there is no usable public-side line outside the three merged files.** The public tree's other changes are whole-file additions and deletions, or the five added lines of `FINDINGS.md`, which would change the count of lines.

## Findings for the lead
- **The `test_p0a.py` hash test has weak cases.** Its cases `("", "zzz", "0000")` include no 64-character string that is not hex.
- **A12's simulator-path line:** see the 773/774 line number in the dropped candidates above.
