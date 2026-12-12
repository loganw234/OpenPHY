Saved by the lead from writer LA1's last message of 2026-12-11 (its third round, LA1c: the hashes the
ledger records of files its public copy changes; its notice came after the lead's ledger entry of 11:36:17;
saved at the time the ledger's next entry gives), word for word. A writer's report and a claim, not
evidence: the tool at 0803afb in OpenPHY-parcels\ledgerpub\tool\ has had no verifier. The message's "&amp;",
"&lt;" and "&gt;" are as it carried them.
# LA1c report: hashes the ledger records

Step 5 is in, and the lead's ledger no longer fails G3. In run 9 (r9, commit 0803afb), on my inputs, G3 holds: `round-1/lead.md`'s hash of `round-1/key-PUB1.md` is now a stand-in. The image ran 134 tests, all OK, and caught 127 of 127 breaks. Both "every other kind" counts stay 0. G4 still fails, as in run 7, only because my made-up cuts land on lines that also stand in other briefs.

Two limits you should know before the push:
- **Case (b) cannot happen.** A frozen file cannot hold the SHA-256 of the freeze that lists its own hash (that would be a fixed point of SHA-256). The step stays in the code, but no test or break reaches it; the README says so.
- **A cut's own hash is not hidden.** The `sha256` a line of the cuts list gives is not among (a) to (d). If the ledger records one, step 5 leaves it and G3 fails. Your ruling: add it as (e), or accept that it fails.

## What changed, by file and line (d0fbc36 to 0803afb; commits 2be5495 and 0803afb)

| File | Line(s) | What |
|---|---|---|
| archive.py | 200 | `fixed_texts` gains the two stand-ins (checked against the rules before any work) |
| archive.py | 414–418 | copy README: the hash item, with its "(N places)" |
| archive.py | 446–449 | copy README limits: what a stand-in with a path tells; the 64-in-a-row limit |
| archive.py | 455 | `CLASS_ORDER` gains `hash` |
| archive.py | 462–464 | `HASH_PASSES = 20`, `HIDDEN`, `HEX_RUN = [0-9a-fA-F]{64,}` |
| archive.py | 467–516 | `hash_stand_in`, `read_bytes`, `hide_hashes`, `hide_to_fixpoint` (refusal at line 516) |
| archive.py | 573–597 | `make`: steps 1 to 4 for every file first, then step 5 (input hashes at 583–584, call at 585), the class counted at 590; line counts checked after |
| check.py | 39 | `KINDS` gains `hash` |
| check.py | 150–171 | `hidden_hashes`: the checker's own scan of hex runs |
| check.py | 256–279 | G2: the checker's own step 5 |
| test_ledgerpub.py | 287–289 | `test_counts_by_class` knows the class `hash` |
| test_ledgerpub.py | 1047–1153 | `h`, `chain`, class `Hashes` (11 tests) |
| breaks.py | 157–174 | A86–A96, C48–C53 |
| dryrun.py | 95, 103, 106 | the class `hash` in the counts |
| README.md | 15, 59–76, 93–94, 141–143, 148, 151–156, 179, 206–208, 231–235 | counts, step 5, classes, refusals, G2, the manifest, what the copy tells, limits |

How G2 works out step 5 for itself:
- **Changed files:** the files whose expected copy differs from the source.
- **Hashes:** its own hashlib over the sources, and over the freeze, names and cuts files.
- **Bound:** its own, 50 passes; a run that does not settle is refused with exit 2.

## Cases: the code's rule, quoted, and the test's case for each

| Case | The code's rule (archive.py) | Test (test_ledgerpub.py) | Test's case |
|---|---|---|---|
| a changed source's hash in another file is replaced | 505 `changed = {p for p in texts if texts[p].encode("utf-8") != sources[p]}`; 509 `secret[frozen[p]["sha256"]] = hash_stand_in(p)` | `Hashes.test_changed_source_hash_replaced` (1061) | `r/a.md` = `one zorbex`; `r/b.md` holds its hash; copy `a was <sha256 of the unpublished original of r/a.md> then`; hash counted 1 by file, by directory, in totals, by rule; README "(1 places)" |
| an unchanged source's hash stays | 505 (only changed files enter `secret`) | `test_unchanged_source_hash_stays` (1074) | `r/a.md` = `nothing to change`; `r/b.md`'s copy is byte for byte its source; hash 0 |
| upper case | 488 `w = s[i:i + 64].lower()`; 464 `[0-9a-fA-F]{64,}` | `test_upper_case` (1083) | the hash in capitals is replaced |
| inside a longer run of hex digits | 487 `while i <= len(s) - 64:` read from the run's left | `test_inside_a_longer_run_of_hex` (1090) | `ff` + hash + `00`: `ff<…of r/a.md>00` |
| chain of two | 513 `if now == changed: return out` (else another pass with the new set) | `test_chain_of_two` (1097) | C = `zorbex`; B holds C's hash (B changes only by it); A holds B's source hash; A's copy gets `<…of r/b.md>` |
| at the bound | 506 `for _ in range(HASH_PASSES)`, 462 `HASH_PASSES = 20` | `test_chain_at_the_bound` (1107) | a chain of 20 files settles in the 20th pass |
| past the bound | 516 `raise Refused("the hashes of unpublished files do not settle in %d passes" …)` | `test_chain_past_the_bound` (1113) | a chain of 21 is refused, exit 3, nothing written |
| (b) the freeze file | 583 `sha(read_bytes(args.freeze, …)): HIDDEN` | none | no input can reach it (stated, README line 73) |
| (c) the names file | 583 `sha(read_bytes(args.names, …)): HIDDEN` | `test_names_file_hash` (1116) | `names <sha256 of a file that is not published>` |
| (d) the cuts file | 584 `sha(read_bytes(args.cuts, …)): HIDDEN` | `test_cuts_file_hash` (1124) | `cuts <sha256 of a file that is not published>` |
| split over a line end, or spaced: not found | 464 needs 64 hex digits in a row | `test_split_or_spaced_not_found` (1133) | 32+32 over a line end, and eight groups of 8 separated by spaces: the copy is byte for byte the source; check holds |
| G2 knows the stand-ins | check.py 256–279 | `test_g2_knows_the_stand_in` (1142) | the hash put back in the copy: `G2-lines FAIL: r/b.md line 1 …` |

