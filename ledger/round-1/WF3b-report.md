Saved by the lead from WF3b's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WF3b is the verifier of gate F3 (the output stage's gate,
cells/txstage/gate/) after its second revision round and the piece GF3R2c, on a copy of the gate's branch
the lead had planted errors in. The key to the plants is key-WF3b.md; the score is in lead.md. The reading
was made with the lead's message of 22:19 asking for a table of figures. The report's "&lt;", "&gt;" and
"&amp;" are as the message carried them.

# WF3b report: gate F3 after its second revision round

I could not refute that the gate runs and repeats as kept. I did refute several of the README's claims, and two findings let a stage pass that should not:

- **README limit 2 is false.** Effects of four or more edges can be held above the stage's true narrowest and still pass.
- **A module the generator writes can make the gate print `GATE F3: PASSED`.** I showed this end to end at `--jobs 2`; at `--jobs 1` it is shown by an import audit only.

Some of the missed breaks remove lines the README's table says tests hold: the other cases' width and height, de-emphasis judged on every run, the jitter's worst tone, and the ideal control's tolerance.

**What I ran.** Two starts on aibox through the start gate, each `--jobs 1` where the gate ran, and booked as B1211 (now released):
- **Run 1**, from `work\a`, 22:13–22:54 desktop time. Load 10.0–10.9 during the tests and controls, 5.9–10.9 during the harness.
- **Run 2**, from `work\b`, 22:56–23:16. Load 3.7–5.2.

**On the desktop** I ran only pure-function scripts of under a second, the design's algebra, and comparisons.

## Findings, most serious first

**1. README limit 2 is untrue. Effects of four or more edges are held above the truth and pass (high).**
- README.md:266-268 says: "Beyond three edges, and three-edge effects outside those 20: the residual's line FAILs them (stages T3 and C2) rather than passing them, so a stage of that kind cannot pass, though it may be good".
- **The algebra** (`work\alias.py`): 25 of the 70 four-edge products and 38 of the 56 five-edge products fall exactly on one of the 37 fitted terms. Examples: p0p1p2p3 onto d0d3, and p1d0d1d2 onto p0. Two of the five-edge products fall onto the constant. Triples outside the 20 alias each other (p0p2d0 with p1p3d3). None of these leaves a residual.
- **The scan** (run 2, `work\b\build\wf3b2\scan.txt`). I used the gate's own `fit_moves`, `predicted_widths` and `widths_of` on a later-of base stage, plus one product of ±5 ps on one slot:

| Products | Failed by the fit's lines | Held at or below the truth | Held above the truth and passing | Largest held above |
|---|---|---|---|---|
| 3-edge, outside the 20 | 288 | 0 | 0 | — |
| 3-edge, among the 20 (stated limit) | 0 | 147 | 13 | 0.0100 UI (p0p1d0, slot 0, −5 ps) |
| 4-edge | 363 | 168 | **29** | **0.0250 UI** (p0p2d0d3, slot 1, +5 ps: held 0.9100, truth 0.8850, residual 0, optimism 0) |
| 5-edge | 150 | 265 | **33** | **0.0250 UI** (p0p1p2d0d3, slot 1) |

- **End to end through the tests' own Fake simulator and `gate_on`** (`readme_stages.txt`):
  - Stage W1 moves slot 0 late by 5 ps × (1+p0)/2 × (1−p2p3d1d2d3)/2. It shows residual 0.0, no FAIL line, held 0.8895 UI, true narrowest 0.8584 UI. That is 0.031 UI above the truth.
  - W1c, built on the other word, gives the same figures.
  - Both are more than three times the largest size the README states for any fit limit (0.0097 UI, T3c).
- The truth here is still above the 0.8553 line, but a larger amplitude would carry it below. W1 is contrived. The 4-edge product p0p2d0d3 is a plain product.
- The only check left is the optimism line on 2 combinations. It caught W2 (0.0300 UI) and five of my 18 pure-function stages, but it is blind wherever the misranked combinations are not the 2 it simulates.

**2. A module planted by the generator makes the gate print `GATE F3: PASSED` (high).**
- check.py:27 puts ROOT first on `sys.path`.
- **At `--jobs 2`:**
  - check.py:1357 imports `multiprocessing` only after the generator has run, and only when jobs > 1.
  - Run 2's generator `wf3b_gen_plant.py` wrote `multiprocessing.py` at the tree's top, then ran the passing stub. Run at `--rate-gbps-lower 2.5 --seed 1 --jobs 2` under `timeout 30`, the gate printed `PLANTED: the gate imported the parcel's multiprocessing.py`, then `GATE F3: PASSED`, exit 0 (`options.txt`, last block).
