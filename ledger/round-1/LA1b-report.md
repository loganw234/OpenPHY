# LA1b report (the writer LA1's mend round), saved by the lead word for word

The writer of the ledger's archive tool, resumed by the lead on 2026-12-11 with two messages: the first on the
manifest, the private record and G4's output; the second, after the owner's word of 10:53:56, on folder paths.
This is its last message, as it sent it; the lead has changed nothing in it. The lead's reading of it and
the rulings it asks for are in lead.md, in the entries after this report was saved.

# LA1b report: the manifest, the private record and the paths

All the mends are in and pass on aibox. Run 7 (r7, commit d0fbc36) gave 123 tests OK and 110 of 110 breaks caught. The dry run on my inputs, with a made-up list of cuts, leaves two guards failing. G3 has one real find in the lead's ledger, which is your ruling (below). G4's seven places come from my made-up cuts landing on lines that also stand in other briefs.

Two things differ from your message. First, the class `userpath` has twelve rules, not eleven. Second, at 2f49d99 they sit at lines 51 to 62, and the folder-example rules at lines 86, 87 and 89, not 54–64 and 89–92. All fifteen are removed.

## What changed, by file and line (2f49d99 to d0fbc36; three commits: 8ac8ca1, 538ae34, d0fbc36)

| File | Line(s) now | What |
|---|---|---|
| archive.py | 4–12 | docstring: `--record REC`; only the key `names` of the names file is read |
| archive.py | 37–40 | `HOME` and `SHARE` gone; a comment that folder paths stay, by the owner's word |
| archive.py | 42–58 | `S`, `U`, `E`, `LOOSE` and `path_rules` gone (twelve rules); the three `folder-example-*` gone; `KEY_RULES` (6) and `EXAMPLE_RULES` (mark-example alone) stay |
| archive.py | 117–131 | `read_names`: owner_user_names is no longer read and the owner refusals are gone; returns the names only |
| archive.py | 151–157 | `Rules(machine, names)`: the loop is the key rules plus mark-example |
| archive.py | 379–388 | `MANIFEST_ABOUT` rewritten; new `RECORD_ABOUT` |
| archive.py | 392–436 | copy README: the paths item is gone; one sentence on folder paths; the example item is the mark alone; the manifest paragraph says nothing is computed from a source's bytes; limits: dashed-path limit gone, longer-word limit kept for names, new hash limit, new "what it does tell" limit |
| archive.py | 447 | `CLASS_ORDER` without userpath |
| archive.py | 487–497 | record path: refused if inside the output (or equal to it), if it exists, or if its directory is not a directory |
| archive.py | 521–527, 573–584 | the record's rows and the record itself |
| archive.py | 540–563 | manifest: no `source` per file, no `freeze_sha256`, no `totals.source_bytes`/`source_lines`; `not_public` and `after_freeze` keep file counts only |
| archive.py | 589–622 | `write_all` writes the record beside its path and renames it just before the copy; it is removed if anything fails after that |
| archive.py | 642 | `OPTIONS` gains `--record` |
| check.py | 1–21 | docstring: `--record`, G3, G4 and G5 as now |
| check.py | 39 | `KINDS` without userpath |
| check.py | 96–113 | `Mine(machine, names)`: 15 folder patterns gone (12 userpath, 3 folder-example) |
| check.py | 150–155 | `sweep_patterns`: "a key shape" |
| check.py | 164–182 | names: only `names` is read; the record is refused if it lies inside the copy; the record is read |
| check.py | 277–309 | G3's new member: hashes of the freeze, the sources and the cuts as hex in any case, except a hash of a file of the copy |
| check.py | 311–347 | G4 grouped; the total of places goes on the FAIL line |
| check.py | 356–414 | `walk_rest`, `record_faults` (new) |
| check.py | 416–470 | `manifest_faults`: member sets; no source or freeze hash; not_public and after_freeze counts only |
| check.py | 504, 545 | `OPTS` gains `--record`; FAIL total |
| test_ledgerpub.py | 32–47 | `PATHS`: 15 cases |
| test_ledgerpub.py | 52–80 | `SPELLINGS`: key and mark cases only (the 74 path cases and fixpoint are gone) |
| test_ledgerpub.py | 171–196, 226 | record path; archive and check pass `--record`; refusal leaves no record |
| test_ledgerpub.py | 283–331 | counts by class; path tests; the two path-with-name tests; names file without owner_user_names |
| test_ledgerpub.py | 406–435 | `test_manifest_holds_nothing_of_the_sources` |
| test_ledgerpub.py | 524, 593, 750 | stand-in holds a key; owner names passed over; G3 key and no path |
| test_ledgerpub.py | 814–end | class `Record`: 31 tests |
| breaks.py | 30–100 | A05–A18, A49–A51, A54, A55, C13, C17 gone; A52 old text and C07's test renamed |
| breaks.py | 101–152 | A74–A85, C19–C23, C25–C47 new |
| dryrun.py | 5–24, 33–36 | `--record`; the two groups with file and line |
| dryrun.py | 69–106 | records compared; source figures read from the record |
| dryrun.py | 149–181 | stops and probe counted in two groups |
| README.md | whole | rewritten (below) |

