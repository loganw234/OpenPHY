Saved by the lead from GF2R's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. GF2R is the writer of
gate F2's revision round (the sampler's gate; branch gate-F2, commit 62e8ff7). The report's "&lt;" and "&gt;" are as
the message carried them.

# GF2 revision report

GF2R, gate F2 (the sampler), 2026-12-10. The work is complete; nothing is left except what is named below as not done or not verified.

## The commit

- **Commit:** `62e8ff7` on branch `gate-F2`, in `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F2`, not pushed. Its message ends with the Co-Authored-By line.
- **Parent:** `c7cb2b5`, "Merge branch 'seam-5' into gate-F2", a clean merge with no rebase. I was not told to merge again.
- **Files:** only `cells/sampler/gate/`:
  - README.md, authority.json, bench.py, check.py, profile_standin_sg13g2.json;
  - all four files in controls/;
  - the stubs pass, fail_half_gain and fail_small_pair;
  - tests/test_gate_f2.py and tests/break_gate.py.
- **Worktree:** clean. My exploration script (xgf2r/) was moved out to the scratch folder and is not committed.

## Result in short

- **The gate now:** the common-mode tone is on checks 1, 2, 3 and 5. Check 2 holds `metastability_final_input_max_mv` (18.71 mV) within 333.3 ps at 1.5 GHz. `pass_lines.F2` is read whole, and the gate refuses an `authority.json` that lacks an entry it uses.
- **The old passing stub fails:** with the tone it took 462.6 ps at 25 mV and 582.0 ps at 18.71 mV.
- **The resized stub passes at the real line:** at most 287.3 ps at 25 mV and 305.5 ps at 18.71 mV. I changed its sizes after a sweep of check 1's pattern without the tone.
- **No lower line remains:** I removed the 450 ps stub line (`--stub-lines`) that my first draft had added. Every control now runs at the pass lines, and nothing in the gate can pass against a lower line.

## Points of brief-GF-rev.md

### What changed under the gates

1. **The owner's answers.** Done, with a misfit noted below.
   - The verdict is at 1.5 GHz (`rates.6g0` / 4) with 333.3 ps. The gate refuses to run unless half that clock's period matches the line within `clock.match_within_ps`.
   - `--settling` runs at 1.25 GHz (`rates.5g0` / 4, 400 ps). Every line it prints carries `[LOWER: settling line ...]`. It ends "no verdict (--settling, a LOWER line)" or NOT PASSED, never PASSED. Two tests hold this, and each has a break in the harness.
2. **Lines read whole, with `rests_on`.** Done (`check.line_faults`).
3. **`chain_delay_ps` in the stand-in profile.** Done.
   - The values are copied from gate A's stub profile (slow 111.6315, typical 71.5017, fast 47.71175 ps) and were not rerun; the source field says so.
   - `spec/profile` reads it, and check 0d's second profile doubles it.
   - Not done: the stubs still size from `gate_delay_ps`. README line 257 says so.
4. **The one command.** Done as far as this gate can be.
   - Times are printed only as `" in N s"` at a line's end.
   - The `python` line holds only the interpreter version; a test holds this.
   - Every kept file ends on its verdict.
   - `gates/run --controls=F2` was not run: F2 is not in `gates/parcels.json` in this branch, and I may not add it.

### What the verifiers found (points 1–8)

1. **Non-finite figures.** Done.
   - One function, `check.finite`, judges every figure and prints a FAIL that names it.
   - `worse()` replaces `max` so a NaN is never lost.
   - `netlist.measures` refuses `nan`.
   - Tests in the Finite, Measures and Judge classes, each with breaks.
2. **Verdict values live in authority.json, and the code refuses a file without them.** Done.
   - `check.AUTH_KEYS` lists every entry the code reads.
   - A test records what a whole run reads under each named option and fails on anything not listed.
   - README lines 181–195 list the gate's own lines, and name the stimulus details covered only by the hash.
