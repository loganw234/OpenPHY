Saved by the lead from PH1's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. PH1 is the
writer of the means by which the private history becomes the public one (a survey, a rewrite tool, a checker,
their tests, a dry run). Nothing was pushed in its round. Its claims are claims until a verifier has read them.
# PH1 report: the public history, first round

Everything the brief asks for is built and has run on aibox. Nothing was pushed, no repository or remote was made, and `gh` was not used. The tests pass (24 of 24), and so do 26 of 26 breaks.

The dry run passes G1, G2, G3 and G5 on both seam-5 and public-prep. **G4 fails on both, as expected:**
- **seam-5:** its tip still holds the 34 `research/` files that are dropped.
- **public-prep:** its tip tree still holds the four refusal fixtures with the computer's name. The verified public tree must have them changed before the real push.

Files are in `C:\Users\logan\source\repos\OpenPHY-parcels\pubhist\` (`tool\`, `work\`). The ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\PH1.md`.

## Limits, and where each ended
Each limit below is a sentence in `tool\README.md` under "What this cannot show" (first words quoted), unless it says "mended".
1. The tools find only what a rule or a pattern names: "They find only what a rule or a pattern names".
2. A missing or too-narrow rule is missing from both the rewrite and the checker, so G2 and G3 then hold: "The checker checks the rewrite against the rules, not the rules against the world".
3. Strings split across lines, encoded or compressed are not found. "A string is found in the spellings searched for". Mended in part: the checker also searches UTF-16LE, and the survey looks inside gzip data and PDF Flate streams.
4. Case is folded for ASCII letters only: "Case is folded for ASCII letters only".
5. The tool never edits a binary file or renames a file; it stops instead: "A replacement is made only in a blob that decodes as UTF-8".
6. A message's trailing newlines are not kept or checked: "The message check compares a message with its trailing line ends stripped".
7. Signatures, tags and notes are not carried: "Signed commits and tags are not carried".
8. A fault in git's own reading, shared by both tools, is not seen: "Both scripts use the git they find".
9. Only the tip tree is compared with a named tree: "G4 compares the tip's tree alone".
10. The registry report reimplements gates/run's hashes: "The registry report of the dry run works out gates/run's gate_hash". Checked against real data: 493 of 533 gate items agree in the original commits.
11. Same hashes are shown only with one git version: "Same hashes from the same input are shown for two runs with one git version".
12. A later rewrite is a fast-forward only when commits are added on top and the rules are unchanged: "A later rewrite is a fast-forward of an earlier one only when".
13. Only the three named branches are surveyed: "The survey and the rewrite cover the branches named".
14. Specification text is found only by a few marker words: "A text quoted at length from a specification".
15. Unreachable objects, alternates, reflogs and grafts: mended. G3 searches every object in the repository, reachable or not; G5 refuses alternates, shallow, grafts, reflogs and extra refs.
16. A subject line that looks like a trailer (for example "README: x") would have had the trailer joined to it: mended in both scripts, with a test and two breaks.

