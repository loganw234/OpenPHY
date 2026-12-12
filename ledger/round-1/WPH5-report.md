Saved by the lead from WPH5's last message of 2026-12-11 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WPH5 is the verifier of the tools for the public history
after their fifth round (the nine files of tool/), on a copy the lead had planted errors in. The key to the
plants is key-WPH5.md (its hash stood in lead.md before the planting); the score is in lead.md. The
report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WPH5 report: the tools for the public history, fifth round

From the lead's brief of 2026-12-11. Times are from `date`. I made two runs on aibox through the start gate under the name WPH5, both on today's code (`work\a\tool` and `work\b\tool` are byte for byte `tree\tool`):
- **Run A1**, booking B1281: 02:21:17 to 02:44:12. It ran `envdump`, then `runall.py push main refs/heads/main tests breaks survey dry-seam-5 dry-public-prep incremental`. Load at its start was 10.34 9.89 9.89 on 12 processors.
- **Run B1**, booking B1293: 02:44:23 to 02:48:49. It ran my probes on made-up histories (`wph5/probe.py`), my own search of the three real branches after rewriting (`wph5/search.py`), and 28 breaks (`wph5/mybreaks.py`). I did not measure the load.

Both bookings were released when their runs ended. Two desk-only forks of mine built the README, figure and members tables with short scripts. `tree\` and `before\` are unchanged.

## Findings, most serious first

1. **`verify-push` accepts a record that has no `run-token` line, whatever token it is given.**
   - The code is `runall.py:431`: `if rec.get("run-token", token) != token:`. When the line is missing, the default is the token given, so the comparison passes.
   - Run B1 (`build\wph5\push.json`): I removed the token line from a good record and gave the never-printed token `fedcba9876543210`. The result was exit 0 and "verify-push: the bundle is this run's".
   - A record with two `run-token` lines is also accepted: the last one wins.
   - README 125 says verify-push stops when "the record's `run-token` is not the token given". No test gives it a record without the line.
   - My break "mend U5" (refuse the missing line) does not make `test_verify_push_stale_runs` fail, so the fix is free.
   - **Effect:** a record in the round-4 format, which has no token, together with its bundle, passes verify-push under any token. That can happen when step 1 (`rm -rf -- build/push`) was skipped or run from another directory and this run failed before its push step. This could let a bundle that was not checked be pushed.
2. **`verify-push` does not tie the bundle to the run beyond text files that anyone can write.**
   - Run B1: I made a bundle of the made-up history's **private, not rewritten** `main` (holding `research/`). I wrote a record and `tips.txt` for it by hand with this run's printed token. verify-push gave exit 0 and "the bundle is this run's".
   - README 136-138 says step 3 "shows that the record and the bundle there are the run's that printed the token". It shows only that the files agree with each other and with a token that was printed on screen.
   - This is a limit that the README states the other way round. It could let an unchecked bundle be pushed if someone, or an agent, edits `build\push`.
3. **G6, the survey and G3 all pass the dashed home forms `-home-<user>-` and `-Users-<user>-`, and the README does not name them.**
   - Claude Code writes these forms for its project folders on Linux and macOS, as in `~/.claude/projects/-home-logan-src-OpenPHY/`.
   - Run B1 (`p1.json`): each of these gave rewrite 0, "check: all seven hold", survey exit 0, and the text was still present in the rewritten repository:
     - `-home-logan-src` and `-home-zoe-` in a blob;
     - `-Users-logan-src` in a blob;
     - a directory named `-home-logan-src/`;
     - a directory named `-Users-logan-src/`.
   - The single-dash drive form `C-Users-logan-src` passes the same way.
   - README 190 names only `C--Users-<name>`.
   - This is the "a form that an ordinary tool writes, that neither G6 nor the survey finds and that the README does not name" that the brief asks for. **It could let something private through.** Today it does not: my own search of the three rewritten branches found no dashed form (finding 0 rows of my `-(home|users)-NAME-` pattern).
4. **A limit the old README stated was removed although it is still true.**
   - `before\tool\README.md` 213-214: "two names that differ only in case". A script finds this phrase nowhere in `tree\tool\README.md`.
   - The sentence at 272-276 now lists only names "where they do not lead under a dropped path".
   - The code still carries names that differ only in case anywhere outside `research/`: `rewrite.py:91-127` and `check.py:180-213` look only at the drop prefix.
   - This makes the text untrue. A Windows or macOS checkout of such a pair loses one file.
5. **README 32 gives the wrong crash code for `check.py`.** It says "5 a crash". The code (`check.py:687`) and its docstring say 3. Run B1 "check crash: orig missing" gave exit 3 with "RuntimeError: /nonexistent is not a git repository". The round changed this sentence; the old README had 3. Text only.
6. **"A command-line error is exit 7 in every script" (README 15) is not true.**
   - `breaks.py --frob` gives exit 2; README 3 counts breaks.py among the six scripts.
   - `--help` and `-h` give exit 0 in rewrite, check and survey.
   - An option given twice is no error: `rewrite --source /nonexistent --source SRC` ran and exited 0 on the second value.
   - `runall.py --help` gives 7.
   - Run B1, `exit.json`. Text only.
7. **The report's seven steps fail at step 7 as written.**
   - `git bundle verify build/push/public.bundle`, run in a run directory that is not a git repository, gives "error: need a repository to verify a bundle", exit 1 (run B1, git 2.43.0). Inside `public.git` it gives 0.
   - A mirror clone of the bundle has the one ref `refs/heads/main` and only the kept research files, but its HEAD names `refs/heads/master`, which does not exist.
   - The steps also do not say that the ref of the verified public tree must be in `work\private.bundle`: G4 resolves REV in the private clone (`runall.py:392`).
   - None of this lets anything through; it is missing from the text.
8. **Smaller text errors.**
   - README 84 says "its six"; the code takes one to six (`^(.{1,6})~`), as the writer's own figures table says.
   - README 240 says every form is "a case of `RULES_FORBID_CASES`", but there is no other-drive case there. Rules pattern #1 holds only `c`, so `/d/Users/logan/` is not forbidden by the rules (G6 finds it).
   - README 227 and 247: the survey looks "inside gzip data" only when the blob begins with gzip. Gzip at byte 4 passed check and survey in run B1.
   - README 130 says "16 hex digits"; upper case is refused too.
   - The PH5 report puts SURVEY_CASES at "t1593–t1678"; they are at t1611–1678.
9. **Gaps in the tests: six of my 28 breaks were missed.**
   - M2: `XDG_CONFIG_HOME` and `LD_PRELOAD` kept for git.
   - M3: `HOME` kept from the caller.
   - U3: a failed `git bundle create` lets the push go on.
   - R1: `Blobs.get` takes any object type.
   - C1: a header continuation line dropped in `parse_commit` (it cannot be reached, since the rewrite refuses such commits).
   - Mend U5: the missing-token mend, which should pass.
   - Of the members of the code's own lists (fork's members table, below):
     - `\n \r \v \f` of the `\s` in the excluded class have no case in four patterns;
     - runs of 5 and 6 separators have no case;
     - the rules' other-drive forms have no case;
     - 8.3 names with 1-5 characters before the tilde, links, gitlinks and earlier-only names have no case in `test_written_under_drop_refused`.
     
     My run B1 shows that the code handles all the names in that last item (finding 10).

**My answer: no, I would not let these tools rewrite the real `main` for publication as they stand. First:**
- `verify-push` must refuse a record with no `run-token` line or with more than one;
- G6 and the survey must find the dashed `-home-<user>-` and `-Users-<user>-` forms (and the single-dash drive form);
- the case-collision limit must be stated again;
- README 32 and README 15 must be corrected, and so must step 7 of the push.

The rewrite of today's `main` itself would publish nothing private that I could find.

## Tables of "Limits first"

### My list (`work\my-limits.md`, 02:23) against the README

| # | Limit (from the code) | Ends |
|---|---|---|
| L1 | G6 and G3 do not inflate compressed blobs | stated at README 245-247: "A string in another encoding (UTF-7, a JSON `\u` escape, an HTML entity, percent-escaped, base64, compressed; …) … is not found by the checker." |
| L2 | The survey inflates only gzip at offset 0 and PDF Flate | stated in part at 247-249: "nothing looks inside images, fonts or other compressed forms." **A finding** for gzip not at offset 0 (finding 8). |
| L3 | Base64, hex and similar encodings are not found | stated at 245, as L1 |
| L4 | A separator written as `%5C`, full-width or `&#92;` | stated at 204-205: "a separator written another way: `%5C`, a full-width backslash (U+FF3C), `&#92;`" |
| L5 | Dashed `-home-NAME-` and `-Users-NAME-` | **a finding** (finding 3) |
| L6 | User folders under other names (`/root`, localised names) | stated at 205-206: "a WSL path to a user folder that is not under `home`, such as `\\wsl$\<distribution>\root`; a user folder under another name, `Dokumente und Einstellungen`" |
| L7 | The machine name split by another byte, or across lines | stated at 246-247: "split across lines, or split by any byte other than NUL (a soft hyphen, a zero-width space) is not found by the checker" |
| L8 | ALLOWED lets through any hit of its pattern | stated at 286-287: "ALLOWED is by path and pattern, not by content: whatever that pattern finds in a blob all of whose paths are listed passes G6 and the survey" |
| L9 | Only the four literal home strings are replaced | stated at 235-240: "a spelling they do not name (…) is not replaced … it is not mended by rewriting" |
| L10 | Headers are never rewritten | stated at 264-265: "(headers are never rewritten)" |
| L11 | Signatures are not carried | stated at 290: "Signed commits and tags are not carried" |
| L12 | One branch, no tags | stated at 291: "takes one branch, no tags and no notes" |
| L13 | git's own reading is trusted | stated at 292-295: "a fault in git's own reading … is not seen by the checker. `git fsck --full` is git's own reading too" |
| L14 | `PATH`, `TMPDIR`, `TEMP` and `TMP` are kept | stated at 46-47 ("`PATH`, `SYSTEMROOT`, `COMSPEC`, `PATHEXT`, `TMPDIR`, `TEMP` and `TMP` as the caller has them") and 292-293 |
| L15 | A repository's own config is still read by git | **a finding** (text only): 50 says only "no system or user config is read"; nothing says the source's or original's own config is read. |
| L16 | Harmless `GIT_` variables are accepted but not passed on | stated at 50-51: "No `GIT_` variable of the caller's reaches git." |
| L17 | Python's upper case is used, not NTFS's table; 8.3 names of one shape only | stated at 278-280: "an NTFS upper-case table that folds a character Python's upper case does not, an 8.3 name of another shape … is not taken into account." |
| L18 | Names are read on the named branch only | stated at 310-311: "The survey, the rewrite and G7 cover the branch or branches named" |
| L19 | A kept path is kept byte for byte only | stated at 72-73: "A kept path (`keep`) is kept only when it is byte for byte a path of the keep list" |
| L20 | A file or link named `research` (no slash) is carried | **a finding** (text only, not private): 88 names `research.md` and others, not `research` itself |
| L21 | Replacements are made in UTF-8 blobs only | stated at 260: "A replacement is made only in a blob that decodes as UTF-8." |
| L22 | The masker misses the name split by another byte | **a finding** (low): not stated for masking. Outputs stay on the desktop. |
| L23 | verify-push accepts a record with no token line | **a finding** (finding 1) |
| L24 | verify-push does not run `git bundle verify` | stated at 301: "`git bundle verify` is the lead's." |
| L25 | A hand-written record with a seen token passes | **a finding** (finding 2): 136-138 states the opposite |
| L26 | The desktop keeps an older `build\push` | stated at 135-136: "On the desktop: an older `build\push\` would stay" |
| L27 | G4 trusts the tree it is given | stated at 180-181: "It does not hold: anything about earlier trees; that the named tree is the right one." |
| L28 | Eye-only kinds stop nothing | stated at 229-231: "a find of those is seen only if the lead reads the survey's table, and stops nothing." |
| L29 | Other key shapes are not found | stated at 207: "a key of another service or prefix" |
| L30 | Paths of unreached trees are not composed in full | covered by G5 at 184: "every object in the repository is reached by the ref" |
| L31 | G7 compares object ids only | stated at 214-215: "a dropped file edited after it was copied to a kept path (another blob), or part of it pasted into a kept file" |
| L32 | A message with a NUL stops the rewrite | stated at 263-264: "or a message holding a NUL byte at all" |
| L33 | The survey shares G6's SWEEP | stated at 224-226: "The survey's stopping patterns are G6's own, read from `check.py`" |

