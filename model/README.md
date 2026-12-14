# model/: parcel M's loop and link model

Parcel M's files: everything under `model/` except `model/gate/`, which is the lead's. Run from the root of
the repository, with Python 3 and numpy:

```
python -I model/gate/check.py                              # the lead's gate (runs this model in a process of its own)
python -I -m unittest discover -s model/tests -t . -q      # parcel M's tests (about 5 minutes)
python -I model/analysis/mutate.py                         # breaks the model on purpose; every break must be caught
python -I model/analysis/compare_stub.py                   # this model against the lead's stub, call for call
python -I model/analysis/lowfreq.py [--model]              # the low-frequency tolerance: bounds, linear model, model
python -I model/analysis/rate_3b.py --variants             # check 3b as a rate over 64 or more seeds, and each demand eased
python -I model/analysis/windup.py                         # why a step limit that binds can stop the loop locking
python -I model/analysis/setting_margins.py --variants     # first round's count, with the old gate's stimuli (superseded)
python -I model/analysis/findings.py                       # the lead's findings 1, 2 and 4, re-measured
python -I model/analysis/nonlinearity.py                   # what the rotator's nonlinearity leaves in the error
```

The analysis scripts print figures; they pass or fail nothing (mutate.py aside, which fails if a break is
missed). A figure quoted in parcel M's report is printed by one of them, by the gate or by a test.

## What the model is

`model/loop.py` is a time-step model of the lane's receive clock recovery, stepped one bit time (UI) at a
time, with the call the gate needs: `simulate(config, phase_in_ui, seed)` (model/gate/README.md). It is built
as the lane is (PLAN D4, D6, D9):

- **Samplers.** Four interleaved edge samplers; bit time k belongs to sampler k mod 4, which may carry its
  own static phase error (`lane.spacing_ui`). The bang-bang detector gives the sign of the error with the
  edge's Gaussian jitter on it, at a transition; the linear detector (for diagnosis) gives a gain times the
  error at every UI.
- **Deserialiser and decimator.** A word of `word_ui` bits, a whole number of sampler cycles; a plain sum,
  votes over groups, or a gain.
- **Filter (slow half of D9).** Once a word: a saturating frequency register and a proportional step. Its
  result is in use `latency_words` words after the word whose errors made it.
- **Accumulator (fast half of D9).** At the rotator's clock: the proportional step at the first update of
  a word and the frequency step spread evenly over the word's updates; its integer part is the code, which
  moves at most `max_steps_per_update` at one update.
- **Rotator at the oscillator's frequency.** One turn of the 8-bit code is one oscillator period, 4/D UI at
  divider D, so a step is 4/(256 D) UI (1/64 UI at 5 Gb/s). The code changes only on the oscillator period's
  grid (`update_ui` a whole number of periods) and the samplers see a change from `lane.update_offset_ui`
  bit times into the period. A nonlinearity that repeats once a turn (or `nonlinearity_cycles_per_turn`
  times) can be given (`lane.nonlinearity_ui_pp`). The dividers count turns: the code wraps, the phase does
  not. The model refuses a `dpc_steps_per_ui` that the divider does not give, and an update interval off the
  grid.
