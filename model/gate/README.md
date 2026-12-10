# The gate of parcel M

This directory is the lead's. Parcel M builds what must pass it, may add its own tests under `model/`, and may
not change anything here. A change to this directory is a seam commit: it goes past a verifier and changes the
hash in `gates/parcels.json`.

Run it from the root of the repository:

```
python -I model/gate/check.py
```

It needs Python 3 and numpy. It takes about two minutes with the passing stub. Its last line is `GATE M: PASSED`
or `GATE M: NOT PASSED`; anything else means it did not finish.

The pass lines are in `spec/targets.json` under `pass_lines.M`, each with what it rests on. The paper's figures
and the two readings of its Fig. 17 are in `authority.json` here. So are the gate's own choices of stimulus
(which offsets, which ramp, what counts as holding lock, the control loop's gains), under `gate_choices`: they
are the lead's and are marked as his.

## The one call the model must offer

`model/loop.py` must define

```
simulate(config, phase_in_ui, seed) -> {"phase_out_ui": array, "freq_ppm": array}
```

- `phase_in_ui`: a numpy array with one entry per bit time (UI). It is the phase of the incoming data's
  edges, in UI, without their random part.
- The model adds the random part itself: Gaussian, `random_jitter_ui_rms` on each edge, from `seed`. The same
  seed must give the same result.
- `phase_out_ui`: the phase of the recovered clock at each UI, in UI, with the same sign and zero as the
  input. A loop that follows perfectly returns its input.
- `freq_ppm`: at each UI, what the integral path is adding to the recovered clock's rate, in parts per
  million. It is the model's own report. Check 2 holds it against the recovered phase in two ways (below); a
  model that reports a trace its phase does not follow fails there. A model built to lie consistently in both
  is not something this gate can find.

The gate calls nothing else and reads no result the model computes about itself.

## The entries of `config`

| Entry | Meaning |
|---|---|
| `word_ui` | Bit times per update of the loop's filter. |
| `update_ui` | Bit times between changes of the phase code. Absent or null means `word_ui`. When it is smaller, the frequency register's step for the word is spread evenly over the updates in the word, and the proportional step is taken at the first. |
| `latency_words` | Whole words from a word's phase errors to the code they produce being in use. |
| `dpc_steps_per_ui` | Phase codes per bit time. |
| `phase_gain` | Code steps per unit of the decimator's output, each word (the paper's phug). |
| `freq_gain` | Code steps per word, added to the frequency register per unit of the decimator's output (the paper's frug). |
| `freq_limit_steps_per_word` | Where the frequency register saturates, in code steps per word. Null means no limit. |
| `max_steps_per_update` | The most the code may move at one update. Null means no limit. |
| `detector` | `{"kind": "bang-bang"}`: plus or minus one at each data transition, by the sign of the error with the edge's jitter on it; nothing where there is no transition. `{"kind": "linear", "gain_per_ui": g}`: g times the error, every UI, with no jitter and no data. |
| `decimation` | `{"kind": "boxcar"}`: the sum over the word. `{"kind": "vote", "group_ui": n}`: the sign of the sum over each group of n, then the sum of the signs. `{"kind": "gain", "gain": k}`: k times the mean over the word (for the linear detector). |
| `random_jitter_ui_rms` | See above. |
| `transition_density` | The chance that a bit time has a transition. |

The update rule, in code steps: the frequency register adds `freq_gain` times the decimator's output and
saturates; the phase register adds `phase_gain` times the decimator's output and the frequency register; the
code is the phase register rounded down. `stubs/pass_loop.py` is a short file that does this.

## The checks

