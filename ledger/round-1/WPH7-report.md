Saved by the lead from WPH7's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. WPH7 is the verifier of the tools for the public history (the worktree
pubhist, tool/) after their seventh round (PH7), on a copy the lead had planted errors in. The key to the
plants is key-WPH7.md (its hash stood in lead.md before the planting); the score and the lead's triage of
its findings are in lead.md. A claim, not evidence: none of its runs has been redone by the lead. The
report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WPH7 report: the tools for the public history, seventh round

I ran things in three places:
- **Two runs on aibox**, through the start gate:
  - Run 1 from `work\a`: 16:30:24 to 17:44:06 on aibox's clock, at a load of 2.7 to 5.4.
  - Run 2 from `work\b`: 17:44:43 to 18:07:56, at a load of 3.5 to 4.5.
  - Bookings B1399 and B1414 were made and both released.
- **verify-push on the desktop (Windows)**, twice, both on the made-up run directory `work\a\build\wph7\M`. That directory holds only made-up data and the fake name. Its `tool\` is byte for byte `tree\tool\`. Each run took 2.2 s.
- **Short Python scripts of my own on the desktop.**

Everything else was read only.

My own list of limits was written at 08:21:05. `date` read 08:21:08, and the README was first opened in the call after that. The machine name appears nowhere here and is written `<machine>`. `tree\` and `before\` are as received.

## Findings

### Group 1

**1-1. README line 34 gives a wrong figure, 16 (class: a figure).**
- The line reads: "fewer than 4 or more than 16 characters".
- The code refuses more than 15: `machinefile.py` has `NAME_MAX = 4, 15`.
- README line 31 of the same paragraph says "4 to 15 characters", and the before README said 15.
- So a 16-character name is refused, while line 34 says it is let through.
- Shown by my figures script (`work\figures.txt`, README 34 col 53) and by reading `machinefile.py`.

**1-2. A stated limit was taken out of README line 383 (class: a removed limit).**
- Before line 344 read: "two names that differ only in case; a `.gitmodules` that is a link."
- The new line 383 drops the `.gitmodules` clause.
- Nothing in `rewrite.py` checks for it: `bad_tree_names` and `written_under_drop` read names only. So the list of "names the rewrite carries" is now incomplete.
- My run-2 probe could not make such a commit: git 2.43 refused `git commit` of a `.gitmodules` link, and the section crashed (`work\b\build\wph7\gitmodules.txt`).
- So I did not show whether `check.py`'s `fsck` refuses one coming from an old history.

### Group 2

**2-1. The 8.3 short-name bound differs between the rewrite and the checker (class: a code fault invisible on today's inputs; README untrue for the rewrite).**
- `rewrite.py:115`, `short_for`, reads `len(w) > 7`. The before copy, and `check.py:217`'s `_same`, read `> 6`.
- README 108–109 says a short name stands for "any longer name that begins with the characters before its tilde".
- Run 1 (`short.txt`), with a seven-character drop prefix `secrets/`:
  - `SECRET~1/x.md` and `SEC~1/x.md` give rewrite exit 0 (carried) and check exit 2 (refused).
  - With `research/` (8 characters) both scripts agree.
- Today's rules have only `research/` and no exact names, so nothing gets through today, and the checker would stop the push.
- The tests hold neither direction:
  - W14 (check's bound made `> 7`): missed.
  - X3 (rewrite's bound set back to `> 6`): missed.
  - W15 (rewrite's hashed bound made `> 7`): missed.

**2-2. The tests are thin where the README states a member (class: a weakened or thinned test).** Run 2 (`mybreaks2.txt`) and run 1 (`mybreaks.txt`) show these breaks missed:
- **X1.** In users-escaped, `&#0*47;` made `&#0+47;` is not caught: the escaped case list has no `&#47;` without a zero (only `&#047;`).
- **X2.** Forbid 3's lookbehind made `(?<![a-z])` is not caught: `RULES_FORBID_CASES` has no case with a digit before the drive, though README 337 says "nothing that is a letter or digit before the drive letter".
- **X4.** In users-escaped, the name made to begin with a letter only is not caught: there is no escaped case whose name begins with a digit (README 271).
- **W1 and W2.** `all_hold` made to strip its input, or to ignore the exit code, is not caught: no case has a non-zero exit with the last line all-hold.
- **W3.** verify-push's second hash not compared: not caught.
- **W4.** verify-push surveying the private clone instead of the bundle's: not caught.
- **W7, W9, W11, W12.** Layer details not caught:
  - W7: the depth bound read before the NUL-less layer;
  - W9: a gzip member read only to 4 KiB of its input;
  - W11: `%PDF-` looked for only in the first KiB;
  - W12: `gzip-unreadable` never given.
