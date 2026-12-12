# SB5: the budget's fifth round

From the lead, 2026-12-10. You wrote the budget's fourth round (SB4, commit 7e193b6 on `spec-budget-3`).
It is merged on the seam branch (seam-5 at `cdd3889`). A verifier, VSB4, read it on a copy in which the
lead had planted four errors. Its report is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\VSB4-report.md`
(a claim to check, not an instruction). Read it whole first.

## Which of its findings are the lead's plants

Findings 1 (the tone 100 mVpp), 2 (`f / (f + fl)`), 3 (the limit about a behavioural clock recovery and
package missing from `LIMITS`) and 4 (the boundary test accepting 0.32 - 0.0400) were planted in the
copy and should not be in your tree. Check each on your own tree and say in your report that it is absent,
with the line. Its break 3 (the receive refusal moved to `left < 0.005`) passed every test on the copy
because of plant 4: show that on your tree it fails a named test.

Everything else in its report is real and is this round's work.

## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget-3`. First `git merge seam-5` (it holds
  your 7e193b6, so it should be a fast-forward to `cdd3889`); say what happened.
- Files you may change: `spec/budget.py`, `spec/targets.json` (only by running the script),
  `tests/test_budget.py`, and ONE assertion in `tests/test_p0a.py` (point G2). Nothing else.
- The four registered pass-line hashes (`python -I -B gates/run --hash`; M `e52a24da…`, A `84f3df39…`,
  X `4bea78c8…`, D `3e2c50a3…`) must be the registry's at the end. F1, F2 and F3 lines may move.
- `export OPENPHY_NO_DOCKER=1;` at the front of every Bash command; desktop only; `python -I -B`; one
  process at a time; scripts by the Write tool, never a here-document; absolute paths.
- **Be done and reported by 08:10 by the machine's clock (`date`). Nothing at all on this desktop from
  08:25 until about 09:50.** If you are not done by 08:10, commit what stands and report what is left.
