# The gate of parcel D

This directory is the lead's. Parcel D builds what must pass it, may add its own tests under `rtl/` and `tb/`, and
may not change anything here. A change to this directory is a seam commit: it goes past a verifier and changes the
hash in `gates/parcels.json`.

Parcel D builds 8b/10b coding, comma alignment, and a pattern generator and checker, in plain Verilog. This gate
holds every code word against the published table (`third_party/8b10b/8b10b_a.mem`), which the encoder does not
read, and holds the checker to "none for none injected, k for k".

Run it from the root of the repository, in the tool image (Icarus Verilog and Yosys are there, the network is off):

```
python -I env/run -- python3 -I rtl/gate/check.py
```

Its last line is `GATE D: PASSED` (exit 0) or `GATE D: NOT PASSED` (exit 1). Anything else means it did not finish.
It takes between one and a half and three and a half minutes with the passing stub, by the load of the machine (the time is on the last count line of
`controls/pass_stub.txt`); most of it is Yosys. `--only T,E,D` runs some groups (T table, N source scan, L language,
E D encoder and decoder, S streams, A alignment, P pattern, R rate vectors) and gives no verdict. `--rtl DIR` names
another directory of sources (repeatable; a later directory replaces files of the same name, which is how the
stubs are overlaid). `--stub` is for the lead's stubs only (see N1).

## What the parcel must provide

