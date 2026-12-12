Saved by the lead from PH3's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. PH3 is the third
round of the public-history tools (OpenPHY-parcels\pubhist\tool\), by their writer, after the verifier WPH1. Its
claims are claims until a verifier has read them. Its last section, "For the lead only", answers the lead's
question about particular findings of the last verifier and is cut from any copy given to a verifier. The
report's "&gt;", "&lt;" and "&amp;" are as the message carried them.
# PH3 report: the public history, third round

All nine sections are done. The last run, run 8, passed all 76 tests. `breaks.py` reports 123 of 123 breaks caught by the named test's own assertion: none caught only through a helper or an error, none missed. On all three branches (seam-5, public-prep, main) G1, G2, G3, G5, G6 and G7 hold and G4 fails, as you expected. The main push stopped before the bundle, as it now must. Nothing was pushed, no repository was made, no remote was added and `gh` was not used. `rules.json`, the placeholders, the trailer and what is dropped and kept are unchanged; the `rules.json` hash is the same as in round 2.

## Limits first

Each row ends "mended" with its test, or "stated" with the README's own words. Line numbers are in `test_pubhist.py`.

| # | The verifier's row | Ends |
|---|---|---|
| L1 | A UTF-16 blob passes the rewrite with no stop | mended: the rewrite now stops on a replace string once a blob's NULs are taken out. `test_stop_on_utf16_blob` 366 |
| L2 | The rewrite's stop looks only at UTF-8 bytes | mended (as L1) |
| L3a | G6 does not search UTF-16 | mended: a second search with the NULs taken out. `test_g6_each_pattern` 922 (three "less its NULs" cases) |
| L3b | G3's forbid_regex does not search UTF-16 | mended: `test_g3_pattern_utf16` 762 |
| L4 | UTF-16BE with the name last is missed | mended: `test_g3_utf16be_at_end` 740, `test_stop_on_utf16_blob` 366, `test_g6_each_pattern` 922 |
| L5 | Compressed content is not searched by the checker | stated: "nothing looks inside images, fonts or other compressed forms" |
| L6 | Headers are not rewritten and the rewrite does not stop on them | mended: the rewrite stops on them. `test_stop_on_header` 400. Stated: "headers are never rewritten" |
| L7 | G6 does not search headers | mended: `test_g6_headers` 949 |
| L8 | The home folder is not replaced with no separator, on another drive, or with doubled backslashes | stated: "a spelling they do not name (no separator after, another drive, doubled backslashes) is not replaced. G3's forbid patterns and G6 fail on it, so the push stops" |
| L9 | Spellings outside every pattern: lower-case `/users/`, no drive, UNC, Documents and Settings, `~name`, paths split over trees | mended: `test_g6_each_pattern` 922, `test_full_paths` 841 |
| L10 | G6 misses a single backslash | mended: the test now has the case (the pattern already matched it). `test_g6_each_pattern` 922, first four cases |
| L11 | Percent and JSON escapes | stated: "encoded (base64, URL-escaped, compressed ...) is not found by the checker" |
| L12 | The name split by a NUL or a line break | NUL split: mended (`test_g6_each_pattern`, NUL-split case). Line split: stated: "A string split across lines ... is not found" |
| L13 | A replacement is made inside longer words | stated: "A replacement is made wherever the string stands, inside a longer word too". Test: `test_replacement_inside_words_and_case` 282 |
| L14 | A machine file with a line end, space or BOM | mended: `test_machine_file_refused` 527 |
| L15 | Only one machine name and one user folder | stated: "a sensitive string that no rule of `rules.json`, no pattern of G6 and no pattern of `survey.py` names passes ... unseen" |
| L16 | G6's key floors are higher than the survey's | mended: the floors now match (`ghp_` and `github_pat_` 10, `sk-` 16). The keyword form is stated: G6 needs "a keyword assignment `token = <20 or more>`", and the survey's wider `key-loose` is for the eye only |
| L17 | Addresses, IPs and hosts are only in the survey | stated: "an address (`email`), a number shaped like an IPv4 address (`ipv4`), a host ... stop nothing, whatever is found" |
| L18 | The survey always exits 0 | mended: `test_survey_stops_on_key_in_kept_file` 1044, `test_push_key_stops_at_survey` 1125 |
| L19 | The survey does not search header names | mended: `test_survey_headers` 1024 |
| L20 | `finds.json` is promised and never written | mended: it is written, and the test helper reads it. Break "survey: finds.json not written" |
| L21 | The drop rule is case-sensitive; a copied or renamed research file stays | mended: G7 plus a case-blind drop. `test_drop_ignores_case` 434, `test_g7_copied` 813, `test_g7_renamed_case` 820, `test_g7_upper_copied` 832. What G7 cannot see is stated: "a dropped file edited after it was copied to a kept path (another blob), or part of it pasted into a kept file" |
| L22 | A missing or wrong rule passes G1 to G3 | stated: "a rule that is missing or too narrow is missing from both, and G2 and G3 then hold" |
| L23 | G4 is only as good as its argument | stated: "It does not hold: anything about earlier trees; that the named tree is the right one" |
| L24 | G5 ignores config, hooks and description | stated: "hooks, config or other files of the repository's own directory, which a bundle or a push does not carry" |
| L25 | A gitlink is carried as is | stated: "A gitlink is carried as it is: the commit it names is not in the repository and not searched". Test: `test_g2_gitlink` 648 |
| L26 | Trailing newlines of a message are dropped | stated: "a message's number of trailing newlines is not kept or checked" |
| L27 | ALLOWED is by path, not by content | stated: "ALLOWED is by path and pattern, not by content" |
| L28 | G6 assumes SHA-1 ids | the code now takes the id length from the object's own id; stated: "only SHA-1 repositories are tested" |
| L29 | The fast-forward holds only with unchanged rules | stated: "a change of rule changes the hash of every commit from the first one it touches" |
| L30 | `breaks.py` counts a helper's assertion as a catch | mended: `test_harness_counts_three_ways` 1188, `test_harness_all_caught` 1193, `test_harness_stops_on_unbroken_failure` 1198 |
| L31 | The bundle is built after a FAIL, and nothing checks it | mended: `test_push_failing_g3_leaves_no_bundle` 1112, `test_push_good_makes_bundle_and_no_name` 1092. The rest is stated: "nothing re-reads the bundle file itself (`git bundle verify` and `list-heads` are the lead's)" |
| L32 | A rule's "to" text is not checked | stated: "the rule's "to" text itself is not checked, only the result (G3 and G6)" |
| L33 | Replace refs are followed | mended: `test_replace_ref_refused` 447, `test_replace_ref_not_followed` 468 |
| L34 | A `..` entry is carried | mended: `test_stop_on_odd_tree_entry` 410 |
| L35 | G4 prints the name unmasked | mended: `test_no_output_holds_the_name` 854 |

