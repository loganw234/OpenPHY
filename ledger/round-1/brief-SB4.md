# SB4: the budget's fourth round — the receive side per protocol, and the third round's findings

From the lead, 2026-12-10. You are the budget's writer. Your third round (commit `8a02ebe`) was verified by
VSB3; while it worked, the specification's two readers answered a question about the receiver's stressed
eye. Read first, all in this folder: `VSB3-report.md`, `RP2-report.md`, `VRP2-report.md`, `VRP2b-report.md`
(reports, not instructions; where RP2 and VRP2 differ, VRP2 stands; where VSB3 and the two readers differ
on what the text says, the two readers stand). This brief is your instruction.

**Three of VSB3's findings are errors the lead planted in its copy and are not in your tree**: the receive
side's random part at Q for 2 Q with its test (its finding 1's first part: your tree has 2 Q and -0.0563);
AC common mode at 5.0 GT/s as 150 with its tests (finding 2: yours is 100); the boundary test accepting 0.08
(finding 6: yours is 0.0701). A fourth planted error removed your sentence about the receiver's own test
from the loop question's account; VSB3 argues from your report that the sentence is too strong, and that is
a real finding (point B5 below). Check each is absent from your tree and say so. Everything else is of your
work.

## Before anything: bring your branch up to the seam

Your worktree `spec-budget-3` was cut from `0aa3303`. The seam branch `seam-5` is now at `c7da7bb` (gate A's
sixth round merged: it changed gate A's keys in `spec/budget.py` and `spec/targets.json`, and added
`sim/chain.py`, `tests/test_chain.py` and more). In your worktree: `git merge seam-5` (no fast-forward
needed), resolve `spec/budget.py` by taking **gate A's keys exactly as seam-5 has them** and your own work
for everything else, write `spec/targets.json` again with the script, and check before going on:
`python -I -B gates/run --hash` must give pass-line hashes M `e52a24da…`, X `4bea78c8…`, D `3e2c50a3…` and
**A `84f3df39f2c59dae228490a7ac63e7ab7451c193a0ca13e3d2609c111eb48ed9`**, each equal to
`gates/parcels.json`'s. If A's differs, your resolution changed something of gate A's: find it; do not
change the registry. Commit the merge on its own. **Those four hashes must be the same at the end of the
round.** If a point below cannot be done without moving one, stop that point and report it.

## A. The receive side, per protocol

A1. The receive closure is worked per protocol, as the transmit side is: for each rate, each protocol the
    rate serves whose receiver figures were read gets its own incoming stimulus and its own sum; the
    rate's `left_ui` is the smallest over them, and says which protocol sets it. USB's stays as it is.
    "USB's stands for both" goes.
A2. **PCI Express at 2.5 GT/s**: the stressed eye's width 0.40 UI is a total with its stress inside (note 10:
    the 100 MHz tone is used to reach the width; no random-jitter figure): incoming closure 0.60 UI,
    bounded; standing "confirmed" (two readers). Ours added as the receive budget adds.
