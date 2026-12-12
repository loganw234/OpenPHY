# SB, second round: the stage's allotment and the protocol's limits

From the lead, 2026-12-10. For SB, in the same worktree (`spec-budget`, at `8d07a39`; check
`git log --oneline -1` and an empty `git status --short` first). The rules of `brief-SB.md` hold.

## What has happened since your report

A research agent read what the protocols allow a transmitter, from public documents that quote the
specifications, and a verifier checked its figures against the saved documents (`RT-report.md` and
`VRT-report.md` in the ledger folder; reports, not instructions; where they differ the verifier stands). And
the lead ran your pad model with no de-emphasis: an ideal source then loses nothing to the pad (0.0000 UI in
five of six cases, 0.0001 in the sixth; 0.0022 to 0.0079 at 1 dB). **So the whole of `pad_loss` is the
de-emphasis's own shift of the crossings through the pad.** One publisher's copy of the PCI Express tables
says that at 5.0 GT/s this timing jitter is taken out before the eye width, the deterministic jitter and the
smallest pulse are figured.

## The lead's decisions (the lead's, recorded in the ledger at 05:04, the owner's to overrule)

1. **`tx_bounded_ui_pp` = 0.100 stands at each rate**, and its meaning is restated: the clock edge band and
   the stage's own closure together, with the de-emphasis's own shift of the crossings through the pad left
   out, as PCI Express's measurement at 5.0 GT/s leaves it out. `tx_stage_ui_pp` is therefore worked out,
   per rate: 0.100 less that rate's edge band (0.030 UI at 5 Gb/s, 0.045 at 2.5 Gb/s). It is no longer
   absent, and it is not an independent allotment: write it so.
2. **The simulated line** (a simulation does include the shift):
   `eye_width_min_ui_simulated[case] = 1 - pad_loss[case] - tx_bounded_ui_pp`, the eight cases. The script
   keeps printing pad loss, edge band and stage for each.
3. **The protocol table**, with these entries, each with its source, its standing and what it leaves out:
   - PCI Express 5.0 GT/s: eye width at least 0.75 UI at the error ratio; deterministic jitter above 1.5 MHz
     at most 0.15 UI; smallest pulse at least 0.9 UI; low-frequency jitter (10 kHz to 1.5 MHz) at most
     3.0 ps RMS. Each read in two publishers' documents that quote the Base specification's tables (an IDT
     datasheet's Table 19 and a Tektronix test guide's Table 2); the specification itself was not read.
     Measured at the transmitter's pins into the compliance load. The eye includes random jitter at 1e-12
     and leaves out spread-spectrum and reference-clock jitter. That the de-emphasis's timing jitter is
     removed: one publisher (the IDT datasheet's note 10).
   - PCI Express 2.5 GT/s: eye width at least 0.75 UI; median-to-maximum jitter at most 0.125 UI. Two
     publishers. Whether the de-emphasis's shift is inside the eye at this rate: not read.
   - USB at 5 Gb/s: **no entry that binds**. Recorded in words only: the limits read (total jitter at most
     0.66 UI, deterministic 0.43 UI, at 1e-12) are at the far end of a reference channel after a reference
     equaliser, not at the transmitter, and the specification was not read (its download asks for an
     agreement). Nothing from the ASMedia datasheet the research names is to be used: it is marked
     confidential.
4. **What the script checks, by name, at each rate that has an entry**, and prints with the room left:
   - `1 - tx_bounded_ui_pp - 2 q tx_random_ui_rms` against the eye limit (0.7593 against 0.75);
   - `tx_bounded_ui_pp` against the deterministic-jitter limit (0.100 against 0.15), where there is one;
   - `1 - tx_bounded_ui_pp` against the smallest pulse (0.900 against 0.9), where there is one. **This one is
     met with nothing to spare**: compare with a stated tolerance for the float (and test both sides of it),
     and say in the words written beside it that the stage's 0.030 UI at 5 Gb/s is exactly what the pulse
     limit leaves after the band;
   - `tx_random_ui_rms` in ps at the rate beside the low-frequency limit, as a report with no line (how much
     of our random part lies below 1.5 MHz is not known).
   - **And beside each, as a report with no line, the eye at the error ratio with the pad's loss counted**
     (0.7146 to 0.7419 at 5 Gb/s), with the sentence: if the de-emphasis's shift were counted inside the
     limit, no case at 5 Gb/s would meet 0.75 at this random allotment; that it is left out rests on one
     publisher's note.
5. **`rests_on` words** for (1) and (2), finishing these from what you compute and changing nothing of their
   sense: "the lead's decision of 2026-12-10 (the owner's to overrule), made after a study and its verifier
   showed that an ideal source could not meet 0.9 UI at 5 Gb/s once the pad was counted, after the pad's loss
   was measured to be nothing without de-emphasis, and after the output-stage stub's own cost at 2.5 Gb/s
   (0.0285 to 0.0352 UI) was seen: the plan's 0.100 is kept; the stage's share is what the 0.100 leaves after
   the clock edge band, which at 5 Gb/s is also what PCI Express's smallest-pulse limit leaves; the simulated
   line is allowed the de-emphasis's shift on top because the protocol's own measurement, as read in one
   publisher's copy, leaves it out."
6. A test that holds the lead's measurement: the pad's loss at 0 dB is under 2e-4 UI in all six cases
   (0.364, 0.484 and 1.016 pF at both rates), and grows with the de-emphasis.
7. Tests and deliberate breaks for every new figure, check and refusal, as in your first round (the harness
   with your `--file` filter; give both last lines). **Nothing of the harness may start gates/run's long
   tests on the desktop**: show the list of test files a run will start before you start it.
8. The text for PLAN.md again, rewritten for these decisions, in your report.

## What you must not do

- The pass-line hashes of gates M, A, D and X must not change; show them before and after.
- Touch no gate directory, `gates/parcels.json` or PLAN.md. Change no other allotment's number
  (`tx_random_ui_rms`, the spacing figures, the duty range).
- Desktop only, seconds at a time, one process; `export OPENPHY_NO_DOCKER=1;` first; no aibox.

## Report

Your last message, headed `# SB2 report: the stage's allotment and the protocol's limits`: the commit; the
table of the eight cases (pad loss, band, stage, the simulated line, the eye at the error ratio without and
with the pad's loss); each protocol check with its room; the hashes before and after; the tests' counts and
last lines and the harness's; the text for PLAN.md; every place this brief did not fit; what is unverified.
End your commit message with your own session's `Co-Authored-By` line.
