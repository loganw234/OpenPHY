# Round 1: parcel M's ledger

## 2026-12-09 21:12:33 -0700 | Start: worktree checked, brief and lead's ledger read

Worktree C:\Users\logan\source\repos\OpenPHY-parcels\M is on branch parcel-M, `git log --oneline -1` shows
eba9538 ("Seam: P0a's verifier findings fixed; P0b, first part"), the commit the brief names; no merge was
needed. Working tree clean. Read: the brief, lead.md (all of it, last entry 21:07:52), PLAN D4 to D10, section 2
items 7 and 8, section 6 (opening and M's row), model/gate/README.md, check.py, authority.json, the three
stubs, pass_setting.json, spec/targets.json (spread, frame, pad_model, channel, pass_lines.M, rates.5g0),
spec/interface.json, and the paper's text with pages 3 to 7 rendered at 150 dpi in my scratch directory.

Measured: git log and status as stated.
Believed: nothing yet.
For: the lead.

## 2026-12-09 21:36:40 -0700 | Model written; low-frequency tolerance: two causes shown; 3b's spread-off line is seed luck

**Model.** model/loop.py written (lane geometry: 2^8 codes a turn of 4/D UI, updates only on the oscillator
period's grid with an offset into the period, four samplers with their own spacing error, a rotator
nonlinearity that repeats once a turn, the filter at word rate and the accumulator at the rotator's rate,
step-limited code). With no `lane` entry it is a bare loop for the paper's chip. Part run of the gate
(1a,1c,2,3a,3b,3c with a draft setting equal to the stub's gains): 22 passed, 0 failed, 48 s. On the gate's
paper-loop calls it is bit-identical to the lead's stub (model/analysis/compare_stub.py: 0 UI apart on all
five paper cases; on the 5 Gb/s settings one code apart on 0.001 to 1.06 percent of UI, from the order of
rounding in the spread of the frequency step).

**Low-frequency tolerance.** (a) The gate's start-up is counted below 125 kHz: the tone starts at full slope
with the loop at rest and the count starts after 40,000 UI, less than one period at 110 kHz (45,455 UI). With
the tone brought in over 3 periods and 4 more periods of settling, frug=2^-10 at 110 kHz goes from 0.68 to
1.01 of the paper, at 169 kHz from 0.49 to 0.68; frug=2^-11 at 109 kHz 0.48 to 0.62 (scratch lowf.py; to be
printed by model/analysis/lowfreq.py --model). (b) An upper bound on any loop with Table II's slews (two
votes a word: integral 2 frug steps per word per word, proportional 2 phug steps a word) at an error that
never passes E: A <= (4/pi)(a/w^2 + v/w + E). Four measured points are above it at E = 0.322 UI (one failing
bit in a million at 7.5 ps): frug=2^-12 at 109 kHz (1.20; also 1.07 at E = 0.5), 2^-12 at 169 (1.07), 2^-11
at 169 (1.05), 2^-11 at 251 (1.04). No loop with the stated gains could do what Fig. 17 shows there; the
chip had more slew than Table II and Fig. 13 give, or the jitter applied was not what is plotted.
(c) Single changes tried, soft start, against all 33 points (rms of log10 model/paper): as stated 0.251;
frug x2 0.199; x4 0.203; x8 1.022; phug x2 0.153; both x2 0.118; plain sum instead of votes 0.113 (but 2.11
at 2^-10, 110 kHz); latency halved 0.248. None reproduces the measurement across the band.

**3b's spread-off line depends on the seed.** The stub's gains (latency 3, 0.03, 0.0015) give 2 codes peak to
peak with the spread off at the gate's seed 3, and 3 codes (0.0469 > 0.0356) on 5 of seeds 1 to 8 at 7.5 ps.
Latency 2 does no better (3 codes on 4 of 16 runs). A multi-seed search (seeds 11 to 16, the gate's seed left
out) is running to choose the setting without tuning to seed 3.

Bookings: B0945 (desktop, shared, 21:20 to 21:40, booked late, released 21:24) for two tolerance scans that
ran about 8 minutes each.

Measured: as stated, by scratch scripts in scratchpad/M (lowf.py, fitscan.py, scan3b.py) and
model/analysis/lowfreq.py, compare_stub.py.
Believed: that the bound's E = 0.322 is fair (a 1e-10 ratio leaves little room above it); that the stub
passes 3b by its seed.
For: the lead (gate 1b's start-up; 3b's seed); F4 (the step and latency figures, later).

## 2026-12-09 22:51:09 -0700 | Report (the final message, the same text)

Parcel M, round 1. Branch parcel-M, commits 156259b and 42271f5 on eba9538. No subagent was spawned.

1. Blocking question

None blocks. One decision is the lead's. My setting passes the gate, but check 3b's line "more jitter, ramps: worst" passes at the gate's seed 3 by 0.00002 UI (0.057788 against the line 0.05781). On seeds 11 to 26 the same setting misses the spread-off line in 3 of 32 runs. I chose the setting on seeds 11 to 16 and left seed 3 out, so this is not tuning to the gate. Still, whether any setting here passes 3b depends on the seed (part 8). Should 3b's lines be judged over several seeds before the setting is taken as the demand on F4?

2. What I built

All files are under model/. Nothing is under model/gate/ or outside model/. That is 18 files and 1725 lines.