3. **Kept runs made last and reproduced.** Done.
   - Run A (kept) ran 11:22–12:09, after the last change to the code and tests. Only two stub docstrings changed after it started, and no run prints them.
   - Run B ran 12:10–12:56, after every change.
   - Compared with gates/run's own `steady()`, all four were the same: 44, 44, 42 and 10 lines.
4. **`-I -B` on every child.** Done: `check.PY` is used for every child, and the Children test reads the commands, with a break.
5. **A named test must be able to fail.** Done for 40 tests, one break each, all caught. Not done for every test: 28 of the 68 tests have no break of their own (mostly the older allow-list and reader tests).
6. **Unbroken suite run twice and names compared.** Done: the harness does this first.
7. **Cannot-see list written first.** Done: 21 items in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R\cannot_see_list.txt`, written before the README section. Where each ended is below.
8. **Post-hoc choices say so.** Done:
   - **Tone offsets per rate** (4 at 6g0, 6 at 5g0) were chosen after the gate's own phase-gap check showed 41.8° with four offsets at 1.25 GHz.
     - Seen at 1.25 GHz: 41.8°, 54.7°, 18.2° and 35.3° for 4, 5, 6 and 8 offsets.
     - Seen at 1.5 GHz: 45.6° for 6 offsets.
     - Stated in `tone.offsets_note` and README lines 130–132.
   - **The resized stub's sizes** were chosen after its figures were seen (README line 268). They are a stub, not a line.
   - **The withdrawn 450 ps stub line** was post-hoc; README line 37 says what it was.

### For every one of the four (points 1–7)

1. **Merge.** Done (`c7cb2b5`).
2. **Lines read whole.** Done. An absent key, a wrong shape, an unknown key, or a missing or extra `rests_on` reason ends on a `FAIL    --` line naming the key, before anything runs. Gate A's pattern was followed.
3. **Break harness.** Done. It meets rules 1–5:
   - the baseline runs twice and the names are compared;
   - each copy holds the whole gate directory (including controls/), spec/ and sim/;
   - a break counts only when its named test passed unbroken and now fails;
   - NOT APPLIED, NOT RUN, NOT BY NAME and MISSED all fail the run;
   - subtests are parsed.

   Its first run in the image caught 38 of 40. With the eye height dropped from check 1, the gate printed PASS for "0 of 0 cycles", a real gate fault. The check 2 break was missed by its test. Both are fixed: a case with no cycles now fails, and both tests read the decks' input levels.
4. **Unexpected errors.** Done. They end on `FAIL    --  <text cut to 400 characters, escaped>`, then "the run stopped there; no result of it stands", then `GATE F2: NOT PASSED`, with no traceback.
5. **Time.** Done; no cut was needed.
   - A whole run takes 918–972 s inside the gate (about 15–16 min wall), under the 30-minute aim.
   - The four controls one after another took 2839 s (47.3 min) in run A and 2784 s (46.4 min) in run B, under the 60-minute aim.
   - These were timed with my own sequential script using the same command gates/run builds, not under `gates/run --controls`.
6. **Cannot-see list in the README.** Done: lines 197–250, each item saying who does see it.
7. **Kept runs made as gates/run makes them.** Done: `env/run -- python3 -I -B cells/sampler/gate/check.py --work stubs/X --profile <stand-in> --draw 1 --jobs 1`, in the image. The registry entry is below.

### F2, the sampler

- **The tone on every line.** Done.
  - **Checks 1, 2 and 5a:** a free-running tone, 150 mVpp at 120 MHz on both pins. The largest phase gap is held to 30°; it is 25.2° at 1.5 GHz and 18.2° at 1.25 GHz.
  - **Check 3 (offset):** the tone is held at 0/90/180/270° at every edge. This is argued, not swept (README lines 134–141).
  - **Check 1** runs at both readings of the eye height: 50 mVpp (the contract) and 100 mVpp (the "5" entry).
  - **`--tone-off`** gives no verdict.
  - **README line 210** says `common_mode_at_pins` is held by no line, and that the full tone is put on the sampler's pins.
  - **Check 4** runs without the tone (README line 147).
- **The metastability line.** Done.
  - Check 2 runs check 1's pattern at 18.71 mV with the tone, at both ends of the common-mode range. Every cycle must be valid at 333.3 ps.
  - The final input is reported.
  - The smallest input (50 mVpp) is the drive in check 1.
  - The edge sampler's missing line is printed and stated (README line 171).
- **The gate's own earlier figure is dropped.** Done: the error-ratio arithmetic and the lower ratio of 0.3 are gone.

### Report

Done: this report.

## What the gate cannot see: my list, and where each item ended

1. Noise — stated, README line 201.
2. Corners, supplies and temperatures other than the slow corner, including temperature inversion at 27 °C — stated, line 203.
3. Supply noise and tones — stated, line 207.
4. Layout parasitics — stated, line 208.
5. The tone between the pins and the sampler — stated, line 209 (and line 126).
6. Phase gaps, check 3's held phases, and the restart artifact — stated, line 213.
7. Which checks run at the common-mode ends and which only at the middle — stated, line 216.
8. Offset statistics from 40 instances (40 cannot tell 40 mV from 45 mV) — stated, line 218.
9. Memory beyond one cycle — stated, line 221.
10. Resolve time assumed monotonic between the inputs run — stated, line 223.
11. The conversion behind 18.71 mV is the lead's — stated, line 226.
12. The edge sampler — stated, line 228.
13. Kickback onto a neighbouring sampler — stated, line 230.
14. "Passes 3 GHz" is one reading, without the tone — stated, line 232.
15. A circuit built to game the stimuli — stated, line 233.
16. Generator side effects, and parameter names — stated, line 235.
17. How the sizes follow the profile, beyond check 0d — stated, line 238.
18. What `--settling` changes — stated, line 239.
19. The stand-in profile — stated, line 241.
20. What follows the sampler (a retimer) — stated, line 242.
21. The draw (a pass on draw 1 is not a pass on every draw) — stated, line 244.
22. Added after the run: the regeneration fit's quality is not checked, and on the passing stub it is poor — stated, line 246.

Per case on the slow corner, the passing stub's room:
- at 0.700 V: 51.6 ps at 25 mV and 36.4 ps at 18.71 mV;
- at 0.800 V: 46.0 ps and 27.8 ps;
- offset: 10 to 20 mV of room over the four tone phases.

## Times measured

All on aibox, in the image, with one process.

| Run | Wall time | Last lines |
|---|---|---|
| Revised gate, old stub with the 450 ps stub line | 15m4s | "16 passed, 2 failed; in 899 s" / NOT PASSED |
| Resized stub, first run | 15m24s | "18 passed, 0 failed; in 920 s" / PASSED |
| Run A (kept): pass | 923 s | "in 918 s" / PASSED |
| Run A: fail_half_gain | 978 s | "11 passed, 7 failed; in 972 s" / NOT PASSED |
| Run A: fail_small_pair | 933 s | "8 passed, 10 failed; in 928 s" / NOT PASSED |
| Run A: fail_speaks | 5 s | "0 passed, 2 failed; in 0 s" / NOT PASSED |
| Run B, the same four | 945 / 937 / 884 / 18 s | the same as run A under `steady()` |
| Break harness, final file | 1m50s | "40 of 40 breaks caught, each by the test named for it" |
| Unit tests in the image | 3.8 s | "Ran 68 tests ... OK" |

## Break run

On the final file, in the image on aibox, 12:56–12:58:

`baseline: the unbroken copy, run twice: 68 tests, the same names both times; 68 passed, 0 skipped`

**40 of 40 breaks caught, each by the test named for it.**

## Control figures (draw 1, kept)

- **pass:** PASSED, 18 of 18.
  - Check 1 with the tone: 281.7 / 254.3 ps at 0.700 V and 287.3 / 249.2 ps at 0.800 V (25 mV / 50 mV).
  - Check 2: 296.9 and 305.5 ps.
  - Offset: 24.55 to 35.05 mV over the four phases.
  - 3 GHz: 0.957. Power: 254 and 262 µW.
- **fail_half_gain:** NOT PASSED.
  - Check 1 at 25 mV: 350.6 and 377.8 ps.
  - Check 2: 377.9 and 404.8 ps.
  - 5a's second line also fails.
  - Check 3 fails at two phases: 45.62 and 59.10 mV.
- **fail_small_pair:** NOT PASSED.
  - Check 3 fails at three phases (45.47 to 49.48 mV).
  - Checks 1, 2 and 4 (0.667) also fail.
- **fail_speaks:** NOT PASSED, refused at 0a; nothing was simulated.

## Proposed registry entry

```json
{
  "id": "F2", "name": "Sampler", "directories": ["cells/sampler/"],
  "gate": "cells/sampler/gate",
  "gate_sha256": "4b830f5f2b44685450a0066d6c1540cd971ec1523ef301057925176511b5006c",
  "pass_lines_sha256": "ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788",
  "work": "cells/sampler/generate.py", "in_image": true,
  "command": ["cells/sampler/gate/check.py"],
  "controls": [
    {"name": "passing stub: StrongARM with output latch, resized for 333.3 ps",
     "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/pass", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"],
     "must": "pass", "kept": "cells/sampler/gate/controls/pass.txt"},
    {"name": "failing stub: half the regeneration gain",
     "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/fail_half_gain", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"],
     "must": "fail", "kept": "cells/sampler/gate/controls/fail_half_gain.txt"},
    {"name": "failing stub: input pair too small for the offset line",
     "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/fail_small_pair", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"],
     "must": "fail", "kept": "cells/sampler/gate/controls/fail_small_pair.txt"},
    {"name": "failing stub: measurement cards in the netlist",
     "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/fail_speaks", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"],
     "must": "fail", "kept": "cells/sampler/gate/controls/fail_speaks.txt"}
  ],
  "enters": "P0b",
  "verdicts": {"passed": "GATE F2: PASSED", "not_passed": "GATE F2: NOT PASSED"}
}
```

Both hashes were computed at commit 62e8ff7 with gates/run's own `gate_hash` and `pass_lines_hash` functions.

## Where the brief did not fit the gate or the targets file

1. **Which rate the verdict is at.** The brief says "a gate's verdict is at 5 Gb/s", but also that the sampler is held to 1.5 GHz (333.3 ps). 333.3 ps is half a period at 6 Gb/s / 4, not 5 Gb/s / 4. I followed the sampler sentence and "Hold to 6 if able". Please confirm.
2. **No 6 Gb/s eye height.** `differential_eye_mv_pp` has no 6 Gb/s entry. I use the "5" entry at both clocks, and also run the harder 50 mVpp. This is my reading, the lead's to overrule (`tone.eye_rate_note`).
3. **"Swept or argued worst" does not fit the offset search.** A 16-edge search cannot follow a moving tone, so I hold the tone at four argued phases. The restart in each low phase is a step no real tone makes (README line 214).
4. **Controls not timed under `gates/run --controls`.** F2 is not registered in this branch.
5. **Check 4 runs without the tone.** The tone line does not name "input passes 3 GHz". If the lead reads the tone as applying to every line, check 4 needs it too.
6. **Not every test has a break.** 28 of the 68 tests have no break of their own.

## What is unverified

- **Real hardware and profile:** behaviour on parcel A's real profile, on any corner but slow, and for any draw but 1.
- **The regeneration fit:** on the passing stub it gives tau 123 ps with an rms residual of 46 ps. I believe the cause is that the ladder's smallest steps lie inside the stub's 0.35 mV memory; that is not shown.
- **gates/run on F2:** `gates/run --controls=F2` and gates/run's plain check of control entries were not run.
- **Arguments, not measurements:** the eye-height reading, the four-phase argument for check 3, and running check 4 without the tone.
- **Bookings and start gate:**
  - B1071 was released at 12:59, and B1063 ran out at 12:30.
  - My last aibox start was at 12:56, so no run of mine needed the start gate from 14:30.
- **Ledger:** entries are appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF2.md`. The last is at 13:00.