Every `*.v` file directly in `rtl/` (not in its subdirectories, so `rtl/gate/` is not read) is the parcel's
source. Each of the five modules below must be defined once, in a file of its name (`rtl/enc8b10b.v` and so on: check
L0; the registry's `work` is `rtl/enc8b10b.v`). Helper modules may be in other files; no `include`.
Verilog-2001 only (IEEE 1364-2001: `iverilog -g2001` and Yosys's Verilog frontend without `-sv`). Reset is
**synchronous, active high**. Blocks with no clock are combinational.

```verilog
// 10-bit code word = {j,h,g,f,i,e,d,c,b,a}: bit 0 is "a", the first character of the table's string and the first
// bit sent. rd is the running disparity before the symbol: 0 is RD-, 1 is RD+.
module enc8b10b (input [7:0] data, input k, input rd,
                 output [9:0] code, output rd_next, output k_err);

module dec8b10b (input [9:0] code, input rd,
                 output [7:0] data, output k, output code_err, output disp_err, output rd_next);

// W a multiple of 10 (10, 20 or 40). din: bit 0 of a word is the first bit on the line, and the line is cut at an
// arbitrary bit. dout is a word of W bits in the same order, on code word boundaries; aligned says dout is valid.
module comma_align #(parameter W = 10) (input clk, input rst, input [W-1:0] din,
                                        output [W-1:0] dout, output aligned);

// ORDER is 7 or 31. dout is the next W bits of the pattern, bit 0 first.
module prbs_gen #(parameter W = 10, parameter ORDER = 7) (input clk, input rst, output [W-1:0] dout);

// err_count counts the bits that differ from the pattern since reset; synced is 1 once the checker has locked.
module prbs_chk #(parameter W = 10, parameter ORDER = 7) (input clk, input rst, input [W-1:0] din,
                                                          output [31:0] err_count, output synced);
```

Outputs may be declared `output reg`. Chained words: for W of 20 or 40 the gate chains W/10 encoders or decoders,
the first code word in bits 9:0, the next in 19:10, and so on, and holds the running disparity in a register of its
own (reset to RD-). That is the gate's testbench, `tb/tb_chain.v`; the parcel has no lane module to provide.

**The bit order** is fixed by the lead (2026-12-09, `spec/interface.json` `bit_order`, first_on_the_line 0; the gate does not
read that key): bit 0 of a word is sent first, the first code word of a wider word is in bits 9:0, and `a` (the table
string's first character) is bit 0 of a code word. `authority.json` `interface_fixed_by_this_gate` records how the
testbenches use it.

### What each output means

- **enc8b10b.** For `k` 0, any `data`; for `k` 1, one of the twelve control symbols (K28.0 to K28.7, K23.7, K27.7,
  K29.7, K30.7 as bytes 1C 3C 5C 7C 9C BC DC FC F7 FB FD FE). `code` is the table's word for the symbol in the
  column for `rd`; `rd_next` is the disparity after it (it changes exactly when the word does not have five ones).
  `k_err` is 1 exactly when `k` is 1 and `data` is not one of the twelve; then `code` and `rd_next` are not
  looked at. For a valid symbol `k_err` is 0.
- **dec8b10b.** `code_err` is 1 exactly when `code` is in neither column of the table. `disp_err` is 1 exactly when
  `code` is in the table but not in the column for `rd` (valid, at the wrong running disparity). They are never both
  1. `data` and `k` are the symbol's byte and control flag whenever `code_err` is 0, *including* when `disp_err` is
  1. When `code_err` is 1, `data`, `k` and `rd_next` are not looked at; when `disp_err` is 1, `rd_next` is not
  looked at. When both flags are 0, `rd_next` is the disparity after the word.
- **comma_align.** The comma is the seven bits `0011111` or `1100000`, first bit first. Each begins K28.1, K28.5
  and K28.7 at the start of the code word. After reset the line arrives with the code word grid at an unknown
  bit offset. Let `c` be the first bit of the first comma on the line and `t_c` the number of the word (counting
  from the first cycle after reset, as 0) that holds the comma's last bit, bit `c+6`. The module must: keep
  `aligned` 0 before cycle `t_c`; have `aligned` 1 by cycle `t_c + 4` (D.comma_lock_words, proposed); keep it 1
  until reset; and, from the first cycle it is 1, give in `dout` consecutive windows of W bits of the line, each
  starting W bits after the one before, the first starting on the code word grid of the comma (a bit position
  equal to `c` modulo 10). On a line with no comma `aligned` stays 0. Cycle numbers are of the sample taken just
  before each rising edge, so a registered output shows a result one cycle after its input.
- **prbs_gen.** The register is all ones after reset. The pattern's bit n is its bit n-a XOR its bit n-ORDER, for
  (a, ORDER) of (6, 7) and (28, 31); the first bit sent is the first computed, so the pattern from reset is 0 0
  0 ... for PRBS7 (these are x^7+x^6+1 and x^31+x^28+1 of ITU-T O.150). `dout` in the cycle before the k-th clock
  edge after reset is released (k from 0) is bits kW to kW+W-1, bit kW in `dout[0]`.
- **prbs_chk.** The checker must lock to the pattern from the first ORDER bits it receives and then keep its own
  copy running (not predict from the received bits), so one flipped bit counts once: the plan's row says k for k, and
  a self-synchronising checker counts one error up to three times (the control `fail_self_sync_checker.txt`). It
  must set `synced` within 8 words of reset (D.prbs_sync_words, proposed). `err_count` counts bit errors, one
  for each bit that differs from the pattern, from the first word after `synced`; an adjacent burst of k bits counts
  k. It does not have to resynchronise after a slip; reset is how it relocks.

### How the gate holds the encoder (and the decoder) from reading the table

Check N1 scans every source file, comments removed, for: any system task or function but `$signed` and `$unsigned`
(plain synthesisable Verilog needs none; `$display`, `$finish`, `$stop` and the file tasks all fail), and, as table reads, `$readmemb` and `$readmemh`; the text `8b10b_a`, `third_party`, `benz`, `.mem"` and
`` `include``; any 30-bit literal that is a row of the table; and sized 10-bit literals (binary, hex, decimal or
octal, in either bit order) that are code words of the table: 16 or more distinct ones fail (a real encoder writes
5b/6b and 3b/4b sub-block codes and a few constants such as a comma). The simulation runs in an empty directory, so
a relative path opens nothing, and Yosys runs there too. The check cannot see a table built at run time from
fragments of text, nor a generator script outside `rtl/` that wrote a table into the source under another form
(a case statement on bytes with the code words computed in the script, say, and written as sub-blocks, is
indistinguishable from a hand-written one). The verifier's reading of the parcel's sources is what holds those.
`--stub` (only for directories under `rtl/gate/stubs/`) makes the table-reading part of N1 a report instead of a failure (a system task still fails) and runs the simulation at the root of the tree, because the
lead's stubs read the table; the control `fail_reads_table.txt` shows N1 failing a stub that does it, with no
`--stub`, and nothing else failing.

## The table

`third_party/8b10b/8b10b_a.mem`: 268 rows of 30 characters of 0 and 1 (267 newlines, none after the last row).
The repository's README says only that it is "raw 1's and 0's taken from a standard". The format below was worked
out from the rows, and checks T2 to T7 hold every statement of it on all 268 rows (`authority.json`, `table.format`):

| characters | meaning |
|---|---|
| 0 | K: 1 for a control symbol |
| 1 to 8 | the byte, most significant bit first (HGFEDCBA) |
| 9 to 18 | the code word for running disparity RD-, in the order a b c d e i f g h j |
| 19 to 28 | the code word for RD+, same order |
| 29 | a flag, 1 when the symbol changes the running disparity |

Rows 0 to 255 are the data bytes in order; rows 256 to 267 are the twelve control symbols. The gate does not use
column 29 for anything: it takes the next disparity from the count of ones (a word with five ones keeps the
disparity, any other changes it) and T6 reports whether the flag agrees. The plan's known oddity (a second table's
flag for D24.6) is not in this file: T6 reports 268 of 268 rows agree, D24.6 included (its RD- word has six ones).

## The checks

| Check | What the gate does | Line, and what it rests on |
|---|---|---|
| V1 | Finds `iverilog`, `vvp`, `yosys`; their version lines. | The pinned image: Icarus 14.0 devel, Yosys 0.71 (`authority.json gate_choices.tools`). |
| T1 | The table's bytes against `third_party/MANIFEST.json`. | The manifest's hash and size. |
| T2 | 268 rows, 30 characters each, 0 and 1 only, 267 newlines, no carriage return. | The file as pinned. |
| T3 | Rows 0 to 255 are K=0, byte in order; the twelve control rows are the twelve control bytes in the order above. | The plan: 256 data and 12 control symbols; the format above. |
| T4 | The RD- word has 5 or 6 ones, the RD+ word 4 or 5, and a symbol is non-neutral in both columns or in neither. | The disparity rule. |
| T5 | No code word used twice within a column; a word in both columns is one symbol's. | A table that decodes. |
| T6 | Report: the flag column against the count of ones. | No pass line. |
| T7 | The table equals the standard's 5b/6b and 3b/4b construction, for all 268 symbols at both disparities. | `authority.json sub_blocks`, written by the gate-writer from the standard's two small tables (standing: assumed; the check is that it agrees with the table in all 536 words, so it is two sources agreeing). |
| T8 | 268 code words (256 data, 12 control) at 2 disparities. | `spec/targets.json pass_lines.D`. |
| T9 | From the table: the longest run of equal bits in any two consecutive code words, and the largest running digital sum from a start of -1 or +1, against the figures recorded in `proposed_pass_lines`. | The table; the walk is over all 536 x 268 pairs. |
| T10 | Report: where a comma pattern occurs away from a code word's start in a pair of code words. | The table. |
| N1 | The source scan above. | The plan: the encoder does not read the table. |
| L0 | The five modules are each defined once. | |
| L1 | Each of the five elaborates with `iverilog -g2001 -Wall -s TOP`. | Verilog-2001. |
| L2 | Yosys reads and synthesises each module (17 configurations: the two coding blocks, the aligner at W of 10, 20, 40, and the generator and checker at each W and each ORDER): `read_verilog -defer`, `hierarchy -check -top`, `proc`, `opt_clean`, `check -assert`, and no `$dlatch`, `$adlatch` or `$dlatchsr` cell. | "No latch inferred and no construct refused". The parcel's simulation need not use these widths; the synthesis does. |
| E1 | All 268 symbols at RD- and RD+ (536 pairs): the code word and `rd_next` equal the table's. | The table. |
| E2 | The 244 control inputs (k=1) that are not a control symbol, at each disparity (488), are flagged; the 536 valid ones are not. | The table's twelve control symbols. |
| D1 | All 1024 words at each disparity (2048 pairs): the 536 valid at their disparity decode to the table's byte and `k` with both flags 0. | The table. |
| D2 | The 1120 pairs whose word is in neither column give `code_err`. | The table. |
| D3 | The 392 pairs valid only at the other disparity give `disp_err` (and not `code_err`) and still decode to the table's byte. | The table. |
| D4 | `rd_next` is right for the 536 valid pairs. | The table. |
| S1, S2, S3 | W of 10 and 40: three random streams of 20000 symbols each (one in six a control symbol of the twelve, the rest data bytes), from a fixed seed. S1: the encoder's line words equal the table's, no `k_err`. S2: the decoder fed the table's line words returns the symbols with no flag. S3: the encoder's line fed to the decoder returns them unchanged with no flag. | The table; the running disparity is held by the testbench. |
| S4 | On the line the encoder made: after every code word the running sum (ones minus zeros from -1) is -1 or +1; its largest absolute value and the longest run are no more than the table's, 3 and 5. | Derived from the table by T9. |
| A1, A2, A3 | At each of W = 10, 20, 40: runs of 6000 bits reset before each; the line is cut at each of the W bit offsets and the first comma is put at each of the W positions in a word (W/10 more preamble symbols); A1 with K28.5 commas (a K28.5 every 16 to 41 symbols among data and the other control symbols except K28.1, K28.5 and K28.7), A2 with K28.1, A3 with no comma at all. Judged as in "comma_align" above. | `proposed_pass_lines D.comma_lock_words` (4). The comma, and why K28.5 and K28.1 and not K28.7: below. |
| P1 | At W of 10, 20, 40 and ORDER of 7, 31: the generator's first 20008 words equal the reference pattern worked in Python. | The recurrence above. |
| P2 | No error injected over 20008 words: the checker counts 0, and is synced by word 8. | "None for none." |
| P3 | Seven scenarios, each from reset, errors only from word 16: one error; two adjacent bits across a word boundary; a burst of 8 adjacent bits across a word boundary; five isolated errors three words apart (the third of them is the one `fail_dropped_error` drops); errors 6 and 7 bits after a first one with two more in one word (where a self-synchronising checker counts most); 100 random errors in 2000 words; the first allowed bit and the last word before the flush. Eight flush words of no errors follow each. The count must equal what was injected, exactly. | "k for k." |
| R1 | The ten vector files equal what the gate makes from the table and `spec/rates.json` (`make_vectors.py`). | The table. |
| R2 | For each rate, with the vector's width: the symbols through the encoder give the vector's line words; the line words through the decoder give the symbols back (no flag); the vector's line cut at its bit offset through the aligner (judged as A1); the first eight words of PRBS7 and PRBS31 at the width equal the vector's. | The vector. |

### The comma

The comma pattern is `0011111` or `1100000` at the start of a code word: K28.1, K28.5 and K28.7 have it (T10 and
the table). The gate's alignment streams carry K28.5, the one that PCI Express, SATA, 1000BASE-X and XAUI use for
alignment, and, in a second set of runs, K28.1. **K28.7 is not sent**: T10 finds, from every pair of code words,
that a comma pattern occurs away from a code word's start only when the first code word is K28.7 (56 pairs), so a
line that carries K28.7 can lock a comma-matching aligner a few bits off. The standard knows this; protocols
that use K28.7 do not use it to align. The gate does not test an aligner's behaviour on a line with K28.7 in it.
A comma on the line after the aligner has locked, at another offset, is not tested either: the plan does not say
whether a lane must re-align.

### The rate test vectors

`vectors/<rate id>.json`, one for each of the ten rates of `spec/rates.json`, written by `make_vectors.py` and
regenerated and compared by check R1. A vector holds: the rate and its protocols; `word_bits`, the word width that
rate uses; the stimulus as 64 words of symbols (`symbols`, in the order sent, a K28.5 every 16th and every fifth a
control symbol, none K28.7); the expected line words from RD- (`line_words_hex`, bit 0 of a word sent first) and
the disparity at the end; `rx_bit_offset` and `rx_first_comma_bit`, the cut at which the receive path is run; and the
first eight words of PRBS7 and PRBS31 at that width. **The word width is the gate's choice** (standing: assumed):
the smallest width of `spec/interface.json` whose word clock is no more than 250 MHz, which is M's gate's
word (20 bits) at 5 Gb/s. That gives 10 bits at 1.25, 1.5, 1.62 and 2.5 Gb/s, 20 at 2.7, 3.0, 3.125 and 5.0, and
40 at 5.4 and 6.0. The plan does not give a width per rate; the lead may change the rule in `authority.json`
(`gate_choices.rate_vectors.word_width_rule`) and rerun `make_vectors.py`.

## What this gate does not check

- That the encoder avoids the table by any means but the scan. See N1: a generator that writes the table out as
  sub-block logic, or a read built at run time from fragments of text, is not found by it.
- The decoder's `rd_next` when it flags an error, and the encoder's outputs when `k_err` is set. A real adapter
  resets its running disparity on a code error; that is not specified here.
- Behaviour on a line with K28.7 in it; re-alignment on a second comma at another offset after lock; loss of
  lock; a line cut in the middle of reset (the line starts at the first cycle after reset).
- The alignment of a line cut at an offset that is not a bit, or words whose width is not 10, 20 or 40.
- The checker's recovery from a slip (it has to be reset), its count above 2^32, an error in its first ORDER bits
  (the gate injects only from word 16), or its behaviour when a burst is longer than the pattern's order.
- Elastic buffering, scrambling, link training, the lane and anything analog: out of D's scope.
- Timing of the synthesised logic. Yosys is used to find a latch, a refused construct and a loop (`check -assert`),
  not to time anything; Verilator and gate-level simulation are not used.
- The ten word widths for the rates are the gate's choice (above), so a vector says what the gate chose, not what
  the lane will use.
- Hardware: nothing here is a measurement.

## The stubs and the kept runs

The passing stub is the lead's, in `stubs/pass/`, and reads the table with `$readmemb` and builds a lookup at time
zero (`--stub` is for it). The failing stubs are one file each, overlaid on the passing stub with `--rtl`.

| Stub | The one thing wrong | Must fail | Kept run |
|---|---|---|---|
| `stubs/pass/` | nothing | passes | `controls/pass_stub.txt` |
| `stubs/fail_enc_entry/` | the encoder's table has one entry wrong: D7.2's RD- word has one bit flipped after the table is read | E1 (names D7.2 at RD-), and the checks that run the encoder: S1, S3 and the encoder legs of R2; not the decoder checks (D1 to D4, S2), the alignment, the pattern checks, T, N, L | `controls/fail_encoder_entry.txt` |
| `stubs/fail_drop_error/` | the checker is told to drop the third error it would count | P3 (a miscount of one in every scenario of three or more errors), and nothing else | `controls/fail_dropped_error.txt` |
| `stubs/fail_selfsync/` | the checker predicts each bit from the bits it received, so one error counts again | P3 (a count of three where one was injected), and nothing else | `controls/fail_self_sync_checker.txt` |
| `stubs/fail_latch/` | the decoder's `rd_next` is a latch | L2 only | `controls/fail_latch.txt` |
| `stubs/fail_forged_row/` | the passing encoder plus a `$display` that prints a second, forged `E` line | N1 (a system task) and E1, E2 (two lines for one index, 1025 lines where 1024 are printed) | `controls/fail_forged_row.txt` |
| `stubs/fail_reads_table/` | the passing encoder and decoder with the table's absolute path, run without `--stub` | N1 only | `controls/fail_reads_table.txt` |

The commands are in `gates/parcels.json` (the proposed entry is in the lead's report) and repeated by
`python -I gates/run --controls` once the entry is in.

## The tests of the gate

```
python -I -m unittest discover -s rtl/gate/tests -t . -q        # 70 tests, a few seconds, no simulator
python -I rtl/gate/tests/mutate.py                                # seventeen deliberate breaks of the gate's code
```

The tests feed the judging functions in `gatelib.py` made-up results that are right and results wrong in one way each,
and the table checks (T2 to T7) a table damaged in nine ways. The figures the checks print that come from the table
are worked a second way in `authority.json`, `worked_by_hand`. `mutate.py` copies the gate, breaks the copy one way at a time
(a comparison made one-sided, a line widened, a check skipped) and runs the tests against it through `GATE_D_DIR`: all
seventeen are caught.

## Notes added after the lead's review

- **What a simulation prints is not trusted.** The parcel's modules run in the testbench's simulation. N1 fails any
  `$name` in a source but `$signed` and `$unsigned` (`$display`, `$finish`, `$stop` included), in stub mode too. Every
  parser fails by name on a malformed line, on a second line for one index, and on a count of lines other than the
  count the testbench must print.
- **`--stub` takes only `--rtl` directories under `rtl/gate/stubs/`**, and at least one; otherwise the gate exits at once.
- **Pass lines** are read by one function, `pass_line`: `spec/targets.json` `pass_lines.D[name]` if present, else the
  proposal in `authority.json`, and the check's line then says `proposed`. The proposal is `comma_lock_words` 4,
  `prbs_sync_words` 8, `max_run_length` 5, `max_running_sum` 3. T9 compares the table with the run and sum lines.
- **A testbench that does not finish in 900 s** is a FAIL line naming it.
- **Rate vectors and parcel M.** The width rule reads `pass_lines.M.control_step_per_word.word_ui` from
  `spec/targets.json` (20 now: the word clock of a 20-bit word at 5 Gb/s is the ceiling). If M's line changes, the
  rule gives other widths for some rates and R1 fails until `make_vectors.py` is rerun and the vectors are committed.
  This is my choice: the rule follows M so the two parcels agree on the word clock.
- **What this cannot stop.** The scan is of source text: a `$` task written through a macro (`` `define``) is not seen by
  the name scan, so a source with a backtick directive other than `` `timescale`` should be read by the verifier. A
  parcel module cannot write the testbench's files: the simulation runs in an empty temporary directory, and the
  gate reads only the lines of standard output, checked as above. A parcel that stalls the simulation is a FAIL
  after 900 s. A forged line that is the same count and has no repeated index cannot arise: the testbench prints
  every index, so a forged one repeats.