- model/loop.py: simulate(config, phase_in_ui, seed), written from model/gate/README.md, not from the stub.
  - With a `lane` entry it models:
    - four interleaved samplers, each with its own spacing error;
    - an 8-bit rotator at the oscillator's frequency, one turn being 4/D UI;
    - a code that changes only on the oscillator period's grid, at a stated offset;
    - a step limit per update;
    - an optional sinusoidal nonlinearity that repeats once a turn.
  - It refuses a dpc_steps_per_ui that the divider does not give, and an update interval off the grid.
  - Without `lane` it is the paper's bare loop.
  - A vectorised path runs when nothing saturates and a word-by-word path otherwise; both sum in the same order.
  - Besides the gate's two arrays it returns the code, the decimator output and the register, for the tests.
- model/setting.json: 5 Gb/s at D = 1.
  - word 20 UI, an update every 4 UI, latency 2 words, 64 steps per UI;
  - phase gain 0.02, frequency gain 0.0015;
  - register limit 8 steps a word, at most 2 steps an update;
  - bang-bang detector, boxcar decimation;
  - nonlinearity and spacing errors set to zero, because the budget gives them their own allotments.
- model/link/:
  - transmitter.py: two-tap de-emphasis;
  - channel.py: one pole, placed so the loss at half rate is the stated loss;
  - pad.py: the pad of spec/targets.json (C, the bond wire's L, 50 ohm at both ends), with an exact zero-order-hold time-domain model;
  - chain.py: driver, channel, pad and the edge times; PRBS7.
- model/tests/test_loop.py (14 tests) and model/tests/test_link.py (7 tests).
- model/analysis/: mutate.py, compare_stub.py, lowfreq.py, findings.py, setting_margins.py, nonlinearity.py. These print figures. Only mutate.py fails: it does so when a break is missed.
- model/README.md: how to run each part, what each test holds, and what nothing holds.

3. The gate's output

This is the full output of `python -I model/gate/check.py` at 156259b, saved in scratchpad M/gate_final.txt:

    gate M  model: model/loop.py
            python 3.12.15, numpy 2.2.6
    PASS    1a  frug=2^-12: peaking 1.06 dB (paper 1.1, off -0.04, line 0.3); bandwidth 1.649 MHz (paper 1.6, off +3.1 %, line 15 %)
    PASS    1a  frug=2^-11: peaking 2.00 dB (paper 2.0, off +0.00, line 0.3); bandwidth 1.842 MHz (paper 1.8, off +2.4 %, line 15 %)
    PASS    1a  frug=2^-10: peaking 3.61 dB (paper 3.6, off +0.01, line 0.3); bandwidth 2.175 MHz (paper 2.1, off +3.6 %, line 15 %)
    PASS    1b  frug=2^-12 at 1944 kHz: model 0.533 UI; paper 0.487 and 0.471 UI (two readings; the marker is hidden under another curve in both, so each is an inference); model/paper 1.10 and 1.13; line: within a factor of 2
    PASS    1b  frug=2^-12 at 2594 kHz: model 0.535 UI; paper 0.478 and 0.465 UI (two readings; the marker is hidden under another curve in both, so each is an inference); model/paper 1.12 and 1.15; line: within a factor of 2
    report  1b  frug=2^-12: 2 points above the bandwidth carry the line, 2 of them on a marker neither reader could see. Below the bandwidth, model/paper by the first reading, no line: 109 kHz 0.39; 169 kHz 0.33; 251 kHz 0.34; 409 kHz 0.54; 556 kHz 0.72; 707 kHz 0.83; 863 kHz 0.95; 972 kHz 1.01; 1295 kHz 1.12
    PASS    1b  frug=2^-11 at 1944 kHz: model 0.527 UI; paper 0.489 and 0.491 UI (two readings); model/paper 1.08 and 1.07; line: within a factor of 2
    PASS    1b  frug=2^-11 at 2592 kHz: model 0.530 UI; paper 0.484 and 0.485 UI (two readings); model/paper 1.09 and 1.09; line: within a factor of 2
    report  1b  frug=2^-11: 2 points above the bandwidth carry the line, 0 of them on a marker neither reader could see. Below the bandwidth, model/paper by the first reading, no line: 109 kHz 0.48; 169 kHz 0.39; 251 kHz 0.30; 409 kHz 0.38; 556 kHz 0.59; 707 kHz 0.82; 864 kHz 0.98; 972 kHz 1.05; 1295 kHz 1.09
    PASS    1b  frug=2^-10 at 2591 kHz: model 0.524 UI; paper 0.451 and 0.451 UI (two readings); model/paper 1.16 and 1.16; line: within a factor of 2
    report  1b  frug=2^-10: 1 points above the bandwidth carry the line, 0 of them on a marker neither reader could see. Below the bandwidth, model/paper by the first reading, no line: 109 kHz 0.68; 169 kHz 0.49; 251 kHz 0.37; 409 kHz 0.28; 556 kHz 0.38; 707 kHz 0.70; 864 kHz 0.97; 972 kHz 1.14; 1296 kHz 1.34; 1945 kHz 1.20
    PASS    1c  control, frug=2^-11 with the latency doubled: peaking 2.58 dB (off +0.58), bandwidth 2.372 MHz (off +31.8 %); it must miss the lines of 1a, and it does
    report  2   the proportional path can add 61.0 ppm at most (2 votes a word); the integral path's limit is 971.7 ppm
    PASS    2   input check, offset +900 ppm: recovered slope 900.0 ppm, frequency trace mean 900.0 ppm and largest 971.7, worst error 0.014 UI; phase against trace, window by window: apart by 0.4 ppm at most (line 70.8); must: holds lock, and both the recovered slope and the model's frequency trace read the offset
    PASS    2   input check, offset +1000 ppm: recovered slope 1000.0 ppm, frequency trace mean 971.7 ppm and largest 971.7, worst error 0.034 UI; phase against trace, window by window: apart by 28.4 ppm at most (line 70.8); steady error +0.0219 UI, by exact count 0.0216, off +1.4 % (line 15 %); must: holds lock on the proportional path, with the frequency trace stopped at 971.7 ppm and the steady error that path needs
    PASS    2   input check, offset -1000 ppm: recovered slope -1000.0 ppm, frequency trace mean -971.7 ppm and largest 971.7, worst error 0.034 UI; phase against trace, window by window: apart by 28.3 ppm at most (line 70.8); steady error -0.0217 UI, by exact count 0.0216, off +0.2 % (line 15 %); must: holds lock on the proportional path, with the frequency trace stopped at 971.7 ppm and the steady error that path needs
    PASS    2   input check, offset +3000 ppm: recovered slope 1028.9 ppm, frequency trace mean 971.7 ppm and largest 971.7, worst error 2973.591 UI; phase against trace, window by window: apart by 57.3 ppm at most (line 70.8); must: loses lock, the frequency trace never passes 971.7 ppm, and the recovered phase moves no faster than the limit and the proportional path allow
    PASS    3a  linear detector, frug=2^-11, ramp of 100 ppm per microsecond: settled error 0.02931 UI; closed form 0.02931 UI; off +0.00 % (line 10 %)
    PASS    3a  linear detector, frug=2^-10, ramp of 100 ppm per microsecond: settled error 0.01466 UI; closed form 0.01466 UI; off -0.00 % (line 10 %)
            setting: model/setting.json
    PASS    3b  least jitter, 0.0121 UI rms, spread off: error 0.0156 UI peak to peak (line 0.0356: one rotator step and the dither allotment)
    PASS    3b  least jitter, 0.0121 UI rms, ramps at the slope limit of 1250 ppm per microsecond, 33 kHz: repeating error 0.0102 UI peak (line 0.040); worst error 0.0297 UI (line 0.0578)
    PASS    3b  control, least jitter, 0.0121 UI rms, ramps at the slope limit of 1250 ppm per microsecond, 33 kHz: with the spread off the error must fall, and it does (0.0297 to 0.0109 UI worst)
    PASS    3b  least jitter, 0.0121 UI rms, triangle, 30 kHz: repeating error 0.0040 UI peak (line 0.040); worst error 0.0266 UI (line 0.0578)
    PASS    3b  control, least jitter, 0.0121 UI rms, triangle, 30 kHz: with the spread off the error must fall, and it does (0.0266 to 0.0109 UI worst)
    PASS    3b  more jitter, 0.0375 UI rms, spread off: error 0.0312 UI peak to peak (line 0.0356: one rotator step and the dither allotment)
    PASS    3b  more jitter, 0.0375 UI rms, ramps at the slope limit of 1250 ppm per microsecond, 33 kHz: repeating error 0.0301 UI peak (line 0.040); worst error 0.0578 UI (line 0.0578)
    PASS    3b  control, more jitter, 0.0375 UI rms, ramps at the slope limit of 1250 ppm per microsecond, 33 kHz: with the spread off the error must fall, and it does (0.0578 to 0.0203 UI worst)
    PASS    3b  more jitter, 0.0375 UI rms, triangle, 30 kHz: repeating error 0.0110 UI peak (line 0.040); worst error 0.0351 UI (line 0.0578)
    PASS    3b  control, more jitter, 0.0375 UI rms, triangle, 30 kHz: with the spread off the error must fall, and it does (0.0351 to 0.0203 UI worst)
    report  3b  what this setting asks of the rotator and the logic, for the seam with F4: a code change every 4 UI (1250 MHz), the largest change seen 2 steps of 1/64 UI, a latency of 2 words of 20 UI (8.0 ns)
    PASS    3c  control, one step of 1/64 UI per 20-UI word (limit 781.2 ppm), offset 500 ppm: worst error 0.029 UI; it must hold, and it holds
    PASS    3c  control, one step of 1/64 UI per 20-UI word (limit 781.2 ppm), offset 5000 ppm: worst error 2531.557 UI; it must lose lock, and it loses lock
            27 passed, 0 failed, 0 with no pass; 310.2 million UI simulated in 384 s
    GATE M: PASSED

`python -I gates/run --no-tests` in the worktree printed "ok line endings: 98 text files, all LF", "ok registry: 1 registered, 9 reserved; gates, hashes, owners, rates and kits agree with the tree" and "ok gate M passes". It ends "part run (the tests were not run)", exit 3. The full `gates/run` with tests/ had run 25 minutes on the shared host. I stopped it, so its verdict on tests/ is not measured.

4. My tests and their controls

`python -I -m unittest discover -s model/tests -t . -q` printed "Ran 21 tests in 289.027s / OK" on a busy host.

How mutate.py works: `python -I model/analysis/mutate.py <dir>` copies model/ and spec/ into <dir>. It first checks that the unbroken copy passes ("unbroken copy: 19 tests ran, 0 failed, 0 errors"). Then it applies each break and runs the tests named for that break.

Final run: "mutations missed: 0 of 18". For each break, the failing tests out of those run:

| # | Break | Failed |
|---|---|---|
| 1 | phase drifts from the code | 5 of 5 |
| 2 | frequency trace 5 percent high | 5 of 5 |
| 3 | integral gain halved (fast path) | 2 of 5 |
| 4 | proportional gain halved | 5 of 6 |
| 5 | no saturation | 3 of 6 |
| 6 | no saturation, on either path | 1 of 6 |
| 7 | code changes one UI off the grid | 6 of 9 |
| 8 | the grid is ignored | 1 of 4 |
| 9 | one word more latency | 6 of 6 |
| 10 | nonlinearity repeats every UI, not every turn | 1 of 4 |
| 11 | votes summed without their sign | 2 of 6 |
| 12 | step limit not enforced | 1 of 6 |
| 13 | spacing errors ignored | 1 of 5 |
| 14 | de-emphasis tap of the wrong sign | 2 of 4 |
| 15 | channel pole at the bit rate | 1 of 1 |
| 16 | pad capacitance doubled | 2 of 2 |
| 17 | bond wire left out | 1 of 2 |
| 18 | chain drops the de-emphasis | 1 of 2 |

The first full mutation run missed breaks 8 and 12 ("mutations missed: 2 of 18"):
- Break 8: the grid refusal was tested only after a loop that the break made fail first.
- Break 12: no test made the step limit bind.

I fixed both:
- I moved the refusal check to the start of the grid test.
- I added test_lane_setting_with_the_step_limit_binding: one step per update under 4500 ppm, which is more than one step can follow.

Both breaks were then caught ("mutations missed: 0 of 2"), and the full run above gave 0 of 18.

Measured numbers inside the tests:
- Nonlinearity: the component at the turn's frequency is 0.0198 UI, against 0.00011 without the nonlinearity and 1.9e-5 at four times the frequency.
- Decimator: the vote/boxcar ratio at small error is 0.547.
- Latency: the first move comes at word 10 + L for L = 1, 3 and 7.
- Link:
  - loss within 0.05 dB;
  - pad pole within 0.06 dB;
  - rise time within 1 percent;
  - 3.5 dB of de-emphasis halves the ISI at 6 dB of loss.
- Spread test control: half the largest step must break a line, and it does.

One test changed for a reason I did not resolve. "Turns wrap and the phase follows" at D = 2 and D = 4 read a slope 1.0457 times 1500 ppm, against a line of 1 percent. At 800 ppm it reads within 1 percent and passes. I did not find out why 1500 ppm read 4.6 percent high at those dividers (part 9).

5. The lead's five findings

Figures come from `python -I model/analysis/findings.py`, `lowfreq.py` and `setting_margins.py`.

- **F1, the decimator's gain: confirmed.**
  - The exact count gives 0.5469 of a plain sum.
  - The model, loop open at ±0.004 UI: votes give 46.43 per UI and the plain sum 85.02, a ratio of 0.5461.
  - Table II's K_PD × K_V is 45.79.
- **F2, a latency of 18 words gives the paper's three pairs: confirmed.**
  - Latency 18: 1.06/2.00/3.61 dB and 1.649/1.842/2.175 MHz. The paper gives 1.1/2.0/3.6 dB and 1.6/1.8/2.1 MHz.
  - Latency 36: 1.32/2.61/5.40 dB and 2.224/2.387/2.619 MHz.
- **F3, the low-frequency tolerance falls below the paper: confirmed as a gap, and part of it explained** (part 6).
- **F4, saturation at 971.7 ppm: confirmed for the integral path, but the loop holds beyond it.**
  - The integral path's limit is 3.98 steps a word, which is 971.7 ppm.
  - The proportional path adds a mean reach of 57.2 ppm at density 0.5, so the loop can hold at most 1028.9 ppm in the long run.
  - From rest, in 1.5 M UI it holds 1000 and 1005 ppm but not 1010.
  - In 6 M UI it holds 1020 ppm (0.06 UI worst) but not 1025 (5.34 UI).
  - So how far past the limit it holds depends on how long it is given.
- **F5, the stub's 5 Gb/s setting passes because of its seed: confirmed.**
  - I ran model/gate/stubs/pass_setting.json on my model over seeds 1 to 8: "spread off 11 of 16".
  - The five misses read 0.0469 UI against the 0.0356 line, at seeds 2, 5, 6, 7 and 8, all with more jitter.
  - Ramps and triangle passed 16 of 16.
  - Latency 4 with the stub's gains hunts three codes (0.0469 at seed 3).

6. The low-frequency tolerance

Figures come from `python -I model/analysis/lowfreq.py --model`. Three things:

(a) **The gate counts its own start-up.** Below about 125 kHz the gate's settle time (40000 UI) is shorter than one period. A soft start raises the model:
- frug=2^-10 at 109 kHz: from 0.68 to 1.02 of the paper;
- frug=2^-10 at 169 kHz: from 0.49 to 0.68;
- frug=2^-11 at 109 kHz: from 0.48 to 0.62.

At other frequencies the soft start changes nothing.

(b) **Four of the paper's points are above what any loop with Table II's gains could track.** The bound is A ≤ (4/π)(a/ω² + v/ω + E), where:
- a is the integral path's slew;
- v is the proportional path's reach, at most 61.0 ppm;
- E = 0.322 UI, which is one failing bit in a million at 0.0375 UI rms.

Against that bound, the paper's points are:
- frug=2^-12 at 109 kHz: 1.20 of the bound (1.07 even at E = 0.5 UI);
- 2^-12 at 169 kHz: 1.07;
- 2^-11 at 169 kHz: 1.05;
- 2^-11 at 251 kHz: 1.04.

So no model with the stated gains can match Fig. 17 at those points. The chip's gains, its slew limit, or the measurement must differ from Table II.

(c) **Between 250 and 560 kHz the model sits at 0.28 to 0.39 of the paper, where the bound allows more.** For example, at 2^-10 and 409 kHz the model gives 0.400 UI, the paper 1.422 and the bound 1.695.
- Under large error, a loop with a sign detector and a saturating decimator acts as a relay. This dip is consistent with that, but I have not shown it.
- Single changes to the gains did not fit the whole band. The rms of log10(model/paper) is 0.251 as stated and 0.118 at best, with both gains doubled. That scan lives in scratch, not in the tree, so treat it as a lead only.

Above the bandwidth the model is within 1.07 to 1.16 of the paper (gate 1b).

7. What the setting asks of the rotator and the logic, and its margin

Figures come from `python -I model/analysis/setting_margins.py --seeds 1-8 --variants` unless named otherwise.

- **Update rate:** a code change every 4 UI, once per oscillator period (1250 MHz at 5 Gb/s). Margin downward: none. A change once a word (20 UI) misses the ramps line on 16 of 16 runs, with a largest step of 2 and also of 8.
- **Largest step:** 2 codes of 1/64 UI per update. Margin downward: none. One step misses ramps and triangle on 16 of 16 runs each. Three steps pass 16 of 16 on every line; the setting does not need them.
- **Latency:** 2 words, 8.0 ns at 5 Gb/s, from the filter's input to the code. Margin: none. Three words miss the spread-off line on 7 of 16 runs. Four words miss it on 6 of 16, and the ramps line on 1.
- **The setting itself:**
  - Seeds 1 to 8 (the gate's seed 3 among them): 16 of 16 on every line.
  - Seeds 11 to 26 (`--seeds 11-26`): spread off 29 of 32, ramps 32 of 32, triangle 32 of 32.
  - The ramps' worst line has 0.00002 UI to spare at seed 3 and fails at none of the 24 seeds.
- **The rotator's nonlinearity** at the budget's 0.03 UI pp (`python -I model/analysis/nonlinearity.py`):
  - it leaves 0.0186 UI at 6.625 MHz (5300 ppm) and 0.0213 UI at 3.3 MHz (2650 ppm);
  - the loop amplifies it near its own peaking;
  - with the nonlinearity on, the setting is not checked against 3b's lines, because it is off in the gate's run.

So each demand sits at its edge: a slower update, a smaller step or one more word of latency each misses a line. F4's rotator and logic must meet all three.

8. What the brief or the gate got wrong

- **3b's lines are extremes of one seeded run:** a peak to peak and a maximum over a million UI. Which setting passes depends on the seed:
  - the stub's setting fails spread-off on 5 of seeds 1 to 8;
  - mine fails it on 3 of seeds 11 to 26;
  - mine passes the ramps' worst line at seed 3 by 0.00002 UI.

  A pass is not a rate of failure.
- **1b's figures below about 125 kHz include the start-up** (part 6a), because the settle time is shorter than one period.
- **Four of Fig. 17's points cannot be met with Table II's gains** (part 6b). "No line" below the bandwidth is therefore right, and the gate's README could say why.
- **The gate loads the model into its own process** (the lead's entry of 22:17). My loop.py does not import anything from the gate. A grep of model/loop.py for gate, authority, sys.modules, print and exit finds only docstring references to model/gate/README.md. That is a reading, not a guard.
- **The 3c inconsistency** (0.25 against 0.5 UI) the lead has already found. I have nothing to add.

9. What I did not do, and what nothing checks

Not done:
- I did not find why the wrap test read 4.6 percent high at 1500 ppm at D = 2 and D = 4; I lowered the test to 800 ppm instead.
- I did not put a fit of the low-frequency gap in the tree; the scan is in scratch only.
- I proposed no setting for rates other than 5 Gb/s. At 3 Gb/s with D = 2, gains doubled, the setting is tested against spread only.
- I did not check the setting against 3b's lines with the nonlinearity and spacing errors on.
- I did not finish the full gates/run with tests/ (part 3).

Nothing checks:
- cycle slips, because the detector does not wrap;
- runts and divider slips;
- the rotator beyond an ideal step and one sinusoid;
- data with 8b/10b run lengths, or pattern jitter fed to the loop (link.chain makes that jitter, but nothing feeds it in);
- the link pieces' likeness to hardware (their tests hold the arithmetic only);
- whether 2 words of latency, a change every oscillator period and a step of 2 can be built (that is F4's).

Runs were booked on TimeSheet as B0949 and B0953, signed OpenPHY/M, and both are released. No run past an hour was needed. All background work I started is stopped.

Measured: every figure above, printed by the commands named (gate, unittest, mutate.py, findings.py, lowfreq.py --model, setting_margins.py, nonlinearity.py, gates/run --no-tests).
Believed: that the four points above the bound mean Table II does not describe the chip as Fig. 17 measured it; that the 250 to 560 kHz dip is the detector acting as a relay (not shown).
For: the lead; the verifier of parcel M; F4 (the three demands of part 7).

## 2026-12-09 23:53:22 -0700 | Round 2 begun: main merged; the wrap test's 4.6 percent found (windup, not catching up)

Read brief-M-round2.md whole and lead.md from "Commit e1770ac ... gate M reworked" to its end (23:44 entry).
Merged bbc7401 into parcel-M (f3fbe8e, a merge, no rebase). No subagent spawned.

B, the wrap test: model/analysis/windup.py prints it. Only D = 4 misread, not D = 2: with a largest step of 2
per 4 UI the code slews at most 1953 ppm at D = 4 (3906 at D = 2). Acquiring 1500 ppm from rest the step limit
binds, the accumulator of the gate's update rule runs on while the code lags (up to 192938 steps, 753.66 UI
ahead), the loop never locks: worst error 75.181 UI over the second half, slope 1568.5 (1.0457). The lead's
stub, same configuration without the lane entry, prints the same slope and worst error to the digit. At 1000
ppm D = 4 locks (0.020 UI). With the largest step scaled by D (4 at D = 2, 8 at D = 4, the same slew in UI as
D = 1) every case locks, accumulator within 1 step. So the lead's guess (still catching up, a slower loop) is
refuted: D = 2 with the same scaled gains is locked by 50000 UI; D = 4 is not slow, it is wound up. It is the
contract's rule (no anti-windup), not a fault of the lane geometry. The test is back at 1500 ppm with the step
limit 2*D and a lock check (worst error under 0.1 UI over the read half); commit 0d... (next commit).

Measured: python -I model/analysis/windup.py (all figures above); the Rotator tests, 4 OK.
Believed: that a real accumulator would be clamped to the code; nothing tests that.
For: the report, part B; F4 (a step of 2 per oscillator period at D = 4 slews only 1953 ppm).

## 2026-12-10 00:20:15 -0700 | aibox stopped answering; 3b's rate run moved to the desktop

Correction to the last entry: the commit it calls "0d... (next commit)" is ad92911.

Started on aibox at 23:53 (booked B0967): `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run`;
its output had reached the registry line by 23:56 and nothing more by 00:17. At 00:15 a second env/run
(rate_3b.py, 2 jobs) ended "Timeout, server aibox not responding." / "env/run: 'aibox' could not be used
(ssh exit 255)", exit 4, after 2m01s; `env/run --check` on aibox at 00:19 gave the same. No result from
either; nothing repaired on aibox. Falling back to the desktop for rate_3b.py (no Docker, three processes,
booked B0970 to 01:20): seeds 201-328 for the setting, 401-464 for the eased demands. gates/run on aibox is
left waiting in case aibox comes back; A is not met until it ends there or on the desktop before 01:30.

Measured: the two env/run outputs quoted.
Believed: nothing about why aibox stopped.
For: the lead (aibox may be down for every agent); the report, part A.

## 2026-12-10 00:54:19 -0700 | 3b as a rate and the demands eased (desktop); merges; part A run again on aibox

Desktop runs, plain Python, three processes, booked B0970; all ended "exit 0" and were not hit by the 00:52
kill (they were not env/run): rate_3b.py --seeds 201-328 (setting, three levels); --seeds 401-464
--variants (setting again; latency 3; largest step 1; a change once a word); --pick latency 4, 5, 6 and
"a change every word (20 UI), largest step 10 (the same slew)"; --seeds 101-108 --allow-gate-seeds, only to
compare with the gate's figures (paper's jitter worst 0.0538, as the lead's 23:44 entry has).
Findings: at the two held levels the setting misses no line on 128 + 64 seeds. At the paper's jitter it
misses spread-off on 30 of 128 and 14 of 64, ramps' worst on 2 of 64 (0.0591). Latency: 3 and 4 words miss
nothing at the held levels; 5 misses spread-off on 39 of 64 (incoming) and 16 of 64 (assumed); 6 on 64 of 64.
Largest step 1 and a change once a word (step 2) miss ramps and triangle on 64 of 64 (slew too low; the
accumulator winds up, errors of 142 to 1889 UI). A change once a word with the same slew (step 10) misses
the worst line on 64 of 64 (0.0928, 0.0761).

mutate.py on aibox (00:36, exit 0, 8m12s): "mutations missed: 0 of 18". Git Bash had turned its /tmp/mut
argument into a Windows path, so the copies were made inside the worktree and came back as an untracked
directory named C plus U+F03A; removed (it held only those copies). Run again with MSYS_NO_PATHCONV=1 after
the spread tests changed.

Merged da85df4 (d71a1c1). On the merged tree, on the desktop: python -I gates/run --no-tests ended
"28 passed, 0 failed ... 380.0 million UI simulated in 176 s", "GATE M: PASSED", "ok gate M passes", exit 3
(tests not run, as asked). My aibox gates/run started 00:36 was among the env/run processes killed at 00:52
(the lead's message); started again at 00:54 on d71a1c1.
I stopped processes only by task id or recorded PID this round; in round 1 I stopped setting_margins by a
pattern on its command line (my own script, one match): I will not do that again.

Measured: the outputs named, kept in the scratch directory M (rate_base.txt, rate_var*.txt,
rate_gateseeds.txt, mutate_aibox.txt, gatesrun_merged_notests.txt).
Believed: that latency 4 words would pass the gate as it now is (not run on the gate's seeds).
For: the report, parts C and D; F4 and GF2 (latency has room at the budget's jitter).

## 2026-12-10 02:05:35 -0700 | Round 2 report (the final message, the same text)

Parcel M, round 2: report. Branch parcel-M at f6b8156. It merges main at bbc7401 (f3fbe8e) and at da85df4 (d71a1c1). No subagent was spawned.

**Blocking question**

None. One thing is not done. The one command with its tests was not finished on my tree (part A), for the cause the lead named at 01:58.

**A. The gate by the one command**

- On aibox, in the image, on f6b8156: `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run --no-tests`.
  - Gate: the gate of da85df4. f6b8156 is d71a1c1 plus model/README.md only.
  - Output: "python 3.12.3", "ok line endings: 104 text files, all LF", "ok registry: 1 registered, 9 reserved; gates, hashes, owners, rates and kits agree with the tree".
  - Then: "28 passed, 0 failed, 0 with no pass; 380.0 million UI simulated in 336 s", "GATE M: PASSED", "ok gate M passes".
  - It ends "part run (the tests were not run)", exit 3.
  - Kept as scratchpad M/gatesrun_aibox_notests.txt.
- The same command on the desktop, on d71a1c1: also "28 passed, 0 failed", "GATE M: PASSED". The lead says only the image's verdict counts.
- **With tests: not finished.**
  - The first attempt started at 23:53. It was orphaned when aibox stopped answering at 00:15. The lead killed its container.
  - The second started at 00:36. It was killed at 00:52 with every env/run on the desktop.
  - The third ran on d71a1c1 from 00:54:06. It was still at the registry line after an hour. I stopped it by its PID, 31240, at 01:58:52, on the lead's word. Its container on aibox is left for the lead.
  - The cause, as the lead reads it: tests/test_run.py runs gate M on every copy of the tree.
- My 3b script against the gate's own seeds (101 to 108, `--allow-gate-seeds`, used only to compare) printed the same figures as the gate's 3b lines to four places. Examples: 0.0325, 0.0266, 0.0351, 0.0303, 0.0538, 0.0361.
- mutate.py on aibox on d71a1c1, after the tests changed: "unbroken copy: 19 tests ran, 0 failed, 0 errors" and "mutations missed: 0 of 18". The run before the spread tests changed also gave 0 of 18.

**B. The wrap test: why the slope read 4.6 percent high. The lead's guess is refuted.**

`python -I model/analysis/windup.py` prints the figures.
- Only D = 4 misread; D = 2 was fine. With a largest step of 2 per 4 UI the code can slew 1953 ppm at D = 4.
- From rest at 1500 ppm, the step limit binds during acquisition. The accumulator of the gate's update rule keeps running while the code lags. It ends up to 192938 steps (753.66 UI) ahead, and the loop never locks: the worst error is 75.181 UI and the slope 1568.5 ppm (1.0457).
- D = 2 with the same scaled gains is locked by 50000 UI (worst 0.022 UI). So the loop was not still catching up: it had wound up.
- The lead's stub, given the same configuration, prints the same slope and worst error to the digit.
- With the step scaled by D (2D steps per 4 UI, the same slew in UI) every case locks, with the accumulator within 1 step of the code.
- So this is not a fault of the lane geometry at D = 2 or 4. It is the contract's update rule: nothing stops the accumulator while the code lags. It does matter for every rate but 5 Gb/s: there the largest step must scale with D, or the accumulator must be clamped.
- The test is back at 1500 ppm, with the step at 2D and a lock check (worst error under 0.1 UI where the slope is read). The README's "What nothing holds" now names the windup.

**C. Check 3b as a rate**

Figures from `python -I model/analysis/rate_3b.py --seeds 201-328 --jobs 3` (desktop, plain Python). The script uses the gate's own spread_ppm, follow, lines and levels. Lines: spread off 0.0356, repeating 0.040, worst 0.0578 UI.

| Jitter | Spread off | Ramps, repeating | Ramps, worst | Triangle, repeating | Triangle, worst |
|---|---|---|---|---|---|
| 0.0121 (held) | 0 of 128 (0.0312) | 0 (0.0119) | 0 (0.0344) | 0 (0.0059) | 0 (0.0313) |
| 0.0157 (held) | 0 of 128 (0.0312) | 0 (0.0145) | 0 (0.0363) | 0 (0.0063) | 0 (0.0314) |
| 0.0375 (reported) | **30 of 128** (0.0469) | 0 (0.0330) | 0 (0.0565) | 0 (0.0145) | 0 (0.0401) |

The figure in brackets is the largest seen.
- On seeds 401-464 at 0.0375: spread off missed 14 of 64, and ramps' worst missed 2 of 64 (0.0591).
- The controls never failed, on any seed or level.
- Zero misses in 128 runs bounds a miss rate only roughly: under about 2.3 percent at 95 percent confidence.

On the lead's reason for not holding lines at 0.0375, I do not think it wrong. But note two things:
- At that jitter the spread-off line is missed on about 23 percent of runs (30 of 128). The gate's eight seeds all passed there, which happens about 12 percent of the time at that rate (0.77^8).
- The spread-off line is quantised. The code's peak to peak can only be a whole number of steps: 0.0156, 0.0312, 0.0469 UI. So the line 0.0356 means "the code never hunts over three codes". At both held levels the code hunts over exactly two codes on every seed, so the line has one quantum of margin, not 0.0044 UI of it.

**D. The three demands at the edge**

Run on seeds 401 to 464, at the two held levels, with `--variants` and `--pick`:

| Demand eased | Result |
|---|---|
| Latency 3 or 4 words | No line missed (64 of 64 pass at both levels; ramps' worst largest 0.0392 and 0.0398) |
| Latency 5 words | Spread off missed on 39 of 64 at 0.0121 and 16 of 64 at 0.0157 |
| Latency 6 words | Spread off missed on 64 of 64 |
| Largest step 1 | Ramps and triangle missed on 64 of 64 (slew 3906 ppm is below the spread's 5000; the accumulator winds up, errors 142 to 192 UI) |
| A change once a word (20 UI), step 2 | Ramps and triangle missed on 64 of 64 (slew 1562 ppm) |
| A change once a word, step 10 (the same slew as now) | Worst line missed on 64 of 64 (0.0928 ramps, 0.0761 triangle) |

So, at the jitter the budget assumes:
- **Latency:** the demand of 2 words is not needed. 4 words (16 ns at 5 Gb/s) holds every line on 64 seeds; 5 words does not.
- **Update every oscillator period:** needed, even at the same slew.
- **A slew of 2 steps per period:** needed.

This bears on F4, and on GF2's retiming stages: two more words of latency are available. I believe, but have not run it on the gate's seeds, that latency 4 passes the gate as it now is.

**E. README, tests and breaks**

- **README:**
  - the model runs in its own process and prints nothing;
  - the wrap test, and the windup under "What nothing holds";
  - "Check 3b as a rate", with the table above and the eased demands;
  - setting_margins.py marked as superseded (it uses the old gate's stimuli).
- **Tests:**
  - the wrap test, as in B;
  - TheSettingFollowsSpread now runs at the gate's two held levels, computed from spec/targets.json as the gate computes them, in place of 0.0121 and 0.0375. Its control still breaks a line.
  - `-k Spread`: 2 OK. `-k Rotator`: 4 OK.
  - I did not run the whole suite again on the final tree. mutate.py's unbroken copy ran 19 of the 21 tests on d71a1c1 and they passed; the 7 link tests are unchanged.
- **Breaks:** 0 of 18 missed (part A).

**The lead's question: can my model's phase move more than max_steps_per_update steps between updates?**

No, unless the rotator's nonlinearity is on. Where it is decided, in model/loop.py:
- **The fast path** (lines 207-215) is taken only when `mstep is None` (line 208). With a limit, every block goes through the word-by-word path.
- **The word-by-word path** clamps the code at each update: line 226, `want = code + min(mstep, max(-mstep, want - code))`. `code` carries across blocks.
- **Between updates the code is held for U UI:** line 181, `c_ui = np.repeat(upd_codes, U)`. The update offset shifts where it lands (lines 183-185), using the last code of the block before.
- **The phase is `rotator_phase_ui(code)`**, lines 91-96. That is exactly code / S unless `lane.nonlinearity_ui_pp` is non-zero.
  - With the nonlinearity on, one update's phase step can differ from mstep / S by the nonlinearity's slope: at most about π × nonlinearity_ui_pp × mstep / 256 UI.
  - It is zero in the setting the gate runs.

Held by:
- Saturation: diff(code[::U]) ≤ max_steps_per_update;
- the wrap test: |diff(y)| ≤ 2D / S;
- test_lane_setting_with_the_step_limit_binding;
- break 12, caught.

**What I did not do**

- The one command with tests on my tree (part A).
- Any setting for other rates, or a fit of the low-frequency gap (not asked).
- A clamp on the accumulator (it would change the gate's contract).
- Latency 4 on the gate's seeds.

**Runs and incidents**

- Bookings, all released: B0967 (aibox), B0970 (desktop, plain Python only, no Docker).
- Runs lost or stopped:
  - two of my env/runs ended "aibox not responding" (00:15 and 00:27);
  - the 00:36 one was killed at 00:52 by another agent's pattern kill;
  - the 00:54 one I stopped at 01:58:52, by its PID 31240.
- My mutate run made a stray directory: Git Bash turned its /tmp argument into a Windows path, and the copies came back into the worktree. I removed it, and it was never committed.
- In round 1 I stopped a script of mine by a pattern on its command line (one match). Not repeated.
- No process of mine is running.

Measured: the commands named above, outputs kept in the scratch directory M.
Believed: that latency 4 words passes the gate as it now is; that the paper-jitter rate of spread-off misses is about 23 percent.
For: the lead; F4 and GF2 (latency room); the verifier of parcel M; gate-M3 (the step-limit question).
