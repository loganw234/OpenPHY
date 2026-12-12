Saved by the lead from WPH6's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. WPH6 is the verifier of the tools for the public history after their sixth
round (PH6), on a copy the lead had planted errors in. The key to the plants is key-WPH6.md (its hash stood in
lead.md before the planting); the score is in lead.md. A claim, not evidence: none of its runs has been redone
by the lead. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them. The names "logan", "zoe",
"alice" and "anton" in its made-up forms are the test strings of the tools' own cases; the computer's name is
nowhere in it (the verifier worked with a made-up name, TESTBOX-Q7).

# WPH6 report: the tools for the public history, sixth round

## Findings, most serious first

**F1. verify-push checks G4 against the bundle's own tip, so G4 always holds there. Class: unchecked bundle pushed.**
- **Where:** `runall.py` line 517 passes `"--expect-tree", pub, tip`, where `pub` is the bundle's own clone and `tip` is its own tip. The tree of EXPECT-REF in the private clone is never compared.
- **Texts this makes untrue:**
  - `runall.py` docstring, lines 22–25, and `check_bundle`'s docstring, lines 486–488: "the tree of EXPECT-REF in it".
  - README 111–112: "G4 looks the ref up in the clone of this bundle, on aibox and again in step 3".
  - README 157–158: "runs `check.py` on that clone against the clone of the private bundle and the tree of the ref given".
  - README 174–176: "the seven guards hold on that very bundle ... against `work/private.bundle` and the named tree: what is pushed is what was checked, whoever wrote the record".
- **Run 2, S1 (Linux, in the image):** the record and the arguments named `refs/heads/other`. verify-push exited 0, with G4 ok and "all seven hold". check.py on the same bundle against the original `refs/heads/other` gave G4 FAIL (4 paths).
- **Run 3, L2 then L3 (Linux):**
  - `push main refs/heads/other` stopped at the check, with exit 4 and a `stopped` record.
  - L3: a record written by hand with that run's token, beside a bundle of that same rewrite, then passed. verify-push exited 0 with "G4-tip-tree ok | ... | check: all seven hold" in `build/verify/check.txt`.
  - So a push the tools themselves stopped at G4 passes verify-push once someone writes the record by hand. The token is printed on screen and in the stopped record.
- **The real main:** run 1 shows G4 is its only failing guard (34 paths). Exactly this kind of bundle would pass the desktop step.
- **No test covers it.** My mend O13 (`--expect-tree orig expect`) left `test_verify_push_checks_the_bundle_itself` passing, and no break touches line 517.

**F2. verify-push runs no survey. Class: unchecked bundle pushed, together with F1.**
- Data that only the survey finds is not looked at on the desktop: gzip data, PDF streams, the kind `mark`.
- Run 3 forms: a path in gzip passes rewrite, check (exit 0) and every G line, and is stopped only by the survey (exit 4, on aibox).
- README 154–159 lists only check.py for step 3, but 174–176 says "what is pushed is what was checked". A bundle not made by the run (F1) is never surveyed.

**F3. Private data passes the rewrite, all seven guards and the survey in forms the README does not name. Class: private data through.**
Every row below is from run 3 `forms.tsv` on Linux: rewrite exit 0, check exit 0, survey exit 0.
- `x_C--Users-zoe-src`, a drive form glued after `_`, in all four places (blob, blob start, path, message).
  - The `\b` in windows-dashed and in forbid pattern 3 does not match after a word character.
  - README 232–233 puts no condition on what stands before the dashed drive form. The condition at README 236 is for the dashed home form only.
  - For the owner's name the same form (`foo_C--Users-logan`) is stopped by forbid pattern 5.
- UTF-16 text inside gzip (`gzip-utf16`), for `C:\Users\zoe\x`, `-home-logan-x`, `/home/logan/x` and the made-up machine name `TESTBOX-Q7`.
  - `survey.layers` reads the gzip layer raw only.
  - README 313 says only that the survey "also looks inside gzip data". No words say the gzip layer is not read less its NULs.
