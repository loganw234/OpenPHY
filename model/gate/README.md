# The gate of parcel M

This directory is the lead's. Parcel M builds what must pass it, may add its own tests under `model/`, and may
not change anything here. A change to this directory is a seam commit: it goes past a verifier and changes the
hash in `gates/parcels.json`.

Run it from the root of the repository:

```
python -I model/gate/check.py
```

It needs Python 3 and numpy. It takes about five minutes with the passing stub. Its last line is `GATE M: PASSED`
or `GATE M: NOT PASSED`; anything else means it did not finish.

The pass lines are in `spec/targets.json` under `pass_lines.M`, each with what it rests on. The paper's figures
and the two readings of its Fig. 17 are in `authority.json` here. So are the gate's own choices, under
`gate_choices`: which offsets, ramps and tones it drives, for how long, from which seeds, what counts as
holding lock, the control loop's gains. They are the lead's and are marked as his. None is a pass line, but
some decide a pass (what counts as holding lock, which seeds a line must hold on), and `check.py` holds no
such figure of its own: every number it drives a model with or reads a run by comes from `gate_choices`,
`paper_loop` or `spec/targets.json`, and a reader who wants to know what a model was driven with reads them.
What `check.py` does hold is the form of each check as the table below gives it (which stimuli, which
levels, in what order), definitions (a bandwidth's 3 dB, a sampler half a UI from the edge, a vote as the
sign of a group's sum, a step as 1/`dpc_steps_per_ui` UI) and the arithmetic of its own measurements (the
iterations of a bisection). Until 2026-12-10 four figures were written in `check.py` instead: the transition
density of checks 3b and 3c, the rule that checks 2, 3a and 3c count the second half of a run, the paper's
setting that checks 2 and 1c run, and 1c's factor of two. The seam's verifier VD found the first two (its F6);
all four are now in `gate_choices` with their reasons, and nothing the gate printed changed with the move.
The gate's verifier WM3 then found more (its finding 6), and in its fourth round the gate moved them too: check
3c's loop (its frequency register without a limit, its bang-bang detector, its boxcar decimator) is in
`gate_choices.control_loop`, and the rate check 3b runs at ("5g0") is `gate_choices.check_3b.rate`. The half of a
run counted, and the step limit's slack, were already read from `gate_choices`, but no test would have seen a
half or a millionth written into `check.py` again, since the authority's own values are those; tests now change
them and see the check follow. What is still composed in `check.py` from the files' figures is under "What the
gate rests on" below.

## How the model is run