## What the copy's own files give away (list written at 10:53, before code)

| # | Item | Outcome |
|---|---|---|
| 1 | `source.sha256` per file: confirms a guess of the whole source | changed (record) |
| 2 | `freeze_sha256` | changed (record) |
| 3 | `source.bytes`, `totals.source_bytes`: the length of what was removed | changed (record) |
| 4 | `source.lines`, `totals.source_lines` (derivable, but moved out rather than proved) | changed (record) |
| 5 | `not_public.bytes`, `after_freeze.bytes`, `grown_bytes`: sizes of files not in the copy | changed (record; file counts stay) — **the lead's ruling** (beyond your list) |
| 6 | the cut line's count, and `cuts[].first/last` | stated at copy README line 39: "where each cut stood, its number of lines" |
| 7 | the cut's class words | stated at copy README line 39: "its class" |
| 8 | the cut line's line ending | stated at copy README lines 39–40: "and the line ending its last line had" |
| 9 | replacement counts by class, file, directory | stated at copy README line 40: "how many replacements of each class each file and directory had" |
| 10 | `totals.by_rule`: the kind of key | stated at copy README lines 40–41: "and by which rule (so the kind of key)" — **the lead's ruling** whether it stays |
| 11 | a key's prefix | stated at copy README line 41: "a key's prefix" |
| 12 | the rest of a path after a user's name | moot: paths now stand whole |
| 13 | a name's stand-in, and the words around it | stated at copy README lines 41–42: "the owner's stand-in for each name; and the words around every stand-in and every cut" |
| 14 | copy bytes, lines and sha256; `sources[]` | nothing to change |
| 15 | the copy README repeats 6 and 9 | covered by 6 and 9 |
| 16 | a hash that is the hash of a file of the copy | stated at tool README lines 143–145 (G3 does not look for it) |
| 17 | **Real find**: `round-1/lead.md` holds the SHA-256 of the source of freeze entry 474 (`round-1/key-PUB1.md`), a file the copy changes | **the lead's ruling**: cut that line or accept it |

## Paths (items 4 to 10)

**Rules removed** from archive.py: 12 `userpath` and 3 folder-example, 15 in all; the 2f49d99 lines are given in the opening paragraph. The class `example` keeps its name and holds `mark-example` alone. The tool now writes `<home>` and `<share>` nowhere: run 7 found 0 of either in the copy's README and MANIFEST.json.

**owner_user_names**: no longer read. It is passed over unread, like any other key the tool does not know, whatever it holds. The tool README says so at line 34.

**check.py G3 patterns that went (15)**: windows-drive, windows-mount, docs-settings, users-any, home, users-escaped, windows-dashed, dashed-home, unc-share, tilde-user, owner-loose, owner-tools, and the three folder examples (drive, mount, dashed).

