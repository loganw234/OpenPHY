# Parcel D: the adapter skeleton (8b/10b, comma aligner, pattern generator and checker)

Plain Verilog-2001, synchronous active-high reset, no `include`. The five modules the gate names, each in a file of
its name, and two helper modules:

| File | What it is |
|---|---|
| `enc8b10b.v` | 8b/10b encoder, combinational: `enc6b` and `enc4b` and the disparity rule. Control symbols: K28.0 to K28.7, K23.7, K27.7, K29.7, K30.7; any other data with `k` = 1 sets `k_err`. |
| `dec8b10b.v` | Decoder, combinational. Finds the 6b and 4b groups by comparing with the sub-blocks' words at both disparities, then encodes the symbol again at each disparity: a word is valid at a disparity exactly when the encoding is the word. |
| `enc6b.v`, `enc4b.v` | The 5b/6b and 3b/4b sub-blocks (one word per group for RD-, the RD+ word is its complement for the groups that are not balanced, D7, D.x.3 and every control 3b/4b group). Helpers of both. |
| `comma_align.v` | Aligner, W = 10, 20, 40. |
| `prbs_gen.v`, `prbs_chk.v` | PRBS7 and PRBS31 generator and checker at W = 10, 20, 40. |

**The coding is sub-block logic, not a table of whole words.** The only tables are the two small sub-block tables
(six- and four-bit constants, which N1 never counts). Nothing in `rtl/` is made by a script. N1's counts as the gate
printed them: `0 data words among sized ten-bit literals (line 16), 0 control words among them, 1 words among
literals of every form`. The widths report is in the gate's output (run `rtl/gate/check.py --only N`); the widest
literal is 32 bits and no width other than 1, 3, 4, 5, 6 and 32 occurs 16 or more times.

**Which sense the patterns have:** not inverted (the gate's choice): the register is all ones after reset, the
PRBS31 pattern holds a run of 31 ones in its period (the history) and its first bit is 0. ITU-T O.150's 2^31-1
signal is the inverted one. This module does not settle which sense an adapter sends (an open question for the owner):
an adapter that wants the other sense inverts the word between generator and line and again before the checker.

## Behaviour that the gate does not hold, and what each module does

- **comma_align.** The comma is `0011111` or `1100000`, first bit first. The first comma found sets the grid (its
  first bit's position modulo 10). If its last bit is in word t, `aligned` is 1 from cycle t+2 (the README's line is
  t+4) and stays 1 until reset; before that it is 0. `dout` is a window of W bits starting on the grid; the first
  window begins in word t, and measured from cycle t+2 the lag of the first window is 1 or 2 words behind the line
  (`INFO` lines of `tb/run_tests.py`); consecutive windows follow. Before `aligned` is 1, `dout` is a window taken at
  offset 0 and means nothing. The first window starts at bit `c mod 10` of word t (a bit position on the grid), so at W of
  20 or 40 the comma's code word is at no fixed place in `dout`: it is wherever the grid puts it.
  Not held by the gate and decided here: a comma is looked for only after the first word (none on the first word's
  tail); a second comma at another offset after the lock does nothing (no re-alignment); there is no loss of lock;
  reset (one clock or more) clears the lock and the line is looked at again from the next clock, din during reset is
  ignored; K28.7: the aligner locks on the first comma pattern whatever symbol it is, and when the line is cut
  inside a K28.7 the pattern at its tail can be the first one and the grid is then wrong (measured: 1 of 40, 1 of 80
  and 6 of 160 lines with K28.7 in them, `align.k28_7_W*`); an x on din is not defined and not tested.
- **prbs_chk.** It takes the first SEED words after reset as the pattern's history (SEED = ceil(ORDER/W): W 10, 20,
  40 at ORDER 7: 1, 1, 1 words; at ORDER 31: 4, 2, 1 words), does not check them, then runs its own copy of the
  pattern from that history (it never predicts from a received bit): one flipped bit counts once, a burst of k
  adjacent bits counts k at any length (7, 31, 32 and longer than the order are tested). `synced` is 1 from cycle
  SEED (4 at most, the line is 8) and stays 1; `err_count` counts every received bit that differs, from word SEED
  on (a bit in the seed is never checked), saturating at 2^32-1 (not wrapping). Costs and limits: an error among
  the last ORDER bits of the seed locks the checker to a wrong pattern (count then rises at about half the bits),
  an error earlier in the seed words is dropped (W=40, ORDER 7: the first 33 bits of word 0); a slip of the line is not
  followed (count rises, `synced` stays 1); only reset locks again. The pattern may start anywhere (tested from random
  histories).