- **W17.** A directory as the machine file made to crash: not caught.
- **W18 and W19.** Take-back made silent, or made to name only the first failed step: not caught.
- **W20.** `breaks.py` making a break whose text stands twice: not caught.

**2-3. The drive form with mixed separators is unnamed: found nowhere and not stated.**
- `C-_Users-zoe` and `C_-Users-zoe` pass in all five places (`forms.txt`): rewrite 0, all seven hold, survey 0.
- README 264–266 names "one dash or more" and "two underscores", and 292 names one and three underscores. Mixed is not named.
- The owner's own mixed form (`C-_Users-logan-x`) is stopped by forbid 5. Only other users' names pass.

**2-4. The name with an en dash in place of its hyphen passes and is not masked, and this is not stated.**
- It passes in all five places.
- README 26–27 names `--`, `_-`, `&#45;`, `\x2d` and look-alike *letters*. A dash look-alike is not named.

**2-5. The name cut to its first six characters plus `~1` passes, and this is not stated.**
- It passes in all five places.
- My own search found the first six characters of `<machine>` (any case) in real objects:
  - 4 objects of the rewritten `main`;
  - 35 of `seam-5`;
  - 34 of `public-prep`.
- The hits are in `PLAN.md`, `tools/profile/gate/README.md`, `calib/gate/README.md`, and four commit messages (1fe6c317d921, 8b673ac45d7a, d3e24fe5ef7e, f515f211558a).
- The whole name, in any spelling, is in none of them.
- I printed places only. Whether these are an ordinary word or the name cut short is for the lead to read.

**2-6. A gzip member corrupted in its middle gives nothing, though half of it can be read.**
- README 350–351 reads: "one whose data cannot be read at all gives nothing", which implies that a member that can be read in part gives that part.
- `survey.py:123–127` catches the exception and keeps nothing.
- Shown by run 1 (PASSED) and by `work\gzcut.py`: a 16 KB member with one byte flipped at its middle makes `decompress` raise.

**2-7. A PDF hex string `<FEFF…>` (UTF-16BE, as in an Info dictionary) is not decoded, and this is not stated.**
- It passes (`forms.txt`).
- README 346 does not name hex among the other encodings, and README 355 names ASCIIHex *streams* only.

**2-8. Decompression has no size bound.**
- `survey.py:124` and `:135` call `decompress()` with no `max_length`, up to 64 places and 3 layers deep.
- A gzip bomb in a blob could exhaust memory or hang the survey.
- Read only, not run.

**2-9. A refused machine file is named by its path, unmasked.**
- When `judge()` refuses the file, check and survey print its path unmasked, before the name is known.
- Run 1 (`cli.txt`), "machine file refused, its path holds the name": the path is shown, and the fake name in that path is shown.
- README 34–35 hides the path only for a file "that is missing or cannot be read".

**2-10. `breaks.py --breaks` with a JSON object, or with a list of short lists, crashes instead of refusing.**
- It ends in an `IndexError` traceback, exit 1 (`cli.txt`).
- README 55–56 says such a file is "refused … cannot be read as a list of breaks", exit 2.
- Exit 1 means "one or more not caught".

**2-11. Ordinary user errors print a crash traceback.** These come out as masked tracebacks, with exit codes that match "a crash":
- `check.py` with `--orig` not a repository: exit 3.
- `survey.py` with a branch that is not there: exit 5.
- `rewrite.py --out=-h`: exit 5, `git init -h` returning 129.

**2-12. verify-push runs the desktop's own `tool/`, unchecked.**
- With `survey.py` replaced by one that exits 0, verify-push gave exit 0 and the all-hold line (`push.txt`).
- With `check.py` replaced as well as `survey.py`, it would pass with neither guard run.
- README 205–212 does not name this.

**2-13. Small things in verify-push's reading.**
- A `tips.txt` that is not ASCII is reported as "no tips.txt". The exit (6) is right; the words are wrong.
- A `run-started` value with a trailing space is accepted (exit 0).
- `all_hold` splits at `\x85` and U+2028 (`allhold.txt`). This is harmless, because exit 0 is required as well.