**check.py G3 patterns that stayed (8, plus the names search)**: the computer's name (line 152); six key shapes (lines 104–111): begin, gh, github_pat, sk, AKIA/ASIA, assign; the mark "Licensed-to|Downloaded-by" (line 155).

**Each removed form comes through byte for byte.** Each case is its own test, `Spellings.test_path_<form>`, generated from `PATHS` at the line shown:

| Form | Case | Line |
|---|---|---|
| windows-drive | `see C:\Users\tuser\x.md` | 33 |
| windows-mount | `/mnt/c/Users/tuser/x` | 34 |
| docs-settings | `C:\Documents and Settings\tuser\x` | 35 |
| users-any | `https://example.org/users/tuser/page` | 36 |
| home | `/home/t.user/x` | 37 |
| users-escaped | `%2Fhome%2Ftuser%2Fx` | 38 |
| windows-dashed | `C--Users-ownerq-source-x` | 39 |
| dashed-home | `_home_tuser_x` | 40 |
| unc-share (the share) | `\\HOST1\c$\x` | 41 |
| tilde-user | `~tuser/x` | 42 |
| owner-loose | `%252Fhome%252Fownerq` | 43 |
| owner-tools | `pytest-of-ownerq/x` | 44 |
| folder-example-drive | `C:\Users\<name>\x` | 45 |
| folder-example-mount | `/c/Users/<name>/x` | 46 |
| folder-example-dashed | `C--Users-<name>-x` | 47 |

**Item 7**: `test_path_holding_the_machine` (line 303) turns `C:\Users\tuser\ZEBU_Q7\x` into `C:\Users\tuser\<machine>\x`. `test_path_holding_a_name` (line 309) turns `/home/tuser/zorbex-core/x` into `/home/tuser/<project 1>/x`.