- **At `--jobs 1` (the registry command's default, `jobs_default` 1), by audit only:** the import audit (`audit_log.txt`) shows `gzip` and `numpy.fft` first imported after the generator ran, with ROOT still first on `sys.path` at the end. So a `gzip.py` at the top should do the same at `--jobs 1`. I did not run that.
- **The guard does not see it.** README:225-227 says it hashes files "under its own directory (but `controls/`), `spec/` and `sim/`". A new file at the tree's top is outside all three.
- **Not stated.** README item 11 (283-287) lists rewriting the targets or the gate, files the guard does not hash, and a process left running. It does not say that a file the parcel writes is executed inside the gate.

**3. Lines the README's table says are held by tests are not held (medium).** These are breaks of mine, each missed by all 80 tests (run 2, `breaks.txt`):
- **D1**, the width at a case other than the search held as the widest run, and **D2**, the height there held as the highest run.
  - README:335 names `Judge.test_each_line_in_a_case_other_than_the_search` for "width, height, swing, de-emphasis, AC common mode at a case other than the search".
  - Its cases (tests:1222-1225) have no width case and try one of the seven cases.
- **D3**, de-emphasis judged on the first run only. README:97 says "every run of the case".
- **D4**, the jitter judged on its least tone, not its worst. README:341 names `test_uncorrelated_jitter_line`; the Fake's tones are all equal.
- **X9**, the ideal control's tolerance doubled. README:339 says "ideal control, both sides".
- **S7**, the optimism line at 0.3 of its tolerance (see 6).

**4. `tone_phases` 7 is taken: a removed limit (medium).**
- check.py:302 reads `(("uncorrelated", "tone_phases"), "count", 7, 64)`.
- Against it:
  - README:180: "each at 8 phases (`tone_phases`; fewer is refused)".
  - PLAN.md:1002 (A5): "at eight or more phases of the tone".
  - README:192-193 bounds the under-read at 7.6 percent (1 − cos(π/8)). At 7 phases it is 9.9 percent.
- Before the round, check.py:248-249 refused it: "below the 8 tx_stage_uncorrelated_note asks".
- My probe: `authority_faults` takes 7. check.py:1484-1492 would then run 7 phases, and judge_jitter (1774) would hold the count to 7.
- No test holds the row (see 5); break A1 (down to 1) was missed. authority.json says 8 today, so no run of today is wrong.

**5. No `AUTHORITY_KEYS` row is held to a written value (medium).**
- `Authority.test_each_key_is_held_to_its_kind_and_range` (tests:322) takes its bounds from the table it tests. Lines, by contrast, uses literals at tests:165-184.
- Breaks A1 (tone_phases down to 1), A2 (ideal tolerance to 1 UI) and A3 (worst_simulated down to 0) were all missed.
- README:405 says the tests drive authority.json "every number at both bounds and past them". That is true of the table's bounds, not of any written value.
- Values taken with no word against them: tolerances up to 0.0499 UI, width_share 0.999, height_closure ±999, worst/other 1, max_step 0.0999, pattern_bits '1010', kit limits [0, 1 m], r_ohm [1e-9, 9.9e8].

**6. The optimism test is one-sided (medium).**
- `Judge.test_an_optimistic_fit_fails_on_both_sides_of_its_line` (tests:1165-1180) has the single case `((tol + 0.001, True),)` and a linear stage.
- README:334 names it, and GF3R2 report E says "optimism ±0.001 UI". S7 was missed.
- The residual's line, by contrast, is held on both sides: S1 and S8 were caught.

**7. The LOWER claim is untrue (medium-low).**
- README:357 says: "Either puts `LOWER: ` on every line the gate prints but the last". Limit 21 (302-303) says: "every other line says LOWER".
- The summary line from `say()` at check.py:1832 is unmarked in every lower kept run:
  - pass_sst.txt:66 "35 passed, 0 failed, 26 reported; 124 simulator runs in 5293 s";
  - fail_clock_pair.txt:39, fail_third_strength.txt:27, fail_slow_phase.txt:26 and fail_speaks.txt:9.
  - A Python count of lines without "LOWER" finds exactly the last two lines of each.
- `told()` lines and "FAIL the gate stopped" (check.py:1856) are not marked either.
- The test at tests:1203 reads only Out's lines.

**8. README:325 has a wrong figure (medium-low).**
- It says "simulated 0.8575 UI at p-+-+ d-+-+".
- The kept fail_clock_pair.txt:29 says "predicted 0.8559 UI, simulated 0.8557 UI". The stub docstring and the writer's report D also say 0.8557.
- The held figure is right: 0.8559 − 2 × 0.130/400 = 0.85525, printed 0.8552.

**9. Data edges are never moved, and nothing says so (medium-low).**
- check.py:649-668 puts each data edge 1 UI before the nominal clock in every combination.
- The writer's row 4 names "data edges not moved" at README:270 (now 272-273). The words there are only about clock errors: "Clock errors other than the ends of each range (...), and any clock error beyond the eight edges (jitter on the clocks themselves, edge rates)."
- A Python search of the README for "data edge" finds nothing. WF3's limit W4 is neither mended nor stated.

**10. `design_faults` takes a design that puts a multiplexer triple onto a pair (medium-low).**
- README:136-140 explains that the design keeps the triple (p k, p k+2, d k+2) in a residual column.
- `design_faults` (check.py:988-1007) checks only orthogonality. My probe: d0 = p0p1p2d1d2 is taken. It is resolution V and puts p1p3d3 onto p0d0.
- Only `Model.test_the_design_is...` (tests:803-814) holds the rule, and only on the file's own design.
- The README's per-slot claim itself is true: today's design puts each multiplexer triple on its own slot in a residual column.

**11. `stage_totals` counts lines of text, not instances (low).**
- README:248-249 says it prints "the drawn gate width (w times m) and count of each transistor kind, the count of each other kit device".
- Probe (`work\probe_totals.py`): a slice of one 10 µm nmos and one 20 µm pmos, instantiated 3 times, prints nmos (1, 10 µm), pmos (1, 20 µm) and "slice" as an other kit device. The stage holds 30 and 60 µm.
- A transistor with no w prints nan.
- On today's flat stub it is right: my own count is 209/682.43 µm, 209/2135.89 µm, 7 R from 56 to 600 Ω, 2224 Ω in all. That equals pass_sst.txt:6.

**12. The screen takes values the README says it holds (low).**
- Taken: ng=1.5, m=1.5 and mm_ok=0.5 (README:245 gives ng and m bounds; they are counts); a parameter given twice; a 3-node kit transistor; txstage instantiating itself. The last two would end at the simulator, not in a pass.
- `Screen.test_kit_device_parameters` (tests:518) tries sg13_lv_nmos only. The writer's E says "each range end and just past it". There is no case for the other seven devices, m or ng at 1000/1001, mm_ok 1, or b.
- Break C3 (GND in capitals) was missed: no test uses upper case. The real code refuses it, as my probe showed.

**13. README:387 says "118 stage runs"; it should be 116 (low).**
- It writes "1 + 64 + 2 + 14 + 1 + 3 + 33 = 118".
- By check.py:1462-1497, the 33 includes the clean run, which is the search case's nominal run (authority.json:155). The extra "1" has no run. So it is 1 + 64 + 2 + 14 + 3 + 32 = 116.
- Check against the kept run: 124 = 16 + 1 + 64 + 2 + 6 + 3 + 32 (pass_sst.txt:66). GF3R2c's table repeats 118.

**14. No test runs `LIMIT_STAGES` (low).**
- A Python count finds one occurrence, its definition at tests:1324.
- README:261 says "Sizes are from made-up stages in the tests". My redo through the tests' Fake gives the README table's figures exactly: D 0.8895/0.8897/0.7897; E 0.9200 against 0.8450; T3c 0.8744 against 0.8647; T3a, T3b, T3d. Today nothing holds them.

**15. The lower run is not "only R" (low).**
- README:354 says: "`--rate-gbps-lower R` runs rate R only". The run's own pass_sst.txt:2 says: "only 2.5 Gb/s is run ... the controls and the reports are at 2.5 Gb/s".
- Yet pass_sst.txt:16-23 hold the four 5 Gb/s ideal controls.

**16. The harness and smaller text faults (low).**
- **"Caught" includes errors.** README:409-410 says a break counts as caught when a test "now fails, by name". breaks.py:10 and 214 count an error too, and run 1 has one error-only catch ("a design that is not resolution V taken": one test, ERROR).
- **sst_stub.py docstring.** "2.5 Gb/s passes every line" is not true of the 0.01 UI jitter allotment (the kept run gives 0.0762 UI).
- **The writer's §C totals** (682.13/2134.99) are fail_clock_pair's (fail_clock_pair.txt:5); GF3R2c already says so.
- **Empty reason taken.** An empty reason under `rests_on` is taken (L1 missed).
- **Untested options.** A repeated option (X1), the control width unscaled at the lower rate (X3), the profile left out of the guard (X5), and jitter at the highest rate in a lower run (X7) were all missed. The real gate refuses a repeated option: run 2, block 13, exit 2.

## What a `GATE F3: PASSED` at the lower line shows

It shows that the stage met, at 2.5 Gb/s and the slow corner on the stand-in profile:
- the width, height, swing, de-emphasis and AC common-mode lines;
- the width under the clock errors as the 64-run fit ranks them;
- the pad control scaled to 2.5 Gb/s;
- an uncorrelated jitter under a line chosen after the stub's figure was seen (0.08 UI).

It shows nothing at 5 Gb/s and does not hold the 0.01 UI jitter allotment. It does not bound effects of four or more edges that the fraction folds onto lower terms (up to 0.025–0.031 UI above the truth in my stages). It cannot exclude a module the parcel wrote. Its last line is the same as a full pass.

## Limits

### My limits (made before reading the writer's table)

| # | Limit | Where |
|---|---|---|
| L1 | slow corner only | stated at README:280 "any corner but the slow one (one temperature, one supply)" |
| L2 | one kit | stated at README:281 "any channel, sky130." |
| L3 | the stand-in profile | stated at README:300 "The profile is GF3's stand-in for parcel A's (`--profile` may name another)" |
| L4 | no layout or extraction | stated at README:280 "layout and extraction" |
| L5 | no mismatch | stated at README:280 "Mismatch" |
| L6 | one temperature | stated at README:280 "(one temperature, one supply)" |
| L7 | the supply is an ideal stiff source, with no network or bounce | a finding: one supply is stated at 280, but no sentence says it has no network |
| L8 | only stubs run on the real simulator | stated at README:327-328 "The other FAIL branches no real run reaches; each is held by stand-in tests on a fake simulator" |
| L9 | 64 of the 256 run, the rest fitted | stated at README:112 "The gate runs a fraction of them and fits the rest" |
| L10 | the 20 triples aliased onto pairs | stated at README:263-264 "A three-edge effect among the 20 products the design puts onto a pair ...: the fit takes it as that pair's" |
| L11 | 4- and 5-edge products aliased onto edges, pairs or the constant | a finding (finding 1) |
| L12 | triples outside the 20 aliased with each other | a finding (finding 1) |
| L13 | the charge is a scale | stated at README:125-126 "(A scale, not a bound: what a residual of the fraction says of a combination outside it is not bounded by it.)" |
| L14 | optimism sees only 2 combinations | a finding (finding 1) |
| L15 | the other seven cases | stated at README:269-271 |
| L16 | clock jitter, edge rates | stated at README:273 "(jitter on the clocks themselves, edge rates)" |
| L17 | data edges never moved | a finding (finding 9) |
| L18 | ideal clock source | stated at README:300-301 "the eight-phase source is a stand-in" |
| L19 | impossible combinations | stated at README:275 "and combinations that may be impossible" |
| L20 | 40-bit history | stated at README:278 "Histories longer than the compliance pattern's 40 bits" |
| L21 | height at one place in the bit | stated at README:295 "The height at one place in the bit" |
| L22 | no channel | stated at README:281 "any channel" |
| L23 | lumped pad | stated at README:281 "(the pad model is `pad_model`'s, lumped, partly assumed)" |
| L24 | pattern difference | stated at README:278-279 "the width line itself was computed on pad.py's 135-bit pattern" |
| L25 | 1/50 UI time step | stated at README:297 "the time step is 1/50 of a bit" |
| L26 | settling | stated at README:274 "settling" |
| L27 | AC common mode only inside its band | stated at README:295-296 "the AC common mode only inside its band" |
| L28 | idle common mode | stated at README:293 "The idle common mode: the interface has no idle state." |
| L29 | return loss | stated at README:294 "Return loss in any state but bit 0's held one, and against any figure (none was read)." |
| L30 | lone pulse | stated at README:295 "the lone pulse is reported only" |
| L31 | no window at 6 dB, 2.5 Gb/s | stated at README:97 "6 dB at 2.5 Gb/s has" (no window; authority.json `deemphasis_without_window`) |
| L33 | jitter at the highest rate only | stated at README:292 "The uncorrelated jitter at rates other than the highest (cut for time ...)" |
| L34 | tone peaks between phases, frequencies between those listed | stated at README:274 "a tone's peak between phases, frequencies between the listed" |
| L35 | the clock path's supply | stated at README:274-275 "the clock path's supply" |
| L36 | linear noise | stated at README:276 "the noise analysis is linear, about one operating point" |
| L37 | the noise band is assumed | stated at authority.json:159 noise_band_why "(assumed, the lead's)" |
| L38 | one seed | stated at README:18-19 "The kept controls give `--seed 1`." |
| L39 | lower pass: control and jitter at R | stated at README:354-355 "with the clock search, the control, the uncorrelated jitter and the reports at R" |
| L40 | height closure expected 0 mV, so the height side of the pad control holds little | a finding (README:102 gives the figure, not what it shows) |
| L41 | the second profile needs only one width to change | stated at README:43 "requires a transistor width to change" |
| L42 | the totals are not a line | stated at README:255-256 "the printed totals are for the reader, not a line" |
| L43 | ideal R and C allowed | stated at README:236-241 |
| L44 | as/ad/ps/pd refused | stated at README:246-247 "A parameter with no bound (as, ad, ps, pd) is refused." |
| L45 | a lower pass is not a 5 Gb/s pass | stated at README:358 "A run with either is never the gate's pass at 5 Gb/s" |
| L46 | `--profile` | stated at README:300 "(`--profile` may name another)" |
| L47 | a parcel module imported by the gate | a finding (finding 2) |
| L48 | sim/ and spec/ files rested on | stated at README:225-227 |
| L49 | ESD | stated at README:280 "the real pad and ESD" |
| L50 | totals count text lines, not instances | a finding (finding 11) |

### (a) The writer's 21 rows

1. README:263-265: "A three-edge effect among the 20 products ... held 0.0097 UI (1.9 ps) wider than the true narrowest, with no residual". This states it. The scan's largest is 0.0100 UI at 5 ps.
2. README:266-268: "Beyond three edges, ... the residual's line FAILs them ... so a stage of that kind cannot pass". This is untrue (finding 1).
3. README:269-271: "At the seven cases other than the search, a worst combination other than the 2 ...: a failing stage passes." This states it, and I confirmed E end to end: 0.9200 against a true 0.8450.
4. README:272-273: "Clock errors other than the ends of each range (... stage D ...), and any clock error beyond the eight edges (jitter on the clocks themselves, edge rates)." This states inside-range errors, clock jitter and edge rates. It does not state "data edges not moved" (finding 9).
5. README:274-275: "The five sentences of A5 above: a tone's peak between phases, frequencies between the listed, settling, the clock path's supply, and combinations that may be impossible." This states all five.
6. README:276: "The random part away from bit 0's held state: the noise analysis is linear, about one operating point." States it.
7. README:277: "The terminations' own noise, which is left out (`noisy=0`)". States it.
8. README:278-279: "Histories longer than the compliance pattern's 40 bits". States it.
9. README:280-281: "Mismatch, any corner but the slow one (one temperature, one supply), layout and extraction, the real pad and ESD (... lumped, partly assumed), any channel, sky130." This states each limit named.
10. README:282: "A stage built to recognise the gate's stimulus and behave differently." States it.
11. README:283-287: "The generator is a process and can do what a process can ...: rewrite the targets file or this gate ..., write files the guard does not hash ..., and leave a process running". This states three things. It does not state that the gate imports a module the parcel wrote (finding 2).
12. README:288: "`env/` is outside the guard; the kit's model files are read-only in the image (WF3)." States it.
13. README:289-291: "When a run already fails, the gate stops: on the run with no clock error at the search case, and again after the search case's width with the clock errors applied." This states both stops.
14. README:292: "The uncorrelated jitter at rates other than the highest (cut for time; `--full` runs it, with no verdict)." States it.
15. README:293: "The idle common mode: the interface has no idle state." States it.
16. README:294: "Return loss in any state but bit 0's held one, and against any figure (none was read)." States it.
17. README:295-296: "The height at one place in the bit; the lone pulse is reported only; polarity in one held state; the AC common mode only inside its band." This states all four.
18. README:297-298: "The measurement's own loss: the time step is 1/50 of a bit ...; on the stub it read 0.0005 UI narrower than 1/100". This states the step limit.
19. README:299: "The screen's ranges allow values no stage would be built with" and README:253: "What the screen still cannot tell: whether values inside the ranges make a stage that could be built". These state the range limit. They do not cover fractional counts or wrong node counts (finding 12).
20. README:300-301: "The profile is GF3's stand-in for parcel A's (`--profile` may name another); the eight-phase source is a stand-in". States both.
21. README:302-303: "A pass against a lower option has the same last line ... (every other line says LOWER; ...)". The last-line part is stated; the parenthesis is untrue (finding 7).

### (b) The before-README's limits found again in tree's README

| Before | First words | Tree | Verdict |
|---|---|---|---|
| 174-176, item 1 | "A combination of clock errors narrower than the split predicts" | 263-268, items 1-2 | replaced by the fit's limits; item 2 is untrue |
| 177, item 2 | "At the seven cases other than the search" | 269-271 | found, with a size |
| 178-179, item 3 | "Clock errors other than the ends of each range" | 272-273 | found, with a size |
| 180-181, item 4 | "The five sentences of A5" | 274-275 | identical |
| 182, item 5 | "The random part away from bit 0's held state" | 276 | identical |
| 183, item 6 | "The terminations' own noise" | 277 | identical |
| 184-185, item 7 | "Histories longer than the compliance pattern's 40 bits" | 278-279 | identical |
| 186-187, item 8 | "Mismatch, any corner but the slow one" | 280-281 | found, widened |
| 188, item 9 | "A stage built to recognise the gate's stimulus" | 282 | identical |
| 189-190, item 10 | "A generator that rewrites the targets file or this gate" | 283-287 | found, widened |
| 191-193, item 11 | "When the run with no clock error at the search case already fails" | 289-291 | found, widened to two stops |
| 194, item 12 | "The uncorrelated jitter at rates other than the highest" | 292 | identical |
| 195, item 13 | "The idle common mode" | 293 | identical |
| 196, item 14 | "Return loss in any state but bit 0's held one" | 294 | identical |
| 197-198, item 15 | "The measurement's own loss" | 297-298 | identical |
| 199, item 16 | "The profile is GF3's stand-in" | 300-301 | found, widened |
| 230-231 | "Either puts `LOWER: ` on every line the gate prints but the last" | 357-358, 302-303 | found; untrue in both places |
| check.py:248 (the A5 rule) | "tone_phases < 8" refused | README:180 same words; check.py:302 takes 7 | the text is kept, the limit removed (finding 4) |

### (c) WF3's findings and limits

| WF3 item | Mended in code, with its test, or stated |
|---|---|
| F1: 11 of 14 breaks let through | M1/M13 grouping: removed. M2/M3 charge: held by `test_held_width_...` (my S3 caught). M8: control width both sides (tests:1250). M9: ideal control both sides by name, but my X9 (tolerance doubled) was missed. M10: frequency count (check.py:1784; test drop_freq). M11 optimism: mended in name, one-sided (finding 6). M5/M6/M7/M12: mended (Lines literals, OTHER_NUMBERS, level kind; probes refused). |
| F2: missing window | mended in `line_faults`; test 214; probe refused |
| F3: shapes in `line_faults` | mended; 131 of 154 probes refused, the 23 taken all in range |
| F4: authority presence only | mended to kinds and ranges; no rows held to written values (finding 5) |
| F5: non-physical values | mended: 1e-30, −1p, 1e30, w=1e9, w=−1u and m=1e6 are refused. Gaps in finding 12. Guard scope stated at 283-288 |
| F6: no control reaches the later FAIL branches | fail_clock_pair added; the rest stated at README:326-343 (but see finding 3) |
| F7: 280.5 mV | mended: README:318 now says 208.5, matching kept fail_third_strength.txt and my rerun |
| F8: stale reasons | mended (authority.json:171) |
| F9: numbers typed in code | moved to `control_hand_model` and `eye.common_node_pf` (check.py:674) |
| F10: outputs left | stated (README:31-36). My audit found build/sim and build/txstage_gate under build/ only, and no `__pycache__` |
| F11: entry names, MACHINES | mended |
| WF3 limits C1..G5 | each found in tree's README, except W4, data edges (finding 9) |

## Per point

**Common points 1-9:**
1. **Not finite.** `Out.finite` is applied before each judged figure. The harness's not-finite breaks were caught (70 of 70). My S5 (a closed eye counted as zero optimism) was missed.
2. **Where values live.** Every value is in authority.json, the targets file, or typed in code and named. The rows are unheld (finding 5).
3. **Lines read whole.** 154 probes, 131 refused by name. Missing windows and keys are refused. The L2–L5 breaks were caught; L1 was missed.
4. **Kept runs.** I reran fail_speaks, fail_third_strength, fail_slow_phase and pass_sst_5gbps: each is equal under `steady()` to its kept file (10/10, 28/28, 27/27, 26/26 lines), exit 1, empty stderr, no new files outside build/. Gate times 0, 48, 45 and 51 s at load about 10.5; the kept runs took 0, 56, 59 and 58 s. pass_sst and fail_clock_pair were checked by reading (see Figures).
5. **Children.** The generator and ngspice are started as `/usr/bin/python3 -I -B ...` and `ngspice -b` (audit). No `__pycache__` was left by the two test runs.
6. **Own tests.** 80 ok in 32.3 s and 80 ok in 34.1 s at load about 10, with the same 80 names. The harness gave "70 of 70 breaks caught", exit 0, in 35 min.
7. **Unexpected errors.** A missing generator, a crashing generator (exit 3), a missing or non-JSON profile, and bad option values all end on a FAIL line or a usage message with a non-zero exit. None printed PASSED. 13 option runs in all.
8. **Text true?** See the findings and the Figures table.
9. **What the parcel can reach.** Finding 2.

**Brief points 1-10:**
1. **Search.** Algebra redone: resolution V is right, the 20 aliased triples are right, and each multiplexer triple sits in a residual column. In all I ran:
   - the 18 pure-function stages, 1456 scan stages and 6 invisible-stage runs;
   - 25 Fake stages end to end (the README's table plus W1–W6).

   The counts are in finding 1. Every stage beyond pairs that was held above its truth and passed is in the 4- and 5-edge class that README:266 says cannot pass; the 13 aliased triples are inside the stated limit.
2. **Lines and authority.** 154 + 254 probes (findings 4, 5).
3. **Screen.** 190 probes, 88 taken, 102 refused (finding 12). The drawn-width line, redone: equal.
4. **FAIL branches.** D1, D2, D3, D4, D5 and X9 were missed; D6 was caught (finding 3). fail_clock_pair's figures were redone (Figures table).
5. **Tests.** 80 and "70 of 70" reproduced. The harness counts an error as a catch. My breaks are in their own section below. The early stops:
   - **Height (E1) and AC common mode (E3):** no test tells the early check from the later one; both breaks were missed.
   - **Swing (E2) and de-emphasis (E4):** tests do; both breaks were caught.
6. **What can print PASSED.** Finding 2. The 13 option runs printed no PASSED; `--only interface` gives "no verdict" with exit 3. Only one other mark is missing (finding 7). The proposed entry's controls carry `--seed 1 --jobs 1`.
7. **Jitter and controls.** D4 and X9 were missed. The control height test has cases on only one side, amp 0.4 and 0.5 at tests:1242-1270. My X8 removed the tested side and was caught; the other side I did not break. X3 was missed.
8. **Kept runs and GF3R2c.** All 13 of GF3R2c's figures were checked. Its 118 is wrong (finding 13); the rest are right.
9. **Limits.** See the tables above.
10. **Text at 5 Gb/s.** pass_sst_5gbps.txt:22 says "the eye is closed". Lines 20-21 give the ideal source at 0.9552 against 1 − pad_loss 0.9553, and the README's 0.0999 is right. 96.7 ps is the plan's Liberty figure, "read once"; 111.6315 ps is gate A's chain. The README marks GF3R2's reading as not measured. **What the kept runs show:** the stub's eye is closed at 5 Gb/s with no clock error. **What they do not show:** any margin, or what a different stage would need.

## Functions probed

| Function | Inputs | Result |
|---|---|---|
| `line_faults` | 154: each LINE_NUMBERS row at both bounds, a hair inside and outside, nan, inf and bool; windows reversed, equal, of one or three values, or not a level; lists out of order, duplicated, extra or missing; a missing window per judged case; extra keys | 23 taken (all in range), 131 refused by name |
| `authority_faults` / `kind_fault` | 254: every row at each bound, a hair inside and outside, wrong kind, bool, missing; plus 18 hand cases | 92 taken, 162 refused. Taken: tone_phases 7, the values in finding 5, and design d0 = p0p1p2d1d2 |
| `design_faults` | the file's design; d0 = p0p1p2d1d2 | both taken |
| `screen` | 190: R and C at each end and past, with suffixes; every kit device's l, w, w/ng, ng, m, mm_ok and b at each end and past; fractional counts; duplicate parameters; node counts; ground names; self-instance | 88 taken, 102 refused (finding 12) |
| `stage_totals` | a transistor with no w; a 2-transistor slice instantiated 3 times; the real stub | nan; 1 counted for 3; the stub's figures equal mine |
| `fit_moves`, `predicted_widths`, `widths_of`, `slots_of`, `aliased_triples`, `design_runs` | 18 stages; 1456 scan stages; 6 invisible stages | finding 1 |
| `run_and_judge` via the tests' Fake | 11 README stages, 6 LIMIT_STAGES, 8 W stages | the README table is right; W1/W1c held 0.031 UI above the truth and pass |
| `parse` / `main` | 13 option sets | refused or FAIL; none printed PASSED |

## Tests read

| Test | Cases | The code's rule | What is missing |
|---|---|---|---|
| Lines 114/165 | each LINE_NUMBERS row at lo, hi, beyond both, nan, inf, bool, and a hair inside both | open on both ends, literals at 165 | none |
| Lines 130 | windows: ends, order, equal, one, three, bool, inf | 2 window rows | only the 5/6.0 cell tried |
| Lines 142 | OTHER_NUMBERS at lo, hi, below lo, nan, True | 0..1 | no value above hi |
| Lines 247 | a reason deleted | a non-empty string | an empty string (L1 missed) |
| Authority 322 | `kind_cases` with lo/hi read from AUTHORITY_KEYS | the table | no written values (A1–A3 missed) |
| Screen 503 | R and C at both ends and past | ideal_elements | none |
| Screen 518 | lv_nmos only | 8 devices × parameters | 7 devices; m and ng at 1000/1001; mm_ok 1; b |
| Model 803/816 | the file's design; 4 faulty designs | orthogonality only | a resolution-V design with a triple on a pair |
| Judge 1132 | charge at 2 × residual within 0.00011 | `held_at_search` | none (S3 caught) |
| Judge 1154 | residual at 0.9 and 1.1 × tolerance | rtol | none |
| Judge 1165 | `tol + 0.001` only | optimism ≤ tol | the stricter side (S7 missed) |
| Judge 1220 | 5 overrides at one case | 7 cases × 5 lines | width, height held as least (D1, D2), other cases |
| Judge 1214 | scale 1.4, 0.55, 1.0 | window, both sides | de-emphasis on every run (D3 missed) |
| Judge 1182/1195 | equal tones, a drop, noise | worst tone | the worst against the least (D4 missed) |
| Judge 1032 | both sides by name | ±0.002 | a tolerance doubled is missed (X9) |
| Judge 1242 | width too little and too much; height amp 0.4 and 0.5 | `abs(dh − ph) ≤ th` | height on the other side |
| Judge 1203 | Out lines LOWER-marked | every line but the last | the summary line |
| Attack 1367 | STAGES, held ≤ truth + 0.002 | held ≤ truth | LIMIT_STAGES; beyond-pairs stages |
| Rule 1466 | 6 option cases | parse | a repeated option (X1 missed) |

## My breaks (39, in a copy on aibox; tests baseline 80 ok in 23.2 s at load about 4)

**Caught by a test's own assertion (18):** S1, S2, S3, S8 (one ERROR among its FAILs), X8, L2, L3, L4, L5, C1, C2, C4, E2, E4, X2, X4, X6, D6.

**"Caught" only by an error (0).**

**Missed (21):**
- S4: the showing at half each move.
- S5: a closed eye at a worst combination counted as zero optimism.
- S6: no refusal of a nominal run with a closed eye. This may be equivalent: the early stop already ends such a run.
- S7: the optimism line stricter.
- X9: the ideal tolerance doubled.
- L1: an empty reason taken.
- A1–A3: authority rows.
- C3: GND in capitals.
- E1: the early height check at half the line.
- E3: the early AC common-mode check never stops.
- X1: an option twice.
- X3: the control width unscaled.
- X5: the profile not hashed.
- X7: jitter at the highest rate in a lower run.
- D1–D5: other-case width and height held as most, de-emphasis on the first run, jitter on the least tone, a pad leaf absent.

**The harness's own 70:** all caught. At least one ("a design that is not resolution V taken") was caught by an ERROR only. Two others show only ERRORs among the names printed; the rest of their names are cut off in the output.

## Figures

| Place | As written | Source | Redone |
|---|---|---|---|
| README:147, 366-367 | line 0.8553; ideal 0.9552 | pass_sst_5gbps.txt:20 | 0.9552; 0.9553 − 0.8553 = 0.1000; 0.9552 − 0.8553 = 0.0999 |
| README:151-161 | stage table | GF3R2's run B (not kept) | my run 2 redo: every figure equal |
| README:163 | 0.0001 to 0.0005 UI | table rows A, B, B′, C1 | 0.0004, 0.0005, 0.0004, 0.0001 |
| README:166-169 | 67; 51; 23; about 16 min at 40–43 s; 124 against 105, 19 = 16 + 3 | arithmetic; pass_sst.txt:66 | 1+64+2; 1+16+32+2; 16+7; 920–989 s = 15.3–16.5 min; 19 |
| README:171 | 14; 112 | 7×2; 7×16 | equal |
| README:205-206 | within 0.0003; 0.9853 against 0.9856; compliance within 0.0001 | pass_sst.txt:8-23 | largest 0.0003; all ±0.0000 |
| README:249 | 418 transistors, seven resistors, no capacitor | pass_sst.txt:5-6; my count | 209 + 209; 7 R from 56 to 600 Ω; 0 C |
| README:264 | 0.0097 UI (1.9 ps) | T3c | 0.8744 − 0.8647 = 0.0097; × 200 = 1.94 ps |
| README:270-271 | 0.9200; 0.8450; 0.8826 | E; targets | equal (run 2) |
| README:272 | 0.8895; 0.7897 | D | equal (run 2) |
| README:278-279 | 40 bits; 135; 0.0001 | authority; 2^7 + 7 | 40; 135; ±0.0000 |
| README:297-298 | 1/50; 0.0005 UI | max_step 0.02; GF3R's probe | 0.02; 0.0005 not checked |
| README:316, 380-383 | 124; 5293 s (88 min); 4991 s (83 min); 43 and 40 s a run; 105 and 4318 s | pass_sst.txt:66; MACHINES | 88.2 and 83.2 min; 42.7 and 40.3 s |
| README:317-319 | 17 runs; 208.5 mV; 402.6 mV | fail_third_strength.txt and my rerun | equal |
| README:321, 385 | 0.7; 83 (16 ideal, 67 stage); 3459 s (58 min) | fail_clock_pair.txt:39 | 16+1+64+2 = 83; 57.65 min |
| README:324 | 0.8552 against 0.8776; least 0.8559; charge 0.0006 | fail_clock_pair.txt:27-32 | 0.130 ps/400 × 2 = 0.00065; 0.85525 |
| README:325 | 0.8575 at p-+-+ d-+-+ | fail_clock_pair.txt:29 | **0.8557: wrong** |
| README:368-369 | 96.7 ps; 111.6 ps; 200 ps; 2.1 and 1.8 | profile | 200/96.7 = 2.07; 200/111.63 = 1.79 |
| README:384 | 17 runs; 56 to 59 s; 0 s | kept fail_* | 56, 59, 58, 0 |
| README:387-388 | 118 stage runs + 16 ideal; 90–95 min | check.py:1462-1497 | **116**; 132 runs × 40–43 s = 88–95 min |
| README:392-394 | 32; 33 | 4 × 8; + clean run | the clean run is the search nominal |
| pass_sst | 0.151 ps; charge 0.0008; held 0.8948; 0.0762 against 0.08; control 0.9450/0.9117 | pass_sst.txt | 0.8955 − 0.00076 = 0.8947 (printed from unrounded figures); (30.34 + 0.12)/400 = 0.0762; 0.0333 within 0.0165–0.0384 |
| GF3R2 §C | 682.13 / 2134.99 µm | fail_clock_pair.txt:5 | not the passing stub's (682.43 / 2135.89) |
| GF3R2c table | 13 figures | as above | all equal, except 118 |

**Not checked:** README:3 (dates), README:254 ("50 squares"), and the 0.0005 UI in `max_step_note`.

## What I did not check

**Run:**
- the tests twice and the harness whole;
- 4 short controls with a real simulator;
- one audited real run (fail_third_strength at 2.5 Gb/s, 17 simulator runs, 26 s at load about 3.7);
- 13 option runs and the planted module at `--jobs 2`;
- the scan, the stage redo and 39 breaks.

**Only read:** pass_sst and fail_clock_pair (each over an hour; not mine to rerun), MACHINES.txt, and the README's 5 Gb/s estimate.

**Not run:**
- the `gzip` plant at `--jobs 1`, which rests on the import audit;
- a break of the control height's other side;
- any stage at the bottom capacitance or at 2.5 Gb/s beyond E;
- `--full`;
- `--jobs` above 2 with a real simulator.

**One pre-made break may be equivalent:** S6 may be a mutant the early stop makes equivalent.

My working files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF3b\work\`. Run outputs are in `a\build\wf3b1\` and `b\build\wf3b2\`.
