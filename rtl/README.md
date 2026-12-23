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
(six- and four-bit constants, which N1 never counts). No file of the parcel's code (the seven `.v` files directly in
`rtl/`, and `tb/`) is made by a script. This README's figures were written into it from the runs' output by scripts
of this round's writer, PD2 (`rows.py`, `btable.py` and `fill.py`, by its report; not in the tree). The files of
`rtl/gate/` are the gate's, and some of them are made by its scripts. N1's counts as the gate printed them on commit 32154db (run F1 of this round's writer, PD2): `0 data words among sized ten-bit literals (line 16), 0 control words among them, 1 words among literals of every form`. The one literal
that equals a code word is `comma_align.v:32` `7'b1111100`, the comma pattern, whose value 124 is K28.7's RD- word
read with bit 0 first (`ref.code_words_among_literals` prints every such literal of the sources, comments left out,
against the second source's words in either bit order; no literal of the sources is a code word read bit 9 first, so
that half of the comparison has matched nothing in any run, and no test gives it one). The widths report is in the
gate's output (run `rtl/gate/check.py --only N`): the widest literal of every source is 32 bits, and the widths that occur 16 or more times in a source are 1, 3, 4, 5, 6 and 32 bits.

**Which sense the patterns have:** not inverted (the gate's choice): the register is all ones after reset, the
PRBS31 pattern holds a run of 31 ones in its period (the history) and its first bit is 0. The gate's README ("The two
patterns", from one reading of ITU-T O.150 by an agent of the lead's) says O.150's 2^31-1 signal is the inverted one;
no file of the parcel's shows it. These modules do not settle which sense an adapter sends (an open question for the
owner): an adapter that wants the other sense inverts the word between generator and line and again before the
checker.

## Behaviour, and what each module does where the gate does not look

Cycle numbers are those of the samples taken just before each rising edge, the first cycle after reset being 0, as
in the gate's README. Each statement below names the test that holds it, or says that nothing does.

Where gate D does not drive (its README, `rtl/gate/README.md:567-568` and :733-734, and the verifier WPD2's reading
of its testbenches): it gives the checker and the generator no reset of one clock and none in mid-run; it puts no
error in the checker's words 0 to 15; it never holds a line at a value, slips it or starts the pattern in
mid-sequence; it gives no burst over 8 bits; it judges the checker's count only at the end of each scenario; it never
reaches the checker's branch for first ORDER bits that are all zeros. What the parcel's own tests give of these is
said below.

- **comma_align.** The comma is `0011111` or `1100000`, first bit first. Let c be the first bit of the first comma
  on the line and t_c the word that holds its last bit (the gate's terms). `aligned` is 0 up to cycle t_c + 1 and 1
  from cycle t_c + 2 on, until reset (the gate's line is t_c + 4). From cycle t_c + 2, `dout` is the window of W
  bits that starts at bit W*t_c + (c mod 10) of the line, and each cycle after it the next window: the first window
  starts in word t_c, on the grid, and lags the line by two words when c mod 10 is 0 and by one word otherwise.
  Before cycle t_c + 2, `dout` is the word of two cycles before (0 at cycles 0 and 1): the window at offset 0, which
  means nothing. At W of 20 or 40 the comma's code word is at no fixed place in `dout`: it is wherever the grid puts
  it. All of this is held cycle by cycle in every aligner test (`judge_align` in `tb/run_tests.py`).
  Not held by the gate and decided here, each held by the test named: on the first word after reset a comma is
  looked for inside that word only, since the six bits before it are reset zeros and not the line (the sweeps, which
  put the first comma at every bit 0 to 2W+9); a second comma at another offset after the lock does nothing: no
  re-alignment, no loss of lock (`align.second_comma_after_a_slip_is_ignored_W*`); reset, of one clock or more,
  clears the lock and the line is looked at again from the next clock, and `din` during reset is ignored
  (`align.reset_between_lines_W*`); K28.7: the aligner locks on the first comma pattern whatever symbol it is, and
  when the line is cut inside a K28.7 the pattern at its tail can be the first one and the grid is then wrong
  (measured: 1 of 40, 1 of 80 and 6 of 160 lines with K28.7 in them at W 10, 20, 40, `align.k28_7_W*`). An x on `din` is not defined and not tested.
- **prbs_chk.** It locks to the pattern from the first ORDER bits it receives after reset, as the gate's README
  says. They are in the first SEED words, SEED = ceil(ORDER/W): at W 10, 20, 40, 1, 1, 1 words at ORDER 7 and 4, 2,
  1 words at ORDER 31. The other bits of the seed words are not checked: the checker runs the pattern on from the
  first ORDER bits by its own recurrence to the end of the seed words, and from then on runs its own copy (it never
  predicts from a received bit): one flipped bit counts once, a burst of k adjacent bits counts k at any length (7,
  31, 32 and longer than the order are tested). First ORDER bits that are all zeros are no state of the pattern
  (which never holds ORDER zeros in a row): the checker does not lock on them and takes the next SEED words as the
  seed in the same way. `synced` is 1 from cycle SEED (4 at most; the gate's line is 8) when the first ORDER bits
  are not all zeros, else from the end of the first block of SEED words whose first ORDER bits are not; it stays 1
  until reset. `err_count` counts every received bit that differs from the pattern, from the first word after the
  seed words it locked on, saturating at 2^32-1 (not wrapping). Held by `chk.clean`, `chk.mid_pattern_start`,
  `chk.single`, `chk.burst`, `chk.spacing`, `chk.random` and `chk.reset_clears_count_and_synced` (every cycle's
  count and `synced` against the errors put in), and `sat.counter_saturates_at_2_32_minus_1`.
  Costs and limits, each held by the test named but the fourth, which no test holds (the seed and stuck-line tests
  also hold every cycle against this paragraph's rule bit by bit):
  - an error among the first ORDER bits locks the checker to a wrong pattern and the count then rises, by 0.50 of the bits checked over 300 words at PRBS7 and by 0.31, 0.36 to 0.37 and 0.41 at PRBS31 (W 10, 20, 40)
    (`chk.error_in_the_seed_*`, which needs 50 or more); the one exception is a
    flip that makes those bits all zeros (at PRBS7 from the generator's reset, the first seven bits are 0000001, so
    the flip of bit 6), after which the checker locks on the next SEED words;
  - an error in the other bits of the seed words is not seen: bits 7 to 9, 7 to 19 and 7 to 39 at PRBS7 (W 10, 20, 40), bits 31 to 39 at PRBS31 (`chk.error_in_the_seed_*`);
  - a line stuck at zero never sets `synced`; a line of zeros for some words and then the pattern locks on the
    first block of SEED words whose first ORDER bits are not all zeros; a line stuck at one locks at cycle SEED (ORDER
    ones are a state of the pattern) and counts about half the bits (0.50 to 0.54 of the bits checked over 300 words); a line that goes to zero after the
    lock counts every one the pattern would have sent (`chk.stuck_lines_*`);
  - a line of zeros that ends inside the first ORDER bits of a block of SEED words, followed by the pattern taken up
    in mid-sequence, locks the checker on a block that holds both line zeros and pattern bits: a history that the
    pattern does not then follow, so `err_count` rises with no error put in, and `synced` is 1. No test gives such a
    line (`chk.stuck_lines_*` takes the pattern up from the generator's reset, whose own first 6 or 28 bits are zeros
    and make the block all zeros), nor does gate D. The verifier WPD2's own testbench (its E6, on the source and the
    netlist, three histories at each count, 1 to 30 zero bits at W 10 PRBS7 and up to 120 elsewhere) gave a count
    above 0 at these numbers of zero bits: W 10 PRBS7 1-6, 11-16, 21-26; W 20 PRBS7 1-6, 21-26, 41-45; W 40 PRBS7
    1-6, 41-46, 81-86; W 10 PRBS31 2-29, 41-70, 81-110; W 20 PRBS31 1-30, 41-70, 82-110; W 40 PRBS31 1-29, 41-70,
    81-109;
  - a slip of the line is not followed: `synced` stays 1 and the count rises (by 0.50 of the bits checked over the 199 words after a slip at word 200 at PRBS7, and by 0.40, 0.44 and 0.46 at PRBS31, W 10, 20, 40;
    `chk.slip_is_not_followed_*`, which needs more than 50W); only reset locks again.
  The pattern may start anywhere: six random histories and one from all ones (`chk.mid_pattern_start_*`).
- **prbs_gen.** `dout` is a function of the register only, so it changes only at a clock edge. From a reset's second
  cycle on it is the first word; in the sample of a reset's first cycle it is the word that would have come next
  (the reset acts at the edge that ends that cycle). Both are held by `gen.pattern_and_reset_*`.
- **dec8b10b.** When `disp_err` is 1, `rd_next` is the disparity after the word counted from its ones (`rd` kept if
  five ones, else flipped), held by `codec.decoder_rd_next_is_defined_when_it_flags`; when `code_err` is 1, `data`,
  `k`, `rd_next` are defined values of no meaning (held: no x or z, `codec.decoder_all_2048_inputs`).
- **enc8b10b.** When `k_err` is 1, `code` and `rd_next` are those the data symbol's 6b group (D.x at `rd`) with the
  control column's 3b/4b group (K.x.y at the disparity after the 6b group) gives: defined, no meaning. Held for all
  488 such inputs by `codec.encoder_when_k_err_is_defined` against `ref8b10b.encode_kerr`.
- **Reset.** Resets of one clock and of more are tested for the aligner, the generator and the checker. From a
  reset's second cycle on, the aligner gives `aligned` 0 and `dout` 0 and the checker `err_count` 0 and `synced` 0,
  held at every such cycle of every aligner and checker test. In the sample of a reset's first cycle they show what
  the edge before it made (the reset acts at the edge that ends that cycle): judged by no test for these two.
- **Not given and not tested:** a reset held for no edge, a second clock, an asynchronous reset, an x or z on an
  input.

The two timing lines cost nothing worth the name: the aligner would need no logic fewer at 4 words than at 2 (it has
one register stage for the offset and one for `dout`); the checker's `synced` follows from needing ORDER bits.

## How to run the tests

From the root of the worktree, in the image on aibox (each start through the project's start gate):

    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tb/run_tests.py            # the source
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tb/run_tests.py --net      # the netlist Yosys writes
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tb/breaks.py               # the breaks (--net: on the netlist)

`--only ref,codec,stream,align,gen,chk,sat,cells` picks groups. The first two lines of a run say when, on what and
the load; every other line begins PASS, FAIL (a test's own assertion), ERROR (a test that could not be run or
judged), SKIP (a test not run in this mode: `sat` with `--net`) or INFO (a measured figure or a report, judged by
nothing), but the two summary lines at the end, the last of which is `TESTS: ALL PASSED` or `NOT PASSED`. A run with
a FAIL or an ERROR exits 1; `--only` with an unknown group prints the groups and exits 2, running nothing
(`tb/run_tests.py:1082`).
Measured on aibox on commit 32154db: 92 tests on the source in 105 s (`92 passed, 0 failed, 0 errors, 0 not run in this mode (SKIP)`, load average 3.86 at its start) and 91 on the netlist, `sat` SKIP, in 212 s (load 4.43); the gate (`rtl/gate/check.py`) `67 passed, 0 failed, 5 reports in 212 s`, `GATE D: PASSED`. All three in run F1 of this round's writer (PD2), beside its breaks run on the source.

## The tests (each walks the cases written out here)

The tests of the coding judge against `tb/ref8b10b.py` (a second source: 5b/6b and 3b/4b tables with both columns
written out in full, not read from the gate's files); those of the aligner judge against the line they were given;
those of the generator and checker against a bit-serial reference of the pattern (`prbs_bits` in
`tb/run_tests.py`). `sat` judges against constants written in the test. **A slip shared with the second source is
possible:** the parcel's first writer wrote it and the modules from its own knowledge of the code, and by that
writer's account (its ledger, not a file of the tree) one slip was in fact shared, K28.3's 3b/4b group, which the
gate's table found and the second source did not; no earlier `ref8b10b.py` is kept. The gate's table is the arbiter.
Who wrote the tests' other rules no file says; by the history: `prbs_bits` the first writer, PD (247eb24); `expected`,
`judge_align` and the rule of `rd_next` in `codec.decoder_rd_next_is_defined_when_it_flags` PD, changed by this
round's writer PD2 (32154db); `chk_rule` and `ref8b10b.encode_kerr` PD2. From what each was worked no file says
either: `encode_kerr` is the module's value as this README states it ("A choice of the module's, not the
standard's", its docstring), the `rd_next` rule is the decoder's own (`rd` kept at five ones, else flipped), and
`chk_rule` and `judge_align` are the checker's and the aligner's rules written again in Python, so a consequence of a
rule that its writer did not foresee passes both module and test (the checker's line of zeros ending inside a seed
block, above, is one).

| Test | Cases | Holds |
|---|---|---|
| `ref.second_source_is_a_code` | the 268 symbols of the second source at RD- and RD+; the 244 bytes that are no control symbol, at k 1 | each word has 4, 5 or 6 ones, the disparity rule, no word twice in a column, 536 words; `k_err` for the 244 |
| `ref.prbs_senses` | PRBS7, three periods; PRBS31, 4000 bits from the register of ones | PRBS7 period 127, 64 ones, longest runs 7 ones and 6 zeros; PRBS31 first bit 0, no run of 31 in the first 2000 bits |
| `ref.code_words_among_literals` | every literal of the seven sources, comments left out | nothing: a report (INFO), the literals equal to a code word |
| `codec.encoder_all_1024_inputs` | every byte at k 0 and 1, at RD- and RD+ | `code`, `rd_next` and `k_err` where `k_err` is 0; `k_err` where it is 1 |
| `codec.decoder_all_2048_inputs` | every ten-bit word at both disparities | both flags, never both 1; `data`, `k` where `code_err` is 0; `rd_next` where neither flag is 1; no x or z on any output |
| `codec.decoder_rd_next_is_defined_when_it_flags` | the 2048 words | `rd_next` of each `disp_err` word, from its ones |
| `codec.encoder_when_k_err_is_defined` | the 488 inputs with `k_err` 1 (244 bytes, both disparities) | `k_err`, `code`, `rd_next` against `ref8b10b.encode_kerr` |
| `codec.stream_120000_symbols` | 200 K28.5, 200 K28.7, 100 K23.7; the twelve controls in a row five times; D0.7 to D31.7 in order eight times; K28.0, K28.5, K28.7 in turn 100 times; then random to 120000 symbols, one in six a control | encoder and decoder word by word, rd tracked through both, running sum at most 3, run at most 5 |
| `align.sweep_k28_5_W*`, `align.sweep_k28_1_W*` | W of 10, 20, 40; start disparity 0 and 1; 0 to 2W/10+1 random symbols before the comma (each a non-comma control with chance 1 in 5, else data); cuts 0 to 10 times that count plus 9 bits: 200, 420 and 1100 runs per W and comma, the first comma at 84, 126 and 193 different bits for K28.5 and 87, 135 and 199 for K28.1 at W 10, 20, 40, every bit 0 to 2W+9 among them (INFO) | `aligned` 0 up to t_c + 1, 1 from t_c + 2, never falls; `dout` the word of two cycles before until then, then the windows from bit W*t_c + (c mod 10) |
| `align.no_comma_W*` | cuts 0 to 2W-1 of 60 symbols at both disparities, data and the non-comma controls K28.0, K28.2, K28.3, K28.4, K28.6, K23.7, K27.7, K29.7, K30.7; a K28.0/K28.6 line at W cuts | `aligned` stays 0; `dout` the word of two cycles before |
| `align.k28_7_W*` | cuts 0 to 2W-1, both disparities, a line whose comma symbol is K28.7 every 8 to 24 symbols, with 0 to 3 symbols before the first and K28.7 put at up to 3 more random places (three draws of a place, which may repeat, fall on a K28.7 already there, or fall past the line's end) | the same judgement as the sweeps; counts locks off a code word start (INFO) |
| `align.second_comma_after_a_slip_is_ignored_W*` | slips of 1 to 9 bits, with 0 and 3 symbols before the first comma | the same judgement over the whole line: no re-alignment |
| `align.reset_between_lines_W*` | 24 locking lines with a reset of 1 and 2 cycles in turn and 24 comma-less lines with resets of 1, 1, 2, 2 cycles in turn, a comma word on `din` in reset; then 24 locking lines each after a reset of 1 cycle, every second one on a grid other than the one before | the same judgement after each reset; `aligned` 0 and `dout` 0 from each reset's second cycle |
| `gen.pattern_and_reset_W*_PRBS*` | W 10, 20, 40 at ORDER 7 (4000 cycles) and 31 (30000): a reset of 2 cycles at the start, one of 1 cycle at word 1234 (ORDER 7) or 12345 (ORDER 31), one of 3 cycles, 50 words, one of 1 cycle, 50 words | every word; the first word from a reset's second cycle; the word that would have come in a reset's first cycle |
| `chk.clean_*`, `chk.mid_pattern_start_*` | 3000 (ORDER 7) and 20000 (ORDER 31) words from all ones; six random histories and one from all ones, SEED + 40 words each | count 0, `synced` exactly at SEED |
| `chk.single_*` | an error at each bit of the first checked word; at the last bit of word k and the first of word k+1 for k in SEED, SEED+1, SEED+2, 9, 17, 31 | exact count, every cycle |
| `chk.burst_*` | lengths 1, 2, 3, 6, 7, 8, 9, 15, 27, 28, 30, 31, 32, 33, 39, 40, 41, 63, 64, 65, 80, 100, 127, 200, at the first checked bit, 3 bits in, from the last bit of a word (across the word end, but L 1 at it) and at a word start | exactly L, every cycle |
| `chk.spacing_*` | two errors 1 to 90 bits apart; 30 errors every 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 20, 27, 28, 29, 30, 31, 32, 33, 56, 59, 62, 63 bits | exact count, every cycle |
| `chk.random_*` | density 0.001, 0.01, 0.1, 0.5, 0.9, two runs each, 1500 words; one run of 300 words with every bit flipped from the first checked bit | exact count, every cycle |
| `chk.reset_clears_count_and_synced_*` | 12 runs of 1 to 12 drawn error places, a place drawn twice flipped once (the lead's working of the same draws: at W 10 PRBS31 the runs hold 1 to 10, 10, 11 errors, at W 20 PRBS31 1 to 8, 8, 10, 11, 12, elsewhere 1 to 12), played twice, every reset of 2 cycles and then every reset of 1 cycle, random words on `din` in reset; a reset of 2 cycles in mid-run, the line going on from the middle of the pattern | count and `synced` from 0 after each reset, every cycle; 0 and 0 from each reset's second cycle |
| `chk.error_in_the_seed_*` | one error at each bit of the seed words, 300 words each | every cycle against the rule; each run as its case says (above) |
| `chk.stuck_lines_*` | 300 words of zeros; 1 to 2*SEED+1 words of zeros then the pattern; 300 words of ones; the pattern then zeros from word 100 | every cycle against the rule; `synced` never on zeros; locks at z + SEED after z words of zeros when z is a multiple of SEED; ones lock at SEED and count; the count after word 100 is the pattern's ones |
| `chk.slip_is_not_followed_*` | one extra bit at word 200 of 400 | `synced` unchanged, count 0 up to word 200 and more than 50W at the end, never falling |
| `sat.counter_saturates_at_2_32_minus_1` | source only (SKIP with `--net`), the generator feeding the checker at W 10, ORDER 7: the counter set to 2^32-16 by its hierarchical name in cycle 20, 5 bit errors in the word of cycle 30, 10 in that of 40 (to the top), 10 in that of 50 (over the top) | 0 at cycle 19; 4294967280 at 20, 21 and 30; 4294967285 at 31; 4294967295 at 41 and at every cycle to 59 |
| `cells.yosys_size_*` | `--net` only: the two coding blocks, the aligner at W 10, 20, 40, the generator and the checker at the six (W, ORDER) | nothing: a report (INFO) of the cells and flip-flops of each netlist; ERROR if Yosys fails |

Run on the netlist (`--net`), every test of codec, stream, align, gen and chk is judged again on the netlist; the
tests of ref use no module and are the same; `sat` is SKIP (it sets the counter by its hierarchical name, which the
netlist does not keep); the cells reports run only there.

## What nothing checks

- A count above 2^32 other than by setting the counter in the source (the `sat` test): no 2^32 errors are simulated,
  and the netlist's saturation is held by no test (`sat` is SKIP there, so B24 is not run with `--net`).
- An x or z on any input; a second clock; an asynchronous reset; a reset held for no edge; the aligner's and the
  checker's outputs in the sample of a reset's first cycle.
- The parameter defaults (W = 10, ORDER = 7): every testbench gives W and ORDER, the gate's and these, so no test
  uses a module's default.
- Whether the netlist of another synthesis tool agrees; timing.
- That the second source is right: it and the modules come from one writer's knowledge of the code (above).
- That the seed, stuck-line and slip behaviours are what an adapter wants: they are stated and held, not judged
  against a need.
- A re-alignment on a second comma, loss of lock: not provided.
- A line held at 0 or at 1 given to the aligner: no test and no gate check gives one (the verifier WPD2's own
  testbench, its A5: `aligned` stays 0 and `dout` is the word of two cycles before).
- The checker's line of zeros ending inside a seed block and followed by the pattern in mid-sequence ("Costs and
  limits", above): no test.
- The project's one command with its tests: run on this parcel only as `gates/run --no-tests` (this round's writer runs it on the commit that holds this README and gives its output in its ledger and report, since a file cannot quote a run of itself); a run with
  the tests is the lead's.
- No verifier had read this round's changes when this round's writer wrote this README. The verifier WPD2 has since
  read them (ead032a, as a copy with the lead's planted errors); the lead's seam, the commit after it (66d4b16),
  mends this README, a comment of `prbs_chk.v`, the docstring of `tb/breaks.py` and `tb/run_tests.py` and a comment
  of `tb/run_tests.py` from WPD2's findings. Of the seam, only that comment of `prbs_chk.v` has been read by a
  verifier since: WMADM, given the one commit (b6741ee) that changed the comment's last line before the merge, as
  a copy with the lead's planted errors (by its report the copy differed from the commit at three lines, all in
  `tests/test_run.py` and `tests/test_parts.py`), read its lines 17 to 19 (the verifiers' briefs and reports, in the
  lead's working ledger, not in the tree). The parcel was merged into `main`, with parcels M and A, by e5b0dc6
  (2026-12-16); its message says that the serial whole run of its tree (`gates/run --controls --jobs 1`, in the image
  on aibox) passed. The push that an earlier text of this item named as still owed has been made: `main` is public,
  that merge in it.

## Breaks (a test that cannot fail is not a test)

`tb/breaks.py` damages a copy of the sources, one break at a time, and runs the tests of the groups that should
notice; its docstring says how each outcome is decided and what the exit code is. It first runs the tests on the
unbroken sources for each set of groups it will use and refuses (exit 3) if any of them fails. A break is CAUGHT when
a test that passed there FAILs by its own assertion; the harness says when every such FAIL is on an unknown value
(the x check alone). A test's ERROR, a test gone and a time limit passed are counted apart, and a break with any of
them and no FAIL is NOT JUDGED. `--list` prints every break with its groups and what it does; `--check` holds every
break's text against `rtl/` in a few seconds and exits 2 when a text does not match, else 0 (`tb/breaks.py:282`).
The harness counts a FAIL as on an unknown value when its line holds the words "unknown value", which the tests
print for any printed field that is not a number of its form: an x or z, or a line out of form
(`tb/run_tests.py:192`, :503, :704, :757). A break listed below as equivalent that is CAUGHT counts as CAUGHT, with
exit 0, and no line says the listing was wrong. A run shows only that each break makes some test of its groups fail,
not which statement of this README that test holds.

Not run: gate D on the breaks (no run of this round's). The verifier WPD2 ran gate D on three breaks of its own, and
the gate PASSED each (its run G): W1 (`prbs_chk.v:94`, the zero branch keeping its seed count), W2
(`enc8b10b.v:24`, `rd_next` flipped where `k_err` is 1) and W3 (the aligner's window ten bits later at W 20 and 40,
still on the grid). Not driven by any run of this round's writer: the harness's refusal (exit 3), its time limit,
NOT JUDGED and NOT MADE, and the tests' refusal of an unknown group (by its report); the verifier WPD2's runs drove
each of them (its T7). No break shows on its own the 24 lock-reset-lock lines that `align.reset_between_lines_W*`
gained in this round (the writer's report; WPD2 found it true: B41, which they catch, is caught by 18 tests in its
run B1).

The breaks, 121 in all (encoder and sub-blocks 67, decoder 12, aligner 16, generator 5,
checker 21):
- encoder: B01 to B08, B33 (`.k(k & ~k_err)` at `enc8b10b.v:22`), B49 (K28 known by x's top three bits), B50
  (`k_err` without the other four controls), B51 to B55 with B06 (the alternate seven missing for each of x 17, 18,
  20 at RD- and 11, 13, 14 at RD+), B114, B115 (the sub-blocks' `flip`), and B62 to B110: each item of `enc6b`'s
  case (x 0 to 31) and of `enc4b`'s two cases (K.x.0 to K.x.7; D.x.0 to D.x.7 and the alternate seven) with the
  first bit of its RD- word flipped;
- decoder: B09 to B12, B56 to B61 (`hit6`, the `xd` loop, `hit4`, `yk`, `k4_rd1`, `hit_a7`), B111 (`ok1`), B116
  (`code_err`);
- aligner: B13 to B19, B18v (B18 with the lock's register given a start value), B34 (`aligned` and `dout` one clock
  later, every register reset), B35 (`dout` alone one clock later), B36 (the highest of two starts in one view
  wins; caught only by `align.k28_7_W*`, 3 tests, by the verifier WPD2's run B1), B37 (no comma inside the first
  word), B38 (the six bits of the word before taken one bit early), B39, B40 (the word before never taken, or never
  counted as there), B41 (reset acting only from a reset's second edge);
- generator: B20 to B22, B48 (its recurrence by XNOR), B117 (its next history);
- checker: B23 to B32, B28v (B28 with the count given a start value), B42 (reset acting only from a reset's second
  edge), B43 to B47, B47a (the seed: not run on, words in the wrong order, the first round's rule of the last ORDER
  bits, no refusal of zeros, the checker's copy or the seed's run by XNOR), B112, B113 (`h`'s reset value and its
  value when zeros are passed over), B118 (the seed words counted two at a time).

On aibox on commit 32154db, on the source (run F1): 117 caught of 121; not caught B12, B111, B112 and B113, the four listed as equivalent; 0 not judged, 0 not made, 0 not run; tests that gave ERROR in a break's run 0, tests gone 0 (`breaks: 121 chosen: 117 caught`, exit 0). On the netlist (runs F1, F2 and F3, in six parts): 116 caught of the 120 run; not caught B12, B111, B112 and B113, the four listed as equivalent; B24 NOT RUN (its own part exits 2 for that alone, every other part 0); 0 not judged, 0 not made; tests that gave ERROR in a break's run 0, tests gone 0.
Caught by the unknown-value check alone: on the source B18 and B28 (their registers then start unknown; B18v and B28v, the same breaks with a start value of 0, are caught by value there); on the netlist B28, B28v, B30, B41 and B42 (Yosys drops start values, so there B28v's count, B30's seed count, no longer reset, and the `rst_q` of B41 and B42 start unknown). Listed as equivalent and not caught: B12 and B111 (the decoder
offers `k` 1 only with a control symbol, so `e0` and `e1` are always 0), B112 and B113 (every bit of `h` that is
read is loaded from `din` before). Not run with `--net`: B24, its only group (`sat`) being SKIP there.

The first round's README said "31 caught of 32 tried", B24 first not caught and then mended in `t_sat.v`. That is the
first writer's account (its ledger and report); by the first round's verifier's reading, its first breaks run caught
none of the 32 (each with its tests gone, which that harness counted nowhere, and exit 0), and no earlier `t_sat.v`
is kept. The figures above replace it.

Places no break touches, by a reading of each source against the list above: the sub-blocks' output bit order (`w`
from `v`), `enc6b`'s `balanced` and `enc4b`'s `alt` beyond B04, the decoder's `xs`, `ys` and `ds`, and `xk` beyond B11, the
aligner's `win` and `off` beyond B14, the generator's `dout` beyond B22, the checker's `first` beyond B44 and its
`advance` beyond B43 and B47a. That reading missed these, which the verifier WPD2's script found by matching every
break's text against the sources, and the lead's script (`untouched_pd.py`, not in the tree) found again on this
tree: `enc8b10b.v:23` (`code`) and :24 (`rd_next`); `enc6b.v:48` and `enc4b.v:37` (`v`, the word complemented at
RD+); `prbs_chk.v:22` (`TAP`), :24 (`SKIP`), :70 (`diff`), :89 (the test of the seed count) and :94 (the zero
branch's seed count); `comma_align.v:28-29`, :39 (`cat`) and :44-45 (the reset of `pw` and `have_pw`);
`dec8b10b.v:21-25` (the K28 test), :63 (`hitk`), :83-84, :87 (`ks`), :96-97 (the two re-encoders), :100
(`ok_here`) and :104 (`ones`). WPD2's own break W1 at `prbs_chk.v:94` was caught only by `chk.stuck_lines_W10_PRBS31`
and `_W20_PRBS31`, where SEED is more than 1, and gate D passed it (above).