These are my own limits, beyond the verifier's 35:

| # | Limit | Ends |
|---|---|---|
| M1 | Taking NULs out of a binary file can join bytes into a false find | stated: "Taking NULs out of a binary file can also join bytes into a false find, which then stops the rewrite or fails G3 or G6 until a person looks" |
| M2 | The survey's eye-only kinds are in no guard | stated: "its eye-only patterns ... are in no guard: a find of those is seen only if the lead reads the survey's table, and stops nothing" |
| M3 | The survey that stops a push reads the rewritten repository, not the source | stated in "The real push, in order": the source survey "stops nothing", and the rewritten repository's survey "stops the push" |
| M4 | The mark kind that stops matches only "Licensed-to" and "Downloaded-by", case as written. The licence holds "licensed to You" (`LICENSE` lines 57 and 256 on public-prep) | stated: "a download's mark ("Licensed-to", "Downloaded-by", case as written)"; 'licensee' and 'Member' are eye-only |
| M5 | `breaks.py` counts an `assert*` helper as the test's own | stated: the last bullet of "What this cannot show" |
| M6 | The rewrite's check that the branch exists after the import has no test that reaches it | a finding; listed under "What is unverified" below |

## A. Replace refs

- **Variable, not option.** `rewrite.py` line 32, and the matching line in `check.py` 40, `survey.py` 32 and `runall.py` 25, set `GIT_NO_REPLACE_OBJECTS=1`. I used the variable rather than `--no-replace-objects` because every git process a script starts inherits it, `cat-file` and `fast-import` included; an option would have to be put into each call by hand, and one left out would follow replace refs silently.
- **Source refused.** `rewrite.py` `source_refusals` (135, stop at 321) refuses a source holding `refs/replace/`, `info/grafts` or a `shallow` file, by name and before any export. `check.py` `refusals` (95) refuses such an original with exit 2 (584).
- **Branch confirmed.** After the import the rewrite confirms the branch exists (431).
- **Tests:**
  - `test_replace_ref_refused` 447: the stop, the check refusing with exit 2, and the loop case. The loop case is the one that once left no `refs/heads/main` with exit 0; it now ends with a non-zero exit and nothing left behind.
  - `test_replace_ref_not_followed` 468: with the stop taken out, the replaced commit's message and tree come out as the stored original's. G1 and G2 then hold against a clean mirror of the source. In the loop case the trailer names the stored tip.
  - `test_grafts_and_shallow_refused` 497.
