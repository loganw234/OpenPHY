Saved by the lead from VRT2's message of 2026-12-10 (saved at 05:19 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. VRT2 is the verifier (Sonnet) of RT's second
report, on a copy with four planted errors (key-VRT2.md, hashed before the copy was made). It read the saved
documents only, and by its own word the PDFs only through RT's text extracts.

# VRT2 report: the second research report checked

I could not open any PDF visually. This machine has no PDF renderer or PDF library, so every PDF statement below was read from the writer's text extracts in `...\research\RT\work\txt\`. I checked page numbers by splitting the extract at its form-feed page breaks and by the printed footers. The two HTML sources (IDT note 10, the Agilent slide) I confirmed in the saved HTML itself.

## Findings, most serious first

1. **Row 1a counts Tektronix for the eye width, and the cited section does not say it.**
   - TEK1 section 4.3.9 is PDF p.42, printed p.36. It says the Gen2 eye includes random jitter at 1e-12 and that the jitter is post-processed with a filter for the worst-case clock-recovery bandwidth. It says nothing about removing de-emphasis effects.
   - The report's phrase "figured after de-emphasis effects are filtered out (TEK1 4.3.9)" is not in the text.
   - The eye-width count at 5.0 GT/s is therefore **2 (IDT, LeCroy), not 3**.
   - The report's own short answer says Tektronix confirms the deterministic jitter only. That contradicts its row 1a.

2. **The report missed a note that cuts against counting Tektronix at all.**
   - TEK1 section 4.3.13 (PDF p.45, printed p.39) says Tektronix's own module does not filter out de-emphasis effects in its jitter measurements.
   - Section 4.3.12 (same page) does quote the Gen2 Rev 0.3 specification note requiring de-emphasis effects to be filtered out for tTX-DJ-DD.
   - So the deterministic-jitter row is a quoted requirement that the vendor's tool says it does not carry out. The report gives it as plain confirmation.

3. **The IBM figure is wrong.**
   - The report says the worst phase jitter over eight bits is 21 ps in Table 4. The paper says **12 ps**, in the text and in Table 4: 5.0 GT/s, -3.5 dB, one through eight bits.
   - Recomputed from Table 4 (actual minus ideal crossing), the phase jitter runs +6, +12, +7, -4, -3, -2, -2, -1, 0 ps. The worst is 12 ps, and the span is 16 ps peak to peak.
   - It is a worst magnitude over the first eight edges of a single pulse response, not a peak-to-peak figure. Adding 500 random bits raises it by 2 ps.

4. **The report's use of the IBM paper is the wrong way round.**
   - The paper compares two drivers, both through a lossy line (Figure 2, a 4 in. card trace and a 12 in. board trace): an ideal 100 ohm driver in Table 3 and a de-emphasised one in Table 4.
   - Table 3 (no de-emphasis) has a worst crossing error of 30 ps. Table 4 has 12 ps.
   - The paper says de-emphasis puts the zero crossings closer to their ideal places. It does not show a shift that de-emphasis adds, so it does not support "the shift exists and is removed by the tools above".

5. **The Agilent tolerance is wrong.**
   - The report quotes "-3.5 +/- 0.5 OR -6.0 +/- 1.0". The saved HTML (`silo_pcie2_compliance.html`, line 229) says **-6.0 +/- 0.5**.
   - That agrees with IDT Table 19 (5.5 to 6.5 dB) and the Tektronix tables (-5.5 to -6.5 dB).
   - The slide is labelled "Page 6", not p.5. The label follows each slide's text throughout the deck, and p.5 is the preceding "changes" slide.

6. **The short answer on the default level contradicts the report's own table and PLX.**
   - Short answer 3 says the default for a plain link is -3.5 dB.
   - The table says that without the bit it is -6 dB. PLX says -6 dB must be selected when select_deemphasis is 0b, and that its workaround of setting the bit to 1 gives -3.5 dB.
   - PLX never says what happens with no bit at all, so "without the bit, -6 dB" is the writer's inference and "default -3.5 dB" has no support in any document.

7. **The Question 3 publisher count has the wrong members.**
   - The report counts TI among "5 publishers on both levels being allowed". TI's TUSB7340 register table names no dB level. It shows only a no-function SEL_DEEMPH bit and a sticky COMPLIANCE_DEEMPH bit.
   - LeCroy does name both levels: Table 2 gives 3.5 dB and 6 dB masks, and p.5 says a new 6 dB setting was permitted at 5 GT/s. The report does not count it.
   - TEK3 (RT-Eye MOI, PDF p.9, Table 2) also gives both ranges, but the report does not cite it for this point.
   - The correct list is PLX, IDT, Agilent, Tektronix and LeCroy, which is 5 by coincidence of the number only.

