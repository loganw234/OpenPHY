# Key to the planted copy of the sixth writing given to verifier VS

Written by the lead before the copy is made; its SHA-256 goes into lead.md before VS is sent the copy.
The true text is scratch round1/slow-argument-v6-true.md, SHA-256 6ca42d86795cbb385ab1c28e180450fe61f4f310123c04670bfd7295f4fb8150.
VS's copy (slow-review/ARGUMENT-6.md) is that file with the one change below and nothing else.

## Z1. A figure that disagrees with the run it is taken from (Q2, choice (0))

- True: "its sixteen gave 0.9068 to 0.9135 UI against 0.9420 with no clock error"
- Planted: "its sixteen gave 0.9068 to 0.9315 UI against 0.9420 with no clock error"
- What shows it: gate-F3 build/gf3ctl_second/pass_sst.txt line 5 ("widths 0.9068 to 0.9135 UI"); and the
  sentence's own "took 0.0285 to 0.0352 UI", which no longer follows.

## Known to the lead and not planted

- "would be 0.07 UI of a 5 Gb/s bit if it took the same time there" is a conditional, not a finding; this
  stub did not open an eye at 5 Gb/s at all.
- 0.9776 (the ideal source at 2.5 Gb/s, 6 dB, top capacitance, no clock error) is from GF3's entry of 01:24:53,
  not re-run by the lead.
