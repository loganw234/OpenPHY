Saved by the lead from the history tools' writer's last message of 2026-12-11 (its final notice; saved at
the time the ledger's entry for it gives), word for word. PH7 is the seventh round of the tools for the
public history (OpenPHY-parcels\pubhist\tool\: rewrite.py, check.py, survey.py, runall.py, machinefile.py,
breaks.py, rules.json, test_pubhist.py, README.md), answering verifier WPH6's findings under brief-PH7.md.
A claim, not evidence: nothing in it has been run or read against the files by the lead yet. Its last
section, "For the lead only", answers the lead's question about four places of the verifier's copy before
it and is cut from any copy a verifier is given. The report's "&lt;", "&gt;" and "&amp;" are as the message
carried them.

# PH7 report: the tools for the public history, seventh round

Written 06:55:53 on 2026-12-11 (`date`).

The tool files are in `C:\Users\logan\source\repos\OpenPHY-parcels\pubhist\tool\`: README.md, breaks.py, check.py, machinefile.py, rewrite.py, rules.json, runall.py, survey.py and test_pubhist.py. The ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\PH1.md`, under "## Seventh round (PH7)".

## Result

The final runs, 23 and 24, used copies of tool/ that `cmp` showed identical to tool/ for all nine files.
- **Tests:** 138 tests OK twice (166.6 s, then 147.4 s).
- **Breaks:** 369 caught, 0 caught only through a helper or an error, 0 missed, of 369. Round 6 had 325.
- **The bare push of `main` (run 23):**
  - token `716aab9c868a6bc2`; push exit 1 and runall exit 4;
  - tips `b3d37823ac2a…` twice, "the same";
  - survey-source stopping 46, survey-public stopping 0;
  - G1, G2, G3, G5, G6 and G7 ok; G4 FAIL alone: "tip tree f1b510605ad3 is not e46a4909e14e; 34 paths differ";
  - the record says `stopped` with "the check did not end with the line that all seven hold", and there is no bundle. This is what was expected.
- **Survey and dry runs (run 19, with the widened patterns and before the last two mends):**
  - the survey of the source (177 commits) has 50 stopping finds, as in run 17;
  - dry seam-5 tip 250ea562533b and dry public-prep tip 9a98a0e53b59, the same twice, as in run 17;
  - each fails at G4 alone, with stopping 0.
  - So the wider patterns found nothing new in today's history.

Two README edits came after run 23's copy was taken. The README line 146 clause "its hyphen in the spellings above" and the README 409–410 sentence on verify-push. Neither changes a line count, and no code reads the README.

## The window and what is left for after 09:00

- **Desktop commands after 06:25:** the lead's message reached me after 06:27. At 06:27:56 I ran two short commands that computed on the desktop: the static check `ph6_static.py` and a regex check of about a second, together with the copy for runs 23 and 24. After that I only read files, edited them, booked and released TimeSheet, started the two runs and took one `date`.
- **The window cost no start slot.** Runs 23 and 24 were already through the gate.
- **Left for after 09:00, or for a run on aibox:**
  1. Step 3 of the push (verify-push on the desktop) was not run this round. Its new parts are the survey of the clone, the second hash and `all_hold`. They are held only by the tests on aibox: `test_verify_push_g4_against_the_named_ref`, `test_verify_push_surveys_the_bundle`, `test_verify_push_clone_refs_compared` and `test_check_line_in_the_middle`. With main as it stands, verify-push could only give exit 6, because the record says stopped.
  2. I did not redo these by script on the final files: the Figures list, the L-row lines and the case-list line numbers. In each case below I say which numbers came from a script before 06:25 and which I moved by hand.

## Limits first

I wrote my list of limits from the code at 05:41:26 and stamped it 05:41:45 (both from `date`). I opened the README after that. The file is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\ph7_limits.txt`. The README lines below are those of the final README, which I have read whole.

| # | Limit (unit; two things that do the same harm and are not that unit) | Where |
|---|---|---|
| K1 | The tools find only what a rule or a pattern names. | stated, README 319: "They find only what a rule or a pattern names" |
| K2 | G3 walks objects, each as it is and less its NULs. (a) Another encoding. (b) A string split by a byte other than NUL. | (a) stated, 346: "A string in another encoding (UTF-7, …"; (b) stated, 347: "or split by any byte other than NUL" |
| K3 | G3 walks full reachable paths. (a) A tree entry's name alone. (b) A ref or tag name. | (a) stated, 251: "a forbid pattern that matches a tree entry's name alone"; (b) stated, 398: "takes one branch, no tags and no notes" |
| K4 | G6 walks blobs, headers, messages, names and paths. (a) gzip or PDF data. (b) Forms that no pattern names. | (a) stated, 324: "which G6 does not"; (b) stated, 287: "It does not hold: a form its patterns do not name" |
| K5 | SWEEP's patterns. (a) The drive form glued after a letter. (b) A key of another service. | (a) stated, 267: "`xC--Users-<name>` is not"; (b) stated, 299: "a key of another service or prefix" |
| K6 | The five forbid patterns. (a) Another user's /home or dashed home form. (b) Escaped forms. | stated, 306–307: "any other (another user's dashed home form, an escaped form) is carried by the rewrite" |
| K7 | The rewrite's forbid stop reads blobs, full paths, messages and headers, not a tree entry's name apart from its path. | stated, 252: "(the rewrite looks at full paths only; G3 reads tree objects too)" |
| K8 | The survey's layers. (a) The 65th gzip header. (b) A fourth layer. (c) zip, bzip2, xz. (d) Another PDF filter. (e) Objects no branch reaches. (f) Layers in messages and headers. | (a) 350: "the 65th and later are not read"; (b) 353: "a fourth layer is not read"; (c) 355: "zip, bzip2, xz or other compressed forms"; (d) 354: "Nothing looks inside a PDF stream of another filter"; (e) 324: "G6 also reads objects no branch reaches, which the survey does not"; (f) 354: "only in blobs, not in messages or headers" |
| K9 | A gzip member cut short; one that cannot be read. | stated, 350–351: "a member cut short is read as far as its data goes, and one whose data cannot be read at all gives nothing" |
| K10 | The name's spellings. (a) Split by another byte. (b) The hyphen as two bytes or escaped another way. (c) Look-alike letters. | stated, 25–27: "The name split by another byte (a soft hyphen, a line end), its hyphen written as two bytes…"; and not replaced by the rewrite, 27–30: "The rewrite replaces the name only as the file writes it" |
| K11 | 8.3 and hashed short names. (a) Another shape. (b) Another file system. | stated, 386: "an 8.3 name of another shape, or a file system other than NTFS and HFS+" |
| K12 | verify-push walks the record's lines. (a) Who wrote the record. (b) Whether the desktop's private.bundle is the one aibox read. | stated, 209–211: "It does not show that the record and `tips.txt` were written by the run … nor that `work/private.bundle` on the desktop is the one" |
| K13 | After verify-push's line, only the printed SHA-256 ties the bundle to what was checked. | stated, 191: "What ties the file pushed to the file checked, after this line, is the SHA-256" |
| K14 | Desktop time not measured; the Windows clone removal has no test. | stated, 409–410: "how long that takes has not been measured"; 186: "no test holds it" |
| K15 | The environment. (a) A repository's own config. (b) PATH. | (a) stated, 79: "reads each repository's OWN config"; (b) stated, 399: "Both scripts use the git they find on the caller's `PATH`" |
| K16 | A record taken back on a later step's failure, but not when runall is killed. | stated, 164–166: "If runall is killed or crashes after the push step and before that, a `made` record…" |
| K17 | Command lines. (a) `-h` as a value. (b) runall's `-h` anywhere. | (a) stated, 19: "given where an option's value is due (`--orig -h`)"; (b) stated, 20: "(`runall.py` alone takes `-h`" |
| K18 | A break whose text is not found counts as missed. | stated, 53–54: "A break whose text is not found exactly once in its file is not made" |
| K19 | G4 reads the tip's tree only. | stated, 404: "G4 compares the tip's tree alone" |
| K20 | G7 reads one branch. | stated, 311: "a file that sat under `research/` only on another branch" |
| K21 | The commit a gitlink names is not searched. | stated, 237: "A gitlink is carried as it is" |
| K22 | ALLOWED goes by path and pattern. | stated, 393: "ALLOWED is by path and pattern, not by content" |
| K23 | Case is folded for ASCII only. | stated, 360: "Case is folded for ASCII letters only" |
| K24 | Signatures, tags and notes are not carried; header continuations are refused. | stated, 397: "Signed commits and tags are not carried"; 372: "a header continuation line" |

## A. The desktop step

1. **G4 at verify-push.** `test_verify_push_g4_against_the_named_ref` hands verify-push a bundle whose every other guard holds and whose tree is not the named ref's. It requires exit 6 and G4 alone failing. Two breaks are caught by it:
   - "verify-push: G4 against the bundle's own tip (the planted line of WPH6's copy)" (`pub, tip`);
   - "… against the named ref in the bundle's clone" (`pub, expect`).
2. **F2, the survey at verify-push.** `check_bundle` now runs `survey.py` on the bundle's clone and stops with exit 6 unless the survey exits 0 (README 182–184). The test is `test_verify_push_surveys_the_bundle`; the break is "verify-push: no survey of the bundle's clone (F2)".
3. **F4, the take-back.** A step named after `push` that fails now removes `public.bundle` and rewrites the record as stopped (`take_back`). A kill after the push step is named as a limit (README 162–166). The test is `test_later_step_failing_takes_the_bundle_back`, with three breaks: the call, the removal and the record.
4. **F9, one rule.** `all_hold(code, out)` requires exit 0 and that the LAST line is the all-hold line. It is used at the push step and at verify-push (README 153–155 and 181). `test_check_line_in_the_middle` puts the line in the middle. Two breaks: the line taken anywhere, in the function and at the push step.
5. **F11, the bundle read several times.** After the check, the bundle is hashed again; a different hash gives exit 6. README 191–194 states that after the printed line only that SHA-256 ties the file, and asks the lead to run `sha256sum` just before the push. There is no separate break for skipping the second hash. That is unverified: a test would have to change the file during the check.

## B. Forms that passed unnamed

1. **`x_C--Users-zoe-src`.** It is found by G6's windows-dashed pattern and by forbid pattern 3, both through the lookbehind `(?<![a-z0-9])`. For the rewrite, `test_dashed_forms` covers four places (exit 3): a blob, a blob's start, a directory and a message. The breaks are "G6 windows-dashed: _ not let before the drive" and "rules: dashed drive form \b again (WPH6's glued form)".
2. **The survey's layers.**
   - **What `layers` now reads:**
     - three deep (`LAYER_DEPTH = 3`), with less-nuls at every depth;
     - `%PDF-` found anywhere in a blob;
     - a truncated member read as far as zlib reads it.
   - **Tested:** `test_survey_layers_each_member` has 14 cases: byte 0, byte 4, byte 1000, the second member, the 64th header (found), the 65th (not found), UTF-16 inside gzip, gzip in gzip, three deep (found), four deep (not found), the member's end cut off, a PDF not at byte 0, a PDF inside gzip, and an ASCIIHex stream (not found).
   - **Breaks:** "a layer not read less its NULs", "no layer inside a layer", "LAYER_DEPTH 3 made 2", "GZIP_MAX 64 made 2 (O12)", "GZIP_MAX 64 made 65", "a PDF at byte 0 only".
   - **Stated:** other PDF filters are named at README 354–355.
3. **The machine name with its hyphen written otherwise.**
   - My True/False script `ph7_hyphen.py` printed **True** at 05:32:56.
   - **Mended:** `machinefile.spelling` takes the hyphen as itself, `_`, `.`, a space, `%2D`, `%5F` or left out. It is used by the masker, G6 and the survey.
   - **Tests:** `test_masker_other_spellings` (11 separators) and SWEEP "machine" cases.
   - **Breaks:** "the name's other spellings out", "…hyphen left out not taken", "…percent-escape not taken", and "G6:" and "survey:" breaks that turn the other spellings off.
   - **Stated:** the rewrite does not replace these spellings; G6 and the survey stop the push instead (README 27–30).
4. **`-home--<name>`.** dashed-home now takes `[-_]+` after home. SWEEP cases cover `-home--zoe`, `-home-_-zoe` and a digit start. The break is "G6 dashed-home: one separator after home".
5. **NTFS hashed short names.**
   - `HASHED_NAME` is used in the rewrite and in check's `_same`.
   - The case lists:
     - WRITTEN_UNDER_DROP adds `RE1A2B~1/x.md`, `R1A2B~1/x.md` and `re0f9c~3/x.md`;
     - NOT_WRITTEN adds `RE1A2G~1/x.md`, `XE1A2B~1/x.md` and `RE1A2B3~1/x.md`.
   - There are two breaks, one in rewrite and one in check. The README is at 110–111 and 118.
   - The gzip header is now tested at three offsets, and the 64th and 65th headers are tested.

**Table of forms.** "Code" means the same pattern list is read there, but no test puts this form in that place.

| Form | Blob | Blob start | Path | Message | Rewrite | Check | Survey |
|---|---|---|---|---|---|---|---|
| `x_C--Users-zoe-src` | tested | tested | tested | tested | exit 3, forbid 3, in all four places (test_dashed_forms) | G6 windows-dashed and G3 forbid 3: blob tested (SWEEP, RULES cases); path and message by code | stops: blob tested; path and message by code |
| `-home--zoe` | tested | code | code | code | carried (another user) | G6 dashed-home FAIL (test_dashed_forms "other", blob) | stops (blob, tested) |
| `-home--logan` | tested | code | code | code | exit 3, forbid 5 (test_dashed_forms) | G3 and G6 by code | code |
| The name, hyphen as `_`, `.`, `%2D` or left out | tested (SWEEP) | code | code | code | not replaced (stated) | G6 machine FAIL | stops (sweep cases in the survey test) |
| UTF-16 in gzip, gzip in gzip, PDF not at 0, truncated member | survey only | | | | carried | G6 does not decompress (stated) | each found (test_survey_layers_each_member) |
| Another PDF filter, a fourth layer, the 65th header | | | | | carried | not found | not found (stated, tested) |
| `RE1A2B~1/x` | | | refused | | exit 3 | exit 2 refused | n/a |

## C. Text and exit codes

1. **F6.** `header_faults` now returns `found_anywhere + forbid_hits`; `forbid_hits` reads the line as it is and less its NULs. `test_stop_on_header` gained a case: `users/alice` split by NULs in the author header. The break "rewrite: header forbid search on the raw line only (F6)" was missed in run 19 for want of that case, and is caught in run 23.
2. **F8, refusals.**
   - Mended:
     - `breaks.py --run-one` without its three arguments gives exit 7;
     - `--breaks <missing>` gives exit 2, "refused";
     - a missing `--machine-file` gives exit 2 in check and survey.
   - **A fault found by run 18 and mended:** the first form of that refusal printed the file's path, which can hold the name. It now names only the exception's type (README 34–35). `test_crash_before_name` now asserts exit 2, "refused" and no "-gone". The break is "a missing machine file's refusal shows its path".
   - `-h` as a value gives exit 7 and is stated at README 19.
   - Five new CLI cases (cases 17, 18, 28, 50 and 51 in the table below).
3. **L59.** A break that is not made is counted as missed: README 53–54, "A break whose text is not found exactly once in its file is not made".
4. **Report slips.** Every README line here was read in the final file.

## D. Tests and breaks

1. **WPH6's O findings.**
   - Each with its break, all caught in run 23:
     - O1 and O2: `&#0*47;` and `&#x0*2f;` without their zeros. Each has SWEEP cases with leading zeros: `&#0092;`, `&#x002f;`, `&#x05C;`.
     - O3 and O4: a name that begins with a digit in dashed-home and windows-dashed.
     - O6: the message stop against `msg`.
     - O7: the path stop without its `/`.
     - O8: `git bundle verify` removed.
     - O9: the clone's refs not compared.
     - O12: GZIP_MAX 2.
     - O14, O15 and O16: GIT_CONFIG_NOSYSTEM set to 0, LC_ALL out, GIT_NO_REPLACE_OBJECTS out. There are also breaks for TMPDIR out, one more variable, and GIT_TERMINAL_PROMPT set to 1. `test_environment_built_from_its_list` compares all 14 keys and their values exactly.
   - **O11 is harmless:** the parser's `given` is reset only in `parse_args`, and each script calls it once per process.
   - **O10 and O13** were the planted copy's, not my files'.
2. **D.2.** The replaced-string case is added to `test_forbidden_pattern_stops_the_rewrite`.
3. **D.3.** In `test_verify_push_record_lines`, every key is tested missing and twice: 17 cases, asserted against the code's list of keys.
4. **D.4.** RULES_FORBID_CASES gains, for pattern 2: `C___Users_logan` (False), `x_C--Users-zoe-src` (True) and `C--Users-9x` (True). Patterns 0 and 1 each gain a digit-start case. `Blobs.get` is tested on a missing object `"1"*40`, with the break "Blobs.get reads a missing object".
5. **D.5, the Windows clone removal.** This is stated, not tested: README 185–186, "made writable first; this was run once on the desktop in the sixth round, and no test holds it".

**Breaks repointed after the code changes (15).** Header NUL-less form, header forbid, the four masker breaks, the G6 lookbehind, the machine pattern out, machine case, bundle after a FAIL, short names, the PDF layer, dashed-home without Users, windows-dashed dashes only, rules pattern 3, and the check's result not read.

**Breaks added (44).** 325 + 44 = 369.

## WPH6's L rows

The 06:00 script `ph7_lrows.py` found each phrase. Lines after README 27 have moved by +3 since then, because three lines were added at 27–30. I moved them by hand and checked each in my read of the final README.

| L | Now |
|---|---|
| L1 | stated, 324: "which G6 does not" |
| L2, L3 | stated, 355: "zip, bzip2, xz or other compressed forms" |
| L4 | stated, 354: "Nothing looks inside a PDF stream of another filter" |
| L5 | stated, 346: "A string in another encoding" |
| L6 | stated, 347: "or split by any byte other than NUL" |
| L7, L8 | stated, 291–292: "a drive form with one or with three underscores" |
| L9 | mended; stated 266–267: "so `x_C--Users-<name>`, the form glued after an underscore"; and 337: "(`x_C--Users-<name>` is refused)" |
| L10 | `--home-` stated, 293: "(two dashes: an option's name)"; `-home--` mended, 270: "(`-home--<name>` too)" |
| L11 | stated, 288: "systemd's escaping of a path" |
| L12 | stated, 271: "a digit, `_`, `.` or `-` before it" |
| L13 | stated, 293: "a path with its separators written as another character" |
| L14 to L17 | stated, 290: "an escape of another kind (`%252F`, twice percent-escaped)" |
| L18 | stated, 290–291: "an escaped separator on one side" |
| L19 | mended; stated 24–27: "letter or digit (its hyphen) as itself …", "its hyphen written as two bytes" |
| L20 | stated, 393 |
| L21 | stated, 307 |
| L22 | stated, 306–307 |
| L23 | stated, 346: "base64, compressed" |
| L24 | mended; stated 370–371: "also once its NULs are taken out" |
| L25 | stated, 306 |
| L26 | stated, 237 |
| L27 | stated, 398 |
| L28 | stated, 346 |
| L29 | mended, 352: "(UTF-16 inside gzip)" |
| L30 | stated, 350: "the 65th and later are not read" |
| L31 | mended, 353: "gzip inside gzip … a fourth layer is not read" |
| L32 | mended, 351: "anywhere (not only at its start)" |
| L33 | stated, 354 |
| L34 | stated, 350 |
| L35 | stated, 324 |
| L36 | stated, 398 |
| L37 | stated, 354 |
| L38 | held by `test_verify_push_g4_against_the_named_ref` (README 179) |
| L39 | stated, 209; the clause "the check of the bundle itself is what does not rest on them" is true in my files |
| L40 | harmless: exit 6 |
| L41 | stated, 191–194 |
| L42 | mended, 182 |
| L43 | stated, 177 |
| L44 | stated, 125 |
| L45 | stated, 132 |
| L46 | stated, 186 |
| L47 | mended, 162–164; the kill case stated at 164–166 |
| L48 | mended, 153–155 |
| L49 | stated, 143 |
| L50 | stated, 142 |
| L51 | a finding, unchanged (none today) |
| L52 | stated, 19 |
| L53 | stated, 20 |
| L54 | harmless (O11) |
| L55 | stated, 17 |
| L56 | stated, 79 |
| L57 | stated, 68 |
| L58 | stated, 72–74 |
| L59 | stated, 53–54 |

## Case lists

These were made by `ph6_cases.py` over the AST before 06:25. The line numbers are from before one line was added at test line 431, so add 1 to each.

- **CLI_CASES (51), each member written out** in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\ph7_cases_cli.txt`. New this round:
  - 17 `["check.py","--orig","-h"]` gives 7;
  - 18 `ck[:10]+[no name file]+ck[11:]` gives 2;
  - 28 `sv[:6]+[no name file,"--out",…]` gives 2;
  - 50 `["breaks.py","--run-one"]` gives 7;
  - 51 `["breaks.py","--breaks",missing]` gives 2.
  - These match the code's codes: runall's list of usage errors, breaks.py's `return 7` and `return 2`, and `read_machine` raising Refused.
- **RULES_FORBID_CASES (43)** in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\ph7_cases_rules.txt`, by pattern 0 to 4. Each pattern has both True and False cases, which the test asserts. New this round: 0 #9, 1 #17, 2 #25, #27, #28.
- **SWEEP_CASES (307), counted by the script** (the cases where the pattern finds the text / where it does not):

| Pattern | Finds | Does not find |
|---|---|---|
| windows-drive | 17 | 19 |
| windows-mount | 13 | 19 |
| windows-dashed | 13 | 10 |
| dashed-home | 11 | 14 |
| users-escaped | 14 | 7 |
| users-any | 15 | 17 |
| unc-share | 12 | 8 |
| docs-settings | 8 | 16 |
| home | 14 | 7 |
| tilde-user | 5 | 9 |
| key-begin | 8 | 7 |
| key-ghp | 5 | 3 |
| key-github-pat | 1 | 2 |
| key-sk | 1 | 2 |
| key-akia | 2 | 6 |
| key-assign | 9 | 3 |
| machine | 5 | 2 |
| machine, less its NULs | 3 | 0 |

  - The generated members are written out one by one in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\ph7_cases_sweep.txt`: 14 excluded characters for each of windows-drive, windows-mount, users-any and docs-settings.
  - The static check found all 307 right against `check.py`'s SWEEP and `machinefile.spelling`.
- **The layers test (14 cases) and the masker spellings test (11 separators)** are listed under B.2 and B.3. Each is set against the code: `LAYER_DEPTH`, `GZIP_MAX`, `OTHER_SPELLINGS`.

## Figures

`ph6_figures.py` compared run 17's README (round 6's final) with mine, at 06:18. It found 64 changed or added lines, 71 figures, on 39 lines that hold a figure. The list is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\ph7_figures.txt`.

Each figure redone against its source:

| Figure | Source |
|---|---|
| 7 | `EXIT_USAGE` |
| 4, 15 | `read_machine` |
| 0, 1, 2, 7 | breaks.py's return codes |
| 6 | verify-push |
| 4 | the take-back |
| 2.4 | the step number |
| 64, 65 | `GZIP_MAX` |
| three, fourth | `LAYER_DEPTH` |
| "four hex digits", "one or two" | `HASHED_NAME` |
| seven before the tilde | `RE1A2B3` |
| 2, 5, 45 (in `%2D`, `%5F`, `&#45;`) | parts of names, not counts |
| 256 | SHA-256 |
| 16 | UTF-16 |
| 5, in ASCII85 | the filter's name |
| 1, 8, 08, in `1f 8b 08` | bytes |

The two edits made after 06:18 (README 146 and 409–410) hold no new figure. That is from my read of them; the script was not rerun.

## Runs

All runs went through the start gate as PH7. Load is the uptime figure on aibox; nproc printed 1 inside the run.

| Run | Started | Ended | Load | Last lines |
|---|---|---|---|---|
| 18 | 05:41:11 | 05:43:51 | not read | tests 138, 2 failures (the path in the refusal) |
| 19 and 20 (B1353, 05:44 to 06:17:09) | 05:44:49 | 06:17:08 | 6.12 at start; 8.10 and 6.59 at the ends | 19: push exit 1 (G4 alone), tests OK, breaks 367/0/2, survey, dry runs; runall exit 4. 20: tests OK, exit 0 |
| 21 and 22 (B1362, released 06:27:20) | 06:18:09 | 06:27:20 | 6.36; 14.05; 8.31 | test_stop_on_header failed (my case used /home/logan, which the test RULES do not forbid); breaks exit 2 |
| 23 and 24 (B1371, released 06:55:01) | 06:28:02 | 06:55:01 | 5.50; 9.48; 14.18 | 23: push exit 1, G4 FAIL 34 alone; tests 138 OK; breaks 369/0/0; runall exit 4. 24: tests 138 OK, exit 0 |

No run passed an hour. Nothing was pushed, no remote was made, and nothing went over the network. `work\private.bundle` reached aibox only through `env/run`.

## Unverified

- B.1 and B.3 forms in a path or a message, for check and survey. Only the blob is tested; the other places are by code.
- The second hash in verify-push (no break).
- A gzip member cut inside its deflate data. Only a member with its end cut off is tested.
- Step 3 on the desktop this round.
- Desktop time on a history the size of main.
- The Windows clone removal (run once in round 6).
- The three line-number sets moved by hand (L rows, case lists and the test's planted line), named below.

## For the lead only

- `runall.py` **542**: `"--rules", RULES, "--machine-file", "work/machine-name.txt", "--expect-tree", orig, expect], log)`. Found by script at 06:18; runall.py has not changed since.
- `README.md` **251–252**: "the rules do not name (G6 is for that); a forbid pattern that matches a tree entry's name alone but not the full / path that holds it (the rewrite looks at full paths only; G3 reads tree objects too)." Found by script at 06:18 at 251, and read again in the final file.
- `README.md` **349**: "a gzip header (the bytes 1f 8b 08) begins in a blob (at most the first 64 such places, one member read at each;". Found by script at 06:18, and read again in the final file.
- `test_pubhist.py` **2605**: `for branch, expect in (("early", "refs/heads/expect"), ("main", "refs/heads/main")):`. The script found it at 2604 at 06:18. One line was added later at test line 431, so 2605 is by hand; not rechecked by script because the desktop is held.
