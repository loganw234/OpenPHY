# model/: parcel M's loop and link model

Parcel M's files: everything under `model/` except `model/gate/`, which is the lead's. Run from the root of
the repository, with Python 3 and numpy:

```
python -I model/gate/check.py                              # the lead's gate (runs this model in a process of its own)
python -I -m unittest discover -s model/tests -t . -q      # parcel M's tests (133 s on aibox)
python -I model/analysis/mutate.py --jobs 2                # breaks the model on purpose (8 minutes on aibox)
python -I model/analysis/compare_stub.py                   # this model against the lead's stub, call for call
python -I model/analysis/lowfreq.py [--model]              # the low-frequency tolerance: bounds, linear model, model
python -I model/analysis/rate_3b.py --seeds 201-328        # check 3b as a rate over 128 seeds
python -I model/analysis/rate_3b.py --seeds 401-464 --variants   # 64 more seeds, and each demand eased
python -I model/analysis/scaled_rates.py                   # the setting scaled with D at every rate, against 3b's lines
python -I model/analysis/windup.py                         # why a step limit that binds can stop the loop locking
python -I model/analysis/findings.py                       # the lead's findings 1, 2 and 4, re-measured
python -I model/analysis/nonlinearity.py                   # what the rotator's nonlinearity leaves in the error
```

The analysis scripts print figures; they pass or fail nothing, but mutate.py, which fails if a break is
missed or a test is never made to fail by any break. A figure in this README is printed by one of them or by
the gate, or is the bound a test asserts (the tests print no figures), or is arithmetic shown beside it, or is
quoted from spec/targets.json with its key. Times are of runs on aibox (named in parcel M's ledger).

## What the model is

`model/loop.py` is a time-step model of the lane's receive clock recovery, stepped one bit time (UI) at a
time, with the call the gate needs: `simulate(config, phase_in_ui, seed)` (model/gate/README.md). It is built
as the lane is (PLAN D4, D6, D9):

- **Samplers.** Four interleaved edge samplers; bit time k belongs to sampler k mod 4, which may carry its
  own static phase error (`lane.spacing_ui`). The bang-bang detector gives the sign of the error with the
  edge's Gaussian jitter on it, at a transition (an error of exactly 0 counts +1); the linear detector (for
  diagnosis) gives a gain times the error at every UI.
- **Deserialiser and decimator.** A word of `word_ui` bits, a whole number of sampler cycles; a plain sum,
  votes over groups, or a gain.
- **Filter (slow half of D9).** Once a word: a saturating frequency register and a proportional step. Its
  result is in use `latency_words` words after the word whose errors made it: the code first moves at the
  first update of the word L words after, seen by the samplers `lane.update_offset_ui` UI later. Counted
  from that word's first bit that is L W UI (plus the offset); from its last bit, (L - 1) W + 1 UI (plus the
  offset). With the setting (L = 2, W = 20, offset 0) that is 40 UI (8 ns at 5 Gb/s) and 21 UI (4.2 ns); the
  Latency test holds both forms.
- **Accumulator (fast half of D9).** At the rotator's clock: the proportional step at the first update of
  a word and the frequency step spread evenly over the word's updates; its integer part is the code, which
  moves at most `max_steps_per_update` at one update.
- **Rotator at the oscillator's frequency.** One turn of the 8-bit code is one oscillator period, 4/D UI at
  divider D, so a step is 4/(256 D) UI (1/64 UI at 5 Gb/s). The code changes only on the oscillator period's
  grid (`update_ui` a whole number of periods) and the samplers see a change from `lane.update_offset_ui`
  bit times into the period. A nonlinearity that repeats once a turn (or `nonlinearity_cycles_per_turn`
  times) can be given (`lane.nonlinearity_ui_pp`); its shape is a sine, the model's own choice (the targets
  file gives its size only). The dividers count turns: the code wraps, the phase does not.