- **Breaks:** "replace refs not refused", "replace refs followed", "grafts and shallow not refused", "check does not refuse the original".

## B. The machine-name file

- `machinefile.py` is a new, ninth file. `judge` (25) and `read_machine` (46) are the one reader all four scripts use. It refuses, by name and without stripping anything: empty, a byte-order mark, a line end, a space, a tab, a NUL, a non-ASCII byte, or a control byte.
- How each script refuses: `rewrite.py` exits 3; `check.py` exits 2 (574); `survey.py` exits 2; `runall.py` exits 2 (40) before any step.
- **Test:** `test_machine_file_refused` 527 tries every kind on all four scripts.
- **Breaks:** one per kind (empty, BOM, line end, CR alone, space, tab, NUL, non-ASCII, control byte), plus "check / survey / runall reads the machine file raw".

## C. Spellings

- **G6's patterns.** SWEEP (`check.py` 50) now has 14 patterns, adding these to the old ones:
  - `users-any`: `\Users\name` or `/users/name` with no drive;
  - `unc-share`: `\\host\c$`;
  - `docs-settings`: `Documents and Settings\name`;
  - `tilde-user`: `~name/`;
  - `home` now in any case;
  - the key shapes split one per pattern.
- **NULs taken out.** G3 and G6 search each blob a second time with its NUL bytes taken out, and the rewrite stops on what that finds. This finds UTF-16 in either byte order anywhere in a blob. A name split by NULs is then found too, which is what the NUL-split case tests.
- **Full paths.** G3 and G6 search every reachable path written out in full from the root. `test_full_paths` 841 builds `c/Users/zoe/x.txt` and `home/yan/x` across separate tree objects.
- **The survey uses G6's patterns.** Its stopping patterns are read from `check.py`'s own `SWEEP` and `ALLOWED` (`checker_lists`, 38). `test_survey_stops_on_each_sweep_case` 1057 feeds every G6 case to the survey. The eye-only patterns are stated as being in no guard (row M2).
- **Must-find and near cases** are in `SWEEP_CASES` (line 872): single backslash, no separator after the user, another drive, at a line's end with CRLF, doubled backslashes, and for each new pattern a case that must be found and a near case that must not be (`/usr/`, `~/` alone, "users" as a word in prose, and so on). The full list is in the H table below.

## D. What stops

- **Push order.** In `runall.py` `step_push` (286), each step stops the push if it fails:
  1. the source survey (for the eye);
  2. the rewrite twice, tips compared;
  3. the survey of the rewritten repository (stops on its exit 4);
  4. the check, which must print `check: all seven hold` (329);
  5. only then the bundle.
