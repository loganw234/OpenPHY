Saved by the lead from LA1's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. LA1 is the writer of the tool that makes the ledger's public copy (the
worktree ledgerpub, tool/, a repository of its own at 2f49d99 with no remote), first round. A claim, not
evidence: no verifier has read it, and its real run (the real name file, a list of cuts) has not been made.
The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# LA1 report: the ledger's public copy, first round

The tool works on the real ledger, but freeze-1 can't be used as it stands. On the dry run the copy passes the history tools' `survey.py` with no find that stops (0 places), the checker's five guards all hold, and `rules.json`'s forbid and replace patterns find nothing in the copy. The one thing that blocks the real run: `round-1/brief-PLANTER.md` was edited after the freeze, not only appended to. Frozen at 8619 bytes, it was 8623 bytes at 09:52:29, and its first 8619 bytes no longer match the freeze's hash. `archive.py` refuses freeze-1 by name: run 4's own output shows it, and so do runs 1 to 3. So the dry run used `inputs/freeze-dry.json`. That is freeze-1 with that one entry taken again from the file as it stood at 09:53. A new freeze is needed before the real run (question 1). Nothing was committed to, pushed to or copied into the project's repository.

## Tables

### Limits, and where each ended

The list was finished at 09:37:33 (`date`). Every item ended as a sentence in `tool/README.md`. The quotes are first words; the first nine bullets and the last are under "What this cannot show".