- **What it refuses.** loop.py's docstring lists every refusal and what it takes as given, and the test class
  Refusals holds each refusal with the cases in the table under "What each test holds". In short: with a
  `lane` it refuses a `dpc_steps_per_ui` the divider does not give, a divider that does not divide the four
  samplers, an update interval off the oscillator's grid, an update offset outside the period, a spacing
  list of other than one entry a sampler (an empty one is read as no list: zeros), a sampler count under 1, a
  nonlinearity of under one cycle a turn, and a step limit that is not given or is a whole turn of the codes
  (256) or more; with or without one, a word, update interval, latency or step limit under 1, an update
  interval that does not divide the word, a vote group under 1 or not dividing the word, a kind it does not
  know, a `dpc_steps_per_ui` of 0 or less, and an input that is not flat. It does not refuse: any gain,
  register limit (a negative one too), jitter or density; a non-whole entry where a whole one is read (it is
  truncated: an offset of 1.5 is read as 1); a rotator of other bits or samplers than spec/targets.json's,
  when its steps per UI agree with them (the model reads no file); any nonlinearity's size.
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

`model/setting.json` is the setting check 3b runs. Its `lane` entry is this model's own (the gate ignores it);
with it the model refuses what "What it refuses" above lists, and no more. In the setting the samplers'
spacing errors and the rotator's nonlinearity are both zero (see "What nothing holds").

The gate runs this model in a process of its own and shows anything it prints as `model said:`. The model
imports math and numpy only, reads no file, writes none, starts no process and prints nothing.

## What each test holds (model/tests/)

Run them with `python -I -m unittest discover -s model/tests -t . -q` (37 tests; "Ran 37 tests in
132.612s" on aibox). No step of `gates/run` runs these tests (it runs `tests/` and `model/gate/tests`); they
are run by hand and by mutate.py.
`python -I model/analysis/mutate.py` applies each break listed there to a copy and shows which tests catch
it; a break counts as caught only by a failing assertion, and only if the unbroken copy passes every test.
Its last run here caught all 59 of its breaks ("mutations missed: 0 of 59") and made every test fail under
at least one ("tests of model/tests that no mutation run here made fail: 0 of 37"). Breaks 19 to 21 are the
verifier WPM's three; 53 breaks the test file itself, for the one test that guards the list of refusal cases.
No break touches: a bang-bang error of exactly 0 counting +1; the padding of a run that is not a whole number
of blocks; the size of the chunks the draws are made in; the truncation of non-whole entries; the lane's
defaults (a lane entry that leaves keys out); the cut of the returned arrays to the input's length; the
bound of a whole turn at a rotator of other than 8 bits (break 42 takes that refusal out whole, and every case
of it is of an 8-bit rotator); the nonlinearity's size in steps at a divider of 2 or 4 (its shape test runs at
a divider of 1); an absent `update_ui` read as the word (no break here changes it; a verifier's break that
read it as 4 UI failed two tests and passed gate M).

`test_loop.py`
- **ThePhaseIsWhatTheLoopCommanded** (7). With no random jitter and a transition at every bit the detector is
  deterministic, so the test re-derives the loop: the decimator's outputs from the phase the model returned
  and the input; the codes and the frequency trace from those outputs, word by word and update by update, by
  the update rule in model/gate/README.md; and then requires the returned phase to be exactly code / steps
  per UI and the frequency trace within 1e-9 ppm of the register. The recovered phase is therefore the
  integral of what the loop commanded, and what it commanded follows from what its samplers saw. Where the
  step limit holds the code back, the gate's rule does not say what the phase register does; the test reads
  it as the model does (the register runs on and the code chases it by at most the largest step), so the
  test does not decide that reading. Cases: the 5 Gb/s setting under a spread with an offset; the same with
  a largest step of 1 under 4500 ppm, where the limit binds: the code moves one step at more than 95 percent
  of the updates (the test requires it), lagging the accumulator; the paper's loop with votes, past its
  saturation; a divider of 2 with a change every 2 UI, an offset of 1 UI into the period and four different
  sampler spacing errors; the linear detector; the vectorised path (taken only with no step limit and the
  register inside its limit) with five updates a word. And the vectorised and word-by-word paths give the
  same arrays bit for bit, with random jitter on, with no register limit under a spread and past the
  register's limit at 7000 ppm (where the paths switch).