**2-14. A wrong line number in the writer's report.**
- The writer's report line 59 cites README 79 for "reads each repository's OWN config".
- The words stand at README 81–82 (`work\cited.txt`: 59 of 60 quotes are at their line).

**2-15. An exception inside `push_steps` after the bundle is made leaves the bundle behind (read only).**
- If `bundle_refs` or `sha256` raises, the bundle stays on disk with a `stopped` record.
- verify-push refuses a stopped record, so nothing is pushed.
- README 164–166 names a crash "after the push step", not one inside it.

**2-16. "A space" was dropped from README 25's list of bytes that split the name.**
- The neighbouring words "split by another byte" still state the limit, so the README is not untrue here.
- Noted only.

## The answer

I would let these tools rewrite the real `main` for publication on today's history once README 34 says 15, the `.gitmodules`-link clause is back at README 383, and the lead has read the six-character hits of 2-5. I would not let the rules change (a drop name of seven characters or fewer) until `rewrite.py:115` is set back to `> 6` and a test holds that bound.

## Tables

### My limits, written from the code before the README was opened (08:21:05), each with the README's words or "a finding"

| # | Limit (from the code) | Verdict |
|---|---|---|
| L1 | The hyphen as `&#45;` | stated at 26: "escaped another way (`&#45;`, `\x2d`)" |
| L2 | The hyphen as `\x2d` | stated at 26 (same words) |
| L3 | The hyphen as `%252D` | a finding (Group 2, minor; "escaped another way" covers it in general) |
| L4 | The hyphen as an en dash | **a finding (2-4)** |
| L5 | Two bytes in the hyphen's place | stated at 26: "its hyphen written as two bytes (`--`, `_-`)" |
| L6 | The name in base64 | stated at 346: "base64" |
| L7 | The name cut to six plus `~1` | **a finding (2-5)** |
| L8 | The name split by a line end | stated at 25–26: "split by another byte (a soft hyphen, a line end)" |
| L9 | The masker: `%2D` in UTF-16 not masked | a finding (Group 2; masking only — G6 and the survey find it through their NUL-less layer, run 1 header "name%2D UTF-16BE": G6 fails) |
| L10 | Over-masking | stated at 24–25: "`<A><B>` are the name `<A>-<B>`" |
| L11 | A `judge()` refusal shows the path | **a finding (2-9)** |
| L12 | A letter or digit glued before the drive | stated at 266–267: "with nothing that is a letter or a digit before the drive letter" |
| L13 | Three underscores | stated at 292: "`C___Users_<name>`" |
| L14 | Mixed `-_` or `_-` | **a finding (2-3)** |
| L15 | One underscore | stated at 292: "a drive form with one or with three underscores" |
| L16 | `%252F`; `&sol;` | stated at 290: "an escape of another kind (`%252F`, twice percent-escaped)" |
| L17 | A path in base64, zip, bz2 or zlib outside a PDF | stated at 346 "base64, compressed" and 355 "zip, bzip2, xz or other compressed forms" |
| L18 | 8.3 bound: `> 7` in the rewrite, `> 6` in the checker | **a finding (2-1)** |
| L19 | A hashed name with an extension | stated at 118 (`RESEAR~1.md` carried); no harm (not under the prefix) |
| L20 | `~0` not read; `~12` read | stated at 109 "`RESEAR~12`" and 118 "`RESEAR~0/x`" |
| L21 | The 65th gzip place | stated at 350: "the 65th and later are not read" |
| L22 | A fourth layer | stated at 353: "a fourth layer is not read" |
| L23 | A cut member followed by other bytes | **withdrawn**: `gzcut.py` shows zlib does not raise and the partial data is read (run 1's case was too small to show anything) |
| L24 | A member corrupted in its middle | **a finding (2-6)** |
| L25 | One member read at each place | stated at 349: "one member read at each" |
| L26 | zlib outside a PDF | stated at 355: "other compressed forms" |
| L27 | zip, docx | stated at 355: "zip" |
| L28 | ASCIIHex stream; PDF hex string | stream stated at 355 "(ASCIIHex, ASCII85, LZW"; hex string **a finding (2-7)** |
| L29 | `stream\r` (CR alone) | a finding (Group 2, minor: the PDF standard forbids CR alone there) |
| L30 | `%PDF-` must be in the blob | stated at 351: "a blob that holds `%PDF-` anywhere" |
| L31 | Layers in blobs only | stated at 354: "It does this only in blobs, not in messages or headers" |
| L32 | Bomb, no size bound | **a finding (2-8)** |
| L33 | The survey reads reachable objects only | stated at 324: "G6 also reads objects no branch reaches, which the survey does not" |
| L34 | Eye-only kinds stop nothing | stated at 325–327: "are in no guard … stops nothing" |
| L35 | (tree names) | no limit; dropped |
| L36 | G3 and G6 do not decompress | stated at 323–324: "the survey also reads inside gzip data and PDF streams of blobs (below), which G6 does not" |
| L37 | Split by a byte other than NUL | stated at 347: "split by any byte other than NUL" |
| L38 | Kill or crash after the push step | stated at 164–166: "If runall is killed or crashes after the push step and before that" |
| L39 | Exception inside `push_steps` after the bundle | **a finding (2-15)** |
| L40 | `take_back`'s own failure | stated at 164–166 (a crash) |
| L41 | A step that exits 0 wrongly | stated at 162: "`runall.py` exits 0 only when every step did what it must" (a step's own exit is trusted) |
| L42 | The bundle changed after the second hash | stated at 191–192: "nothing holds it between the last of these and the push" |
| L43 | The line does not push | stated at 198: "The push itself is the lead's" |
| L44 | The desktop's `tool/` trusted | **a finding (2-12)** |
| L45 | The desktop's `private.bundle` | stated at 210–211: "nor that `work/private.bundle` on the desktop is the one the run on aibox read" |
| L46 | A crash in `check_bundle` exits 5 | stated at 61: "5 a crash" |
| L47 | The Windows clone removal is untested | stated at 185–186: "no test holds it" |
| L48 | Record value spaces; CR line ends | **a finding (2-13)** for the trailing space; CR line ends harmless |
| L49 | `all_hold` and `\x85` | **a finding (2-13)**, harmless |
| L50 | A made record writes branch and expect unmasked | a finding (Group 2, trivial: they are the lead's arguments) |
| L51 | = L11 | as L11 |
| L52 | `--run-one` with four arguments | stated at 56 (three arguments; no more is said) |
| L53 | old == new counted missed | a finding (Group 2, trivial) |

### Forms against places (run 1, `forms.txt`, 245 lines; 39 forms × 5 places plus 4 UTF forms plus 24 layer cases; script `work\forms_table.py`)

| Form | Places | Result |
|---|---|---|
| `x_C--Users-zoe`, `x.C__Users_zoe`, `-C--Users-zoe` | 5 each | the rewrite stops (forbid 3) |
| `9C--Users-zoe`, `xC--Users-zoe` | 5 | pass (stated 266–267) |
| `C-_Users-zoe`, `C_-Users-zoe` | 5 | **pass, not stated (2-3)** |
| `C___Users_zoe`, `C_Users_zoe` | 5 | pass (stated 292) |
| owner's forms (glued, three underscores, mixed, letter before, `-home--logan`) | 5 each | the rewrite stops, or the string is replaced (`C--Users-logan-`) |
| `-home--zoe`, `-_-`, `__`, a digit name, `-Users--zoe` | 5 | G6 fails, survey 4 |
| `//home//zoe`, `\\\\`, `file:///` URI | 4 (blob, message) | G6 fails, survey 4. The path place uses `_s_` for slashes, which cannot be in a name, so that place is no test |
| `%2Fhome/zoe`, `%252Fhome` | 5 | pass (stated 290–291) |
| `&sol;home&sol;zoe` | 5 | pass (stated 290, "an escape of another kind") |
| name with `_ . space %2d %5F` or hyphen left out | 5 | G6 fails, survey 4 |
| name with `-` | 5 | replaced, or the rewrite stops on the path |
| name with `--`, `&#45;`, `\x2d`, base64 | 5 | pass (stated 26, 346) |
| **name with an en dash** | 5 | **pass, not stated (2-4)** |
| **name cut to 6 plus `~1`** | 5 | **pass, not stated (2-5)** |
| name `_` UTF-16LE; `%2D` UTF-16BE; home UTF-32LE | blob | G6 fails, survey 4 |
| glued drive UTF-16LE | blob | the rewrite stops |
| UTF-16 in gzip; gzip², gzip³; gzip³ with UTF-16; cut 8 bytes from the end; 64th header; PDF not at 0; PDF after 1 MiB; PDF in gzip²; name in gzip; name UTF-16 in gzip² | blob | survey 4 (check holds, as stated) |
| four deep; 65th header; zip; bzip2; ASCIIHex | blob | pass (stated 353, 350, 355) |
| gzip cut in its data (3 variants) | blob | pass, **but my case was 67 bytes of which half is the header**; `gzcut.py` shows a real cut member is read: no finding |
| **gzip with one byte corrupted** | blob | **pass (2-6)** |
| **PDF hex string** | blob | **pass (2-7)** |
| PDF `stream\r` | blob | pass (L29, minor) |
| zlib with no PDF | blob | pass (stated 355) |

Ref names and nested paths were not reached: the section crashed at the nested-path cases (git refused a commit, after 3869 s).

### Ways a push step ends (run 1, `push.txt`, aibox)

| Case | Result |
|---|---|
| A made-up push | exit 0, record `made`, 7 lines |
| A later step `incremental` failing | runall 4, bundle removed, record `stopped`, reason names the step |
| A later `survey` step failing | runall 4, no bundle |
| A second push | the first token refused (6), the second accepted (0) |
| Bare push of the real `main` (`barepush.txt`) | token 9b4d46ade2fecc68; setup 0; push exit 1; runall 4; G4 alone FAIL "tip tree f1b510605ad3 is not e46a4909e14e; 34 paths differ"; survey-source stopping 46; survey-public 0; tips b3d37823ac2a twice "the same"; record `stopped`, no bundle. Matches the writer's figures |

### verify-push variants (aibox, `push.txt`; two on Windows)

| Variant | Exit |
|---|---|
| base; CRLF, CR-only, reordered, or no-final-newline record; CRLF `tips.txt` | 0 |
| each of the 7 keys missing, twice, or with an empty value | 6 each (21 rows) |
| trailing space on token, branch, expect, sha, ref or tip | 6 each |
| trailing space on `run-started` | **0 (2-13)** |
| empty record, `made` twice, `made ` with a space, unknown line, blank last line, `made` not first, `\x85` line, `stopped` | 6 |
| `tips.txt`: missing, empty, extra line, blank, swapped, DIFFERENT, not ASCII | 6 (not ASCII is worded "no tips.txt") |
| bundle missing; one byte appended | 6 |
| another token; another branch; another expect; expect `refs/heads/main` | 6 |
| upper-case token | 7 |
| run from `build/`; machine file removed | 2 |
| private bundle removed | 6 |
| `check.py` faked to print all-hold | 6 (the survey caught it) |
| **`survey.py` faked to exit 0** | **0 (2-12)** |
| survey-only bundle: gzip `/home/zoe`, gzip name | 6 |
| survey-only bundle: fourth layer, zip (stated) | 0 |
| **Windows**: base, token cbdbf3e37db8f6fa | **0**, 2.18 s real |
| **Windows**: expect `refs/heads/main` | **6** |

### Exit codes and the command line (run 1, `cli.txt`; 103 rows, summarised by script per kind)

| Script | Option twice, abbreviated, unknown, extra, missing value, required missing | `-h` or `--help` | `-h` as a value | `--opt=-h` | Missing or ordinary error |
|---|---|---|---|---|---|
| rewrite | 7 ×6 | 0 | 7 | 3 or 5; `--out=-h` a crash (5, traceback) | rules missing 5 (type only); not a repository 3; branch 3; out exists 3 |
| check | 7 ×6 | 0 | 7 | 3 (traceback) or 7 | machine file missing or a directory 2; **refused, path shown (2-9)**; orig not a repository **3 traceback (2-11)**; new branch missing 1 |
| survey | 7 ×6 | 0 | 7 | 5 (traceback) or 0 | machine file 2; **path shown**; **branch not there 5 traceback** |
| runall | unknown step, push with one argument, `--keep` twice, step twice, bad token, upper token, 3 or 5 arguments: 7 | `-h` anywhere 0 | – | – | – |
| breaks | `--run-one` short 7; `-h`, twice, abbreviated, extra 7 | – | – | – | missing file 2; **object or short lists 1, traceback (2-10)**; list of strings 2 |

### The environment (run 1, `env.txt`)

A child process sees exactly 14 keys:

| Group | Keys |
|---|---|
| Kept from the caller (7) | PATH, SYSTEMROOT, COMSPEC, PATHEXT, TMPDIR, TEMP, TMP |
| Fixed (3) | HOME=/nonexistent-pubhist-home, LC_ALL=C, LANG=C |
| `GIT_` set by the scripts (4) | GIT_NO_REPLACE_OBJECTS=1, GIT_CONFIG_NOSYSTEM=1, GIT_CONFIG_GLOBAL=/dev/null, GIT_TERMINAL_PROMPT=0 |

The caller's GIT_DIR, LD_PRELOAD and the rest were gone. This matches README 66–71 and the test's docstring (7 + 3 + 4).

### The four lists: the test's cases set beside the code's own list

| List | Code | Test | Gap |
|---|---|---|---|
| Environment | 14 keys (`machinefile`) | 7 kept, 3 fixed, 4 GIT (docstring and assertions) | none |
| Record lines | `RECORD_KEYS`, 7 | `keys` equal to the 7, each twice and missing, plus 3 = 17 cases, asserted `3 + 2 * 7` | none (a trailing space on a value is not a case) |
| Forbid cases (pattern 3, at `test_pubhist.py:2076–2085`) | lookbehind `[a-z0-9]`; `-+` or `__`; any user | 10 cases: letter before (False), `x_` (True), one, two, three dashes, one, two, three underscores, a digit name | **no digit-before-drive case (X2 missed)** |
| Escaped groups (users-escaped, 1796–1810) | `%2f %5c &#0*47; &#0*92; &#x0*2f; &#x0*5c; \u002f \u005c \x2f \x5c`, then `[a-z0-9]` | `%5C %2F %2f`, `&#92;`, `&#047;`, `&#0092;`, `&#x002f;`, `&#x05C;`, `&#x5c;`/`&#x2F;`, `\u005c`, `\u002f`, `\x5c`, `\x2f`; 5 negative cases | **no `&#47;` without a zero (X1)**; **no name beginning with a digit (X4)** |

### Test loops (`work\loops.txt`, made by script: 114 loops in all)

**31 MARKED, over the round's changed tests or lists:**

| Test | Line | Iterates over | Case |
|---|---|---|---|
| test_stop_on_header | 432, 422 | cases, text | read |
| test_written_under_drop_refused | 622, 649 | WRITTEN_UNDER_DROP, NOT_WRITTEN_UNDER_DROP | thin at the seven-character bound (2-1) |
| test_blobs_get_takes_blobs_only | 701 | 4 tuples | read |
| test_masker_other_spellings | 903 | spellings | read |
| test_crash_before_name | 1028 | tuples | read |
| test_command_line_errors | 1063 | CLI_CASES | read |
| test_environment_built_from_its_list | 1153, 1171 | config homes, sorted keys | full |
| test_forbidden_pattern_stops_the_rewrite | 1619 | cases | read |
| test_dashed_forms | 1673, 1683 | owner, other | read |
| test_g6_each_pattern | 2120 | SWEEP_CASES | thin (X1, X4) |
| test_rules_forbid_forms | 2135, 2137 | RULES_FORBID_CASES | thin (X2) |
| survey find and stop tests | 2233, 2295, 2301 | SWEEP_CASES | read |
| test_survey_layers_each_member | 2366, 2372, 2374 | cases, finds | 14 cases; W7, W9, W11, W12 missed |
| test_verify_push_g4_against_the_named_ref | 2518, 2519 | lines, six guards | read |
| test_later_step_failing_takes_the_bundle_back | 2594 | rec | W18, W19 missed |
| test_verify_push_record_lines | 2617, 2624, 2625, 2627, 2629, 2642 | good, keys, cases | full |

**83 unmarked, counted by script per kind:**

| Kind | Count |
|---|---|
| `finds` | 15 |
| git output | 14 |
| fixed tuples | 13 |
| enumerate | 10 |
| `rows` | 6 |
| `names` | 3 |
| two each (`forms`, `texts`, `STOPPING+EYE`, `rec`) | 8 |
| one each | 14 |

These iterate over test output or fixed literals, not over the code's lists.

### Breaks

| Set | Caught by the test's own assertion | Caught only through a helper or an error | Missed | Of |
|---|---|---|---|---|
| Harness, all of them (run 2, about 20 min at a load of 3.5–4.5) | 369 | 0 | 0 | 369 |
| Last verifier's O1–O4, O6–O9, O12, O14–O16, made again | 12 | 0 | 0 | 12 |
| My W1–W26 | 12 | 0 | 14 | 26 |
| My X1–X5 | 1 | 0 | 4 | 5 |

- Missed: W1, W2, W3, W4, W7, W9, W11, W12, W14, W15, W17, W18, W19, W20 and X1–X4.
- Caught: W5, W6, W8, W10, W13, W16, W21–W26 and X5.
- Of the round's own changed lines, the harness's breaks cover W-like places in the 18 changed tests. Their 369 includes at least the eight new ones the round names (all caught).

Tests: "Ran 138 tests in 140.700s", OK, at a load of about 4.3 (run 2).

### My own search of the real rewrites (`search.txt`; my own patterns and layers: gzip, zlib, zip, bz2, xz, base64, PDF hex16; nothing taken from the tools)

| Branch | Tip | Commits | Objects | research/ outside the keep list | Whole name, any spelling | First six characters | User path | Owner or AppData |
|---|---|---|---|---|---|---|---|---|
| main | b3d37823ac2a | 32 | 510 | 0 | 0 | 4 objects | `/home/anton` in a third-party spice file (in ALLOWED) | 0 |
| seam-5 | 250ea562533b | 170 | 2028 | 0 | 0 | 35 (+4 commits) | the same | 0 |
| public-prep | 9a98a0e53b59 | 146 | 1796 | 0 | 0 | 34 (+4 commits) | the same | 0 |

The three tips match the writer's.

### Figures in the changed README lines (`work\figures.txt`: 68 changed lines, 97 figures; each redone against the code)

| README line | Figure | Source | Redone |
|---|---|---|---|
| 19, 56, 63, 186 | exit 7 | `machinefile.Parser`, breaks, runall | 7 (`cli.txt`) ✓ |
| 22, 29, 146, 324 ×2 | G6 | check.py | ✓ |
| 23 | "all three" | the masker, G6 (check:505), the survey all use `spelling()` | 3 ✓ |
| 24 | `%2D`, `%5F` | OTHER_SPELLINGS | ✓ |
| 26 | "two bytes"; `&#45;`; `\x2d` | the test and run 1 | not found ✓ |
| 28, 36, 112 | G3; exit 3 | rewrite | ✓ |
| 34 | 4 | NAME_MIN | ✓ |
| **34** | **16** | **NAME_MAX = 15** | **✗ (1-1)** |
| 53 | "exactly once" | `src.count(old) != 1` | ✓ |
| 54 | 0 / 1 / 2 | breaks main | ✓, but an object file gives 1 (2-10) |
| 56 | "three arguments" | `--run-one` check | ✓ |
| 61 | 5 crash; 6 verify-push | runall | ✓ |
| 110–111 | one or two; four hex; "more than six"; `RE1A2B~1` | HASHED_NAME, `> 6` | ✓ |
| 118 | `RESEAR~0`, `RE1A2G~1`, `RE1A2B3~1` ("seven before the tilde"), `XE1A2B~1` | regex | ✓ |
| 146 | UTF-16 | survey's less-NULs | ✓ |
| 153, 154, 181, 206, 408 | "seven" | G1–G7 | 7 ✓ |
| 153, 162, 165, 166, 181, 183 | exit 0 | all_hold, runall | ✓ |
| 155 | "step 3" | verify-push is step 3 | ✓ |
| 163 | exit 4 | take_back | 4 ✓ (run 1) |
| 181 | "step 2.4" | the check step | ✓ |
| 182, 184 | exit 6 | check_bundle, second hash | ✓ (W3 untested) |
| 184, 191, 193 | SHA-256 | sha256_file | ✓ |
| 185 | "the two clones" | priv and pub | 2 ✓ |
| 186 | "run once … sixth round" | the writer's history | not redone; run again by me twice this round, on Windows |
| 192 | "more than once" | hash, clone, verify, hash | ✓ |
| 270 | "one or more" | `[-_]+` | ✓ |
| 349 | 1f 8b 08; "first 64"; "one member" | GZIP_MAX = 64 | ✓ |
| 350 | 65th | `[:64]` | ✓ (run 1) |
| 352 | UTF-16 | layers | ✓ |
| 353 | "three layers"; fourth | LAYER_DEPTH = 3 | ✓ (run 1) |
| 355 | ASCII85; bzip2 | the code reads neither | ✓ |
| 383 | "two names" | – | ✓ |
| 409 | "step 3" | – | ✓ |

### Limits of the before README found again in the new one (`work\oldlimits.txt`)

- 153 limit clauses; 140 word for word; 13 changed, read by hand.
- Bad among the 13:
  - before 22, the figure 15 made 16 (1-1);
  - before 20, "a space" dropped (2-16, void).
- The `.gitmodules` clause (1-2) holds no limit word and was found from the diff.
- The other 11 are widened or moved: before 17, 46, 99, 142, 157, 161, 232, 242, 286, 311 and 314.

### The writer's table rows (`work\rows.txt`, 105 rows; quotes checked by `work\cited.py`: 60 quotes, 59 at their line)

| Rows | Verdict |
|---|---|
| K1–K8, K10–K24 | the quote is at the line cited |
| K9 "stated, 350–351" | at the line, but the sentence is not wholly true (2-6) |
| K15(a) "79" | **at 81–82 (2-14)** |
| L1–L59 rows | at their lines; L40, L51 and L54 have no row in the saved report; row 302 says "[a part taken out of this copy by the lead]" (data, quoted) |
| Forms table rows 113–115 | the name's spellings and the survey layers ✓ by run 1; "truncated member … each found" ✓ (gzcut) |
| Figures claim "64 changed or added lines, 71 figures" | mine is 68 and 97, against `before\` rather than run 17's README: another base, not redone |

### Sentences of the writer's report that say what the tools cannot do

All are found in the README by their words (cited.txt), except:
- K15(a)'s line number (2-14);
- K9, whose sentence is not wholly true (2-6).

### Functions probed

| Function | Inputs |
|---|---|
| `all_hold` | 13 output shapes × exit 0 and 1 |
| `short_for` and `_same` | drop names of 6, 7 and 8 characters × 5 short forms |
| `header_faults` and fast-export | 9 headers (UTF-16, NUL, encoding, email) |
| `machinefile` env | the caller's env as received |
| `Parser` and `breaks` main | 103 command lines |
| `push_steps`, `take_back` | made-up runs; incremental and survey failing |
| `verify_push` and `check_bundle` | 62 variants on aibox, 2 on Windows |
| `survey.layers` | 24 cases, plus `gzcut.py` on the desktop |
| SWEEP, forbid and spelling | 39 forms × 5 places, plus 4 UTF forms |

## The eight points

1. **Forms and places.** The tables above give every form at a blob's middle, start and end, in a path and in a message.
   - Not reached: ref names and nested paths, because of a crash in my probe (git refused the commit).
   - From my own list of other ways to the same harm, four get through unstated: mixed separators, the en dash, the 8.3 cut, and the PDF hex string.
   - At the edges of the patterns: GZIP_MAX 64 is read and 65 is not; layer 3 is read and layer 4 is not; the 8.3 bound is not the same in the two scripts.
2. **The desktop step.**
   - G4 is held against the named ref.
   - The survey runs at verify-push and stops it.
   - Each step's ending is in the push table.
   - The all-hold rule needs exit 0.
   - The bundle is read by hash, header, clone, verify and hash again.
   - Record and `tips.txt` variants are all in the tables.
   - The bare push of the real `main` stopped at G4 alone and made no bundle.
3. **verify-push on the desktop (Windows).** Run twice on the made-up bundle: 0 for the right arguments, 6 for another ref, 2.2 s each. The removal of the clones on Windows was read and not tested.
4. **Exit codes.** See the table. Three ordinary errors give tracebacks (2-11), and a breaks file of the wrong shape gives exit 1 (2-10).
5. **What each search reads.**
   - **G3:** every object, raw and less its NULs.
   - **G6:** every object, plus headers, messages, tree names and full paths, raw and less NULs.
   - **The survey:** reachable blobs through `layers()`, with paths, headers and messages raw and less NULs.
   - **The rewrite's stop:** kept blobs after the replacements, full paths, messages and headers.
6. **Can the tests fail?**
   - The tests pass and all 369 breaks are caught.
   - The last verifier's 12 breaks, made again, are all caught.
   - 18 of my 31 breaks are missed. Those misses are 2-1 and 2-2.
7. **My own search** found no private path and no whole name. It found six-character hits for the lead's eye (2-5).
8. **Is the text true?**
   - Two Group 1 faults: 1-1 and 1-2.
   - Sentences not wholly true: 2-1 (line 109), 2-6 (350–351) and 2-10 (55–56).
   - One citation is off by three lines (2-14).

## What I did not check

- A `.gitmodules` link from an old history, and whether `fsck` refuses it: my probe could not make one.
- Ref names and nested paths as forms: the probe crashed first.
- A decompression bomb: read only, not run.
- The removal of the clones on Windows: read only.
- Desktop timing of a real-size bundle.
- Whether the six-character hits of 2-5 are the name: places only.
- The writer's figure counts against their own base.
- The rule's choice of `research/` itself.

The outputs are kept in two places:
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WPH7\work\a\build\` (run 1)
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WPH7\work\b\build\wph7\` (run 2)

My scripts and their outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WPH7\work\`.