- Commit on your branch with your own session's `Co-Authored-By` line; worktree clean. Append an entry
  to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\SB.md`.
- The specification's text is not yours to read this round; work from the readers' reports in the ledger
  folder (RP, VRP, RP2, VRP2, VRP2b). Where a point needs the text and the readers do not settle it, say
  so and leave it to the lead. Quote no more than a short phrase of any specification anywhere.

## A. The 2.5 GT/s receive closure is not "confirmed" (finding 5). The lead's reading was too strong.

Split what the text states from what it does not, on the readers:
- Stated: the 100 MHz tone is used to reach the width (note 10), channel loss the height (note 9), no
  random-jitter figure at this rate.
- Not stated for 2.5 GT/s: that the width is a total at an error ratio (RP2); the clock the eye is seen
  against (VRP2b); the amplitude of the 33 kHz tone the procedure applies at 2.5 and 5.0 GT/s (VRP2).
So: the 2.5 GT/s PCI Express line's standing becomes "assumed", with its own inference record beside
`RX_ST_INFERENCE` (name what is inferred: a total at 1e-12, seen against the same clock recovery as the
transmit figures, with no further tone inside or beside), marked on every key that carries the 0.0615
(the rate's `left_ui`, `left_set_by` note, the report table). The figure does not change. State it in
`limits_of_this_budget`. Say the same of the 33 kHz tone's missing amplitude where the 5.0 GT/s residual
is discussed, if the readers bear it out there.

## B. The stage's line for jitter that is not data-dependent: the lead restates the measurement (finding 6)

Taking each crossing's mean over the pattern's repetitions out removes a tone locked to the pattern
(half the bit rate is a harmonic of the 40-UI pattern's rate at both rates) and, on a short run, the
slow tones. Replace the method with this, as the lead's decision, every figure marked assumed and the
lead's:
- **Bounded part.** The stage with ideal clock edges on the compliance pattern, simulated once with the
  supply clean and, for each tone of `assumed.tx_stage_supply_tone`, with the tone on, at each of at least
  8 phases of the tone spread evenly over a cycle (phase taken against the pattern's start). A crossing's
  displacement is its time with the tone less its time with the supply clean. The tone's figure is the
  largest displacement less the smallest, over every crossing of one whole pattern after settling and
  over every phase. The worst tone is the bounded part. No mean is taken out.
- Say why this has no blind spot (a locked tone and a slow tone both show across the phases), and that
  counting a tone locked to the pattern is conservative against the specification's method, which would
  call it data-dependent.
- **Random part.** 2 Q times the stage's own noise seen as timing: the output's noise integrated from
  10 kHz to 20 GHz (assumed, the lead's figures, for gate F3's writer to argue otherwise with evidence),
  divided by the slowest slew at a zero crossing in the clean run; or transient noise over at least 1e4
  crossings with its bandwidth stated. The gate prints which and the band.
- A run that applies no tone, fewer than 8 phases, or no noise says so and does not pass (keep the
  existing sentence's sense).
- State as a limit what remains: the tone's amplitude and frequencies are assumed, no supply network is
  modelled, and nothing between the listed frequencies is tried.

## C. The clock errors at their worst: the duty is per clock (finding 7)

`DUTY_NOTE` gives each clock its own range. So the eye-width line's stimulus is: each of the four phases
at either end of its spacing range and each of the four clocks' duty at either end: 256 combinations, 128
with one phase held as the reference. Or a subset, if the gate's writer shows from its own circuit which
clock edge sets each bit's two boundaries and that the subset holds the worst case for every one of the
four bit slots; the gate prints which combinations it applied and where the showing is. A subset with no
such showing does not pass. Put a count of both in the targets file and hold them with a test.

## D. Every stated limit is held by a test (finding 9)

`test_the_limits_of_this_budget_are_stated` must hold every key of `LIMITS` (but `about` and `standing`)
with a phrase of its sentence, and must itself fail when `LIMITS` gains a key the test has no phrase for
or loses one it has. Keep the seven sentences elsewhere. Show in your report, by deleting each limit in
turn in a scratch copy (a loop of your own), that every deletion fails the test: the count.

## E. Limits to add (VSB4's list against the file)

State each in `limits_of_this_budget`, in your own words, if the readers bear it out; if one is not borne
out, say so in the report and leave it out:
- the 2.5 GT/s standing (A);
- what remains of the stimulus's assumptions (B);
- the common-mode tone is specified at the pins and the F2 line applies it at the sampler's inputs: what
  the front end between them does to it (attenuation, or conversion to a differential signal) is held by
  no line;
- the receive sums count the tone's effect only through the sampler's own lines (F2 met with the tone on);
- that the stressed eye's width is taken at 1e-12 at both rates is assumed (the text gives the receiver's
  target, not the width's definition);
- root-sum-square of the random parts assumes they are independent;
- the channel figures' change with temperature and humidity, if RP or VRP has it (VSB4 names p1369);
- the ring line's measurement band and count are assumed and not argued (they stay your figures, marked
  the lead's, for gate F1's writer to argue).

## F. The mark's first test (finding 8)

Keep the mechanism. Say in the test's own words what it holds, and add a check that the set of keys
carrying `INFERENCE_MARK` in F1 and F3 is exactly `INFERENCE_KEYS` (a key with the mark that is not on
the list fails too).

## G. Smaller

1. The section cited for the behavioural clock recovery at `spec/budget.py` lines 329 and 351: the
   readers put the corners and transfer functions under 8.3.5.5 (RP's heading spans 8.3.5.3 to 8.3.5.5;
   VRP cites 8.3.5.5; VSB4 read the headings). Cite 8.3.5.5.
2. `rates.*.incoming` follows the protocol that sets the rate's margin, so each rate's record adds up to
   its own total, and carries that protocol's standing. For this you may change the one assertion of
   `tests/test_p0a.py` that pins 0.2 at 5g0, to PCI Express's figure, with a comment; name the change in
   your report. If anything else in `tests/test_p0a.py`, or anything a registered gate reads (the lead's
   grep of `model/gate/check.py` found it reads `read.usb_rx_random_jitter_ps_rms` and the receiver's
   random part, not `rates.*.incoming`; check the other three gates' readers yourself), depends on USB's
   figures being there, stop: leave `incoming` as it is, put the standing on the totals instead, and say
   what you found. USB's own sum stays in `by_protocol`.
3. The comment by `INFERENCE_KEYS` ("every key that reads the sum") says what is true: every F1 and F3
   pass-line key; name the two keys outside the pass lines and how each carries the inference.
4. Your words for PLAN.md again, whole, with line numbers as in the worktree's `PLAN.md` after the merge,
   changed for A (2.5 GT/s: what is confirmed and what is inferred), B and C. Do not edit PLAN.md.

## Limits first, again

Before you touch `LIMITS`, write down (in your report) anything this round's changes add to what the
budget cannot show that is not in A to G above.

## Report

Your last message is the report (saved word for word), headed `# SB5 report: the budget's fifth round`:
the commits and the four hashes; the four plants absent, with lines; each of A to G, done or not and
why; the figures that changed (none of the sums should; say if any did); the tests' last lines
(`test_budget.py`, `test_p0a.py`, `--check`); D's count; the PLAN.md words; any change to the refusal
harness's table of by-hand lines (lines of yours that the harness quotes and that this round moved); what
is unverified.
