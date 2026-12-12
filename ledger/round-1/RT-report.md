Saved by the lead from RT's message of 2026-12-10 (received about 04:50), word for word, by a script from the
session's transcript. RT is the research agent (Sonnet) sent to read what USB at 5 Gb/s and PCI Express at
5.0 GT/s allow a transmitter. Not yet read by a verifier. RT's own standing marks are not verification.

# RT report: transmit limits at 5 Gb/s

**Summary.** I could not read the USB 3.2 specification, the USB-IF compliance documents or the PCI Express specification. USB-IF's site puts a legal-terms "I agree" box on its document pages, which I did not accept. PCI Express I did not touch. Every figure below therefore comes from vendor datasheets, test-tool reports and test-equipment guides that quote the specifications.

- **USB 5 Gb/s transmit total jitter is 132 ps (0.66 UI) at 1e-12, with deterministic jitter at most 86 ps.** Three documents from different publishers give these figures.
- **PCI Express 5.0 GT/s transmit eye width is at least 0.75 UI (150 ps).** The deterministic-jitter term is at most 0.15 UI (30 ps) and the RMS jitter below 1.5 MHz at most 3.0 ps. Each of these is given by at least two publishers.
- **The 5.0 GT/s transmitter de-emphasis tolerance and the clock-recovery bandwidth differ between specification revisions.** They are in "Disagreements" below.
- **No document I read states whether de-emphasis's own shift of the crossings is inside the limits.**

**Standing marks.** [V] means two or more documents from different publishers give the figure. [1] means one publisher (one reading). "Tek" is Tektronix and "KS" is Keysight. Where several documents come from one publisher I say so. The standing marks are mine and are not independent verification.

**Stop point.** The usb.org document pages carry a click-through "I agree to the above-stated legal terms" box (script `/modules/custom/omnia_file_agreement_popup/js/script.js`). I read that script only. The USB 3.2 Rev 1.1 file (`usb_32_202206_1.zip`, about 24 MB) and the USB 3.0 e-compliance white paper (`USB_3_0_e-Compliance_methodology_0p5_whitepaper.pdf`) both sit on that host, and I did not fetch either. The earlier note in FINDINGS that this download is the owner's call still applies.

