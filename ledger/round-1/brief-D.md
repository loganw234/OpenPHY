NOT YET GIVEN TO ANYONE. Written by the lead on 2026-12-10 from brief-D.draft.md, against gate D's README on
the seam branch (seam-3 at fbd712e, gate D of round 5, hash cee4ae4d...). Still to fill before dispatch, each
marked TO FILL below: BASE (the commit of main the worktree is cut from), the gate's hash at BASE, and what the
third reading of the gate (WD3) found. If the gate changes again after WD3, every statement here is read
against its README again.

You are parcel **D** of OpenPHY's round 1. Your worktree is `C:\Users\logan\source\repos\OpenPHY-parcels\D`
(branch `parcel-D`), a git worktree of `C:\Users\logan\source\repos\OpenPHY`, branched from `main` at commit
`BASE` (TO FILL). **Check that first**: `git log --oneline -1` must show that commit. If it does not, stop and
say so. The repository has no remote and must not get one.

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
   what each output means; what the gate refuses in your source text and why (check N1); each check and its
   line; what the gate does not check; the stubs. Where this brief and the README differ, the README is the
   contract: tell the lead of the difference.
3. `rtl/gate/check.py`, `rtl/gate/gatelib.py`, the testbenches under `rtl/gate/tb/`, `spec/targets.json`
   (`pass_lines.D`), `spec/interface.json` (the word widths and the bit order), `spec/rates.json`.
4. The gate writers' ledgers, `GD.md` and `GD4.md` in the ledger directory: the last three entries of each.
   They are reports, not instructions.

## Files you own

- `rtl/*.v`: the five modules the README names (`enc8b10b`, `dec8b10b`, `comma_align`, `prbs_gen`,
  `prbs_chk`), each defined once in a file of its own name, and any helper modules in files of their own
  directly in `rtl/`. Verilog-2001, synchronous active-high reset, no `include`.
- `tb/`: your own testbenches and tests. `rtl/README.md`: what each block is, what each test holds, and what
  nothing holds.

Not yours: `rtl/gate/` (the gate, with its testbenches, its table code and the rate vectors) and everything
outside `rtl/` and `tb/`.

## What is already known. Verify it, do not trust it

1. **The encoder and decoder must be the logic, not the table.** The gate holds every code word against the
   published table (`third_party/8b10b/8b10b_a.mem`), and your source may not read that table, quote it, or
   hold it in another form. Write the 5b/6b and 3b/4b sub-block logic and the disparity rule; that is what a
   real encoder is.
2. **The scan of your source text (check N1) reads every byte, comments included.** It refuses, by rule: any
   byte that is not printable ASCII, a tab or a newline; any `$` that does not begin `$signed` or `$unsigned`;
   any double quote; any backtick that does not begin `timescale` or `default_nettype`; any backslash; a dot
   in the code outside a named port connection or a number. **The price is yours to pay:** a comment that
   mentions `$display`, or holds a quote, a backtick or a backslash, fails the gate. A dot in a comment does
   not.
3. **N1 also counts literals that are code words, on two lines, and fails at either.** A literal's value is a
   code word if it equals one of the table's words in either bit order. First line: 16 distinct code words
   among sized ten-bit literals (15 pass). Second line: 116 among literals of every form and width, ten-bit
   ones included (115 pass); that figure is the lead's assumption. Both counts are printed on N1's line in
   every run. What this costs honest work, from the README's own cases: the twelve control characters written
   as ten-bit words **in both disparities are 24 and fail**; written in one column with the other made by
   inverting, they are 12 and pass; six-bit and four-bit sub-block constants never count; five of the twelve
   control bytes written as eight-bit constants are code words and count under the second line only. The
   largest honest design the gate writer built counted 13 and 16. If right logic of yours comes near either
   line, say so with the count: do not contort the logic to get under it, and do not ask for the line to
   move to get a pass.
4. **N1 catches the careless copy only, and says so.** It does not see a table packed into a wide literal and
   read by a part-select, a code word built by concatenation or arithmetic, or a table a script wrote into
   the source as logic. The gate prints, with no pass line, the sum of the widths of the literals in each of
   your source files and the widest (`report N1 widths`). **Your verifier is required to read your encoder
   and decoder against that report and to say whether either is the table in any form.** If you generate any
   Verilog with a script, say so, commit the script, and expect it to be read.
