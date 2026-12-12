# Parcel M, second round: the gate changed after your report

From the lead, 2026-12-09. Read this whole, then `lead.md` from the entry headed "Commit e1770ac ... gate M
reworked" to its end. Your first report is the reason for most of what changed. Your worktree and branch are
as you left them (`OpenPHY-parcels\M`, `parcel-M` at 42271f5).

## What changed in the gate (commit named at the foot of this file)

Your files are still everything under `model/` except `model/gate/`. The gate is the lead's; do not change it.

1. **Check 3b runs eight seeds, 101 to 108, and every line must hold on every seed.** Your finding. You have
   not run these seeds; do not choose a setting on them. If you search again, search on other seeds and say
   which.
2. **Check 3b holds its lines at 0.0121 and 0.0157 UI rms** (the incoming jitter, and that with the
   receiver's own allotment in quadrature). **At the paper's 0.0375 it reports and holds nothing.** This makes
   the check easier and was decided after your report; `authority.json` (`gate_choices.check_3b`) and the
   gate's README give the reason. If you think the reason is wrong, say so in your report: that is wanted.
3. **3b's control is on the worst error alone**, and prints the floor of the repeating part.
4. **Check 1b brings the tone in smoothly** and counts from two periods on. Your finding; the lead's run of
   the stub gave your three figures to the digit.
5. **Check 2 fails a trace that passes the limit at any offset. Check 3a runs all three settings. Check 3c
   fails a loop that neither holds nor loses lock.**
6. **Your model runs in a process of its own.** What it prints is shown as `model said:`. It must not write
   any file, start any process, or read anything outside `model/`; a verifier will read `model/` for that.
7. The gate's stimulus figures are all in `authority.json` under `gate_choices`.
8. The passing stub's setting now has your setting's figures. That binds you to nothing.

## What is asked

A. Bring `parcel-M` up to the commit named below (merge `main` into it; do not rebase away your commits). Run
   the gate on your model and setting. It must pass by the one command, and the one command's tests must be
   run to their end this time. Run it on aibox so it does not take 25 minutes of the desktop:
   `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run` (brief-machines.md; book it). Keep the
   whole output.

B. **The wrap test you lowered.** At a divider of 2 and of 4 your test read a slope 4.6 percent high at
   1500 ppm and you lowered it to 800 ppm without finding why. Find why. The lead has a guess and you are
   asked to refute it, not to adopt it: that the loop was still catching up when the slope was read (the same
   gains in code steps are a slower loop at 128 and 256 steps a UI). One run that shows the error against
   time settles it either way. Then put the test back at 1500 ppm with a reading that is right, or say in
   the README what limits it. If it is a fault in the model at dividers of 2 and 4, that matters for every
   rate but 5 Gb/s, so say so plainly.

C. **A rate, not a pass.** For your setting, at each of the gate's three jitter levels, over at least 64
   seeds that are none of 101 to 108: on how many runs is each of 3b's three lines missed, and by how much at
   the worst? One table. This is what the seam with F4 and the budget will be argued from.

D. **The demands at their edge.** You wrote that a slower update, a smaller step or one more word of latency
   each misses a line. Say for each, against the gate as it is now (two held levels, not the paper's): does
   it still miss, on how many of the 64 seeds? If one of the three demands turns out not to be needed at the
   jitter the budget assumes, F4's job is easier and the lead needs to know.

E. Update `model/README.md` and your tests for whatever changed. Your 18 breaks must still be caught; run
   `mutate.py` on aibox.

## What is not asked

No setting for other rates. No fit of the low-frequency gap. No change outside `model/`.

## Rules, as before

Ledger entries in `.ledger/round-1/M.md` from `date`, with Measured / Believed / For. Book runs of ten minutes
or more in TimeSheet as `OpenPHY/M`. Nothing of ours runs on the desktop from 08:30 to 11:30 on Thursday
2026-12-10, nor from 14:30 Thursday to 06:00 Friday; nothing in Docker there after 01:30 tonight. Heavy runs
go to aibox, at most three busy threads at once. A run you expect to pass an hour comes back to the lead
instead. Report as before: blocking question first; what you did; what you measured with the command that
prints it; what you did not do.

Commit to merge from: **bbc7401** on `main` ("Seam: gate M runs the model apart, holds 3b on eight seeds; one
thread a program"). A further seam commit will follow tonight that touches the gate's README, two helper
functions in check.py (the gate closes its own process to others on Linux, and shows control characters in
what a model prints as escapes) and tests; it changes no check, no line and no stimulus. You need not wait
for it, and need not merge it.

What the lead has already run, so that you know what to expect and can say if you see otherwise: in a checkout
holding e1770ac, your branch and the new gate, on aibox,
`python3 -I -B model/gate/check.py --model model/loop.py --setting model/setting.json` ended "28 passed, 0
failed, 0 with no pass; 380.0 million UI simulated in 390 s" and "GATE M: PASSED". At the paper's jitter
(reported, no line) your model was inside every line on 8 of 8 of the new seeds. That run is the lead's and
is no substitute for A: the one command, from your branch with main merged, tests to their end.

Two facts about the machines since your first round: env/run now holds each program in the image to one
OpenMP thread, and a model's process that prints a carriage return or tries to write to the gate's output
through /proc will find both shown or refused; neither should touch an honest model.