## A. Survey (`tool\survey.py`)
It covered 177 commits (the union of the three branches), 1226 blobs, 427 paths ever committed and every message. The output is in `work\run2\build\survey\` (`table.txt`, `paths.txt`, `summary.json`).

"First" and "last" below are positions in a topological order of all three branches together, so "last" is not always the newest commit on one branch. "Commits" is the number of commits holding the find. None of these paths lies under a registered gate's directory at the commits that hold it.

| Kind | Path | First…last | Commits | Path in tip of | Find in tip of | Guarded |
|---|---|---|---|---|---|---|
| computer's name | tests/fixtures/refusals/removal-run-sb-budget.txt | 8d07a39…6529d93 | 76 | public-prep | public-prep | no |
| computer's name | …/removal-run-sb-pad.txt | 8d07a39…6529d93 | 76 | public-prep | public-prep | no |
| computer's name | …/removal-run-sb2-budget.txt | 04bde14…6529d93 | 75 | public-prep | public-prep | no |
| computer's name | …/removal-run-sb2-pad.txt | 04bde14…6529d93 | 75 | public-prep | public-prep | no |
| `C:\Users\logan\` (Python tracebacks) | calib/gate/controls/breaks/{one_sided, passed_file_not_held, reader_takes_dot_cards, skipped_doubled_control, skipped_resistance, widened_plate_line, widened_proposed_line}.txt | 57ff992…af4e12a | 3 | all but widened_proposed_line: all three tips | none | no (those 3 commits have no calib/gate entry) |
| `C:\Users\logan\` | research/plan-review/{PV1-pass3, PV1-recheck, PV4-diff-check, PV4-recheck, PV5-last-lines}.md, research/survey-1/V7-verification.md, research/survey-2/T6-pdk-speed-from-files.md | 2ebf2e1…c3bd7db | 172 | seam-5, main | seam-5, main | no (dropped) |
| `/home/<other person>` | research/plan-review/PV3-method-and-feasibility.md | 2ebf2e1…c3bd7db | 172 | seam-5, main | seam-5, main | no (dropped) |
| `/home/<other person>`, `~/` | third_party/ttgf0p2-vga-ring-osc/sim/spice/{full_spice_sim.cir, Makefile, magicrc} | eba9538…c3bd7db | 175 | all | all | **fetched file** |
| `~/` (noise) | docs/licence/cern_ohl_w_v2_howto.pdf | 169860a…cf238d8 | 7 | public-prep | public-prep | no |
| e-mail | 3 outside addresses in research/survey-1/S8-neighbours-serdes.md and research/survey-2/T1-intel16-and-finfet.md; noreply@anthropic.com in research/survey-1/V7-verification.md | 2ebf2e1…c3bd7db | 172 | seam-5, main | seam-5, main | no (dropped) |
| e-mail | noreply@anthropic.com in messages (Co-Authored-By) | — | 169 | — | — | — |
| mark words (place only) | LICENSE; docs/licence/CHANGES.txt (CERN licence vocabulary); research/survey-2/T4-licences.md and V4-verification.md (dropped) | | 7 / 6 / 172 | | | no |
| "for internal use only" | PLAN.md (22, describing PIPE tables in research/); research/FINDINGS.md line 77 (the PIPE licence line, quoted as a finding); several research reports (dropped) | | | all | all | no |
| "PCI-SIG", "USB-IF" | research/FINDINGS.md and research reports | | | | | no |
| "confidential" | spec/budget.py, spec/targets.json, tests/test_budget.py (saying a source is marked confidential and is not used) | 04bde14…5120e10 | 17 | all | — | no |
| IPv4 shape | PLAN.md, spec/budget.py, spec/targets.json, research/*, one message | | | | | no |
| host | `aibox` in calib/gate/controls/made.txt (gate X), tools/profile/gate/README.md (gate A), tests/breaks_gate_m.py, tests/fixtures/refusals/mutate.py; everything else was English words after "ssh" | | | | | aibox stays |
| key or token | none | | | | | — |
| other headers | none | | | | | — |

What the IPv4 and key rows actually are:
- **IPv4:** every hit is a section number such as 8.3.5.7. There are no addresses.
- **Keys and tokens:** all 95 hits are test names, or URLs next to the word "key". No `BEGIN … KEY`, `ghp_`, `sk-` or `AKIA` shape was found.

Paths ever committed beside the tips: 427 paths ever, 14 of them in no tip. The list is `work\run2\build\survey\paths.txt`.

What public-prep's own commits took out of PLAN.md, README.md and the tests (against 28b1e51, the `research/` removals aside), hunk by hunk:
- **PLAN.md:** every removed line is an old line rewrapped to carry a new "lead's note".
- **README.md:** the old one-line description, the "State" paragraph, the table rows for PLAN.md, research/, model/gate/ and docs/, and "Not yet chosen (PLAN O1)…" were replaced by the stranger's README.
- **tests/:** nothing removed.

None of these needs a rule: the removed text holds no forbidden kind. It is out-of-date description that the owner's "keep history" keeps.

Tested by: the survey run itself (run 1 and run 2, exit 0). No unit test covers `survey.py`.

## B. Rules (`tool\rules.json`, data read by both tools with their own code)
- **Drop:** everything under `research/`, except `research/FINDINGS.md`, `research/plan_numbers.py` and `research/plan_numbers.txt`.
- **Replace** (any case):
  - the computer's name, read from `work\machine-name.txt` → `<machine>`
  - `C:\Users\logan\` → `<home>\`
  - `C:/Users/logan/` → `<home>/`
  - `/c/Users/logan/` → `<home>/`
  - `C--Users-logan-` → `<home>-`
- **Forbid patterns** (G3):
  - `(?i)\b[a-z]:[\\/]{1,2}users[\\/]{1,2}`
  - `(?i)/c/users/`
  - `(?i)\bc--users-`
  - `(?i)/home/logan\b`

Tested by: `test_replacements_and_drops` (line 198) and `test_check_dropped_file_kept` (line 280); breaks "drop rule ignored" and "keep list ignored".

**Questions for the lead to rule on:**
1. **The four refusal fixtures.** Rewrite the computer's name in them (that is what the rules do now), and also change them in the verified public tree so G4 holds at the push? They are not under any gate, and their registry is unaffected.
2. **The other person's `/home/<name>` in third_party/ttgf0p2-vga-ring-osc files.** These are fetched files kept byte for byte, and their hashes are in third_party/MANIFEST.json. My proposal is to leave them: it is upstream's public content, and a replacement would break both the manifest and the registry.
3. **research/FINDINGS.md line 77**, which quotes PIPE's licence words ("for internal use only"), and PLAN.md's mentions of that phrase. Both are kept by your earlier ruling. Confirm.
4. **The three outside e-mail addresses** are only in dropped research files. Nothing to do; noted.
5. **The `<home>` and `<machine>` placeholder words.**

## C. Rewrite (`tool\rewrite.py`)
How it works:
- `git fast-export --no-data --show-original-ids` of one branch.
- A parsed stream, with blobs emitted only when a kept path refers to them.
- `fast-import` into a new bare repository holding one ref.
- The trailer goes at `with_trailer`, line 146.
- It stops at lines 251, 278 and 297 for a replace string in a non-UTF-8 blob, in a file's name, or in a non-UTF-8 message.

Tested by:
- `test_one_commit_for_each_and_empty_kept` (173): one commit for each, and a commit left empty is kept.
- `test_trailer_and_grep` (183): the trailer and `git log --grep`.
- `test_names_dates_kept` (211).
- `test_same_input_same_hashes` (216).
- `test_later_commits_fast_forward` (223).
- `test_nothing_else_in_repository` (232).
- `test_stop_on_string_in_binary` (240), `test_stop_on_string_in_name` (251), `test_binary_in_dropped_path_does_not_stop` (262).

## D. Checker (`tool\check.py`, no shared code)
The guards are G1 to G5 at lines 181, 240, 286, 308 and 326. It prints one line per guard and exits 0 only if all five hold.

Tested by the made-up broken histories:
- **G1:** `test_check_changed_date` (296), `test_check_trailer_missing` (346), `test_check_message_changed` (355), `test_check_subject_trailer` (363), `test_check_parent_dropped` (375).
- **G2:** `test_check_dropped_file_kept` (280), `test_check_blob_changed` (304).
- **G3:** `test_check_string_left` (287), `test_check_unreachable_string` (326).
- **G4:** `test_check_tip_tree` (341).
- **G5:** `test_check_extra_ref` (312), `test_check_unreachable_object` (319), `test_check_reflog` (333).
- **All pass on a good rewrite:** `test_rewrite_passes_check` (166), against a tip tree written out by hand.

## E. Tests and breaks
Run 3: 24 tests OK. `breaks.py` first confirms that each named test passes on the unbroken scripts (19 of 19), then 26 of 26 breaks are caught, each by its own `AssertionError`.

Run 2 found that my "subject taken as a trailer block" break was missed twice: the test's subject had a dot in it, so the case was never tried. The subject was fixed and run 3 catches both.

Each list of cases beside the code's own rule:

| Code's rule | Test cases | Break |
|---|---|---|
| drop: `under`, `exact`, `keep` (`dropped`) | research/r.md dropped, secret.cfg dropped (exact), research/FINDINGS.md kept | drop rule ignored; keep list ignored |
| replace: from_file with ignore_case; literal | a lower-case spelling in notes.txt; a literal path in notes.txt; a message | case-sensitive; message not rewritten |
| stops: non-UTF-8 blob, name, non-UTF-8 message | blob.bin; logs/<machine>.log; not in a dropped path. **The non-UTF-8 message stop is untested.** | no stop on binary; no stop on a name |
| trailer: block / new paragraph / subject only | the Co-Authored-By block; a body paragraph; "Notes: change a" | no trailer; always a new paragraph; subject taken as a block |
| G1: count, trailer, parents, headers, message, trailer place | trailer hash changed; a merge parent removed; a date changed; a message changed; the subject made a block | one break each (5) |
| G2: paths less drops, modes, blobs | dropped file kept; blob changed. **The mode change is untested.** | drops nothing; trusts blobs |
| G3: replace strings in UTF-8 and UTF-16LE, patterns, all objects | string left (G1, G2 and G3 all fail); unreachable blob with the string. **UTF-16LE and pattern-only hits are untested.** | skips blobs; case-sensitive |
| G4 | the original's tree named | always holds |
| G5: refs, HEAD, reflogs, alternates, shallow, grafts, unreached objects | extra ref; unreachable blob; reflog. **HEAD, alternates, shallow and grafts are untested.** | refs; unreached; reflogs |

## F. Dry run (run 2; rewrite.py, check.py and rules.json are byte-identical to the current files)

| | seam-5 | public-prep |
|---|---|---|
| Commits | 170 → 170 | 146 → 146 |
| Same hashes over two runs | yes | yes |
| Rewritten tip | 250ea562533b | 9a98a0e53b59 |
| Commits changed | 72 | 65 |
| Changed paths | the 4 fixtures (68–69 commits each); the 7 calib breaks files in 57ff992, 745fa65, af4e12a | same, plus public-prep's own commits |
| Commits left empty | 0 | 0 (e8ea834 also edits FINDINGS.md) |
| Paths dropped | the 34 research files | the 34 research files |
| Rewrite / check time (load about 13 on 12 CPUs, container nproc 1) | 6.5 s / 22.4 s | 5.4 s / 18.8 s |

Checker lines:
- **seam-5:** G1 ok, G2 ok, G3 ok, **G4 FAIL** (tip tree f8a3077d64aa is not f76efe28992c; 34 research paths differ), G5 ok.
- **public-prep:** G1 ok, G2 ok, G3 ok, **G4 FAIL** (e550360ad2a1 is not ac1d3b8a4c4e; the 4 fixtures differ), G5 ok.

In run 1, with the draft rules that had no user-folder rule, G3 failed on 7 blobs. That is the checker catching a missing rule.

**Registry:** no commit's registry goes from agreeing to disagreeing.

| Item | Items checked | Agreeing before | Agreeing after |
|---|---|---|---|
| Gate hashes | 533 | 493 | 493 |
| Pass-line hashes | 525 | 517 | 517 |
| Fetched-file hashes | 2772 | 2772 | 2772 |
| Manifest hashes | 154 | 154 | 154 |

The 48 items that disagree did so in the original already (gate and pass-line hashes on parcel branches).

**Incremental:** main's 32 rewritten commits are identical inside seam-5's rewrite, and main's rewritten tip is an ancestor of it, so a later push would be a fast-forward. `git log --grep=<first 7 digits>` found 7 of 7 sampled commits.

## G. Words for the public README
"This repository carries the project's working history, commit for commit, with its original authors, dates and messages. The private research reports and a few machine-local strings (the name of the owner's computer and paths into his user folder) have been taken out of every commit. Each commit's last message line, `Original-commit: <hash>`, gives the hash it had in the private history, so a hash cited in the text is found with `git log --grep=<hash>`."

## Runs (aibox, pinned image: git 2.43.0, Python 3.12.3)
- **Run 1:** start gate 18:49:26, slot 18:50:00, end 18:54:27. Load 13.56 13.13 12.76. The tests failed on a date format of mine; the dry run showed G3 failing under the draft rules. Last lines: `dry-public-prep 02:53:03-02:54:25 exit 1` / `incremental 02:54:25-02:54:27 exit 0` / `exit 0`.
- **Run 2:** start gate 18:57:32, slot 18:58:45, end 19:03:34. Load 12.75 13.19 13.05. Last lines: `dry-seam-5 03:00:40-03:02:21 exit 1` / `dry-public-prep 03:02:21-03:03:33 exit 1` / `incremental 03:03:33-03:03:34 exit 0` / `exit 0`. The dry runs exit 1 because of G4.
- **Run 3:** start gate 19:04:09, slot 19:06:15, end 19:07:00. Last lines: `tests 03:06:19-03:06:32 exit 0` / `breaks 03:06:32-03:07:00 exit 0` / `exit 0`.

The step times inside the runs are the container's UTC clock. The bundle is 3,237,817 bytes; the run directories were 3.34 MB, 3.34 MB and 0.1 MB. TimeSheet booking B1165 was held from 18:49 and released at 19:07:20.

`env/run` needs only `env/run` and `env/kits.json` for a `--` command, and only those two were copied.

## Commands at the real push (from `pubhist\`, each Python step on aibox through the start gate)
1. In the private repository: `git bundle create <pubhist>/work/private.bundle refs/heads/main`
2. `git clone -q --mirror work/private.bundle build/orig.git`
3. `python3 -I -B tool/rewrite.py --source build/orig.git --branch main --rules tool/rules.json --out build/public.git --as main --map build/public.map`
4. `python3 -I -B tool/check.py --orig build/orig.git --branch main --new build/public.git --new-branch main --rules tool/rules.json --expect-tree <repository holding the verified public tree> <its rev>` — it must print "check: all five hold".
5. The push from `build/public.git` is the lead's, and outside this round.

`runall.py` deletes the `.git` directories before returning, so for steps 3 and 4 either copy the repository back (it is under 10 MB) or push from aibox.

## Unverified
- No verifier has read any of this yet.
- `survey.py` has no unit test, and its "first" and "last" use a cross-branch order.
- The untested cases listed in section E.
- The registry reimplementation is supported only by its agreement with the original commits.
- G4 has never passed on real data, because no verified public tree exists yet.

**A slip of mine:** one desktop command put the computer's name into sed's argument list through `$(cat file)`. It was never printed (the output showed `<machine>`), and it is recorded in the ledger. I met no text addressed to an agent.