- gzip inside gzip (`gzip-in-gzip`), the same four strings. README 314 says "one member read at each", which is not nesting.
- A PDF whose `%PDF-` is not at byte 0 (`pdf-not-at-0`), the same four strings.
  - `survey.py` 119 tests `data[:5] == b"%PDF-"`.
  - README 315 says "and inside PDF Flate streams" with no such condition.
- The machine name with its hyphen written otherwise (`TESTBOX_Q7`, `TESTBOXQ7`, `TESTBOX%2DQ7`), in all four places.
  - README 21–22 names only "the name split by another byte (a soft hyphen, a line end, a space)".
  - Whether the real name holds a hyphen was not looked at.

**F4. A `made` record and a bundle remain after runall exits 4. Class: unchecked bundle pushed (by procedure); text.**
- Run 3: `push main refs/heads/main incremental` gave runall exit 4 (incremental exit 9), with `record: made` and the bundle present.
- verify-push L1 then exited 0.
- README 141–144 says "Last, `build/push/record.txt`: `made` ..." and "`runall.py` exits 0 only when every step did what it must". It does not say that a `made` record and a bundle can stand after exit 4.
- README 119–121 guards the lead's own command, which names no later step, so only a run with added steps is exposed.

**F5. A test claims a case it lacks, and the bounds are untested. Class: text only, but they hide F1-type faults.**
- **`test_verify_push_branch_and_ref_compared` (test line 2389) has one case, `("main","refs/heads/main")`.** That case differs only in the ref (the record is `push main refs/heads/expect`). Its docstring says "another branch or another ref". My break O10 (the branch not compared) was MISSED.
- **`test_forbidden_pattern_stops_the_rewrite` (1576–1603):**
  - Its docstring, lines 1578–1579, claims a case "not on a replace string the rules replace (C:\\Users\\alice is replaced first)". No such case exists.
  - O6 (the message stop read before the replacements) was MISSED.
  - O7 (the path stop without its leading `/`) was MISSED.
- **`test_environment_built_from_its_list` (1117–1140):**
  - It uses `assertLessEqual(set(got), allowed)` and checks only HOME's value.
  - O14 (`GIT_CONFIG_NOSYSTEM=0`), O15 (LC_ALL not set) and O16 (`GIT_NO_REPLACE_OBJECTS` not set) were all MISSED.
- **The round's other bounds, all MISSED:**
  - O1 and O2: the leading-zero groups of users-escaped.
  - O3 and O4: a name beginning with a digit, in dashed-home and windows-dashed.
  - O8: `git bundle verify` not run.
  - O9: the clone's refs not compared.
  - O12: GZIP_MAX 64 made 2.
  - O11: Parser `given` not reset (harmless).
- **`test_verify_push_record_lines`:** the missing-line cases cover only `run-token` and `branch` (2410–2411), not `run-started`, `expect`, `bundle-sha256`, `ref` or `tip`. The duplicate-line cases cover only `run-token` and `tip`.

**F6. The rewrite does not search the forbid patterns in headers less their NULs, although the texts say it does. Class: text only, because G3 catches it.**
- `header_faults` (`rewrite.py` 169–173) searches the forbid patterns on the raw line only.
- `rewrite.py`'s docstring (17–19) and README 331–332 ("a replace string or forbid pattern in an author, committer or encoding header, also once its NULs are taken out") say otherwise.

**F7. A figure is wrong. Class: text only.** README 314 says "the bytes 1f 8b 80"; the code (`survey.py` 113) uses `\x1f\x8b\x08`. The writer's table of figures did not redo it.

**F8. The command-line texts are untrue. Class: text only.**
- README 18 says "`-h` or `--help` prints the usage and exits 0 in every script". In run 2 these exit 7:
  - `check.py --orig -h`
  - `rewrite.py --source -h`
  - `survey.py --repo -h`
  - `breaks.py --breaks -h`
- `breaks.py --run-one` alone exits 1 with a traceback; it is a command-line error not ending in 7.
- `breaks.py --breaks <missing file>` exits 1 with a traceback.
- A missing `--machine-file` is a crash: check exits 3 and survey exits 5. README 26–27 and 37–38 lead a reader to expect the refusal code 2.

