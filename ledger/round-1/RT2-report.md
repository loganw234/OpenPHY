Saved by the lead from RT's second message of 2026-12-10 (received between 05:08 and 05:11 by the machine's clock; saved at 05:11),
word for word, by a script from the session's transcript. RT is the research agent (Sonnet); this is its answer to
the lead's narrow follow-up. Unverified until a verifier has read the saved documents against it.

# RT2 report: the de-emphasis's jitter and the pulse

**Short answer.**
- **Question 1:** a second publisher confirms that, at 5.0 GT/s, de-emphasis-induced timing jitter is taken out before the transmit eye width, the high-frequency deterministic jitter and the minimum pulse are figured. Teledyne LeCroy says so for all three and Tektronix for the deterministic jitter. Two of the three documents describe the removal only in words, so how well the three methods match is less certain.
- **Question 2:** no document I read says whether the 2.5 GT/s eye is figured on transition bits only or with de-emphasis inside.
- **Question 3:** a 5.0 GT/s transmitter supports both -3.5 and -6 dB, the link partner selects between them, and the default for a plain link is -6 dB.
- **Question 4:** the 0.9 UI minimum pulse is a smallest value seen in a capture of about 1e6 UI. No document carries it to an error ratio.

## Confidential-marking check

The ASMedia ASM1074 datasheet (`asmedia_ASM1074.pdf`) is marked confidential, so I have stopped using it. These figures in my earlier report came only from it and should be struck:
[cut from the public copy: figures from a document marked confidential; 4 lines]

[cut from the public copy: figures from a document marked confidential; 1 line]

I searched every other new file I saved for "confidential", "proprietary", "internal use" and "NDA". None carries such a marking. I did not search `tek_PCIe_DPOJET_MOI_55W-30712` and `tsi721_*` for those words in the first round beyond a grep that returned nothing. Checked at your request, they also return nothing.

## Findings