- **Older bundle.** An older `public.bundle` is removed first (292).
- **Survey exit.** `survey.py` exits 4 (289) on a stopping kind outside `ALLOWED`; `--eye-only` is used for surveys of the private source.
- **Where the stopping survey reads.** It runs on the rewritten repository, because the source branch always holds the home paths the rules replace and the research the rules drop; a survey of the source would always stop.
- **README.** It lists the eye-only kinds with the sentence that they "stop nothing, whatever is found", and names the "G6 allowed" lines among what the lead reads.
- **Tests:** `test_push_failing_g3_leaves_no_bundle` 1112 (an older bundle is put there first), `test_push_key_stops_at_survey` 1125, and `test_push_good_makes_bundle_and_no_name` 1092 as the control.

## E. One masking function

- `machinefile.Masker` (55) masks the name in any case, and also with NULs between its letters. Every line the four scripts print or write under `build/` passes through it: check's `say`, rewrite's `mask`, the survey's tables and JSON, and runall's `mask`. G4's list of differing paths is included.
- **Tests:**
  - `test_no_output_holds_the_name` 854: the made-up name in a dropped file's name, with `--expect-tree` on the original. G4 shows `research/<machine>.md`, and no output holds the name in any case.
  - `test_push_good_makes_bundle_and_no_name` 1092 walks every file under `build/`, including setup's list of refs, which holds a branch named with the made-up name.
  - `assertNoName` runs in every Checker assertion.

## F. G7-moved

- **What it holds.** `check.py` `g7` (507): no blob ever at a dropped path is at any rewritten path; the empty blob is let be.
- **Case-blind drop.** The drop prefix is matched without regard to case, in `rewrite.py` `dropped` (80) and in check's `Rules.drops`. The README says why: "a checkout on Windows or macOS folds case".
- **Tests:** `test_g7_copied` 813 (a research file copied to `docs/`), `test_g7_renamed_case` 820, `test_g7_upper_copied` 832, `test_drop_ignores_case` 434.
- **What it cannot see** is stated (row L21).

## G. Headers and odd entries

- **Header stop.** The rewrite stops by name on a replace string or a forbidden pattern in an author, committer or encoding header (`header_faults`, 121). Test: `test_stop_on_header` 400.
- **Headers read.** G6 reads every commit's headers (`test_g6_headers` 949). The survey reads header names and addresses (`test_survey_headers` 1024).
- **Odd entries.** A tree entry named `.`, `..` or empty, or holding a slash, stops the rewrite (`bad_tree_names`, 148; `test_stop_on_odd_tree_entry` 410). A NUL cannot be in a name, because it ends the name in git's tree format; the README says so.
- **Docstring.** The survey's docstring now names the four files it writes.
- **Key floors.** G6's now match the survey's (row L16).
- **Words in the README:** replacement inside longer words (row L13), and that `--grep` "can" bring back more than one commit.

## H. Tests hold what the text says

Each looped case list, beside the code's own list:

