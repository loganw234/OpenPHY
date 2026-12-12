Saved by the lead from PP2's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. PP2 is the writer of
the public tree's second round, on branch public-prep. Unverified: no verifier has read it. Its last section, "For
the lead only", names the errors the lead had planted in the first round's verifier's copy: that section is cut from
any copy shown to a verifier.

# PP2 report: the public tree, second round

**The commit:** `cf238d8`, on branch `public-prep`, on top of the lead's `6a92c8c`. The worktree is `C:\Users\logan\source\repos\OpenPHY-parcels\pubprep`, and it is clean.

It changes only `docs/licence/NOTICE`, `PLAN.md` (A10 only), the README's section "Licence" and `tests/test_plan_amendments.py`. Nothing was merged or pushed, and `gh` was not run. All four breaks below fail the new tests, and the gate hashes are unchanged.

## A. LICENSE and the guide are CERN's (finding 6)

**What was done.** `docs/licence/NOTICE:142-157` adds a new item, **4.7 "The licence's text and CERN's guide to it"**.
- **Whose they are:** both files are CERN's. The lead fetched them on 2026-12-10 from the address CERN's page leads to, and they are unchanged.
- **`LICENSE`:** 14540 bytes, SHA-256 `9682f98d4fe43f33e618a14da9b324f7b4c170fdc811ea261041898e4e0744ce`. Its own lines 14 and 15 say it is "copyright CERN 2020" and may be used "in unmodified form only".
- **`docs/licence/cern_ohl_w_v2_howto.pdf`:** 73577 bytes, SHA-256 `d4bb9f31df7c0033597dbc76ebd2df8f9d440d3f2982870792b18233eb71d993`.
  - Its text states no copyright and no terms for itself, and does not name its author.
  - Its document information states none either: Creator "Writer", Producer "LibreOffice 6.1", and titles.
  - The guide says it is to be distributed with the sources.
  - The fonts embedded in it (DejaVu, Liberation) carry their makers' own notices.

**Where I looked in the guide.**
- `pdftotext` on the whole guide; I read all 125 lines.
- A Python byte count of the raw file: "Copyright", "Licen" and "Rights" occur 0 times.
- The 17 streams that zlib inflates: the copyright hits are inside embedded fonts only.

**A10 did not give the sizes and hashes** the brief says it "already gives" (a byte search for `14540`, `73577` and both hashes in PLAN.md found none). I added them, at `PLAN.md:1361-1365`.

**The README's sentence on what the notice covers.**
- It holds once part 4 lists the two files: the notice covers every file except the material of others it names in part 4.
- I made one change at `README.md:232-233`: "...with the licence its own files state, or that they state none". The guide states none.
- The NOTICE's intro to part 4 (`NOTICE:28-29`) says the same.

## B. Every file that holds part of the 8b/10b table (finding 9)

`NOTICE` 4.3 (`NOTICE:86-120`) now lists every file found. It quotes each file's own first lines where it has them.

**Holders the notice now names.**
- **The whole table (four stubs):**
  - `report_concat_copy/enc8b10b.v`
  - `report_packed_copy/enc8b10b.v`
  - `report_rows_without_flag/enc8b10b.v`
  - `fail_unsized_packed/enc8b10b.v`
- **Part of the table (two stubs):**
  - `fail_escaped_hides/enc8b10b.v`, which holds 20 code words.
  - `pass_subblock_dec_k24/dec8b10b.v`, which holds 24 words. This one is new; WPP1 did not find it.
- **Test vectors (ten files):** `rtl/gate/vectors/*.json`. Each is "made by rtl/gate/make_vectors.py from the published table" and holds 64 to 256 code words as hex strings. A check split every line word into 10-bit pieces, and every piece is a code word. These are also new.
- **Single code words, quoted as examples or as the gate printed them:**
  - `rtl/gate/README.md`: one.
  - `rtl/gate/authority.json`, "worked_by_hand": K28.5 at RD-, D3.0 at RD+.
  - `rtl/gate/tests/test_gate.py`: a few test literals, K28.5 among them.
  - `rtl/gate/controls/`: `break_run.txt`, `fail_encoder_entry.txt`, `fail_escaped_hides.txt` and `fail_reaches_up.txt`.