| # | Limit | Ended |
|---|---|---|
| L1 | Only what a rule, a name or a cut names is found or changed | README: "They find only what a rule, a name of the names file or a cut names" |
| L2 | What G6 finds and this tool does not (text with NULs taken out, UTF-16; headers and messages; inside gzip or PDF data) | README: "G6 also reads text with its NULs taken out (UTF-16)". Mended in part: a NUL is refused, and every G6 pattern has a rule (table below) |
| L3 | Forms neither finds (split, escaped twice, other encodings; a non-owner's relative `home/<name>` and similar) | README: "Neither G6 nor this tool finds, for a name that is not the owner's" |
| L4 | Case folded for ASCII letters only | README: "Case is folded for ASCII letters only" |
| L5 | Where a user's name ends in a dashed form cannot be told | README: "In a dashed form (`C--Users-<name>-x`, `-home-<name>-x`) where a user's name ends cannot be told" |
| L6 | Cuts are applied, not found; G4 finds only whole lines of 30 characters or more | README: "Cuts are applied, not found." |
| L7 | The checker checks against the rules, not the world; one writer wrote both scripts | README: "The checker checks the copy against the rules, not the rules against the world" |
| L8 | Replacements are made inside longer words too | README: "A replacement is made wherever its words stand, inside longer words too" |
| L9 | False finds (`/users/` in a web address, `/home/` of a build machine) are replaced too | The same sentence as L8 ("a web address with `/users/` in it; a `/home/` path of a build machine") |
| L10 | The copy is the ledger as frozen; the freeze is trusted to be whole | README: "The copy shows the ledger as frozen" |
| L11 | A line is bytes up to a line feed; a bare carriage return is not a line end | README, "The inputs": "a bare carriage return is not a line end" |
| L12 | A reader cannot check the copy against its private source | README: "A reader cannot check the copy against its source" |
| L13 | The machine name is found only in the spellings listed | README: inside L3's sentence, "nor the computer's name split over lines, escaped, or with its hyphen written in a way not listed in step 2" |
| added | Breaks show only that the named assertions are needed | README: "`breaks.py` counts a break as caught when its test fails by an assertion" |
| added | The clean-up after a failed write, and three refusals no input can reach, have no test | README: "The step that removes a partly written copy when writing fails is held by no test" |

### Spellings beside G6's

The full table is in `tool/README.md`, section "The spellings, beside G6's". In short:

| G6 pattern | Rule of `archive.py` | G6 finds and the rule does not | The rule finds and G6 does not |
|---|---|---|---|
| windows-drive | windows-drive | nothing | nothing |
| windows-mount | windows-mount | nothing | the form after a letter or digit |
| docs-settings | docs-settings | nothing | a drive before it |
| users-any | users-any | nothing | nothing |
| home | home | nothing | nothing |
| users-escaped | users-escaped | nothing | the whole name, where G6 takes one character |
| windows-dashed | windows-dashed | nothing (it takes the name only up to the first dash) | nothing |
| dashed-home | dashed-home | nothing | nothing |
| unc-share | unc-share (written `<share>`) | nothing | nothing |
| tilde-user | tilde-user | nothing | nothing |
| key-begin, key-ghp, key-github-pat, key-sk, key-akia, key-assign | the same six | nothing | nothing |
| machine string | step 2 | the name with NULs between its letters (a file holding a NUL is refused, so none can reach the copy) | nothing |
| — | owner-loose, owner-tools | — | `C_Users_<owner>`, relative `home/<owner>`, Emacs and Vim forms, `%252F…`, `--home-<owner>`, full-width separators, `xC--Users-<owner>`, `pytest-of-`, `_bazel_` |
| (the survey's `mark`) | mark-example | — | the mark's two words where the ledger quotes them |
| (`rules.json` forbid 1 to 3, the history checker's G3) | folder-example-drive, -mount, -dashed | — | `C:\Users\`, `C:\Users\<name>`, `/c/Users/<name>`, `C--Users-<name>` |

### The lists of cases in the tests, each member beside its rule

`tests_c.md` was made by script (`work/tables_c.py`) from the test file's own lists: SPELLINGS has 95 cases plus one across a line end, MACHINE_CASES 11, NAME_CASES 10, BAD_NAME_FILES 11. A case marked "no" is where the rule stops.

| # | rule | source | copy | changed |
|---|---|---|---|---|
| 1 | windows-drive | `see C:\Users\tuser\x.md` | `see <home>\x.md` | yes |
| 2 | windows-drive | `d:/users/tuser/x` | `<home>/x` | yes |
| 3 | windows-drive | `"C:\\Users\\tuser\\x"` | `"<home>\\x"` | yes |
| 4 | windows-drive | `C:\\\Users\\\tuser` | `<home>` | yes |
| 5 | windows-drive | `x C:/Users/ownerq/source` | `x <home>/source` | yes |
| 6 | windows-drive | `Z:\USERS\tuser\x` | `<home>\x` | yes |
| 7 | folder-example-drive | `C:\Users\<name>\x` | `<home>\x` | yes |
| 8 | folder-example-drive | `under C:\Users\ here` | `under <home> here` | yes |
| 9 | folder-example-drive | `C:/Users/<name>/x` | `<home>/x` | yes |
| 10 | folder-example-mount | `/c/Users/<name>/x` | `<home>/x` | yes |
| 11 | folder-example-mount | `/mnt/d/users/` | `<home>` | yes |
| 12 | folder-example-dashed | `C--Users-<name>-x` | `<home>-x` | yes |
| 13 | folder-example-dashed | `C__Users_` | `<home>` | yes |
| 14 | folder-example-dashed | `xC--Users-<name>` | same | no |
| 15 | windows-mount | `/c/Users/tuser/x` | `<home>/x` | yes |
| 16 | windows-mount | `/mnt/c/Users/tuser/x` | `<home>/x` | yes |
| 17 | windows-mount | `/cygdrive/e/users/tuser` | `<home>` | yes |
| 18 | windows-mount | `//d//Users//tuser/x` | `<home>/x` | yes |
| 19 | docs-settings | `C:\Documents and Settings\tuser\x` | `<home>\x` | yes |
| 20 | docs-settings | `Documents and Settings/tuser/` | `<home>/` | yes |
| 21 | users-any | `\Users\tuser\x` | `<home>\x` | yes |
| 22 | users-any | `/users/tuser/` | `<home>/` | yes |
| 23 | users-any | `https://example.org/users/tuser/page` | `https://example.org<home>/page` | yes |
| 24 | users-any | `/users/ alone` | same | no |
| 25 | home | `/home/tuser/x` | `<home>/x` | yes |
| 26 | home | `/home/t.user/x` | `<home>/x` | yes |
| 27 | home | `\home\tuser` | `<home>` | yes |
| 28 | home | `\\wsl$\Ubuntu\home\tuser\x` | `\\wsl$\Ubuntu<home>\x` | yes |
| 29 | home | `\\wsl.localhost\Ubuntu\home\tuser` | `\\wsl.localhost\Ubuntu<home>` | yes |
| 30 | home | `/HOME/TUSER/x` | `<home>/x` | yes |
| 31 | home | `/home/<name>/x` | same | no |
| 32 | users-escaped | `%2Fhome%2Ftuser%2Fx` | `<home>%2Fx` | yes |
| 33 | users-escaped | `%5cUsers%5ctuser` | `<home>` | yes |
| 34 | users-escaped | `&#92;Users&#92;tuser` | `<home>` | yes |
| 35 | users-escaped | `&#x2F;home&#x2F;tuser` | `<home>` | yes |
| 36 | users-escaped | `&#047;home&#047;tuser` | `<home>` | yes |
| 37 | users-escaped | `\u002fhome\u002ftuser` | `<home>` | yes |
| 38 | users-escaped | `\x5cUsers\x5ctuser` | `<home>` | yes |
| 39 | windows-dashed | `C--Users-tuser-source-x` | `<home>-source-x` | yes |
| 40 | windows-dashed | `C-Users-tuser` | `<home>` | yes |
| 41 | windows-dashed | `C---Users-tuser-x` | `<home>-x` | yes |
| 42 | windows-dashed | `C__Users_tuser_x` | `<home>_x` | yes |
| 43 | windows-dashed | `x_C--Users-tuser-x` | `x_<home>-x` | yes |
| 44 | windows-dashed | `x.C--Users-tuser-x` | `x.<home>-x` | yes |
| 45 | windows-dashed | `C--Users-1user` | `<home>` | yes |
| 46 | windows-dashed | `C--Users-ownerq-x` | `<home>-x` | yes |
| 47 | windows-dashed | `C--Users-o-wner-x` | `<home>-x` | yes |
| 48 | windows-dashed | `C--Users-ab-cd-x` | `<home>-cd-x` | yes (limit L5 shown) |
| 49 | windows-dashed | `xC--Users-tuser` | same | no |
| 50 | dashed-home | `-home-tuser-x` | `<home>-x` | yes |
| 51 | dashed-home | `-Users-tuser-x` | `<home>-x` | yes |
| 52 | dashed-home | `_home_tuser_x` | `<home>_x` | yes |
| 53 | dashed-home | `_Users_tuser` | `<home>` | yes |
| 54 | dashed-home | `-home--tuser` | `<home>` | yes |
| 55 | dashed-home | `a-home-tuser` | same | no |
| 56 | unc-share | `\\HOST1\c$\x` | `<share>\x` | yes |
| 57 | unc-share | `//host1/d$` | `<share>` | yes |
| 58 | unc-share | `see \\\host-1.lan\c$ here` | `see <share> here` | yes |
| 59 | tilde-user | `~tuser/x` | `<home>/x` | yes |
| 60 | tilde-user | `~tuser\x` | `<home>\x` | yes |
| 61 | tilde-user | `a~tuser/x` | same | no |
| 62 | owner-loose | `C_Users_ownerq` | `C_<home>` | yes |
| 63 | owner-loose | `home/ownerq/x` | `<home>/x` | yes |
| 64 | owner-loose | `!home!ownerq!x~` | `<home>!x~` | yes |
| 65 | owner-loose | `%home%ownerq%x` | `<home>%x` | yes |
| 66 | owner-loose | `%252Fhome%252Fownerq` | `<home>` | yes |
| 67 | owner-loose | `--home-ownerq` | `<home>` | yes |
| 68 | owner-loose | `＼Users＼ownerq` | `<home>` | yes |
| 69 | owner-loose | `C_Users_tuser` | same | no |
| 70 | owner-loose | `home/ownerqq` | same | no |
| 71 | owner-loose | `xC--Users-ownerq` | `xC-<home>` | yes |
| 72 | owner-tools | `pytest-of-ownerq/x` | `<home>/x` | yes |
| 73 | owner-tools | `_bazel_ownerq` | `<home>` | yes |
| 74 | fixpoint | `-home-tuser-home-tuser2` | `<home><home>` | yes |
| 75 | key-begin | `-----BEGIN <key>-----` | `-----BEGIN <key>-----` | yes |
| 76 | key-begin | `-----BEGIN <key>-----` | `-----BEGIN <key>-----` | yes |
| 77 | key-begin | `-----BEGIN <key>-----` | `-----BEGIN <key>-----` | yes |
| 78 | key-begin | `-----BEGIN PGP SIGNATURE-----` | same | no |
| 79 | key-gh | `ghp_<key>` | `ghp_<key>` | yes |
| 80 | key-gh | `ghr_<key>` | `ghr_<key>` | yes |
| 81 | key-gh | `ghp_short` | same | no |
| 82 | key-github-pat | `github_pat_<key>` | `github_pat_<key>` | yes |
| 83 | key-sk | `sk-<key>` | `sk-<key>` | yes |
| 84 | key-sk | `sk-abcdefghijklmno` | same | no |
| 85 | key-akia | `ASIA<key>` | `ASIA<key>` | yes |
| 86 | key-akia | `AKIA<key>` | `AKIA<key>` | yes |
| 87 | key-assign | `token = <key>` | `token = <key>` | yes |
| 88 | key-assign | `"api_key": "<key>"` | `"api_key": "<key>"` | yes |
| 89 | key-assign | `PASSWORD:<key>` | `PASSWORD:<key>` | yes |
| 90 | key-assign | `token = 0123456789abcdef` | same | no |
| 91 | mark-example | `the words "Licensed-to" and` | `the words "Licensed-to" and` | yes |
| 92 | mark-example | `\| Downloaded-by +1290; x` | `\| Downloaded-by +1290; x` | yes |
| 93 | mark-example | `` `Licensed-to` `` | `` `Licensed-to` `` | yes |
| 94 | mark-example | `Downloaded-by` | `Downloaded-by` | yes |
[cut from the public copy: a mark naming who downloaded a document; 1 line]
| x | key-assign | `password\n= abcdefghijklmnopqrstuvwxyz\n` | `password\n= <key>\n` | yes, across a line end |

MACHINE_CASES (the name file holds `Zebu-Q7`; `Spellings.test_machine`):

| # | source | copy |
|---|---|---|
| 1 | `Zebu-Q7` | `<machine>` |
| 2 | `zebu-q7` | `<machine>` |
| 3 | `ZEBU_Q7` | `<machine>` |
| 4 | `zebu.q7` | `<machine>` |
| 5 | `zebu q7` | `<machine>` |
| 6 | `zebu%2dq7` | `<machine>` |
| 7 | `zebu%5Fq7` | `<machine>` |
| 8 | `ZebuQ7` | `<machine>` |
| 9 | `xxZEBU-Q7yy` | `xx<machine>yy` |
| 10 | `Zebu--Q7` | same (stops) |
| 11 | `Zeb-Q7` | same (stops) |

NAME_CASES (`Spellings.test_names`):

| # | source | copy |
|---|---|---|
| 1 | `zorbex` | `<project 2>` |
| 2 | `ZORBEX` | `<project 2>` |
| 3 | `Zorbex` | `<project 2>` |
| 4 | `prezorbexed` | `pre<project 2>ed` |
| 5 | `zorbex-core` | `<project 1>` |
| 6 | `ZORBEX-CORE x` | `<project 1> x` |
| 7 | `quillfeather` | `<program 1>` |
| 8 | `Desk \| Chair` | `<the desk's session>` |
| 9 | `Desk  Chair` | same (stops) |
| 10 | `C:\Users\tuser\zorbex\x` | `<home>\<project 2>\x` |

BAD_NAME_FILES (`Refusals.test_name_file`):

| # | bytes of the name file | words of the refusal |
|---|---|---|
| 1 | `b''` | it is empty |
| 2 | `b'\xef\xbb\xbfZebu-Q7'` | byte-order mark |
| 3 | `b'Zebu-Q7\n'` | line end |
| 4 | `b'Zebu Q7'` | a space |
| 5 | `b'Zebu\tQ7'` | a tab |
| 6 | `b'Zebu\x00Q7'` | a NUL |
| 7 | `b'Zeb\xc3\xa9-Q7'` | not ASCII |
| 8 | `b'Zebu\x01Q7'` | control byte |
| 9 | `b'Zebu_Q7'` | not an ASCII letter, digit or hyphen |
| 10 | `b'abc'` | shorter than 4 |
| 11 | `b'abcdefghijklmnop'` | longer than 15 |

Four more case lists sit inside test methods:

| Test | Its members | The code's rule |
|---|---|---|
| `Refusals.test_names_entry_empty` | `{"find": "", ...}`, `{"stand_in": ""}` | `names entry N is empty` |
| `Refusals.test_file_name_holds_a_find` | `r/zorbex-notes.md` (a name), `r/notes-zebu-q7.md` (the machine), `r/ghp_<key>.md` (a key) | `the file name of freeze entry N holds…` |
| `InputRefusals.test_freeze_path_not_relative` | `/a.md`, `../a.md`, `r//a.md`, `r\a.md`, `./a.md` | not absolute, no backslash, no empty, `.` or `..` part |
| `InputRefusals.test_cut_line_number` | `"1"`, `0`, `True`, `1.0` | `type is int and >= 1` |

### Breaks

All 91 were caught in run 4 by their own test's assertion (`breaks: 91 caught, 0 missed, 0 not made, of 91`). There is at least one for every replacement rule, every refusal and every guard.

| id | what it breaks | test |
|---|---|---|
| A01–A02 | machine: %5F left out; case kept | Spellings.test_machine |
| A03–A04 | names: file order, not longest first; case kept | Spellings.test_names |
| A05 | windows-drive: case | test_windows_drive |
| A06 | windows-mount: /cygdrive/ | test_windows_mount |
| A07 | docs-settings: words | test_docs_settings |
| A08 | users-any: case | test_users_any |
| A09 | home: dot | test_home |
| A10 | users-escaped: home | test_users_escaped |
| A11, A13 | windows-dashed: two underscores; owner's name whole | test_windows_dashed |
| A12 | dashed-home: underscore | test_dashed_home |
| A14 | unc-share | test_unc_share |
| A15 | tilde-user | test_tilde_user |
| A16 | owner-loose | test_owner_loose |
| A17 | owner-tools | test_owner_tools |
| A18 | one pass only | test_fixpoint |
| A19–A24 | key-begin, key-gh, key-github-pat, key-sk, key-akia, key-assign | test_key_* |
| A25 | mark-example | test_mark_example |
| A49–A51 | the three folder-example rules | test_folder_example_* |
| A26–A45 | refusals: not UTF-8, NUL, link, fewer bytes, hash, lines, cut file, past end, overlap, cut hash, class, first after last, empty stand-in, stand-in find, name file, own words, file name, output not empty, not-public entry, MANIFEST.json name | Refusals.test_* |
| A46 | a cut line in a CRLF file loses its CRLF | Shapes.test_crlf_kept |
| A47–A48 | a grown file read whole; files after the freeze not counted | Shapes.test_later_freeze_adds_and_lengthens |
| A52–A72 | refusals of the inputs' form (names file, owner, freeze, cuts, output paths, not a regular file, a manifest holding a find) | InputRefusals.test_* |
| A73 | a missing source not named | Refusals.test_missing_file |
| C01–C02 | G1 (missing, extra) | Guards.test_g1_* |
| C03 | G2 | Guards.test_g2_line |
| C04–C07, C18 | G3 (patterns, names, file names, key, mark) | Guards.test_g3_*, test_mark_example |
| C08, C16 | G4 (length; the cut line's replaced form) | Guards.test_g4_* |
| C09–C10 | G5 (totals, README) | Guards.test_g5_* |
| C11–C13, C15, C17 | G2's own rules | Spellings.*, Shapes.test_cuts_first_last_and_touching |
| C14 | check.py takes a bad name file | Guards.test_refused_name_file |

Every break, written out with its text, is in `tool/breaks.py`. The full table is at `C:\Users\logan\source\repos\OpenPHY-parcels\ledgerpub\work\tables_c.md`.

### The dry run's counts (run 4; `build/r4/dry/counts.txt`)

The name file held an invented name, `Kestrel-41`. There were no cuts.

- **By class:** machine 0, names 87, userpath 1111, key 2, example 27; 1227 in all.
- **By rule:** windows-drive 895, windows-mount 61, home 38, users-any 29, dashed-home 29, windows-dashed 23, owner-loose 15, folder-example-dashed 10, mark-example 10, tilde-user 9, unc-share 9, folder-example-drive 6, docs-settings 2, folder-example-mount 1, users-escaped 1, key-begin 1, key-gh 1; names 87.
- **Size:** 630 files; source 9,179,201 bytes and 105,050 lines; copy 9,170,799 bytes and 105,050 lines. 405 of the 630 files have a replacement.
- **not-public/:** 2 files, 103,243 bytes.

By directory (files; machine, names, userpath, key, example):

| Directory | Files | Replacements |
|---|---|---|
| plan | 7 | 0, 0, 0, 0, 0 |
| round-1 | 556 | 0, 87, 1098, 2, 27 |
| round-1/SP1-scripts | 16 | none |
| round-1/SP1b-scripts | 7 | none |
| round-1/SP1d-scripts | 13 | none |
| round-2 | 1 | none |
| survey-1 | 15 | userpath 7 |
| survey-1/urgent | 3 | none |
| survey-2 | 11 | userpath 6 |
| survey-2/urgent | 1 | none |

The ten files with the most replacements (total; machine, names, userpath, key, example):

| File | Total | By class |
|---|---|---|
| round-1/lead.md | 88 | 0, 80, 8, 0, 0 |
| round-1/WPH1-report.md | 38 | 0, 0, 37, 0, 1 |
| round-1/WPH6-report.md | 35 | 0, 0, 35, 0, 0 |
| round-1/WPH5-report.md | 30 | 0, 0, 29, 0, 1 |
| round-1/WPH2-report.md | 21 | 0, 0, 20, 1, 0 |
| round-1/PH6-report.md | 19 | 0, 0, 15, 0, 4 |
| round-1/PH7-report.md | 19 | 0, 0, 17, 0, 2 |
| round-1/PH3-report.md | 15 | 0, 0, 11, 0, 4 |
| round-1/GF2R5-report.md | 13 | 0, 0, 13, 0, 0 |
| round-1/brief-PH1.md | 13 | 0, 0, 9, 0, 4 |

- **The checker's lines:** G1-files holds (630 files); G2-lines holds (630); G3-sweep holds (632 files and their names); G4-cut-lines holds (0 cut lines); G5-manifest holds; "check: all five hold".
- **Two runs compared:** 632 and 632 files, 0 differ. MANIFEST.json's SHA-256 was 899d27666aa6ef384052560a8dc859b85c801ed4a97815325e1398ba4b66d760 (386,616 bytes) in runs 2, 3 and 4 alike.
- **survey.py** over a scratch repository with the copy at `ledger/` as one commit: exit 0, stopping 0. Its eye-only kinds stop nothing: email 23, host 242, ipv4 95, key-loose 82, mark-weak 143, spectext 56, homeref 15.
- **rules.json probe** (forbid 1 to 5 and the plain replace strings): 0 places. Run 1 found 13 before the folder-example rules were added.
- **The two CRLF files** stay CRLF: `round-1/GA6.md` and `round-1/SP1d-scripts/starts.md`.

### Runs (desktop times from `date`, UTC-7; aibox CET; none booked, each under ten minutes)

| Run | Gate | Start | End | aibox | Last lines |
|---|---|---|---|---|---|
| r1a | 09:53:23 | 09:53:40 | 09:56:24 | 17:53:44–17:56:20 | check 1 of five fail (README line wrap); 17 test failures; breaks refused (exit 2); survey 0 stops |
| r2 | 09:58:12 | 09:58:21 | 10:01:15 | 17:58:24–18:01:13 | all five hold; 69 tests OK; breaks 68 caught, 1 not made (C15's text) |
| r3 | 10:02:28 | 10:02:40 | 10:05:40 | 18:02:44–18:05:37 | all five hold; breaks 69 of 69 |
| r4 | 10:05:54 | 10:06:00 | 10:09:17 | 18:06:04–18:09:13 | freeze-1 refused (exit 3); all five hold; survey 0 stops; 90 tests OK; breaks 91 caught, 0 missed, 0 not made |

Part E ran on the desktop, 10:01:46 to 10:02:16. Its outputs are in `work/ebuild/`.

## A to F

**A. `archive.py`** (commit 2f49d99) is done as briefed:
- **Order of work:** cuts, then the machine name, then the names longest first, then the path, key and example rules repeated until a pass changes nothing.
- **Refusals** are listed in its README.
- **Output:** every source is judged before any work, and the copy is written to a temporary directory that is renamed at the end.
- **Determinism:** shown by two runs on the real ledger (0 differ) and by `Shapes.test_same_inputs_same_bytes`.
- **A later freeze** that adds and lengthens files: `Shapes.test_later_freeze_adds_and_lengthens`, held by A47 and A48.
- **Rule classes added beyond the brief's:**
  - `example` (27 places): the mark's two words joined by a hyphen (10), and the start of a user folder that has no name or a placeholder (17).
  - `<share>` for UNC shares, counted under userpath.

**B. `check.py`** shares no code with `archive.py` and imports nothing of it. Its G3 also searches for the survey's mark words.

**C.** There are 90 tests and 91 breaks; the tables are above.

**D.** Done as briefed (counts above). The only finds left for the lead are the survey's eye-only kinds, which stop nothing.

**E.** The registry must gain three entries in `gates/parcels.json`:
- `"ledger/"` in `lead_directories`;
- `"ledger/"` in `as_fetched_directories`;
- `as_fetched_manifest_sha256["ledger/"]` = the SHA-256 of `ledger/MANIFEST.json`, which `gates/run --hash` prints.

`MANIFEST.json` already carries the form `gates/run` reads: `sources[0].files`, listing every file but itself as `ledger/<path>` with its bytes and SHA-256, the README included.

Results on a fixed copy of the seam's tree at 99b3106 (`work/e1/tree`):
- With the registry change, `--no-tests` exits 3 with no FAIL line. It shows "line endings: 395 text files, all LF", "as fetched: 649 files in third_party/, ledger/, each the bytes that were fetched" and "registry: … agree with the tree". The CRLF files are let be because the directory is held as fetched.
- Without the registry change (`work/e0/tree`), it exits 1 with 634 FAIL lines: 632 "under no parcel's directories" and 2 CRLF.
- `--hash` printed `as_fetched ledger/ 899d2766…`.

It ran on the desktop with OPENPHY_NO_DOCKER=1, not on aibox: the tree plus the copy is about 20 MB, over the 14 MB limit. No gate needed the image, since no parcel's work exists yet ("gate M not run…" and so on).

**F.** The copy's `README.md` is written from fixed text in `archive.py` (README_TEXT). It covers what the copy is, the time of the freeze, each change and why, where the counts are, that the record is kept by the owner unchanged, and five limits in a reader's words.

## The lead's commands at the real run, in order

These run from `C:\Users\logan\source\repos\OpenPHY-parcels\ledgerpub`.

1. Make a new freeze, `.ledger/not-public/freeze-2.json`, because freeze-1 is refused. Write `.ledger/not-public/cuts.jsonl`.
2. `python -I -B tool/archive.py --ledger <.ledger> --freeze <.ledger>/not-public/freeze-2.json --names <.ledger>/not-public/names.json --name-file <the lead's name file> --cuts <.ledger>/not-public/cuts.jsonl --out work/real/copy`. It must exit 0.
3. `python -I -B tool/check.py` with the same five inputs and `--copy work/real/copy`. Its last line must be `check: all five hold`.
4. `python -I -B tool/dryrun.py` with the same inputs, `--pubhist ../pubhist/tool --out work/real/dry`. Read `stops.txt` (it must say 0), `g3probe.txt` (it must say 0), `compare.txt` (0 differ) and `survey/table.txt` (the eye-only kinds).
5. Copy `work/real/dry/copy` to `ledger/` in the tree. Add the three registry entries from E, taking the hash from `python -I gates/run --hash`, then run `python -I gates/run`.

On the desktop, steps 2 to 4 each take more than a second or two; through `env/run` on aibox they take about 3 minutes together. The run directory needs a copy of the ledger made from the freeze; `work/setup_run.py` is the model.

## Questions for the lead

1. freeze-1 does not hold for `round-1/brief-PLANTER.md`, which was edited after the freeze. Do you make freeze-2? And is the ledger meant to be edited, not only appended to?
2. Should `ledger/` be held "as fetched", with `as_fetched_about` saying fetched from others? Or should the two CRLF files be made LF, with `ledger/` a plain lead directory? The tool keeps CRLF as briefed.
3. Rule on the example class:
   - `mark-example` (10 places, joining the two words with a hyphen);
   - `folder-example-drive`, `-mount` and `-dashed` (17 places, rewriting `C:\Users\<name>` and similar to `<home>`). These were needed for the history checker's G3; the survey alone did not stop on them.
4. The owner-loose and owner-tools rules (15 places) go beyond G6, for the owner's names only. Keep them?
5. The survey's eye-only finds in the copy are for your eye: email 23, host 242, ipv4 95, key-loose 82, mark-weak 143, spectext 56, homeref 15. The table is at `work/r4/build/r4/dry/survey/table.txt`, which is private.
6. The brief says one subdirectory of `round-1`. The freeze has five subdirectories in all: `round-1/SP1-scripts`, `round-1/SP1b-scripts`, `round-1/SP1d-scripts`, `survey-1/urgent` and `survey-2/urgent`.

## What is unverified

- The real run with the real name file and a cuts list: no cuts were tried on the real ledger, only on made-up ones.
- E's full run on aibox (too large to send) and with the tests (`--no-tests` only).
- Three refusals that no input can reach, and the clean-up after a failed write; the README says so.
- C15 was first tried alone on the desktop; it then passed on aibox in runs 3 and 4.
- `work/tables_c.md` was made with `python -B` without `-I`, so that a UTF-8 output setting could be used.
- One method slip: an edit at about 09:46 was made through a here-document. It held no backslash, and the edit was checked after.

The tool is in `C:\Users\logan\source\repos\OpenPHY-parcels\ledgerpub\tool\`, a git repository at 2f49d99 with no remote. My ledger is `C:\Users\logan\source\repos\OpenPHY-parcels\ledgerpub\work\LA1.md`. The run outputs are under `work\r1a\build`, `work\r2\build`, `work\r3\build` and `work\r4\build`, with E's in `work\ebuild`; nothing under any of them was removed.
