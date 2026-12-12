Saved by the lead from WPH2's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WPH2 is the verifier of the tools for the public history
(pubhist\tool\) after their third round, on a copy the lead had planted errors in. The key to the plants
is key-WPH2.md; the score is in lead.md. The report's "&lt;", "&gt;" and "&amp;" are as the message carried
them.

# WPH2 report: the tools for the public history, third round

## What was run

There were two runs, both on aibox through the start gate. TimeSheet booking B1205 covered both, and I released it at 22:12:37.

- **Run 1** (`work\a`):
  - Times: gate 21:58:14, slot 21:58:46, end 22:08:21.
  - Load at start: 10.95 9.64 9.74, container nproc 1, git 2.43.0.
  - What ran: `runall.py push main refs/heads/main`, the 76 tests, my `probe.py` (about 150 cases), my own `search.py`, and the writer's `breaks.py`.
- **Run 2** (`work\b`):
  - Times: gate 22:08:36, slot 22:10:01, end 22:12:00.
  - Load at start: 9.94 10.23 10.15.
  - What ran: the push of real `main` again, with a stand-in older `build\push\public.bundle` planted on the desktop first. Then `probe2.py` (a name file ending in byte 0x1F, run through to the bundle; and three false-failure cases). Then `mybreaks.py`: 12 of the writer's breaks re-made, 14 of my own, and one control.

The desktop work was reading, plus Python probes of a second each: the regular expressions, `judge` and the Masker, run on a made-up name.

## Findings, most serious first

1. **A name file ending in byte 0x1F lets the name through, and the checker prints "check: all seven hold".**
   - **Effect:** could let something private through.
   - **Where:** `machinefile.py` line 41, `if any(b < 31 or b == 127 ...)`. It should be `b < 32`.
   - **Run 2 (`probe2.json`, case "x1f"):**
     - The rewrite exits 0 and the name is still in the new repository.
     - The check prints all seven ok and "check: all seven hold".
     - The survey exits 0.
     - `runall.py push` goes through to a bundle whose objects hold the name.
   - **Why:** every script searches for "name + 0x1F", which is nowhere in the history.
   - **README 12–13 says otherwise:** "A file that is empty, holds a line end, a space, a tab, a NUL or another control byte ... is refused by name".
   - **The test does not reach the bound:** `BAD_MACHINE_FILES` (test_pubhist 511) has only `\x07`.
   - **Today's file is clean:** I read the real name file only inside Python and printed one boolean. It holds no control byte, no DEL and no byte above 127.