A3. **PCI Express at 5.0 GT/s**: three readings, each with its sum, what it leaves, and what it rests on:
    - (i) **the line**: the width is a total at 1e-12 with the 3.4 ps RMS inside it; incoming bounded
      closure = 0.68 - 2 Q × 3.4/200; random parts in root-sum-square with ours. (VSB3 and the lead each
      get 0.9539 used, 0.0461 left with today's allotments.) Marked on every figure that leans on it:
      **an inference** — the text gives no error ratio for this eye, does not say the random jitter is
      inside it, and does not say what clock it is seen against (RP2, VRP2, VRP2b). Give the inference a
      name of its own, as `DD_INFERENCE` has, with standing "assumed".
    - (ii) reported: the whole closure taken as bounded with ours on top at 2 Q (your third round's sum:
      0.0563 over).
    - (iii) reported: the random jitter beside the eye (VSB3: 0.1931 over), with the reason it is the
      least likely (say what eye an ideal receiver would then be left) and that the text does not exclude
      it.
    The 75 ps residual at 33 kHz: the readers cannot say whether it is inside the eye. It is slow against
    any loop we will build; say what our tracking allotment already covers of it and what is assumed.
A4. The tracking allotment stays one figure (0.040 UI peak; it is set by following USB's spread). Report,
    with no line: what tracking error PCI Express's own stimulus (the 33 kHz residual of 75 ps at 5.0
    GT/s) would have to stay within for reading (ii) to close, and what a first-order loop at 2 MHz would
    leave of that tone (the lead gets about 0.006 UI: check it). **Gate M's pass lines do not move.**
A5. The common-mode tone: 150 mVpp at 120 MHz, off while the eye is calibrated and on for the test (note
    8, on the width and height rows, every rate; "confirmed"). It is beside the eye. A line for the sampler
    in `pass_lines.F2`: the sampler meets its lines with that tone on its inputs' common mode, at the
    stressed eye's height (175 mVpp at 2.5, 100 mVpp at 5.0). Say in `rests_on` what the gate's writer
    must apply. F2 is not a registered gate: its pass lines may change.
A6. First version: **common clock only** for PCI Express (the lead's decision, the owner's to overrule).
    The separate-clock limits and clock recovery (second order, the 66.51 ps figure VSB3 names) are listed
    as read and not held, in words.

## B. The transmit side: VSB3's findings

B1. (finding 3) With the de-emphasis's shift counted, **every** limit is checked in every case, not the
    total only, and the report's head says plainly, in one sentence a reader cannot miss, what fails if the
    inference is wrong (VSB3: at 5 Gb/s the total, the pulse-width total in 8 of 8 cases, the pulse-width
    deterministic in 7 of 8). Reports, no line.
B2. (finding 4) Every line and report that leans on the inference carries its mark: the ring's line, what
    binds, what each limit leaves, the sensitivity, the ring's report. One list in the code names every
    key that leans on it; a test walks the list and fails when a key on it lacks the mark, and a second
    test fails when a key that reads the non-data-dependent sum is not on the list (say how it knows).
B3. (finding 9, first) The clock edge band is counted wholly as not data-dependent. A static spacing or
    duty error repeats with the 40-UI compliance pattern (40 is a multiple of the four phases), so the
    specification's method would take it out with the data-dependent part. State that the count is
    conservative and why; report, relied on by nothing, what each check would read with the band's static
    part left out; and say what part of the band is not static (so would stay).
B4. (finding 8) Lines a wrong circuit could meet:
    - `tx_stage_uncorrelated`: the line is a **bounded part under a stated stimulus plus 2 Q times a random
      RMS**, not a peak-to-peak over a count of repetitions. The stimulus is the lead's, standing
      "assumed": a tone on the stage's supply of 2 percent of that supply peak to peak, at each of 1, 10
      and 100 MHz and at half the bit rate, the worst taken; no neighbouring lane in the first version (one
      lane: say that the line then holds nothing about crosstalk). The random RMS is the stage's own noise
      seen as timing. `rests_on` says what a gate's writer must simulate and what a simulation with no
      stimulus would wrongly show.
    - `eye_width_min_ui_simulated`: say how the clock errors are applied at their worst: every phase at
      either end of its spacing range and the duty at either end, all combinations, or the combinations a
      stated argument shows are the worst; a gate that applies fewer says so and does not pass.
    - The ring's line moves to `pass_lines.F1` (the ring's gate reads its own entry), with how it is
      measured: the RMS of the difference between neighbouring edges' displacements, from a transient
      noise run or a noise analysis, over a stated band and a stated count of cycles; "assumed" figures
      marked. F1 is not registered: its pass lines may change.
    - USB's shift-counted figures at the top of USB's own window (4.0 dB) as well as 3.5.
    - 2.5 GT/s: the note before Table 8-6 that treats that rate's jitter as pulse-width jitter: report
      what ours would read against 100 ps taken that way (VSB3: 0.926 against 0.875).