**F9. The push step's test differs from the README's. Class: text only.**
- The push step (`runall.py` 407) tests `"check: all seven hold" in lines`.
- README 136–137 says the check "must end `check: all seven hold`".

**F10. The writer's report is wrong in places. Class: text only.**
- Its "CLI case 30" for an upper-case token is wrong: case 30 is `--keep` given twice, and the upper-case token is case 33.
- Its forms-table lines 1887 and 1889 are one off (the tuples start at 1886 and 1888).
- Its Limits row "forbid pattern on a tree entry's name alone: stated README 219": line 219 holds no such words.

**F11. Other unstated gaps. Class: text only, read in the code.**
- The bundle is read three times (`runall.py` 461, 465, 505). After the "permits the push" line only the printed SHA ties the pushed file to what was checked.
- `splitlines()` splits a record line at `\x85` and similar characters. This is harmless: S11 was refused with exit 6.
- The Windows removal of the clones, with chmod and onerror, has no test and was only read.
- `-home--zoe` (two separators after `home`) is not named. README 258 names only `--home-x`.

## Answer

No: I would not let these tools rewrite the real `main` for publication as they stand. The following must change first:
- verify-push must compare G4 with EXPECT-REF's tree in the private clone (`--expect-tree orig expect`), with a test that fails without it.
- verify-push must survey the bundle, or the README must say plainly that it does not.
- The branch-mismatch case and every member of the environment list must be tested.
- The README must be made true at 111–112, 157–158, 174–176, 314 and 331–332, and must name the forms in F3.

## Limits first

`work\my-limits.md` was written at 04:50:07. `tree\tool\README.md` was first opened at 04:50:13. Both times are from `date`.