**Breaks that put a removed rule back**: A84 (`home` back into archive.py's rules) and C47's twin C46 (`home` back into check.py's loop). Both are caught by `Spellings.test_path_home`.

## Tests and breaks (run 7, in the image)

- **Tests**: 123 run, OK. By class: Guards 14, InputRefusals 20, Record 31, Refusals 23, Shapes 7, Spellings 28. The count is from unittest's loader (`work/count_tests.py`) and matches "Ran 123".
- **Breaks**: 110 caught, 0 missed, 0 not made. Every old text was found once (`work/breaks_made.py`).
- **Removed** (21): A05–A18, A49–A51, A54, A55, C13, C17. In run 6 C24 was missed because its condition had become redundant; condition and break were removed together.
- **New archive breaks** (12): A74 record inside the output, A75 record is the output, A76 record exists, A77 record's directory missing, A78 record written before the last refusal, A79–A82 freeze hash, source, source bytes and not-public bytes put back in the manifest, A83 the record's source hash, A84 a path rule back, A85 owner_user_names required again.
- **New check breaks** (28): C19–C23 and C25 (G3 hashes: source, freeze, cut, case, file names, hash printed), C26 (record inside the copy), C27–C43 (G5 members of the manifest and the record), C44–C45 (G4 first three, total of places), C46 (path pattern back), C47 (a hash the copy shows).

## Dry run (run 7: my invented name file, r1a's frozen bytes, inputs/freeze-dry.json)

- **Made-up cuts**, chosen by position only: `plan/PV1.md` 3–5 private and 10 confidential; `round-1/WA8-report.md` 1–2 specification; `round-1/brief-VSL.md` 20–31 other-publisher; `survey-2/lead.md` 551 download-mark. That is 5 cuts of 19 lines.
- **Archive (1) and (2)**: 630 files, 99 replacements (machine 0, names 87, key 2, example 10). The two copies and their records are equal: 633 and 633 files, 0 differ.
- **Check**: G1, G2 and G5 hold.
  - G3 FAIL, 1 find: `round-1/lead.md holds the sha256 of the source of freeze entry 474 (in sorted order)`.
  - G4 FAIL, 7 finds at 3 cut lines: line 21 of `brief-VSL.md` in 1 place; line 25 in 5 places (`brief-VBQ.md` 36; `brief-VRP.md` 34; `brief-VRT.md` 21); line 26 in 1 place.
- **Survey stops**: 890 in the folder-path group, **0 in the other group**.
- **rules.json probe**: 966 in the folder-path group, **0 in the other group**. All 9 patterns probed are folder-path ones.
- **Counts**: source 9,179,201 bytes and 105,050 lines (from the record); copy 9,178,565 bytes and 105,036 lines. The difference of 14 lines = 19 cut lines − 5 cut-marker lines. MANIFEST.json sha256 aa7a3972…, 286,710 bytes.
- **freeze-1** is still refused: `brief-PLANTER.md`'s first 8619 bytes do not hash to the freeze.

**The two groups, from the history tools' own lists** (my copy of them):
- **Folder-path group**: the survey kind `userpath`. `survey.py` line 61 gives it to every SWEEP pattern not starting with `key`, which is `check.py` SWEEP lines 57–67, ten patterns. Also `rules.json` `forbid_regex` 1–5 (lines 16–20) and plain `replace` 2–5 (lines 10–13).
- **Other group**: `machine`, `key` (SWEEP lines 68–73, six patterns) and `mark` (`survey.py` line 71).

## Your rulings (the three tagged in the table)

1. **`round-1/lead.md` and freeze entry 474** (row 17): cut that line of your ledger, or accept the hash standing in the copy.
2. **`totals.by_rule`** (row 10): it tells a reader the kind of key that was replaced. Keep it or drop it.
3. **not_public and after_freeze bytes** (row 5): I moved these byte counts into the record by the "nothing computed from a source's bytes" rule; only the file counts stay in the manifest. This was beyond the list you gave.

Also confirm `owner-tools` going: your list of eleven left it out, and I removed it as a folder form.

## Figures in the README that changed, with their source

| Figure | Source |
|---|---|
| 123 tests | unittest's loader, and run 7 "Ran 123" |
| 110 breaks | `breaks_made.py` (110), and run 7 "110 caught … of 110" |
| fifteen path rules: twelve userpath, three folder-example | `git show 2f49d99:archive.py` lines 51–62 and 86, 87, 89 |
| 16 patterns: ten folder-path, six key | pubhist `check.py` SWEEP lines 57–67 (ten) and 68–73 (six) |
| seven rules: six key, one example | archive.py `KEY_RULES` lines 42–51, `EXAMPLE_RULES` lines 55–58 |
| eight patterns and the names (G3) | check.py lines 152–155: 1 machine + 6 loop keys + 1 mark |
| survey.py lines 61 and 71 | read in my copy |
| rules.json lines 16–20 and 10–13 | read in my copy |
| first three places (G4) | check.py `places[:3]` |
| Four refusals with no test | archive.py: settle (20 passes), lines changed, partial directory, partial record |
| five guards; 30 characters; 20 passes | unchanged |

## What I did not check

- The steps that remove a written record or copy when writing fails part-way. No test reaches them; this is stated in the README.
- The race refusal "the private record's path came to exist while the copy was being made".
- A second pass of the rule loop: no test reaches it now that the path cases are gone.
- The copy made from your second freeze (10:15:36); I used my own run directory and freeze-dry.json only.
- G3's hash member on hashes written in pieces, spaced, or in another encoding.
- Whether the dry run's 890 and 966 folder-path places are all the owner's paths. Only the group counts were read, never the text.
- One rule slip: around 11:00 I fed python an empty here-document by mistake. Nothing ran and nothing changed; it is in my ledger.

Files are in `C:\Users\logan\source\repos\OpenPHY-parcels\ledgerpub\`:
- `tool\` (archive.py, check.py, test_ledgerpub.py, breaks.py, dryrun.py, README.md)
- `work\LA1.md` (my ledger)
- `work\r5`, `work\r6`, `work\r7` (the runs; nothing under `build/` removed)
- `work\make_cuts.py`, `work\run5.sh`, `work\breaks_made.py`, `work\count_tests.py`