The gate runs the model in a process of its own (`child.py`) and judges in another. The model's file is
compiled from its source there, never taken from a compiled file. Its two arrays come back on a pipe of
their own. What the model's process prints, on either stream, is never read as a result: its first 8 lines are
shown with `model said:` in front, and after them only a count of the lines not shown (`Child.SHOWN` in
`check.py`), and the model's process is ended before the gate prints its counts and its verdict. Since the
gate's ninth round only those 8 lines are kept, each cut at 4096 bytes (a longer line is read in pieces of
4096 bytes, and each piece past the 8th is counted as a line), and the rest are counted, not kept (`Child.WIDEST`;
until then every line was kept, without bound: the verifier WM8).
A character in such a line that is not printable, or that some reader takes for the end of a line (a carriage
return, a form feed, a line separator, an escape), is written out as an escape, so that nothing after it can
stand at the start of a line. The same is done to every line the gate itself prints (each goes through one
printer, `say()`, which escapes the whole line; since 2026-12-10 that includes the head, the setting's name,
the counts and the verdict, which were printed past it, as VD noted), and to the text of an
error a model raises: on 2026-12-10 a model whose error text held line breaks ended the gate's output with a
line reading `GATE M: PASSED` (the exit code was 1, so `gates/run` was not taken in; a reader of the
transcript would have been). A warning goes through the same printer. One raised by the gate's arithmetic in
a check (numpy's, of a floating-point operation: a division by zero, an overflow, or an invalid value, which
is a result that is not a number, such as 0/0, the logarithm of a negative or inf - inf; an underflow is not
heard) comes of what the model returned, since the gate's own stimuli and figures raise none, and it is a
`FAIL` line of that check naming the warning and how often it came: a measurement was taken on numbers it
cannot read, such as the logarithm of a gain of zero. Not every such trouble raises a warning: an overflow
inside a complex dot product (as in the gate's measurement of a tone's gain) raises none, and a plain Python
0/0 raises an error, not a warning, which stops the gate. So, since 2026-12-10 (the verifier WM4 had check 1c
print `PASS` on a peaking of inf dB and a bandwidth of nan), every check also tests each figure it is about to
judge, after its arithmetic and before its line: the peaking and the bandwidth (1a, 1c), the tolerance (1b),
the recovered slope, the worst error, the frequency trace's mean and largest, the phase against the trace and
the mean error (2), the settled error (3a), each run's figures (3b), the worst error (3c). One that is not a
finite number is a `FAIL` line of that check naming the figure, and no `PASS` is given on it. A bandwidth
with no 3 dB crossing in the sweep is not a number too, and is failed, in 1a and in 1c, with the one of its two
causes that is true: where the gain does not fall 3 dB inside the sweep, the line says that the bandwidth lies
above the sweep's top (4.5 MHz); where the gain is 3 dB down or more at every point of the sweep, its first
(0.25 MHz) too, the line says so, and that no bandwidth lies inside the sweep. Which is decided by the highest
of the sweep's points, not its first: where it is under -3.01 dB, every point is; otherwise no point above the
highest is 3 dB down, and that is what the first words say (a gain that rises across the sweep, as a high-pass's
does, is of the first case though its first point is 3 dB down). Either way the gate cannot
measure it, and so (in 1c) cannot count it as the miss it would be. (Until 2026-12-10 the second case was given
the first's words: the verifier WM6, with a model whose gain is 0.3 everywhere.) The step limit's sum, if not a number, is never at most the limit. Any other warning in a check is a `report` line, and a
warning outside a check is an unmarked line, `warning:`. Until 2026-12-10 numpy printed such a warning itself,
past `say()`, with a line of the gate's source under it (the verifier WM3, with a model of zeros, its finding
7). A model that returns infinities or not-a-numbers stops the gate before any arithmetic is done on them;
so does one that returns anything but an array of real numbers: the gate's child refuses it, and the gate stops
with "the gate refused the model's result", naming the key and its kind. The kinds refused are numpy's b, c, m,
M, O, S, U, V and T (true and false, complex numbers, times, objects, bytes, text, records, numpy's strings:
`REFUSED_KINDS` in `check.py` and in `child.py`), and a test holds that numpy has no kind but these and the
three taken (i, u, f). A masked array is refused by name (its hidden values would otherwise be judged), and so
is an array of whole numbers holding one past 2^53, which a float cannot hold exactly. Nothing is cast but
exactly: an array of whole numbers up to 2^53, or of floats of another width (half, single, long double), is
taken as its values in double precision, which holds each whole number exactly; a long double's extra digits
are rounded to a double's. Until 2026-12-10 a complex result was judged on its real part (the verifier WM5),
and a masked array on its hidden values and a whole number past 2^53 rounded (the verifier WM6).
A model that raises, exits or ends its process stops the gate with no verdict, and the stop says which of these
it did, by what the gate saw: a `simulate()` that returned no dict ("returned nothing (None)", or the kind it
returned), a dict without one of the two arrays, an array of a kind refused or one numpy cannot make an array of
(a ragged list), an error raised (its kind and text, cut to 1000 characters in the model's process and to 400
by the gate; a text that cannot itself be read is said so), a process that ended before it answered (with its
exit code, or the signal that ended it), one that closed its answer pipe and did not end, and an answer pipe
holding something that is not an answer (a head `child.py` does not send, a head nested too deeply to read or
longer than 1 MiB, or a shape of more than 40 million entries, side by side or in all).
What the model prints is shown as the model's and stops nothing. (Until the gate's eighth round a `simulate()`
that returned None was told as "the model raised TypeError": the verifier WM7. Until its ninth round a head `{}`
was told as "the model raised None", a ragged list as an error the model raised, a message longer than 1 MiB
as something that is not an answer, and a deeply nested head as an error the gate did not expect: the
verifier WM8.)
An error the gate itself did not expect stops it the same way and in its own words, the error's text escaped
and cut: Python's own report of an error would print that text as it is.
Every file the checker reads (the pass lines, the authority, the two readings, the setting) is read before the
model's process exists, and read whole (since 2026-12-10, the lead's decisions E2 and E3 after the verifier
WM5). A file that is missing, is not JSON, or holds JSON of another kind than an object (null, a number, a list,
a string) is a `FAIL` line naming the file and saying what is wrong with it. For the gate's own files
(`spec/targets.json`, `spec/interface.json`, `authority.json`, the readings) that line is the gate's, marked
`M`, and the model is not run; for the setting it is a line of 3b, the rest of the gate runs, and a part run
without 3b does not read the setting at all. A `pass_lines` that is not an object, or a `pass_lines.M` that is
null or not an object, is told as what it is, not as absent. Since 2026-12-10 (the lead's section B of the
gate's seventh round, after the verifier WM6 had an empty list of offsets leave check 2 with a report line only
and the gate `PASSED`, and a slack of `true` or Infinity used as a number), `authority.json` and each reading
are read whole too, before anything is run (`AUTH_KEYS`, `check_authority`, `check_together` and
`check_reading` in `check.py`):
every key of `authority.json` the gate uses must be there and of its kind and range (a list the gate loops over
has at least one entry; a number is finite and not true or false; a count is a whole number of at least 1;
a seed a whole number of at least 0; a share or a slack at least 0 and under 1; the settings the gate names
are among the paper's; the lock lines in order; check 2's window inside the part of a run it counts), and each
reading must give, for each of the paper's settings, a list of points each with a frequency and a tolerance
above 0. Since the gate's eighth round (the lead's sections C and D, after the verifier WM7 had values taken
one by one stop the gate with no verdict, or with a false cause), the reading also refuses every combination
the checks' arithmetic cannot judge: a run no longer than `MOST_UI` (20 million bit times, so that a run's
arrays fit in memory) and a search of at most 64 halvings; a sweep whose run, less its settling, holds a whole
period of its lowest tone; a vote whose group divides the word it is used in (the paper's, and check 3c's);
check 2's window of two bit times at least; check 3b's skipped periods of the spread short of its runs (read
with the rate and the spread of `spec/targets.json`); check 3c's runs longer than its update; a reading's
point at which check 1b's run would be longer than `MOST_UI`. Since 2026-12-10 (GM8b, after a ramp of 5e-324
stopped check 3a on a division by 0) it also refuses each figure where a check divides by what it makes or
makes a stimulus of it (`check_arithmetic`): a tone of 1a, 1c or a reading's point not under half the bit
rate; a tone's peak under 1e-290 UI or so large that its sum over a run is not finite; a search of 1b whose
two ends' product is not a finite number above 0; an offset of check 2 or 3c, or check 3a's ramp, that makes
a phase that is not finite over the check's runs; and a ramp whose closed-form error in check 3a is not a
finite number above 0. Since the gate's ninth round (GM9, after the verifier WM8 had a product of two figures,
each taken alone, underflow to 0 and stop the reading itself on a division by 0) it also refuses a loop gain
per word and a setting's freq_gain whose product is not a finite number above 0, a skip of 3b that reaches the
end of its runs (held at the period of the spread's lower rate, the longer), and it reads
`spec/targets.json`'s figures that check 3b and the setting's check read (`check_targets`): the spread's depth,
slope and two rates, the rate's bit rate, rotator step and jitter, the incoming jitter, the rotator's bits (1 to
64) and its interleave, each of its kind and range, and what 3b makes of them: a spread under half the bit rate
with a period of a finite number of bit times, a ramp above 0 and under half a period, a phase finite over the
runs, and a jitter above 0; with `pass_lines.M`, 3b's line for the worst error finite. Check 3b's runs must also be longer than the
setting's update (a refusal of the setting, a `FAIL` line of 3b, as the setting's other faults are). The
block `paper_loop.config`, which is handed whole to the model, may hold only the keys the gate reads (a key
outside them is refused, not dropped: dropped, the file would say one thing and the model be given another),
and each detector and decimation the gate hands on is one of the one call's, with no key it does not name.
`jitter_tolerance.readings` names two different files: the plan's row holds both readings. That they were
made apart, by two people, is not something the gate can know; it knows only that they are two files.
`spec/interface.json` gives the widths, a list of whole numbers. A key missing, or a value of another
kind, or a part of a path that is not an object, is a `FAIL` line of `M` naming the file and the key; the
model is not run, and the gate's exit code is 1. Keys these files hold that the gate does not use (the notes)
are not read. And, whatever the files hold, a check that is run and gives no `PASS`, `FAIL` or `NO PASS` line
of its own is failed by a line saying it judged nothing: the gate knows which checks must speak because every
check it runs (all seven, or those `--only` names) must give at least one such line marked with its name
(`spoke()` in `check.py`). `pass_lines.M` is read whole before anything is run
(`LINE_KEYS` in `check.py`): every line the gate uses must be there, each a finite number of the sign and
range it needs (a tolerance above 0, the tolerance's factor at least 1, the control's offset to lose above the
one to hold, its step under a UI, its word a whole number); a key the gate does not know, a key missing, or a
value of another kind is a `FAIL` line naming it, and nothing is run. That file is guarded twice: by the hash
the registry keeps of it, and by this reading. So are `authority.json`, `spec/interface.json` and the
readings. The reading holds the kind of each figure and not that it is the right figure: a line of 0.3 dB
written as 3 dB, or an offset of 900 ppm written as 9000, is read as given. The counts and the verdict come from the gate's own list of results, never from what
is on the screen.

