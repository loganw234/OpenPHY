Saved by the lead from WF1b's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WF1b is the verifier of gate F1 (the ring's gate,
cells/ring/gate/) after its second revision round, on a copy of the gate's branch the lead had planted
errors in. The key to the plants is key-WF1b.md; the score is in lead.md. The reading was made with the
lead's message of 22:19 asking for a table of figures. The message's first line, before the report's
title, is the agent's own closing remark. The report's "&lt;", "&gt;" and "&amp;" are as the message
carried them.

All data gathered; both aibox bookings released; time 23:02. Writing the final report now.

---

# WF1b report: gate F1 after its second revision round

Verifier WF1b. Gate F1 (`cells/ring/gate/`) after round GF1R2. I ran the gate's tests twice, `fail_speaks` and `pass_ring` (run 1), then my probes, module/stream probes, 18 breaks of my own plus 5 of the harness's remade, `fail_slow`, and the whole break harness (run 2), all on aibox in the pinned image through the start gate; everything else I read on the desktop. aibox load was about 10-13 through both runs.

## Findings, most serious first

**1. A process the generator leaves behind can write a line into the reader's output stream; the README states only that it can rewrite work files.** (`work\b\wf1b\inject_stub.py`, run 2 `inject_out.txt`/`inject_log.txt`.) My probe generator wrote the `fail_speaks` netlist (the gate refused it at 5b and ended `GATE F1: NOT PASSED`, exit 1 — correct), then double-forked a `setsid` child. That child could **not** open the gate's own `/proc/<gate>/fd/1` (`PermissionError`, from the gate's `PR_SET_DUMPABLE 0` — rule (c) works), but it **could** open the gate's parent's fd 1, and 0.061 s after the gate exited it wrote `GATE F1: PASSED` into that stream — the same stream a reader of the run sees. `inject_out.txt` ends with the gate's `NOT PASSED`, then `the gate exit 1`, then a spurious `GATE F1: PASSED`. README 182-184 states only "could rewrite the gate's work files"; it does not state that a leftover can inject into the output stream through a process above the gate. Scope, stated plainly: against `gates/run`'s rule (exit 0 **and** last line `PASSED`) this does not flip a verdict (the gate's own exit stays 1), and for a control the extra line makes the output differ from the kept run, so the control would fail the comparison — it does not help a parcel there. But the lead's point-9 rule is "nothing but the gate decides what a reader of the run sees," and a human or a text-only reader sees a `PASSED` last line the gate did not print. The gate does not detect it, and the README does not name it.

**2. A failed 8a or 8b stopping the judgement is untested, though the README and authority say all four controls stop it.** `tests/test_revision.py` `Check8.test_a_failed_control_stops_the_judgement` (574-584) has three cases: 8c (floor at half the figure) and 8n (twice, and half) — **no 8a and no 8b case**. README 300 and 303-304 say "If a control (8n, 8a, 8b or 8c) fails, 8 is printed `NOT JUDGED`". My breaks W2 and W3 (make a failed 8a / 8b not stop the judgement) are **uncaught** by the suite (run 2 `mybreaks.txt`). The code is right today — probe 5 (`probes.txt`) shows an 8a or 8b fault does drive `FAIL 8a`/`FAIL 8b` and `FAIL 8 … NOT JUDGED` — but a regression removing that passes every test.

**3. The 8n window is wider below than the README and authority state.** `noise_control_ok` (check.py 771-775): `1.0 / factor ** 2 <= ratio <= factor`, so with factor 1.1 it accepts ratio in **[0.826, 1.1]** (1/1.21 to 1.1), not [0.909, 1.1]. README 214 ("`2 x 4kT/R` within `jitter.noise_control.factor` (1.1) either way"), README 261-262 ("within a factor of 1.1 either way") and authority `jitter.noise_control.about`/`8n.about` all say a factor of 1.1 either way. Probe 1 confirms: ratio 0.83 → pass, 0.826 (1/1.21) → pass, just below → fail. `test_noise_control` (304-312) has cases ×1, ×1.05, /1.05, ×2, ×0.5, NaN — none in (0.826, 0.909), so my break W4 (widen the lower edge to 1/factor³) is uncaught. A reference stage reading 0.85× the hand figure passes 8n though the stated limit says it should fail.

**4. A kept-run figure in the README is wrong.** README 483 lists the `fail_unequal` check-4 lower bounds as "0.01367, 0.01457, 0.01539"; the kept `controls/fail_unequal.txt` run it describes reads the middle one as **0.01475** (the other two match). A digit transposition. (My run compared only `fail_slow`, which matched byte for byte under `steady()`; `fail_unequal` I read.)

