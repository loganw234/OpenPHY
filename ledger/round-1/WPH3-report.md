Saved by the lead from verifier WPH3's last message of 2026-12-11 (saved within minutes of its arrival, at
the time the ledger's entry for it gives), word for word. WPH3 read a copy of the tools for the public history
(the nine files of pubhist tool as their fourth round, PH4, ended) in which the lead had planted errors; the
key to them (key-WPH3.md) was written and hashed in lead.md before the copy was planted, and the lead's
scoring of this report against that key is in lead.md. What it says of the planted lines is true of its
copy, not of the writer's files.
The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WPH3 report: the tools for the public history, fourth round

**What I ran.** Four runs on aibox, each through the start gate.
- **Run 1b** (task bckk4lsnq): the default steps of `runall.py`. Output in `work\b\build\`.
- **Run 2** (task b3tgh40ba): 210 probe cases on made-up histories; `runall.py push main refs/heads/main --keep` with my own search of three rewritten branches; 33 breaks. Output in `work\a\build\` (probe results also copied to `work\run2-probe\`).
- **Run 3** (task bxmf4ozw6): the read-fault probes D00–D05 again, after a fault in my probe. Output in `work\a\build\probe3\`.
- **Run 4** (task bmj4erubl): each break its named test missed, against the whole test file. Output in `work\a\build\fullbreaks.txt`.

The bookings were B1234 and then B1240; both are released. All paths below are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WPH3\`.

## 1. Findings, most serious first

**F1. Thirteen breaks of mine pass the whole test suite. The tools cannot notice when they are broken in these ways.**
- Class: lets something private through / lets an unchecked bundle be pushed (if any of these breaks happened).
- How shown: run 4, `work\a\build\fullbreaks.txt`. Each break was put in a copy of `tool\` and `test_pubhist.py` was run in full. All 13 ended "Ran 100 tests … OK".
- The 13 breaks, each one line changed:
  - `check.py` line 72 area, the ALLOWED loop widened so the allowed file passes every pattern;
  - `check.py`, G4 returns no reason when the named REV is not a tree;
  - `check.py`, G7's exception for the empty blob removed;
  - `machinefile.py`, the refusal message prints the file's content (`%r`);
  - `machinefile.py`, a crash before the name is read prints the exception's text;
  - `runall.py` line 432, verify-push's refs check replaced by `if False`;
  - `runall.py`, a bundle prerequisite allowed;
  - `runall.py` line 401, the push's compare of the bundle's refs removed;
  - `runall.py`, the stop when the source survey fails removed;
  - `rewrite.py`, an empty message given a blank line;
  - `rewrite.py`, a header continuation taken as its own key;
  - `survey.py`, the PDF layer turned off;
  - `survey.py`, other headers not searched.
- Only one of my 14 breaks that its named test missed was caught elsewhere: "G2 trusts a replaced blob", by `test_check_string_left`.
- Three of these matter most:
  - With the ALLOWED break, a key in `full_spice_sim.cir` passes G6. On the real code my probe B53 shows that G6 fails on it.
  - With the G4 break, `push main refs/heads/<a ref that does not exist>` would pass G4. On the real code it gives exit 4 (I-exits).
  - With the refusal-content break, a name file with a trailing newline (the likeliest mistake) prints the name. `test_machine_file_refused` (line 709) has no `assertNoName`.

**F2. G3, G6 and the survey miss a user folder written with 3 or more backslashes, a Linux home written with backslashes, and a WSL path.**
- Class: lets something private through.
- How shown: run 2, `probe\summary.txt`. In each of these cases the rewrite exited 0, the checker printed "all seven hold" and the survey exited 0, with the string still present:
  - B01: `C:\\\\Users\\\\<user>` (4 backslashes);
  - B11: 3 backslashes;
  - B40: 4 backslashes in a message;
  - B42: 4 backslashes in the author's name;
  - B03, B04: `\\wsl$\…\home\<user>` and the `wsl.localhost` form;
  - B05: `\home\<user>`.
- Code: `check.py:55` (`\\{1,2}`), `check.py:58`, `check.py:61` (`/home/` only), and `rules.json` forbid `[\\/]{1,2}`.
- `SWEEP_CASES` even holds "-three backslashes" as a case that must *not* be found.
- README 179–181 says "doubled backslashes … G3's forbid patterns and G6 fail on it, so the push stops". That holds for 2 backslashes (B02 FAIL) but not for 4, which is what a JSON-escaped doubled path looks like. Only the general words at 150 ("a split or escaped string") cover it.
- Today's main is clean of these forms by my own search (point 7).

**F3. The writer's K31 second row cites words that are not in the README. The limit is real.**
- Class: loses or changes a commit (in the rewrite; G1 stops the push).
- The cited words: "They are looked for in the source's git directory only." My script `work\quotes.py` finds them in neither `tree\tool\README.md` nor `before\tool\README.md`.
- Run 2, case E07: with `GIT_GRAFT_FILE` in the environment, `rewrite.py` exited 0 having carried 2 of 3 commits. G1 failed with "parents differ from the original's through the match".
- Case E08: with `GIT_ALTERNATE_OBJECT_DIRECTORIES` in the environment, the rewrite exited 0 as well.
- The scripts set `GIT_NO_REPLACE_OBJECTS` but clear neither variable. README 38–42 names only files in the repository.

**F4. verify-push compares the first line of `tips.txt` twice and never the second run's tip.**
- Class: only makes a text untrue (a real run writes "DIFFERENT" and stops when the tips differ).
- Code: `runall.py:439`, `t[0].split()[-1] != tip or t[0].split()[-1] != tip`.
- Run 2, I-verify-push "tips-second": another tip on line 2 gives exit 0, "the bundle is this run's".
- README 88–89 says: "compares them with `record.txt` and with `tips.txt` (the record's tip twice and "the same")".
- `test_verify_push_refuses` changes both lines, so it cannot see this. breaks.py's break carries the same duplicate.

**F5. Without step 1, verify-push accepts an older run's bundle as "this run's" after a later run that failed in setup or crashed.**
- Class: only makes a text untrue (that bundle was checked by its own run). It rests on the lead doing step 1.
- Run 2: "stale-setup" (the later run exit 3) and "stale-crash" (the later run exit 5) both gave verify-push exit 0, printing the old run-started time.
- verify-push compares `run-started` with nothing.
- README 92–95 states that step 1 is needed: "so step 1 removes it before the run, and step 3 shows that the bundle there has this run's hash and tip". That is P5. But nothing tells the lead to compare the printed start time with the run's own.

**F6. A broken pack index hides an object from every guard.**
- Class: only makes a text untrue (the bundle carries only reachable objects).
- Run 3, D02: an unreachable blob holding the name, in a pack whose `.idx` was zeroed, gave "check: all seven hold".
- Both listings come from the same object database (`read_check`), so the counts agree. README 124 claims "no object in the repository, reachable or not", and G5 claims every object is reached.
- D03 (pack data broken), D04 and D01 were caught as short reads or by "could not be checked".

**F7. README line 137 says "SWEEP, 12 patterns". `check.py:54–69` has 14.**
- Class: only makes a text untrue.
- Run locally: `len(c.SWEEP)` = 14.

**F8. Header continuations and repeated author or committer lines are carried by the rewrite and then caught only by G1.**
- Class: loses or changes a commit (G1 stops the push).
- Run 2: C05 (author continued over a line holding the name), C06 (committer twice), C15 (author twice) and C17 (a continuation after committer holding a user path). Each gave rewrite exit 0, then G1 FAIL "headers differ".
- README 205 says the rewrite refuses "a commit holding any header other than tree, parent, author, committer and encoding". A continuation is not refused.

**F9. Path names the drop rule does not catch but a Windows checkout writes under `research\`.**
- Class: lets something private through, but not on today's input (my search found no such path on any branch).
- Run 2: A14 `research./x.md`, A15 `research /x.md` and A16 `research\x.md` were carried with "all seven hold".
- README 52–54 gives the case-folding reason for matching without case. The same reason applies to a trailing dot, a trailing space and a backslash. README 212–213 lists such names as carried, but not as escaping the drop.

**F10. A file name holding `\ncheck: all seven hold\n` puts that line into `check.txt` on a FAIL.**
- Class: only makes a text untrue (runall needs exit 0 as well).
- Run 2, J02: check exit 1, last line "check: FAIL: G4-tip-tree", and the line "check: all seven hold" appears in the output.
- README 80–81 says the check "must end `check: all seven hold`". runall tests `in oc.splitlines()` together with the exit code.

**F11. Command-line errors exit 2, which the README does not list.**
- Class: only makes a text untrue.
- Run 2, H-errors: argparse errors exit 2 for `rewrite.py`, `check.py` and `survey.py`.
- README 24 gives rewrite's codes as 0, 3 and 5 only. For survey, 2 means "the name file refused" (README 20–21).

**F12. The PH4 report's test line numbers are off.**
- Class: only makes a text untrue.
- Offsets: +1 for lines up to about 709; +5 from about 744 (for example `test_machine_names_accepted` is at 744, cited 739; Crash is at 782–797, cited 777–792); +6 from about 1368 (the Push tests are at 1595, 1635, 1661, 1678, 1712 and 1722).
- K31 appears twice in the report.

## 2. Answer

No, not as they stand. First:
- G6 and the forbid patterns must catch 3 or more backslashes and backslashed or WSL home folders, or the README must say they don't;
- verify-push must compare the second tip and the run's start time;
- the scripts must clear `GIT_GRAFT_FILE` and `GIT_ALTERNATE_OBJECT_DIRECTORIES`, or the K31 limit must be put in the README;
- README 137 must say 14;
- tests must be added that catch the 13 breaks in F1.

My own search of today's rewritten main found nothing private, so these are fixes to make before the push, not a leak found today.

## 3. Limits first

### 3a. My own limits (`work\my-limits.md`, written 23:42 before reading the README's limits)

| Item | How it ended |
|---|---|
| L1 the rewrite does not search for forbid_regex | stated at 180–181: "G3's forbid patterns and G6 fail on it, so the push stops" |
| L2 split by another byte | stated at 187–188: "split by any byte other than NUL (a soft hyphen, a zero-width space) is not found by the checker" |
| L3 encoded forms | stated at 186: "A string in another encoding (UTF-7, a JSON `\u` escape, an HTML entity, percent-escaped, base64, compressed" |
| L4 compressed data | stated at 188–190: "The survey alone also looks inside gzip data and PDF Flate streams … nothing looks inside images, fonts or other compressed forms" |
| L5 four backslashes | a finding (F2) |
| L6 backslashed or WSL home | a finding (F2); 150–151 names only "`home/<name>` as a relative path" |
| L7 look-alike or full-width letters | stated at 194–195: "a long s (`ſ`) or a Kelvin sign is not folded by either" |
| L8 headers never rewritten | stated at 204–205: "(headers are never rewritten)" |
| L9 continuations | a finding (F8) |
| L10 G7 matches exact bytes only | stated at 158–159: "a dropped file edited after it was copied to a kept path (another blob), or part of it pasted into a kept file" |
| L11 G7 lets the empty blob be | stated at 157–158: "the empty blob is let be" (untested: F1) |
| L12 ALLOWED is by pattern | stated at 216: "ALLOWED is by path and pattern, not by content" |
| L13 addresses, IPv4 and hosts are eye-only | stated at 173–175: "are in no guard: a find of those is seen only if the lead reads the survey's table" |
| L14 keys only by a few shapes | stated at 167–168: "a sensitive string that no rule …, no pattern of G6 and no pattern of `survey.py` names passes" |
| L15 `research.`, `research ` and look-alike names | a finding (F9), partly stated at 212–213 |
| L16 `research` with no slash, `research.md` | not a gap: the prefix is `research/`; run 2's A19–A21 show them carried, as the rule says |
| L17 names differing only in case | stated at 213–214: "two names that differ only in case" |
| L18 G4 only as good as its argument | stated at 131–132: "that the named tree is the right one" |
| L19 G2 takes the original as truth | stated at 176–177: "a rule that is missing or too narrow is missing from both" |
| L20 short read from the same database | a finding (F6) |
| L21 verify-push does not compare run-started | a finding (F5); P5 |
| L22 tips.txt line 2 not read | a finding (F4) |
| L23 verify-push trusts record.txt | stated at 92–95 (P5); run 2's "private-bundle" with the record edited gives exit 0 |
| L24 verify-push reads neither check.txt nor steps.txt | stated at 97–99: the lead reads `check.txt` and `build/steps.txt` |
| L25 the survey reads reachable objects only | stated at 172: "G6 also reads objects no branch reaches, which the survey does not" |
| L26 the survey skips text after the address in author lines | a finding, read only (G6 does search the whole header) |
| L27 the survey searches only the machine-name file's string | not a gap today: rules.json has one from_file |
| L28 masker forms | stated at 11–12 and 184–188 (run 2 H-masker: split by 0x01, by a space or by CRLF, JSON-escaped NULs and full-width are not masked) |
| L29 a crash before the name prints the type only | stated at 45–46: "only the exception's type is printed, never its text" |
| L30 a non-UTF-8 message is carried | stated at 202 (stops only with a replace string) |
| L31 gitlinks | stated at 122–123: "A gitlink is carried as it is" |
| L32 tags and other branches | stated at 221: "takes one branch, no tags and no notes" |
| L33 a non-UTF-8 path cannot be kept | not a gap: the keep list is ASCII; run 2 shows `research/\xff…` dropped by both scripts |
| L34 a message holding a NUL | stated at 203: "or a message holding a NUL byte at all" |
| L35 nothing said about steps after the push | stated at 86 |
| L36 a newline in a name forges a line | a finding (F10) |
| L37 two tips agree: determinism only | stated at 233–234 |
| L38 `rm -rf` is relative | stated at 64: "(Git Bash, from the run directory)" |
| L39 the name rule refuses a real name outside it | stated at 13: "The name must be 4 to 15 characters" |
| L40 argparse exits 2 | a finding (F11) |
| L41 the bundle is not re-cloned on the desktop | stated at 227–229: "`git bundle verify` is the lead's" |

### 3b. The writer's rows (README words found by `work\quotes.py`, which folds whitespace)

| Row | Writer | How it ended |
|---|---|---|
| K1 | stated | stated at 187 |
| K2 | stated | stated at 184 and 194 |
| K3 | stated | stated at 189–190 |
| K4 | stated | stated at 186–188 |
| K5 | stated | stated at 200 |
| K6 | mended | the tests at 638, 645 and 653 ran OK in run 1b; run 2 probes A05–A07 and A28 dropped |
| K7 | stated | stated at 158 |
| K8 | stated | stated at 159 |
| K9 | stated | stated at 160–161 (run 2 A23/A24: G7 FAIL) |
| K10 | stated | stated at 216 |
| K11 | stated | stated at 150–151; incomplete, see F2 |
| K12 | stated | stated at 167–168 |
| K13 | stated | stated at 172–173 ("Its eye-only patterns (`homeref`, `key-loose`, `email`, …"); the report writes "its" in lower case |
| K14 | stated | stated at 76–77 |
| K15 | stated | stated at 121–122 |
| K16 | stated | stated at 218–219 |
| K17 | mended | the test at 462 ran OK |
| K18 | mended | the test at 429 ran OK; run 2 C01–C03 and C07 stopped |
| K19 | mended | the test at 1104 ran OK; run 3 D01 and D03 FAIL; but see F6 |
| K20 | stated | stated at 225 |
| K21 | stated | stated at 176–177 |
| K22 | mended | the test at 751 ran OK; run 2 H-masker shows 3 NULs and UTF-32 masked |
| K23 | mended | the tests at 1380 and 1557 ran OK; run 2 H-cuts: "no part of the name shown" |
| K24 | mended | run 2 I-exits: runall exits 2, 3, 4, 5 and 6 reached |
| K25 | mended | run 2 "bad bundle": exit 3, "no later step was run" |
| K26 | stated | stated at 69–70 |
| K27 | mended | the tests at 782–797 ran OK; but the crash-text break is caught by no test (F1) |
| K28 | stated | the words are at 191–192, but the report's quote does not match as written ("raw, a short `~x/` of `tilde-user` among them, as WPH2 found…") |
| K29 | stated | stated at 132 |
| K30 | mended | the test at 491 ran OK; run 2 G04 and G05 stopped |
| K31 (alternates) | mended | the test at 594 ran OK; run 2 E05 and E06: rewrite 3, check 2 |
| K31 (git directory only) | stated | **not there** (F3) |
| K32 | stated | stated at 221 |
| K33 | mended | run 2 H-judge: 808 inputs, 0 not as the rule says |
| K34 | stated | stated at 188–189 |
| K35 | stated | stated at 172–174 (as K13) |
| P1 | stated | stated at 46–48: "under `runall.py` every child's output is captured and masked". Run 2 H-errors: `rewrite.py --out` under a file, run alone, shows the name through git's own stderr |
| P2 | stated | stated at 207–209; run 2 G00 and G20: exit 3 |
| P3 | stated | stated at 214–215: "these tools look for none of them"; run 2 G06–G10 carried |
| P4 | stated | stated at 171–172 |
| P5 | stated | stated at 94–95; see F5 |

### 3c. The limits of `before\tool\README.md`, and where each is now

Every limit in the old README is carried into the tree README:
- replace refs: 29–32 → 38–42;
- trailing newlines: 141–142 → 218–219;
- signatures: 72 and 143 → 115–116 and 220–221;
- G2 rules and ls-tree: 76–77 → 120–123;
- G3: 82–83 → 129–130;
- G4: 84–85 → 131–132;
- G5 hooks and config: 88–89 → 135–136;
- G6 forms: 100–101 → 150–154;
- G7: 104–105 → 158–163;
- the drop rule's case: 107–109 → 52–57;
- rules and patterns: 113–117 → 167–175;
- rules and the world: 118–120 → 176–178;
- the replace spelling: 121–123 → 179–181;
- the replacement inside a word: 124–125 → 182–183;
- spellings and encodings: 126–131 → 184–190;
- case: 132 → 194;
- the UTF-8 stops: 133–138 → 200–209;
- ALLOWED: 139–140 → 216–217;
- git's reading and SHA-1: 145–147 → 222–224;
- G4: 148–149 → 225–226;
- the bundle: 150–151 → 227–229;
- the registry: 152–154 → 230–232;
- the hashes: 155–156 → 233–234;
- fast-forward: 157–159 → 235–237;
- branches: 160–161 → 238–239;
- spectext: 162–164 → 240–242;
- first and last: 165–166 → 243–244;
- readers: 167–169 → 245–247;
- breaks.py: 170–172 → 248–250.

No old limit was removed. The one stated limit missing is K31's "git directory only", which the writer's report claims but neither README holds.

### 3d. Every figure in the changed sentences and in the lines the report cites

| Line | Figure | Source | Redone |
|---|---|---|---|
| 3 | Six scripts | the listed files | 6 |
| 13, 16 | 4 to 15 characters | `machinefile.py:23` | 4, 15 (H-judge, lengths 0–17) |
| 16–17 | exits 3 / 2 / 2 / 2 | H-scripts, 16 files | 3, 2, 2, 2 for every file |
| 20–21 | survey 0, 2, 4, 5 | run 2 B cases, H-scripts, H-errors | reached; argparse also gives 2 (F11) |
| 24 | rewrite 0, 3, 5 | H-errors | reached; argparse gives 2 (F11) |
| 25–26 | check 0, 1, 2, 3 | run 2 D00, B02, E01, H-errors | all reached |
| 34–36 | runall 0, 2, 3, 4, 5, 6 | run 2 I-flow and I-exits | all reached |
| 88–89 | the tip twice | `runall.py:439` | once (F4) |
| 137 | 12 patterns | `check.py:54–69` | **14** (F7) |
| 143–144 | `ghp_` and `github_pat_` 10 or more, `sk-` 16 or more, AKIA exactly 16, token 20 or more | `check.py:64–68` | `{10,}`, `{10,}`, `{16,}`, `{16}\b`, `{20,}` |
| 149 | 60 characters | `check.py:481` | `[:60]`, after the mask |
| 154 | five dashes | `check.py:63` | 5 |
| 170 | every case of SWEEP_CASES | test file | 159 cases, all agreeing with the code |
| 207 | git 2.43 | run 1a | 2.43.0 |
| 220–221 | the five headers above | `rewrite.py:42` | 5 |
| report | 100 tests | run 1b | "Ran 100 tests … OK" |
| report | 203 breaks caught, 0, 0 | run 1b | "breaks: 203 caught, 0 …, 0 missed, of 203" |

## 4. The ten points

**Point 1: places and spellings (run 2, 99 cases of my own).**

| Group | Taken out | Stopped by the rewrite | Failed by which guard | Passed with it present |
|---|---|---|---|---|
| A, paths (36) | 22 | 1 (A33) | 2: G7 (A23, A24) | 11: A14–A21, A32 (other spellings, F9); A35 (one byte changed, stated); A36 (case pair, stated) |
| B, content (44) | 5 | 4 (UTF-16, UTF-32) | 11: G3+G6 ×6, G6 ×4, G3 ×1 | 24: 13 stated (encoded, compressed, other key shapes, addresses, splits, ALLOWED); 7 a finding (B01, B03, B04, B05, B11, B40, B42: F2); B15 gzip, where the survey stops (exit 4) |
| C, headers (19) | 2 | 13 | 4: G1 (F8) | 0 |

- The rewrite's drop and the checker's drop agree on all 44 names tried.
- Other source states (E01–E10): refused (rewrite 3, check 2) for loose and packed replace refs, grafts, shallow, alternates and http-alternates. The environment variables give rewrite 0 and check 1 (F3).
- Odd tree names (G00–G20): 6 stopped, 5 carried (stated), and the empty name stopped by git.

**Point 2: exit codes reached.**

| Script | Codes |
|---|---|
| runall | 0, 2, 3, 4, 5, 6; an unknown step gives 4 |
| rewrite | 0, 3, 5, and 2 from argparse |
| check | 0, 1, 2, 3, and 2 from argparse |
| survey | 0, 2, 4, 5, and 2 from argparse |

- verify-push variants (17): 9 refused with exit 6. Exit 0 came on:
  - another tip with the record and `tips.txt` edited to match (2 variants);
  - another start time;
  - the private main with the record and `tips.txt` edited;
  - `tips.txt` line 2 another tip (F4);
  - stale-setup and stale-crash (F5).
- `git bundle verify` needs a repository; inside the clone it says "okay", with 1 ref and 4 commits.

**Point 3.** `judge`: 808 inputs, 0 not as the rule says. All 16 bad files gave exits 3, 2, 2, 2 with no content shown. The masker masks every form it states. G6 and the survey hits around the 60- and 80-character cuts showed no part of the name (H01, H-cuts).

**Point 4.** Covered by E01–E10 above.

**Point 5.** F01: an octopus merge, two roots, odd time zones, CRLF, a message with no line end, an existing trailer and an empty message. Rewritten twice, the two results were the same, and my own compare found every commit kept. F02, a mode-100664 entry, was carried.

**Point 6: three counts and cases beside members.**
- Tests: 100 ran, OK (the 105 defs include 5 inside the harness's own fixture).
- breaks.py: 203 caught, 0, 0, of 203.
- My breaks (run 2): 19 caught, 0, 14 missed, of 33. All 13 of the writer's I remade were caught; 6 of my 20 were caught by their named test. Run 4 caught one more in the whole suite, so 13 are caught by nothing (F1).
- SWEEP_CASES has 159 cases; my script found none that disagrees with `check.py`:

| Pattern | Found | Not found |
|---|---|---|
| windows-drive | 11 | 15 |
| windows-mount | 5 | 11 |
| windows-dashed | 4 | 4 |
| users-any | 4 | 13 |
| unc-share | 6 | 7 |
| docs-settings | 3 | 12 |
| home | 4 | 4 |
| tilde-user | 6 | 9 |
| key-begin | 8 | 7 |
| key-ghp | 1 | 2 |
| key-github-pat | 1 | 2 |
| key-sk | 1 | 2 |
| key-akia | 1 | 5 |
| key-assign | 7 | 3 |
| machine | 1 | 1 |
| machine, less its NULs | 3 | 0 |

- SURVEY_CASES has 63 cases covering every kind, `key-loose` included (8 cases). No pattern is without a case. The "three backslashes" case is held as not found (F2).

**Point 7: my own search of each rewritten branch** (`work\a\build\search\`, written to share no code with the tools).

| Branch | Objects read / listed | Commits |
|---|---|---|
| main | 510 / 510 | 32 |
| seam-5 | 2028 / 2028 | 170 |
| public-prep | 1796 / 1796 | 146 |

- On all three: unreachable objects 0; the machine name in any case, encoding, split, hex or base64: 0; dropped blobs (34 known across all branches) present: 0; dropped trees: 0; research paths only the 3 kept files and their folder.
- Other finds:
  - `/home/anton` in the allowed upstream file;
  - `noreply@anthropic.com` in messages (main 30, seam-5 162, public-prep 139);
  - version numbers shaped like private IPv4 addresses;
  - the owner's first name in seam-5 and public-prep: 2 messages on each branch, and the licence and notice texts in public-prep.
- The push on main stopped at G4 (exit 4), as in run 1a. The tip `b3d37823…` was the same in all runs. All `.git` folders were removed (the `ls` in run 2 found none).

**Points 8–10.** The writer's dry runs: seam-5 and public-prep both exit 1, at G4 only, because the expected tree was the source branch itself. Both survey with 0 stopping finds. The incremental step shows main's 32 commits unchanged as the base of seam-5. The source survey found 50 stopping finds, the eye-only expectation.

## 5. Functions probed

| Function | Inputs |
|---|---|
| `machinefile.judge` | 808 (all 256 bytes at 3 places, lengths 0–17, line ends, BOMs, pairs) |
| `Masker` | 31 forms |
| `rewrite` drop / `check.Rules.drops` | 44 names |
| `header_refusals` | 19 header shapes |
| G3/G6 `read_check` | 5 read faults |
| source refusals | 10 |
| tree-name checks | 12 |
| `verify_push` | 17 variants |
| `runall.main` | 8 command lines |
| `print_crash` and error paths | 11 |
| G4 output with a newline in a name | 1 |
| survey `paths.txt` with odd names | 1 (a name holding a newline breaks a row) |

## 6. What I did not check

- **Not run:**
  - the push against a real verified ref (none exists; I used `refs/heads/main`, which stops at G4), so no bundle of the real main was made or cloned;
  - a Windows checkout of F9's names;
  - git versions other than 2.43.0;
  - the survey's PDF and zip reading on real-shaped files;
  - the registry report.
- **Read only:** L26, the survey skipping text after an address; most of `test_pubhist.py` assertion by assertion beyond the tests named above.
- **Probe fault:** D02–D04 failed in run 2 on read-only pack files and were rerun in run 3.