**Document key** (all saved in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\research\RT\fetched\`; text extracts in `...\RT\work\txt\`):

- **A** = `tek_PCIe_DPOJET_MOI_55W-30712.pdf`. Tektronix, DPOJET PCE/PCE3 PCI Express MOI v4.2, Aug 2014. The tables are in section 2 (Tables 2, 4, 5). URL: https://download.tek.com/document/55W-30712-0%20PCIe_DPOJET_MOI.pdf
- **B** = `tsi721_p31_33.html`, `tsi721_page.html` and `tsi721_p37_39.html`. IDT Tsi721 datasheet, 4 Apr 2016, pp. 31–38. Table 18 (receiver) and Table 19 (transmitter) are stated to be copied from Base 2.1 Tables 4-12 and 4-9. URL: https://www.omo-ic.com/pdf/704531/TSI721A1-16GIL/P34-P36.html (a distributor mirror; the same pattern gives P31-P33 and P37-P39).
- **C** = `ti_ds50pci402.pdf`. TI DS50PCI402, SNLS320H, Mar 2013, electrical characteristics table. URL: https://ti.com/lit/gpn/ds50pci402
- **D** = `ti_xio2001.html`. TI XIO2001 (JAJSQ97J, Jan 2021), section 6.6. It is 2.5 GT/s only, and the saved page is the Japanese-language version. URL: https://ti.com/document-viewer/ja-jp/XIO2001/datasheet/GUID-638C5EEF-E7B9-46A0-9D38-9E9C973EFF95
- **E** = `keysight_D9050PCIC_gen5_moi.pdf`. Keysight D9050PCIC Methods of Implementation, v5.8.0.0, 23rd ed., June 2026. It tests a Base 5.0 device at 2.5 and 5.0 GT/s. Chapter 4 covers 2.5 GT/s and chapter 8 covers 5.0 GT/s. URL: https://www.keysight.com/al/en/assets/9922-01254/reference-guides/D9050PCIC-PCIeGen5-Test-Software-MOI-latest.pdf
- **F** = `nxp_pcie2_test_report.pdf`. A Keysight Infiniium PCIe 2.0 report, dated 2015-01-28, hosted on NXP's community site. It tests a system board against CEM 2.0.
- **G** = `idt_89HPES16NT16G2.html`. IDT 89HPES16NT16G2 datasheet, 17 Dec 2013, PCIe AC timing tables.
- **H** = `ti_tidubb8.pdf`. Tektronix TekExpress USB 3.1 report plus BERTScope receiver report, Dec 2015, in TI's reference design TIDA-00882. URL: https://ti.com/lit/pdf/tidubb8
- **I** = `ti_usb32_tx_compliance.pdf` and `ti_3m_pre_compliance.pdf`. Two Keysight D9020USBC USB 3.2 reports, run 2024-04-12 and 2026-07-30. They cite "USB 3.2 Specification Rev 1.0, Table 6-19". URL: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/138/3m_5F00_pre_5F00_compliance.pdf
- **J** = `ti_USB0.pdf`. Tektronix TekExpress USB 3.2 report, 2026-07-22, citing Rev 1.0 Tables 6-17, 6-18 and 6-19.
- **K** = `usbif_td1p3_hub_ufp_fail_ti.pdf`. A report headed "TD.1.3 Transmitted Eye Test" with SigTest output. It is attributed to USB-IF by its file name only. URL: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/138/USB_2D00_IF_5F00_Hub_5F00_UFP_5F00_TD1p3_5F00_USB3.2_5F00_SS_5F00_Fail_5F00_02212023_5F00_Legacy.pdf
- **L** = `asmedia_ASM1074.pdf`. ASMedia ASM1074 datasheet, section 6.3, "Refer to USB 3.0 Specification Rev. 1.0", with normative and informative tables.
- **M** = `electronicdesign_usb30_phys.html` (Tektronix author, Jan 2009) and `electronicdesign_usb30_cert.html` (23 Feb 2011).
- **N** = `ti_tusb1310.pdf` and `ti_tusb1310a.html`. TI TUSB1310 and TUSB1310A datasheets.

## 1. USB 5 Gb/s (Gen 1) transmitter

| Item | Figure | Where read | Standing |
|---|---|---|---|
| Total jitter TJ | at most 132 ps (0.66 UI) at 1e-12 | H (Tek, Dual-Dirac, 10E-12), I (Keysight, "Rev 1.0, Table 6-19", TJ = DJ(CP0) + 14.069 x RJrms(CP1)), J (Tek, Table 6-19), K (0.66 UI, 132 ps) | [V] |
| Deterministic jitter DJ | at most 86 ps (0.43 UI) | H, I, J, K | [V] |
| Random jitter | Tek: at most 3.27 ps RMS (J lists it as "Informative"). K: at most 3.270 ps, and 14.068 x Rj at most 0.23 UI (46 ps). Keysight lists RJ as "Information Only". TI says the specification requires 2.42 ps RMS after the jitter transfer function (N, TUSB1310A, section 5, clock-source guidance). | H, I, J, K, N | 3.27 ps [V]; 2.42 ps [1] for transmit |
| Eye width at 1e-12 | at least 68 ps (= 200 ps - 132 ps) | H ("Width@BER", 68.0 ps) and J ("Table 6-18") | [1]: both are Tek. KS reports no width limit. |
| Eye height at the test point | 100 mV to 1.2 V (differential peak-to-peak) | H, I, J, K | [V] |
[cut from the public copy: figures from a document marked confidential; 7 lines]
| Test point | Normative parameters are at TP1, the far end of a reference test channel plus reference cable. TP2 is the point nearest the device and is not used for the normative limits. Tek reports label it "Compliance (TP1) - Far End" (H, 2015) and "(TP4) - Far End" (J, 2026). Keysight reports list "Short Channel" and "Far End (CTLE ON)" (I). | M (2011), H, I, J | [V] |
| Reference equaliser | A reference continuous-time linear equaliser (CTLE) is applied to the TP1 waveform. | M, I ("CTLE ON") | [V] |
| Clock-recovery filter | M (2009): second-order PLL, damping 0.7, corner 10 MHz. M (2011): closed-loop bandwidth 10 MHz, damping 0.707, jitter-transfer -3 dB at 4.9 MHz. Both use 1 M UI of data, and jitter is extrapolated to 1e-12 with RJrms x 14.069. | M | [1]; the two articles are the same author's employer (Tek) |

## 2. PCI Express 5.0 GT/s transmitter, with 2.5 GT/s for comparison

All of these come from quoting documents. Base 2.0/2.1 values come from B, A, C, D and G. Base 5.0 values come from E.

| Item | Figure | Where read | Standing |
|---|---|---|---|
| 5.0 GT/s eye width TTX-EYE | at least 0.75 UI (150 ps), including random jitter at 1e-12 but not SSC or reference-clock jitter | B (Table 19), A (Table 2: "0.75 UI (min) / 150 ps (min)") | [V] |
| 5.0 GT/s uncorrelated total jitter | Base 5.0: TTX-UTJ at most 50 ps peak-to-peak at 1e-12 (0.25 UI, which agrees with the 0.75 UI eye) | E (ch. 8, Table 35) | [1] |
| 5.0 GT/s deterministic jitter | HF DJ (above 1.5 MHz) at most 0.15 UI (30 ps). Base 5.0: TTX-UDJDD at most 30 ps peak-to-peak. | B, C, G, A (0.15 UI = 30 ps); E (30 ps) | [V] |
| 5.0 GT/s low-frequency RMS jitter | TTX-LF-RMS at most 3.0 ps RMS, over 10 kHz to 1.5 MHz | B, C, A (3rd-order low-pass at 1.5 MHz) | [V] |
| 5.0 GT/s random jitter (informative) | TTX-RJ 1.4 to 3.6 ps RMS; also 0.0x ranges at other rates | E (Table 39) | [1] |
| 5.0 GT/s pulse-width jitter | TTX-UPW-TJ at most 40 ps peak-to-peak at 1e-12; TTX-UPW-DJDD at most 40 ps peak-to-peak | E (Tables 37, 38) | [1] |
| 5.0 GT/s minimum pulse | TMIN-PULSE at least 0.9 UI (not specified at 2.5 GT/s). Measured with the de-emphasis timing jitter removed by an extra high-pass filter. | B (note 10), G, A | [V] |
| 5.0 GT/s swing | VTX-DIFF-PP 0.8 to 1.2 V. Low swing 0.4 to 1.2 V (no de-emphasis). | B, A, C (800–1200 mV), E | [V] |
| 5.0 GT/s de-emphasis levels | -3.5 dB and -6 dB. Both are allowed; the compliance patterns select either. Which one is "required" is not stated in the text I read. | B, A, E, F ("5.0 GHz at -3.5 dB and 5.0 GHz at 6.0 dB") | [V] |
| 5.0 GT/s de-emphasis tolerance | -3.5 dB: 3.0 to 4.0 dB; -6 dB: 5.5 to 6.5 dB (Base 2.1). See "Disagreements" for the Base 5.0 ranges. | B, A, C | [V] for 2.1; see below |
| 5.0 GT/s rise and fall | at least 0.15 UI (20% to 80%); mismatch at most 0.1 UI | B, A | [V] |
| 5.0 GT/s unit interval | 199.94 to 200.06 ps; SSC 0 to -5000 ppm, 30 to 33 kHz, df/dt at most 1250 ppm/µs | B, A, E | [V] |
| 5.0 GT/s Tx PLL bandwidth | 8 to 16 MHz with at most 3.0 dB peaking, or 5 to 16 MHz with at most 1.0 dB | B only. F applied "PLL 16 MHz, damping 0.54" as its worst-case filter. | [1] |
| 2.5 GT/s eye width | at least 0.75 UI (300 ps) | B, D, A | [V] |
| 2.5 GT/s median-to-maximum jitter | at most 0.125 UI. Not specified at 5.0 GT/s. | B, D, A | [V] |
| 2.5 GT/s deterministic jitter, Base 5.0 | TTX-UTJ at most 100 ps peak-to-peak at 1e-12; TTX-UDJDD at most 100 ps | E (ch. 4, Tables 8, 9) | [1] |
| 2.5 GT/s swing and de-emphasis | swing 0.8 to 1.2 V; -3.5 dB (3.0 to 4.0 dB in Base 2.1; -4.5 to -2.5 dB in Base 5.0) | B, D; E | [V] |
| Filter that splits low from high jitter | 1.5 MHz. Below it is the RMS term TTX-LF-RMS; above it is the HF deterministic term. Tek uses a 3rd-order low-pass at 1.5 MHz for LF. | B, C, A | [V] |
| Clock recovery for the eye | A (Rev 2.0): second-order PLL, 0.707 damping, 1.0 MHz, plus a 3rd-order 1.5 MHz low-pass. See "Disagreements" for E. | A | [1] |
| Test load and point | 5.0 GT/s is measured into the compliance test load with an oscilloscope of at least 12.5 GHz, deconvolving the test board to give a "measurement at Tx pins" (Base 2.1 Figs. 4-23, 4-24). 2.5 GT/s can be measured within 200 mils of the pins. Base 5.0 refers to Section 8.3.1, Fig. 8-1. | B (note 2), D (note 2), E | [V] |
| After the connector (CEM 2.0, informative here) | Add-in card at 5.0 GT/s: eye width at 1e-12 at least 123 ps; TJ at most 77 ps; DJ at most 57 ps (A, Table 5). System board, ideal load after the connector: eye width at least 108 ps (no crosstalk) or 95 ps (with crosstalk); TJ at most 92 or 105 ps; DJ at most 44 or 57 ps (F). | A, F | [1] each; A and F are different parts of CEM |

## 3. Receiver side at 5 Gb/s

| Item | Figure | Where read | Standing |
|---|---|---|---|
| USB stressed-eye random jitter | 2.42 ps RMS (calibrated value 2.25 ps) | H (BERTScope report), N (TI 2.42 ps) | [V] |
| USB stressed-eye height and de-emphasis | 180 mV, de-emphasis 3.00 dB; the report is headed "DUT Type: Device". FINDINGS records 180 mV for testing a host and 145 mV for a device. | H | [1]; see "Disagreements" |
| USB jitter tolerance | stressed eye plus sinusoidal jitter. Template targets: 400 ps at 0.5 MHz, 200 ps at 1 MHz, 100 ps at 2 MHz, then 40 ps at 4.9, 10, 20, 33 and 50 MHz. The test is 3.0e10 bits with at most 1 error. | H | [1] |
| USB receiver CDR and tolerance setup | CDR bandwidth 11 MHz with 2.09 dB peaking (BERTScope), where the jitter-transfer -3 dB is 4.9 MHz | H, M | [1] |
[cut from the public copy: figures from a document marked confidential; 1 line]
| PCI Express receiver eye at 5.0 GT/s | Receiver eye time is N/A at 5.0 GT/s. At 2.5 GT/s it is at least 0.40 UI (160 ps) at 1e-12, at the Rx pins into a 2 x 50 ohm load. | B (Table 18, note 1), A | [V] |
| PCI Express receiver eye height | at least 120 mV (common clock) or 100 mV (data clocked) at 5.0 GT/s; 175 mV at 2.5 GT/s. Maximum 1.2 V. | B, A | [V] |
| PCI Express Rx inherent timing at 5.0 GT/s | TRX-TJ-CC at most 0.40 UI; TRX-TJ-DC at most 0.34 UI; TRX-DJ-DD-CC at most 0.30 UI (60 ps); TRX-DJ-DD-DC at most 0.24 UI. TRX-MIN-PULSE at least 0.6 UI (120 ps). | B; A (0.30 UI = 60 ps; 0.6 UI = 120 ps) | [V] for 0.30 UI and 0.6 UI; [1] for the others |
| PCI Express Rx test signal at 5.0 GT/s (common clock) | HF RMS jitter (1.5 to 100 MHz) 3.4 ps; max tolerable DJ 88 ps; LF RMS jitter (10 kHz to 1.5 MHz) 4.2 ps; min pulse 0.6 UI | G | [1] |
| Receiver median-to-maximum | at most 0.3 UI at 2.5 GT/s only | B, A | [V] |

## 4. Where each limit sits, and de-emphasis

| Limit | Where | De-emphasis shift of the crossings inside it? |
|---|---|---|
| USB TJ, DJ, eye width, eye height | At TP1, the far end of the reference channel and cable, after the reference CTLE and the golden clock recovery. Not at the die or the pins. | Not stated in any document I read. M says the amount of de-emphasis changes ISI and DDJ, so the channel-end data-dependent jitter is measured with the transmitter's own setting included. This is my inference, not a quotation. |
| USB swing and de-emphasis | at the transmitter output (normative table in L); the tools measure 100 mV to 1.2 V at TP1 | not applicable |
[cut from the public copy: figures from a document marked confidential; 1 line]
| PCI Express 5.0 GT/s jitter terms | At the Tx pins in the compliance load, with the test board deconvolved. | The pulse-width test says the de-emphasis timing jitter is removed with an extra high-pass filter (B, note 10). B's eye note says 2.5 and 5.0 GT/s use different jitter-determination methods. Whether the 0.75 UI eye includes de-emphasis crossing shifts is not stated. |
| PCI Express 2.5 GT/s eye | At the Tx pins, or within 200 mils with deconvolution recommended | not stated |
| PCI Express CEM figures | After the connector, into an ideal load | not stated |
| Receiver limits | At the Rx pins into a 2 x 50 ohm reference load (PCI Express); after the reference channel (USB, stressed eye) | not applicable |

## Disagreements

- **De-emphasis tolerance at 5.0 GT/s.**
  - Base 2.0/2.1 (B, A, C): -3.5 dB is 3.0 to 4.0 dB and -6 dB is 5.5 to 6.5 dB.
  - Base 5.0 as implemented by E: -3.5 dB is -4.5 to -2.5 dB (±1 dB) and -6.0 dB is -7.5 to -4.5 dB (±1.5 dB).
  - This is a change between specification revisions, not a reading error. E also shows non-transition swing minimums of 0.4765 V and 0.3374 V.
- **Clock-recovery bandwidth for 5.0 GT/s.**
  - A (Rev 2.0): a second-order PLL with 0.707 damping at 1.0 MHz, plus a 3rd-order 1.5 MHz low-pass.
  - E (Base 5.0): a loop bandwidth of 5.0 MHz at 5.0 GT/s, first-order, or second-order with 0.707 damping when SSC is present.
  - F used a 16 MHz, 0.54-damping worst-case PLL.
  - I did not resolve which applies to the 150 ps eye.
- **PCI Express receiver eye at 5.0 GT/s.**
  - B (Table 18): N/A at 5.0 GT/s.
  - A: not specified at 5.0 GT/s.
  - G lists 0.4 UI under both Gen 1 and Gen 2. I read G as probably mis-transcribed, since B and A agree.
- **Receiver deterministic jitter at 5.0 GT/s.** A and B give 0.30 UI (60 ps) as an inherent error. G gives 88 ps as a tolerated stress. These are probably different parameters (Base 2.1 Tables 4-11 and 4-12), not a conflict, but I did not confirm that.
- **Minimum pulse at 5.0 GT/s.** A's table row reads "0.9 UI (min)" with "150 ps (min)" beside it, but 0.9 UI is 180 ps. The 150 ps is probably the neighbouring eye-width row bleeding into the extraction.
- **USB stressed-eye height.** H shows 180 mV for a "Device" DUT. FINDINGS says 180 mV tests a host and 145 mV tests a device. I could not tell whether H's label or FINDINGS is right.
- **USB test-point name.** H calls it TP1 and J calls it TP4. I did not resolve whether the point moved between revisions or between tool versions.
- **USB RJ.** Tek lists 3.27 ps as a limit (H) or "Informative" (J), and Keysight reports it as "Information Only" (I). The only fixed 2.42 ps is the stress value in H and the TI note in N.
[cut from the public copy: figures from a document marked confidential; 1 line]

## Looked for, not found

- Neither the USB 3.2/3.0 specification nor any USB-IF compliance text was read (see the stop point above). The TX-eye mask coordinates and Table 6-8 to 6-11 wording are therefore missing. So is the informative TX/channel/RX split, and any statement of whether TTX-EYE is a pin or TP1 quantity.
- PCI Express Base spec text, the compliance test load figure, and any statement that either de-emphasis level is "required" at 5.0 GT/s.
- A second publisher for the 5.0 GT/s Tx PLL bandwidth/peaking, the Base 5.0 UTJ/UDJDD/PWJ limits, the USB minimum pulse and informative eye, the PCI Express receiver stress terms, and the CEM 2.0 numbers.
- A second, non-Tek source for the USB 68 ps eye width.
- A document stating whether de-emphasis crossing shifts count inside the PCI Express eye or the USB jitter limits.
- Stopped without retry (sites blocked automated fetches): Keysight D9020USBC MOI and 9018-07789 (HTML only, saved but not read), Keysight D9040PCIC (403), Teledyne LeCroy doc 14227 (error 522), NXP PTN36001 (block page), Cadence forum (challenge page), Renesas APN (access denied), Microchip AN2616 (denied), MathWorks and O'Reilly (denied), FHI (404). I did not use Scribd or GitHub copies of the CEM or other specifications.

## Fetched files

All are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\research\RT\fetched\`. I read text extracts only and ran nothing. The extraction script is `...\RT\work\strip.py`, run with `python -I`.

- **Read and used:** `ti_tidubb8.pdf`, `ti_usb32_tx_compliance.pdf`, `ti_3m_pre_compliance.pdf`, `ti_USB0.pdf`, `usbif_td1p3_hub_ufp_fail_ti.pdf`, `asmedia_ASM1074.pdf`, `electronicdesign_usb30_phys.html`, `electronicdesign_usb30_cert.html`, `ti_tusb1310.pdf`, `ti_tusb1310a.html`, `tek_PCIe_DPOJET_MOI_55W-30712.pdf`, `tsi721_page.html`, `tsi721_p31_33.html`, `tsi721_p37_39.html`, `idt_89HPES16NT16G2.html`, `ti_ds50pci402.pdf`, `ti_xio2001.html`, `keysight_D9050PCIC_gen5_moi.pdf`, `nxp_pcie2_test_report.pdf`.
- **Fetched, only skimmed or not needed:** `ti_usb32_rx_jtol.pdf` (10 Gb/s), `ti_USB3_CC1.pdf`, `ti_Tek000.pdf`, `keysight_5990-4115.pdf`, `teledyne_usb32_datasheet.pdf`, `ni_serial.pdf`, `tek_PCIExpress_MOI_DPOJET.pdf`, `tek_TekExpress_PCIe_datasheet.pdf`, `samtec_pciec_gen2.pdf`, `ti_snla421.pdf`, `ti_snla433.pdf`, `ti_slla613.html`, `ti_spracv3.html`, `sij_gen5.html`, `tek_pcie_gen5_brief.html`, `tsi721_p40_42.html`, `idt_89HPES32NT24AG2.html`, `tek_basics_serial_scribd.html`.
- **Error or blocked pages saved:** `keysight_D9020USBC_moi.pdf`, `keysight_9018-07789.pdf`, `keysight_D9040PCIC_moi.pdf`, `lecroy_14227.pdf`, `mathworks_usb3_compliance.html`, `oreilly_pcie_tx.html`, `microchip_an2616.html`, `nxp_PTN36001.pdf`, `cadence_forum_usb3_cdr.html`, `renesas_APN_20140513.pdf`, `fhi_ss_cert.html`.
- The search tool's own summaries sometimes gave wrong figures, so none of its summaries are used; every figure above was read in the saved files.

## The three figures I would trust least

1. **USB eye width of at least 68 ps.** Only the two Tek documents (H and J) state it. It equals 200 ps minus the 132 ps TJ, so it may be a derived number in Tek's software, not a limit in the specification. Keysight lists no width limit.
2. **PCI Express 5.0 GT/s 0.75 UI eye and the 150 ps figure.** The 0.75 UI is [V], but the clock-recovery filter that defines it is not settled (A says 1.0 MHz and E says 5.0 MHz). B notes that the 2.5 and 5.0 GT/s methods differ. A's "0.9 UI = 150 ps" row shows the table extraction is unreliable.
[cut from the public copy: figures from a document marked confidential; 1 line]
