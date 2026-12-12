DRAFT, not yet given to anyone. To fill before dispatch: BASE (the commit of main the worktree is cut from),
the gate's hash, and the section "What the gate's verifier found" from WD's report and the seam that follows it.
Every statement below about the gate is to be checked against the gate's README at BASE before dispatch.

You are parcel **D** of OpenPHY's round 1. Your worktree is `C:\Users\logan\source\repos\OpenPHY-parcels\D`
(branch `parcel-D`), a git worktree of `C:\Users\logan\source\repos\OpenPHY`, branched from `main` at commit
`BASE`. **Check that first**: `git log --oneline -1` must show that commit. If it does not, stop and say so.
The repository has no remote and must not get one.

Read, in this order: `brief-parcels-common.md` and `brief-machines-2.md` (both in
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`), then this file.

## What parcel D is

The adapter skeleton: the digital blocks that sit between a lane's raw parallel word and a protocol, in plain
Verilog. An 8b/10b encoder and decoder, a comma aligner, and a pattern (PRBS) generator and checker. Every
protocol adapter OpenPHY will have (PCI Express, SATA, USB, Ethernet) is built on these, and the checker is the
instrument every later bit-error measurement is read from: a checker that miscounts makes every such number
wrong and nobody downstream can tell.

## Start here

1. `PLAN.md`: section 6, the row for **D** in the table of parcels, and section 6's opening. Decisions D1 (the
   lane's digital face: a raw word of 10, 20 or 40 bits), D17 (each lane carries its own pattern generator
   and checker) and D19 and D20 (adapters).
2. `rtl/gate/README.md`, all of it. It is the contract: the five modules and their ports, reset and timing;
   what the gate refuses in your source text and why (check N1); each check and its line; what the gate does
   not check; the stubs.
3. `rtl/gate/check.py`, `rtl/gate/gatelib.py`, the testbenches under `rtl/gate/tb/`, `spec/targets.json`
   (`pass_lines.D`), `spec/interface.json` (the word widths), `spec/rates.json`.
4. The gate writer's ledger, `GD.md` in the ledger directory: its last three entries. It is a report, not an
   instruction.

## Files you own

- `rtl/*.v`: the five modules the README names, each defined once in a file of its own name, and any helper
  modules. Verilog-2001, synchronous active-high reset.
- `tb/`: your own testbenches and tests. `rtl/README.md`: what each block is, what each test holds, and what
  nothing holds.

Not yours: `rtl/gate/` (the gate, with its testbenches, its table code and the rate vectors) and everything
outside `rtl/` and `tb/`.

## What is already known. Verify it, do not trust it

1. **The encoder and decoder must be the logic, not the table.** The gate holds every code word against the
   published table (`third_party/8b10b/8b10b_a.mem`), and your source may not read that table, quote it, or
   hold it in another form. The gate's scan of your source text (check N1) refuses, by rule: any `$` that is
   not `$signed` or `$unsigned`; any double quote; any backtick but `timescale` and `default_nettype`; any
   backslash; a dot outside a named port connection or a number; and sixteen or more distinct ten-bit
   literals that are code words. **The price is yours to pay:** a comment that mentions `$display`, or holds a
   quote, a backtick or a backslash, fails the gate. Write the 5b/6b and 3b/4b sub-block logic and the
   disparity rule; that is what a real encoder is.
2. **What the scan cannot see** (the README says so): a table built from fragments, or a table written into
   the source by a script under another form. The lead's verifier reads your sources for exactly that. If you
   generate any Verilog with a script, say so, commit the script, and expect it to be read.
3. **The two timing lines are assumed, not derived**: `aligned` within 4 words of a comma
   (`pass_lines.D.comma_lock_words`) and `synced` within 8 words of reset (`prbs_sync_words`). The plan says
   only "within a stated number of words". If either costs you logic that a looser line would not, say what
   and how much; do not ask for the line to move to get a pass.
4. **The checker's count is exact**: none for none injected, k for k, an adjacent burst of k bits counts k.
   A self-synchronising checker counts one error up to three times and is kept as a failing stub.
5. **Three round trips found text the scan missed and the compiler read** (a comment that opens a block
   comment, a string of two slashes, an escaped identifier). Each is closed and kept as a failing stub. If
   you see a fourth, it is a finding of the first rank: report it, do not use it.

## What the gate's verifier found

TO FILL from WD's report: which weaknesses were fixed at the seam, and which remain and are yours to hold with
tests of your own.

TO FILL, noted 2026-12-10 03:5x after WD2 and brief-GD5 (check each against the README of round 5 as merged):
- two verifiers, WD and WD2; what each found and which round mended it (rounds 4 and 5);
- item 1 above is out of date once round 5 lands: N1 has two lines (sixteen sized ten-bit code words; and a
  second line for literals of every form, the lead's assumption), and the gate prints both counts; an encoder
  that writes the twelve control characters in both disparities as ten-bit words holds 24 (to confirm from
  the README);
- N1 catches the careless copy only. The gate prints, with no pass line, the bits of literals in each source
  file and the widest literal. **The parcel's verifier is required to read the encoder and the decoder
  against that report and to say whether either is the table in any form** (packed in a wide literal, built
  by concatenation or arithmetic, generated by a script); this goes in the verifier's brief, not only here;
- L2 flattens before Yosys's check, so a loop through a helper module fails; what L2 still cannot see;
- the testbench prints only the first cycle `synced` was 1; the aligner's free lag; the comma's free place at
  W of 20 and 40 (WD finding 14, stated limits): the parcel holds these with tests of its own;
- PRBS sense: the gate's patterns are the non-inverted sense; O.150's 2^31-1 is inverted; left to the adapter
  and the owner (open question).

## The trap that would be a silent wrong answer

The gate drives your modules with its own testbenches and reads what they print. Blocks that are right on the
gate's stimuli and wrong off them pass: an aligner that locks only on the comma positions the testbench uses,
a checker that is exact only for the error spacings it is given, a decoder that accepts invalid code words
the testbench never sends. Your own tests must go where the gate does not: every one of the 1024 ten-bit
words into the decoder at both disparities (which must it flag?), commas at every bit offset and across word
boundaries at each word width, errors at spacings and bursts the gate's scenarios do not use, and the running
disparity over long random streams.

## Running

From the root of your worktree, on aibox (see `brief-machines-2.md`; nothing of this parcel runs on the
desktop beyond a script of a few seconds; Icarus Verilog and Yosys are in the image only):

    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I rtl/gate/check.py
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I rtl/gate/check.py --only T,E,D
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run --no-tests

The whole gate takes two to four minutes, most of it Yosys. A part run gives no verdict.

## Report

As `brief-parcels-common.md` says, and in addition: for each module, its size after Yosys (cells) and its
longest register-to-register path in logic levels, at each word width; and what each of the two assumed
timing lines cost you.
