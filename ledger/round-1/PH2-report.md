Saved by the lead from PH2's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. PH2 is the second
round of the writer of the public history's tools (survey, rewrite, checker), kept outside the repository in
OpenPHY-parcels\pubhist\tool. Its claims are claims until a verifier has read them.
# PH2 report: the public history, second round

All six items, A to F, are done. On the final run (run 5) the 38 tests pass and all 51 breaks are caught. The push rehearsal on `main` gives the same tip twice and comes back as a bundle. Nothing was pushed: no repository was made, no remote was added, `gh` was not used, and there was no network use beyond the ssh inside `env/run`.

**The checker's lines on each dry run:** G1, G2, G3, G5 and G6 hold on seam-5, public-prep and the rehearsal on `main`. G4 fails on all three, as it must for now: each was checked against the branch's own original tree. That tree either still holds `research/` or, for public-prep, holds the four refusal fixtures with the computer's name unrewritten.

**Two faults found this round:**
- **`survey.py`'s table printed a file's path unmasked.** If a file name held the computer's name, the name would have reached the table. No real path does, so no real output carried it. It is now masked (in header addresses too), and a test assertion holds it.
- **My non-UTF-8 message test never reached the stop.** When a commit declares UTF-8, git converts an invalid message to UTF-8, so the test's commit was valid and the rewrite went through (run 4). The test now commits with ISO-8859-1 declared and checks that the raw byte is stored.

Files: the tool is in `C:\Users\logan\source\repos\OpenPHY-parcels\pubhist\tool\`, run 5's outputs in `...\pubhist\work\run5\build\`, and the ledger in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\PH1.md` under "Second round (PH2)".