On Linux the gate also closes its own process to other processes of the same user before the model's exists
(`prctl`, `PR_SET_DUMPABLE` 0). This is there because the first
version of this arrangement did not hold: on 2026-12-09, in the image, a model opened `/proc/<the gate>/fd/1`
and wrote a `PASS` line into the gate's output with no mark in front. The counts and the verdict were not
moved, and a line in a kept transcript was forged. A test now makes that attempt inside the image and must see
it refused. The same call keeps another process of the same user from attaching to the gate as a debugger
would. Outside Linux nothing is closed (the tests also run on Windows, where a program may open another of
the same user's): a verdict on a model the lead has not read counts only from a run in the image.

So a model cannot change the checker or a file the checker has still to read, and it cannot put a line into
the gate's output by way of the gate: not by printing, not by the text of an error, not through the gate's own
`/proc` entry (measured refused in the image by the verifier WM7, 2026-12-10). That is as far as the gate goes.
What runs above the gate, and where its output goes, is the one command's to state, not this file's. As it
stands today a model's process can put a line into the output above the gate (WM7 wrote one through the
output of a process above it, and it arrived ahead of the gate's own lines); the gate's last line and its exit
code are not moved by it (in WM7's run, `GATE M: NOT PASSED`, exit code 1), and a gate's verdict is read from
those two. What the gate's own model can still do to a reader of the gate's output is this file's to state: a
model run by a person at a terminal can write to that terminal, and a model that knows the name of the file
the gate's output is saved in can write to that file, as any program of that user can; the gate closes its own
process, not the terminal or the file. Neither has been tried; both are believed to work. What has been tried
is the gate's own `/proc` entry (refused, above) and the output of a process above the gate (WM7's line
arrived). What all this does not stop is under "does not check" below.

Nothing is loaded into the gate's process once a model has run: every module the gate uses is imported at the
top of `check.py` (`ctypes`, by `keep_out()`, before the first child; the codec the printer uses is looked up
there too), and under `-I` neither the tree's top nor `model/gate` is on Python's path, so a module of a
known name written there by a model is never found (WM7 planted ten such names and none was loaded). A test
runs the gate (check 3c, with the passing stub) with Python's import log and holds that no module but `ctypes`
is imported after the gate's first line, with modules of those names planted at both places. It sees the
modules check 3c's path loads; the other checks' paths are held by the imports at the top, not by that test.

The model's process leads a process group of its own, and the whole group is killed (`SIGKILL`) on every way out
of the gate that Python sees: the verdict, each stop by name, an error of any kind (one the gate did not expect
included), an interruption (`KeyboardInterrupt`), and each signal whose default is to end a process and that a
process can catch, which the gate turns into a stop in its own words with no verdict. Since the gate's ninth
round this is done in one place that every way out passes, the `finally` of `guarded()` (`end_groups()` in
`check.py`); until then it was done where a handler of the model's process saw the stop, and the verifier WM8
had a head nested too deeply leave a model's process alive. (The group has been killed since the gate's eighth
round: WM7 had a process the model started live 90 s, 80 s past the gate's verdict, which came at 10 s.) The
ways left are a signal that cannot be caught (`SIGKILL`; `SIGSTOP` stops the gate and does not end it) and the
gate's own process ended where Python cannot see it: killed, or ended by a fault of its own (`SIGSEGV`,
`SIGBUS`, `SIGILL` and `SIGFPE` are left to their default, because one raised by a fault cannot be handled in
Python). The model's group then lives until whatever runs the gate ends it. A process the
model starts and moves out of that group on purpose (a new session, say) is not killed: it outlives the gate
until whatever runs the gate ends it, with the rights of whoever runs the gate; it cannot reach the gate's
process (closed, above) and cannot move the verdict, which has been given, but it can write to the files and
outputs it holds or can open.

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
| `max_steps_per_update` | The most the code may move at one update. In a configuration of the gate's own, null means no limit; the parcel's setting must give a whole number, at least 1 (see "The setting's keys"). Checks 3b and 3c hold the recovered phase to it (see the table of checks). |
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
| 1b | Finds the largest sinusoidal jitter the paper's loop tolerates at a bit error ratio of 1e-10, at each frequency of the paper's Fig. 17. The error ratio is computed from the run's tracking error with the edges' Gaussian jitter put on top analytically. | Within a factor of two of both readings of the figure, at the five points above the paper's bandwidth. Two of the five are markers hidden under other curves, which both readers inferred; the gate says so on those lines. Below the bandwidth: reported. The tone is brought in smoothly, and the count starts after at least two of its periods. |
| 1c | Control. Repeats 1a for the middle setting with the latency doubled. | It must miss 1a's lines. |
| 2 | A check of inputs, not of the model's worth. Offsets of 900, 1000, -1000 and 3000 ppm into the paper's loop. | The integral path stops at 971.7 ppm within 1 percent; below that the trace and the recovered slope both read the offset. At no offset does the trace read past the limit, at any bit time of the run. At every offset, in every window of 4096 words, the recovered phase moves faster than the trace says by no more than 70.8 ppm: the 61 ppm the proportional path can add, and 1 percent of the limit. At 1000 ppm, where the proportional path carries the last 28 ppm, the loop sits at the steady error that takes, found by exact count over a vote, within 15 percent. At 3000 ppm it loses lock and the recovered slope stays within the limit and the proportional path's reach. |
| 3a | The paper's loop with the linear detector, a ramp of 100 ppm per microsecond, at each of the paper's three settings. | Settled error within 10 percent of ramp over (loop gain times frug). |
| 3b | The parcel's own setting, `model/setting.json`, at 5 Gb/s, with the spread of `spec/targets.json`: ramps at the slope limit at the top rate, and a triangle at the bottom rate; then the same with the spread off. Each is run from seeds 101 to 108, a million UI a run, at three levels of random jitter: the incoming signal's alone (the USB receiver test's 2.42 ps, 0.0121 UI), that with the receiver's own allotment added (0.0157 UI, the jitter the budget assumes at the detector), and the paper's 7.5 ps (0.0375 UI). | At the first two levels, on every seed: error repeating with the spread 0.040 UI peak; worst error 0.0578 UI; spread off 0.0356 UI peak to peak; and with the spread off the worst error must fall. At the paper's jitter the same figures are reported and no line is held. The step limit, at all three levels and in every run (the setting must give `max_steps_per_update`, a whole number): over every span of u bit times the sum of the recovered phase's moves from one bit time to the next, each counted whatever its sign (the sum over j from i to i + u - 1 of \|phase_out[j + 1] - phase_out[j]\|, for every i), times `dpc_steps_per_ui`, is at most `max_steps_per_update` plus a millionth of a step, u being `update_ui` (or `word_ui` where that is null). |
| 3c | Control. A rotator allowed one step of 1/64 UI per 20-UI word. | It must hold 500 ppm (worst error under 0.25 UI) and lose 5000 (over 0.5 UI). Between the two it has done neither, and fails. And it must keep to its one step: the step limit as in 3b, with u = 20 UI and a limit of 1, in both runs. |

The setting may not: use a detector other than bang-bang; have more code steps per UI than the rotator in
`spec/targets.json` (64 at 5 Gb/s); use a word that is not a width in `spec/interface.json`; change the code
more often than once per oscillator period (4 UI at 5 Gb/s); have a latency under one word; declare a rotator
that a rotator cannot be (see "The setting's keys": fewer than 2 steps a UI, a step limit of more than a UI at
one change, an update that does not divide the word, a vote that does not divide the word). The last is the lead's reading of PLAN D6, where
the rotator works at the oscillator's frequency.

The gate prints what the setting declares to the rotator and the logic (how often the code changes, the
declared step, the most steps at a change, the latency in nanoseconds), and beside it what the model showed,
read at every bit time of every run of 3b (the spread off and on, at every level of jitter; the line gives the
count of runs): the largest net change of its phase over any span of one update, in UI and in the declared
steps, and whether every change of its phase from one bit time to the next was a whole number of the declared
steps (within `gate_choices.declared_steps_tolerance_steps`, a millionth of a step). Where one was not, the line
says that the model's phase did not move in the declared steps and that what it declares is not what the model
did. (Since 2026-12-10, the lead's decision E5a: the verifier WM5's model ran at 64 steps a UI under a setting
that declared 1, passed 3b, and this line told F4 "1 steps of 1/1 UI". Until the gate's seventh round the line
read only the phase at the start of each update, in the runs with the spread on: the verifier WM6's model, half
a step off the grid for one bit time in every update, was reported as moving in whole steps, and with the
spread off nothing was read. The lead's section D of that round chose between saying "not measured" and
measuring everything; this line measures everything it speaks of.) Whether parcel F4 can make what is declared
is settled at the seam, not here.

Two things about check 3b changed on 2026-12-09, after parcel M's first report, and are the lead's to answer
for. Until then each line was read from one run, from seed 3; parcel M showed that a setting passed or failed
by its seed, because each line is an extreme of a million UI. And until then the second level of jitter was
the paper's 7.5 ps and carried pass lines. No figure of the budget or of a standard that was read asks the
receiver to hold its allotments at that jitter (it is 2.4 times what the budget assumes), so it is reported
now. The first change makes the check harder to pass and the second makes it easier; `authority.json` gives
the reasons under `gate_choices.check_3b`.

A third change, of the same day, came from running eight seeds. The control used to ask that both the worst
error and the repeating part fall with the spread off. With the spread off there is nothing for an error to
repeat with, and that figure reads only the floor of its own measurement: the loop's dither folded into 512
bins, 0.002 to 0.005 UI with the stubs. A loop that follows the triangle well has a repeating error no larger
than that, so the better the loop, the likelier it was to fail its control; the stub with doubled latency
failed it that way on one seed of eight. The control is now on the worst error, and the floor is printed.

A fourth change, of 2026-12-10, is a line added to the gate after results were seen. It is the lead's
decision of 2026-12-10, following a finding of the seam's verifier VD, and it is the owner's to overrule. The
gate handed a model the setting's `max_steps_per_update` and `update_ui` in checks 3b and 3c and never held
the phase that came back to them: "the largest change seen" was only reported, so a model that ignored the
limit passed, and parcel F4 will build what the setting says. Now, wherever the setting given has a limit
(the parcel's setting must have one, since 2026-12-10), the recovered phase may move by no more than that many rotator steps between updates. "Between
updates" is read against the one call, which returns a phase at every bit time and says nothing of where
on the grid the updates fall: over every span of u bit times, u being `update_ui` (or `word_ui` where it is
null), the moves of the phase from one bit time to the next, each counted whatever its sign, may come to no
more than `max_steps_per_update` steps of 1/`dpc_steps_per_ui` UI. A code that changes at most once in any u
bit times makes one move in each such span, wherever its updates fall, and is held to that move; a code that
changes more often is held to the sum of all its moves inside one span, so one that steps up and back down is
not taken for one that stood still. Until the gate's fourth round (2026-12-10) the line read the net move over
the span instead, |phase_out[i + u] - phase_out[i]|, in which a move up and one down cancelled: the verifier
WM3 gave it codes that stepped one or two steps up and down at every bit time in 3b, and one up and ten bit
times later down in every word of 3c, and each passed every line (its finding 4). Each now fails the step
limit and nothing else (the tests hold this), and the fifth control, `stubs/fail_step_dither.py`, is such a
code. The float needs a little room and is given a millionth of a step
(`gate_choices.step_limit_slack_steps`): a phase that is a code divided by the steps per UI is rounded to
about 2^-52 of its size, so each move is off by about 1e-9 of a step for a phase of 1e5 UI at 64 steps a UI,
and the sum of the u moves of a span by u times that (2e-8 of a step for 3c's 20). It is held at every
level of jitter, the paper's too, and in every run of the check (72 in 3b, 2 in 3c): it is the setting's
own word, not a line of the budget. Before it was added, the lead's gate-writer measured that the passing stub and parcel
M's model (at f6b8156, with its own setting) both keep to the limit on 3b's and 3c's stimuli: the largest move
over any update was 2 steps in 3b (limit 2) and 1 step in 3c (limit 1), for both. (That was the net move;
the passing stub's phase is its code over the steps per UI and changes only at its updates, so its sum is the
same, 2 and 1, as its kept run shows. Parcel M's model at f6b8156 was then measured by the sum, on round 4's
gate, in the image on aibox on 2026-12-10, `check.py --only 3b,3c` with its own setting: 14 passed, 0 failed,
and the sum came to 2.000000 steps in 3b and 1.000000 in 3c, at its limits of 2 and 1; the run is in the
ledger of gate M's fourth round.) The control
`stubs/fail_step_limit.py` is the passing stub told to ignore the limit. In 3b, with the passing setting, it
never wanted more than 2 steps at an update either, so this control shows the line only in 3c, where the loop
moves 13 steps in a word it was given one for (and fails 3c's lock line too). The line in 3b is shown by the
tests, with phases written down. What the line does not see: it reads the phase, not the code. A model of a
rotator whose steps are not all 1/`dpc_steps_per_ui` UI (parcel M's model has such an entry, at zero in its
setting; the budget allots 0.03 UI peak to peak to the rotator's nonlinearity) moves its phase by a little
more or less than its code at each change, and is held to the sum of those moves: a code that keeps the limit
fails the line by the excess of its rotator's steps, and a code that steps past the limit by less than the
rotator's shortfall passes. That is for the owner to settle. Nor does it see how often the code changes: a
code that makes two moves of one step inside one update, where the limit is two, passes, though the setting
says the code changes once an update (see "does not check").

## The setting's keys

Since 2026-12-10 (the lead's decision, after the verifier WM4 found that a setting without
`max_steps_per_update` was read as one with no limit), check 3b requires every key of the setting that the
gate or the one call reads, each of its kind (`SETTING_KEYS` in `check.py`): `word_ui` (a whole number of bit
times, at least 1), `update_ui` (null, meaning `word_ui`, or a whole number, at least 1), `latency_words` (a
whole number of words, at least 1: a latency under one word is refused), `dpc_steps_per_ui` (a whole number
of steps a UI, at least 2), `phase_gain` and `freq_gain` (each a finite number above 0),
`freq_limit_steps_per_word` (null, meaning no limit, or a number above 0), `max_steps_per_update` (a whole
number of steps, at least 1; null is no longer "no limit"), `detector` (an object with a `kind`) and
`decimation` (a boxcar, a vote with a whole `group_ui`, or a gain with a finite number above 0). A whole
number is at most 2^53, past which it cannot be tested as a number. And, since 2026-12-10 (the lead's decision
E5b, after the verifier WM5), the rotator keys are held to what a rotator can be: `max_steps_per_update` is at
most `dpc_steps_per_ui` (no more than a UI at one change), `update_ui` divides `word_ui`, and a vote's
`group_ui` divides the word (the lead proposed that it divide the update; a vote over a whole word with the code
moved at every oscillator period would then be refused, and that design is honest, so the word's bound is the
one applied). A key left out, or of the wrong kind, or out of these bounds, is a `FAIL` line
of 3b naming it, and 3b runs nothing; this holds for every value the verifier WM5 tried (strings, null, lists,
true, not-a-number, infinities, whole numbers of 400 digits). A key the gate does not know (parcel M's `lane`)
is not read by the gate and is handed to the model with the rest.

## What the gate rests on in `check.py`

What `check.py` composes from the files' figures, and does not read whole from them, is the lead's reading of
the plan and the budget, and is put here so that it can be argued with:

- Check 3b's worst-error line is half the sum of the peak-to-peak allotments a tracking loop's error is made
  of: one rotator step (`rates.<rate>.receiver.rotator_step_ui`), the tracking error both ways (twice
  `tracking_error_ui_peak`) and the dither (`loop_dither_ui_pp`): 0.5 × (0.01562 + 2 × 0.04 + 0.02) = 0.0578 UI
  at 5 Gb/s.
- Check 3b's line with the spread off is one rotator step and the dither: 0.01562 + 0.02 = 0.0356 UI peak to
  peak.
- Check 3c's loop changes its code once a word, by one step at most (`update_ui` is the line's `word_ui`,
  `max_steps_per_update` is 1, `dpc_steps_per_ui` is 1/`step_ui`): that is the line itself,
  `control_step_per_word` of `spec/targets.json`, a rotator allowed one step of `step_ui` per word, and is
  not a choice of the gate's.

## What this gate does not check

- That the model is a model of OpenPHY's lane. It drives a loop through a small set of parameters. The
  rotator at the oscillator's frequency, the dividers, the transmitter, the channel and the pad are parcel M's
  to model and to test; this gate has no line for them.
- Much, with check 1b. P0a's verifier built eight wrong loops (gains 30 percent off either way, a detector
  with no jitter, the wrong decimator, the latency doubled) and every one passed 1b; only a model that returns
  its input failed it. The seam's verifier then gave it a model with no loop at all, whose clock never moves,
  and that passed all five of 1b's lines too: above a loop's bandwidth the tolerance is set by the jitter and
  the half bit time to the sampling point, with or without a loop. So 1b cannot tell a loop from none. The
  factor of two is the plan's line. It bounds gross error in the jitter and the error-ratio arithmetic. What
  shows there is a loop, and which, is 1a and 2.
- Tolerance below the loop's bandwidth. With the tone brought in smoothly the passing stub gives, of the
  paper's measured figure: 0.39 to 1.02 at 109 kHz, 0.33 to 0.68 at 169 kHz, 0.30 to 0.45 at 251 kHz, 0.29 to
  0.54 at 409 kHz and 0.33 to 0.72 at 556 kHz (each range is over the paper's three settings). Part of an
  earlier gap was the gate's own: the tone began at full slope and the count began less
  than one period later under 125 kHz. Parcel M found that, and the figures at 109 and 169 kHz rose when it
  was put right. The rest is not explained. Parcel M reports that four of the paper's points (the lowest gain
  at 109 and 169 kHz, the middle gain at 169 and 251 kHz) lie above what any loop with the paper's stated gains
  and limit could follow, by 4 to 20 percent; the lead has not checked that arithmetic. Nothing is held below
  the bandwidth.
- A rate of failure, with check 3b. Each of its lines is an extreme of a run of a million UI, held on eight
  seeds. A setting that misses a line once in fifty runs passes here more often than not.
- The setting at the paper's jitter. It is run and reported there; no line is held.
- The receiver under the incoming signal's whole jitter, with check 3b. The two levels at which 3b holds its
  lines are random jitter alone (0.0121 and 0.0157 UI rms). The budget's incoming signal also carries
  bounded jitter, 0.2 UI by USB's receiver test (the gate's code reads no bounded jitter at all: 3b's levels
  are `read.usb_rx_random_jitter_ps_rms` and `rates.5g0.receiver.random_ui_rms`; USB's stimulus is at
  `rates.5g0.by_protocol.USB.incoming` of `spec/targets.json` from the budget's fourth round on, and
  `rates.5g0.incoming` holds the stimulus of the protocol that sets the rate's margin), and a bang-bang detector
  sees that too, as a spread of its edges; the stimulus has none of it. So "2.4 times what the budget assumes"
  compares random jitter with random jitter only, and says less than it seems to about how far the paper's
  7.5 ps is from what the receiver will meet. What the change to reporting at the paper's jitter admits shows
  in the kept run of the doubled-latency stub: with the spread off, its error is outside the line on 7 of 8
  seeds at the paper's jitter and on none at the two levels held. (VD, the seam's verifier, 2026-12-10. The
  stimulus and the lines are the owner's row and are not changed here.)
- A wobble of the frequency trace that stays inside the limit and is shorter than a window of 4096 words, in
  check 2. The window test reads means.
- A model built to deceive. The gate measures what comes back from a phase it gives; a model that recognises
  the gate's stimuli is outside what it can find. The model runs in a process of its own with the rights of
  whoever runs the gate: it is kept from the checker's memory and from its output as far as "How the model is
  run" says and no further, and it is not kept from the files on the disk, from ending the gate's process
  (which gives no verdict), or from anything a user's own program may do on the machine. If the gate is run
  as root, closing the process does not keep another root process out. A verifier of parcel M reads `model/`
  for any reach outside it; that reading, and not this arrangement, is what stands between a model built to
  deceive and a merge.
- Error ratio by counting errors. It is computed from the tracking error and a Gaussian. Jitter that is not
  Gaussian is not in it.
- The setting at any rate but 5 Gb/s, or with a far end that does not spread while the near end does.
- Whether a latency or an update rate can be built.
- How often the code changes, with checks 3b and 3c. The step limit holds the sum of the phase's moves in any
  span of one update; a code that changes more often than once an update and keeps that sum (two moves of
  one step where the limit is two) passes. Nothing holds the code to changing only at its updates.
- The code itself, with the step limit: the line reads the phase. A rotator with uneven steps moves its phase
  by more or less than its code (see the fourth change above).
- A warning's cause. A floating-point warning in a check is a failure of that check, on the reading that only
  a model's numbers can raise one there; a warning raised by the gate's own arithmetic on its own figures
  would fail a model that did nothing wrong (none is known: the passing stub's run raises none). And the
  finite test reads the figures a line judges, not every number on the way to them: trouble that raises no
  warning and leaves those figures finite (an underflow, which is not heard, or a value not finite that a
  step drops, such as one a Python `max` passes over) is not seen.
- A phase that is never on the code grid, with the step limit. A model whose phase slides evenly from one
  code to the next over its update, and so changes at every bit time and stands between codes most of the
  time, passes the line as long as the sum of its moves is inside the limit (the verifier WM4's slewing model
  passed 3c at 1.000000). The gate holds a model whose phase steps on the code grid; it does not hold the
  phase to the grid.
- An honest phase that moves between updates fails the step limit: a rotator that slews, or one whose steps
  are uneven, moves its phase by more or less than its code at each change, and is failed, even where its steps are
  uneven by less than the budget's allotment of 0.03 UI peak to peak to the rotator's nonlinearity (WM4's
  model with 0.4 of a step of nonlinearity failed 3c at 1.039207). Whether the rotator's real steps are
  inside the budget is the matter of the rotator cell's gate, not of this one.
- A trace of one update or less, with the step limit: it has no whole span, and `steps_moved` gives 0 for
  it. No run of the gate's is that short: since the gate's eighth round the reading refuses a run of check 3c
  no longer than its update, and check 3b refuses a setting whose update is not shorter than its runs.
- The setting's own latency and jitter, with check 3b. The model is believed to implement the setting it is
  given; its latency is probed only at the paper's configuration (1a, 1c) and its use of
  `random_jitter_ui_rms` only there and in check 2. A model that drops either at the setting is not seen.
- The bang-bang loop's error under a ramp, against a closed form. Check 3a measures only the linear detector
  with the gain decimator; the lane has neither, and nothing holds its own loop's ramp error to a closed form.
- What happens early in a run, or on another seed, with checks 2 and 3c. Checks 2, 3a and 3c count only the
  second half of each run (`counted_from_share_of_run`; runs of at most 1.5 million UI), and checks 2 and 3c
  use one seed each.
- A model that hangs. There is no timeout: a model that never answers holds the gate forever. Nor is the time
  bounded at a stop: `Child.close()` waits up to 10 s for the model's process to end once its requests are
  closed, at each stop and at the verdict, before it kills it, and then reads what the model printed for up to
  1 s more. WM8 held the gate 100 s with a process the model left behind holding the answer pipe open after the
  model's own process had ended; since the gate's ninth round the gate stops reading that pipe a second after
  the model's process has ended (not measured again in this round with WM8's model).
- A figure of the gate's files far past any the checks were built for. The reading bounds the lengths of runs,
  the halvings and the bins, and the combinations above; it does not bound a gain, an offset, a bit time or a
  tone's size as such: it refuses those that make the gate's own stimulus or closed forms not finite or 0
  (above), but a figure inside them may still make the model's own arithmetic not finite, which stops the gate
  with no verdict (the model's result not finite) or makes the model raise. Nor does it bound the
  time a figure asks for: a sweep of 20 million points, or 1b's runs of 20 million bit times at every step of
  its search, is taken, and would run for days or years. Such a figure is guarded by the registry's hash.
- The rotator the setting declares. The gate does not hold the model to it: a model may run at any steps a UI
  and any step limit, whatever its setting says, and pass 3b. The step line holds the model's moves to the
  declared limit, in the declared steps, and so holds nothing more than the declaration is worth; the report
  to F4 says when the measured changes were not whole declared steps, and does no more. Parcel M's verifier
  is to read the setting against the model's code.
- A closed form, from a time-step model. The gate measures what comes back from the phase it gives; it cannot
  tell a model that steps a loop bit by bit from one that computes the answer in closed form. The plan's row
  asks for a time-step model; parcel M's verifier reads the code.
- A bandwidth above the sweep, in 1c. A model whose bandwidth at the doubled latency lies above the sweep's top
  (4.5 MHz) misses 1a's lines, which is what 1c asks, and is failed in 1c all the same: the gate measured no
  bandwidth, and says so. So is a model whose gain is 3 dB down at every point of the sweep, in 1a and in 1c,
  with words of its own. Which of the two causes is given is read from the highest of the sweep's 18 points (not
  from its first), and not between them.
- A check that judges too little. A check that is run must give at least one line that passes or fails; it is
  not held to give every line it would give with the gate's own files (one offset of check 2 where there are
  four, say, passes). The files' hash, and their reading, are what hold the number of lines.
- A result of another array type. A masked array is refused; any other subclass of numpy's array is taken as its
  values, as `numpy.asarray` gives them.
- What the gate's own tests cannot see. Most of the tests that make one figure not finite make it so inside
  `unread()`, after the check has computed it: a check that changed a figure before handing it to `unread()` is
  seen only where a test drives the check end to end with numbers that make that figure not finite (check 2's
  phase against the trace has one since the gate's seventh round).
- That a pass line is the right figure. `pass_lines.M` is read whole for kind, sign and range, and guarded by
  the registry's hash; a figure of the right kind that is not the budget's is read as given.
- That a figure of `spec/targets.json` is the right one. Its `pass_lines.M` is read whole, and so are
  `authority.json`, `spec/interface.json`'s widths and the readings (since the gate's seventh round), and since
  the gate's ninth round so is every figure of `spec/targets.json` that check 3b and the setting's check read
  (`frame`, `spread`, `rates`, `read`; above), for its kind and range and for what 3b makes of it: a key missing
  or of another kind, or a figure of the right kind that 3b cannot use (a rate of 0, say, which until then
  stopped 3b on a division by 0: the verifier WM8), is a `FAIL` line of `M` naming it, and no model is run. (They
  are refused by name, not stated, because a stop with no verdict on a file of the gate's is what this round
  removes.) The reading does not hold that a figure is the right one (an offset of 900 ppm written as 9000, or a
  spread of 300 kHz written for 30, is read as given); that is guarded by the registry's hash. Nor does it read
  the keys the gate does not use (the notes).
- A phase that stands off the code grid by the same fraction at every bit time, in the report to F4. The report
  reads the changes of the phase from one bit time to the next, so a phase offset from the grid by a constant is
  reported as moving in whole steps; and the largest change it gives is the net change over a span of one
  update, not the sum of the moves inside it (the step line holds that sum).
- Keys of the setting the gate does not know. They are not read by the gate and are handed to the model with
  the rest (parcel M's `lane`); what the model does with them is not seen.
- That the same seed gives the same result. The gate requires it of a model and does not check it.
- Other data. No bits are given: the model is given a transition density (`transition_density`, one fixed
  figure in each configuration the gate gives) and makes its detector's edges from it, so a loop's behaviour
  on another density, or on a long run of one bit with no edges, is not seen.
- The transfer at large signals, or at any configuration but the paper's. Check 1a measures with a tone of
  0.01 UI at 18 frequencies, on the paper's loop only.
- The transfer between the sweep's points. The peaking is read from a parabola through the highest point and its
  two neighbours, and the bandwidth from a straight line, in dB against the logarithm of the frequency, between
  the two points either side of the first 3 dB crossing: a gain that bends otherwise between points is read as
  that parabola or that line. (Stated since the gate's ninth round, after the verifier WM8.)
- Check 1b on another seed. Every run of 1b, at every point and every step of its search, uses one seed
  (`gate_choices.tolerance.seed`).
- The two readings' points by frequency. Check 1b pairs the first point of one reading with the first of the
  other, and so on, runs the model at the mean of each pair's two frequencies, and compares with each reading's
  tolerance; two readings whose points stand at different frequencies are compared at that mean all the same.
- Check 2 between its offsets. It runs the offsets of `gate_choices.offsets_ppm` (four today: 900, 1000, -1000
  and 3000 ppm); what a loop does at an offset between them is not seen.
- Check 3a at another ramp. It runs one ramp (`gate_choices.ramp_ppm_per_us`, 100 ppm per microsecond); the
  closed form is held at that slope only.
- The spread in other shapes, with check 3b. It runs two: a triangle at the spread's lower rate, and ramps at
  the slope limit with flats between at its higher rate. A spread of any other shape is not run, and whether
  the slope limit, read from a log at 10 Gb/s, is the same at 5 Gb/s is not known (`spread.note` of
  `spec/targets.json`).
- Check 3c at its limit. It runs two offsets, 500 ppm to hold and 5000 ppm to lose, either side of the 781.2 ppm
  that one step of 1/64 UI per 20-UI word can follow; the limit itself, and the offsets between the two, are not
  tried.

## The stubs and the kept runs

- `stubs/pass_loop.py` with `stubs/pass_setting.json` must pass. Its run is `controls/pass_loop.txt`.
- `stubs/fail_latency.py` is the same loop with twice the latency it is asked for. It must fail, and its run is
  `controls/fail_latency.txt`: three failures in check 1a (peaking and bandwidth at all three settings), and
  nothing else.
- `stubs/fail_no_saturation.py` is the same loop with its frequency register left free and its reported trace
  clipped at the limit. It must fail, and its run is `controls/fail_no_saturation.txt`: three failures in
  check 2. The first version of check 2 passed it; P0a's verifier found that.
- `stubs/fail_step_limit.py` is the same loop, ignoring the most its code may move at one update. It must
  fail, and its run, `controls/fail_step_limit.txt`, is of check 3c alone (`--only 3c`, a few seconds): the
  lock line at 5000 ppm and the step limit fail there. With the passing setting it moves no more than 2 steps
  at an update in check 3b anyway, so a run of 3b would show nothing of it (see the fourth change above).
- `stubs/fail_step_dither.py` is the same loop, whose code also steps one up a quarter of the way into every
  update and back down three quarters of the way, so that its net move over any update is the passing stub's
  and the sum of its moves is two steps more. It passed round 3's gate, which held the net move. It must fail,
  and its run, `controls/fail_step_dither.txt`, is of check 3c alone (`--only 3c`): there both lock lines pass
  and the step limit fails, with 3 steps in a word given 1. In check 3b its step of dither lies outside the
  line with the spread off, so a run of 3b would not show the step limit alone.

The kept runs were made in the image on aibox on 2026-12-10 (the machine and the time are in the ledger of
the round that made them, since the kept file is compared line for line with what the gate prints).

`tests/breaks_gate_m.py` makes deliberate breaks of `check.py` (and of itself), one at a time on a copy, and
says for each which of the tests in `tests/test_gate_m.py` catch it. A break is caught only when a test that
passed on the unbroken copy fails or errs, by name, on the broken one, and the line says which did which; a
break caught by no test's own assertion (only by errors, or by failures a test made of an error it caught, which
such a test marks and the harness tells as "turned") is printed as caught only by an error, and is no success. If
the unbroken copy does not pass, the harness names the tests that did not, with the first line of each, and
stops; a run in which no break was chosen, or one was not applied, is no success. It runs in the image on
aibox, two breaks at a time, for over an hour, and is run by hand when the checker or its tests change; every
break in it must be caught. The tests hold the harness too, on a small made-up checker.

The runs are repeated by `python -I gates/run --controls`, which also fails if a kept run is no longer what
the gate prints (the time taken and the Python version aside), or if a stub stops before the gate's verdict.
