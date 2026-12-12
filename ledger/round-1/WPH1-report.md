Saved by the lead from WPH1's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WPH1 is the verifier
of the tools for the public history (brief-WPH1.md), on a copy of the tools in which the lead had planted four
errors (key-WPH1.md, hashed in the ledger before the copy was planted; not shown to the verifier). Its line numbers
are of that copy: the README there has 103 lines where the writer's has 106 (from line 99 on, the writer's numbers
are three higher). The report's "&gt;", "&lt;" and "&amp;" are as the message carried them. Private, as the whole
ledger is: it holds the owner's address and the made-up and real names its searches met.
# WPH1 report: the tools for the public history

I ran two jobs on aibox, both through the start gate, booked as B1180 (since released):
- **Run 1**, in `work\a`: 20:03 to 20:19 by `date`. Load 14.66 at the start and 11.07 at the end; the container had 1 processor. It ran `runall.py` with all its steps plus `--keep`, then `runall.py push main refs/heads/main --keep`, then my own scripts `wph1/own.py`, `syn.py` and `mybreaks.py`.
- **Run 2**, in `work\b`: 20:21 to 20:29. Load 11.7 to 12.4. It ran `wph1/syn2.py` and `follow.py`.

My scripts are in `...\verify\WPH1\work\a\wph1\` and `...\work\b\wph1\`. Their outputs are under each run directory's `build\wph1\`: `own.txt`, `syn.txt`, `breaks.txt`, `syn2.txt`, `follow.txt`.

In both runs `mask.txt` lists no file under `build\` holding the computer's name, in any case or with separators inside it. `tree\` and `before\` were not written to.

**On the real history I found nothing private in the three rewritten branches or in the push bundle.** The real faults are in what the tools would let through on other inputs, and in what the text claims. In 29 of 91 made-up cases a private string was still in the rewritten repository and `check.py` said "check: all six hold". Most of these are spellings the README admits (split, encoded, another encoding). Findings 1 to 6 are the ones that matter.

## Findings, most serious first

1. **G6's drive-letter pattern does not match a single backslash, though the README and PH2 say it does.** `check.py` line 38 has `rb"(?i)\b[a-z]:(?:\\\\{1,2}|/)users(?:\\\\{1,2}|/)..."`. As a regular expression that requires two or three backslashes, so the commonest Windows spelling, `C:\Users\x\`, is never seen by G6.
   - I showed it on the desktop with `work\rxprobe.py` (regular expressions only): `C:\Users\other\x`, `c:\users\x`, `C:\Users\logan`, `\\?\C:\Users\x\y` and `C:\Users\LOGAN~1\x` all give G6 nothing.
   - On aibox the file name `C:\Users\zed\f.txt` (case n-odd-names) failed only G3; G6 said ok.
   - README line 58 says G6 finds "a Windows user folder under any drive and user, with single or doubled backslashes or forward slashes". PH2 section C says the same.
   - The tests never try a single backslash: `ELSEWHERE` and `SWEEP_FORMS` (test lines 463 and 471) use only the doubled and forward-slash forms, so neither the tests nor the break "G6 drive-letter form out" can see the fault.
   - **Effect:** today G3's rule regex catches this form, so nothing gets through. But G6 is the guard meant to catch what the rules miss, and for this form it does not. If the rule were narrowed or removed, another user's `C:\Users\<name>\` (or the owner's own path with no trailing separator, on another drive) would pass both. This could let something private through, and the README text is untrue.

2. **A replace ref in the source is followed silently by both the rewrite and the checker.** In run 2 (`syn2.txt`) the source had `refs/replace/<main tip>` pointing to another commit.
   - `rewrite.py` exported the *replacement's* tree and message under the original's `Original-commit:` hash.
   - `check.py` read the same replaced objects, and all six held.
   - **Effect:** a commit's content is swapped and the checker cannot see it. When the replacement's parent was the replaced commit itself (run 1, case m-tag-note-branch-loose), `rewrite.py` exited 0 and left a repository with no `refs/heads/main`; check then failed.
   - Neither tool passes `--no-replace-objects`, and the README states no such limit.
   - Today's bundle has no `refs/replace/` (orig refs: main, public-prep, seam-5), and the README's push procedure bundles only named refs. So this cannot happen today; it is a fault invisible on today's inputs. It could change a commit while all six say ok.

3. **A machine file with a line end defeats every search.** `rewrite.py` line 40, `check.py` lines 106 and 386 and `survey.py` line 97 use the file's bytes raw, unstripped.
   - With `machine-name.txt` holding "NAME\n" (or "NAME\r\n"), the name in a blob stayed in place and all six held (cases nl-machine-file and crlf-machine-file).
[cut from the public copy: a private matter; 1 line]
   - This could let the name through.

4. **Spellings that every tool misses while check says all six hold** (point 1 table below). Most are covered by README lines 62-63 and 73-76 ("split ... escaped ... another encoding"). These are **not** stated:
   - UTF-16BE with the name as the last characters of the blob (cases m-u16be-end and m-u16be-bom-end). The same text in mid-file is caught, but only by a one-byte shift of the UTF-16LE pattern.
   - `C:\Users\logan` (and `C:/Users/logan`) in UTF-16LE with no trailing separator.
   - `/home/logan` in UTF-16LE.
   - `/users/logan/` in lower case.
   - `\Users\logan\` with no drive letter.
   - The UNC form `\\HOST\c$\Users\logan\`.
   - `C:\Documents and Settings\logan\`.
   - `~logan/`.
   - The directories `c/Users/logan/x.txt` or `snap/home/logan/x.txt`: each name sits in its own tree object, so G3 and G6, which search names one at a time, never see the full path.

   README line 68 says only what "no pattern of `survey.py`" names passes unseen. But `survey.py`'s third pattern names `\Users\logan\`, `/users/logan/` and the UNC form, and the checker still passes them. These could let something through.

5. **Nothing stops on a survey find.** `survey.py` always returns 0 (line 248), so in `runall.py` line 302 the condition `res["survey_exit"] == 0` can never fail.
   - `runall.py push` also builds `build/push/public.bundle` whatever the check says: it ran at line 299 after a FAIL in my run (bundle_exit 0, check_exit 1).
   - README line 24 does say the lead reads the table. It does not say that a find stops nothing, or that a bundle is left beside a failed check.
   - This could let something through if the table or `check.txt` is not read by eye.

6. **A limit the first report listed has been taken out of the README.** PH1's item 14, "A text quoted at length from a specification" (specification text found only by a few marker words), is not in `tree\tool\README.md`. I searched it with Python for "specification", "quoted at length", "spectext" and "marker": no line holds any of them.
   - PH2 section F still lists it as stated.
   - The limit is still true: `survey.py` line 41 is a fixed list of phrases.
   - This only makes the text untrue, but it hides a limit about what could get through.

7. **README line 42 is untrue.** It says the trailer joins the last paragraph only "when ... the message has more than two paragraphs". The code joins it at more than one paragraph (`rewrite.py` line 155, `check.py` line 259). Run 2 showed "Two paragraphs\n\nSigned-off-by: …" becoming "…Signed-off-by: A <a@example.org>\nOriginal-commit: …". Text only.

8. **`check.py` prints the machine string.** G4's line lists the paths that differ (line 347), taken from the expected tree unmasked. Given `--expect-tree` on an original that holds a dropped file named with the string, `check.py` printed the made-up name (run 1, point 9). `runall.py` masks its own logs, but README step 3 and PH1's push commands call `check.py` directly. This could print the private name.

9. **The writer's tests hold less than their claims.**
   - PH2 B says "each of the eight kinds is found". The test's `KINDS` list (test line 530) has 7: `key` is put into `finds.txt` but never asserted.
   - PH2's table claims "count" among G1's cases, but no test changes the number of commits. "No two name the same one", "a path missing" (G2), "reached object missing" (G5), a type change and a gitlink change have no case either.
   - README lines 16-18 ("a made-up broken rewrite for each case of each guard") are untrue.
   - Of my 13 breaks (plus one control with no change), 9 were not caught by any test: G6 without its UTF-8 machine pattern; G1 count not compared; G1 duplicate trailers not seen; G2 missing path not seen; G5 reached-but-missing not seen; G3 forbid_regex made case-sensitive; rewrite never quoting a path; survey without its UTF-16 machine search; rewrite dropping the `encoding` header.
   - These make the text untrue, and some could hide a future fault.

10. **`breaks.py` counts a helper's assertion as a catch.** The break "empty commit skipped" makes `fast-import` fail. `Rewrite.test_one_commit_for_each_and_empty_kept` then fails in `good()` (test line 146: `assertEqual(code, 0)`), not in its own count assertion, and `breaks.py` line 149 counts it as caught.
    - Also, if a named test failed on the unbroken scripts, every break naming it would print "caught": the check at line 127 only adds to `bad` and does not skip them.
    - Text and harness only.

11. **Smaller items:**
    - `rewrite.py` passes through a tree entry named `..` (`up/..`) and all six hold (run 2). Nothing refuses a path that git refuses to check out.
    - The replacement works inside longer words (`xxTESTBOX-Q7yy` becomes `xx<machine>yy`). Not stated.
    - Author and committer names and addresses are never rewritten, and the rewrite does not stop on a replace string in them. Only G3 catches it, as all five header cases showed. G6 never reads headers. Neither is stated.
    - `survey.py` searches header addresses but not header names (made-up name in the author name: no row). Its docstring promises `DIR/finds.json`, which is never written.
    - G6's `ghp_` and `sk-` length floors (20) are higher than the survey's (10 and 16). README line 64 states only the narrowing of the keyword form.
    - `git log --grep=<hash>` also finds a commit whose message cites that hash (case "Names another"), so README line 34's "finds the commit" can mean more than one commit.
    - G6's tree parser assumes 20-byte ids (`i = nul + 21`, `check.py` line 423); on a SHA-256 repository it would fail, which is safe.

## My list of limits (`work\my-limits.md`, written before reading the README) against the README

| # | Limit | Ends |
|---|---|---|
| L1 | A UTF-16 blob without a mark decodes as UTF-8 and passes the rewrite unchanged, with no stop | a finding: README 78-80 says only that "a replace string in a kept blob that does not [decode]... stops the rewrite" |
| L2 | The rewrite's stop looks only for UTF-8 bytes | stated at 73-74: "as bytes in UTF-8 (...), and by the checker also in UTF-16LE" |
| L3a | G6's patterns are not applied to UTF-16 | stated at 62-63: "a form its patterns do not name (another encoding, ...)" |
| L3b | G3's forbid_regex is not applied to UTF-16 | a finding (73-74 says "a string is found ... by the checker also in UTF-16LE" without excepting patterns) |
| L4 | UTF-16BE is caught only by a byte shift; missed at the end of a blob | stated at 75: "in another encoding is not found by the checker" |
| L5 | Compressed content is not searched by the checker | stated at 75-76: "nothing looks inside images, fonts or other compressed forms" |
| L6 | Headers are never rewritten and the rewrite does not stop on them | a finding |
| L7 | G6 searches messages, not headers | a finding (line 60 only describes what G6 searches) |
| L8 | The home path is not replaced without its trailing separator, on another drive, or with doubled backslashes (G3 must stop it) | a finding |
| L9 | Spellings outside every pattern (lower-case `/users/`, no drive, UNC, Documents and Settings, `~logan`, directories split over trees) | a finding (line 68 claims survey-named strings are seen) |
| L10 | G6 misses a single backslash | a finding (line 58 claims the opposite) |
| L11 | Percent and JSON escapes | stated at 74: "encoded (base64, URL-escaped, compressed)", and 63: "a split or escaped string" |
| L12 | The name split by a NUL or a line break | stated at 63: "a split ... string"; at 74: "split across lines" |
| L13 | Replaced inside longer words | a finding |
| L14 | A machine file with a line end, space or BOM | a finding |
| L15 | Only one machine name and one user folder | stated at 68: "a sensitive string that no rule ..., no pattern ... names passes ... unseen" |
| L16 | G6's key shapes are few, with raised floors | partly stated at 63-64: "the key shapes are the survey's narrowed to an assignment"; the raised floors are a finding |
| L17 | Addresses, IPs and hosts are only in the survey | a finding (with L18) |
| L18 | The survey always exits 0; a find stops nothing | a finding (24-25 says only the table "is read by the lead") |
| L19 | The survey does not search header names | a finding |
| L20 | `finds.json` is promised and never written | a finding |
| L21 | The drop rule is a case-sensitive prefix; a research file renamed or copied out of `research/` stays | a finding |
| L22 | A missing or wrong rule passes G1 to G3 | stated at 70-72: "a rule that is missing or too narrow is missing from both, and G2 and G3 then hold" |
| L23 | G4 is only as good as its argument; tip only | stated at 51-52: "that the named tree is the right one"; at 87-88: "the earlier trees are judged only against the rules" |
| L24 | G5 ignores config, hooks, description | stated at 55-56: "hooks, config or other files of the repository's own directory, which a bundle or a push does not carry" |
| L25 | A gitlink is carried as is | a finding (83-84 states signatures, tags and notes only) |
| L26 | Trailing newlines of a message are dropped | stated at 81-82: "a message's number of trailing newlines is not kept or checked" |
| L27 | ALLOWED is by path, not by content | a finding (60-61 only describes it) |
| L28 | G6 assumes SHA-1 ids | a finding |
| L29 | The fast-forward holds only with unchanged rules | stated at 94-96: "the rules are unchanged: a change of rule changes the hash of every commit" |
| L30 | `breaks.py` counts helper assertions | a finding |
| L31 | Nothing checks the bundle that push leaves; it is built after a FAIL | a finding |
| L32 | The "to" text of a rule is not checked | a finding (minor; G3 sees the result) |
| L33 | Replace refs are honoured by both tools | a finding |
| L34 | A `..` entry is carried | a finding |
| L35 | `check.py` G4 prints unmasked paths | a finding |

## The reports' own lists, item by item

**PH1's fourteen limits** (PH2 section F says all are stated):
1. Line 68: "They find only what a rule or a pattern names". Present.
2. Line 70: "The checker checks the rewrite against the rules, not the rules against the world". Present.
3. Line 73: "A string is found in the spellings searched for". Present.
4. Line 77: "Case is folded for ASCII letters only". Present.
5. Line 78: "A replacement is made only in a blob that decodes as UTF-8". Present.
6. Line 81: "The message check compares a message with its trailing line ends stripped". Present.
7. Line 83: "Signed commits and tags are not carried". Present.
8. Line 85: "Both scripts use the git they find". Present.
9. Line 87: "G4 compares the tip's tree alone". Present.
10. Line 89: "The registry report of the dry run works out gates/run's gate_hash". Present.
11. Line 92: "Same hashes from the same input are shown for two runs with one git version". Present.
12. Line 94: "A later rewrite is a fast-forward of an earlier one only when". Present.
13. Line 97: "The survey and the rewrite cover the branches named". Present.
14. "A text quoted at length from a specification": **not there. A finding (finding 6).**

**Items 15 and 16, marked mended:**
- 15 (unreachable objects, alternates, reflogs, grafts): G5 failed on each in tests and in my variants.
- 16 (the subject taken as a trailer block): `test_check_subject_trailer` and my break "G1 trailer place not compared" were caught.

**PH2's two added limits:**
- Line 99: "The survey's "first" and "last" commit of a find are positions in one topological order". Present.
- Line 101: "A commit of the rewritten history may not pass its own tests". Present.

**What the reports call unverified:**
- PH1, "survey.py has no unit test": two tests now exist, but `key` is not asserted (finding 9).
- PH1/PH2, "G4 has never held on real data": still true. G4 failed on all three in my run too (34 research paths). It held only on made-up histories.
- PH2, "http-alternates has no test": I ran it, and G5 fails with "objects/info/http-alternates exists".
- PH2, "fast-forward shown only by main inside seam-5": my run's incremental step agrees, and my made-up history with an octopus merge and two roots was also a fast-forward.
- The registry reimplementation and the "readers" search: not checked.

## The ten points

**1. Places and spellings.** 91 made-up cases. The rewrite stopped in 7. In 29 the thing was left in and all six held. Hit columns are from the guards' failure lines; for the replaced rows, G3 and G6 were read from the regular expressions.

| Case | Rules take it | G3 | G6 | README states the miss |
|---|---|---|---|---|
| Blob UTF-8, any case, inside a word | replaced | – | – | – |
| Blob Latin-1 | stop | – | – | – |
| UTF-16LE with and without a mark, mid and end | no | yes | yes | – |
| UTF-16BE mid | no | yes (byte shift) | yes | – |
| **UTF-16BE, name last** | no | **no** | **no** | 75, "another encoding" |
| UTF-32, base64, gzip, percent, `\u` escape, soft break, newline split, NUL inside the name | no | no | no | 63 and 74-76 |
| File name, directory name, gitlink path | stop | – | – | – |
| Subject, body, trailer | replaced | – | – | – |
| Message not UTF-8 | stop | – | – | – |
| Author/committer name and address, encoding header | **no, no stop** | yes | no | no (L6, L7) |
| Link target (120000), gitlink | replaced / carried | – | – | – |
| Tag, note, second branch, loose object in the source | not carried | – | – | – |
| Replace ref in the source | **carried as the original** | no | no | no (finding 2) |
| `C:\Users\logan\`, any case; `C:/`; `/c/`; `/mnt/c/`; dashed form; `\\?\`; `file:///` | replaced | – | – | – |
| Doubled backslashes (blob or message) | no | yes | yes | – |
| **Four backslashes** | no | no | no | 63, "escaped" |
| No trailing separator; another drive; CRLF end; split after `Users\` | no | yes | **no for `\`** | no (finding 1) |
| `/Users/logan/` | no | no | yes | – |
| **`/users/logan/`, `\Users\logan\`, UNC, Documents and Settings, `~logan`** | no | no | no | no (finding 4) |
| `/home/logan`, `/HOME/LOGAN` | no | yes | upper case: no | – |
| `home/logan/` with no leading slash | no | no | no | 63 |
| UTF-16LE `C:\Users\logan\` | no | yes | no | – |
| **UTF-16LE with no separator; `/home/logan` in UTF-16** | no | no | no | partly at 75 |
| **Directories `c/Users/logan/`** | no | no | no | no |
| Machine file with LF or CRLF | – | no | no | no (finding 3) |

**2. The rules against the world.** I read each pattern of `rules.json` and of SWEEP at its edges (`rxprobe.py`; results in the table above and in finding 1).
- The rules do not name `/Users/`, `/home/<other>`, other drives in the dashed and `/x/` forms, or a drive preceded by a letter.
- G6 ALLOWED:
  - `/home/zed` at the allowed path passes (by design).
  - `/home/logan` there passes G6 but fails G3.
  - A Windows path there fails.
  - The same blob also at another path, or moved to another path later, fails.
  - `/home/logan` in UTF-16 at the allowed path passes everything.
- The real survey of `main` found no kind the rules or ALLOWED do not cover: user paths only in the 7 calib breaks files (replaced), `/home/anton` and `~/` in third_party, `aibox`.

**3. What the rewrite keeps.** Made-up history of 18 commits: a mode-only commit, a commit emptied by the rules, one empty from the start, trailers already present, a message already holding `Original-commit:`, no line end, CRLF, trailing blank lines, a subject that looks like a trailer, two roots, an octopus merge, two time zones.
- Count, parents, headers and message less the trailer are byte for byte the same, except trailing blank lines (README 81).
- Two runs gave the same tip, and the early branch's rewrite is a fast-forward.
- Check: all six hold.
- On the real history my own comparison found no difference the rules do not name: seam-5 170 of 170 commits, public-prep 146/146, main 32/32. Headers, parents and messages less the trailer are identical. 295, 267 and 21 changed blobs are all exactly my own replacements. 72, 65 and 3 commits changed; 44, 35 and 7 merges; 1 root each.

**4. Each guard against its own words.**
- G4: given the rewritten repository itself as `--expect-tree`, G4 holds trivially. A missing rev, a non-repository or a blob id all FAIL with exit 1.
- G5: packed-refs, `refs/replace`, `refs/notes`, a detached HEAD, http-alternates, a worktree HEAD at a new commit, FETCH_HEAD to a loose commit, logs in a subdirectory, and alternates by environment variable all FAIL. Config, description and hooks holding the name pass (stated, 55-56), as does a commit-graph.
- Errors: a missing machine file gives "G6 FAIL", exit 1. A missing rules file gives a traceback with no `check:` line, exit 1. A wrong `--new-branch` gives FAIL, exit 1.
- Forged G1: a dropped commit is caught, and so is an added blank line before the trailer.

**5. My own search of the real rewritten branches** (`own.py` and `follow.py`; nothing taken from `check.py`, `survey.py` or `rules.json`). I searched every object, reachable or not; tree names; messages and headers; every repository file; the bundle.
- The computer's name, loosely spelled, in raw text and with NULs stripped, lines joined, percent and JSON escapes decoded, and gzip and PDF opened: **none** on all three branches and in the bundle.
- Paths under `research/` other than the three kept: none.
- None of the 34 blobs ever at a dropped path is present at any path. None of 4,713 long lines of those files is in a kept file or a message.
- User paths: only `/home/anton` and `~/` in third_party (ALLOWED), and `~/` in the PDF on public-prep.
- E-mail: only `noreply@anthropic.com` in Co-Authored-By trailers (Anthropic's) and the owner's header address `Logan@improperaperture.com`.
- IPv4 shapes: only section numbers (8.3.5.x, 8.4.1.6).
- Hosts: `self.home`, `threading.local` (code words) and `aibox`. No ssh target besides `aibox`.
- Keys: none. Assignments are code (`AUTH = ...`); the one base64-like run is a fixture string of x's.
- "logan" appears only as the owner's public name and GitHub location (`github.com/loganw234/OpenPHY`, `Logan W.` in PLAN.md, README.md, `docs/licence/*`, two messages quoting his rulings).
- The bundle holds only `refs/heads/main`, b3d37823ac2a: the same 510 objects as `public.git`.
- Not searched: inside images, fonts or zip, and base64 in real data.

**6. Can the tests fail.** 38 tests OK; `breaks.py` 51 of 51 caught; every named test passes unbroken.
- I remade 14 of the writer's breaks. 13 failed by their own assertion; "empty commit skipped" failed only through the helper `good()` (finding 10).
- Of my 13 breaks, 4 were caught (G1 trailer place, rewrite binary stop case-sensitive, check always exit 0, and G6's UTF-8 pattern only through... no: see the table below) and 9 were missed. The control with no change passed, as it should.

**7. Is the text true.** Findings 1, 6, 7 and 9; README lines 16-18 and 42 are untrue.
- Confirmed by run: 38 tests, 51 breaks, the tips (seam-5 250ea562533b, public-prep 9a98a0e53b59, main b3d37823ac2a, the same twice), bundle 2,142,797 bytes, survey of main 32 commits and 340 blobs with no machine find, PH1's 72 and 65 changed commits, `grep_found` 7 of 7.
- Step times: tests 40 s, breaks 2 min, check about 40 s on seam-5, at load about 14.

**8. The commands of the real push.**
- Only rewritten `main` is in the bundle.
- Nothing is written into the private repository, and nothing outside `build/` except `/tmp` for HOME.
- To be read by eye: the survey table (said at README 24), `check.txt` and its "G6 allowed" lines (the latter not said), and `tips.txt`.
- A new survey find stops nothing, and the bundle is made even after a check FAIL (finding 5).

**9. The tools' own safety.**
- Names with a quote, line feed, backslash, tab, non-UTF-8 bytes or a control character, and a blob shaped like import commands, all round-trip (G2 ok).
- A 40 MB blob is fine.
- `..` is carried (finding 11).
- `check.py` prints the name (finding 8). The survey masks it everywhere I tried, but does not search header names.

**10. Other.** Finding 2 (replace refs) and finding 3 (machine file line end).

## Functions probed

| Function | Inputs not in the tests or today's history |
|---|---|
| `rewrite.load_rules` | Machine file with LF and with CRLF |
| `rewrite.emit_blob` / `found_in_bytes` | UTF-16LE/BE with and without a mark, UTF-32, NUL-split, gzip, base64, 40 MB random |
| `rewrite.read_stream`, `unquote`, `quote` | Quote, LF, backslash, tab, `\xff`, control character, `..`, a replace ref, an octopus merge, two roots |
| `rewrite.with_trailer` | No LF, CRLF, trailing blanks, two paragraphs, an existing Original-commit line, a trailer-like subject |
| `rewrite.rewrite` headers | Name in author and committer name and address, and in the encoding header |
| `check.Rules.forbidden` / G3 | All spellings in the point 1 table |
| `check.g1` | Count off by one, forged blank line, shorter branch, wrong `--new-branch` |
| `check.g4` | Itself, a missing rev, a non-repository, a blob id, another branch |
| `check.g5` | Packed-refs, refs/replace, notes, detached HEAD, http-alternates, worktree, FETCH_HEAD, config, hooks, commit-graph, alternates by environment variable |
| `check.g6` | Single backslash, 4 backslashes, ALLOWED edges, UTF-16 at the allowed path, unmasked G4 path |
| `survey.main` | UTF-16BE, name in a header name or address, host and ssh forms, `finds.json` |
| `runall.step_push` | Check FAIL with the bundle still made; survey exit is always 0 |
| `breaks.main` | A break that fails only through a helper |

## PH2's table of code rules, each row beside what the test really holds

| PH2 row | What the tests hold |
|---|---|
| Drop | `under`, `exact` and `keep` have cases. The "binary under research" test asserts only exit 0, not that the file is gone. No case for `Research/`, a renamed file or a non-UTF-8 name. |
| Replace | Cases hold. The literal rule in the test rules is case-sensitive, so the real rules' `ignore_case` on a literal path has no case. Rule order has no case. |
| Stops | The three cases hold. The UTF-16 form, which does not stop, has none. |
| Trailer | Three cases hold. No line end, CRLF and an existing trailer line have none. |
| Commits, dates, hashes, fast-forward | Hold. No octopus merge, second root, mode-only commit or other zone. |
| G1 | **No case for count or for duplicates**; "every original named" is only incidental in 367. My breaks of both were missed. |
| G2 | Extra path, mode and blob hold. **A missing path has no case** (break missed); type and gitlink have none. |
| G3 | Cases hold. Case-blindness of the patterns has no case (break missed), nor of the UTF-16 search (break missed). |
| G4 | Only the failing side has a case. |
| G5 | **Reached-but-missing has no case** (break missed). http-alternates has none (acknowledged by PH2). |
| G6 | "7 SWEEP forms": SWEEP has 10. **The single backslash is never tried.** BEGIN KEY, `sk-`, `AKIA` and `github_pat_` are untested (acknowledged by PH2). The UTF-8 machine pattern has no case (break missed). |
| Survey | "8 kinds": the test asserts 7; `key` is not asserted. UTF-16 has no case (break missed). |

My 13 breaks, one by one (the test named for each, and whether it failed by its own assertion):

| My break | Test named | Result |
|---|---|---|
| G6 UTF-8 machine pattern out | `test_g6_finds_what_no_rule_names` | missed |
| G1 count not compared | `test_check_trailer_missing` | missed |
| G1 two naming one not seen | `test_check_trailer_missing` | missed |
| G2 missing path not seen | `test_check_blob_changed` | missed |
| G5 reached-but-missing not seen | `test_check_unreachable_object` | missed |
| G3 forbid_regex case-sensitive | `test_check_pattern_only` | missed |
| G1 trailer place not compared | `test_check_subject_trailer` | caught, own assertion |
| rewrite binary stop case-sensitive | `test_stop_on_string_in_binary` | caught, own assertion |
| rewrite never quotes a path | `test_replacements_and_drops` | missed |
| survey without UTF-16LE machine | `test_survey_finds_each_kind_by_place` | missed |
| rewrite drops the encoding header | `test_names_dates_kept` | missed |
| check exits 0 always | `test_check_extra_ref` | caught, own assertion |
| G3 UTF-16 search case-sensitive | `test_check_utf16_only` | missed |

(One correction to point 6 above: the 4 caught are G1 trailer place, rewrite binary stop case-sensitive and check exits 0, which is 3 of my 13 breaks, plus the no-change control passing as expected. So **10 of my 13 breaks were missed**, not 9 as written in finding 9 and point 6. The table is the record.)

## What I did not check

- The registry reimplementation and the "readers" search.
- Images, fonts and zip contents in real data, and base64 or encoded text in real data.
- A large or signed real history.
- A history of more than one author.
- A SHA-256 repository.
- G4 against a real verified public tree (none exists).

Everything in the point 1 to 4 and point 9 tables was run; the README and report comparisons were by reading plus Python byte searches. I met no text addressed to an agent outside the research reports, whose content is not repeated here.
