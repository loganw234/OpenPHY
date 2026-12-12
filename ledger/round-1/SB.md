## 2026-12-10 05:01:20 -0700 | Transmit budget rebuilt; commit 8d07a39 on spec-budget

Measured: spec/pad.py (exact model) gives 5 Gb/s top capacitance 0.972910 / 0.955269 (3.5 / 6 dB), the eight
losses 0.0271 0.0447 0.0174 0.0288 0.0136 0.0224 0.0087 0.0144 (BQ table A.2, all within 1e-4), orders 6 and 7
equal to 3e-14, a 0.05 / 0.07 shift of any one boundary costs 0.05001 / 0.07002. python -I spec/budget.py writes
the targets with the transmit lines absent; --check matches. gates/run --hash identical before and after for M,
A, D, X (gate and pass-line hashes). Tests: test_refusals_harness + test_budget + test_p0a, 105 run, OK (1
skipped). Break harness: spec/budget.py 31 of 31 caught, spec/pad.py 21 of 21 caught (kept under
tests/fixtures/refusals/removal-run-sb-*.txt). A first harness run with --only spec/budget.py also pulled in a
gates/run mutant whose text names spec/budget.py and started gates/run's long tests on the desktop; stopped after
about 4 minutes by its task (PIDs 70404, 36000, 40640, 66848 confirmed gone), its temp copy removed; --file added.
Believed: the capacitance sits at the die (targets.json does not say; GF3's draft, BQ and VBQ all put it there).
For: the lead (report in SB's last message).

## 2026-12-10 05:28:43 -0700 | Second round, with the lead's correction; commit 04bde14 on spec-budget

Measured: tx_bounded_ui_pp worked out per rate: 5 Gb/s 0.0875 (the smallest pulse binds: 1 - 0.9 - 5 x 0.0025;
the eye leaves 0.1093, the deterministic limit 0.15), 2.5 Gb/s 0.100 (the plan's; the eye leaves 0.1093). Stage
0.0175 UI at 5 Gb/s, 0.045 at 2.5. Simulated lines at 5 Gb/s 0.8951 0.8854 0.8837 0.8678, at 2.5 0.8913 0.8864
0.8856 0.8776; eye at 1e-12 0.7718 / 0.7593, with the pad's loss 0.7271-0.7544 / 0.7369-0.7506; all equal to the
lead's expected figures. Sensitivity at 5 Gb/s: stage 0.0225 at 0.3 ps, 0.005 at 1.0 ps. gates/run --hash
pass lines of M, A, X, D unchanged. Tests: test_refusals_harness + test_budget + test_p0a, 118 run, OK (1
skipped). Break harness: spec/budget.py 58 of 58, spec/pad.py 21 of 21 caught, each run starting only
tests.test_budget (and tests.test_p0a for budget). Desktop booked B1001 05:20-06:10, released 05:28.
Incident: at about 05:17 a 'mutate.py run --help' (meant to read the options) was taken as a full run: it ran
the clean tree of spec/profile.py and spec/extractors.py and had begun gates/run's clean-tree tests when stopped
by its task id after about two minutes; no process of it was left, its temp copy openphy-mut-p316yhmu removed.
mutate.py now refuses an unknown argument and will not start gates/run's tests without --with-gates-run; tests
hold both.
Believed: that the random part of a lone pulse's width counts against the 0.9 UI limit (the lead's reading, not
a document's).
For: the lead (report in SB's last message).


## 2026-12-10 06:36 USMST, SB: SB3, the transmit budget on the specifications' terms

Worktree OpenPHY-parcels/spec-budget-3, commit 8a02ebe (from 0aa3303); spec/budget.py, spec/targets.json,
tests/test_budget.py only. PCI Express's limits from Revision 6.0 Table 8-6 (figures, confirmed); Q(1e-12) for
the 5 sigma; two stage lines: data-dependent 0.030 at 5 / 0.045 at 2.5 (the plan's 0.100 less the band), not
data-dependent 0.0124 at 5 (pulse-width total binds) / 0.0543 at 2.5 (uncorrelated total binds), allotment
tx_stage_uncorrelated_ui_pp 0.010 (SB's placeholder, the lead's to set); ring line 0.569 ps RMS at 5 (0.853
leaves nothing for the stage). Swing 800-1000 / 400-1000 mVpp; de-emphasis windows; USB reported, nothing bound,
tMIN-PULSE-Dj 0.96 missed (1 - 0.070 = 0.930). Receive side reported, not applied: PCI Express's stressed eye
would leave -0.0563 UI at 5 and 0.0615 at 2.5. Loop question: up to 2.5x uncounted at 5, none at 2.5.
Measured: 57 budget tests OK; --check clean; M/A/X/D pass-line hashes unchanged (e52a24da, 93ce961d, 4bea78c8,
3e2c50a3). 25 by-hand lines in tests/fixtures/refusals/mutate.py quote lines now gone (listed in the report;
not edited, harness not run).
Believed: that the de-emphasis shift is data-dependent jitter (an inference, standing assumed); 0.010 for the
stage's uncorrelated part.
For: the lead (report in SB's last message).


## 2026-12-10 07:05 USMST, SB: SB4, the receive side per protocol

Worktree OpenPHY-parcels/spec-budget-3: merge of seam-5 (c7da7bb) as 166e837, clean, no conflict; work as 7e193b6.
Receive closure per protocol: 2.5 Gb/s PCI Express 0.0615 left (confirmed); 5 Gb/s PCI Express reading (i)
0.0461 left (an inference, RX_ST_INFERENCE, assumed), (ii) -0.0563, (iii) -0.1931 reported; USB 0.3435. The
33 kHz residual: a 2 MHz first-order loop leaves 0.0062 UI. F2 gets the common-mode tone line; F1 the ring's
line. With the shift counted, 5 Gb/s fails pulse-width total 8/8, pulse-width deterministic 7/8, total 4/8.
Own link counts 0.110 (0.5893 used at 5). Loop question: 0.286 UI at 2 MHz, 0.375 as f falls.
Measured: 65 budget tests OK, test_p0a OK, --check clean; M/A/X/D pass-line hashes e52a24da, 84f3df39,
4bea78c8, 3e2c50a3 after the merge and at the end. Harness by-hand lines stale: 25, as in round 3 (not edited).
Believed: reading (i) of the 5.0 GT/s stressed eye (the lead's decision, an inference).
For: the lead (report in SB's last message).


## 2026-12-10 07:27 USMST, SB: SB5, the budget's fifth round

Worktree OpenPHY-parcels/spec-budget-3: git merge seam-5 fast-forwarded to cdd3889; work as 1b8c164.
2.5 GT/s receive closure now assumed (RX_ST_INFERENCE_2G5, RX_MARK on left_note and the report table);
rates.*.incoming follows the protocol setting the margin (test_p0a line 389 changed to 0.4408, commented).
Stage measurement restated (clean run, 8+ phases, no mean out, 10 kHz-20 GHz noise); clock errors 256/128.
LIMITS 28 keys, each held; 8 added. Mark test holds the exact set. 8.3.5.5 cited.
Measured: test_budget 65 OK; test_p0a 67 OK (skipped 1); --check clean; M/A/X/D hashes unchanged; scratch
loop deleting each limit: 28 of 28 caught; VSB4 break 3 (left < 0.005) fails
test_a_receive_side_that_does_not_close_names_the_protocol. No sum changed.
Believed: that a tone at 8 phases against a clean run leaves no blind spot (argued, not simulated).
For: the lead (report in SB's last message).


## 2026-12-10 07:50 USMST, SB: SB6, the budget's sixth round (small)

Worktree OpenPHY-parcels/spec-budget-3: git merge seam-5 fast-forwarded to 3358a72; work as cf4034e.
45 texts pinned whole by SHA-256 in tests/test_budget.py (33 limits, 3 inference records, 9 method notes and
rests_on). Corners and the supply tone built from CDR_CORNER_MHZ and ASSUMED (texts unchanged by it). Five
limits added, 7.6 percent in supply_tone_stimulus. C1-C3 mended.
Measured: test_budget 66 OK; test_p0a 67 OK (skipped 1); --check clean; hashes M e52a24da, A 84f3df39,
X 4bea78c8, D 55068ad5; leaf comparison: 0 numbers changed; VSB5 breaks 2, 4, 7, 8, 10, 11, 13, 16 each
fail test_the_pinned_texts_are_whole. No by-hand harness line moved.
Believed: 1 - cos(pi/8) is the worst under-read of a sinusoid's peak to peak by 8 even phases.
For: the lead (report in SB's last message).