### The writer's table of limits (fork1, every line number checked by `work\fork1\lines.py` and `quotes.py`)
- **F1:** all 13 breaks and their tests sit at the lines the report gives. Run A1 shows each caught by its own assertion. I made five of them again in run B1 (G6 ALLOWED, verify-push token, fsck, the repeated header, the PDF layer) and each was caught.
- **F2, F3, F4, F8, F9, F10 and the "Added" rows:** the mends are where the report says.
- **F5:** only partly mended (finding 1).
- **F6:** the stated words are found at README 294-295, word for word as the report quotes them. They say as much as WPH3 asked.
- **F7:** README 186 "SWEEP, 14 patterns"; `len(SWEEP)` = 14.
- **F11:** only partly mended (finding 6).
- **F12:** holds except the SURVEY_CASES line range.
- **"Forms G6 does not name":** found at 203-207 and true of the code. It omits the dashed forms (finding 3).
- **"How far a checkout's reading is copied":** found at 278-280.
- **"PATH is kept":** found at 292-293.

### Limits the round-4 README stated
fork1's script took 61 fragments from `before\tool\README.md` and looked for each in the new README:
- 57 are found word for word.
- 3 are reworded with as much or more: B2 is now 59-60, B16 is now 204, B29 is now 236-237.
- 1 is gone and still true: B42, "two names that differ only in case" (finding 4).