- **prbs_gen.** `dout` is a function of the register only; in reset it is the first word.
- **dec8b10b.** When `disp_err` is 1, `rd_next` is the disparity after the word counted from its ones (`rd` kept if
  five ones, else flipped); when `code_err` is 1, `data`, `k`, `rd_next` are 0 or 1 values of no meaning.
- **enc8b10b.** When `k_err` is 1, `code` and `rd_next` are those the data group with the control column's 3b/4b
  group gives: defined, no meaning.
- **A reset not held for two edges, a second clock, an asynchronous reset, an x or z on an input:** one-clock resets
  are tested (aligner, checker); the rest is not given and not tested.

The two timing lines cost nothing worth the name: the aligner would need no logic fewer at 4 words than at 2 (it
has one register stage for the offset and one for `dout`); the checker's `synced` follows from needing ORDER bits.

## How to run the tests

From the root of the worktree, in the image on aibox (each start through the project's start gate):

    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tb/run_tests.py            # the source
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tb/run_tests.py --net      # the netlist Yosys writes
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tb/breaks.py               # the breaks

`--only ref,codec,stream,align,gen,chk,sat,cells` picks groups. A run ends with `TESTS: ALL PASSED` or `NOT PASSED`.
Measured on aibox 2026-12-14: 86 tests on the source in 74 s (load average 2.2 to 2.9 beside other work) and 103 on
the netlist in 183 s; the whole gate (`rtl/gate/check.py`) 184 s.

## The tests (each walks the cases written out here)

All tests judge against `tb/ref8b10b.py` (a second source: 5b/6b and 3b/4b tables with both columns written out in
full, from the published tables, not read from the gate's files) or against a bit-serial reference of the pattern
(`prbs_bits` in `tb/run_tests.py`). **A slip shared with the second source is possible:** the author wrote it and the
modules from the same memory of the standard, and one slip was in fact shared (K28.3's 3b/4b group: the gate's
table found it, not the second source). The gate's table is the arbiter.

| Test | Cases | Holds |
|---|---|---|
| `ref.second_source_is_a_code`, `ref.prbs_senses` | all 268 symbols at both disparities; PRBS7 period 127, 64 ones, runs 7 and 6; PRBS31 first bit 0, no run of 31 in 2000 bits | the second source against itself |
| `codec.encoder_all_1024_inputs` | every data byte at k 0 and 1 at RD- and RD+ | code, `rd_next`, `k_err` |
| `codec.decoder_all_2048_inputs` | every ten-bit word at both disparities | both flags, data, k, `rd_next` where judged |
| `codec.decoder_rd_next_is_defined_when_it_flags` | the 2048 words | `rd_next` of a `disp_err` word, 0/1 values |
| `codec.encoder_when_k_err_is_defined` | the 488 invalid control inputs | 0/1 outputs |
| `codec.stream_120000_symbols` | one in six control; 200 K28.5, 200 K28.7, 100 K23.7, the twelve controls five times, D.x.7 for every x eight times | encoder, decoder, rd tracked, running sum at most 3, run at most 5 |
| `align.sweep_k28_5_W*`, `align.sweep_k28_1_W*` | W of 10, 20, 40; start disparity 0 and 1; 0 to 2W/10+1 data symbols before the comma; cuts 0 to 10 times that count plus 9 bits (first comma at every bit 0 to 2W+9, K28.5 and K28.1): 200, 420 and 1100 runs per W | `aligned` 0 before the comma's word, 1 from 4 words after, never falls; `dout` consecutive windows on the grid, causal |
| `align.no_comma_W*` | cuts 0 to 2W-1, both disparities, data and non-comma controls K28.0, K28.2, K28.3, K28.4, K28.6, K23.7, K27.7, K29.7, K30.7; a K28.0/K28.6 line at W cuts | `aligned` stays 0 |
| `align.k28_7_W*` | K28.7 three times in the line, cuts 0 to 2W-1 | same judgement; counts locks off the code word start |
| `align.second_comma_after_a_slip_is_ignored_W*` | slips of 1 to 9 bits, with 0 and 3 symbols before the first comma | no re-alignment |
| `align.reset_between_lines_W*` | 24 lines with a reset of 1 or 2 cycles with a comma word on din, followed by comma-less lines | relock; reset clears; din in reset ignored |
| `gen.pattern_and_reset_W*_PRBS*` | W 10, 20, 40 at ORDER 7 (4000 cycles) and 31 (30000), a reset mid-run, a reset of 3 cycles, and a single-cycle reset | every word; the first word in reset |
| `chk.clean`, `chk.mid_pattern_start` | 3000 and 20000 words from all ones; 7 starts from random histories | count 0, `synced` exactly at SEED |
| `chk.single` | an error at every bit of the first checked word; at the last bit of word k and the first of k+1 for k in SEED, SEED+1, SEED+2, 9, 17, 31 | exact count, every cycle |
| `chk.burst` | lengths 1, 2, 3, 6, 7, 8, 9, 15, 27, 28, 30, 31, 32, 33, 39, 40, 41, 63, 64, 65, 80, 100, 127, 200 at the first checked bit, 3 bits in, across a word end, at a word start | exactly L |
| `chk.spacing` | two errors 1 to 90 bits apart; 30 errors every 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 20, 27, 28, 29, 30, 31, 32, 33, 56, 59, 62, 63 bits | exact count every cycle |
| `chk.random` | density 0.001, 0.01, 0.1, 0.5, 0.9, two runs each, 1500 words; every checked bit flipped | exact count every cycle |
| `chk.reset_clears_count_and_synced` | 12 runs with errors, resets of 2 then of 1 cycle with garbage on din; a reset in mid-run restarting from the middle of the pattern | count and `synced` cleared |
| `chk.error_in_the_seed` | an error at every bit of the seed words | positions before the last ORDER bits change nothing; positions within them give 50 or more in 300 words (the stated limit) |
| `chk.slip_is_not_followed` | one extra bit at word 200 | `synced` stays 1, count keeps rising (the stated limit) |
| `sat.counter_saturates_at_2_32_minus_1` | source only: counter set to 2^32-16, 5 errors, 10 errors to the top, 10 over the top | 4294967285 + 5, then 4294967295 and held |
| `cells.yosys_size_*` | the 17 configurations plus the two coding blocks | cell counts, printed |

Run on the netlist (`--net`) every test above but `sat` is judged again (the test sets the counter by its
hierarchical name, which the netlist does not keep).

## What nothing checks

- A count above 2^32 other than by setting the counter in the source (the `sat` test): no 2^32 errors are simulated.
- An x or z on any input; a second clock; an asynchronous reset; a reset held for no edge.
- Whether the netlist of another synthesis tool agrees; timing.
- The second source and the modules share one author's memory of the published tables (see above).
- That the `chk.error_in_the_seed` and slip behaviours are what an adapter wants: they are stated, not judged.
- A re-alignment on a second comma, loss of lock: not provided.

## Breaks (a test that cannot fail is not a test)

`tb/breaks.py` copies the sources, damages one, runs the tests of the groups that should notice, and counts a catch
only where a test that passed on the unbroken sources fails by its own assertion. On aibox 2026-12-14: **31 caught of
32 tried** (run 1 and a re-run of B24). B24 (the count wraps at 2^32) was first NOT caught: the test's own
errors reached exactly 2^32-1 and no further, mended in `t_sat.v`, then caught by `sat.counter_saturates_at_2_32_minus_1`.
**B12** (the decoder's check against an invalid symbol's encoding left out of `ok0`) is not caught and is
**equivalent**: the decoder never offers `k` with a symbol the encoder refuses, so `k_err` is never 1 there. The 32 breaks
are listed in `tb/breaks.py` with what each is (encoder and decoder 12, aligner 7, generator 3, checker 10).