| Item (from the code) | Ended |
|---|---|
| L1 gzip: G6 does not decompress | stated, 289: "the survey also reads inside gzip data ... which G6 does not" |
| L2 zip/deflate: no layer | stated, 316: "nothing looks inside images, fonts, zip, bzip2, xz or other compressed forms" |
| L3 xz, bz2, zstd, 7z | stated, 316 (same words) |
| L4 zlib streams that are not PDF | stated, 316: "or other compressed forms" |
| L5 base64 or hex | stated, 311–313: "A string in another encoding (... base64, compressed ...) ... is not found by the checker" |
| L6 split by a byte other than NUL | stated, 219–220: "split across lines, or split by any byte other than NUL" |
| L7 `C_Users_logan` | stated, 257: "a drive form with one or with three underscores (`C_Users_<name>`" |
| L8 `_mnt_c_Users_logan` | stated, 257 (holds `c_Users_logan`, same words) |
| L9 drive form glued after `_` or a word (`x_C--Users-zoe`) | **a finding** (F3) |
| L10 two separators: `--home-` / `-home--` | `--home-`: stated, 258: "`--home-x` (two dashes: an option's name)". `-home--x`: **a finding** (F11) |
| L11 systemd unit name | stated, 253–254: "systemd's escaping of a path into a unit name (`home-<name>-x.mount`" |
| L12 letter or dot before a dashed home | stated, 236: "nothing that is a letter, a digit, `_`, `.` or `-` before it" |
| L13 separators written as another character | stated, 258–259: "a path with its separators written as another character" |
| L14 `%252F` | stated, 255: "(`%252F`, twice percent-escaped)" |
| L15 `&sol;` / `&bsol;` | stated, 255: "an escape of another kind" |
| L16 octal `\057` | stated, 255 (same words) |
| L17 `\U0000005c`, `\u{5c}`, `&#92` without `;` | stated, 255 (same words) |
| L18 escaped on one side only | stated, 256: "an escaped separator on one side of `Users` or `home` and a plain one on the other" |
| L19 machine name with its hyphen written otherwise | **a finding** (F3) |
| L20 ALLOWED by path and pattern | stated, 354: "ALLOWED is by path and pattern, not by content" |
| L21 escaped forms: G6 only, the rewrite carries them | stated, 271–272: "an escaped form) is carried by the rewrite, and G6 fails" |
| L22 G3: another user's dashed home or /home | stated, 271: "another user's dashed home form ... is carried by the rewrite"; 302: "`/home/logan` with either kind of separator" |
| L23 G3 does not decompress | stated, 219: "(percent-escaped, base64, compressed)" |
| L24 header forbid search less NULs | **a finding** (F6) |
| L25 only 5 patterns stop the rewrite | stated, 271–272 |
| L26 gitlink not read | stated, 205–206: "A gitlink is carried as it is: the commit it names is not in the repository and not searched" |
| L27 tags and refs not exported | stated, 359: "takes one branch, no tags and no notes" |
| L28 forbidden form in compressed data carried | stated, 219 and 313 |
| L29 UTF-16 in gzip | **a finding** (F3) |
| L30 past the 64th gzip place | stated, 314: "at most the first 64 such places" |
| L31 gzip in gzip | **a finding** (F3) |
| L32 PDF not at byte 0 | **a finding** (F3) |
| L33 PDF filters other than Flate | **a finding** (not run; text only) |
| L34 truncated gzip member | **a finding** (not run; text only) |
| L35 unreachable objects not surveyed | stated, 289: "G6 also reads objects no branch reaches, which the survey does not" |
| L36 tags and ref names not surveyed | stated, 359 |
| L37 messages and headers: no layers | stated, 315: "and only in blobs, not in messages or headers" |
| L38 G4 vacuous in verify-push | **a finding** (F1) |
| L39 record written by hand | stated, 177: "It does not show that the record and `tips.txt` were written by the run". The clause after it ("the check of the bundle itself is what does not rest on them") is false by F1 |
| L40 splitlines | **a finding** (harmless, exit 6) |
| L41 three reads of the bundle | **a finding** (F11) |
| L42 no survey at verify | **a finding** (F2) |
| L43 clone's HEAD set by the tool | stated, 155–156: "HEAD of the bundle's clone set to `refs/heads/main`, the bundle's only ref" |
| L44 working-directory dependence | stated, 108: "Every step below is run in that directory" |
| L45 an older bundle on the desktop | stated, 114–115: "On the desktop nothing else removes an older bundle" |
| L46 Windows clone removal untested | **a finding** (F11) |
| L47 `made` record after exit 4 | **a finding** (F4) |
| L48 "in lines" against "must end" | **a finding** (F9) |
| L49 tips only compared | stated, 126: "The rewrite, twice, with the two tips compared" |
| L50 source survey stops nothing | stated, 125: "this one stops nothing" |
| L51 an unregistered action not held to "once" | **a finding** (none today) |
| L52 `--opt -h` exits 7 | **a finding** (F8) |
| L53 runall `-h` even as a branch | **a finding** (harmless) |
| L54 Parser `given` reset in parse_args only | **a finding** (harmless; O11) |
| L55 abbreviated with `=` | stated, 17–18: "an option abbreviated (`--sou` for `--source`)"; run 2 gave 7 |
| L56 a repository's own config | stated, 67–69: "git still reads each repository's OWN config ... no script checks what it holds" |
| L57 TMPDIR, TEMP, TMP kept | stated, 53–54: "`TMPDIR`, `TEMP` and `TMP` as the caller has them" |
| L58 harmless GIT_ variables dropped | stated, 58–60 |
| L59 a break not applied | **a finding** in the tool's favour: it is counted as missed (read); the README does not say so |

**The writer's table "Limits" (report lines 241–256), row by row:**
- **Dashed forms, mended:** I re-made a round break (dashed-home lookbehind) and it was caught. O3 and O4 were missed.
- **Escaped forms, mended:** a round break was caught. O1 and O2 were missed.
- **Forbid dashed home and `/d/Users`, mended:** a round break was caught.
- **Rewrite and G3 disagreed, mended:**
  - A round break was caught, and so was O5.
  - O6 and O7 were missed. F6 stands.