### Figures (fork1 redid each from the code; the runs confirm the run figures)
- **As written:**
  - 4 to 15 characters;
  - 7 variables kept, 4 `GIT_` variables set, 9 harmless, 9 refused by name;
  - 14 patterns;
  - `{2,}` before a UNC host; `{10,}` for gh tokens; `{16,}` for `sk-`; exactly 16 for AKIA and ASIA; `{20,}` for key assignments; `[:60]`;
  - 16 hex digits (`urandom(8)`);
  - git 2.43.0 (A1 `setup.txt`);
  - 121 tests ("Ran 121 tests … OK", A1);
  - 281 / 0 / 0 (A1, "breaks: 281 caught, 0 caught only through a helper or an error, 0 missed, of 281"), with 112 named tests passing unbroken (A1);
  - 278 = 193 + 68 + 17 cases;
  - tips b3d37823ac2a twice;
  - 34 paths at G4 (A1);
  - 177 commits and 50 stopping finds in the eye-only survey (A1 `survey/summary.json`);
  - seam-5 250ea562533b, 170 commits; public-prep 9a98a0e53b59, 146 commits; incremental 32 of 32 (A1);
  - the exit codes of rewrite, survey and runall.
- **Wrong:** check's crash code (README 32 says 5, the code gives 3); "exit 7 in every script"; "its six".