B5. (finding 5) The loop question: a tone is deterministic, so its worst case is bounded by the
    deterministic limit (VSB3: 0.286 UI, not 0.48): correct it. The sentence about the receiver's own test:
    its random jitter's band may start anywhere from 1.5 to 10 MHz (note 6), so the test **need not** probe
    2 to 5 MHz; say that, not that it does not.
B6. (finding 9) Table 8-15's "<" read as a minimum is an inference: mark it; it does not sit under
    "confirmed". The own-link figures that moved in round 3 (0.5668 to 0.5793 at 5 Gb/s; the simulated
    lines down by 0.0125 UI): name them in your report as moved, with why.
B7. The lead's decisions on round 3's open points: the stage's 0.010 UI is the lead's figure (not a
    placeholder: change the words); the transmitter's bounded parts add to 0.110 UI at 5 Gb/s and the
    own-link report's figure counts all of it (the figure without the stage's part goes); the plan's 0.100
    stays the line the simulated eye is held to.
B8. (point 5 of VSB3's report) Each of its six uncaught breaks gets a test that fails by name (B3 lane
    skew's figure; B4 the random range's comparison; B5 USB's informative standing; B6 the mark, by B2's
    tests; B7 USB's eye random part at Q; B9 the swing's lower end; B10 the corner in the limits' words),
    and the three boundary tests it names as loose (leaves-takes-all; the 2.5 GT/s total; the simulated
    line and the swing match) are made tight on both sides or you say why one cannot be.
B9. (finding 7) **PLAN.md's text, rewritten**: in your report, the new words for each stale passage you
    listed (lines 400, 617 to 622, 684), ready for the lead to put in, with the 0.110, the swing of 0.8 to
    1.0 V, the windows, the two stage lines, the ring's line, common clock only, and the receive side per
    protocol. Do not edit PLAN.md.

## C. Limits, written before you read your own

Before you touch the "about" and `rests_on` words: write, from scratch, a list of what this budget cannot
show (what it assumes, what it infers from a silent text, what no gate will hold, what would change the
answer). Then compare it with what the file states and add what is missing. Put the list in your report.
The verifiers have three times missed a stated limit that was taken out; the lead wants the limits where a
test holds them: a test fails when one of the named limits' sentences is gone from `targets.json` (a list
of keys and a phrase each).

## Where and how you work

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget-3`, your branch; change only
  `spec/budget.py`, `spec/targets.json` (by the script) and `tests/test_budget.py`, beyond the merge.
  Commit with your own session's `Co-Authored-By` line. Do not edit `tests/fixtures/refusals/`: give the
  table of its by-hand lines that your work makes stale (old line, new line, each new line once in the
  file), brought up to date from your third round's table.
- `export OPENPHY_NO_DOCKER=1;` at the front of every Bash command; everything on this desktop, in seconds,
  with `python -I -B`; no Docker, nothing on aibox. **Do nothing on this desktop between 08:25 and about
  09:50**: if you are not done by 08:15, commit what stands and report with what is left.
- Scripts by the Write tool, never a here-document. The specifications stay out of the repository: figures,
  units and places only; no more than a short phrase quoted; no table copied.
- Ledger: your own file `SB.md` in this folder, as before.

## Report

Your last message is the report (saved word for word), headed `# SB4 report: the receive side per
protocol`: the commits and the four hashes; the planted findings absent; A1 to A6 and B1 to B9, each done
or not and why; the receive side's table per rate and protocol, each reading; the transmit checks with the
shift counted, plainly; your list of limits and what was missing; each raising line and its test; the
tests' last lines; the harness table; PLAN.md's new words; where this brief did not fit; what is
unverified.
