Saved by the lead from WL3's message of 2026-12-10 (saved at 10:04 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WL3 is the verifier of the plan's section 12
after its mending (brief-WL3.md), on a copy of seam-5 at 87e1856 with four planted errors (key-WL3.md).

# WL3 report: the plan's amendments after their mending

All work was done in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WL3\work\`. `tree\` was only read. `work\copy\` is a copy of it, and after my runs `diff -rq` showed the two identical. No `__pycache__` was left behind.

My files there:
- `plandiff.py` and `plandiff.txt`: approved plan against tree plan, by line and by sentence.
- `sums.py`: recomputes section 12's figures from the targets file.
- `d_bounds.py`: recomputes gate D's bounds from the 8b/10b table.
- `my-limits.md`: items L1 to L47 were written before I read section 12. L48 to L50 were added after and are marked so.

Runs:
- `tests/test_budget.py` in the copy: "Ran 66 tests … OK".
- `spec/budget.py --check`: "spec/targets.json matches spec/budget.py".

No text in any file was addressed to an agent.

## Findings, most serious first

**1. Section 12 misquotes the owner.**
- Place: `tree\PLAN.md:924-925` reads ("Hold to 6 if able, settle with 5 if unable").
- His words are "Hold to 6 if able, settling with 5 if unable". Section 5 quotes them correctly at T556.
- The brief requires an exact, whole quotation wherever the plan quotes him.

**2. A7 says the opposite of the targets file about when X's departure was decided.**
- Place: T1049-1051 says `wire_against_by_kit` was "decided before gate X's figures were seen".
- `pass_lines.X.rests_on.wire_against_by_kit` says "decided by the lead on 2026-12-09 after gate X's figures were seen (post-hoc; the owner's to overrule)".
- This hides a post-hoc departure from the row's check (c), which is the thing A7 exists to show.

**3. A3 gives a wrong figure.**
- Place: T981 says "at 0.835 ps it leaves nothing".
- The file has `pass_lines.F1.ring_adjacent_edge_report.5.nothing_left_for_the_stage_ps_rms` = 0.853.
- I recomputed it: (0.1 − 0.07) / Q(1e-12) × 200 ps = 0.8529 ps.

**4. "What has and has not been checked" makes two false statements.**
- T1098-1099 says the fail counts in A2 were "recomputed by nobody".
  - VSB4 recomputed all 12 shift-counted cases with its own arithmetic and got the same 8 of 8, 7 of 8, 4 of 8 and 0 (VSB4-report:182).
  - VSB5 compared the PLL ranges with RP (VSB5-report:182).
  - I also recounted the fail counts from the file's cases and got the same.
- T1096 says "Nobody has checked a figure here against a specification's text except the two agents who read that specification". T926-927 likewise says each document "was read by one agent" and checked by a second.
  - The file's own `rests_on` words name RP2, VRP2 and VRP2b, as well as RP and VRP, as readers of the PCI Express stressed eye.
  - VSB4 says it read sections 8.3.5.3 to 8.3.5.5 of the text (VSB4-report:262).
  - A1 itself rests on the lead's own reading of an extract.

**5. The intro's promise about notes is false for A7.**
- T912-913 says "A sentence that an amendment replaces or adds to carries a note that points here."
- A7 (T1036-1037) "Adds to the rows of M, A, X, F1, F2 and F3".
- The rows of M, A and X (T702, T703, T705) carry no note; my diff shows them unchanged.
- The notes on F1, F2 and F3 point only to A3, A4 and A5, not to A7.
- D's note (T704) says "two lines are added by amendment A6"; A6 names four.

**6. Some approved sentences that the later readings bear on still carry no note.** Section 12 now says nobody has searched the whole plan for these. I searched.
- T154, section 2 item 8: "both are second-hand to standards nobody has read". USB 3.2 and PCI Express have since been read.
- T345, D10's *Wrong if*: "the USB 3.2 specification's Table 6-16 (O5) differs from the compliance log". The specification is now in hand, and the targets file cites "Table 6-16's transmitter row", so it was opened. Nothing says whether the spread rows were compared with the log.
- T585-586, O5: the USB 3.2 specification "would settle D10 at first hand". It has been obtained, and D10 is not settled or noted.
- T151-156, the PCI Express spread figures taken from the TI note. The Base Specification has been read, and there is no note.
- T707, F2's row: its note points only to A4, though the owner's sampler-clock answer bears on it directly.
- Minor, same kind: D2's signal-detect windows (T~215), section 7's "It ends with O2 decided".
- The same staleness is in the targets file: `spread.standing_note` still says "second-hand to a specification nobody has read".

**7. A lead's note states what the owner's answer means without marking it as the lead's reading.**
- Place: T292-293: "By the owner's answer of that day … 5 Gb/s is tried first and 2.5 Gb/s is what he accepts if it cannot be reached". Only the clause after it is marked "as the lead reads it".
- The other notes (T109-111, T390-391, T530-532, T749-750) are marked correctly.

**8. A7 leaves out post-hoc standings that the file states.**
- F2: `smallest_input_mv_pp` (decision 6) and `metastability_final_input_max_mv` (decision 7) are both "made after the study's (BQ) figures … were seen (post-hoc …)".
- F3: `capacitance_pf`, the duty read as a range, and the phase spacing per rate (decisions 1 and 2) are also post-hoc.
- A7 gives the timing only for gate A, and gets X's wrong (finding 2).

**9. A7's entry for gate A leaves out what follows from it.**
- The file says, for gf180mcuD, that a kit whose SPICE check does not pass "is not yet shown to be described well enough to choose from: that holds for this kit". That bears on O2 and on "What round 1 answers".
- It also says SG13G2's grid-point check counted only 19 of 24 entries.
- A7 also does not say what `chain_within_percent` (1) holds: "the room between two honest decks".
- Separately, the file cites "PLAN section 9" for that rule. The sentence is in section 6.

**10. Three of the budget's limits are neither stated in section 12 nor covered by its list.** By the brief's rule each is a finding.
- `edge_band_conservative`.
- `common_mode_in_sums`: the tone is counted only through F2's lines, and nothing of it is in `used_ui`.
- `supply_tone_stimulus`'s last clause: turning noise into timing by the slowest slew takes the edge as a straight line. A5's list at T1021-1026 drops it.
- Two are stated only in part:
  - `stressed_eye_2g5`: the 33 kHz tone's amplitude is missing.
  - `loop_unknown`: the far end's jitter spectrum is missing.

**11. A4 leaves out a condition the file sets.**
- `rests_on.common_mode_tone_line` requires "the tone's phase against the sampling clock swept or argued worst".
- This is WL2's limit 15, still not stated.

**12. A5 leaves out parts of the file's method.**
- A run with no tone, fewer than 8 phases or no noise "does not pass".
- The alternative of transient noise over at least 1e4 crossings, with its band printed.
- That a subset must hold "for every one of the four bit slots", the gate prints the combinations it applied, and "A subset with no such showing does not pass".
- A3 does not say that the 0.569 ps line also leans on the de-emphasis inference, which its `rests_on` says it does.

**13. The section 11 note on the 3.0 ps understates its source.**
- T367-368 says "the 3.0 ps was read once from a secondary source".
- The file (`read.pcie_5g_low_frequency_jitter_ps_rms`) has: "publishers' copies of the PCI Express Base 2.x tables (research RT, checked by VRT); FINDINGS 2.4 had it once", standing "confirmed".

**14. A1's claim of a second check has no support in what I have.**
- A1 (T933-934) says a second agent checked the PLL figures on the document.
- No report in `claims\` shows VRP checking them; VSB5 compared them only with RP.
- The file's `pll_bandwidth_mhz_and_peaking_db` has no standing and no readers, yet its `where` states "Table 8-6" without the caution A1 attaches.

**15. The header is nearly the whole truth.** My diff found only:
- the header's end;
- 13 lead's notes, each beginning as the header says;
- the two answers' block;
- section 12.

Every other approved sentence is present word for word; the sentence check flagged only splits where notes were inserted. One exception: the header says each answer stands "with the lead's question" beside it, but the first-rate answer (T537-540) gives no question. It says only that he was asked "about the rate only".

**16. Smaller points.**
- T928, "only a figure, its unit and where it stands are cited", says less than the file holds. The file also carries paraphrases of method (8.3.5.7) and short quoted labels ("outside of eye").
- T919-920 says the first verifier "found the four, and eight real faults besides". WL2 numbered 11 findings. The count rests on the lead's key and cannot be reconciled from the report.
- Nothing states that the owner's two later quotations were checked against the transcript, as section 1 states for the words of 2026-12-09.

## My limits and how each ended

| Item | Ended |
|---|---|
| L1 allotments unmeasured | stated at T1069 |
| L2 2.5 GT/s inference | error ratio and clock stated at T946-947 and T967; the 33 kHz amplitude is **a finding** (10) |
| L3 5.0 GT/s readings | stated at T947-948 and T967-971 |
| L4 width at 1e-12 | stated at T1071 |
| L5 RSS independence | stated at T1069-1070 |
| L6 linear addition | stated at T1070 |
| L7 Gaussian tails | stated at T1070 |
| L8 de-emphasis inference and its fail counts | stated at T962-965 |
| L9 common clock only | stated at T951, T961, T1080 |
| L10 behavioural clock recovery and package | stated at T1072-1073 |
| L11 pins or pad | stated at T1078 |
| L12 ideal pad, return loss | stated at T1078-1079 |
| L13 channel ISI, temperature, "<" | stated at T1074-1076 |
| L14 crosstalk | stated at T1076 |
| L15 supply tones | stated at T1015-1016 and T1021-1023; the straight-line edge is **a finding** (10) |
| L16 clock-path supply | stated at T1023-1024 |
| L17 subset showing | stated at T1018-1019 |
| L18 256 is an upper bound | stated at T1025-1026 |
| L19 common mode | at the pins stated at T993-994; in the sums **a finding** (10) |
| L20 ring band, count, 0.5 ps, −0.0052 | stated at T979-984; the 0.835 is **a finding** (3) |
| L21 generator's de-emphasis | stated at T1073 |
| L22 test duration | stated at T1073-1074 |
| L23 unread protocols | stated at T957-958 and T929 |
| L24 USB far end | stated at T1081 |
| L25 meaning of `incoming` | stated at T1082 |
| L26 SSC residual | stated at T1072 |
| L27 loop unknown | stated at T1077; the far-end spectrum is **a finding** (10) |
| L28 edge band conservative | **a finding** (10) |
| L29 post-hoc decisions | A stated at T1044-1048; X, F2 and F3 are **findings** (2, 8) |
| L30 the lead's tolerances | stated at T1040-1055 and T1029-1031 |
| L31 D's computed bounds | stated at T1031-1033 |
| L32 readings of the answers | stated at T544-560 |
| L33 sampler fallback to 1.25 GHz | stated at T558-560 |
| L34 sixth round, pinned test | stated at T1095; the test is now an equality (`test_budget.py:640`) |
| L35 nobody checked against the specifications | stated at T1096; the "two agents" is **a finding** (4) |
| L36 what the PLL figures bind | stated at T936-939 |
| L37 3.0 ps is history | stated at T367-370, with a wrong source (13) |
| L38 D13's margin from one chip | stated at D13 (approved) |
| L39 1.92 GHz line probably out of reach | stated at D12/D13 and section 11 (approved) |
| L40 F gates unwritten, tool image | partly stated at T986-987 and T1012-1013; F2 and F4 are **a finding** |
| L41 thin margins | margins stated at T968-970; the 0.0024 UI pulse-width room is **a finding** |
| L42 USB informative 0.96 UI missed | **a finding** |
| L43 F2's 20 mV noise scale, which the link model owes | **a finding**; the offset and edge sampler are stated at T1060-1061 |
| L44 6 dB cases at 2.5 Gb/s | stated at T1006-1007 |
| L45 spread slope at 5 Gb/s | stated at T158 (approved) |
| L46 stale README and authority | **a finding**, in other files: `model/gate/README.md:243` (0.2 UI) and `rtl/gate/authority.json:275` are unchanged |
| L47 F3's lines against what is reported | stated at T1003-1006 and T1009-1013 |
| L48 (later) ring line leans on the inference | **a finding** (12) |
| L49 (later) USB 2.42 ps stated at 1e-10, applied at 1e-12 | **a finding** (minor) |
| L50 (later) pulse-width room 0.0024 UI | **a finding** (same as L41) |

## The six points

**1. WL2's findings in this tree**

| WL2 finding | Here |
|---|---|
| 1, "confirmed by two readers" | answered and true: T947 says "(an inference)" |
| 2, 100 MHz | answered and true: T991 says 120 MHz |
| 3, pinned test is a subset | answered and true: `test_budget.py:640` is now `assertEqual`; 45 pinned; 66 tests OK. The plan's "held whole (45 texts)" holds |
| 4, missing notes | answered at T291, T367, T390 and T749, but the T292 note is unmarked (7) and the 3.0 ps source is wrong (13); other sentences are still unnoted (6) |
| 5, header | answered and true, except the missing question (15) |
| 6, last paragraph | answered, but the answer says too much (4) |
| 7, VSB5 faults | answered: subset rule, 7.6 percent, table number marked as the lead's, PLL binding marked as the lead's decision; the second check is unsupported (14) |
| 8, lines against reported | answered and true: A5 and A2 agree with `F3.about` |
| 9 and 10 | other files; the plan needed nothing. They are still unfixed: `gates/run:52`, `README:243`, `authority.json:275` |
| 11 | answered: A6 names 5 and 3; −0.0052 is in A3 |

On WL2's own table of limits, every item it ended as "a finding" is now stated, except:
- 14b, `common_mode_in_sums`;
- 15, the tone's phase;
- 22, the 33 kHz amplitude.

**2. Change by change:** findings 1, 5, 6, 7 and 15.

**3. Section 12 against the targets file**

| Place | Statement | Key | Agree? |
|---|---|---|---|
| T924-925 | the owner's second answer | (brief) | **no**: misquoted (1) |
| A1 | 1.5–22 / 3 dB; 8–16 / 3 dB or 5–16 / 1 dB | `pcie_other_figures.pll_…` | figures agree; second check unsupported (14) |
| A2 | USB 2.42 ps, 40 ps at 50 MHz, confirmed | `read.usb_rx_*` | agree |
| A2 | 0.40 UI (inference); 0.32 UI and 3.4 ps (inference) | `inference_records`, `rates.*.incoming` | agree |
| A2 | SATA 0.37 and 0.52, XAUI 0.35, read once | `read.*` | agree |
| A2 | 0.110 = 0.100 + 0.010; swing 0.8–1.0 V and 0.4–1.0 V; windows 2.5–4.5 and 4.5–7.5 dB | allotments, F3 | agree |
| A2 | USB 180 and 145 mV at 1e-6 | `read.usb_rx_eye_height_mv` | agree |
| A2 | fail counts 8, 7, 4; passes at 2.5 | `eye_with_shift_counted_report` | agree; recounted |
| A2 | margins 0.0461, 0.0615, −0.0563, −0.1931; USB 0.3435 | rates, `pcie_5g_readings` | agree; recomputed 0.04609, 0.06151, −0.05629, −0.19308, 0.34355 |
| A3 | 0.569 ps; 0.0124 at 0.5 ps; −0.0052 at 1 ps; 10 kHz–2.5 GHz; 1e5 cycles | F1 and F3 keys | agree; recomputed 0.5686, 0.01241, −0.00517 |
| A3 | 0.835 ps | `nothing_left…` = 0.853 | **no** (3) |
| A4 | 150 mVpp at 120 MHz; 175 and 100 mVpp | `F2.common_mode_tone_line` | agree |
| A5 | 256 and 128; 0.010; 8 phases; 10 kHz–20 GHz; 2 percent at 1, 10, 100 MHz and half the bit rate | F3, `assumed` | agree |
| A5 | 481.2 and 360.9 mV | `eye_height_min_mv` | agree; recomputed |
| A5 | AC common mode 150 and 100 mVpp | `ac_common_mode_max_mv_pp` | agree |
| A5 | eye-width line = 1 − pad loss − 0.100 | `pad_loss_and_band_by_case` | agree in all 8 cases |
| A6 | 4 and 8 words, the lead's | `pass_lines.D` | agree |
| A6 | run 5, sum 3, 268 codes, 2 disparities | `pass_lines.D` | agree; I recomputed from `8b10b_a.mem`: 268 rows (256 D, 12 K), run 5, sum 3 |
| A7 M | 1, 10, 15; 0.04, 0.02; steady added after P0a | M | agree |
| A7 A | chain 1, the lead's; grid points after the cause was shown; gf180 after the figures were seen | A | agree; omissions (9) |
| A7 X | wire: "decided before" the figures | X | **no** (2) |
| A7 X | LEF 18.8 percent under the solve | X | agree; recomputed 18.84 |
| A7 X | 10, 10, 2, 1 | X | agree |
| A7 F1 | 6.0, 5.0, 4.63 ps; 0.959 and 2.487 GHz | F1 | agree; three sigma omitted |
| A7 F2 | 50; 18.71 at 1e-13; 45 mV | F2 | agree; recomputed 18.714; post-hoc omitted (8) |
| A7 F3 | 0.484 and 1.016 pF; 0.02, 0.035 and 0.05; bands 0.055 and 0.07 | F3 | agree; post-hoc omitted (8) |
| List | 33 limits; 45 texts | `limits_of_this_budget`, `PINNED_TEXTS` | agree; I did not recount the 61 |

**4. "What has and has not been checked"**
- What it says of the two verifiers is supported by VSB4 and VSB5: they recomputed the sums, worked on planted copies, and each found four errors that SB5 and SB6 list as the plants. That four was every plant rests on the lead's key.
- The fail-count and "two agents" sentences are false (finding 4).
- It leaves out four things a reader would assume were checked:
  - the two later quotations against the transcript;
  - gate A's and gate X's measured figures quoted in A7, which come from gate runs no report here shows;
  - that no gates for F1 to F4 exist;
  - that the new notes in sections 1 to 11 are unread. Its last line covers that only loosely.

**5. A7's completeness against WL2's point 3 and my own reading**
- Covered: M, X's keys, D (in A6), F1's phase spacing, F2's contract, metastability and offset, F3's ends and bands.
- Missing or wrong:
  - X's timing (2);
  - the post-hoc standing of F2 and F3 (8);
  - A's gf180 consequence and its 19 of 24 (9);
  - F1's three sigma;
  - F2's tone phase (11) and its 20 mV noise scale;
  - F3's method parts (12);
  - X's random factors of 1.50 to 3.00, any two at least 0.30 apart, and "the plate must then miss (a)".
- F4 is silently left out of A7's list. Its lines agree with its row and need no entry.

**6. Other**
- In the targets file: the "PLAN section 9" citation (9), the stale `spread.standing_note` (6), and the PLL `where` with no standing (14).

## What I did not check
- Any figure against the USB or PCI Express text (not available).
- The F1, F2 and F3 gate drafts that section 12 mentions (not in the tree).
- Anything that needs the tool image: gates A and X, `test_p0a`, the refusal harness.
- The WX, WX2 and BQ reports and the ledger, which are not in `claims\`.
- The count of 61 unpinned notes.
- Whether the owner's quotes match the transcript.
- I did not plant my own break in the pinned-texts test. I read its equality check and ran the suite.