## The ten points

**1. Something still in the history, and a checker that says "all seven hold" (run B1, `p1.json`; 42 forms).**

| Form | Outcome |
|---|---|
| `C--Users-logan-`, `/mnt/c/Users/logan/`, the machine name (plain, lower case, `.lan`, in `\\NAME\c$`) | Taken out by the rewrite |
| The machine name in UTF-16LE, the machine name in a file's name | Stopped by the rewrite (exit 3) |
| `c--users-zoe-`, `/home/logan`, `/var/home/logan`, UTF-32LE, `C:\Users\ZOE~1\`, `\\?\C:\Users\zoe`, `C:/Users/logan` with nothing after, mixed separators | G3 and G6 fail, the survey stops |
| `D--Users-zoe-`, `file:///c%3A/Users/logan`, UTF-16BE with a byte-order mark | G6 fails, the survey stops |
| gzip of a user path, gzip of the machine name | Check passes; the survey stops (exit 4) |
| **`-home-logan-`, `-home-zoe-`, `-Users-logan-` (in content and as directory names), `C-Users-logan-`** | **PASSED, not named in the README** |
| `%5C`, full-width backslash, `&#92;`, `\u005c`, base64, zip, gzip at offset 4, split over lines, `\\wsl.localhost\…\root`, the name with a soft hyphen or wrapped at its hyphen, the name in base64, `DOCUME~1` | Passed, and named in the README (except gzip at offset 4 and `DOCUME~1`) |