**5. A value that decides a verdict is not in `AUTHORITY_NUMBERS`, against the README's own claim.** README 118-121: "Every value of [`authority.json`] that decides a verdict is named in `check.AUTHORITY_NUMBERS` and must be there, a finite number of the right kind." Probe 7 (`probes.txt`) lists, not in `AUTHORITY_NUMBERS`: `supply_options.core_regulated.slow_v` (0.9), `.fast_v` (1.0), `.also_reported_at_slow_v` (1.0), the `io_regulated` voltages, `supply_options.order`, and `netlist.devices`/`params`/`sky130A_devices`/`sky130A_params`. The supply voltages decide a verdict: check.py 1121-1130 judges reach, cover, the controls, jitter and spacing at `volts[claimed option]`. A wrong-but-valid number (say `io_regulated.slow_v` set to 0.9) would judge the ring at the wrong supply with no FAIL naming it; a missing one raises and ends on the generic error line, not a clean fault. The netlist allow-lists (which decide 5b) are likewise unguarded.

**6. "These are all of the gate's own lines" omits two that decide a verdict.** README 122-131 enumerates the gate's lines but lists only `jitter.max_step_factor`; it omits `oscillation.max_step_factor` and `spacing.max_step_factor`, both in `AUTHORITY_NUMBERS` (check.py 242, 250) and guarded (AUTH_EDGES 612, 620). The enumeration is presented as exhaustive.

**7. The Endings tests cannot tell a guard from a crash.** The gate's unexpected-error handler (check.py 1621-1624) returns exit **2** — the same code as the `--jobs` guard (1020-1023) and the `--only` guard (1036-1038). `Endings.test_no_jobs` (765-771) asserts only `(code, err) == (2, b"")` and last line `NOT PASSED`; `test_an_unknown_part` (757-763) the same for a bad `--only`. My break W13 (change the jobs guard from `< 1` to `< 0`) lets `--jobs 0` through to `ThreadPoolExecutor(0)`, which raises `ValueError` → the error handler → exit 2 → `test_no_jobs` still passes (confirmed in `break13.txt`: `test_no_jobs … ok`). My break W14 (valid `--only` returns 0 instead of 3) is uncaught too: no test asserts a valid `--only` run's exit 3 (probe 8 shows the real gate gives exit 3). So neither guard is actually pinned.

**8. Stale text in `authority.json`.** `jitter.about` still states the **superseded** ruling — "(iii) Its one-sided bounds … are held against the line: PASS when the upper is within, FAIL when the lower is above" — not the lead's ruling of half the line / twice the line (which is in `ruling_note` and README 293-304), and it lists the controls as "(8a, 8b, 8c)" and "If any of 8a to 8c fails the figure is not judged", **omitting 8n** (confirmed by script: `jitter.about` has no "8n", has "PASS when the upper is within"). A reader consulting the authority file for the rule gets the old rule and the wrong control set.