| Check | What the gate does | Line |
|---|---|---|
| 1a | Runs the paper's loop (`authority.json`) with 7.5 ps of jitter and a tone of 0.01 UI, at 18 frequencies from 0.25 to 4.5 MHz, each once and once inverted, one million UI a run. From the ratio of recovered to incoming tone it takes the peaking and the first 3 dB crossing. | Within 0.3 dB and 15 percent of the paper's three pairs. |
| 1b | Finds the largest sinusoidal jitter the paper's loop tolerates at a bit error ratio of 1e-10, at each frequency of the paper's Fig. 17. The error ratio is computed from the run's tracking error with the edges' Gaussian jitter put on top analytically. | Within a factor of two of both readings of the figure, at the five points above the paper's bandwidth. Two of the five are markers hidden under other curves, which both readers inferred; the gate says so on those lines. Below the bandwidth: reported. |
| 1c | Control. Repeats 1a for the middle setting with the latency doubled. | It must miss 1a's lines. |
| 2 | A check of inputs, not of the model's worth. Offsets of 900, 1000, -1000 and 3000 ppm into the paper's loop. | The integral path stops at 971.7 ppm within 1 percent; below that the trace and the recovered slope both read the offset. At every offset, in every window of 4096 words, the recovered phase moves faster than the trace says by no more than the proportional path can add (61 ppm). At 1000 ppm, where the proportional path carries the last 28 ppm, the loop sits at the steady error that takes, found by exact count over a vote, within 15 percent. At 3000 ppm it loses lock and the recovered slope stays within the limit and the proportional path's reach. |
| 3a | The paper's loop with the linear detector, a ramp of 100 ppm per microsecond. | Settled error within 10 percent of ramp over (loop gain times frug). |
| 3b | The parcel's own setting, `model/setting.json`, at 5 Gb/s, with the spread of `spec/targets.json`: ramps at the slope limit at the top rate, and a triangle at the bottom rate; at the least jitter read (the USB receiver test's 2.42 ps) and at the paper's 7.5 ps. Then the same with the spread off. | Error repeating with the spread: 0.040 UI peak. Worst error: 0.0578 UI. Spread off: 0.0356 UI peak to peak. With the spread off the error must fall. |
| 3c | Control. A rotator allowed one step of 1/64 UI per 20-UI word. | It must hold 500 ppm and lose 5000. |

The setting may not: use a detector other than bang-bang; have more code steps per UI than the rotator in
`spec/targets.json` (64 at 5 Gb/s); use a word that is not a width in `spec/interface.json`; change the code
more often than once per oscillator period (4 UI at 5 Gb/s). The last is the lead's reading of PLAN D6, where
the rotator works at the oscillator's frequency.

The gate prints what the setting asks of the rotator and the logic: how often the code changes, the largest
change seen, and the latency in nanoseconds. Whether parcel F4 can make that is settled at the seam, not here.

## What this gate does not check

- That the model is a model of OpenPHY's lane. It drives a loop through a small set of parameters. The
  rotator at the oscillator's frequency, the dividers, the transmitter, the channel and the pad are parcel M's
  to model and to test; this gate has no line for them.
- Much, with check 1b. P0a's verifier built eight wrong loops (gains 30 percent off either way, a detector
  with no jitter, the wrong decimator, the latency doubled) and every one passed 1b; only a model that returns
  its input failed it. The factor of two is the plan's line. It bounds gross error. What separates loops is 1a.
- Tolerance below the loop's bandwidth. From 110 to 560 kHz the passing stub gives 0.28 to 0.72 of the paper's
  measured figure, and the cause is not found. One point has an explanation: at 110 kHz and the lowest
  frequency gain, the measured tolerance needs three times the frequency slew that two votes a word can give
  with the paper's gains. That does not explain the rest: at 110 kHz and the highest gain the slew is just
  enough and the stub still reaches 0.68, and at 409 kHz it reaches 0.28 (the verifier's arithmetic, which the
  lead has checked at the first point only). It may be the stub's reading of the paper's decimator, or
  something the paper does not state. Parcel M is asked to look.
- A model built to deceive. The gate measures what comes back from a phase it gives; a model that recognises
  the gate's stimuli is outside what it can find.
- Error ratio by counting errors. It is computed from the tracking error and a Gaussian. Jitter that is not
  Gaussian is not in it.
- The setting at any rate but 5 Gb/s, or with a far end that does not spread while the near end does.
- Whether a latency or an update rate can be built.

## The stubs and the kept runs

- `stubs/pass_loop.py` with `stubs/pass_setting.json` must pass. Its run is `controls/pass_loop.txt`.
- `stubs/fail_latency.py` is the same loop with twice the latency it is asked for. It must fail, and its run is
  `controls/fail_latency.txt`: three failures in 1a and two in 3b.
- `stubs/fail_no_saturation.py` is the same loop with its frequency register left free and its reported trace
  clipped at the limit. It must fail, and its run is `controls/fail_no_saturation.txt`: three failures in
  check 2. The first version of check 2 passed it; P0a's verifier found that.

The runs are repeated by `python -I gates/run --controls`, which also fails if a kept run is no longer what
the gate prints (the time taken and the Python version aside), or if a stub stops before the gate's verdict.