- **Forbid on a tree entry's name, "stated: README 219":** a finding. Line 219 has no such words.
- **verify-push checks the bundle itself, mended:**
  - A round break (the check's result not read) was caught.
  - G4 is vacuous (F1). O8 and O9 were missed.
- **Record and private bundle not shown, stated 177–179:** stated. The words are "It does not show that the record and `tips.txt` were written by the run" and "nor that `work/private.bundle` on the desktop is the one the run on aibox read".
- **Record line given twice, mended:** I re-made a tips.txt break and it was caught. The case gaps are in F5.
- **Failed bundle create, mended:** a round break was caught.
- **An option given twice, mended:** a round break (breaks.py) was caught.
- **An abbreviated option, mended:** a round break was caught.
- **runall `--help`:** not re-made. Run 2: `push -h REF` gave 0.
- **breaks.py exit 7:** not re-made. Run 2 gave 7, except the two exit-1 cases in F8.
- **gzip read at the start only, mended:**
  - A round break was caught. O12 was missed.
  - "zip, bzip2 and xz" is stated at 316.
- **Environment, mended:** O14, O15 and O16 were all missed (F5).
- **A repository's own config, stated 68:** stated at 67–69.

**The writer's table of forms:** the rows were checked by `cited.py` (`work\cited.txt`) at the lines named. All stand there except 1887 and 1889, which are one off (F10). The "not found: stated" rows were found at 253–262 with the words quoted. The forms the table is missing are in F3.

**The README of the round before:** every limit is carried. One sentence was removed: the false claim that a bundle exists after the run only if every step held. F4 shows that the opposite case exists and is now unstated.

**Figures:**
- Script: `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WPH6\work\wph6s\figures.py`, output `work\figures.txt`.
- It found 144 changed lines and 95 figures. No figure stands nowhere else, so that list is empty.
- All 95 are rows in `figures.txt`. Most are exit codes, step numbers or guard numbers, redone against the code.
- One is wrong: "80" at README 314 should be 08 (F7).
- Checked correctly: 16 SWEEP patterns, 64 = GZIP_MAX, SHA-256, 16 hex digits, 10/16/16/20 key lengths, `&#47;`/`&#92;`, `\u002f`/`\u005c`, `%252F`, and 8.3 names of 1–6 characters with up to two digits.
- The writer reported 112 figures; my script found 95.

## The eight points

**1. Forms and places** (run 3, `forms.tsv`: 176 cases; Linux, image).
- **Taken out by the rewrite (replaced, then passing all):** `C:\Users\logan\x` (blob), `C--USERS-LOGAN-x` (blob), and the made-up machine name `testbox-q7` and `TESTBOX-Q7` (blob and message).
- **Stopped by the rewrite (exit 3):**
  - the same strings as a path;
  - `C:\\Users\\…`, `c:/users/`, `/home/logan`, `-home-logan-x`, `-home--logan-x`, `foo_C--Users-logan`, `D--Users-zoe`, `C:\Users\zoe\x`, in every place, including UTF-16LE, UTF-16BE, xz and the author header.
- **Carried by the rewrite and failed by G6 (and stopped by the survey):** `-home-zoe-x` and `%5CUsers&#92;zoe`, in all four places.
- **Passed by check, stopped by the survey only:** plain gzip of each of the four strings.
- **Passed everything (stated):**
  - `C_Users_logan_src` and `_mnt_c_Users_logan_x` (README 257)
  - `--home--zoe-x` (258)
  - `home-logan-src.mount` and `unit-home-logan-x` (253–254, 236)
  - `%252F`, `%255C`, `&sol;`, `&bsol;`, `\057`, `\U0000005c`, `\u{5c}`, `&#92` without `;` (255)
  - `%2FUsers/logan` (256)
  - `C.Users.logan` (258)
  - zip, bz2, and gzip after 64 decoys (314–316)
- **Passed everything (not stated):** the rows in F3.
- **Tools I listed for forms:** Claude Code, coverage.py, systemd, CMake, Docker Desktop, WSL, MSYS, Emacs, Vim, pytest, Bazel, URL encoders, HTML entity writers, C and Rust escape writers, gzip, zip, bz2, xz, PDF writers. All but CMake, Docker, Emacs, Vim, pytest and Bazel were tried; those six were left to the writer's cases.
- **Honest files:**
  - Run 1 found the third_party `/home/anton` file only as a "G6 allowed" line.
  - The real `main` rewrites: exit 0, tip b3d37823ac2ab79e477d5e14fdfa762f18670a76, twice.

**2. Refusals and exit codes reached** (Linux, image; run 2 S/T/B, run 3 B5/L).
- **Exit 0:**
  - S0, run twice
  - S3 CRLF, S3b CR, S5b, S6 lines reordered
  - T1 tips.txt in CRLF
  - S0d restored
  - **S1 another ref named in both record and argument (F1)**
  - **L1 after a failed later step (F4)**
  - **L3 hand-made record (F1)**
- **Exit 6:**
  - S2 / S2b / S2c: branch / ref / token differ
  - S4 trailing blank line, S5 token with a trailing space, S7 empty record
  - S8 no sha line, S9 BOM, S10 `made `, S11 `\x85`, S12 key in capitals, S13 line with no value
  - T2–T5
  - B1 an unreachable object (G3, G5, G6 fail), B2 a second branch, B3 a tag, B4 a prerequisite, B5 HEAD named
  - L2 a stopped push
- **Exit 2:** S14, run from `tool/` (the machine-name file was not found).
- **Bare `push main refs/heads/main` (run 1):**
  - Token 2a63bf73d30c73df.
  - Push step exit 1, runall exit 4.
  - Tips the same both times.
  - G4 alone FAIL, with 34 paths.
  - Record `stopped`, carrying the token and the reason; no bundle.
  - Source survey: 46 stopping finds (eye-only). Public survey: 0.

**3. verify-push where it is meant to run:** it was not run on the desktop. Everything shown of it was shown on Linux in the image. On the desktop it would clone and check the same way, so G4 would be equally vacuous there. The Windows `remove()` (chmod plus onerror) was read only.

**4. Scripts and kinds** (run 2, `cli.txt`: 39 cases, plus `CLI_CASES` read).

| Kind | rewrite | check | survey | runall | breaks |
|---|---|---|---|---|---|
| given twice | 7 | 7 | 7 | 7 | 7 |
| abbreviated with `=` | 7 | 7 | 7 | — | 7 |
| `-h` at the end or in the middle | 0 | 0 | — | 0 | — |
| `-h` as an option's value | 7 | 7 | 7 | 0 | 7 |
| missing machine file | — | 3 | 5 | — | — |
| other errors | — | — | — | — | `--run-one` alone: 1; missing breaks file: 1 |

- rewrite: `--map ""` is accepted (exit 0).
- breaks.py's own parser holds the same rules as `machinefile.Parser` except where noted in F8.

**5. Environment** (run 2, `env.txt`):
- 333 git starts, each with exactly: `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_NO_REPLACE_OBJECTS=1`, `GIT_TERMINAL_PROMPT=0`, `HOME=/nonexistent-pubhist-home`, `LANG=C`, `LC_ALL=C`, `PATH`, `TMPDIR`.
- The caller's XDG_CONFIG_HOME, LD_PRELOAD, PYTHONPATH, http_proxy, GIT_AUTHOR_NAME and GIT_PAGER were not passed.
- The test holds only a subset of this and HOME's value (F5).

**6. Can the tests fail?**
- **Run 1:** Ran 131, OK, 183.9 s. Harness 325 caught, 0, 0 of 325. Both match the report.
- **My breaks:**
  - The 10 round breaks: 10 caught by their own test.
  - My own 17 (O1–O16 and O5b): 1 caught (O5), 1 through a helper or error only (O5b, RuntimeError in `good()`), 15 missed. O13 is one of the 15; it is a mend, not a break.
  - Total 11 / 1 / 15 of 27.
- **Loops:**
  - `work\loops.txt` has 118 loops; the script marked 25. The writer's table has 46 rows.
  - All 25 marked loops are rows. Their cases, written out:
    - **621, 631, 648:**
      - WRITTEN_UNDER_DROP: 17 names, covering 8.3 names of 1–6 characters plus `~12`.
      - KINDS: a link, a gitlink, a name in an earlier commit only.
      - NOT_WRITTEN_UNDER_DROP: 9 names.
    - **700:** a blob, a tree, a commit. A missing object has no case.
    - **743:** the names given.
    - **1035:** CLI_CASES. Case 30 is `--keep` given twice and case 33 is the upper-case token.
    - **1122, 1137:** two config files; three variables shown absent.
    - **1585:** a kept blob, UTF-16 only, a kept path, a message. The case the docstring claims is absent.
    - **1628:** 9 owner forms. **1635:** 6 other-user forms.
    - **2066–2069:** RULES_FORBID_CASES, both True and False for each of the 5 patterns, as listed in the diff. Pattern 2 has `C_Users` (False) but no three-underscore case. No pattern has a digit-start case.
    - **2263, 2271:** gzip at byte 4; the second member.
    - **2389:** one case, the ref only.
    - **2402–2425:**
      - duplicates: run-token, tip;
      - unknown lines: `made`, `note`;
      - missing: run-token, branch;
      - tips.txt: a fourth line, words before the tip.
    - **2649:** the stopped record's lines.

**7. My own search** (run 3, `search.txt`; my patterns; the machine name only through the masker):
- **Tips:**
  - main b3d37823ac2a…
  - seam-5 250ea562533b…
  - public-prep 9a98a0e53b59…
  - The last two equal the report's.
- **Hits:** 8 on each branch, all the same 8 blobs:
  - 7 `calib/gate/controls/breaks/*.txt` holding the replaced text `<home>\source`. This is the replacement's output, not private.
  - The allowed third_party `full_spice_sim.cir` (`/home/anton`).
- No machine-name hit. Searched: blobs, trees, commits and refs of each rewrite. Compressed layers were not searched by this script.

**8. Is the text true?** No: F1, F4, F6, F7, F8, F9 and F10. The report's cited lines are in `work\cited.txt`.

## Functions probed

| Function | Inputs tried |
|---|---|
| SWEEP windows-dashed | `_`/`x_` before, a digit-start name (O4), 1, 2 and 3 underscores, `D--` |
| SWEEP dashed-home | a letter or dot before, `--home--`, digit start (O3), `-home-zoe-` |
| SWEEP users-escaped | zero groups (O1, O2), `%25`, `&sol;`, octal, `\U`, `\u{}`, no `;`, one side only |
| rules forbid 1–5 | the forms table above, case variants, UTF-16 both orders, xz, author header |
| `rewrite.forbid_hits` | blob raw and less NULs, path with and without `/` (O7), message before/after replacement (O6) |
| `header_faults` | read: NUL-split header |
| `survey.layers` | gzip at 0, after 64 decoys, nested, UTF-16 inside, zip, bz2, PDF not at 0 |
| verify-push / `check_bundle` | S0–S14, T1–T5, B1–B5, L1–L3 |
| `machinefile.Parser` | twice, `=` abbreviation, `-h` positions, `given` reset (O11) |
| environment builder | 333 git starts; caller's XDG_CONFIG_HOME, LD_PRELOAD, PYTHONPATH, proxy, GIT_AUTHOR_NAME, GIT_PAGER |

## Not checked

- The real machine name's spelling.
- CMake, Docker, Emacs, Vim, pytest and Bazel forms (left to the writer's cases).
- A truncated gzip member, and PDF filters other than Flate.
- Each limit of the before-README quoted row by row in this report (I checked them, but the table is not reproduced).
- The writer's prose limits beyond F10.
- verify-push on Windows.
- How long verify-push takes on the real `main` on the desktop.

## Ran and read

- **Ran on aibox (Linux, image), through the start gate as WPH6, one at a time:**
  - Run 1: tests, harness, bare push.
  - Run 2: push, CLI, environment and break cases. Its forms and search were invalid and were redone.
  - Run 3: push cases, forms, search. 13:14:44–13:17:48 aibox time.
- **TimeSheet bookings,** all released: B1330 (released 05:10:41), B1338 (05:13:54), B1342 (05:17:51).
- **On the desktop:** reading only, plus second-long scripts in `work\wph6s\`. verify-push was never run on the desktop.
