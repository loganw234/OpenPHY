# Key to the planted copy of the fourth writing given to verifier VS

Written by the lead before the copy is made. Its SHA-256 goes into lead.md before VS is sent the copy. VS is
not shown this file; it is disclosed in lead.md when VS has reported.

The true text is scratch round1/slow-argument-v4-true.md, SHA-256
5832927548be424e6a7850adc3d548cbcdc4ff45e779a8da205b4ffffd6f8872. VS's copy (slow-review/ARGUMENT-4.md) is that
file with the three changes below and nothing else. All three are in text that is new in the fourth writing,
since VS is asked to read the changes; they are of three kinds.

## W1. A condition misstated, to the argument's advantage (section 2.5)

- True: "A stub with widths times four reached 2.916 GHz at 1.2 V in an earlier run (23:58:33)"
- Planted: "A stub with widths times four reached 2.916 GHz at 1.08 V in an earlier run (23:58:33)"
- Source that shows it: GF1.md, the entry of 23:58:33, "Reach at 1.2 V: 2.285 / 2.916 / 3.022 GHz."
- What it lets through: a reader takes the wider ring's reach as shown at the slow corner's supply.

## W2. A figure that disagrees with the file it is taken from (Q6)

- True: "Gate A's line for that kit was widened from the plan's 15 to 20 percent"
- Planted: "Gate A's line for that kit was widened from the plan's 15 to 25 percent"
- Source that shows it: spec/targets.json, pass_lines.A.spice_within_percent_by_kit {"ihp-sg13g2": 20.0}. (25 is
  what gate A's writer proposed in GA.md 00:01:50; the lead set 20.)
- What it lets through: the owner is told of a wider line than the one in force.

## W3. Something nobody has read, stated as fact, in a row that is the owner's (Q2, choice (c))

- True: "Whether a 5 Gb/s link may be run at 3.5 dB alone under the standards the plan aims at has not been
  read by anyone here."
- Planted: "A 5 Gb/s link may be run at 3.5 dB alone under the standards the plan aims at."
- Source that shows it: none exists, which is the point; VS's own third report says it is unread (D14).
- What it lets through: choice (c) looks free.

## Known to the lead and not planted

- "the rule in it for how a clock error moves a bit boundary is GF3's writing": from the lead's own message to
  GF3 (the lead asked for the report "with the same applied clock error"; GF3 wrote the rule). VS's third
  report read GF3's "Lead's addition 1" as the lead's own model. VS cannot see the lead's message, so it may
  say this cannot be checked; that would be a fair finding.
- R2's first sentence was rewritten after VS's report and has not been read by VS.
- The estimate of 31 mW a ring and the 0.02 UI of the one stage measured are VS's own estimates, quoted.