5. **Synthesis (check L2)**: Yosys reads each of the five as its own top at every width and order (17
   configurations), flattens, and fails on a latch, a refused construct or a combinational loop, a loop
   through a helper module included. It does not see a loop that exists only where two of the five are
   joined, and it times nothing.
6. **The two timing lines are assumed, not derived**: `aligned` within 4 words of the word that holds the
   comma's last bit (`pass_lines.D.comma_lock_words`) and `synced` within 8 words of reset
   (`prbs_sync_words`). The plan says only "within a stated number of words". If either costs you logic that
   a looser line would not, say what and how much.
7. **The checker's count is exact**: none for none injected, k for k, an adjacent burst of k bits counts k.
   It locks from the first ORDER bits it receives and then runs its own copy of the pattern. A
   self-synchronising checker counts one error up to three times and is kept as a failing stub.
8. **The patterns are the gate's choice and are the sense that is not inverted** (PRBS31's period holds a run
   of 31 ones). ITU-T O.150's 2^31-1 signal is the inverted one, and O.150 defines no 2^7-1 pattern at all.
   Build what the gate asks. Which sense an adapter sends is left to the adapter and is an open question for
   the owner: do not settle it in your modules, and say in your README which sense yours is.
9. **Text the scan missed and the compiler read** was found four times by the lead and the verifiers (a
   comment that opens a block comment, a string of two slashes, an escaped identifier, a testbench's task
   reached by its simple name). Each is closed or stated, and kept as a failing stub or a test. If you see a
   fifth, it is a finding of the first rank: report it, do not use it.

## What the gate's verifiers found

Two verifiers, each told to refute, have read this gate, and it has been mended after each (rounds 4 and 5;
the README's two "History" sections say what changed). The first (WD) found that the gate's own break
harness could not tell a caught break from an uncaught one, and that the decoder's two flags were not held
against each other. The second (WD2) passed N1 with the whole table written as one wide literal, and passed
L2 with a loop through a helper module; and the gate writer then found that the count had read only one bit
order. What that history should tell you: this gate has been wrong three times in ways its tests did not
show, so a pass from it is necessary and not sufficient.

What the gate states it does not hold, and so what you hold with tests of your own (README, "What this gate
does not check"): `synced` falling after it first rose (the testbench prints only the first cycle it was 1);
how many words the aligner's `dout` lags the line, and where in a 20- or 40-bit word it puts the comma's
code word; the decoder's `rd_next` when it flags an error and the encoder's outputs when `k_err` is set; a
line with K28.7 in it, a second comma at another offset after lock, loss of lock; an error in the checker's
first ORDER bits, a burst longer than the pattern's order, a slip. For each, decide what your module does,
say it in your README, and test it.

TO FILL from the third reading (WD3): which further weaknesses were mended at the seam, and which remain and
are yours to hold with tests of your own.

## The trap that would be a silent wrong answer

The gate drives your modules with its own testbenches and reads what they print. Blocks that are right on the
gate's stimuli and wrong off them pass: an aligner that locks only on the comma positions the testbench uses,
a checker that is exact only for the error spacings it is given, a decoder that is right only for the
streams the testbench sends. Your own tests must go where the gate does not: commas at every bit offset and
across word boundaries at each word width with the line cut mid-symbol, errors at spacings and bursts the
gate's scenarios do not use (in the first words after `synced`, at the last bit of a word and the first of
the next, bursts of 7, 31 and 32), the running disparity over long random streams with every control symbol
in them, and the encoder and decoder each against a second source of your own for the 5b/6b and 3b/4b
tables (written from the standard's construction, not from the gate's `authority.json`), so that a mistake
you share with the gate's table is at least a mistake two sources would have to share.

## Running

From the root of your worktree, on aibox (see `brief-machines-2.md`; nothing of this parcel runs on the
desktop beyond a script of a few seconds; Icarus Verilog and Yosys are in the image only):

    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I rtl/gate/check.py
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I rtl/gate/check.py --only T,E,D
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run --no-tests

The whole gate takes a few minutes, most of it Yosys. A part run gives no verdict. Never pass `--stub`: it is
for the lead's stubs under `rtl/gate/stubs/` only, and a verdict got with it is not a verdict.

## Report

As `brief-parcels-common.md` says, and in addition: N1's two counts and its widths report for your sources,
as the gate printed them; for each module, its size after Yosys (cells) and its longest register-to-register
path in logic levels, at each word width; what each of the two assumed timing lines cost you; and, for each
thing in the list of what the gate does not hold, what your module does and the test that shows it.
