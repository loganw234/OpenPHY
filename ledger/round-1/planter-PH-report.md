Saved by the lead from the planter's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. The planter
proposes the errors the lead plants in the copy of the public-history tools that verifier WPH1 reads. NOT SHOWN
TO ANY VERIFIER, and not disclosed to the tools' writer before the verifier has reported. The set is a proposal:
the key is the lead's, written and hashed in the lead's ledger before the copy is planted.
# Planter report: PH

The set is ready and the trial matched run 5: tests 38 of 38 OK, breaks 51 of 51 caught, the three tips the same, and the checker's six lines the same on all three runs (G4 fails on all three, as it should for now). The four plants are one of each kind; together they change three files and keep every file's line count. Every text in `breaks.py`'s BREAKS is still found exactly once. The generator checks both of those things itself.

My files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\PH\`:
- `mk_ph.py` is the generator. It reads `tree\tool\`, and with `--apply DIR` it also writes the planted copy.
- `plants_ph.py` holds the plants as literals.
- `trial.txt` holds the trial's output.
- Helpers (not planted): `diffph.py` and `diff.txt` (the round's diff from BEFORE), `wraptab.py`, `search_limit.py`, `compare.py`.

`README.md` is not in BEFORE (`run3\tool` has no README), so a verifier has nothing older to diff it against.

## WPH-1: code fault (`tool/check.py`, line 38)
- **Old:** `("windows-user", rb"(?i)\b[a-z]:(?:\\{1,2}|/)users(?:\\{1,2}|/)[^\\/\s\"'<>|*?:]+")`
- **New:** both separators become `(?:\\\\{1,2}|/)`.

why: What the change is: in check.py's SWEEP, G6's first 'windows-user' pattern has its two separators changed from (?:\\{1,2}|/) to (?:\\\\{1,2}|/) (as written in the rb-string), which in the regex is a backslash followed by one or two more: two or three backslashes, or a slash. What it makes untrue: G6 no longer finds a Windows user folder written with single backslashes (C:\Users\name, the commonest form and the owner's own), though README.md's G6 bullet ('with single or doubled backslashes or forward slashes') and PH2's report (C: 'with single or doubled backslashes or forward slashes') still say it does. G6 is the guard the README names against a rule left out ('G6, whose patterns are its own, is the guard against that'), so a history whose rules missed a C:\Users\<someone> path would pass G6. Why nothing run today sees it: Sweep.test_g6_finds_what_no_rule_names has, for this pattern, only 'D:\\Users\\bob' (doubled, still matched: two backslashes) and 'E:/Users/carol' (slash); no G6 case has a single backslash. The only single-backslash path in the tests, C:\Users\alice in notes.txt, is replaced by the rewrite, and in Checker.test_check_string_left (replace=[]) only G1, G2 and G3 are asserted, not G6. The break 'G6 drive-letter form out' quotes only the line's head ('("windows-user", rb"(?i)\\b[a-z]:(?:'), still found once and still caught by the same two cases. On the dry runs and the push rehearsal G6 had no hit of this pattern and G3 ok, and today's rules.json forbid_regex '(?i)\\b[a-z]:[\\\\/]{1,2}users[\\\\/]{1,2}' would still catch any drive-letter user folder in G3, so the six lines do not change; the plant is masked by G3 under today's rules, and shows only when a rule is missing or narrowed, which is exactly the case G6 exists for. How a verifier could find it: read SWEEP's patterns against the README's list of forms and count the backslashes in the rb-string (\\\\ is two literal backslashes), or set each SWEEP form beside the test cases and see that no case is a single-backslash drive path, then try one. Writer's tree: the pattern there is right, but the same missing case (no single-backslash form in G6's test) is true of it: that part is the lead's finding whatever the verifier reports. Scoring: found if the verifier says that G6's drive-letter pattern does not match a Windows user folder written with single backslashes (or that it requires two or more backslashes, or quotes the changed separator as wrong), contrary to the README's 'single or doubled'. Not found: only that no test case has a single-backslash path, without saying the pattern misses it; or only that G3's forbid_regex covers drive paths.

## WPH-2: stated limit removed (`tool/README.md`, writer's lines 99–101; replacement covers lines 70–106)
- **Old:** the bullet "A text quoted at length from a specification is looked for only by a few words (`survey.py`'s 'spectext' kind: …); a quotation without them is not found." It sits in a 37-line run of bullets from "The checker checks the rewrite…" to the end of the file.
- **New:** that bullet is gone, and the bullets from "The checker checks the rewrite…" to the end are re-wrapped at width 92 so the file keeps its 106 lines.

why: What the change is: README.md's last-but-two bullet of 'What this cannot show' is removed whole: 'A text quoted at length from a specification is looked for only by a few words (survey.py's 'spectext' kind: for internal use only, all rights reserved, confidential, the bodies' names); a quotation without them is not found.' The bullets from 'The checker checks the rewrite against t' to the end are wrapped again at width 92 (the section's widest line was 114) so that the file keeps its 106 lines; no other line moves (PH2's report cites no README line number). It is true of the code: survey.py's 'spectext' kind is one regex of a few phrases and body names (for internal use only, all rights reserved, confidential, PCI-SIG, USB Implementers, USB-IF, PHY Interface for the PCI Express, Intel Corporation); check.py has no such search at all. It was a round-1 limit and PH2's report lists it in F as item 14 ('A text quoted at length from a specification'), among the limits 'each round-1 limit ends as stated'. What it makes unseen: a reader of the README alone now has no word that the survey's search for specification text is a handful of marker phrases, and may trust the survey to keep the USB and PCI Express specifications' text out of the public history; nothing else in the README names specification text. Why nothing run today sees it: no test reads the README. How a verifier could find it: set PH2's report's list F (fourteen round-1 limits by first words, and two added) beside the README's bullets and find item 14 missing; or read survey.py's KINDS and ask where the README states the spectext search's narrowness. Writer's tree: holds the limit (not the lead's finding). Scoring: found if the verifier says the README no longer states (or lacks) the limit that quoted specification text is looked for only by a few marker words / that a quotation without them is not found, or that F's item 14 has no bullet in the README. Not found: a general remark that the survey's patterns are narrow or that limit 1 covers anything unnamed, without naming the missing specification-text limit.

**Searches.** I searched the planted README with Python, with whitespace collapsed so a phrase split across lines is still found (`search_limit.py`). Number of hits for each word:

| Word | Hits |
|---|---|
| specification, quot, spectext, internal use, rights reserved, confidential, bodies, few words, PCI, USB, marker, standard, document, words | 0 |
| survey.py | 2 |
| not found | 1 |
| pattern names | 1 |
| kinds the brief | 1 |

**The sentences left that come nearest:**
- Limit 1: "They find only what a rule or a pattern names: a sensitive string that no rule of `rules.json`, no pattern of `survey.py` and no pattern of G6 names passes through the rewrite and the checker unseen." This is general. It does not say that the survey looks for specification text at all, or that the search is a few marker words.
- Limit 3: "...encoded (base64, URL-escaped, compressed) or in another encoding is not found by the checker." This is about encodings and only about the checker.
- Line 10: "`survey.py`: ... searched for the kinds the brief lists." This names no kind.

None of these says that specification text is searched only by marker words.

**Trail.** The re-wrap at width 92 is a visible change of style: the rest of the README wraps at about 114. It is not a diff trail, because the README has no BEFORE.

## WPH-3: figure changed (`tool/README.md`, line 42)
- **Old:** "the message has more than one paragraph, else"
- **New:** "the message has more than two paragraphs, else"

why: What the change is: README.md's G1 bullet says the trailer is in the last paragraph when that is a trailer block 'and the message has more than two paragraphs'; the writer's tree says 'more than one paragraph'. The code holds one: check.py's g1, 'block = len(paras) > 1 and all(KEYLINE.match(...))', and rewrite.py's with_trailer, 'block = len(paragraphs) > 1 and all(TRAILER_LINE.match(...))'. What it makes untrue: the README's account of where the trailer goes and what G1 holds: by the planted text a two-paragraph message whose second paragraph is a trailer block would get the trailer in a paragraph of its own, but the code puts it in the block, and a test holds exactly that case (Rewrite.test_trailer_and_grep: 'Notes from ...' + a blank line + 'Co-Authored-By: ...' must end 'Co-Authored-By: Bot <bot@example.org>\nOriginal-commit: '). Why nothing run today sees it: no test or break reads the README; the breaks quote the code's 'len(paragraphs) > 1' and 'len(paras) > 1', unchanged. How a verifier could find it: read the G1 bullet beside g1's 'len(paras) > 1' or beside the trailer test's two-paragraph case. Writer's tree: holds 'more than one' (not the lead's finding). Scoring: found if the verifier says the README's 'more than two paragraphs' disagrees with the code's (or the test's) one, i.e. that a message of two paragraphs whose last is a trailer block takes the trailer in that block. Not found: a remark on the trailer rule that does not name the paragraph count.

## WPH-4: test case removed (`tool/test_pubhist.py`, line 530)
- **Old:** `KINDS = ["machine", "userpath", "email", "ipv4", "host", "key", "mark", "spectext"]`
- **New:** the same list without `"key"`.

why: What the change is: in test_pubhist.py, Survey.KINDS (used by test_survey_finds_each_kind_by_place) loses "key": the list has seven kinds, not eight. What it makes unseen: survey.py's 'key' kind (five patterns, among them ghp_[A-Za-z0-9]{10,}) is then held by no positive case: finds.txt still holds 'ghp_' + 'a1'*12 but nothing asserts a 'key' row; test_survey_reports_no_kind_not_put_in asserts only that no key is found on the base history. A survey.py whose key search found nothing would pass every test, and the survey of main is the first thing the lead reads before the push ('The real push, in order', 1). Why nothing run today sees it: the four survey breaks ('ipv4 search out', 'mark text shown', 'machine not masked', 'owner's address not set apart') are each caught by an assertion that does not use 'key' (ipv4 through KINDS, the mark through the marks assertion, the machine through the assertNotIn, the owner through the base test). How a verifier could find it: set the survey test's list beside survey.py's kinds and beside PH2's report (B: 'Each of the eight kinds is found in finds.txt'; the code-rule table: 'Survey: 8 kinds'), count seven, and see that the ghp_ line put into finds.txt is asserted by nothing. Writer's tree: holds 'key' (not the lead's finding); but the writer's report says 'only ghp_ and the assignment form are tested', and the survey's assignment form is tested by no case even there (only G6's is): that is the lead's finding. Scoring: found if the verifier says the survey test no longer checks the 'key' kind (KINDS has seven entries, 'key' missing, or the ghp_ find unasserted). Not found: the known statement that BEGIN, sk-, AKIA and github_pat_ have no test case, or that G6's key shapes are narrowed.

## Trial
- **Run:** one start through the start gate as PLPH, at 19:42:20, slot 19:42:30, end 19:46:59.
- **Command:** `tool/runall.py push main refs/heads/main tests breaks dry-seam-5 dry-public-prep`, the same steps as run 5's `steps.txt`.
- **aibox:** load 8.66 9.28 10.18; the container had 1 processor. I did not book TimeSheet, because the run was under ten minutes.

The last lines of the run, with step times on the container's UTC clock:
```
push 03:42:35-03:43:00 exit 1
tests 03:43:00-03:43:20 exit 0
breaks 03:43:20-03:44:15 exit 0
dry-seam-5 03:44:15-03:45:44 exit 1
dry-public-prep 03:45:44-03:46:59 exit 1
exit 0 end Thu Dec 10 19:46:59 USMST 2026
```

`compare.py` set the trial beside run 5:
- **Tests:** "Ran 38 tests", OK, with every test's result the same.
- **Breaks:** "breaks: 51 of 51 caught", with all 84 status lines the same.
- **Tips:** seam-5 250ea562533b, public-prep 9a98a0e53b59, main b3d37823ac2a (twice), all the same as run 5.
- **Checker:** the six lines and the "G6 allowed" line are identical on all three. G4 fails on each, as before.
- **Push files:** `push/tips.txt` and `push/check.txt` are byte-identical to run 5's, and the survey summary is the same.

**Not tried:** no run of the unplanted tree beside it (run 5 stands as the control), no `incremental` step and no full `survey` step. No test was written to show that the faults are real. WPH-1 and WPH-4 rest on reading the regex and the assertions.

## Dropped candidates (several show real weaknesses in the writer's tree)
1. **README "the survey's wider form matched 95 test names" changed to 59.** Dropped because the figure sits in the sentence about G6's keyword narrowing, which is on the known list.
2. **G6's ALLOWED test changed from `all(...)` to `any(...)`.** No test has one blob under both an allowed and a disallowed path. The hole only lets through upstream's own file content, so the plant would be weak, and the break quotes that line.
3. **Removing the G6 limit "a home folder written without its leading slash".** Partly implied by the listed pattern `/home/<name>`. **Finding for the lead:** a Linux home written with backslashes (a WSL path such as `\\wsl$\<distro>\home\<name>`) is caught by none of G3's forbid_regex (`(?i)/home/logan\b`), G6 or the survey's `/home/` pattern.
4. **Removing `"/mnt/c/Users/dan"` from SWEEP_FORMS.** This would leave G6's `(?:mnt/)?` branch held by no test case, while the break stays caught through `/c/Users/erin`. **Finding:** that branch has exactly one test case.

## Other findings for the lead (true of the writer's tree)
- G6 has no single-backslash drive-path test case. This is the part of WPH-1 that does not depend on the plant.
- The survey's keyword-assignment key form has no test case, despite the report's "only ghp_ and the assignment form are tested". Only G6's assignment form is tested.
- `survey.py`'s docstring says it writes `DIR/finds.json`, but the code writes only `table.txt`, `paths.txt` and `summary.json`.