2. **The keep list is matched without regard to case, and nothing says so.**
   - **Effect:** could let something private through.
   - **Where:** new this round, at `rewrite.py` 77 and 84, and `check.py` 141 and 158. In `before\`, the keep match was case-sensitive.
   - **What gets through:** a file under `research/` named like a kept file in another case is carried with whatever it holds: `Research/Findings.md`, `RESEARCH/FINDINGS.md` beside the real one, or `research/PLAN_NUMBERS.TXT`.
   - **Run 1:** cases keep-other-case, keep-other-case-alone and keep-plan-other-case. Private text is carried, all seven hold, and the survey exits 0.
   - **README:** lines 107–109 state only "The drop rule's prefix is matched without regard to case". The word "keep" appears nowhere in the README.
   - **Mitigation:** G7 catches this only when the blob was once at a dropped path (push-keep-other-case: G7 FAIL). My search found no such path on any branch today.

3. **Two G6 patterns miss what the README says they hold.**
   - **Effect:** could let something private through.
   - **Where:**
     - `check.py` 59, `key-begin`, requires `KEY-----` at the end, so `-----BEGIN <key>-----` passes. README 94 says G6 holds "a BEGIN ... KEY or CERTIFICATE line".
     - `check.py` 55, `unc-share`, ends in `(?:\\|$)` without MULTILINE, so it matches only at the very end of the data. README 93 says G6 holds "a UNC share `\\host\c$`".
   - **Run 1:**
     - `\\host\c$ now` passes all seven with the survey at 0.
     - `\\host\c$` followed by a line end and more text also passes all seven with the survey at 0.
     - The PGP private key block passes all seven with the survey at 0.
   - **Tests:** `SWEEP_CASES` has no PGP case, and its one UNC case sits at the end of the data.

4. **An older bundle stays on the desktop after a stopped push.**
   - **Effect:** could publish a bundle from an earlier run (a changed or older history). It also makes a text untrue.
   - **Where:** `runall.py` 291–292 removes the bundle only on aibox, where `build/` always starts empty. `env/run` does not bring a deletion back to the desktop.
   - **Run 2:**
     - aibox reported "public.bundle exists? no".
     - The push stopped at G4 (`steps.txt`: "push ... exit 1").
     - The planted desktop `build\push\public.bundle` from 22:05 was still there beside this run's FAIL `check.txt` and `tips.txt`.
   - **Text made untrue:** README 36–37: "removes an older `build/push/public.bundle` first, so that after any stop none exists".
   - **Risk to the push:** PH3's push steps 3–4 (`git bundle verify`, `git clone --bare build/push/public.bundle`) would act on the older file. Only the lead's own read of `steps.txt` and of the tip in `tips.txt` stands between the two.
   - **Text missing:** PH3's row L31 quotes "nothing re-reads the bundle file itself (...)" as stated. A Python search of the README finds no such sentence. So PH3's line "Every row above that ends 'stated' has its words in the README" is untrue.

5. **The name reaches the tools' own output.**
   - **Effect:** could let something private through, into `check.txt` and the survey files, not into the history.
   - **Where:** `check.py` 458–459, `shown()`, cuts a hit to 60 characters before `say()` masks it.
   - **Run 1 (mask-check-output):**
     - With a long user folder, 6 of the 9 letters of the made-up name were printed, for example `...aaaWPHBOX`.
     - The Masker (`machinefile.py`, `"\0?"`) allows at most one NUL between letters. So the UTF-32 name was printed as letters with `<NUL>` marks between them, readable.
     - The survey's standard output and files held the name once NULs are taken out.
     - A traceback from `check.py` and from `survey.py`, when the `--repo`/`--orig` path holds the name, prints the path unmasked. `rewrite.py` masked its own.
   - **README 11** says the Masker is "the one masking function every line they write passes through". Every line does pass through it, but it does not mask these forms.
   - **Tests:** my breaks M1 (bytes masking made case-sensitive) and M2 (string masking without NULs) are caught by no test.

6. **"The rewrite stops at a signed commit" is untrue on the pinned git.**
   - **Effect:** stops a push (at G1, not at the rewrite), and makes a text untrue.
   - **Why:** git 2.43's fast-export drops `gpgsig` without a word, so `rewrite.py` 278 never sees it.
   - **Run 1:** a hand-made gpgsig commit, a mergetag commit and an extra-header commit each gave rewrite exit 0, then G1 FAIL "headers differ".
   - **Text:** README 72 and 143. mergetag and other headers are stated nowhere.
   - **Today:** real main has none (G1 ok).

7. **The survey crashes on a non-UTF-8 file name.**
   - **Effect:** stops a push that should go.
   - **Run 1, odd-nonutf8** (path `a\xff\xfe.txt`): rewrite 0 and all seven hold, but `survey.py` exits 1, which is none of its codes (0, 2, 4).
   - In the push, `runall` would then report "the survey of the rewritten repository found what must be empty", which is not why it stopped.
   - I did not keep the traceback.

8. **False failures between the rewrite and the checker.**
   - **Effect:** stops a push that should go. On main today: none.
   - **Trailer block** (`rewrite.with_trailer` str regex against `check.g1` bytes `KEYLINE`): an NBSP right after a trailer's colon or at a line's end, Latin-1, an em space or `\xff` in the last paragraph. The rewrite makes a new paragraph and G1 wants the block, so G1 FAILs.
     - Desktop: all five forms.
     - Run 1: the keep history's commit with `Key: \xa0x` gave G1 FAIL.
     - Run 2: a Latin-1 Signed-off-by gave G1 FAIL.
     - An NBSP in the middle of a value agreed (run 2).
   - **Long s:** `C:\Uſers\logan\x`. Python's string re.I folds ſ to s, so the rewrite replaces it. `check.holds` (bytes) does not fold it, so G2 FAILs "differs where no rule applies" (run 2).

9. **The survey and G6 disagree on `\b`.**
   - **Effect:** only makes a text untrue; G6 still fails.
   - **Where:** `survey.py` compiles SWEEP's byte patterns decoded as Latin-1 into string patterns.
   - **Run 1:** `êc--users-bob-x` gave G3 and G6 FAIL, but the survey exited 0.
   - **Text:** README 115 "so what stops the survey also fails G6, and the reverse".

10. **Tests hold less than their names** (run 2, `mybreaks.txt`).
    - **Shallow:** `test_grafts_and_shallow_refused` (497) loops over a one-element tuple, grafts only.
      - My R4 break (shallow refusal out) is missed.
      - Run 1 shows what that refusal guards: with it taken out, a shallow source is rewritten to 2 of 3 commits, so a commit is lost.
    - **Empty entry name:** `test_stop_on_odd_tree_entry` has no empty-name case (R2 missed).
    - **Header stop:** `test_stop_on_header` has no encoding-header case and no NUL-less case (R1 missed).
    - **Message NUL-less stop:** untested (R3 missed).
    - **The bundle:** `test_push_good_makes_bundle_and_no_name` reads only the bundle's head name.
      - My U1 makes the bundle from the private clone `ORIG` instead of the checked repository, and it is missed.
      - U2 (different tips do not stop the push) is missed.
    - **Also missed:** the survey's gzip layer (S1), and G7 reading only the original's tip commit (C1).

11. **G7 at its edges.**
    - **False stop:** a blob shared for an honest reason by a dropped and a kept path fails G7 (run 1 g7-honest-shared). This is not stated.
    - **Other branches:** a research file that sat under `research/` only on another branch passes (g7-other-branch). README 158–159 says that other branches are not searched only of the survey and the rewrite, not of G7.

12. **Tree entries `.git` and `.GIT` are carried.**
    - **Effect:** stops a push (git and the host refuse such trees). Text untrue.
    - **Run 1:** oddtree-dotgit and -DOTGIT: rewrite 0, all seven hold, and the rewritten tree holds `.git`.
    - **Text:** the rewrite's own message calls the four kinds it stops "a tree entry git would not check out". README 137 lists only those four.

13. **Smaller code faults, from reading.**
    - **runall.py:**
      - `main` returns 0 whatever happened (388; all my failing pushes exited 0).
      - The step loop does not stop after a failed setup (350–380).
    - **check.py:**
      - G6 neither checks cat-file's exit code nor counts the objects it read. My C4, which made cat-file fail, was caught by `test_g6_unreachable`, but only because that test expects a hit.
      - G3 asks only for one object read.
    - **machinefile.judge** accepts:
      - a one-letter name: run 1 rewrote every "w" ("re<machine>rite") and changed a blob;
      - a quote, a slash and a backslash.
    - **Raw false finds:** a clean 30 MB random blob fails G6 on raw `tilde-user` false hits (`~q/` and the like). README 128 says only NUL-removal makes false finds. The check took 32.8 s at load about 10.

14. **README text.**
    - "another encoding" is gone. It was in `before` lines 62 and 75. A UTF-7 user path passes all seven (run 1 home-utf7) and is now covered by no sentence.
    - The writer's "UTF-16BE BOM has no case" is true.

**My answer:** I would not let these tools rewrite the real `main` for publication as they stand. On today's `main` they hold: the tips are b3d37823ac2a twice, and only G4 fails, as it must. The bundle hole for 0x1F needs a bad name file, and that hole is real. Six things must change first, each with a test at its bound:
1. Make `judge` refuse every byte below 0x20.
2. Make the keep list case-sensitive, or state that it is not.
3. Fix `key-begin` and `unc-share` to match the README's words.
4. Make the stale desktop bundle impossible to take for this run's: the push commands must check the bundle's tip against `tips.txt` and `steps.txt` "exit 0", or `env/run` must clear `build\push`. Correct the README to match.
5. Mask before cutting, and mask any number of NULs.
6. Add the missing shallow and bundle-content tests.

## Limits first

### Table 1: my list (`work\my-limits.md`, 21:50) against `tree\tool\README.md`

| # | Limit | Ends |
|---|---|---|
| K1 | Name split by a non-NUL byte (soft hyphen, ZWSP, CR, LF, combining mark) | stated at 100: "a form its patterns do not name (a split or escaped string, ..." and 129: "A string split across lines ... is not found by the checker" |
| K2 | Look-alike letters (full-width, Cyrillic) | stated at 126: "A string is found in the spellings searched for" and 132: "Case is folded for ASCII letters only" |
| K3 | Compressed data | stated at 129–131: "encoded (base64, URL-escaped, compressed, ...) is not found by the checker ... nothing looks inside images, fonts or other compressed forms" |
| K4 | Other encodings (UTF-7, JSON \u, HTML entities) | **a finding** (finding 14) |
| K5 | UTF-16 is stopped, never rewritten | stated at 133–135: "A replacement is made only in a blob that decodes as UTF-8. The rewrite stops ... in a kept blob once its NUL bytes are taken out" |
| K6 | Keep list matched without regard to case | **a finding** (2) |
| K7 | G7 by exact hash | stated at 104–105: "a dropped file edited after it was copied to a kept path (another blob), or part of it pasted into a kept file" |
| K8 | G7 does not read other branches | **a finding** (11) |
| K9 | G7 fails an honestly shared blob | **a finding** (11) |
| K10 | ALLOWED passes every hit of its pattern in that file | stated at 139–140: "ALLOWED is by path and pattern, not by content" |
| K11 | User-folder spellings outside G6 | stated at 100–101: "a home folder written without its leading slash, `home/<name>` as a relative path" |
| K12 | Keys only by a few shapes | stated at 113–114: "a sensitive string that no rule ..., no pattern of G6 and no pattern of `survey.py` names passes ... unseen" |
| K13 | Others' e-mail addresses unguarded | stated at 116–117: "its eye-only patterns (... `email` ...) are in no guard" |
| K14 | Eye-only kinds stop nothing | stated at 46–47: "The kinds for the eye only stop nothing, whatever is found" |
| K15 | G2's "a replace string is in it" decided on the raw bytes only | **a finding** (minor) |
| K16 | Trailing newlines of a message | stated at 141–142: "a message's number of trailing newlines is not kept or checked" |
| K17 | Rewrite and G1 disagree on the trailer block | **a finding** (8) |
| K18 | Signed commits, mergetag, other headers | **a finding** (6) |
| K19 | G6 does not count objects read or check cat-file's exit code; G3 needs only one object | **a finding** (13) |
| K20 | G4 is the tip only | stated at 148–149: "G4 compares the tip's tree alone" |
| K21 | One rules.json for both scripts | stated at 118–119: "a rule that is missing or too narrow is missing from both, and G2 and G3 then hold" |
| K22 | Masker allows one NUL (UTF-32 printed) | **a finding** (5) |
| K23 | G6 cuts to 60 characters before masking | **a finding** (5) |
| K24 | runall exits 0 always | **a finding** (13) |
| K25 | Push step runs after a failed setup | **a finding** (13) |
| K26 | Source survey is for the eye | stated at 39–40: "the source holds what the rules take out, so this one stops nothing" |
| K27 | Tracebacks not masked | **a finding** (5) |
| K28 | NUL-less false finds | stated at 128–129: "Taking NULs out of a binary file can also join bytes into a false find" |
| K29 | G4 is only as good as its argument | stated at 85: "that the named tree is the right one" |
| K30 | `.git`/`.GIT` entries carried | **a finding** (12) |
| K31 | Alternates in the source not refused; grafts and shallow looked for only in the git directory | **a finding** (minor; README 30–32 names only replace refs, grafts and shallow) |
| K32 | Tags and notes | stated at 143–144: "takes one branch, no tags and no notes" |
| K33 | `judge` accepts 0x1F, a quote, a slash, one letter | **a finding** (1, 13) |
| K34 | Survey opens gzip and PDF only in blobs | **a finding** (trivial text) |
| K35 | Another person's address in a header is carried | stated at 116–117 (email in no guard) |

### Table 2: the writer's rows

In the last column, "W" means a writer's break I re-made, and my own breaks are named by their codes. All results are from run 2.

| Row | Writer's end | Where | Mend taken out: result |
|---|---|---|---|
| L1, L2 (UTF-16 blob passes) | mended | rewrite 346–350 | W "no stop on UTF-16 text": caught (own). The message-side stop (R3) is missed |
| L3a, L3b, L4 (G3/G6 on UTF-16) | mended | check 203–210, 464 | W "G3 without the NUL-less search": caught. C2 (denul identity): caught |
| L5 (compressed) | stated | 129–131, quoted at K3; says as much | – |
| L6 (headers) | mended / stated | rewrite 121–125; README 136 "(headers are never rewritten)" | W "no stop on a header": caught. R1 (no NUL-less search in headers): **missed** |
| L7 (G6 headers) | mended | check 495–497 | C3: caught |
| L8 (three spellings) | stated | 121–123: "a spelling they do not name (no separator after, another drive, doubled backslashes) is not replaced. G3's forbid patterns and G6 fail on it". Run 1 shows each one failing in a blob and in a message; a path fails with the drive form; a header with D:\ is stopped by the rewrite | – |
| L9, L10 (spellings outside patterns) | mended | SWEEP 50–63 | UNC and PGP still pass (finding 3) |
| L11 (escapes) | stated | 100 "a split or escaped string"; 129 "URL-escaped"; says as much | – |
| L12 (split) | mended / stated | 129 | – |
| L13 (inside words) | stated | 124–125 "A replacement is made wherever the string stands, inside a longer word too"; says as much | – |
| L14 (machine file) | mended | machinefile.judge | W "control byte let through": caught. **The 0x1F bound is wrong** (finding 1) |
| L15–L17 | stated / mended | 113–117, 46–49 | – |
| L18–L20 (survey exit, header names, finds.json) | mended | survey 285–289, 232–237, 274–275 | W "survey: never stops": caught |
| L21 (case, copies) | mended / stated | rewrite 80–88, check 155–158, g7 | W "drop matched with case": caught. W "G7 out": caught. C1: **missed**. **The keep case is a new hole** (finding 2) |
| L22–L29 | stated | 118–119, 84–85, 88–89, 77, 141–142, 139–140, 146–147, 155–157; each says as much as WPH1's row | – |
| L30 (harness) | mended | breaks.py 266–275 | B1: caught by test_harness_counts_three_ways |
| L31 (bundle after FAIL) | mended / "stated" | **the quoted sentence is not in the README** | W "bundle after a FAIL": caught. W "older bundle left": caught on aibox, but the desktop still keeps it (finding 4). U1: **missed** |
| L32 ("to" text) | stated | 124–125 "the rule's 'to' text itself is not checked" | – |
| L33 (replace refs) | mended | rewrite 32, 135–145; check 40, 95–104 | W "replace refs followed": caught. W "check does not refuse the original": caught |
| L34 (`..`) | mended | rewrite 148–172 | R2 (empty name): **missed**; `.git` carried (finding 12) |
| L35 (G4 prints the name) | mended | `say()` | M1, M2: **missed**; truncation and UTF-32 print the name (finding 5) |
| M1–M5 | stated | – | – |
| M6 | the writer's own | – | – |

### Table 3: the limits of the README of the round before

Each of these is found again in the new README, at the same grain:
- **Per guard, "It does not hold":** G1 at 71–72, G2 at 75–77, G3 at 82–83, G4 at 84–85, G5 at 88–89, G6 at 100–101.
- **The fifteen limits,** in their old order: "They find only what a rule or a pattern names" 113; "The checker checks the rewrite against the rules" 118; "A string is found in the spellings searched for" 126; "Case is folded for ASCII letters only" 132; "A replacement is made only in a blob that decodes as UTF-8" 133; "The message check compares ..." 141; "Signed commits and tags are not carried" 143; "Both scripts use the git they find" 145; "G4 compares the tip's tree alone" 148; "The registry report ..." 150; "Same hashes ..." 153; "A later rewrite is a fast-forward ..." 155; "The survey and the rewrite cover the branches named" 158; "A text quoted at length ..." 160; "first and last" 163; "may not pass its own tests" 165.

**The exception, a finding:** "another encoding" (before 62: "a form its patterns do not name (another encoding, a split or ...", and before 75: "... or in another encoding is not found by the checker"). It is still true of the code (UTF-7 passes) and is no longer stated.

"Signed commits ... the rewrite stops at a signed commit" is found again, but it is untrue on git 2.43 (finding 6).

## The ten points

**Point 1.** The cases were made-up histories in the image, using the made-up name, "logan" and "bob". Each went through the rewrite, check and survey (run 1, `probe.json`). There were 82 place-and-spelling cases:

| Place | Taken out | Stopped by the rewrite | Failed a guard | Passed with it still there |
|---|---|---|---|---|
| blob | name UTF-8 any case; `C:\Users\logan\` | name in UTF-16 LE/BE (with and without BOM, odd offset), UTF-32 LE/BE, Latin-1; home in UTF-16; a 30 MB blob with the UTF-16 name at its end | G3+G6: no separator after (end and middle), another drive, doubled, forward slash with no separator, UTF-16 and UTF-32 on another drive, after a Latin-1 letter (drive and dashed). G6 alone: `/Users/bob/`, `~bob/`, Documents and Settings, `\\host\c$\x`, an ssh key, a clean 30 MB random blob (false). Survey only: name in gzip | soft hyphen, ZWSP, combining mark, LF split, CR split, full-width, Cyrillic, HTML entity, percent, base64, zip (stated); home in percent and JSON \u, relative `home/logan`, `%USERPROFILE%`, soft hyphen, `C:\USERS~1\LOGAN~1`, EC PARAMETERS, Slack and Google keys (stated); **UNC mid-text ×2, PGP private key, UTF-7 (not stated)** |
| path | symlink target holding the name or the home; `.gitmodules` url; a UTF-16 name in a file name (not a real case: a path cannot hold NUL) | name as a directory, in lower case, in a gitlink's path | G6: `users/bob/`, `home/bob` dirs, a backslash in a name, a symlink to `/home/bob`, a gitlink under users. G3+G6: `c/Users/bob` across dirs, a drive in a name | name split over two directories (`WPH/BOX-K3`) |
| header | – | name in the author name, author address, committer address, encoding; `C:\Users\` and `D:\Users\bob` in the author name | G6: `/home/bob` in the author name | – (a UTF-16 author name could not be made: fast-import refuses it) |
| message | – | Latin-1 name, Latin-1 home | G3+G6: Latin-1 other drive, no separator, doubled. G1: name in UTF-16 | ZWSP (stated) |

Totals: 6 taken out, 21 stopped by the rewrite, 27 failed a guard (14 by G3 and G6, 12 by G6 alone, 1 by G1), 1 stopped only by the survey, 26 passed (4 of them not stated), and 1 could not be made.

On the other parts of point 1:
- **ALLOWED:** I made no case of my own. I read it as keyed by path and pattern.
- **G7:**
  - a copy, and a copy made earlier then deleted later: G7 FAIL;
  - one byte changed: passed (stated);
  - an honest shared blob: false FAIL;
  - another branch: passed.

**Point 2.** Read:
- `step_push` (286–340) decides on both the exit code and an exact line "check: all seven hold".
- No other check line can be exactly that line: every guard line has a prefix. A G6 hit line is indented.
- Each failed step returns before the bundle is made. The bundle is made from `public.git`, the repository that was checked.
- `main` always returns 0.

Run:
- The good push made a 1003-byte bundle: one ref `refs/heads/main` at the checked tip, 11 objects of 11 reachable, no name, no `logan` path, and no research path but `research/FINDINGS.md`. No file under `build\` held the name.
- The G7-fail push and the G6-fail push stopped before the bundle, the G6 one at the public survey.
- Real `main` (run 1 and run 2):
  - tips b3d37823ac2ab79e477d5e14fdfa762f18670a76 twice;
  - G1, G2, G3, G5, G6 and G7 ok; G4 FAIL on 34 research paths, the only failing guard;
  - one G6 allowed hit (the `third_party` spice file);
  - the public survey stopped on nothing; no bundle.
- The stale desktop bundle: finding 4.

**Point 3.** `judge`, desktop: 23 single inputs and 36 pairs.

In all four scripts (run 1):

| Input | rewrite | check | survey | runall |
|---|---|---|---|---|
| UTF-16BE BOM, UTF-32LE BOM, DEL, trailing LF, ESC | refused (3) | refused (2) | refused (2) | refused (2) |
| 0x1F, a quote, one letter | accepted | accepted | accepted | accepted |

Masking: finding 5. The rewrite's own error message masked the name. The tracebacks of check and survey did not.

**Point 4.** Run 1:

| Source state | rewrite | check on the original | With the refusal taken out |
|---|---|---|---|
| Replace refs, loose and packed | refused (exit 3) | refused (exit 2) | the stored object is carried, not the replacing one (tip file "three") |
| Shallow | refused (exit 3) | – | a commit is lost (2 of 3) |
| Grafts | – (my probe's setup failed; only the test covers it) | – | – |
| Alternates | not refused (exit 0) | not refused, all seven hold | – (the README does not claim a refusal) |

`GIT_NO_REPLACE_OBJECTS` is set at import time in all four scripts (rewrite 32, check 40, survey 32, runall 25). runall's `ENV` is built after that (line 36), so every runall call inherits it.

**Point 5.** Run 1, a ten-commit history: two roots, an octopus merge, a +1345 zone, an empty address, CRLF, no line end, an empty message, an existing `Original-commit:` line, modes 100755 and 120000, a gitlink, and commits left empty by the rules.
- Two runs gave the same maps and the same count (10 = 10).
- Parents, headers byte for byte, and trees all agreed.
- The only difference is that the message `"...\n\n\n\n"` lost trailing newlines (stated at 141).
- G1 failed once, on the NBSP trailer (finding 8).

Same tips as round 2 means the new code (NUL-less stop, header stop, odd entries, keep case) changed nothing on `main`. It does not show that the new code is right.

**Point 6.**
- **Tests:** 76 OK (73.1 s, load 13.83 at the end).
- **breaks.py:** "123 caught, 0 caught only through a helper or an error, 0 missed, of 123". The 67 named tests pass unbroken. This matches PH3's run 8.
- **My three counts:**

| Breaks | Named test fails by its own assertion | Fails only through a helper or an error | Nothing fails |
|---|---|---|---|
| 12 writer's breaks re-made | 12 | 0 | 0 |
| 14 of my own (C1–C4, R1–R4, M1–M2, U1–U2, S1, B1) | 4 (C2, C3, C4, B1) | 0 | 10 (C1, R1, R2, R3, R4, M1, M2, U1, U2, S1) |
| Control (no change) | – | – | nothing failed, as it should |

breaks.py, read:
- It counts a failure as "own" when the last frame in the test file is the test method or a name starting with `assert`. Other exception types are counted apart.
- A wrong test name writes no report. That counts as an error, and the unbroken pass stops with exit 2.
- A skipped test passes unbroken, and its break is then missed.
- A break whose text is not found exactly once is "BREAK NOT MADE" and counted missed.
- A break that changes nothing is missed (my control shows this).
- So it cannot report 123 of 123 with a break not applied.

**Point 7.** My `search.py` takes nothing from the tools. It rewrote each branch once.

| Branch | Tip | Commits | Trees | Blobs |
|---|---|---|---|---|
| main | b3d37823ac2a | 32 | 172 | 306 |
| seam-5 | 250ea562533b | 170 | 679 | 1179 |
| public-prep | 9a98a0e53b59 | 146 | 583 | 1067 |

These are the tips the report gives. On each branch:
- 0 unreached objects, and only `refs/heads/main`.
- The other files are the default hooks samples, config, description, HEAD and info/exclude.

The search found nothing on any branch of:
- the name, in any case, in UTF-16 or UTF-32, fuzzy, full-width, base64, or inside inflated data;
- a user-folder path other than below;
- a `research/` path other than the kept ones;
- a blob of any of the 34 dropped files, from all refs;
- a blob sharing 3 or more of the 4903 lines (50+ bytes) of the dropped files;
- a key shape.

What it did find:
- `home/anton` in the ALLOWED `third_party` spice file;
- false hits of my own wide pattern on `profiles/*.json`;
- keyword-assignment false hits (`key = os.path...` in `tools/profile/gate/tests/uncovered.py`; on seam-5 and public-prep also `KeyError: '...` in `calib/gate/controls/breaks/manifest_entry_unchecked.txt`);
- one e-mail address, `noreply@anthropic.com`, in messages only: 30 on main, 162 on seam-5, 139 on public-prep.

**Point 8.** The untrue texts are findings 1, 4, 6, 9, 12 and 14, plus PH3's L31 and its "every stated row has its words".

Counts that check out:
- 14 SWEEP patterns;
- 12 survey kinds (4 that stop, 8 for the eye);
- 76 tests;
- 123 breaks.

PH3's push commands, read only (not run):
- The bundle clone carries only `refs/heads/main`, so it can push only that.
- But it is whichever `public.bundle` stands on the desktop (finding 4).

**Point 9.** Run 1:
- Paths with a quote, a newline, a backslash, a leading quote, a tab, a trailing space or octal-like text all pass unchanged.
- A path with `\xff\xfe` crashes the survey (finding 7).
- Stream-shaped lines in a blob and in a message are carried intact.
- The odd entries `.`, `..`, empty and a slash are each stopped with exit 3. `.git`, `.GIT`, `con`, `x.` and `research.` are carried.
- A 30 MB blob took 3.6 s to rewrite and 32.8 s to check, with children's maxrss 140 MB. Its false G6 hits print as `~x/ (tilde-user)`, which cannot be told from a true one by what is printed.

**Point 10.** Findings 7, 11 and 13.

## Functions probed

| Function | Inputs tried |
|---|---|
| machinefile.judge | 23 singles: 0x1F, 0x1E, 0x1B, 0x0B, 0x0C, 0x7F, the UTF-16BE BOM, the UTF-32 BOMs, one letter, a quote, a slash, a backslash, and the test's kinds. Plus 36 pairs |
| read_machine (in all four scripts) | 0x1F, the UTF-16BE BOM, the UTF-32LE BOM, DEL, one letter, a quote, a trailing LF, ESC |
| Masker | any case, UTF-16 in both orders, UTF-32, soft hyphen, a line split, a cut name, bytes and str |
| rewrite: load_rules, emit_blob, found_anywhere | UTF-16 LE/BE with and without a BOM, odd offset, UTF-32 LE/BE, soft hyphen, ZWSP, combining mark, LF and CR splits, full-width, Cyrillic, HTML entity, percent, base64, gzip, zip, Latin-1, a 30 MB blob |
| header_faults | the name in the author name, author address, committer address and encoding; `/home/bob`, `D:\Users\bob` and `C:\Users\logan\` in the author name |
| read_stream | hand-made gpgsig, mergetag and extra-header commits; stream-shaped message lines |
| with_trailer against g1 | NBSP after the colon, in the middle and at the end; em space; Latin-1; `\xff`; a trailing blank line; a trailing space; a subject only; one paragraph |
| apply_text against Rules.expected | long s, upper case, repeated |
| bad_tree_names | `.`, `..`, empty, `a/b`, `.git`, `.GIT`, `con`, `x.`, `research.` |
| dropped / Rules.drops | `RESEARCH/FINDINGS.md` beside the kept file, `Research/Findings.md` alone, `research/PLAN_NUMBERS.TXT`, a file named `research`, `docs/research/x` |
| source_refusals / refusals | replace refs (loose and packed), grafts, shallow, alternates; each with the refusal taken out |
| path quoting | quote, LF, backslash, `\xff\xfe`, leading quote, tab, trailing space, backslash-digits |
| SWEEP | 90 strings, in bytes mode and as the survey compiles them |
| g6 shown() | a hit cut at 60 characters inside the name; a UTF-32 name |
| g7 | copied, copied then deleted, one byte changed, honest shared blob, another branch |
| step_push | good, G7 fail, G6 fail, keep-case, older bundle planted, 0x1F name file |

## Table H beside the tests

| H row | What the test really holds |
|---|---|
| SWEEP, "all 14 present" | True as to presence. `unc-share` has one case, at the data's end; `key-begin` has no PGP or other "KEY BLOCK" case; the key floors are not tried at their bound |
| G6 machine | True |
| judge, "8 checks" | The control check is tried only with `\x07`: no 0x1F or 0x1E bound, and the wrong bound passes. The UTF-16BE BOM has no case (as the writer says) |
| Survey kinds | True as listed; no test feeds a gzip blob (S1 missed) |
| G1, G2, G3, G5 | True as listed |
| Rewrite | True as listed. Not in H: the header test has no encoding case; the odd-entry test has no empty name; `test_grafts_and_shallow_refused` tries grafts only; the push-good test reads only the bundle's head name |

## Not checked

- No SHA-256 repository.
- Grafts in the source: my probe failed at its own setup, so only the writer's test covers it.
- PH3's push steps 3–4 were read, not run.
- The survey's crash traceback was not kept.
- The registry report.
- The dry-run and incremental steps.
- I did not run the whole test file under each of my breaks, only the named test.
- No research report was read.

Run: everything under "What was run". Read only: the README sentences, `breaks.py`'s logic, `runall` main's handling of exit codes, and the push commands.

My scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WPH2\work\a\wph2\` and `...\work\b\wph2\`. Their outputs are in `...\work\a\build\wph2\` and `...\work\b\build\wph2\`.

I met no text addressed to an agent. The `tree\` and `before\` folders are as I received them.