- **TheRotatorWorksAtTheOscillatorsFrequency** (5). A `dpc_steps_per_ui` the divider does not give is
  refused (D = 1, 2, 4). The code changes only on the oscillator period's grid, at its offset (five cases at
  D = 1, 2, 4), and an update interval off the grid is refused. At D = 2 and D = 4 the code wraps more than a
  hundred turns, each turn moves the phase 4/D UI, the phase never jumps by more than the step limit, and the
  recovered slope reads the 1500 ppm offset within 1 percent while the loop is locked (worst error under
  0.1 UI). The largest step is scaled with D (2 D steps per 4 UI, the same slew in UI as at D = 1). With 2
  steps at D = 4 the slew is 1953 ppm and acquiring 1500 ppm winds the accumulator up and the loop never
  locks (`model/analysis/windup.py`; see "What nothing holds"). A nonlinearity that repeats once a turn shows
  in the error at 5300e-6 / 4 cycles per UI (6.625 MHz at 5 Gb/s) at least half its amplitude and 20 times the
  ideal rotator's, and not at four times that frequency (what a 1-UI turn would give). The rotator's phase for
  each code is the code's ideal phase plus half the nonlinearity's peak to peak times a sine of the code's
  place in its turn, at 1, 2 and 3 cycles a turn and 0.03 UI peak to peak (spec/targets.json,
  rates.5g0.receiver.rotator_nonlinearity_ui_pp), every code of the turn visited, within 1e-9 UI.
- **Latency** (1). After a phase step the code first moves at the first update of the word `latency_words`
  words after the step's word, `update_offset_ui` UI into it: L W + offset UI from the step word's first
  bit, (L - 1) W + 1 + offset UI from its last (L = 1, 2, 3 and 7; offset 0 and 3).
- **TheDecimatorsGain** (1). Loop open, a static error: the model's two votes of four and its plain sum of
  eight each within 2 percent of an exact count written in the test; the ratio is 0.547 (finding 1).