**9. Two statements about the injected noise's spectrum are false (as WF1 found, still not mended).** README 245-246 and authority `count_note` say the sources are "white to about 50 GHz"; `bench.noise_sources`' docstring (bench.py 487) says "its density below 1/step is the one asked". A piecewise-linear current through independent values every Δ=10 ps has density S·sinc⁴(f·Δ) (my `pwl_spectrum.py`, 21:34): 0.996 at 2.5 GHz but **0.164 at 50 GHz**, half at 31.9 GHz, zero at 100 GHz. The effect on the figure is small (about 1.2 % in rms by the README's own 1/f² shares), but the stated claim is wrong, and the README attributes "50 GHz" to WF1, who had called it loose.

**10. `test_cover` has no NaN case, though README 143-144 says each decision's test has one; and `cover_ok` passes NaN ends.** `test_cover` (test_gate_f1.py 294-304) cases: spans, not down, not up, not monotonic, a hole, falling-monotonic, never-oscillates — no NaN. Probe 3: `cover_ok` on a summary with NaN `fmin`/`fmax` and contiguous+monotonic forced returns `(True, [])`, because `NaN > band[0]` and `NaN < band[1]` are both false. In the live path a NaN frequency makes `sweep_summary.monotonic` false (probe 3), so cover fails there, and the waveform reader refuses non-finite entries — so this is latent, not exploitable today, but the README's "a NaN case in each decision's test" is untrue for check 3.

**11. The harness counts an ERROR as a catch.** `tests/breaks.py` line 757: `newly = … res[n] in ("FAIL", "ERROR") …`. A break that makes an aimed test raise (TypeError, etc.) counts the same as one caught by an assertion. So "199 of 199" does not distinguish an assertion from an error. (In my own 23 breaks none was caught only by an error — all catches were `AssertionError` — but the harness's count does not separate the two.)

Minor, stated for the record: `jitter_verdict` (check.py 757-768) passes a zero or negative rms silently (probe 2: "zero everything"→pass) and does not re-check that `pass_share < fail_multiple` (probe 2: pass_share above fail_multiple → pass); `floor_ok` passes a negative floor (probe 3). None is reachable from a real waveform. `jitter_verdict`'s `0.5` and `noise_control_ok`'s `1.1` can be replaced by literals equal to today's authority with no test failing (breaks W16, W17 uncaught) because the tests pass those parameters explicitly; both literals match the authority today, so latent.

## Point 7, table 1 — my limits (`work\my-limits.md`, written 21:35-21:40 by `date`, before I read the README's limits)

Every item ends "stated at …" with the README's words, or "a finding". (G = generator/scope, R = reach/cover, S = spacing/check 4, J = jitter/check 8, P = reports.)

| Item | Ending (README words quoted, or finding) |
|---|---|
| G1 schematic only, no layout | stated at README 430-431: "Layout: everything is on schematic (D13's line is the schematic screen; the extracted line binds later, in parcel L)." |
| G2 default profile/generator not in the tree | stated at README 490-491: "`profiles/*.standin.json` are the gate-writer's stand-ins for parcel A's profiles, which do not exist yet" |
| G3 ideal supply, regulator not simulated | stated at README 428-429: "the supplies are ideal" / "The regulator: D12's options are ideal supplies at the voltages in `authority.json`." |
| G4 interpolator load is a linear capacitor | stated at README 432-433: "The interpolator: its load is a linear capacitor … F4's real cell replaces it at the seam test." |
| G5 stops at first FAIL unless `--all` | stated at README 441: "After the first failed check, the checks after it (unless `--all`)." |
| G6 only the claimed option judged, others reported | stated at README 65: "The claimed option is the one F1 is held to; the other is reported." |
| G7 a leftover process outside the session | stated at README 182-184 ("rewrite the gate's work files"), but the **output-stream** reach is **a finding** (finding 1) |
| G8 the prediction is printed, not judged | stated at README (check 5a report lines; prediction read only for its own arithmetic) |
| G9 5c sees only that sizes change | stated at README 442-443: "5c sees only that the sizes change; the lead's verifier, reading the generator, sees how." |
| G10 kit models trusted as pinned | stated at README 191: "The kit's own model files are trusted as pinned (`env/run --check`)." |
| R1 reach on a 13-point grid | stated at README 437-438: "a top between two points, which can only make reach fail" |
| R2 holes under 100 mV unseen | stated at README 437: "a hole narrower than 100 mV" |
| R3 oscillation/swing not a criterion | the gate checks oscillation; stated at README 207 (min swing) / `proposed_pass_lines` |
| R4 typical corner not run | stated at README 412: "the **typical** corner is not run at all." |
| S1 check 4 at three line frequencies, slow corner | stated at README 436: "The spacing between the three frequencies of the line, and at the fast corner." |
| S2 mismatch beyond the kit's model | stated at README 434-435: "Mismatch beyond the kit's model, and a split of devices … the lead's verifier" |
| S3 centre = nominal run | stated at README 358-359: "mismatch moves a phase as often one way as the other, so the nominal run is the mean, with no sampling error" |
| S4 pooled by symmetry | stated at README 360-361: "the ring's symmetry gives every phase the same spread, and one sd is pooled over the eight phases" |
| S5 check 4 sees no random noise | stated at README 324: "check 4 sees mismatch in the static spacing only." |
| S6 split of devices into instances lowers modelled spread | stated at README 390-399: "a parcel can lower its figure by splitting devices" |
| S7 the ps line is derived, only the turn is judged | stated at README 424: "Check 4 judges the share of a period, so its ps figures are at the frequency reached." (the ps values in `targets.json` are not independently checked — noted) |
| S8 tuned within 2 % of the line frequency | stated at README 422-424: "within `spacing.tune_tolerance` (2 percent) of the line's frequency" |
| J1 one rate (5 Gb/s, 1.25 GHz) | stated at README 425-426: "The jitter at ring frequencies other than 1.25 GHz (the line is at 5 Gb/s only) … not measured" |
| J2 nominal devices, no mismatch | stated at README 418: "The jitter with mismatch: check 8's ring has nominal devices." |
| J3 noise taken at the balanced point, white, stationary | stated at README 312-315 |
| J4 the eight sources independent; common part dropped | stated at README 247-249: "a stage's two outputs' noise in fact has a common part … which the transient does not have" |
| J5 sources not white to 50 GHz | **a finding** (finding 9) |
| J6 flicker left out | stated at README 317-321 |
| J7 one noise seed | stated at README 252-253: "one noise seed (`jitter.seed`, 1)" |
| J8 the conversion is an unchecked model | stated at README 296-298, 321-322: "Nothing in this toolset checks the conversion: no pnoise to compare with." |
| J9 8a to a factor of 2, 8b linearity only, at ~74× the density | stated at README 285-290 |
| J10 8n holds the reading, not the operating point | stated at README 266-268 |
| J11 band/count (10 kHz–2.5 GHz, 1e5 cycles) assumed | stated at README 325, authority `count_note` |
| J12 a larger `noise_step_ps` lowers the figure | guarded only above 0; **a finding in part** — the sinc⁴ falloff (finding 9) and no upper guard on the step (noted; 0.74 of rms at 200 ps by my `step_share.py`) |
| J13 PASS needs half the line | stated at README 293-295, 322, 417 |
| J14 the hand model's known faults | stated at README 277-279 |
| P1 phase noise from a formula, experimental | stated at README (check 7 report); authority `phase_noise.about` |
| P2 the other option and sky130 reported only | stated at README 65, check-7 report lines |

## Point 7, table 2 — the writer's cited lines, with what I found there

Every "Stated, README N" in `claims\GF1R2-report.md` read in `tree\`. All held the limit except as noted.

| Report item → line | Words found (held? ) |
|---|---|
| L1 one stage for four → 237-241 | "ring stage 0 stands for all four … With four distinct subcircuits each is analysed and its own density is used for its own outputs" — held |
| L2 eight independent → 247-249 | "eight sources independent of each other … has a common part … which the transient does not have" — held |
| L3/J7 one seed → 252, 307-310 | "one noise seed (`jitter.seed`, 1)" / "fifteen realisations … 0.0710 to 0.0828 ps" — held |
| L4 no mismatch → 323-324, 427 | "measured without mismatch: the ring's devices are nominal" / "(with mismatch …): not measured" — held |
| L5/L6 8a/8b at 74× → 285-290 | "about 74 times the stage's own … 73.8 times, in this round's" — held |
| L7 conversion unchecked → 296-298, 321 | "a model that nothing in this toolset checks (no pnoise)" — held |
| L8 8n the reading → 266-269 | "It cannot hold the operating point … which tests of the deck's text hold" — held |
| L9 balanced point → 313-318 | "held white and stationary: the noise of the switched half-cycles is not seen" — held |
| J6 band/count → 325; count_note | "10 kHz to 2.5 GHz, 1e5 cycles: the lead's, assumed" — held; **but** `count_note` and 245-246 repeat the false "50 GHz" (finding 9) |
| L12/S3 pooling → 213, 363 | "one degree of freedom a seed" / "between 1 and 7 a seed" — held |
| O1/O3/O2 → authority `phase_noise`, `controls.doubling.about` 66, README 27 | present — held; **but** `jitter.about` states the old ruling (finding 8) |
| L15 start-up → 439 | "Start-up from rest: the gate kicks the ring with an initial condition." — held (WF1 finding 3 mended) |
| G4 5c → 443 | "5c sees only that the sizes change" — held |

## Point 7, table 3 — before-README "cannot see" bullets found again in `tree\`

All fifteen bullets of `before\…\README.md` 315-347 are present in `tree\` 409-444, word for word or wider; one sentence was removed but its substance remains.

| Before bullet | In tree? |
|---|---|
| per-corner (slow/fast/typical) | 411-412, same |
| ring's own noise injected white | 414-417, wider ("each distinct stage", "eight sources independent", "one noise seed", "nominal devices", "A pass needs half the line") |
| flicker left out | 420-421, same |
| exact line frequencies (2 %) | 422-424, same |
| jitter at other frequencies / other phases | 425-427, wider (adds "at the fast corner", "with mismatch") |
| supply/substrate noise ideal | 428, same |
| regulator ideal | 429, same |
| layout on schematic | 430-431, same |
| interpolator a capacitor | 432-433, same |
| mismatch beyond the kit / device split | 434-435, same |
| spacing between line frequencies / fast corner | 436, same |
| tuning between 13 points | 437-438, same |
| start-up from rest | 439, same |
| duty cycle | 440, same |
| after first FAIL | 441, same |
| 5c sizing | 442-443, same |
| generator outside its session | 444 → 182-184; **output-stream reach is finding 1** |

Removed sentence (before-README, in the check-4 section): "If the ring's true figure and the gate's figure differ by more than the gap …, the gate cannot know it." Its substance is at tree 313-316 ("a stage quiet at balance and noisy while switching would pass on its quiet point") — **not a finding**.

## Point 7, table 4 — WF1's findings and limits, mended or stated

| WF1 item | Now |
|---|---|
| 1 pooling not 7-dof | **mended**: one dof a seed (`spacing_stats` 671; `spacing_confidence`); test `Decisions.test_spacing_stats`, `test_wrong_pass_chance` |
| 2 no test of check 8 assembly | **mended in part**: class `Check8` on `FakeSim` runs the whole of check8; **but 8a/8b failure untested** (finding 2) |
| 3 start-up limit removed | **restored**, README 439 |
| 4 gate hash mismatch | the hash is taken out of my copy by the lead; `pass_lines_sha256` recomputes to `6c9baaf0…dba02` (my `plhash.py`), matching the proposed entry |
| 5 floor 0.023 vs 0.0023 | **mended**: README 311 "0.002 of the figure"; kept run 0.165 fs / 83.67 fs = 0.00197 |
| 6 8b "tells the line from twice" | **mended**: README 285-286 "8b shows that the measure is linear … nothing more" |
| 7 only stage 1 analysed | **mended**: `stages_to_analyse` (727); distinct stages each on its own outputs; test `Check8.test_distinct_stages…` (my break W15 caught by it) |
| 8 command omits required reports | **mended**: `--more-reports` is in the proposed command (README 11-15) |
| 9 (0.81→0.834; 156→157 dof; 520→550 s; "lower"; `--only`/`--help`; independence unstated) | 0.834 at README 377 ✓; 157 dof at 300/330 ✓; per-part times at 500-502 ✓; "lower" now "whether it is lower or higher" (313); independence stated (247); `--only`/`--help` endings unchanged (finding 7) |
| 10 trnoise repeatability | **mended**: gate draws its own values (`bench.noise_values`), same across processes (probe 6: three processes → `684bf97c95042f28`) |
| WF1 limits J1-O4 | all stated in tree or restated; O4 (start-up) restored |

## Figures table (lead's addition of 22:19)

Every figure in a README paragraph the round changed (by `difflib` against `before\`, `work\figs.py`) or cited by the writer's reports. Source and value redone by me (`work\figs_redo.py`, desktop, 22:20, ~1 s; chi-square exact from `work\mc_check4.py`).

| Where (README line) | As written | Source | Redone |
|---|---|---|---|
| 214/261 8n window | "factor of 1.1 either way" | code `noise_control_ok` 1/f²..f | **[0.826,1.1], not [0.909,1.1]** — finding 3 |
| 261-263 8n hand figure | 8.80e-22; read 8.795e-22, 0.9999997 | 8kT/R, 125 C, 50 Ω | 8.7953e-22 ✓ |
| 234 band | "0.25 to 4 times" | 0.25/4 × 1.25 GHz | 0.3125–5 GHz ✓ (kept run "0.313 to 5") |
| 288 8a span | "0.16 to 2.5 times" | (0.5/1.26)², (2/1.26)² | 0.157, 2.520 ✓ |
| 289-290 known/own | "74 … 73.8 times" | 4.29e-20 / 5.82e-22 | 73.71 ✓ |
| 295-296 ruling | half 0.285, twice 1.138 | 0.569/2, 2×0.569 | 0.2845, 1.138 ✓ |
| 299-300 count | 161 intervals, 157 dof | 4×40+1, −4 | 161, 157 ✓ |
| 309-310 spread | "4.2 percent … 5.6 percent" | kept figures; 1/√(2·157) | 0.0564 → 5.6 % ✓ |
| 311 floor | "0.165 fs, 0.002" | 0.165/83.67 | 0.00197 ✓ |
| 326-327 1/f² shares | 0.774/0.880/0.903/0.975/4e-6 | sin²(πfτ)/f² integral | 0.7737/0.8796/0.9028/0.9747/4e-6 ✓ |
| 320-321 flicker | "19 percent … 9 percent" | 4.6e-20/f excess from 10 kHz | +0.194 var, +0.093 rms ✓ |
| 330-331 1000 periods | "1.1 percent" | 1/√(2·3997) | 0.0112 ✓ |
| 375-377 factors | ×1.358/×1.199, 0.736/0.834 | chi2(0.05,20)=10.851, (0.05,50)=34.764 | ×1.3576/×1.1993; 0.7366/0.8338 ✓ |
| 377 distinct | ×1.444/×1.243, 0.692/0.804 | chi2(0.025,20)/(0.025,50) | ×1.4441/×1.2431; 0.6925/0.8045 ✓ |
| 383-384 kept check 4 | 0.00548/0.00534/0.00525; ub 0.00744/0.00724/0.00712 | kept `pass_ring.txt`; ×1.3576 | 0.00744/0.00725/0.00713 — all ✓ (round-trip matches) |
| 475 check 8 | 0.08367; 0.07662–0.09229; half 0.2845 | kept run; `rms_bounds` | 0.07662–0.09229 ✓ |
| 476 8a/8b | ratio 1.259; 73.8; 2.031 | √(0.7212²−0.08367²)/0.569; 1.455/0.7164 | 1.2589; 73.71; 2.0310 ✓ |
| 482-483 fail_unequal | 0.01501/0.01617/0.01678; lb **0.01367/0.01457/0.01539** | kept `fail_unequal.txt` | lb **0.01367/0.01475/0.01539** — **middle wrong (0.01457 ≠ 0.01475), finding 4** |
| 479 fail_slow | 1.731 vs 1.919; 0.8825 | kept `fail_slow.txt` | matches kept run ✓ (my fresh run 439 s, 0 lines differ under steady) |
| 498-502 times | 2614/1736/413; 4763/79.4; 523+319+498+338+936 | kept runs; sum | 4763 s=79.4 min; sum 2614 ✓ |
| 506 --more-reports cost | 2614 vs 1713, "15 minutes" | kept + first-revision kept | 901 s = 15.0 min ✓ |
| 517-518 second look | "about 12 more minutes" | 498 s × 30/20 | 747 s = 12.4 min ✓ |
| 520 NOT DECIDED edge | "about 0.46 (0.5/1.10)" | 0.5 / ×1.1031 | **0.453** (0.5/1.10 = 0.4545 → 0.45); README's "0.46" is loose, not 0.46 |
| 403-404 0.9 V option | 1.206 at 0.9 V, 1.57 at 1.0 V | kept `pass_ring.txt` | matches kept run ✓ |
| 544-545 harness | "105 … 199 of 199" | run 2 harness | 105 twice, 199 of 199, 0 not applied ✓ |

Not checked, left out of the table: the device-count figures (54 devices a stage), the sweep-voltage points and per-point GHz in the kept runs (I read them, did not re-derive the simulator's frequencies), the sky130A figures (0.7166–1.593 GHz — read, not re-simulated), the phase-noise −117.8 dBc/Hz (a formula I did not redo), and `effective_dof`'s 2.66/2.60/2.53 (printed for the record, not judged).

## The nine common points

1. **Not finite.** Probe 2-4: NaN/inf through `jitter_verdict`, `spacing_verdict`, `noise_control_ok`, `control_ok`, `scale_ok`, `reach_ok`, `doubling_ok` all return fail. `chi2_quantile` at n=1 raises `ValueError` at conf 0.975 (caught → error line), not a silent pass. A NaN seed → all sds NaN → figure NaN → fail. **One gap:** `cover_ok` returns pass on NaN ends (finding 10), masked upstream today. Negative controls: probe 5 shows each of 8a/8b/8c/8n failing drives `NOT JUDGED`; a failed 8n/scaled/unloaded run drives `FAIL 8`.
2. **Where the verdict's values live.** `AUTHORITY_NUMBERS` guards 52 values each to kind and range; probe 7 tried a float-for-int, bool, huge and tiny on each. **Findings 5 and 6**: the supply voltages and netlist lists decide a verdict and are unguarded and unlisted; two `max_step_factor` lines missing from the README enumeration. A line chosen after results says so (`seeds_note`, `count_note`, checked).
3. **Lines read whole.** `line_faults`/`other_faults`/`authority_faults` refuse a missing, wrong-shape or unknown key by name (class `Lines`, `Authority`, `Guards`); I read them and the probe confirms a part run with a bad authority ends `NOT PASSED`. I added no case of my own here.
4. **Kept runs.** `fail_speaks` and `pass_ring` (run 1) and `fail_slow` (run 2) each matched their kept run **0 lines different under `steady()`**; standard error empty; pass_ring 2297 s vs kept 2614 s at lighter load. The proposed entry's three "… same …" commands written out below. `fail_unequal` (30 min) I did not run — it would show the three check-4 FAILs at 0.01501/0.01617/0.01678, lower bounds 0.01367/**0.01475**/0.01539 (finding 4), 12 checks 9 passed 3 failed, `NOT PASSED`, ~1736 s. No stub is left uncovered by a control. Nothing in a run was unrepeatable.
5. **Children.** probe 6 and `modprobe.txt`: the only module first imported after the generator is `encodings.unicode_escape` (stdlib, from the gate's own escaping). sys.path ahead of the stdlib is the gate dir and the tree root only — no parcel-writable dir that shadows a stdlib module on today's import path. Leftovers check: run 1 and run 2 left no `__pycache__`/`.pyc` and nothing but `build/` in the sent copies.
6. **Can the tests fail?** 105 tests passed twice, same names (run 1). 18 breaks of my own + 5 of the harness's remade (run 2): see the breaks table. The five remade gave exactly the failures the harness reports. Harness whole: 199 of 199, 0 not applied, 105/105 tests have a break — reproduced. **Finding 11**: the harness counts ERROR as a catch (breaks.py 757).
7. **An unexpected error** ends on `FAIL   the gate itself stopped on an error: …` then `NOT PASSED`, exit **2** (check.py 1621-1624) — **finding 7**: that exit 2 is shared with the `--jobs`/`--only` guards, so one message/code covers two causes and the Endings tests cannot tell them apart.
8. **Is the text true?** Findings 3, 4, 5, 6, 8, 9 and the Figures table. The `rests_on` words (`targets.json`): the gate judges `phase_spacing_turn_pp` and the jitter line as the reasons require; the ps line is derived, stated (README 424). PLAN §12 F1 frames the spacing line in time (ps); the gate judges the turn — stated, not a finding.
9. **What the parcel's process can reach.** *Late module:* none exploitable (point 5). *Stream/leftover:* **finding 1** (the gate's own fd 1 is closed; the parent's is not). *Later runs:* the generator can write under the tree; the files the gate rests on are hashed before the first generator and before the verdict (check.py 1088-1093), so a change is caught — but a leftover acting after the verdict is not, and the README names only work files (finding 1).

## The nine points of my brief

1. Check 8 noise: (a) the sinc⁴ spectrum (finding 9); (b) the seed — probe 6: same values across three processes, different per tag/node/seed, count does not change the first values, the last source point (36.81 ns) is one step past `tstop` at every frequency, a density ≤ 0 gives no source; (c) 8n at its window (finding 3); (d) the conversion is stated unchecked (README 296-298, held). 2. Check 8 verdict: probe 2, all boundaries match the ruling; 8a/8b-stop untested (finding 2); distinct stages right (probe 5, break W15 caught). 3. Check 4: my own Monte Carlo (`mc_all_together.py`): at the line all-together pooled 0.089 ≤ 0.1; break W8 (sd ×0.943) lifts it to 0.187 (caught); the stub's first-look pass follows from the kept figures ×1.3576 (Figures table). "One dof a seed" holds at both looks, pooled and unpooled (probe 4). 4. Guards: findings 5, 6; `AUTH_EDGES` lacks a non-integer case for the integer guards (`jitter.seed`, the seed counts, `periods`, `quiet_periods`) — break W11 (drop the integer requirement) uncaught. 5. Tests twice (same names) and harness whole — reproduced; finding 11 on ERROR; the harness also cannot read a nested-class or docstring'd test (writer's own note, README 548-550). 6. Kept runs — point 4 above. 7. Limits — tables above. 8. What can print PASSED — probe 8: only a true pass prints it; `--help` exit 0 no verdict, `--only`/`--jobs`/unknown option exit 2 `NOT PASSED`, a valid `--only` exit 3, `--line-ghz` marks every line. 9. Text — findings and Figures.

## Table of functions probed (`work\b\wf1b\probes.py`, run 2)

| Function | Inputs tried | Finding |
|---|---|---|
| `noise_control_ok` | ratio 1, 1.1±ε, 1/1.1±ε, 0.9, 0.88, 0.85, 0.83, 1/1.21±ε, 0.5, 2, 0, −1; NaN/inf; expect 0/neg/NaN; factor NaN/1/0.5 | window [0.826,1.1] — **finding 3** |
| `jitter_verdict` | hi/lo at and ±ε of half-line and twice-line; equal; swapped; zero; negative; inf; NaN in each slot; line/pass_share/fail_multiple NaN/0/neg/out-of-order | zero/neg/out-of-order pass silently (minor) |
| `floor_ok`,`control_ok`,`scale_ok`,`added_rms`,`model_rms`,`reach_ok`,`doubling_ok` | each edge, zero, negative, inf, NaN | floor negative passes (minor) |
| `cover_ok`,`sweep_summary` | NaN fmin/fmax; a NaN frequency among three | cover_ok passes NaN ends — **finding 10** |
| `spacing_verdict`,`spacing_stats`,`spacing_figures`,`chi2_quantile`,`effective_dof` | n=1,2,3 pooled/unpooled, conf 0.95/0.975/0.99975; chi2 at tiny p and small k; NaN seed; no seeds | chi2 negative only at k≤3,p tiny (gate never reaches); n=1 conf 0.975 raises — not live |
| `stages_to_analyse` | 4-same, 4-distinct, aaab, abab, empty | returns [0,1,2,3] for mixed/empty (today always same or distinct) |
| `check8` (via `Sim8`) | 8n at 0.88/0.85/0.80/1.12; 8a ×3/×0.3; 8b power 0.7; 8c floor½; 8n/scaled/unloaded run fails; 4 distinct stages | each control stops → `NOT JUDGED` (confirms finding 2 is a test gap, not a code gap) |
| `noise_values`,`noise_sources` | 3 processes; tag/node/seed varied; count 100 vs 50; tstop at 3 frequencies; density NaN/neg | determinate; last point one step past tstop |
| `AUTHORITY_NUMBERS` vs `AUTH_EDGES`, authority leaves, README list | every path | findings 5, 6 |
| `main` endings | `--help`, `--only bogus`/``, `--jobs 0`/`-1`/`x`, unknown option, default, `--line-ghz nan`, valid `--only`, fail_speaks with all flags | finding 7 |

## Table of tests read (cases beside the code's rule)

| Test | Cases | Rule / gap |
|---|---|---|
| `test_noise_control` (304) | ×1, ×1.05, /1.05, ×2, ×0.5, NaN | rule is [1/1.21,1.1]; **no case in (0.826,0.909)** — finding 3 |
| `test_jitter_verdict` (319) | hi<½, hi=½, just-above-½, under line, above line, lo=2×, lo>2×, swapped, NaN | both equality edges covered; pass_share/fail_multiple passed as literals (W16 uncaught) |
| `test_a_failed_control_stops_the_judgement` (574) | 8c, 8n×2 | **no 8a, no 8b** — finding 2 |
| `test_distinct_stages…` (529) | 4 distinct densities | caught my W15 |
| `test_noise_sources` (242) | one tag | no cross-tag independence case (W5 uncaught); `test_the_jitter_run_carries_its_seeded_sources` builds its expectation from the same `noise_lines` (W6 uncaught — self-referential) |
| `test_spacing_verdict` (306) | pass, fail, undecided, on-line-at-upper, NaN | covers the line edge |
| `test_wrong_pass_chance` (386) | independent / opp −0.65 / all-together, pooled & not, at the line | caught W8 and the 7-dof remake |
| `test_cover` (294) | spans, not-down, not-up, not-monotonic, hole, falling, never | **no NaN case** — finding 10 |
| `Guards.test_authority_values_on_each_side`/`AUTH_EDGES` (604) | each guard inside/outside; `ABOVE_0` pairs | **no non-integer case** for the integer guards (W11 uncaught) |
| `test_pairs_exchanged_are_refused` (675) | iterates `AUTHORITY_ORDERED` | self-referential: dropping a pair drops its test too (W12 uncaught) |
| `Endings.test_no_jobs` (765)/`test_an_unknown_part` (757) | exit 2 + NOT PASSED | cannot tell guard from crash (both exit 2) — finding 7 (W13, W14 uncaught) |
| `test_reach` (283) | oscillation, none, NaN | has its NaN case |

My breaks (`work\b\wf1b\mybreaks.py`, run 2 `mybreaks.txt`): 18 of my own + 5 of the harness's remade, each applied exactly once (`work\check_breaks_apply.py`).
- **Caught by a named assertion (9):** W1 (`jitter_verdict` `>`→`>=`), W7 (source sd for a two-sided density), W8 (pooled sd /9n), W15 (distinct-stage density), and the 5 remade harness breaks (doubling one-sided; spacing judged on the estimate; 7-dof; 8n one-sided; 8n failure not stopping) — all `AssertionError`.
- **Caught only by an error (0).**
- **Missed (13):** W2, W3 (8a/8b failure not stopping — finding 2), W4 (8n window widened — finding 3), W5 (sources not keyed by tag), W6 (`noise_lines` drops the seed — self-referential test), W9 (distinct stages pooled), W10 (second look reuses first seeds), W11 (seed guard takes any number), W12 (ordered pair dropped — self-referential), W13, W14 (the two guards — finding 7), W16, W17 (ruling numbers typed as literals matching the authority).
- **Mend (1):** W4b (8n window to 1/factor) — no test fails, as expected, showing the asymmetry (finding 3) is unpinned.

## The proposed registry entry

`pass_lines_sha256` recomputes to `6c9baaf0c6fd15e659e333a8680b29853ab31ffa51716f83dcd970e6c40dba02` (my `plhash.py`), matching the proposed entry; the gate hash is taken out of my copy by the lead (taken at registration). The registry's existing entries carry `gate_sha256`, `pass_lines_sha256`, `command`, `controls` (name/command/kept/must), `verdicts`, `work`, `in_image` — the proposed F1 entry matches that shape. The three "… same …" commands written out (the shared prefix is the `fail_speaks` command's, less the generator):

- fail_slow: `["cells/ring/gate/check.py","--profile","cells/ring/gate/profiles/ihp-sg13g2.standin.json","--sky130-profile","cells/ring/gate/profiles/sky130A.standin.json","--generator","cells/ring/gate/stubs/fail_slow.py","--more-reports"]`, must fail, kept `controls/fail_slow.txt`.
- fail_unequal: the same with `…/stubs/fail_unequal.py`, must fail, kept `controls/fail_unequal.txt`.
- pass_ring: the same with `…/stubs/pass_ring.py`, must pass, kept `controls/pass_ring.txt`.

The four controls in a row take 4763 s (79.4 min), so a `gates/run --controls` of F1 exceeds an hour — the lead's to run at the merge (names, musts and kept runs are right; the per-run commands are `gates/run`-takeable as written).

## What I ran, what I only read, what I did not check

**Ran on aibox** (through the start gate, booked B1195/B1210, both released): the 105 tests twice; `fail_speaks`, `pass_ring` (run 1); my probes, `modprobe`, the stream-inject probe, 23 breaks, `fail_slow`, and the whole 199-break harness (run 2). **Ran on the desktop** (scripts of ~1 s): `pwl_spectrum.py`, `mc_check4.py`, `mc_all_together.py`, `step_share.py`, `wh_check.py`, `figs.py`/`figs_redo.py`, `plhash.py`, and the compare/apply scripts. **Only read:** `check.py`, `bench.py`, `authority.json`, `README.md` (and `before\`), the tests, `breaks.py`, `gates/run`, `spec/targets.json`, `PLAN.md`, `claims\`.

**Not checked:** `fail_unequal` not run (its figures read from the kept run; finding 4 stands on that reading); `--all` not run whole (README 526-528: on a pass it changes nothing); the harness's own 199 breaks not read one by one beyond the five I remade and the counting rule; the simulator's sweep frequencies, the sky130A result, the phase-noise formula and `effective_dof`'s printed figures not re-derived (listed under the Figures table); whether ngspice reads the allowed netlist subset exactly as the gate's screen does (README 191-192, argued there, outside my reach). No run of mine is outstanding.
