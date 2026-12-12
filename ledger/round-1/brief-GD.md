# Gate-writer GD: the gate for parcel D (adapter skeleton)

Your name is **GD**. Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-D`, branch `gate-D`.
Ledger `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GD.md`. Scratch
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GD\`. Read
`...\scratchpad\round1\brief-gates-common.md` first; it holds for you whole.

## The parcel your gate judges

Parcel D builds "8b/10b coding, comma alignment, pattern generator and checker, in plain Verilog" and owns
`rtl/` and `tb/`. Your gate lives at `rtl/gate/`. The plan's row for D:

> Every code word against the published table of section 2, item 10, which the encoder does not read. The
> checker counts none for none injected and k for k. Authority: the published table.
> Negative control: A wrong entry in the encoder's table must fail. An error the checker is told to drop
> must show as a miscount.

`spec/targets.json` `pass_lines.D` holds: 268 code words (256 data, 12 control), 2 disparities.

## The authority

`third_party/8b10b/8b10b_a.mem` (Chuck Benz's table, from Ericsson's MIT-licensed copy; `LICENSE` and
`README.md` beside it; hashes in `third_party/MANIFEST.json`). 267 newline characters, 268 rows of 30
characters. Work out the row format from the repository's README and from the rows themselves, write it
down in your gate's README, and **make the gate check the table before it uses it** (268 rows, each code
with 4, 5 or 6 ones, the two columns consistent with the disparity rule, no code word used twice within a
column) so a damaged table is a named failure, not a wrong pass. The plan notes one known oddity: a second
published table differs from this one in one row's disparity flag (D24.6), and by the count of ones this
table is the right one. If the flag column matters to your gate, derive the expected flag from the count of
ones and report where the file disagrees, if anywhere.

The parcel's encoder may not read this file, in simulation or at build. Say how your gate holds that (for
example: the parcel's sources are searched for `$readmem` and for the table's path, and the encoder is
also elaborated by Yosys, which would not take a file it is not given).

## What the gate must hold (design it; these are the properties)

1. **Encoder.** Every one of the 268 code words at each starting disparity gives the table's code word and
   the right next disparity. The control inputs that are not one of the 12 control symbols are flagged.
2. **Decoder.** Every code word in the table decodes to its byte and control flag at each disparity. Each
   10-bit word that is in neither column is flagged as a code error; a valid code word arriving at the wrong
   running disparity is flagged as a disparity error. Say exactly what "flagged" means and when.
3. **Streams.** Long random streams (data with control symbols mixed in) through encoder then decoder come
   back unchanged; the running disparity stays within bounds; no run is longer than five.
4. **Comma alignment**, at each word width the interface names (10, 20, 40 bits; `spec/interface.json`):
   a stream that arrives at every possible bit offset is aligned, within a stated number of words, and stays
   aligned; data alone never causes a re-alignment. State the comma you use and why (K28.5's, K28.1's; the
   K28.7 case), and which bit of a word is first on the line. **If `docs/interface.md` and
   `spec/interface.json` do not fix the bit order, that is a gap in the lead's files: choose, mark the choice
   provisional in your README, and put it at the top of your report.**
5. **Pattern generator and checker.** "None for none injected and k for k": with no error injected the
   checker counts zero over a long run; with k bit errors injected at known places it counts exactly k, for
   several k including 1 and a burst. Fix which patterns (the plan does not name them; PRBS7 and PRBS31 are
   the usual pair), at which word widths, how the checker synchronises, and what one error counts as. A
   self-synchronising checker counts one error several times; the row says k for k, so design for that and
   say what the gate does about the multiplied count.
6. **Plain Verilog.** Every module the parcel delivers is read and synthesised by Yosys in the image with no
   latch inferred and no construct refused (Icarus 14.0 devel, Verilator 5.054 and Yosys 0.71 are in the
   image; use Icarus for simulation). State the language level you hold the parcel to.
7. **Rate test vectors.** The registry demands a test vector for each of the ten rates in `spec/rates.json`
   (`gates/parcels.json`, `rate_vectors`; today each says it is due with parcel D). The plan leaves where
   they live to this brief. Decide what a rate's test vector is (at the least: the word width that rate
   uses, a stimulus of bytes and control flags, and the expected words on the line, generated from the
   table by your gate and not by the parcel), where the files live, and how the gate runs the parcel's
   modules against each. Put the ten paths in your proposed registry entry.

Fix the module names, ports, reset and clocking the parcel must deliver, and write them in the README as
Verilog module headers. Keep them few and plain. Out of D's scope, and so of yours: the elastic buffer,
scrambling, link training, anything analog.

## Stubs

- Must fail: an encoder with one wrong table entry (and say which check catches it, and that no other
  fails). Must fail: a checker that drops one injected error it is told to drop (a miscount). These are the
  plan's two negative controls; each is its own stub with its own kept run.
- Must pass: a complete set of modules. This stub may use `$readmemb` on the table for coding; the
  aligner and the pattern pair are small and hand-written. It is the lead's, so it need not be good
  hardware, only correct.

Expected size: a testbench generator and checker in Python, perhaps 400 lines; Verilog stubs of perhaps 300.
A whole gate run should take well under five minutes.