- **Saturation** (2). With the setting the step limit cannot bind: the most an update can add to the
  accumulator is the proportional path's whole word plus the register at its limit shared among the word's
  updates, 0.02 x 20 + 8 / 5 = 2.0 steps, no more than the largest step of 2 (held by that arithmetic, in
  exact numbers, not by a run; the case where the limit binds is ThePhaseIsWhatTheLoopCommanded's). So check
  3b's step line shows nothing for this setting beyond that arithmetic. The setting's frequency register never
  passes its limit; at 0.9 of the limit the loop holds with its slope within 1 percent; at 1.6 times it loses
  lock and its slope lies between the limit and the limit plus the proportional path's reach.
- **TheDraws** (1). The same seed, configuration and length give the same arrays; another seed other
  decimator outputs; the same seed at another length other draws. Both runs are under one chunk of draws
  (about 2^20 UI, loop.py's `_CHUNK_UI`); two runs longer than a chunk share the draws of every whole chunk
  the shorter holds, and no test holds that.
- **Refusals** (11). Every refusal of loop.py, each case below, with the cases beside each bound that it must
  accept; a refusal must be a ValueError carrying the words shown, and any other exception, or none, fails.
  The steps per UI are refused 2e-9 either side of what the divider gives; the tolerance itself (1e-9) is
  not tried at its edge. A last test checks that every group of cases is walked.

| test (Refusals.test_...) | case | must be |
|---|---|---|
| steps_per_ui | no lane, steps per UI -64 | refused, a ValueError with "more than 0" |
| steps_per_ui | no lane, steps per UI 0 | refused, a ValueError with "more than 0" |
| steps_per_ui | no lane, steps per UI 1 | accepted |
| steps_per_ui | no lane, steps per UI 100 (not a rotator's) | accepted |
| steps_per_ui | divider 1, steps per UI 64 - 2e-9 | refused, a ValueError with "oscillator's frequency" |
| steps_per_ui | divider 1, steps per UI 64 | accepted |
| steps_per_ui | divider 1, steps per UI 64 + 2e-9 | refused, a ValueError with "oscillator's frequency" |
| steps_per_ui | divider 1, steps per UI 128 | refused, a ValueError with "oscillator's frequency" |
| steps_per_ui | divider 2, steps per UI 64 | refused, a ValueError with "oscillator's frequency" |
| steps_per_ui | divider 4, steps per UI 128 | refused, a ValueError with "oscillator's frequency" |
| steps_per_ui | 7 bits, steps per UI 32 (taken as given) | accepted |
| samplers_and_divider | n_interleave 0 | refused, a ValueError with "n_interleave must be at least 1" |
| samplers_and_divider | n_interleave 1, steps per UI 256 | accepted |
| samplers_and_divider | n_interleave 2, steps per UI 128 | accepted |
| samplers_and_divider | divider 0 | refused, a ValueError with "does not divide" |
| samplers_and_divider | divider 1 | accepted |
| samplers_and_divider | divider 2 | accepted |
| samplers_and_divider | divider 3, steps per UI 192 | refused, a ValueError with "does not divide" |
| samplers_and_divider | divider 4 | accepted |
| samplers_and_divider | divider 8, steps per UI 512 | refused, a ValueError with "does not divide" |
| samplers_and_divider | divider -1 | refused, a ValueError with "does not divide" |
| nonlinearity_cycles | cycles -1 | refused, a ValueError with "nonlinearity_cycles_per_turn must be at least 1" |
| nonlinearity_cycles | cycles 0 | refused, a ValueError with "nonlinearity_cycles_per_turn must be at least 1" |
| nonlinearity_cycles | cycles 1 | accepted |
| nonlinearity_cycles | cycles 2 | accepted |
| update_offset | divider 1 (period 4), offset -1 | refused, a ValueError with "inside one oscillator period" |
| update_offset | divider 1 (period 4), offset 0 | accepted |
| update_offset | divider 1 (period 4), offset 1 | accepted |
| update_offset | divider 1 (period 4), offset 3 | accepted |
| update_offset | divider 1 (period 4), offset 4 | refused, a ValueError with "inside one oscillator period" |
| update_offset | divider 1 (period 4), offset 5 | refused, a ValueError with "inside one oscillator period" |
| update_offset | divider 4 (period 1), offset 0 | accepted |
| update_offset | divider 4 (period 1), offset 1 | refused, a ValueError with "inside one oscillator period" |
| spacing | 3 spacing entries | refused, a ValueError with "one entry per sampler" |
| spacing | 4 spacing entries | accepted |
| spacing | 5 spacing entries | refused, a ValueError with "one entry per sampler" |
| step_limit | lane, step limit absent | refused, a ValueError with "must be given" |
| step_limit | lane, step limit null | refused, a ValueError with "must be given" |
| step_limit | lane, step limit -1 | refused, a ValueError with "at least 1" |
| step_limit | lane, step limit 0 | refused, a ValueError with "at least 1" |
| step_limit | lane, step limit 1 | accepted |
| step_limit | lane, step limit 2 | accepted |
| step_limit | lane, step limit 255 | accepted |
| step_limit | lane, step limit 256 (a turn) | refused, a ValueError with "whole turn" |
| step_limit | lane, step limit 257 | refused, a ValueError with "whole turn" |
| step_limit | divider 4, step limit 255 | accepted |
| step_limit | divider 4, step limit 256 | refused, a ValueError with "whole turn" |
| step_limit | no lane, step limit absent | accepted |
| step_limit | no lane, step limit 0 | refused, a ValueError with "at least 1" |
| step_limit | no lane, step limit 1 | accepted |
| step_limit | no lane, step limit 300 | accepted |
| update_interval | no lane, update_ui -4 | refused, a ValueError with "at least 1" |
| update_interval | no lane, update_ui 0 | refused, a ValueError with "at least 1" |
| update_interval | no lane, update_ui 1 | accepted |
| update_interval | no lane, update_ui 2 | accepted |
| update_interval | no lane, update_ui 3 (does not divide 20) | refused, a ValueError with "must divide word_ui" |
| update_interval | no lane, update_ui null (the word) | accepted |
| update_interval | lane, update_ui 1 (off the 4 UI grid) | refused, a ValueError with "once per oscillator period" |
| update_interval | lane, update_ui 2 (off the 4 UI grid) | refused, a ValueError with "once per oscillator period" |
| update_interval | lane, update_ui 4 | accepted |
| update_interval | lane, update_ui 8 (does not divide 20) | refused, a ValueError with "must divide word_ui" |
| update_interval | lane, update_ui 20 | accepted |
| word_and_latency | no lane, word 0 | refused, a ValueError with "at least 1" |
| word_and_latency | no lane, word 1 | accepted |
| word_and_latency | no lane, word 2 | accepted |
| word_and_latency | divider 2, word 18 (not whole cycles of 4 samplers) | refused, a ValueError with "whole number of sampler cycles" |
| word_and_latency | divider 2, word 20 | accepted |
| word_and_latency | divider 2, word 22 (not whole cycles of 4 samplers) | refused, a ValueError with "whole number of sampler cycles" |
| word_and_latency | latency -1 | refused, a ValueError with "latency_words must be at least 1" |
| word_and_latency | latency 0 | refused, a ValueError with "latency_words must be at least 1" |
| word_and_latency | latency 1 | accepted |
| word_and_latency | latency 2 | accepted |
| vote_group_and_kinds | vote group 0 | refused, a ValueError with "group_ui must be at least 1" |
| vote_group_and_kinds | vote group 1 | accepted |
| vote_group_and_kinds | vote group 2 | accepted |
| vote_group_and_kinds | vote group 3 (does not divide 20) | refused, a ValueError with "divide word_ui" |
| vote_group_and_kinds | vote group 4 | accepted |
| vote_group_and_kinds | detector kind 'sign' | refused, a ValueError with "detector kind not known" |
| vote_group_and_kinds | decimation kind 'median' | refused, a ValueError with "decimation kind not known" |
| input | input of 10 rows of 40 UI | refused, a ValueError with "one-dimensional" |
| input | input of 400 UI | accepted |
| input | input of 1 UI | accepted |

- **TheSettingFollowsSpread** (2). The setting against stimuli the gate does not use, held to the gate's
  lines: the 5 Gb/s spread with a +600 and a -600 ppm offset on top (separate references), seeds 21 to 23,
  both held jitters; and SATA's 5000 ppm triangle at 30 and 33 kHz at 3 Gb/s with a divider of 2, the setting
  scaled with D, seeds 31 and 32, at the second held jitter in UI as at 5 Gb/s (not a level worked out for
  3 Gb/s). In each case a rotator allowed half the largest step must break a line, on the case's first seed
  only (the test's own control).

`test_link.py` (the link pieces have no line in the gate; these are their only check)
- **Transmitter** (2). Transition bits at half the swing, repeated bits lower by exactly the de-emphasis
  asked (0, 3.0, 3.5, 4.0, 6.0, 9.5 dB, the targets file's figures among them), polarity kept. The waveform
  holds each bit's level for its samples, the levels worked out in the test.
- **Channel** (1). Loss at half the bit rate measured from a sine in the time domain equals the stated loss
  (0, 3, 6 dB) within 0.05 dB after the hold's own sinc; no loss at DC; and the module's own response
  (`channel.response`) at half the bit rate gives the stated loss, which holds only that the module's
  formula agrees with itself.
- **Pad** (2). The pad read from the targets file has its bond inductance and its capacitance at each end
  of the range to 12 places, and 50 ohm each side. With the bond wire removed, the -3 dB point is the targets
  file's `pole_with_25_ohm_ghz` at both ends of the capacitance range (within 0.06 dB); DC gain one half; the
  time-domain model against the pad's own formula (`Pad.response`) at 3 GHz within 1 percent, which holds
  only that the module's two halves agree; the 10 to 90 percent rise of the RC alone is 2.197 time constants
  within 1 percent.
- **Chain** (2). Through 6 dB of loss the edges spread with the data (more than 0.05 UI); 3.5 dB of
  de-emphasis halves that at least; with no loss and no pad there is no spread. PRBS7: period 127, 64 ones,
  and each bit the sum (mod 2) of the bits 6 and 7 before it (x^7 + x^6 + 1).

## Check 3b as a rate (`model/analysis/rate_3b.py`)

The gate holds 3b's lines on eight seeds (101 to 108). Over other seeds, with the gate's own stimuli,
measurement and lines (spread off 0.0356 UI pp; repeating 0.040 UI; worst 0.0578 UI), the setting misses:

| jitter (UI rms) | seeds | spread off | ramps, repeating | ramps, worst | triangle, repeating | triangle, worst |
|---|---|---|---|---|---|---|
| 0.0121 (held) | 201-328 | 0 of 128 (0.0312) | 0 (0.0119) | 0 (0.0344) | 0 (0.0059) | 0 (0.0313) |
| 0.0157 (held) | 201-328 | 0 of 128 (0.0312) | 0 (0.0145) | 0 (0.0363) | 0 (0.0063) | 0 (0.0314) |
| 0.0375 (reported) | 201-328 | 30 of 128 (0.0469) | 0 (0.0330) | 0 (0.0565) | 0 (0.0145) | 0 (0.0401) |
| 0.0375 (reported) | 401-464 | 14 of 64 (0.0469) | 0 (0.0323) | 2 of 64 (0.0591) | 0 (0.0127) | 0 (0.0400) |

(in brackets, the largest figure.) Rows 1 to 3 are printed by `rate_3b.py --seeds 201-328`, row 4 by
`rate_3b.py --seeds 401-464 --variants`, each run whole on aibox (parcel M's ledger names the runs). A
spread-off miss is the code hunting over three steps (0.0469 = 3/64); at the held levels it never hunts over
more than two (0.0312).

Each demand eased, seeds 401 to 464, at the two held levels (the same `--variants` run): one or two more
words of latency (3, 4) miss nothing; five words miss spread-off on 39 of 64 (0.0121) and 16 of 64 (0.0157),
at 0.0469; six on 64 of 64 (up to 0.0625), and with six the triangle's control (the worst error must fall
with the spread off) fails on 2 of 64 at 0.0121. A largest step of 1 misses ramps and triangle on 64 of 64,
the largest error of each of those four lines between 142.07 and 192.61 UI (too little slew; the accumulator
winds up); so does a change once a word (20 UI) with a step of 2, between 854.09 and 1888.97 UI. A change
once a word with a step of 10 (the same slew as 2 every 4 UI) misses the worst line on 64 of 64 (up to 0.0928
ramps, 0.0761 triangle) and holds the rest. So at the jitter the budget assumes, the update every oscillator
period and a slew of 2 steps per period are needed; a latency of 2 words is not: 4 words holds (4 x 20 =
80 UI, 16 ns at 5 Gb/s, from a word's first bit; 3 x 20 + 1 = 61 UI, 12.2 ns, from its last).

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
  5300 ppm (6.625 MHz) and 0.0213 UI at 2650 ppm (3.312 MHz), against 0.00005 and 0.00017 UI with none: the
  loop amplifies it, most near its own peaking, which a spread sweeps through. The test holds only "at
  least half the amplitude".
- **The samplers' spacing errors are zero in the setting too.** The setting is checked against check 3b's
  lines only with both the spacing errors and the nonlinearity at zero. With the budget's allotments on
  (spec/targets.json, rates.5g0.receiver: phase_spacing_ui_pp 0.05, rotator_nonlinearity_ui_pp 0.03) it is
  not checked here, and the verifier WPM's probe found a line missed with spacing on (spread off, one seed,
  one pattern of four spacing errors); with the nonlinearity on, the phase is no longer a whole number of
  steps and can move by more than 2 steps at an update, so the gate's step line, which reads the moves from
  the phase, could fail. Neither is run here.
- **Data are random bits with transitions at a fixed density** (one half in the gate). No 8b/10b run
  lengths, no pattern-dependent jitter fed to the loop: `link.chain.edges` gives that jitter but no test
  feeds it to the loop.
- **The link pieces are stand-ins**: one pole for the channel, ideal edges at the driver, the pad as L and C
  only (no package, no return loss, no crosstalk). Their tests hold the arithmetic, not their likeness to
  hardware.
- **Rates.** The setting is made for 5 Gb/s at a divider of 1 and checked there (gate and tests) and at
  3 Gb/s with a divider of 2 (tests); a divider of 4 only for the rotator's geometry. No setting for other
  rates is proposed. `model/analysis/scaled_rates.py` runs the setting scaled with D (steps per UI 64 D; both
  gains, the register's limit and the largest step D times the setting's) at every rate of spec/targets.json,
  as check 3b runs it but at the rate's own bit time and against 3b's lines with the rate's own step, at the
  two held jitters of 5 Gb/s in UI, on seeds 501 and 502, with the targets file's one spread at every rate
  (which protocols of a rate carry it is not checked). At dividers of 1 and 2 (2.5 to 6 Gb/s) it misses no
  line. At a divider of 4 (1.25, 1.5 and 1.62 Gb/s) it loses lock on the ramps, on 2 of 2 seeds at both
  jitters: repeating error up to 40.98, 51.41 and 9.58 UI and worst error up to 45.95, 78.02 and 13.94 UI,
  against lines of 0.040 and 0.0520; the triangle and spread off hold. The cause is the integral path's
  slew. With every error of a word the same sign it moves the register by 0.5859 ppm per UI at a density of
  0.5, the same at every D, and the spread's steepest ramp (1250 ppm per microsecond) asks 1.0000, 0.8333
  and 0.7716 ppm per UI at those three rates (0.5000 at 2.5 Gb/s). The step limit is not what binds: the
  accumulator moves at most 8.0 steps at an update against a largest step of 8. With the frequency gain
  doubled (a diagnostic, not a setting) the ramps no longer run away at 1.25 Gb/s (repeating error at most
  0.0402, past its line of 0.040 on 1 of 2 seeds at 0.0157 UI rms), but the worst line is missed on 2 of 2
  seeds at both jitters (up to 0.0838 against 0.0520) and spread off on 1 of 2 at 0.0157 UI rms (0.0273
  against 0.0239): a larger frequency gain alone does not make a setting for a divider of 4.
- **The accumulator winds up.** The update rule of model/gate/README.md makes the code the phase register
  rounded down and limits its move at an update to the largest step; it does not say what the register does
  while the code is held back. This model, like the lead's stub, lets the register run on, and the code
  chases it by at most the largest step. When the step limit binds for long the accumulator runs away and
  the loop does not recover: at D = 4 with 2 steps per 4 UI (a slew of 1953 ppm), from rest at 1500 ppm, the
  accumulator runs up to 192938 steps (753.66 UI) ahead of the code, the slope over the second half reads
  1568.5 ppm and the worst error 75.181 UI (`model/analysis/windup.py`). The lead's stub, given the same
  configuration without the lane, prints the same slope and worst error (it returns no accumulator, so its
  lead is not printed). A built accumulator would be clamped to the code; nothing here models that. At
  5 Gb/s the setting slews 7812 ppm (2 steps of 1/64 UI every 4 UI) and its limit cannot bind (Saturation);
  at other rates scaling the largest step with D keeps that slew in UI, which is needed but not enough at a
  divider of 4 (Rates, above).
- **Check 3b's lines are extremes of random runs.** The gate now holds them on eight seeds.
  `model/analysis/rate_3b.py` counts misses over 64 or more other seeds with the gate's own stimuli and
  measurement; a count of that size bounds a rate only roughly (no miss in 128 runs is a rate under about
  2.3 percent at 95 percent confidence).
- **The low-frequency tolerance is not reproduced.** `model/analysis/lowfreq.py` shows why it cannot be with
  Table II's gains at four points, and the model's shortfall elsewhere; the cause in the paper's chip or its
  measurement is not known.
- **Buildability.** Nothing here shows that a latency of 2 words (40 UI, 8 ns at 5 Gb/s, from a word's first
  bit; 21 UI, 4.2 ns, from its last bit to the code in use), a code change every oscillator period, or a step
  of 2 codes can be built.