- Without a `lane` entry the same loop runs with a bare phase converter (the paper's chip): one sampler, no
  grid, no nonlinearity. That is how the gate's checks 1, 2, 3a and 3c call it.

Besides the two arrays the gate reads, the result carries `code`, `decimator` and `freq_steps` for the tests.

`model/link/` holds the pieces around the loop, each small, each with its own tests (the gate has no line for
any of them):

- `transmitter.py`: a two-tap driver; de-emphasis in dB is 20 log10 of the transition level over the
  repeated level; swing is the transition bits' peak to peak.
- `channel.py`: a single pole whose loss at half the bit rate is the stated figure (spec/targets.json gives
  0 to 6 dB, assumed). It is a stand-in, not a backplane.
- `pad.py`: the pad of spec/targets.json: 50 ohm source, 1 nH bond wire, the pad's and protection's
  capacitance (0.484 to 1.016 pF), 50 ohm termination; discretised exactly from its state equations.
- `chain.py`: the three in a row, and the zero-crossing times they give the receiver (data-dependent jitter).

`model/setting.json` is the setting check 3b runs. Its `lane` entry is this model's own (the gate ignores it,
and with it the model refuses anything a rotator at the oscillator's frequency could not do).

The gate runs this model in a process of its own and shows anything it prints as `model said:`. The model
imports math and numpy only, reads no file, writes none, starts no process and prints nothing.

## What each test holds (model/tests/)

Run them with `python -I -m unittest discover -s model/tests -t . -q` (14 + 7 tests, about five minutes on a
busy host). `python -I model/analysis/mutate.py` applies each break listed there to a copy and shows which
test catches it; a break counts as caught only by a failing assertion, and only if the unbroken copy passes.

`test_loop.py`
- **ThePhaseIsWhatTheLoopCommanded** (5). With no random jitter and a transition at every bit the detector is
  deterministic, so the test re-derives everything: the decimator's outputs from the phase the model returned
  and the input; the codes and the frequency trace from those outputs, by its own word-by-word reading of the
  update rule in model/gate/README.md; and then requires the returned phase to be exactly code / steps per UI
  and the trace exactly the register. The recovered phase is therefore the integral of what the loop
  commanded, and what it commanded follows from what its samplers saw. Cases: the 5 Gb/s setting under a
  spread with an offset; the same with a largest step of 1 under 4500 ppm, where the code lags the
  accumulator at every update; the paper's loop with votes, past its saturation; a
  divider of 2 with a change every 2 UI, an offset of 1 UI into the period and four different sampler
  spacing errors; the linear detector.
- **TheRotatorWorksAtTheOscillatorsFrequency** (4). A `dpc_steps_per_ui` the divider does not give is
  refused (D = 1, 2, 4). The code changes only on the oscillator period's grid, at its offset (five cases at
  D = 1, 2, 4), and an update interval off the grid is refused. At D = 2 and D = 4 the code wraps more than a
  hundred turns, each turn moves the phase 4/D UI, the phase never jumps by more than the step limit, and the
  recovered slope reads the 1500 ppm offset within 1 percent while the loop is locked (worst error under
  0.1 UI). The largest step is scaled with D (2 D steps per 4 UI, the same slew in UI as at D = 1). With 2
  steps at D = 4 the slew is 1953 ppm and acquiring 1500 ppm winds the accumulator up and the loop never
  locks (`model/analysis/windup.py`; see "What nothing holds"). A nonlinearity that repeats once a turn shows in the error at
  5300e-6 / 4 cycles per UI (6.625 MHz at 5 Gb/s) at least half its amplitude and 20 times the ideal
  rotator's, and not at four times that frequency (what a 1-UI turn would give).
- **Latency** (1). After a phase step the code first moves exactly `latency_words` words after the step's
  word, at the word's first update (latency 1, 3 and 7).
- **TheDecimatorsGain** (1). Loop open, a static error: the model's two votes of four and its plain sum of
  eight each within 2 percent of an exact count written in the test; the ratio is 0.547 (finding 1).
- **Saturation** (1). The setting's frequency register never passes its limit; at 0.9 of the limit the loop
  holds with its slope within 1 percent; at 1.6 times it loses lock and its slope lies between the limit
  and the limit plus the proportional path's reach; no update moves the code more than its largest step.