## Tests and breaks (run 9, in the image)

- **Tests:** 134 run, OK. By class (unittest's loader): Guards 14, Hashes 11, InputRefusals 20, Record 31, Refusals 23, Shapes 7, Spellings 28.
- **Breaks:** 127 caught, 0 missed, 0 not made (A01–A85 and C01–C47 as before, plus 17 new).
  - **New archive.py breaks (11):** A86 step 5 not run; A87 case kept; A88 an unchanged source's hash hidden; A89 one pass only; A90 bound 21; A91 bound 19; A92 the names file's hash not hidden; A93 the cuts file's hash not hidden; A94 the class not counted; A95 the stand-in without its path; A96 a hash inside a longer run of hex not found.
  - **New check.py breaks (6):** C48 the checker's step 5 not run; C49 case kept; C50 one pass only; C51 the names file's hash left out; C52 the class not counted; C53 the copy's hash used in place of the source's.
- **Two mends between runs:**
  - Run 8 had one test failure: `test_counts_by_class` did not know the new class.
  - In run 8, A88 (which first broke the starting set of changed files) was missed: the fixpoint corrects that set, so the break changed nothing. A88 now widens the set of hidden hashes instead, and run 9 caught it.

## Dry run (run 9: my name file, r1a's frozen bytes, the made-up cuts, and a file of mine)

- **The added file:** `work/add_hash_file.py` writes `zz-dryrun/hashes.md` (3 lines) into the run's ledger and builds a freeze listing 631 files. Its line 2 holds the hash of `plan/PV1.md` (changed by the made-up cuts) in lower case. Line 3 holds the hash of `plan/PV2.md` (no replacement and no cut in run 7) in upper case.
- **Archive (1) and (2):** 631 files, 101 replacements (machine 0, names 87, key 2, example 10, hash 2), 5 cuts of 19 lines. The two copies and their records: 634 and 634 files, 0 differ.
- **The changed source's hash:** line 2 of the copy is `The hash of a changed source: <sha256 of the unpublished original of plan/PV1.md>`.
- **The unchanged source's hash:** line 3 is kept byte for byte (checked with `cmp`).
- **Where the class `hash` counted:** `round-1/lead.md` 1 (the old row 17) and `zz-dryrun/hashes.md` 1.
- **Check:** G1, G2, G3 and G5 hold. G3 now says "633 files of the copy and their names: no … hash of the freeze, of a changed source or of a cut". G4 fails with 7 places at 3 cut lines (my made-up cuts).
- **Survey stops:** folder-path kinds 890 places; every other kind **0**.
- **rules.json probe:** folder-path 966 places; every other kind **0**.
- **freeze-1** is still refused (`brief-PLANTER.md` changed after it).

## Figures of the README I changed, with their source

| Figure | Source |
|---|---|
| 134 tests | unittest's loader, and run 9 "Ran 134" |
| 127 breaks | `breaks_made.py` (127), and run 9 "127 caught … of 127" |
| 64 hex digits | archive.py 464 `{64,}`, 487–488; check.py 160 |
| at most 20 passes; the 21st refused; a chain of N settles in the Nth pass | archive.py 462, 506, 513, 516; tests at 20 and 21 |
| 50 passes (the checker) | check.py 263, 275 |
| (a) to (d) | archive.py 509 (a); 583–584 (b), (c), (d) |
| the classes counted: five (machine, names, key, example, hash) | archive.py 455 `CLASS_ORDER` |
| copy README "(2 places)" | run 9 copy README line 23 |

## What I did not check

- Case (b) on any input: none can reach it, as above.
- A cut's own hash in the ledger: not hidden, and G3 fails on it (README line 234 says so).
- A hash in the copy's own MANIFEST.json or README.md: step 5 does not process them. They hold only copy hashes and counts, so this cannot happen unless a frozen file's copy is byte for byte some changed source; G3 would then pass over it as a hash the copy itself shows.
- Two changed sources with the same bytes: the stand-in names the first path in sorted order (README); no test covers it.
- The lead's second freeze and real list of cuts: I used my own run directory only.
- The README's long line 143 (the refusals paragraph) was not re-wrapped.

Files are in `C:\Users\logan\source\repos\OpenPHY-parcels\ledgerpub\`:
- `tool\` (archive.py, check.py, test_ledgerpub.py, breaks.py, dryrun.py, README.md)
- `work\LA1.md` (my ledger)
- `work\r8` and `work\r9` (the runs; nothing under `build/` removed)
- `work\add_hash_file.py` and `work\run8.sh` (the dry run's file and script)