## The rulings applied
`rules.json`'s `about` no longer says DRAFT; it now says "The lead ruled on this list on 2026-12-10, after PH1's survey (the owner's to overrule)." The rules themselves are unchanged. The fetched file under `third_party/` is the one entry in G6's ALLOWED list (see C).

## A. The cases named as untested
Each has a test that fails by its own assertion when broken, and a break that is caught (run 5).

| Case | Test (`test_pubhist.py`, line) | Break caught |
|---|---|---|
| Stop on a message that is not UTF-8 | `test_stop_on_message_not_utf8` (264) | "no stop on a message not UTF-8" |
| G2: a mode changed | `test_check_mode_changed` (396) | "G2 ignores modes" |
| G3: the string only in UTF-16LE | `test_check_utf16_only` (404) | "G3 without UTF-16LE" |
| G3: a pattern's hit alone | `test_check_pattern_only` (411) | "G3 without the patterns" |
| G5: HEAD pointing elsewhere | `test_check_head_elsewhere` (419) | "G5 ignores HEAD" |
| G5: alternates | `test_check_alternates` (426) | "G5 ignores alternates" |
| G5: a shallow file | `test_check_shallow` (434) | "G5 ignores a shallow file" |
| G5: grafts | `test_check_grafts` (442) | "G5 ignores grafts" |

## B. A test of the survey
- **`test_survey_finds_each_kind_by_place`** (548). Each of the eight kinds is found in `finds.txt`, where the test put it. The "mark" rows show "(place only)", and the name after the mark is in no output. The computer's name appears nowhere in any output and is shown as `<machine>`: as a host after `ssh`, as a file name (`logs/<machine>.log`), and in a message.
- **`test_survey_reports_no_kind_not_put_in`** (569). On the base history only `machine`, `userpath` and `email` are reported, and there is no header row for the owner's address.

Breaks caught: "survey: ipv4 search out", "survey: mark text shown", "survey: machine not masked" (missed in run 4, caught after the test fix), and "survey: owner's address not set apart".

## C. G6-sweep: patterns that do not come from the rules
G6's patterns are written in `check.py` itself (SWEEP, line 37), not read from `rules.json`. `g6()` is at line 382. It covers:
- a Windows user folder under any drive and any user, with single or doubled backslashes or forward slashes;
- the `/c/`, `/mnt/c/` and dashed `C--Users-` forms;
- `/home/<name>` and `/Users/<name>`;
- the key shapes;
- the computer's name, read inside Python from `--machine-file`, in any case, in UTF-8 and in UTF-16LE.

It searches every blob, every file name in every tree and every message, reachable or not. Every distinct hit is listed with its path. ALLOWED (line 50) is data: one entry, the fetched `full_spice_sim.cir`, with its reason. Hits that ALLOWED lets through are printed as "G6 allowed" lines.

**One narrowing to note:** the survey's "keyword beside a long run" shape is used in G6 only in assignment form (`token = …`). The survey's wider form matched 95 test names on real data.

Tests:
- `test_g6_finds_what_no_rule_names` (488): twelve forms, none named by the test rules, each asserted.
- `test_g6_allowed_path` (501) and `test_g6_allowed_only_there` (510).
- `test_g6_unreachable` (520).
- G6 is also among the guards that `test_rewrite_passes_check` (168) requires to hold.

Breaks caught (13): each SWEEP form taken out (7), UTF-16LE taken out, file names not searched, messages not searched, every path allowed, no path allowed, reachable blobs only.

**What G6 found on the two dry runs:** nothing it did not allow. Its one hit was let through by the list: `third_party/ttgf0p2-vga-ring-osc/sim/spice/full_spice_sim.cir: /home/anton (home)`. The same holds on the `main` rehearsal.

## D. The survey on the branch that will be pushed
`runall.py push BRANCH REF` does the whole preparation in one start:
1. a survey of BRANCH alone;
2. the rewrite twice, with the two tips compared;
3. the check with all six lines against REF's tree;
4. the rewritten repository left as `build/push/public.bundle`, beside `check.txt`, `tips.txt` and `survey/`.

This order is written into `tool\README.md` ("The real push, in order").

Rehearsal (run 5, `push main refs/heads/main`):
- **Survey of `main`:** 32 commits, 340 blobs, no find of the computer's name.
- **Rewrite:** tips `b3d37823ac2ab79e477d5e14fdfa762f18670a76` both times.
- **Bundle:** 2,142,797 bytes.

## E. A sentence for the public README (beside the three from round 1)
"An old commit of this history may not pass its own tests where a test reads a file that was changed here. The dry run found no test file that names any of the changed files: the four refusal fixtures (`tests/fixtures/refusals/removal-run-sb*-{budget,pad}.txt`, changed in 72 seam-5 commits) and seven files under `calib/gate/controls/breaks/` (in 57ff992, 745fa65 and af4e12a). The only files that name their directories are the scripts that write them. This rests on a search by name, not on running each commit's tests."

The basis is `runall.py`'s "readers" search, in Python. For the fixtures, their directory is named by `tests/fixtures/refusals/{breaks,mutate}.py` and `tests/test_refusals_harness.py`, and no file names any of the four. For the calib files, `calib/gate/tests/breaks.py` writes into `controls/breaks/`. No commit's tests were run.

## F. The tool's own README
It now has a section "The guards: what each holds and what it does not", covering G1 to G6. The limits list is brought up to date. Each round-1 limit ends as stated, with its first words:
1. "They find only what a rule or a pattern names" (now naming G6 too).
2. "The checker checks the rewrite against the rules, not the rules against the world" (now saying G6 guards against it for its kinds only).
3. "A string is found in the spellings searched for".
4. "Case is folded for ASCII letters only".
5. "A replacement is made only in a blob that decodes as UTF-8" (now including the non-UTF-8 message stop).
6. "The message check compares a message with its trailing line ends stripped".
7. "Signed commits and tags are not carried".
8. "Both scripts use the git they find".
9. "G4 compares the tip's tree alone".
10. "The registry report of the dry run works out gates/run's gate_hash".
11. "Same hashes from the same input are shown for two runs with one git version".
12. "A later rewrite is a fast-forward of an earlier one only when".
13. "The survey and the rewrite cover the branches named" (now: at the push, `main` alone).
14. "A text quoted at length from a specification".

Added this round: "The survey's "first" and "last" commit of a find are positions in one topological order" and "A commit of the rewritten history may not pass its own tests".

Mended in round 1, and still mended: unreachable objects, alternates, reflogs and grafts; the subject line taken as a trailer block. Their tests are now in place (A).

## Each code rule beside its tests' cases
| Code's rule | Test cases | Breaks |
|---|---|---|
| Drop: `under`, `exact`, `keep` | research/r.md dropped; secret.cfg dropped (exact); research/FINDINGS.md kept; a binary under a dropped path does not stop the rewrite (283) | drop rule ignored; keep list ignored |
| Replace: `from_file` with ignore_case; literal | a lower-case spelling in a blob; a literal path; a message | case-sensitive; message not rewritten |
| Stops: non-UTF-8 blob; file name; non-UTF-8 message | blob.bin (242); `logs/<machine>.log` (253); Latin-1 message (264) | the three "no stop" breaks |
| Trailer: in the trailer block / a new paragraph / subject alone | Co-Authored-By block; a body paragraph; "Notes: change a" (185) | no trailer; always a new paragraph; subject taken as a block |
| Commits, dates, hashes, fast-forward, nothing else | 175, 213, 218, 225, 234 | empty commit skipped; dates zeroed; unreferenced blobs emitted; a second ref left |
| G1: count, trailer, parents, headers, message, trailer place | 367, 451, 317, 376, 384 | one break for each of the five |
| G2: paths less drops, modes, blobs | 301, 396, 325 | drops nothing; ignores modes; trusts blobs |
| G3: replace strings in UTF-8, in UTF-16LE, patterns, all objects | 308, 404, 411, 347 | skips blobs; case-sensitive; without UTF-16LE; without the patterns |
| G4 | 362 | always holds |
| G5: refs, HEAD, reflogs, alternates (both files), shallow, grafts, unreached objects | 333, 419, 354, 426 (`objects/info/alternates` only), 434, 442, 340 | one break each; **`http-alternates` has no test** |
| G6: 7 SWEEP forms, the name in UTF-16LE, names, messages, ALLOWED both ways, unreachable | 488 (all of the forms, names and messages), 501, 510, 520 | 13 breaks, one per row element |
| Survey: 8 kinds, place-only marks, masking, owner's address set apart | 548, 569 | 4 breaks |
| All guards on a good rewrite | 168 | — |

The key-shape forms `BEGIN … KEY`, `sk-`, `AKIA` and `github_pat_` have no test case in G6 or the survey; only `ghp_` and the assignment form are tested.

## The checker's six lines on each dry run (run 5)
| | seam-5 (tip 250ea562533b) | public-prep (tip 9a98a0e53b59) | push rehearsal, `main` (tip b3d37823ac2a) |
|---|---|---|---|
| G1-commits | ok | ok | ok |
| G2-trees | ok | ok | ok |
| G3-forbidden | ok | ok | ok |
| G4-tip-tree | FAIL: 34 research paths differ | FAIL: the 4 fixtures differ | FAIL: 34 research paths differ |
| G5-reach | ok | ok | ok |
| G6-sweep | ok (one allowed hit) | ok (one allowed hit) | ok (one allowed hit) |

Same hashes over two runs on all three. The registry agreement is unchanged by the rules, as in round 1.

## Runs (aibox, pinned image, started through the start gate as PH2)
- **Run 4:** gate 19:17:15, slot 19:18:45, end 19:24:20. Load 12.60 12.93 12.68; the container has 1 processor. Last lines: `dry-public-prep 03:23:06-03:24:18 exit 1` / `incremental 03:24:18-03:24:20 exit 0` / `exit 0`. Tests: 1 failure. Breaks: 49 of 51.
- **Run 5:** gate 19:25:25, slot 19:27:30, end 19:31:59. Load 7.81 9.51 11.27. Last lines: `breaks 03:28:17-03:29:05 exit 0` / `dry-seam-5 03:29:05-03:30:29 exit 1` / `dry-public-prep 03:30:29-03:31:58 exit 1` / `exit 0`. The two dry runs exit 1 only because of G4.

Step times inside the runs are the container's UTC clock. TimeSheet booking B1174 ran 19:17 to 19:32:10 and was released. The code files are byte-identical to run 5's copies.

## Commands for the real push, in order
1. In the private repository: `git bundle create <pubhist>/work/private.bundle refs/heads/main <ref of the verified public tree>`
2. Make a run directory holding `env/run`, `env/kits.json`, `tool/`, `work/private.bundle` and `work/machine-name.txt`.
3. `export OPENPHY_NO_DOCKER=1; cd <run dir> && sh <startgate>/startgate.sh PH2 && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tool/runall.py push main <ref of the verified public tree>`
4. The lead reads `build/push/survey/table.txt` (the survey of `main` alone) before anything else.
5. Check that `build/push/tips.txt` says "the same", and that `build/push/check.txt` ends "check: all six hold".
6. The push from `build/push/public.bundle` is the lead's, and outside this round.

## SHA-256 of each file under `tool\` (19:32:18)
```
214b83c1b0d2006306e6b3ab05b6a4f1e428f1d1d7c48deb97155319c69c3d12  README.md
4fb7fe5994f177effa7ae9206999b2716f5db22041d122bffefaa55fce476181  breaks.py
4b911692efe36d0d42d8cfe10c4a3b8047f3a3ca379543a786c43251925f7f21  check.py
dfe5badd377568046c6533b0f599d5e582bbe709e86e3639f0b2089dd21803e2  rewrite.py
522a07f9aa869410cb6835273797c8f8f3497c54d4f894197419386d5e3ac6d6  rules.json
4273484fb16e9a698d502ce2043922ac08811de98df76b1e03e8ddd2e81e4c6e  runall.py
fef3d875c9e51fc5218478b203e42133ef22efe413e690dda4f21c1436957e95  survey.py
15f400d7748a2f23c63379e60dc4ee0680b1563d63a660e8b70f45f8dd89ba67  test_pubhist.py
```

## Unverified
- No verifier has read any of it yet.
- G4 has never held on real data, because no verified public tree exists yet.
- The readers search in E is by name only; no old commit's tests were run.
- `http-alternates` and four of the key shapes have no test case (see the table).
- The registry check is still my own reimplementation of the hashes.
- The fast-forward property is shown only by `main`'s commits sitting inside seam-5's rewrite.