- **Names (`p2.json`, 38 names, 47 runs).** In every case the two scripts agreed: rewrite exit 3 exactly when check exit 2.
  - Refused (rewrite 3, check 2):
    - 8.3 names with 1 to 6 characters before the tilde (`R~1` to `RESEAR~1`, `resear~1`, `RESEA~10`, `RESE~123`), each as a file;
    - `RESEAR~1/x`, `reſearch/x` and `research\x`, each also as a link, as a gitlink and only in an earlier commit;
    - trailing dot, space and `. .`;
    - `:s` and `::$INDEX_ALLOCATION` streams;
    - U+200D, U+FEFF, U+206A, U+202E.
  - Carried, as the README says: `RESEARC~1`, `RESEAR~1.TXT`, `RESEAR~0`, full-width `ｒ`, `research`, `research.`, `docs/research/x`. Also carried: U+3000, U+2024, NBSP or a tab at the end of a name.
  - Dropped: `Research/x`, `RESEARCH/FINDINGS.md`, `research/FINDINGS.md.`.
- **Headers (`p3.json`).**
  - Stopped by the rewrite: `mergetag`, a second `encoding`, an `x-note` header, a continuation line, the machine name in `encoding`, `C:\Users\zoe` or `/home/logan` in the author, `@NAME.lan` in the author.
  - `encoding /home/zoe` fails G6 and stops the survey.
  - Zones `+1400` and `-0000`, two spaces before `<`, and `<>` are kept byte for byte (all seven hold).