8. **The LeCroy page numbers are wrong in three places.**
   - The removal sentences for the minimum pulse, eye and deterministic jitter are in the Base Spec table on **p.14**. They are not on p.11, which holds the PCIeG2Hhi and PCIeG2Hlo filter definitions.
   - The Ttx-eye paragraph naming Eye Doctor Equalizer Emulation is on **p.18**, not p.17.
   - Tmin-pulse's "one UI wide pulse" definition is correctly on p.17.
   - The deterministic-jitter setup text on p.18 ("look at DJ") does not itself say de-emphasis is removed.

9. **The revisions behind the three removal statements differ, and the report does not say so.**
   - LeCroy (Rev A, Feb 2008) cites Base Spec rev 2.0, Table 4.13.
   - IDT copies Base 2.1 Table 4-9.
   - TEK1 quotes the Gen2 Rev 0.3 draft, with section numbers 4.4.8 and 4.4.3.5.3.
   - The report flags Rev 0.3 only.

10. **IDT's eye row says more than the report uses.** It says the eye includes random jitter at 1e-12, so the eye includes Rj, the HF-DJ row is deterministic only, and the pulse row says nothing about Rj.

## The eight points

**1. De-emphasis timing jitter removed before each figure at 5.0 GT/s.**
- IDT Table 19 note 10 (`tsi721_p37_39.html`, datasheet p.38) says that for 5.0 Gbps the de-emphasis timing jitter must be removed, with an additional high-pass function (Base 2.1 Fig. 4-21), and that the measurement uses a record of 1e6 UI of the compliance pattern.
- The rows cite it as follows:
  - Eye (p.34): notes 2, 3, 4 and 10.
  - Deterministic jitter above 1.5 MHz (p.35): notes 2 and 10.
  - Minimum pulse (p.34): notes 2 and 10.
- LeCroy p.14 says all three need de-emphasis removed with Eye Doctor. For the pulse it says "should be removed". The eye and the deterministic jitter say "requires".
- Tektronix:
  - TEK1 4.3.12 quotes the requirement for the deterministic jitter only (see finding 2).
  - TEK1 4.3.9 for the eye is silent (finding 1).
  - TEK2 5.4 and TEK3 footnote 5 are silent for the pulse. TEK2 says only that a transition from a de-emphasised to a full level has its centre offset from the zero crossing.
- Independent publishers, as I count them against the report's rows:

| Figure | Publishers who say it | Report's count |
|---|---|---|
| Eye | 2 (IDT, LeCroy) | 3 (wrong) |
| Deterministic jitter | 3 (IDT, LeCroy, Tektronix, with the Tektronix caveat) | 3 |
| Minimum pulse | 2 (IDT, LeCroy) | 2 |

- IDT note 10 and the Tektronix quote both come from the specification, so they are copies of one source rather than independent measurements.
- IDT's note is scoped "For 5.0 Gbps". I found no statement in a document that applies it to another rate.

**2. How the smallest pulse is defined.**
- It is a smallest value in a capture, as the report says.
- IDT note 10 gives 1e6 UI of the compliance pattern. Note 2 says at least 1e6 UI must be acquired.
- LeCroy p.17 defines it as the minimum time between 50% points of the transitions on each side of a one-UI pulse. It says the 50% point can differ on each side.
- TEK2 5.4 says "minimum single pulse width", centre to centre. TEK3 footnote 5 points to Data Period (Min).
- No document carries it to an error ratio, and none says random jitter is in it or taken out of it.
- IDT note 10 confirms the lone pulse: nominally 1 UI, bordered on both sides by opposite-polarity pulses (Base 2.1 Fig. 4-29). IDT limits it to 0.9 UI minimum at 5.0 GT/s, and the 2.5 column is "Not specified".

**3. Which de-emphasis level a 5.0 GT/s link uses.**
- PLX Err_2 (p.4):
  - If select_deemphasis (TS1/TS2 symbol 4, bit 6) is 0b, -6 dB is selected.
  - Setting the advertised bit to 1 (workaround 1) gives -3.5 dB always at 5.0 GT/s.
  - Workaround 2 forces -6 dB per lane, which the report does not mention.
  - With no bit at all, PLX says nothing.
  - The Polling.Compliance progression is as the report says: 2.5 G at -3.5, 5.0 G at -3.5, 5.0 G at -6.
- Both levels, with tolerances, in each document the report cites:
  - IDT Table 19 gives -3.5 as 3.0 to 4.0 dB at both rates and -6 as 5.5 to 6.5 dB at 5.0 only.
  - Agilent gives ±0.5 for each level (finding 5).
  - Tektronix TEK3 gives -5.5 to -6.5 dB "or" -3.0 to -4.0 dB in the 5.0 GT/s column. TEK2 shows the same "or" and the same ranges, but its extract is column-garbled.
- IDT note 11 is as the report says.