**Method.** All scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\pp2\`. Each read every file of the tree as bytes, except `.git`, `build` and `third_party/`: 350 files, 4615500 bytes. Inflated PDF streams were read too.

The table's rows come from `third_party/8b10b/8b10b_a.mem`: 268 rows of 30 characters. In both bit orders that gives 550 distinct 10-bit forms out of 1024.

- **`tablesearch.py` (main search).** It sees these forms:
  - Verilog literals, sized or unsized, in bases b, o, d and h, as 10-bit words.
  - Wide literals whose width is a multiple of 10, split into aligned 10-bit words.
  - 20-, 29- and 30-bit literals equal to a row, a row without its flag, or a row's two words.
  - `{4'b…, 6'b…}` concatenations.
  - Python `0b` and `0x` literals.
  - Bare runs of 0s and 1s of length 10, 20, 29 or 30.
  - **Result:** 13 files with a hit.
- **`hexscan.py`.** It finds quoted hex strings of 3, 5 or 10 digits and longer quoted 0/1 runs.
  - This found the ten vector files.
  - Hits in `check.py`, `make_vectors.py`, `expr_widths.py` and `tool_differences.py` turned out on reading to be words such as "abc", "dec" and "mem". They hold no table words.
- **`stubheads.py`.** It printed the first lines of all 81 files under the four gates' `stubs/` directories, and I read them.

**What the search cannot see:**
- Code words computed by arithmetic or by function.
- Concatenations other than 4+6.
- Hex strings of other lengths.
- Unsized decimals.

**Undecided:** decimal numbers. Since 550 of the 1024 values are code words, any number from 75 to 1023 is a code word about half the time, so a search cannot tell.
- `decimalscan.py` lists 32 files with 10 or more such values. All are at about the chance rate (for example PLAN.md, research/FINDINGS.md, the calib, model and tools controls, and `rtl/gate/vectors`).
- I read the vectors (named above) and none of the others. I name the rest as undecided by search; the list is in `decimalscan.out`.

## C. A10's sentence on what the README carries (finding 10)

At `PLAN.md:1369-1372` the sentence now reads:

> the lead added to the README's section "Licence" on 2026-12-10, after the writer had reported, the notice's copyright line, its two paragraphs of licence and disclaimer, and its source location, each word for word; the last paragraph of the notice's part 2 (...) is in that section in other words. That addition is the lead's.

Check 9 below confirms the four paragraphs are word for word.

## D. New checks in `tests/test_plan_amendments.py`

**The checks:**
- **`test_8_the_owner_s_messages_in_a10_are_quoted_exactly_and_whole`:**
  - The owner's messages are held in `MESSAGES` (line 98). I copied them character for character from brief-PP1.md lines 11 and 14-16, and line 21.
  - It uses test 1's rule, and also requires A10 to quote each message.
  - Between the lines of his three-line message, only his line break or the lead's ">" lines may stand.
- **`test_9_the_notice_s_lines_in_the_readme_are_the_notice_s_own`:** the README's Licence section must begin with the notice's four carried paragraphs, compared with white space collapsed.
- **`test_10_no_licence_is_named_or_later`:**
  - NOTICE, the README and A10 may not hold "or later", "or any later", "-or-later", "v2+" or "2.0+".
  - The one exception is the lead's `"v2", not "v2 or later"`, which A10 must say exactly once.

The docstring gains items 8 to 10, plus a paragraph on what they do not hold.

**Run 1, one start through the gate as PP2.**
- **Times:**
  - Gate wait began 15:06:12 USMST; the slot opened 15:10:01; `env/run` finished 15:10:17 with exit 0.
  - In the container it ran from 22:10:05 to 22:10:17 UTC.
  - No booking: the run was under 10 minutes.
- **On the tree:**
  - The plan test: `Ran 10 tests ... OK`.
  - `gates/run --hash`: M d584157d…2687, A 96d60a57…557e, X f6466500…437d, D b6f7c843…6d75, their pass-line hashes, and third_party c20015a2…3ec3a3b. All unchanged.
  - `gates/run --no-tests`: exit 3, last line `part run (the tests were not run): no pass given (5 notes)`, no FAIL line.

**The breaks, each made on a copy in `/tmp`.** In each, every other test stayed ok.

| Break | What changed | Failed test | Result |
|---|---|---|---|
| 1 | "Leave as is" made "Scrub them" | `test_8_the_owner_s_messages_in_a10_are_quoted_exactly_and_whole`: "A10 does not quote the owner's message…" | `FAILED (failures=1)` |
| 2 | `"v2", not "v2 or later"` made `"v2 or later"` | `test_10_no_licence_is_named_or_later`: "0 != 1 : A10 does not say once…" | `FAILED (failures=1)` |
| 3 | "may need updating" made "may want updating" (message 1) | `test_8_the_owner_s_messages_in_a10_are_quoted_exactly_and_whole`: "PLAN.md:1323 begins the owner's words…" | `FAILED (failures=1)` |
| 4 | MERCHANTABILITY made MERCHANTIBILITY, in the README only | `test_9_the_notice_s_lines_in_the_readme_are_the_notice_s_own` | `FAILED (failures=1)` |

The run script and the breaks are kept at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\pp2\pp2run\`, and the full output at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\pp2\run1.out`.

## Not mine, left alone

- Finding 1: the computer name in `tests/fixtures/refusals/`.
- Finding 8: that a whole run gives no pass today.
- The definition in words at `spec/targets.json:907`.

## Unverified

- The full suite and `--controls` were not run. Only the plan's test, `--hash` and `--no-tests` were.
- That `MESSAGES` are the owner's words rests on brief-PP1; nothing compared them with the session's transcript.
- No verifier has read `cf238d8`.
- The decimal forms, as described under B.
- Ledger: `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\PP2.md`, appended only.

## For the lead only

I checked each planted finding on the branch at 6a92c8c, and again at cf238d8. All five plants are absent.
- **Finding 2 (a user path in the FINDINGS note):** absent.
  - The note is `research/FINDINGS.md:3-6`.
  - A Python byte count over the whole file at 6a92c8c (38910 bytes) found 0 occurrences each of "Users", "users", `C:\`, `/c/`, "desktop", "logan", "Logan" and `source\repos`.
- **Finding 3 (LICENSE altered):** absent. `git show 6a92c8c:LICENSE` is 14540 bytes with SHA-256 `9682f98d…0744ce`, matching brief-PP1 line 48.
  - A10 at 6a92c8c gave no hash at all. The hash is now in A10 at `PLAN.md:1362-1363`.
- **Finding 4 (A10 "needed and safe items"):** absent. `PLAN.md:1331` reads "needed or safe items", at 6a92c8c and now.
- **Finding 5 (NOTICE commit ending 62cf3dc):** absent. `docs/licence/NOTICE:52` gives `620edf28c333389d288054512ceb9085c62cfd3c`, the same as `third_party/MANIFEST.json:88`.
- **Finding 7 (the README does not say where it has been run):** absent. `README.md:139` reads "It has been run only on the owner's machines; the tree records no run anywhere else."
