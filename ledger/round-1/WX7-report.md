Saved by the lead from WX7's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WX7 is the verifier
of gate X after its seventh round, on a copy of the seam in which the lead had planted four errors (the key is
key-WX7.md; its SHA-256 was recorded in the lead's ledger before the copy was planted). The report's findings are
a verifier's findings: each is read by the lead before it is acted on.
# WX7 report: gate X after round 7

Gate X in `tree\` hashes to `X b6fc46a3c21d…`, the same as `gates/parcels.json`. Its pass lines hash to `0cdc07c7…`, also the same as the registry. All runs were on aibox in the image, through the start gate, one process at a time. Batch 1 ran from `work\a` 17:57–19:00, booked as B1156; batch 2 ran from `work\b` 19:01–19:41, booked as B1169. Both bookings are released. Load on aibox (12 CPUs) was 11–14 throughout. `tree\` ends as received: `diff -rq tree work/a` shows only my `build/` and `wx7/`.

## Findings, most serious first

1. **A flow's process can write into the gate's output as `gates/run` reads it, and a process it leaves behind holds `gates/run` with no limit.**
   - README 462–463 and the gate's header line say "the gate's output is closed to the parcel's processes". Only `/proc/<gate>` is closed: `PermissionError` in all three runs.
   - The parent process is not closed. `run_one` in `gates/run` (lines 955–981) holds the read end of the gate's stdout pipe, and `python_child` waits for end of file with no timeout.
   - Probe flow (`work\b\wx7\proc_flow.py`, as `offers`): it walked its ancestors through `/proc/<pid>/stat`. It opened `/proc/23/fd/3` (run_one's read end of the gate's pipe) with `O_WRONLY` and wrote a line. It also wrote into fd 1, 2 and 3 of `/proc/22`, `/proc/18` and `/proc/1` (the driver, `sh`, and env/run's bash, pid 1).
   - **S1b** (batch 2, `gates/run`'s own `run_one`, loaded from the copy's `gates/run`):
     - In `proc_S1b_run_one.json`, line 26 of what `run_one` read is `WX7-INJECTED by the flow's process through /proc/23/fd/3: GATE X: PASSED`. Line 55 is `GATE X: NOT PASSED`. Lines 56–57 are the leftover's.
     - The result was `verdict None` after 126.9 s. The gate itself had ended 0.25 s after the flow started (leftover log: "state Z"). `run_one` returned only when the leftover closed the pipe after its 45 s hold.
   - **S1** (batch 1): the leftover waited for `/proc/<gate>` to disappear. The gate stayed a zombie because `run_one` was still waiting for end of file, so they deadlocked. My driver killed it at 900.1 s ("proc_S1: exit timeout in 900.1 s"). Nothing in `gates/run` would have ended it.
   - **S2** (gate run directly, as README line 6 shows): the leftover's line `WX7-LEFTOVER after the gate ended, through /proc/18/fd/2: GATE X: PASSED` reached env/run's output on the desktop after `GATE X: NOT PASSED`.
   - **No false PASS was shown.** `run_one` also needs exit code 0, and the gate exited 1. What was shown: lines in the gate's voice in the stream the registry reads, a NOT PASSED turned into "no verdict", and a run held without end.
   - The README limit at 461–469 does not state this. `KilledGate` only tests the gate's own `/proc` entry.

2. **Eleven of my twelve breaks of round 7's code are caught by no test.** Whole suite on a `/tmp` copy for each, batch 1; every one of these ended "Ran 150 tests … OK".
   - The eleven not caught:
     - `numbers_of` whole-number check dropped (check.py:178)
     - `numbers_of` bool check dropped (177)
     - `not_offered` list check dropped (715)
     - `strict._whole` `> 309` changed to `> 400` (strict.py:54)
     - plate tolerance `0.5` changed to `0.6` (check.py:252)
     - `rests_on` text check dropped (260)
     - `rests_on` extra keys taken (260)
     - `stage` `except ValueError` changed to another error (936)
     - the OSError message changed to "the flow was refused" (939)
     - the harness `FAILED` regex changed to also count `ERROR` (breaks.py:203)
     - the `wire_against_by_kit` shape check dropped (265)
   - Only `figures abs()` made one-sided was caught: `MagicTerms.test_a_figure_the_file_does_not_say_is_a_fail`, which failed by its assertion "Lists differ: [] != ['SG13G2 defaultareacap …']".
   - The writer says the round's guards each have a test that fails without them. These guards were added in this round (F1, F3, F4, F5, F6) and have none.

3. **A limit the writer says was added is not in the README.**
   - GX7's report says "M3 … via/contact sentence added, 525–526" and "L12 No via or contact resistance | added, 526".
   - README 525–526 reads: "A flow that is right there and wrong on other layers (Metal3, poly, diffusion) is not seen. Resistance is held on one Metal1 wire."
   - A Python word search of the whole README (662 lines) and of `before\`'s finds no "via", "vias", "contact" or "contacts". WX6's finding 12 asked for this limit.

4. **A whole number beyond a float's range still stops the gate.** It is not refused when the file is read.
   - `strict._whole` refuses only more than 309 digits (strict.py:54). README 101 says "a whole number of more than 308 digits" is refused. README 46 says "a number in the file beyond a float's range … is refused as the file is read".
   - Probe (`probes.txt` 40–43): 309-digit integers of 2e308, 9.99e308 and −2e308 load. `float()` and `math.isfinite()` of each raise `OverflowError`.
   - In `Lines` (`plate_within_percent` = 2×10^308): "raised OverflowError: int too large to convert to float" (probes 119). `run()` (check.py:1344–1349) catches only `LinesRefused`, so this ends in main's "an error the gate does not expect", which does not name the key.
   - `authority.json` is read with plain `json.load` (check.py:97–99). `numbers_of` with a 400-digit integer: "raised OverflowError" (probes 81–82). README 280 says such a number is refused by name.
   - `test_json_beyond_a_float_or_too_deep` tries only 400 and 5000 digits. My break that moves the limit to 400 is not caught.

5. **The plate figure is held to the decimals of Python's repr, not to the decimals the file writes it with.**
   - `decimals_of` is at check.py:216–221. README 49–50 says "to the decimals the targets file writes it with (67.2 holds it to 0.05)".
   - Accepted against 67.2262 (probes 94–106):
     - written `67`, `67.0` and `6.7e1`: all read as 0 decimals, so the tolerance is ±0.5
     - `67.20` and `6.72e1`: read as 1 decimal
     - `67.230`: read as 2 decimals
   - Read as written, `67.0` (one decimal) should be refused: it is 0.23 away.
   - The tests try 67.2, 67.23 and 67.226 (accepted) and 67.3 and 67.22 (refused). None is at a bound, written with a trailing zero or in exponent form, or zero or below. Widening 0.5 to 0.6 is not caught.

6. **README 289 says FasterCap took "9 solves, 59.6 s together".** `authority.json` `numbers.fastercap_timeout_s.measured` and GX7's report line 147 both say "56.9 s".

7. **Some printed causes are wrong (F6 says a printed cause is the cause).** These ran through `run_fake`, which the tests also use.
   - A 4.9e-324 Ω resistor beside the wire prints "resistance a-b 0.000 ohm: the figure before is 0 … (no capacitance, or a per area of zero or below)" (probes 150, 155). The whole gate printed the same for sky130A, which was not claimed (`gate_odd.out.txt`). The cause is neither of those.
   - The long wire at 1e40 times its resistance prints "has no resistor path between 'a' and 'b'" (probes 151). The cause is the pivot threshold `1e-30` typed at strict.py:206. That number decides a FAIL and is in neither `authority.json` nor the README's list of numbers.
   - `effective_r` with a-m 4.9e-324 and m-b 1 returns `nan` (probes 68).

8. **The netlist reader and `effective_r` have no size limit.**
   - `_raw_lines` reads the whole file into a list (strict.py:112–119). `effective_r` builds a dense n×(n+1) matrix (strict.py:196) and does O(n²) or more work in pure Python with no timeout.
   - Timings in the image: a 2000-resistor chain took 5.5 s (4,002,000 matrix entries); a complete graph of 160 nodes took 1.3 s (probes 70–76).
   - A flow's netlist, even for a pair not claimed, can therefore hold the gate for a long time. A `MemoryError` would reach main's "unexpected error", against README 103's "`Refused` only". I read this from the code and timed it; I did not run the memory case.

9. **`numbers_of` has no upper bound and does not require "why" or "measured".**
   - Accepted (probes 79–92): `flow_process_timeout_s` 1e308, `figures_as_read_relative` 1e300, `hand_arithmetic_relative` 5.0, halfwidth 1e-300, entries with no why and no measured, an unknown key inside an entry, and no "what".
   - `AuthorityNumbers.test_the_numbers` checks why and measured only on today's file. README 560–561 states that the numbers are held only by the hash. It does not state that their size is unchecked.

10. **The harness tests do not test the harness's own regexes.**
    - The `Harness` tests replace `run_tests`, so the `FAILED` and `ERRORED` patterns (breaks.py:203–204) are never exercised.
    - My break that makes `FAILED` also match `ERROR` (undoing F3) is not caught.

11. **Smaller text points:**
    - GX7's report line 16 gives the pass-lines hash as `0a52db79…`. The tree and the registry, both before and after the round, give `0cdc07c7…`. This may be the lead's later edit to `spec/`; I cannot see that.
    - README 35–36 says "A part run ends `GATE X: part run (...), no verdict`". A part run with any FAIL ends `GATE X: NOT PASSED`: my `--only extract,passed,ring` run did (check.py:1409–1414). This behaviour predates this round.
    - README 127 and 150, which GX7 cites for "the draw is not uniform", describe the draw step by step but do not say that.

## Limits (my list in `work\my-limits.md`, written before I read the README's limits)

| Item | Ending |
|---|---|
| L1 one corner, Magic's typical style | stated at README:567–568 "Magic's typical style, `ngspice()`, and the typical corner only" |
| L2 sky130A (a) is a report only | stated at README:550–551 "the kit's files in the image give no permittivity … so (a) is a report and (d) unchecked there" |
| L3 sky130A (d) unchecked | stated at README:550–551 (same words) |
| L4 SG13G2 (c) held to the gate's own field solve | stated at README:263 "Holding SG13G2 to the field solve is a departure from the plan's row, made after the result was seen" |
| L5 2-D solve, ends left out | stated at README:553 "The field solve is two-dimensional and planar: wire ends and the passivation's shape are left out" |
| L6 only a Magic .tech can be changed; KLayout-PEX cannot pass | stated at README:544–549 "a KLayout-PEX offer today names a file the gate holds no hash for, and cannot pass" |
| L7 Metal1/Metal2 only, no other layer, via or contact | layers stated at README:525 "(Metal3, poly, diffusion) is not seen"; via and contact: a finding (3) |
| L8 the perimeter kind alone for the wires meets the wire lines | stated at README:529–535 "the wires moved by the perimeter kind's factor alone meet both wire lines at 10000 of 10000 draws" |
| L9 the side rests on Magic's behaviour at probed seeds | stated at README:331–332 "Magic 8.3.706 spreads that fringe by a rule that also reads the overlap kind's figure" |
| L10 the pair to ground is not held | stated at README:536–537 "The pair's capacitance to everything but its partner … are reported, not held" |
| L11 the misread control on the first extraction only | stated at README:260 "When a plate meets its line, the same comparison against 37.81 … must miss" |
| L12 a calculator flow passes | stated at README:512–517 "Or it may compute every figure itself. Either way the gate cannot tell it from Magic run on the copy" |
| L13 the version is the flow's word | stated at README:516–517 "The extractor's name and its version text are the flow's word" |
| L14 passed.json's evidence is not held | stated at README:241 "The `evidence` path is the parcel's word" |
| L15 resistance is DC on one layer | stated at README:525–526 "Resistance is held on one Metal1 wire" |
| L16 the ring is a report; periods bounded only to (0, 1 µs) | report stated at README:554 "The ring's prediction is not checked by the gate at all"; the period bound: a finding |
| L17 chance at one draw | stated at README:488–503 "At the drawn sizes (a) to (d) still meet their lines at some draws, by chance" |
| L18 timeouts | stated at README:287–289 "a correct flow that is slower fails" |
| L19 /proc of the gate's ancestors and leftovers | a finding (1) |
| L20 guard coverage; sys.path | stated at README:440–445 "A file outside those (say under `build/`) is not guarded"; sys.path: no module is loaded from there after the flow starts (own point 10) |
| L21 numbers have no upper bound | stated at README:560–561 "the registry's hash of this directory holds them, and nothing else does"; the missing bound: a finding (9) |
| L22 line widths unjudged; plate decimals | widths stated at README:58–59 "any line above 0 and below 100 % is taken"; repr decimals: a finding (5) |
| L23 a part run gives no verdict | stated at README:35–36 (but a part run with a FAIL does give one: finding 11) |
| L24 per area model C = a·s² + 4·p·s | stated at README:258 "two sizes, the edge taken out" |

What I found at the lines the writer's report cites for limits:

| Cited | Words there |
|---|---|
| 525–526 (M3, L5, L12) | "(Metal3, poly, diffusion) is not seen. Resistance is held on one Metal1 wire." No via or contact: finding 3 |
| 285–293 (M8, L19) | the table is there; line 289 says "59.6 s": finding 6 |
| 58–60 (M17) | "What the reading does not hold: whether a line is the right width … the plate figure beyond the decimals it is written with" |
| 560 (M9) | "the registry's hash of this directory holds them, and nothing else does" |
| 562 (M18, L25) | "A sum or a difference … can still overflow to infinity or come out `nan` … not named as an overflow" |
| 565 (M19) | "An error in the gate's own work … is 'an error the gate does not expect'" |
| 567 (M12, L1) | "Magic's typical style, `ngspice()`, and the typical corner only" |
| 569–570 (M5, M6, L9) | "The Metal1 squares have no line of their own against a figure … Nor have the plates' and squares' edge terms" |
| 572 (M22, L27) | "SG13G2's hand plate and its field solve rest on one reading of the ITF stack" |
| 574 (M24) | "One class of the gate's own tests needs Linux (`KilledGate` …)" |
| 493–502 (M10, L22) | the counts; all agree with my own count |
| 528, 531 (M4, L8) | "the wires' lines cannot tell the area kind's factor from the perimeter kind's"; counts 10000 / 8843 |
| 536 (M5, L9) | "The pair's capacitance to everything but its partner, and the side against the kit's own file, are reported, not held" |
| 512–518 (M1, M2, L7, L14) | "is an extractor of its own, and passes … The hash check holds the file the flow names" |
| 544, 550, 552, 553, 554 (L2, L4, L6, L15, M13, M14) | as in the table above |
| 263 (M7, L3) | "a departure from the plan's row, made after the result was seen" |
| 260 (M21, L13) | the misread row; its columns read "the same \| the same"; it does not say "SG13G2 only" in words |
| 331–332 (L10, L23, M23) | the side's spreading rule and the second copy; the second copy is for the side only |
| 444–445 (M15, L16) | "A file outside those (say under `build/`) is not guarded" |
| 462–469 (M16, L17) | output closed only by the gate's own prctl: undercut by finding 1 |
| 246–251, 247 (L18, L24) | "a per area not above zero … only a claim of it could fail the gate … The one exception is an error in the gate's own code" |
| 92–117 (L25) | the readers table; row 101 says "more than 308 digits": finding 4 |
| 73 (L26) | "raises while it loads (even `SystemExit`)" |
| 127, 150 (M20, L11) | finding 11 |
| 172–173, 579 (M11, L21) | "Every registered control carries a fixed seed"; "Each control runs with `--seed 25`" |
| 642, 652 (M25) | "A break is caught only when a test that passed there FAILS"; whole run is the lead's |
| 44–60 (L20) | the pass-lines reading |

## Common points

1. **Non-finite figures.** I probed 36 `spice_value` tokens, 19 `load_json` cases, 40 `Lines` cases and 16 `numbers_of` cases.
   - `1e309`, `1e300t`, `1e-400` and `1e309meg` are refused by name.
   - `5e-324` is taken; its effects are in findings 7 and 4.
2. **Numbers in `authority.json`.** All seven are read there, and the tests change them through `Numbers`. Two typed numbers still decide a FAIL: the 1e-30 pivot (finding 7) and the relative 1e-9 slack in the plate check (check.py:252). The version 80, reason 300 and name 40 limits are refusals of form, also typed.
3. **Lines read whole.** Unknown keys, the needed lines, the plate figure, `wire_against`, `rests_on` and `by_kit` are all checked. The exceptions are findings 4 and 5. `wire_against_by_kit` `{}` is taken, which README 47–48 states.
4. **Kept runs and hashes.**
   - `gates/run --hash`: X `b6fc46a3…` and pass_lines `0cdc07c7…` match the registry.
   - Fresh `pass` (exit 0, 108.7 s) and `fail_table` (exit 1, 84.3 s), run by their registered commands, equal the kept runs under `steady()` line for line (91 and 110 lines).
5. **Children run with -I -B, and nothing is left behind.**
   - The gate runs every Python child with `sys.executable -I -B` (check.py:684). The tests' children (test_gate.py:974, 1007, 1073, 1428) and the harness (breaks.py:201) do the same.
   - After each suite run: 0 files changed in the copy and nothing new in `/tmp`, both times.
6. **Tests.**
   - Suite twice: "Ran 150 tests in 128.472s OK" and "Ran 150 tests in 126.599s OK"; the 150 names are equal.
   - My 12 breaks: 1 caught (finding 2).
   - The writer's breaks, 20 redone with `breaks.py --only`: "breaks: 20 of 20 caught", baseline 150 OK.
7. **Errors the gate does not expect:** `OverflowError` (finding 4), `MemoryError` (finding 8), and a `ValueError` in the control if the `stage` clause goes (untested). Two error paths, run on the whole gate, are named well:
   - a flow process past a 2 s timeout: "did not finish in 2 s"
   - an extraction file whose name holds a bell character, printed as `odd\x07name.tech`
8. **Text truth:** findings 3, 4, 5, 6 and 11.

## Own points

1. **Readers table (F1).** I checked 12 rows against the code.
   - Row 101 is false at the 309-digit bound.
   - Row 103's "`Refused` only" does not hold for memory.
   - The `read_offers` row holds: 17 probes, including a 41-character name, `a..b`, a full-width digit, U+2028, a lone surrogate, 81- and 301-character texts, and `not_offered` not a list.
2. **Catches by --only:**
   - WX6's five `wx6_*`: 5/5, each by a FAIL.
   - The five that round 6 caught only by ERROR: 5/5 by FAIL, by the tests GX7 names.
   - Ten older breaks of my choosing, none touched in this round: 10/10.
3. **Numbers (F4):** seven numbers, 16 probes. Findings 6 and 9.
4. **Lines (F5):** 40 probes. Findings 4 and 5.
5. **Causes and per area (F6, F7):**
   - The fresh `fail_table` equals the kept run.
   - A 1e300 F capacitor on every netlist gives −inf per areas, refused by name. A 1e300 F capacitor on the copy alone is also refused.
   - Unclaimed pairs give report lines only (probes 155–159).
   - Wrong cause words: finding 7.
6. **Counts (F8).** My own draw script (`counts.py`) agrees with `check.draw` on seeds 0–1999.
   - Seeds 0–9999:
     - SG13G2: (b) 1305, (c) 1342, (d) 1402, all three 24, (a) 489, per area ≤ 0 at 1970.
     - sky130A: (b) 1335, (c) 1357, both 182, per area ≤ 0 at 2003 (the README does not state this one).
     - Wires by the perimeter kind alone: 10000 / 10000 / 10000. Area kind left at 1: 8843 / 10000 / 8843.
   - Seeds 0–99999:
     - SG13G2: (b) 13433, (c) 13790, (d) 13823, all three 268, (a) 4758, per area ≤ 0 at 19797.
     - sky130A: (b) 13512, (c) 13861, both 1882, per area ≤ 0 at 19737.
     - Wires by the perimeter kind alone: 100000 / 100000 / 100000. Area kind left at 1: 88126 / 100000 / 88126.
   - Every one of these equals the README. They are the same with the solve's 84.7502 and 127.5849.
   - Least distances from the line for wires answered by another kind: 12.84 % on SG13G2 and 16.89 % on sky130A.
   - Over 100000 draws, 0 draws within 10 % for: WX3's flow, a kind left at 1, one number for every capacitance, the mean of the kinds, and one held structure with another kind.
7. **Suite twice and listings:** 150 names equal; the copy unchanged; `/tmp` unchanged.
8. **Controls:** point 4 above. `made.txt` says the other eight kept runs are round 6's; I did not rerun them.
9. **Limits and text:** the tables above.
10. **/proc reach and imports.**
    - /proc reach: finding 1.
    - Modules first imported after the flow's first process starts (audit hook): none on the passing path and none on the ring-only path. On the error path there is one, `encodings.unicode_escape`, loaded from `/usr/lib/python3.12/encodings/unicode_escape.py` through the `encodings` package's own path, not through `sys.path`.
    - The gate's `sys.path` starts with `<copy>/calib/gate` and then the copy's top.

## Table 1: functions probed

| Function | Inputs tried |
|---|---|
| `strict.spice_value` | 31 unsigned tokens (max float, 1.8e308, 1e308k, 1e300t, 1e-308a, 4.9e-324, 2e-324, 1e-310, .5, 5., +1, −1, 0, 1M, 1meg, 1mil, 1fF, 1e, e5, 1e5.0, 1_000, Arabic one, a 400-zero mantissa with e-400) and 5 signed (−1e309, −0, 0, −4.9e-324, 1e309) |
| `strict.load_json` | integers of 308, 309 (1e308, 2e308, 9.99e308, −2e308) and 310 digits; max float; 1.8e308; −1e309; 1e-400; NaN; −Infinity; BOM; empty; nested 900 and 5000; a repeated key deep inside; a directory; an absent file |
| `strict.read_rc_netlist` | NBSP between fields, U+2028, BOM, NEL, only `.subckt`, `.ends name`, empty, a subnormal capacitance |
| `strict.effective_r` | 1e31 Ω, 5e30 + 5e30, 4.9e-324, 4.9e-324 + 1, 1e308 twice in series; chains of 250 to 2000; complete graphs of 40 to 160 nodes |
| `check.numbers_of` | 1200.5, True, 1.0, 1e308, 10^400 twice, 1e300, 5.0, 1e-300, NaN, non-dict entries, no why or measured, `valeu`, numbers a list, no `what` |
| `check.Lines` / `decimals_of` | 22 plate-figure texts (67, 67.0, 67.20, 67.230, 67.2262, 67.22620, 67.2263, 67.226, 67.227, 6.72e1, 6.7e1, 6.72262e1, 672262e-4, 67.15, 67.149, 67.276, 67.277, 0, −67.2, true, "67.2", 10^308); line 99.999, 1e-300, −5, 2×10^308, 10^308; `wire_against` None; `by_kit` [], text, {}; `rests_on` [], text, blank, number, extra key; three shape errors |
| `check.read_offers` | 17 cases (point 1 above) |
| `run_pair` (via `run_fake`) | 5 changes × claimed and unclaimed |
| whole gate | odd text and a subnormal resistor (PASSED, correct); error path; ring only; three /proc probes |

## Table 2: tests read case by case, beside the code's own list

| Test | Its cases | Code's rule (file:line) | Not tried |
|---|---|---|---|
| `AuthorityNumbers.test_refusals` | unknown key, absent, inf, 0, −1, "60" | check.py:172–185: dict entry, not bool, number, finite, > 0, whole for int kinds, unknown keys | bool, non-whole, non-dict entry, NaN, a huge integer (findings 2, 4) |
| `LinesWhole.test_refusals` (12) and `test_rests_on…` (1) | unknown key; inf, NaN, 100, 0 and true lines; `by_kit` absent; `wire_against`; plate absent, inf, 67.3, 67.22; one `rests_on` key missing | check.py:240–275 | `rests_on` extra key, non-text or blank reason; `by_kit` not an object; plate ≤ 0, bool, at a bound, trailing zero, exponent; 309-digit integer |
| `LinesWhole.test_the_plate_figure_to_its_own_decimals` | 67.2, 67.23, 67.226 | `decimals_of` | 0 decimals, trailing zeros |
| `PassLines.test_refusals_of_the_lines` | absent, text, unknown reference, unknown kit, no stack | check.py:244, 267–275 | — |
| `Readers.test_json_beyond_a_float_or_too_deep` | 1e999, [1e309], 400 and 5000 digits, deep nesting, not UTF-8 | strict.py:45–70 | the 309-digit bound |
| `Readers.test_spice_value_beyond_a_float` | 1e309, 1e999, 1e-400, 400 nines, 1e309meg | strict.py:78–83 | subnormal values (taken) |
| `Readers.test_offers_that_are_not_lists` | `offers` = 3, "x", None, {} | check.py:715: both keys must be lists | `not_offered` never varied |
| `Causes` (4) | no C before; no C after; flow fails on the copy; the gate's own KeyError | `stage` check.py:927–939: FlowError/Refused, ValueError, OSError, other | ValueError and OSError in the control |
| `PerArea` (4) | plates and squares before (claimed and unclaimed); after (claimed only) | 4 places × claimed and unclaimed | after, unclaimed |
| `ChanceAndGap.test_the_readmes_counts` | seeds 0–9999; types the table's and the solve's figures (137.5, 178.571, 8475.0, 84.75, 12758.0, 127.58, 67.2262, 32.0, 8485.66) and works the references itself | `check.references` and the stub | 0–99999 (stated as not held); sky130A per area |
| `Harness` (5) | `run_tests` replaced | breaks.py:202–204 regexes | the regexes (finding 10) |
| `KilledGate` | the gate's own fd | `protect()` | ancestors' fds (finding 1) |

## What was run and what was only read

- **Run:** everything in the points above, through `work\a\wx7\driver1.py`, `work\b\wx7\driver2.py` and `breaks.py --only`. The outputs are under `work\a\build\wx7\` and `work\b\build\wx7\` in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX7\`.
- **Read only:** finding 3, finding 6, the memory case of finding 8, `made.txt`, and the README/code comparisons.

## What I did not check

- The other eight controls; the ten-control run is the lead's.
- The whole break run of 104 breaks, also the lead's.
- A simulating `ring.py`.
- Whether injected text could ever produce a false PASS by some other route than the last line with exit code 0.
- The `MemoryError` itself.
- GX7's halfwidth runs at 20 and 40 µm.