Document key (all in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\research\RT\fetched\`):

- **IDT** = `tsi721_page.html` and `tsi721_p37_39.html`. IDT Tsi721 datasheet, 4 Apr 2016, pp. 34–38. Table 19 and its notes 2–4 and 10. It copies PCI Express Base 2.1 Table 4-9. https://www.omo-ic.com/pdf/704531/TSI721A1-16GIL/P34-P36.html (and P37-P39).
- **TDL** = `lecroy_sda_pcie_gen2_om.pdf`. Teledyne LeCroy (written as LeCroy), "PCI Express 2.0 Serial Data Operator's Manual", Rev A, February 2008, software 5.3.0.X. Measurement tables on pp. 11–19. https://cdn.teledynelecroy.com/files/manuals/sda-pcie-gen2-om-e.pdf
- **TEK1** = `tek_071177200.pdf`. Tektronix, "PCI Express Methods of Implementation (MOI)" 071-1772-00, undated. It quotes the "Gen2 (Rev0.3)" specification. Sections 4.3.4, 4.3.9 and 4.3.12. https://download.tek.com/manual/071177200.pdf
- **TEK2** = `tek_PCIe_DPOJET_MOI_55W-30712.pdf`. Tektronix DPOJET PCE MOI v4.2, Aug 2014, section 5.4 (minimum pulse) and Table 2. https://download.tek.com/document/55W-30712-0%20PCIe_DPOJET_MOI.pdf
- **TEK3** = `tek_RT-Eye_071204101web.pdf`. Tektronix RT-Eye PCI Express Compliance Module MOI 071-2041-01, Table 14 and footnote 5. https://download.tek.com/manual/071204101web.pdf
- **AGI** = `silo_pcie2_compliance.html`. Agilent, "Successfully negotiating the PCI EXPRESS 2.0 Super Highway Towards Full Compliance", slides dated March 2008, pp. 5, 9 and 11. It is a third-party copy of a conference deck, not a paid specification. https://silo.tips/download/successfully-negotiating-the-pci-express-20-super-highway-towards-full-complianc
- **PLX** = `broadcom_pex8605_errata.pdf`. Broadcom/PLX PEX8605 errata v1.8, 30 Nov 2012, Err_2. https://docs.broadcom.com/doc/pci8605-Errata_v1_8_30Nov2012
- **IBM** = `designcon2008_edlund_pcie_timing_margins.pdf`. G. Edlund (IBM), DesignCon 2008, "PCI Express Timing Margins". Simulation, not a specification statement. https://www.magazines007.com/pdf/DesignCon_Greg_Edlund.pdf

| # | Question | What the documents say | Publishers |
|---|---|---|---|
| 1a | Eye width (0.75 UI) at 5.0 GT/s: is the de-emphasis jitter removed first? | IDT: the eye row cites notes 2, 3, 4 and 10, and note 10 says "for 5.0 Gbps, de-emphasis timing jitter must be removed". The removal is an extra high-pass function (Base 2.1 Fig. 4-21) on a record of 1e6 UI. Note 4 adds that raw jitter is convolved with a worst-case clock-recovery bandwidth filter and the eye centre is found afterward. TDL (p. 17, "Ttx-eye"): "Requires removing de-emphasis" using the Eye Doctor "Equalizer Emulation" option, after which eye diagrams are built and eye width measured. TDL says the procedure is in an appendix of the manual, which is not in the PDF I have. | 2 (IDT, TDL). Tektronix says only that the Gen2 eye is the "Jitter Eye Opening", at BER 1e-12, with clock-recovery filtering (TEK1 4.3.9). It does not say de-emphasis is removed. |
| 1b | HF deterministic jitter (0.15 UI) | IDT: row cites notes 2 and 10, so de-emphasis jitter is removed first. TDL (p. 11, p. 18): "Requires removing de-emphasis, using Eye Dr", then the filter PCIeG2Hhi (unity gain above 1.5 MHz, 0.001 below) and "look at DJ" from effective jitter decomposition. TEK1 4.3.12 (Gen2 Rev 0.3 note): "De-emphasis effects must be filtered out as a post processing operation", over a record of 1e6 samples, Dual-Dirac model. | 3 (IDT, TDL, Tektronix) |
| 1c | Minimum pulse (0.9 UI) | IDT note 10: de-emphasis timing jitter removed by the extra high-pass function; the pulse is nominally 1 UI and is bordered on both sides by opposite-polarity pulses. TDL (p. 11): "jitter caused by de-emphasis should be removed. This is done using Eye Dr". TEK2 5.4 says only that the pulse is measured centre to centre and that a de-emphasised-to-full transition has its centre offset from the zero crossing. It does not say the de-emphasis shift is removed. Tek's RT-Eye (TEK3 footnote 5) does not support the measurement. | 2 (IDT, TDL) say removed; TEK2 differs by saying only that centres are offset |
| 1d | Method: which filter, on what | Eye Doctor equalizer emulation applied to the waveform before eye and jitter figures (TDL). The extra HPF (Fig. 4-21 filter) on the jitter record (IDT). TDL also uses its PCIeG2Hhi and PCIeG2Hlo filters for the high- and low-frequency terms. Agilent (p. 9): at 2.5 GT/s the phase-jitter filter is a one-pole high-pass; at 5 GT/s it is a "step band pass filter". No document gives the HPF corner or the Eye Doctor tap set. | 2 or 3; the exact method is stated in words only |
| 2 | 2.5 GT/s eye: transition bits only, or de-emphasis inside? | Not stated in any document I read. IDT says 2.5 and 5.0 GT/s use different jitter-determination methods and that 2.5 GT/s may be measured near the pins. TEK1 (Gen1 eye width, 4.3.4) gives only a histogram-based eye width = average UI minus peak-to-peak TIE. TEK2 Table 2 lists 2.5 GT/s clock recovery as a first-order filter at 1.5 MHz "with 75% edge density of Compliance Pattern". TDL covers 5 GT/s only. The statement that "de-emphasis effects must be filtered out" in TEK1 is attached to tTX-DJ-DD, which is a 5.0 GT/s term. | 0 |
| 3 | Which de-emphasis a 5.0 GT/s transmitter supports; default or link-partner choice | Both -3.5 and -6 dB are specified at 5.0 GT/s (AGI p. 5 "-3.5 +/- 0.5 OR -6.0 +/- 0.5"; IDT Table 19 rows for both; TEK2 Table 2 "or"). The link partner chooses: PLX says the transmitter must use -6 dB when the received "select_deemphasis" bit (TS1/TS2 symbol 4, bit 6) is 0, so 1b gives -3.5 dB. Without the bit, -6 dB at 5.0 GT/s; the erratum's workaround 1 sets the advertised bit to 1 so the link stays at -3.5 dB. IDT note 11: root complex de-emphasis is set from the upstream controller, and a downstream transmitter is set by a command issued at 2.5 Gb/s. PLX also gives the Polling.Compliance sequence: 2.5 GT/s at -3.5 dB, then 5.0 GT/s at -3.5 dB, then 5.0 GT/s at -6 dB. TI TUSB7340 shows a Link Control 2 "Selectable De-Emphasis" bit that has no function and reads zero, and a sticky COMPLIANCE_DEEMPH bit (`ti_tusb7340.html`). | PLX, IDT, TI, Agilent, Tek (5 publishers on both levels being allowed; 1 publisher, PLX, on the bit meaning and default) |
| 4 | How the 0.9 UI pulse is defined: smallest in a capture, or carried to an error ratio? | A smallest value in a capture. IDT note 10: measured "by accumulating a record of 10^6 UI" while the device sends the compliance pattern. TDL (p. 17): "Minimum time between 50% point of the transitions on each side of a one UI wide pulse", and the 50% point can differ on each side. TEK2 5.4: "minimum single pulse width", transition centre to centre. TEK3 footnote 5: for Gen2 use the oscilloscope's Data Period (Min) measurement. No document extrapolates it to 1e-12 or says random jitter is included. | 3 (IDT, TDL, Tektronix) |

## Context, not a finding

IBM (DesignCon 2008, simulation of an ideal driver) shows de-emphasis moves the zero crossings. With -3.5 dB at 5.0 GT/s the worst phase jitter of eight bits is 12 ps (Table 4, 5.0 GT/s). This supports the idea that the shift exists and is removed by the tools above. It says nothing about the specification's text.

## Looked for, not found

- A second publisher, or a document, that says whether de-emphasis effects are removed for the 2.5 GT/s eye or kept in. A statement that the 2.5 GT/s eye is figured on transition bits only.
- The corner frequency and order of the "additional HPF" in IDT note 10, and the Eye Doctor settings and appendix TDL refers to. The PCI Express Base 2.1 Fig. 4-21 itself, which I did not fetch.
- Any document saying that the 0.9 UI minimum pulse is figured to a BER or includes random jitter.
- A document that contradicts IDT note 10. TEK2's minimum-pulse text and TEK1's Gen2 eye text are silent on it, and I read them as silence, not contradiction.
- A plain statement of what is "required" versus "selectable" for 5.0 GT/s transmitters, beyond the behaviours above.
- The PCI Express specification or a copy: I did not fetch it. A search surfaced a copy of the Base 2.0 specification on archive.org and the CEM on Scribd, and I left both alone.

## Files fetched this round (all in the fetched folder)

- **Read and used:** `lecroy_sda_pcie_gen2_om.pdf`, `tek_071177200.pdf`, `tek_RT-Eye_071204101web.pdf`, `silo_pcie2_compliance.html`, `broadcom_pex8605_errata.pdf`, `ti_tusb7340.html`, `designcon2008_edlund_pcie_timing_margins.pdf`.
- **Blocked or error pages saved, not read:** `tek_RT-Eye_071204100.MOI` (challenge page), `intel_arriavgz_phy_characteristics.html` (access denied), `efinix_link_control2.html` (404), `nxp_qoriq_linkctl2_thread.html` (challenge page).
- Text extracts are in `...\RT\work\txt\`. I did not retry any blocked site.