**4. The 2.5 GT/s eye.**
- I found no document that settles whether de-emphasis is inside it, so the report's "no document settles it" stands.
- The nearest evidence:
  - IDT note 10 is scoped to 5.0 Gbps.
  - TEK1 4.3.4 defines the Gen1 eye as average UI minus peak-to-peak TIE, and its procedure says to select the De-Emphasis measurement. It describes no removal step.
  - TEK1 pp.10 and 56 say transition and non-transition bits are separated for the voltage mask.
  - LeCroy, NXP and Agilent cover 5 GT/s.
- One more caution: the report says TEK2 Table 2 gives 2.5 GT/s clock recovery as first-order at 1.5 MHz. I could not confirm that. The extract cannot assign the cells to columns. TEK1 p.28 says 1.5 MHz for Rev 1.1 and 1 MHz for Gen2.

**5. The IBM figure.** DesignCon 2008, G. Edlund, IBM. Table 4, 5.0 GT/s, de-emphasised driver at -3.5 dB, through a lossy line. The figure is **12 ps** worst-case phase jitter over eight bits. It is a worst magnitude, not peak to peak (16 ps by my arithmetic). See findings 3 and 4.

**6. The report against itself.**
- The short answer and the table disagree on Tektronix for the eye (finding 1) and on the default level (finding 6).
- Row 1d's "2 or 3" for the method count is vague. By my count it is 2.
- Row 3 gives 5 publishers with the wrong members (finding 7).
- Row 4 (pulse) and row 2 (2.5 GT/s eye) agree with their short answers.
- The report's question numbers 2 to 4 are the lead's points 4, 3 and 2 in a different order. It has no row for the IBM figure.

**7. Is each document what the report says it is.**
- **IDT:** Tsi721 datasheet, 4 April 2016, copy on omo-ic.com. Table 19 pp.34-36, notes pp.37-38. Matches.
- **LeCroy:** "PCI Express 2.0 Serial Data Operator's Manual", Revision A, February 2008, software 5.3.0.X, document 915848 Rev A, LeCroy Corporation. Matches. The table of contents lists no appendix, so the Eye Doctor procedure is missing from this PDF, as the report says.
- **TEK1:** `tek_071177200.pdf`, "PCI Express Methods of Implementation (MOI)", 071-1772-00. The extract's cover and p.3 table of contents show no date or version. Its content is the RT-Eye module MOI. Matches.
- **TEK2:** DPOJET Opt. PCE, PCE3, version 4.2, 077-0267-00, 8/2014, 55W-30712-0. Matches.
- **TEK3:** RT-Eye PCI Express Compliance Module MOI, 071-2041-01, covering Rev 2.0. The report's "Table 14 and footnote 5" is correct (PDF p.28, printed p.22). I found no Table 14 or footnote 5 problem.
- **Agilent:** deck dated Mar. 2008, as a silo.tips copy.
- **PLX:** PEX8605 errata Version 1.8, 11/30/2012, Err_2 on p.4. Matches.
- **IBM:** DesignCon 2008, copyright IBM 2008. Matches.
- **Confidentiality:** none of these nine carries a marking in the HTML itself or in the PDF extracts, and a byte search of the PDFs found none. I could not see images in the PDFs, so a watermark drawn as an image would not show. The blocked or error files (`tek_RT-Eye_071204100.MOI`, `intel_arriavgz_phy_characteristics.html`, `efinix_link_control2.html`, `nxp_qoriq_linkctl2_thread.html`) are what the report says: challenge pages, access denied, and a page that is not the requested document.
- **Instructions in documents:** I met no text addressed to an agent.

**8. What the report missed.**
- The TEK1 note that Tektronix's module does not filter de-emphasis from its Dj measurement.
- IDT: the eye includes Rj at 1e-12.
- The Agilent slide p.10 puts 5G at -3.5 dB at 583 mV peak to peak and at -6 dB at 525 mV, against 758 mV at 2.5G.
- LeCroy p.5 and p.18 describe compliance captures of one million UI.
- TEK3 Table 2 gives explicit -3.5 and -6 dB ranges at 5.0 GT/s, and TEK3 p.28 has the Gen1 and Gen2 result mapping.

## What I could not check
- Any PDF page image, so every PDF statement is from the writer's extract. That includes the LeCroy, TEK1, TEK2, TEK3, PLX and IBM statements, and page numbers by form feed and footer.
- The column assignment in TEK2 Table 2.
- A watermark or marking drawn as an image in any PDF.
- IBM Table 3 and Table 4 as a figure; I used the extract's numbers.
- The specification itself (not read, per the brief).

## Confirmed in the document itself and seen only in an extract
- **Confirmed in the saved HTML:** IDT note 10 and its row citations (the notes column, `tsi721_p37_39.html` and `tsi721_page.html`), and the Agilent slide with ±0.5 (`silo_pcie2_compliance.html`).
- **Seen only in an extract:** all PDF statements above.