- **Control characters (`p4.json`).** I tried LF, CR, TAB, ESC sequences and bytes that are not UTF-8 in names and in a message. None appeared raw in the rewrite's stop line, in check's output (including G4's list) or in the survey's stdout, `table.txt` and `paths.txt`. The table always has 12 columns, and no line equals "check: all seven hold".
- **fsck:** only read, not run (see point 5).

**2. Exit codes reached (run B1, `exit.json` and `push.json`).**

| Script | Codes reached |
|---|---|
| rewrite | 0; 3 (missing branch, missing source); 5 (rules file a directory); 7 (unknown option, missing value, extra argument); **0 for `--help` and for an option given twice** |
| check | 0; 1; 2 (bad name file); **3 for a crash** (README says 5); 7 (four kinds); **0 for `--help`** |
| survey | 0; 2; 4 (probes); 5 (repository missing; name file missing, shown as "crashed: FileNotFoundError"); 7; **0 for `--help`** |
| runall | 0; 2 (bad name file, also for verify-push); 4; 5 (`steps.txt` a directory); 6; 7 (`--help`, `push --keep`, a bad token) |
| breaks.py | **2** on `--frob` |

- **verify-push:**
  - A wrong-case token, a trailing blank, 15 or 17 digits, an empty token, no token, the token twice and `--keep` before the token each give 7.
  - Another run's token gives 6.
  - Each refusal reason gives 6: no record, empty record, stopped record, no bundle, hash differs, no `tips.txt`, ref line differs.
  - Accepted although they should not be: no token line (finding 1); a second token line; a hand-written record for another bundle (finding 2). Also accepted: a record with an extra `made` line, and a `tips.txt` with other words before the tips and a fourth line.
- **The push on a made-up history** made a bundle whose clone holds only `refs/heads/main`. A second push run into the same directory with a bad REF removed the older bundle. "push … push" in one start fails on its second push.
- **The real `main`** (A1):
  - only G4 fails ("34 paths differ", all under `research/`);
  - G1-G3 and G5-G7 are ok;
  - one "G6 allowed" line (`full_spice_sim.cir`, `/home/anton`);
  - no bundle was made;
  - `record.txt` says `stopped` with run-token 3f7ffbccd928a709, the token printed on the run's first line;
  - tips b3d37823ac2a… twice, "the same".

**3. Environment.**
- Inside the image (A1 `wph5-envdump.txt`), git gets exactly these and nothing else: `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_NO_REPLACE_OBJECTS=1`, `GIT_TERMINAL_PROMPT=0`, `HOME=/nonexistent-pubhist-home`, `LANG=C`, `LC_ALL=C`, `PATH`.
- `git config --list` is empty, although `/etc/gitconfig` holds an lfs filter: the system config is not read.
- The caller had `LD_LIBRARY_PATH`, `PYTHONPATH` and `XDG_*`; none reaches git.
- 53 `GIT_` names were each refused by every script (rewrite 3, check, survey and runall 2), lower and mixed case included. That covers the trace variables, ASKPASS, SSH, the CONFIG_* family, EXEC_PATH, SHALLOW_FILE, REPLACE_REF_BASE and DEFAULT_HASH. No trace file was written.
- The 9 harmless names give 0 and are not passed on.
- Nothing from the bundle can make git run a program on these read-only commands. The tests do not hold the environment, though: breaks M2 and M3 were missed.

**4. Masking.**
- No run output and no file under either `build` holds the name. I masked with my own regex, and the probes use a made-up name.
- A crash before the name is read prints only the type, as in "crashed: IsADirectoryError (its text is not shown …)".
- The masker does not find the name split by another byte (L22).

**5. Replace refs and the source's state (`p5.json`).**
- Loose and packed replace refs, grafts, shallow, alternates and http-alternates: each gave rewrite 3 and check 2, by name.
- With the refusals taken out:
  - the stored object is carried, not the replacement (`GIT_NO_REPLACE_OBJECTS` works), and check holds;
  - grafts and shallow carry 2 commits of 3, and check then fails G1;
  - alternates carry the stored object.
- The same things given by the environment are refused (point 3).

**6. What the rewrite keeps (`p6.json`).** One history held two roots, a merge of the roots, an octopus merge, zones +1400, -0130 and -0000, an existing `Original-commit:` line, a trailer block, an empty message, CRLF, no line end, three trailing newlines, an ISO-8859-1 message with its `encoding` header, mode 755, a link, and a commit left empty by the rules.
- 14 commits in, 14 out.
- My own comparison found no difference in headers, parents, the message less its trailer, or trees.
- Two runs gave the same hashes, and all seven hold.

**7. Can the tests fail?**
- Run A1: 121 tests OK; breaks 281 caught, 0 caught only through a helper or an error, 0 missed, with 112 named tests passing unbroken.
- My breaks (run B1, `mybreaks.txt`): 22 caught, 0 caught only through a helper or an error, 6 missed, of 28. The 11 of the writer's that I made again were all caught.
  - **Caught:** C2-C5, R2-R4, M1, U1, U2, S1.
  - **Missed:** C1, R1, M2, M3, U3, and the U5 mend, which is right to pass.
  - These are 16 breaks of my own (5 in check, 4 in rewrite, 3 in machinefile, 3 in runall, 1 in survey). Each is on lines no harness break touches, by my script `work\overlap.py`; U1's text touches line 437, where a harness break also sits, but it changes line 436 only.
- **The members table** (fork2, `work\fork2\cases.txt`):
  - Counts: SWEEP 193, SURVEY 68, RULES 17. All 278 found-flags agree with the real patterns.
  - The four generated lists give 10 rows each, one per EXCLUDED byte: space, tab, `"`, `'`, `<`, `>`, `|`, `*`, `?`, `:`.
  - Members with no case:
    - `\n \r \v \f` in the excluded class of windows-drive, windows-mount, users-any and docs-settings;
    - runs of 5 and 6 separators (and 3 for windows-mount, home and docs-settings);
    - upper-case `CYGDRIVE`;
    - one or three dashes in windows-dashed;
    - `\s` holding a line end in key-assign;
    - the rules' other drives (`/d/`, `D--`) and `\b` before the rules' drive form.
  - The report's key-ghp summary leaves out the `xghp_` case.
- **The harness:** a break that is not made, or that changes nothing, is counted missed, never caught. An AssertionError raised in the tool itself but reached from the test method would count as "own".

**8. My own search of the real rewritten branches** (`wph5/search.py`; it uses no code from the tool).
- The tips: main b3d37823ac2a, seam-5 250ea562533b, public-prep 9a98a0e53b59. Objects read: 510, 2028 and 1796.
- Machine name, in any case, less its NULs, split by 1-3 other bytes, in hex, base64 or reversed, and inside gzip, bz2, xz, zip members, zlib streams and PNG text chunks: **none**.
- Dashed forms: **none**.
- Key shapes (AWS, GitHub, sk-/sk-ant-, Slack, Google, JWT, PEM, GitLab, Hugging Face, npm, Azure, ssh, keyword assignments): **none**.
- Blobs of a dropped `research/` file, taken from **all** refs of the private clone (34 blobs): **none**.
- Research paths: only the three kept files.
- User-folder forms: only `home/anton` in the allowed file, and false hits on the word `profiles`.
- E-mail addresses other than the owner's: only `noreply@anthropic.com` (Co-Authored-By trailers, in 30, 162 and 139 commits).
- "logan" outside the owner's address: the author name, and in public-prep "Logan W." and the GitHub handle `loganw234`, all public by the owner's word.
- Kept texts name dropped research files by path: `research/plan-review`, `research/survey-1` and `research/survey-2`, in `PLAN.md` and `research/FINDINGS.md`. These are names only; that is for the lead to rule on.
- The repository's own files are HEAD, config, description, `hooks/*.sample` and `info/exclude`; none holds a find.
- **Beyond the earlier verifiers:** inflating zip, bz2, xz and PNG; the name split, hex, base64 or reversed; the dashed forms; dropped blobs from every branch; every file of the bare repository.

**9. The text.** The README sentences the round changed are true of the code except README 15, 32 and 84 and the removed limit. README 205, the line changed after the last run, is true: `[\\/]` matches only 0x5C and 0x2F. Every line number in the report holds what it says, except "t1593–t1678" (fork1 checked each by script).

**10. Other things.**
- `rm -rf -- build/push` run from another directory leaves the old bundle. The token check covers that, but not for a record without a token (finding 1).
- A name with a quote, backslash, LF or bytes that are not UTF-8 is quoted and carried correctly (`p4` and `p6`; G2 holds).
- A commit message shaped like the check's last line does not reach any output line.

## Functions I probed

| Function | Inputs |
|---|---|
| `runall.verify_push` | no token line; two token lines; another bundle with a hand-written record; each refusal; extra lines in `tips.txt` |
| `runall.main` (token) | upper case, a trailing blank, 15 and 17 digits, empty, missing, twice, `--keep` |
| `written_under_drop` / `checkout_alias` | 38 names × shapes (point 1) |
| `header_refusals` | 6 header kinds and 7 author forms |
| `with_trailer` / `message_core` | empty, CRLF, no line end, existing trailer, trailer block, three newlines |
| `machinefile` environment | 53 + 9 variables |
| `Parser` | unknown option, missing value, extra argument, twice, `--help` |
| `oneline` and `safe` | LF, CR, TAB, ESC, bytes that are not UTF-8 |
| `layers` | gzip at 0 and at 4, zip, PDF |
| `source_refusals` / `refusals` | 6 kinds, and each with its refusal taken out |

## What I did not check, and what I only read
- **Not run:** fsck against a second pack, a doubled loose object, a commit-graph or a multi-pack-index (only read); a real desktop `verify-push`; the HFS+ normal forms (only read).
- **Only read, not run by me:** the tests' assertions, the members table and the README tables (by forks, with scripts).
- **Ran:** runs A1 and B1 as above.