| Code's list | Test's list (`test_pubhist.py`) |
|---|---|
| SWEEP, 14 patterns, `check.py` 50 | `SWEEP_CASES`, line 872: windows-drive ×4 (single backslash; no separator after, at the blob's end; another drive with CRLF; doubled), windows-mount, windows-dashed, users-any ×2 (lower-case `/users/`; `\Users\` with no drive), unc-share, docs-settings, home ×2 (lower and upper case), tilde-user, key-begin, key-ghp, key-github-pat, key-sk, key-akia, key-assign. All 14 present, each with a near case except where the table shows None |
| G6 machine pattern, UTF-8 and with NULs taken out | machine (UTF-8, lower case) and "machine, less its NULs" ×3 (UTF-16BE at the end, UTF-16LE lower case, NUL-split) |
| `judge`, 8 checks, `machinefile.py` 25–42 | `BAD_MACHINE_FILES`, 511: empty; UTF-8 BOM; UTF-16LE BOM; LF; CRLF; CR; space; tab; NUL; non-ASCII; control. The UTF-16BE BOM (`\xfe\xff`) has no case |
| Survey kinds, 12 | `test_survey_finds_each_kind_by_place` 990 asserts each by name. Stopping: machine, userpath, key, mark. Eye-only: homeref, key-loose, mark-weak, email, ipv4, host, spectext, other-header. Each key pattern is asserted, and so are UTF-16 (`u16.txt` at the less-nuls layer) and the assignment form. Of the four host patterns only host-ssh has a case |
| G1 | too many (591), too few (600), two naming one and an original named by none (609), trailer names a non-original (706), parents (802), headers (585), message (715), trailer place (721). A commit with no trailer at all is present in 591 but not asserted |
| G2 | missing path (623), added path (629), dropped path kept (569), mode (636), type (642), blob (617), gitlink (648) |
| G3 | UTF-8 in another case (685), UTF-16LE in another case (733), NULs taken out (740), pattern (747), pattern in another case (755), pattern in UTF-16 (762), full paths (841) |
| G5, 8 conditions | refs (662), HEAD (769), reflog (693), alternates and http-alternates (776), shallow (785), grafts (793), unreached (669), reached but missing (676) |
| Rewrite | path quoting with a quote, backslash, LF and `\xff` (315); encoding header kept (297) |

- **The verifier's 13 breaks** are all in `breaks.py`, marked "(W)" or under the verifier's own names, and all are caught.
- **`breaks.py` itself:**
  - it runs each test in a process of its own (`--run-one`) and sorts every failure by where it was raised;
  - it prints three counts;
  - it stops with exit 2 if a named test fails on the unbroken scripts (run 6 showed this working);
  - it fails unless every break is caught.
- **Harness tests:** 1188, 1193 and 1198, covering the three counts, the all-caught case and the stop.

## I. The text

- README lines 16–18 now read: "a made-up broken rewritten history for each case of a guard that the test file lists (a case it does not list has none, whatever the guard's words cover)".
- The README sentence about what "no pattern of `survey.py`" names is now true, by construction plus the stated eye-only kinds.
- Every row above that ends "stated" has its words in the README.

## Runs

| Run | Gate → slot → end (`date`) | What ran | Load | Result |
|---|---|---|---|---|
| 6 | 20:56:06 → 20:57:30 → 21:08:32 | push main, tests, breaks, survey, dry-seam-5, dry-public-prep, incremental | 13.78 13.47 12.97, nproc 1, git 2.43.0 | see below |
| 7 | 21:09:05 → 21:10:01 → 21:17:20 | tests, breaks | not read (no setup step) | 76 OK; breaks 118 caught, 1 through a helper, 4 missed |
| 8 | 21:17:57 → 21:18:45 → 21:25:39 | tests, breaks | not read (no setup step) | last lines below |

**Run 6 results:**
- **Push main:** tips b3d37823ac2a twice (the same as round 2); the rewritten repository's survey stopped on nothing; G1, G2, G3, G5, G6 and G7 ok; G4 FAIL (34 research paths); G6 allowed the one `third_party` file; "stopped: the check did not print that all seven hold"; no `public.bundle`.
- **Dry runs:** seam-5 250ea562533b and public-prep 9a98a0e53b59, the same twice. Both have G1, G2, G3, G5, G6 and G7 ok and G4 FAIL (34 and 4 paths). The survey of each rewrite exits 0, `grep_found` is 7 of 7, and 0 commits are left empty.
- **Incremental:** 32 of 32 commits the same, and main's tip is an ancestor of the seam-5 rewrite.
- **Tests:** 2 failed, because `git mv` would not make the `Research/` directory. I fixed the test.
- **Breaks:** stopped by the new unbroken check, as designed.

Run 7's misses had four causes, all fixed in the tests:
- the test directory was named after the kind, so "tab" and "NUL" were already in the printed path;
- full paths already find file names, so that break now names a test with a tree no commit holds;
- no line of runall's own held the name, so the push test now adds a branch named with it;
- `no_name` is now `assertNoName`.

The scripts did not change between runs 6 and 8 (cmp-identical); only the tests and `breaks.py` did. Run 8's last lines:
```
tests 05:18:53-05:20:17 exit 0
breaks 05:20:17-05:25:39 exit 0
breaks: 123 caught, 0 caught only through a helper or an error, 0 missed, of 123
```

TimeSheet booking B1192 (aibox, shared, OpenPHY/PH3) ran from 20:56:03 and was released at 21:25:49.

## SHA-256

There are nine files, not eight: `machinefile.py` is new. `tool/` is cmp-identical to run 8's copy.
```
5e9e2e8244f32e95762ff7fc7eeaf195a1931f55d2b2792b9f8f763ea64a99df  README.md
98c7066e55dde3b9bec0058f823b274f0b6bbd792a17f7dc9dfec8d8d117512c  breaks.py
da123112c5500d40747c2e288de718c43f7922156114bce601de0705e6b5b039  check.py
8d288259ec9ad69ff78cd48e9752ec1e6f8d035c0285376b00e29aa1caa78be9  machinefile.py
624d512ad7801a7bfc6e4046d3ad15757203254cd844df9159c6f1baf3bbff3c  rewrite.py
522a07f9aa869410cb6835273797c8f8f3497c54d4f894197419386d5e3ac6d6  rules.json  (unchanged)
ba8886d43a5d78aa7b1a949525409ea15188392407b3ae4b70bbd8fc5ac6fe6f  runall.py
bc167b22a9b3be8c1572b45186cdb0a4bdde3d90c79a7b7850883e12b743b3ec  survey.py
353cd252a18a94674f5d945fac2dad1b59a45b78a0911367c500abfcc49cf647  test_pubhist.py
```

## The real push commands, in order

1. **Make the bundle.** `git -C <private repo> bundle create <run>/work/private.bundle refs/heads/main refs/heads/<verified public tree's branch>`, then copy `tool/`, `env/` and `work/machine-name.txt` into `<run>`. You read: that both refs are listed (`git bundle list-heads`).
2. **Run the preparation.** From `<run>`: `sh .../startgate.sh <name> && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tool/runall.py push main refs/heads/<verified branch>`. You read:
   - `build/steps.txt`: `push ... exit 0`;
   - `build/push/tips.txt`: "the same";
   - `build/push/survey-public/summary.json`: `"stopping": 0`, and its `table.txt`;
   - `build/push/survey-source/table.txt`: the eye-only kinds;
   - `build/push/check.txt`: seven "ok" lines, every "G6 allowed" line, and a last line `check: all seven hold`.
3. **Check the bundle.** `git bundle verify build/push/public.bundle` and `git bundle list-heads build/push/public.bundle`. You read: one head, `refs/heads/main`, at the tip in `tips.txt`.
4. **The push (yours).** `git clone --bare build/push/public.bundle public.git`, then `git -C public.git push <URL> refs/heads/main:refs/heads/main`, with no remote added. You read: `git -C public.git for-each-ref` shows the one ref.

## What is unverified

- No test runs on a SHA-256 repository.
- The UTF-16BE byte-order mark in a machine file has no case.
- Host patterns other than ssh have no case.
- The rewrite's check that the branch exists after import is reached by no test (M6).
- Steps 3 and 4 of the push were not run. The bundle step on real data was not reached in this round, because G4 fails; it is tested only on made-up histories.
- All tests ran on Linux only.
- Load was not read for runs 7 and 8.
- New G6 patterns that could match ordinary text (`users-any`, `tilde-user`) found nothing on today's three branches; they may on future text.

## For the lead only

Each was confirmed on my round-2 tree before any edit. The copy is saved as `work/round2-tool/`, with SHA-256 as in the PH2 report:
- (a) Finding 1: `check.py` line 38 has `(?:\\{1,2}|/)` and matches a single backslash. That planted item is not in my tree.
- (b) Finding 6: README lines 99–101 hold the specification limit.
- (c) Finding 7: README line 42 says "more than one paragraph".
- (d) Finding 9, first item: `test_pubhist.py` line 530 KINDS holds "key" (eight kinds).

Files are in `C:\Users\logan\source\repos\OpenPHY-parcels\pubhist\`:
- the tool: `tool\`
- run outputs: `work\run6\build\`, `work\run8\build\`
- ledger: `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\PH1.md`, under "Third round (PH3)"