- **TheSettingFollowsSpread** (2). The setting against stimuli the gate does not use, held to the gate's
  lines: the 5 Gb/s spread with a +600 and a -600 ppm offset on top (separate references), seeds 21 to 23,
  both jitters; and SATA's 5000 ppm triangle at 30 and 33 kHz at 3 Gb/s with a divider of 2. In each, a
  rotator allowed half the largest step must break a line (the test's own control).

`test_link.py` (the link pieces have no line in the gate; these are their only check)
- **Transmitter** (2). Transition bits at half the swing, repeated bits lower by exactly the de-emphasis
  asked (0, 3.0, 3.5, 4.0, 6.0, 9.5 dB, the targets file's figures among them), polarity kept.
- **Channel** (1). Loss at half the bit rate measured from a sine in the time domain equals the stated loss
  (0, 3, 6 dB) within 0.05 dB after the hold's own sinc; no loss at DC.
- **Pad** (2). With the bond wire removed, the -3 dB point is the targets file's `pole_with_25_ohm_ghz` at
  both ends of the capacitance range (within 0.06 dB); DC gain one half; the time-domain model against the
  circuit's formula at 3 GHz within 1 percent; the 10 to 90 percent rise of the RC alone is 2.197 time
  constants within 1 percent.
- **Chain** (2). Through 6 dB of loss the edges spread with the data (more than 0.05 UI); 3.5 dB of
  de-emphasis halves that at least; with no loss and no pad there is no spread. PRBS7's period and balance.

## Check 3b as a rate (`model/analysis/rate_3b.py`)

The gate holds 3b's lines on eight seeds (101 to 108). Over other seeds, with the gate's own stimuli,
measurement and lines (spread off 0.0356 UI pp; repeating 0.040 UI; worst 0.0578 UI), the setting misses:

| jitter (UI rms) | seeds | spread off | ramps, repeating | ramps, worst | triangle, repeating | triangle, worst |
|---|---|---|---|---|---|---|
| 0.0121 (held) | 201-328 | 0 of 128 (0.0312) | 0 (0.0119) | 0 (0.0344) | 0 (0.0059) | 0 (0.0313) |
| 0.0157 (held) | 201-328 | 0 of 128 (0.0312) | 0 (0.0145) | 0 (0.0363) | 0 (0.0063) | 0 (0.0314) |
| 0.0375 (reported) | 201-328 | 30 of 128 (0.0469) | 0 (0.0330) | 0 (0.0565) | 0 (0.0145) | 0 (0.0401) |
| 0.0375 (reported) | 401-464 | 14 of 64 (0.0469) | 0 (0.0323) | 2 of 64 (0.0591) | 0 (0.0127) | 0 (0.0400) |

(in brackets, the largest figure.) A spread-off miss is the code hunting over three steps (0.0469 = 3/64);
at the held levels it never hunts over more than two (0.0312).

Each demand eased, seeds 401 to 464, at the two held levels: one or two more words of latency (3, 4) miss
nothing; five words miss spread-off on 39 of 64 (0.0121) and 16 of 64 (0.0157); six on 64 of 64. A largest
step of 1, and a change once a word (20 UI) with a step of 2, miss ramps and triangle on 64 of 64 (too
little slew; the accumulator winds up). A change once a word with a step of 10 (the same slew as 2 every
4 UI) misses the worst line on 64 of 64 (0.0928 ramps, 0.0761 triangle). So at the jitter the budget
assumes, the update every oscillator period and a slew of 2 steps per period are needed; a latency of 2
words is not: 4 words (16 ns) holds.

## What nothing holds

- **The detector does not wrap.** The model's bang-bang detector takes the sign of the error however large;
  a real one sees the error modulo 1 UI, and an error past half a UI is a cycle slip. The gate's contract
  asks for this detector, and every lock criterion here stays far inside half a UI; nothing models a slip.
- **No runts and no divider slips.** PLAN D6 says a runt that reaches a divider slips the lane 4/D UI. The
  model only limits the step per update; whether a step of 2 codes every oscillator period is runt-free is
  F4's to show.
- **The rotator is ideal** but for an optional sinusoidal nonlinearity; no step-size error, no
  code-dependent delay, no supply sensitivity. The nonlinearity is off in the setting the gate runs, because
  the budget gives it its own allotment. `model/analysis/nonlinearity.py` prints what it leaves: with the
  budget's 0.03 UI pp (0.015 UI amplitude) the error's component at the turn's frequency is 0.0186 UI at
  5300 ppm (6.6 MHz) and 0.0213 UI at 2650 ppm (3.3 MHz): the loop amplifies it, most near its own peaking,
  which a spread sweeps through. The test holds only "at least half the amplitude".
- **Data are random bits with transitions at a fixed density** (one half in the gate). No 8b/10b run
  lengths, no pattern-dependent jitter fed to the loop: `link.chain.edges` gives that jitter but no test
  feeds it to the loop.
- **The link pieces are stand-ins**: one pole for the channel, ideal edges at the driver, the pad as L and C
  only (no package, no return loss, no crosstalk). Their tests hold the arithmetic, not their likeness to
  hardware.
- **Rates.** The setting is checked at 5 Gb/s (gate and tests) and at 3 Gb/s with a divider of 2 (tests);
  a divider of 4 only for the rotator's geometry. Gains are scaled with the divider (steps per UI double);
  no other setting per rate is proposed.
- **The accumulator winds up.** The update rule of model/gate/README.md (which this model follows, as the
  lead's stub does) lets the code chase the accumulator by at most the largest step and never holds the
  accumulator back. When the step limit binds for long the accumulator runs away and the loop does not
  recover: at D = 4 with 2 steps per 4 UI (1953 ppm), from rest at 1500 ppm, the accumulator ends 754 UI
  ahead of the code and the worst error is 75 UI; the stub prints the same figures. A built accumulator
  would be clamped to the code; nothing here models that. At 5 Gb/s the setting slews 7812 ppm and its
  accumulator stays within a step of the code; at other rates the largest step must be scaled with D.
- **Check 3b's lines are extremes of random runs.** The gate now holds them on eight seeds.
  `model/analysis/rate_3b.py` counts misses over 64 or more other seeds with the gate's own stimuli and
  measurement; a count of that size bounds a rate only roughly (no miss in 128 runs is a rate under about
  2.3 percent at 95 percent confidence).
- **The low-frequency tolerance is not reproduced.** `model/analysis/lowfreq.py` shows why it cannot be with
  Table II's gains at four points, and the model's shortfall elsewhere; the cause in the paper's chip or its
  measurement is not known.
- **Buildability.** Nothing here shows that a latency of 2 words (8 ns at 5 Gb/s), a code change every
  oscillator period, or a step of 2 codes can be built.
