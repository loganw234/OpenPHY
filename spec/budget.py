"""The budget. Writes spec/targets.json, which owns every pass line in round 1.

Run:    python -I spec/budget.py            writes spec/targets.json
        python -I spec/budget.py --check    fails if the file on disk is not what this script writes

Three kinds of number are kept apart, and each carries its standing:
  read      a figure from research/FINDINGS.md, with the standing it has there
  computed  arithmetic on figures in this file
  allotted  the lead's proposal for how much of a bit time a part may use. No
            measurement stands behind an allotment. Round 1 exists to find out
            whether each can be met; changing one is a seam commit.
  assumed   a stand-in for something nobody has read or built yet

The receiver's timing budget, per rate, in bit times (UI):
  what arrives closed (the protocol's figure) + what the receiver adds
  (bounded parts added as they are, random parts as 2 x Q x their RMS, in
  root-sum-square with any random part that arrives) must stay below 1 UI.
What is left is printed as 'left_ui'. A negative figure stops the script.

The transmitter (the lead's decisions of 2026-12-10, after the study BQ, its verifier VBQ, the protocol reading
RT and its verifier VRT, corrected the same morning after the research's second answer). tx_bounded_ui_pp is
the clock edge band and the stage's own closure together, with the de-emphasis's own shift of the crossings
through the pad left out, as PCI Express's measurement at 5.0 GT/s leaves it out as read. For each rate of the
first version it is worked out, not typed:
  tx_bounded_ui_pp = the smaller of the plan's 0.100 and what each protocol limit read for the rate leaves
    (eye: 1 - limit - 2 Q tx_random; deterministic jitter: the limit;
     smallest pulse: 1 - limit - pulse_capture_sigmas x tx_adjacent_edge_random)
  tx_stage_ui_pp = tx_bounded_ui_pp - edge_band          (worked out, not an allotment of its own)
and for each rate, de-emphasis and end of the pad's capacitance range:
  eye_width_min_ui_simulated = 1 - pad_loss - tx_bounded_ui_pp
where pad_loss is what the pad network takes from an ideal source (spec/pad.py, solved exactly; it is the
de-emphasis's shift, nothing without de-emphasis) and edge_band is the band every clock edge that bounds a bit
lies in (the rate's phase spacing plus the duty-cycle range). The protocols' transmit limits are checked by name.
"""
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGETS = os.path.join(HERE, "targets.json")
RATES = os.path.join(HERE, "rates.json")

if __package__:
    from . import pad
else:                                   # run as a script with -I: the tree's root is not on the path
    sys.path.insert(0, os.path.dirname(HERE))
    from spec import pad

# ---------------------------------------------------------------- the frame

N_INTERLEAVE = 4                       # PLAN D4, D5
DIVIDERS = [1, 2, 4]                   # PLAN D6
BAND_GHZ = [1.25, 1.62]                # PLAN D6
ROTATOR_BITS = 8                       # PLAN D6: a step of 1/64 UI at D=1
BER = 1e-12                            # PLAN section 6, P0: 1e-12 unless stated


def q_of(ber):
    """Q such that 0.5 x erfc(Q / sqrt 2) = ber, by bisection."""
    lo, hi = 0.0, 20.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if 0.5 * math.erfc(mid / math.sqrt(2.0)) > ber:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------- read figures (FINDINGS)

READ = {
    "usb_rx_random_jitter_ps_rms": {"value": 2.42, "standing": "confirmed", "source": "FINDINGS table 2.3; stated at a bit error ratio of 1e-10"},
    "usb_rx_sinusoidal_jitter_ps": {"value": 40.0, "standing": "confirmed", "source": "FINDINGS table 2.3; at 50 MHz"},
    "usb_rx_eye_height_mv": {"host": 180.0, "device": 145.0, "at_ber": 1e-6, "standing": "confirmed", "source": "FINDINGS table 2.3"},
    "sata_total_jitter_ui": {"1.5": 0.37, "3.0": 0.37, "6.0": 0.52, "standing": "read once", "source": "FINDINGS 2.4"},
    "xaui_total_jitter_ui": {"value": 0.35, "standing": "read once", "source": "FINDINGS 2.4"},
    "pcie_5g_low_frequency_jitter_ps_rms": {
        "value": 3.0, "standing": "confirmed",
        "source": "publishers' copies of the PCI Express Base 2.x tables (research RT, checked by VRT); FINDINGS 2.4 had it once",
        "note": "History: Revision 6.0's table (Table 8-6) has no such row at 5.0 GT/s; not checked, not used.",
    },
    "transmit_swing_v": {"range": [0.8, 1.0], "standing": "confirmed",
                         "source": "PCI Express Base Specification, Revision 6.0, Table 8-6, VTX-DIFF-PP (page 1348), full "
                                   "swing, differential peak to peak (RP, VRP)",
                         "note": "Corrected in the third round from 0.8 to 1.2 V (FINDINGS table 2.3, for PCI Express and USB "
                                 "together). USB's own 0.8 to 1.2 V at its connector is in protocol_tx_limits.reported."},
    "deemphasis_db": {
        "pcie": {"2.5": [3.5], "5": [3.5, 6.0], "standing": "confirmed",
                 "source": "PCI Express Base Specification, Revision 6.0, Table 8-6 (RP, VRP)"},
        "displayport": {"value": [0.0, 3.5, 6.0, 9.5], "standing": "confirmed", "source": "FINDINGS table 2.3 and 2.4"},
    },
    "pcie_5g_deemphasis_tolerance_db": {
        "value": 0.5,
        "levels_db": {"3.5": [3.0, 4.0], "6.0": [5.5, 6.5]},
        "standing": "confirmed",
        "note": "History: replaced in the third round by Revision 6.0's windows (pass_lines.F3.deemphasis_window_db).",
        "source": "Two publishers' documents that quote the PCI Express Base 2.x transmitter table at 5.0 GT/s (an IDT "
                  "datasheet's Table 19 and a Tektronix test guide's Table 2); read by research RT, checked by its verifier VRT",
        "not_used": "A later revision, as one test guide (Keysight) implements it, allows more: -3.5 dB from 2.5 to 4.5 dB and "
                    "-6 dB from 4.5 to 7.5 dB. One reading; not used.",
    },
    "displayport_levels_mv":{"value": [400, 600, 800, 1200], "standing": "confirmed", "source": "FINDINGS table 2.3"},
    "sampler_offset_trim_mv": {"value": 45.0, "standing": "confirmed", "source": "FINDINGS 27: one design trims 45 mV"},
    "pad_capacitance_pf": {"range": [0.234, 0.766], "standing": "confirmed", "source": "FINDINGS 4.2: IHP input pad and IHP analog pad"},
    "protection_that_reached_6g25_pf": {"value": 0.13, "standing": "confirmed", "source": "FINDINGS 30: under 130 fF of protection diodes, no inductor"},
    "equaliser_peaking_db": {"range": [6.0, 12.0], "standing": "read once", "source": "FINDINGS 28"},
}

# The one SG13G2 chip behind D13's margin (FINDINGS 38): 13-stage ring, MHz.
RING_SILICON, RING_SLOW_EXTRACTED, RING_EXTRACTED, RING_SCHEMATIC = 130.8, 169.3, 188.8, 223.9

# The spread stimulus (PLAN section 2 item 8; one compliance log, read by PV2 and the lead).
SPREAD = {
    "depth_ppm": 5300.0,
    "rate_khz": [30.0, 33.0],
    "max_slope_ppm_per_us": 1250.0,
    "standing": "confirmed",
    "standing_note": "two readers of one compliance log, which is second-hand to a specification nobody has read",
    "source": "PLAN section 2 item 8",
    "note": "The log's run was at 10 Gb/s. Whether the slope limit is the same at 5 Gb/s is not known.",
}

# ---------------------------------------------------------------- allotments (the lead's)

# Bounded parts, peak to peak, in UI at the line rate, except where a turn is named.
ALLOT = {
    "rotator_nonlinearity_turn_pp": 0.0075,   # of one oscillator period: 4 UI at D=1, so 0.030 UI there
    "phase_spacing_ring_turn_pp": 0.0075,     # eight phases, three sigma under mismatch, of one oscillator period:
                                              # the ring's share (F1). It is an error in time, so like the
                                              # nonlinearity it is 0.030 UI at D=1, half that at D=2, a quarter at D=4
    "phase_spacing_rotator_ui_pp": 0.020,     # the rotator's and dividers' share (F4), in the bit time of each rate
    "tracking_ui_peak": 0.040,                # error while following the spread stimulus (M)
    "loop_dither_ui_pp": 0.020,               # the bang-bang loop's own movement when locked (M)
    "sampler_window_ui_pp": 0.040,            # the sampler's aperture and uncertainty window (F2)
    # Random parts, RMS, in UI.
    "clock_random_ui_rms": 0.008,             # ring, regulator and clock path (F1, F4)
    "sampler_random_ui_rms": 0.006,           # the sampler's noise seen as timing (F2)
    # Transmit side.
    "tx_duty_cycle_ui_pp": 0.020,             # a RANGE: any clock's high time lies within 0.020 UI (0.010 either way)
                                              # of half its period; part of every edge band (see DUTY_NOTE)
    "tx_bounded_ui_pp": 0.100,                # the plan's: the transmitter's whole bounded allotment for our own link,
                                              # the clock edge band plus the output stage's data-dependent closure (F3)
    "tx_stage_uncorrelated_ui_pp": 0.010,     # the output stage's jitter that is not data-dependent (supply noise,
                                              # crosstalk onto the edge): the lead's figure (fourth round, decision B7)
    "tx_random_ui_rms": 0.010,                # the transmit clock (round 2's loop; F1's ring inside it)
    "tx_eye_height_keep": 0.90,               # of the de-emphasised level, after the pad network (F3)
    # Sampler.
    "sampler_smallest_input_mv_pp": 50.0,     # the differential eye at the sampler's input at the sampling instant,
                                              # at the link's bit error ratio (a contract; see F2's note)
    "sampler_metastability_share_of_ber": 0.1,
    "sampler_input_noise_mv_rms_max": 20.0,   # the scale of the Gaussian tail below the smallest input: the lead's
                                              # assumption, set large on purpose; the link model owes a bound on it
}
ALLOT_NOTE = ("Every figure here is the lead's proposal. None is measured. Parcels M, F1, F2, F3 and F4 "
              "each report what they reach against their line, and a change here is a seam commit. "
              "tx_bounded_ui_pp is the plan's 0.100, the transmitter's whole bounded allotment for our own link: the edge "
              "band plus the output stage's data-dependent closure, which is worked out in pass_lines.F3. "
              "tx_stage_uncorrelated_ui_pp is the stage's jitter that is not data-dependent, the lead's figure (fourth "
              "round); the protocol limits give its line in pass_lines.F3. The transmitter's bounded parts add to "
              "0.110 UI (0.100 + 0.010), which the own-link report counts whole; the simulated eye is held to the 0.100.")

DUTY_NOTE = ("tx_duty_cycle_ui_pp is a range: any clock's high time lies within 0.020 UI of half its period (0.010 "
             "either way). So every rising and falling edge that bounds a bit lies in a band of the rate's phase "
             "spacing plus this range (edge_band_ui_pp), whichever way a stage forms its windows. A gate that applies "
             "clock errors applies them to the edges, inside that band, and never adds them to a result. Gate F3 "
             "applies the range as this note gives it: each of its four clocks' high time at either end of "
             "applied_duty_cycle_ui_pp, 0.010 UI either way, its falling edge moved (that gate's README, 'The clock "
             "errors'). No other gate applies a duty range.")

# The protocols' own transmit limits (the lead's decisions of 2026-12-10, third round, brief-SB3.md): PCI Express from
# the specification itself, by table and page, figures only. protocol -> rate ("%g" Gb/s, so "5", never "5.0") -> entry.
# The kinds of limit the script knows. Each is on jitter that is NOT data-dependent: the specification takes the
# data-dependent part from each edge before it forms the figures, and forms the pulse-width figures after the ISI's
# part is removed. In the budget's terms (u: the transmitter's bounded jitter of that kind, pp; r: its random jitter
# against the recovered clock, RMS; a: the random jitter between neighbouring edges, RMS; all in UI; Q = Q(1e-12)):
CDR_CORNER_MHZ = {"2.5": 1.5, "5": 5.0}       # the behavioural clock recovery, first order, common clock (8.3.5.5)
LIMIT_KINDS = {
    "uncorrelated_total_max_ps": "TTX-UTJ, at 1e-12: u + 2 Q r <= limit / UI",
    "uncorrelated_deterministic_max_ps": "TTX-UDJDD: u <= limit / UI",
    "pulse_width_total_max_ps": "TTX-UPW-TJ, at 1e-12: the shortest pulse 1 - u - Q a >= 1 - limit / (2 UI)",
    "pulse_width_deterministic_max_ps": "TTX-UPW-DJDD: 2 u <= limit / UI",
}
ENTRY_KEYS = {"limits", "random_informative_ps_rms", "where", "standing", "standing_note", "measured_at", "includes",
              "leaves_out", "history"}
OPTIONAL_ENTRY_KEYS = {"random_informative_ps_rms", "history"}
WORD_KEYS = ("where", "standing_note", "measured_at", "includes", "leaves_out")
PCIE = "PCI Express Base Specification, Revision 6.0"
PCIE_STANDING_NOTE = ("read from the owner's copy of the specification by two readers, each on an extraction of the PDF of "
                      "its own (research RP and its verifier VRP, 2026-12-10; where VRP corrects RP, VRP stands). Figures "
                      "only: the text stays in the scratch folder")
PINS_OR_PAD = ("Both, as the text has them (VRP's finding 8), not chosen between: Table 8-6 note 7 puts every 2.5 and 5.0 GT/s "
               "parameter at the package pins (8.3.5.1 refers measured jitter to the pin), while 8.3.5.2 and 8.3.5.7 say the "
               "uncorrelated figures are jitter as it would appear at the die pad")
DD_INFERENCE = ("The text is silent on whether the de-emphasis's shift of the crossings is data-dependent jitter; RP, VRP and "
                "the lead each infer that it is, from the method of separation (8.3.5.7: each edge's mean over repetitions "
                "of the compliance pattern is taken out as data-dependent jitter, and the shift repeats with the pattern). "
                "Every check that leans on it is marked so")
PROTOCOL_TX_LIMITS = {
    "PCI Express": {
        "5": {
            "limits": {"uncorrelated_total_max_ps": 50.0, "uncorrelated_deterministic_max_ps": 30.0,
                       "pulse_width_total_max_ps": 40.0, "pulse_width_deterministic_max_ps": 40.0},
            "random_informative_ps_rms": [1.4, 3.6],
            "where": PCIE + ", Table 8-6 (pages 1349-1350); 8.3.5.7 to 8.3.5.10 (pages 1343-1347)",
            "standing": "confirmed",
            "standing_note": PCIE_STANDING_NOTE,
            "measured_at": PINS_OR_PAD + "; against a behavioural clock recovery, first order, %.1f MHz (common clock); " % CDR_CORNER_MHZ["5"]
                           + "on the compliance pattern; the preset giving the lowest jitter",
            "includes": "jitter that is not data-dependent: random and deterministic, at 1e-12 for the totals; the "
                        "pulse-width figures on consecutive edges 1 UI apart, after the ISI's part is removed",
            "leaves_out": "the data-dependent jitter, taken from each edge (no limit of its own at this rate)",
            "history": "Replaces the second round's entries read in two publishers' copies of the Base 2.x tables (eye "
                       "0.75 UI, deterministic jitter 0.15 UI, smallest pulse 0.9 UI, low-frequency jitter 3.0 ps RMS from "
                       "10 kHz to 1.5 MHz). Revision 6.0's table has no low-frequency row at this rate; the 3.0 ps is history "
                       "and is not checked.",
        },
        "2.5": {
            "limits": {"uncorrelated_total_max_ps": 100.0, "uncorrelated_deterministic_max_ps": 100.0},
            "where": PCIE + ", Table 8-6 (pages 1347-1350) and the note before it (page 1347)",
            "standing": "confirmed",
            "standing_note": PCIE_STANDING_NOTE,
            "measured_at": PINS_OR_PAD + "; against a behavioural clock recovery, first order, %.1f MHz (common clock); " % CDR_CORNER_MHZ["2.5"]
                           + "on the compliance pattern",
            "includes": "jitter that is not data-dependent, at 1e-12; the two figures are set equal on purpose (the note "
                        "before Table 8-6). No pulse-width rows at this rate",
            "leaves_out": "the data-dependent jitter, taken from each edge (no limit of its own at this rate)",
            "history": "Replaces the second round's entry (eye 0.75 UI; median-to-maximum jitter 0.125 UI), read in two "
                       "publishers' copies of the Base 2.x tables.",
        },
    },
}
# USB at 5 Gb/s (the lead's decision 8): a real entry, read from the owner's copy of USB 3.2 (Revision 1.1) by RU and
# checked by VRU (where VRU corrects RU, VRU stands). Nothing here binds: the normative figures are at the connector and
# at the far end of a reference channel after a reference equaliser, which this budget cannot check alone; the figures
# at the pad are informative, and ours are reported against them.
USB = "USB 3.2 Specification, Revision 1.1"
USB_STANDING_NOTE = ("read from the owner's copy of the specification by two readers, each on an extraction of the PDF of "
                     "its own (research RU and its verifier VRU, 2026-12-10; where VRU corrects RU, VRU stands)")
PROTOCOL_TX_REPORTED = {
    "USB": {
        "5": {
            "normative": {
                "where": USB + ", Table 6-18 (TP2, the connector; printed page 82) and Table 6-20 (TP4, printed page 84)",
                "at_connector": {"swing_v_pp": [0.8, 1.2], "deemphasis_db": [3.0, 4.0], "ui_tolerance_ppm": 300.0},
                "at_far_end": {"eye_height_min_mv": 100.0, "deterministic_jitter_max_ui": 0.43,
                               "random_jitter_max_ui": 0.23, "total_jitter_max_ui": 0.66},
                "far_end_note": "At TP4: at the end of the reference channel and cable, after the reference equaliser, "
                                "over 1e6 UI with the jitter extrapolated to 1e-12.",
                "why_not_checked": "This budget holds no connector, cable, reference channel or reference equaliser, so "
                                   "it cannot check these alone; the output stage's gate with a channel model can.",
                "standing": "confirmed",
                "standing_note": USB_STANDING_NOTE,
            },
            "informative_at_pad": {
                "where": USB + ", Table 6-19 (TP1, the transmitter's pad; printed page 83) and Table 6-16's transmitter "
                               "row (informative, at the pads; printed page 74)",
                "eye_min_ui": 0.625, "deterministic_jitter_max_ui": 0.205,
                "min_pulse_deterministic_ui": 0.96, "min_pulse_total_ui": 0.90,
                "budget_tx_row": {"random_ps_rms": 2.42, "deterministic_ps": 41.0, "total_ps": 75.0},
                "standing": "confirmed",
                "standing_note": USB_STANDING_NOTE + ". Informative: a transmitter may miss some and be compliant, and "
                                                     "one that meets them all is not guaranteed compliant (VRU's finding 4)",
                "shift_note": "Whether the de-emphasis's shift of the crossings is inside these figures the specification "
                              "does not say (VRU): each is reported both ways.",
            },
        },
    },
}
PCIE_LEVELS_DB = {"5": [3.5, 6.0], "2.5": [3.5]}            # the levels the table has at each rate
PCIE_DEEMPHASIS_WINDOW_DB = {                               # the ratio's limits as the table has them
    "5": {"3.5": [2.5, 4.5], "6.0": [4.5, 7.5]},
    "2.5": {"3.5": [2.5, 4.5]},
}
PCIE_SWING_MV_PP = {"full": [800.0, 1000.0], "low": [400.0, 1000.0]}
SWING_OTHER_PLACES = (
    "Other places in the specification give other figures for what may be other quantities, listed and not chosen "
    "between (VRP's point 2): Figure 8-13's labels (1200 mV 'outside of eye', 800 mV inside, full swing; 700 and 400 mV "
    "reduced; figure not seen); the receiver test generator's launch of 800 to 1200 mVpp with an outside-eye voltage up "
    "to 1300 mVpp at TP2 (Table 8-10 and its note 1); the channel check's 804 and 402 mVpp (Table 8-14). USB's own swing, "
    "0.8 to 1.2 V at its connector, is in USB's entry.")
# Other PCI Express transmit figures the output stage's and the clock's gates will carry (the lead's decision 7).
PCIE_OTHER = {
    "ac_common_mode_max_mv_pp": {"value": {"2.5": 150.0, "5": 100.0}, "unit": "mVpp",
                                 "where": PCIE + ", Table 8-6, VTX-AC-CM-PP (page 1350); over 0.03 to 500 MHz, no de-embedding",
                                 "held": "line", "why": "the output stage's gate can simulate its common mode; the 5.0 GT/s "
                                                        "figure is VRP's (RP gave 150, VRP's finding 1)"},
    "ui_tolerance_ppm": {"value": 300.0, "unit": "ppm", "where": PCIE + ", Table 8-6 UI row (page 1348)",
                         "held": "reported, no line yet", "why": "the frequency comes from round 2's loop and the "
                                                                 "reference clock, not from a gate of this round"},
    "pll_bandwidth_mhz_and_peaking_db": {
        "value": {"2.5": {"bandwidth_mhz": [1.5, 22.0], "peaking_max_db": 3.0},
                  "5": [{"bandwidth_mhz": [8.0, 16.0], "peaking_max_db": 3.0},
                        {"bandwidth_mhz": [5.0, 16.0], "peaking_max_db": 1.0}]},
        "unit": "MHz, dB", "where": PCIE + ", Table 8-6 (page 1348) for the transmitter, Table 8-11 (page 1392) for the receiver",
        "held": "reported, no line yet", "why": "recorded for the PLL's parcel (round 2); no gate of this round holds a PLL"},
    "reference_clock_common_clock": {"value": {"2.5": "86 ps pp", "5": "3.1 ps RMS"}, "unit": "as given",
                                     "where": PCIE + ", Table 8-19 (page 1431), after the stated filter functions",
                                     "held": "reported, no line yet", "why": "a limit on the reference clock, not on a "
                                                                             "circuit of ours in this round"},
    "ac_coupling_nf": {"value": [176.0, 265.0], "unit": "nF", "where": PCIE + ", Table 8-7, CTX (page 1356)",
                       "held": "reported, no line yet", "why": "a capacitor on the board or in the package; the output "
                                                               "stage must drive it, which its gate may report"},
    "lane_to_lane_skew_max_ns": {"value": {"2.5": 2.5, "5": 2.0}, "unit": "ns", "where": PCIE + ", Table 8-6, LTX-SKEW (page 1350)",
                                 "held": "reported, no line yet", "why": "the first version is one lane"},
}
# The receive side (the lead's decision 9): PCI Express's stressed eye beside USB's, reported. Not applied to the
# receive budget: applying it would change the receive lines at 2.5 and 5 Gb/s (see receive_side_report).
PCIE_RX = {
    "stressed_eye": {"2.5": {"height_mv_pp": 175.0, "width_ui": 0.40},
                     "5": {"height_mv_pp": 100.0, "width_ui": 0.32, "random_ps_rms": 3.4}},
    "where": PCIE + ", Table 8-10 (page 1380); at the receiver's pins (TP2); no receiver equalisation assumed at these "
                    "rates (8.4.1.6, page 1368)",
    "channel_pass_at_receiver_pad": {"2.5": {"height_mv_pp": 130.0, "width_ui": 0.35},
                                     "5": {"height_mv_pp": 85.0, "width_ui": 0.30}},
    "channel_where": PCIE + ", Table 8-15 (page 1417), at 1e-12, at the receiver's die pad after the reference package. "
                            "Reported, no line.",
    "channel_minimum_reading": {"words": "Each channel figure is printed with a '<' before it under a '(min)' heading; "
                                         "reading it as a minimum is VRP's inference (its finding 7), not the text's "
                                         "statement", "standing": "assumed"},
    "common_mode_tone": {"mv_pp": 150.0, "mhz": 120.0,
                         "words": "Table 8-10 note 8, on the width and height rows at every rate: off while the eye is "
                                  "calibrated, on for the test; so beside the eye, not inside it (RP2, VRP2)"},
    "ssc_residual_5g_ps": {"value": 75.0, "tone_khz": 33.0,
                           "words": "Table 8-10 note 11, common clock testing at 5.0 GT/s; whether it is inside the "
                                    "calibrated width is not stated (RP2, VRP2: the 16.0 GT/s text puts its own "
                                    "residual in calibration too)"},
    "separate_clock": "Read and not held (the lead's decision A6 of the fourth round: common clock only in the first "
                      "version): the separate-reference-clock limits (TTX-UTJ-SRIS, 66.51 ps at 5.0 GT/s, Table 8-6) "
                      "and their clock recovery, second order with damping 0.707 and the same corners (8.3.5.5).",
    "standing": "confirmed",
    "standing_note": PCIE_STANDING_NOTE,
}
# The lead's decision A3 of the fourth round: how the 5.0 GT/s stressed eye is read into the receive budget.
RX_ST_INFERENCE = ("The text gives no error ratio for the 5.0 GT/s stressed eye's width, does not say its 3.4 ps RMS "
                   "random jitter is inside it, and does not say what clock it is seen against (RP2, VRP2, VRP2b). The "
                   "budget reads the width as a total at 1e-12 with the random jitter inside it, by its own method: "
                   "incoming bounded closure 0.68 - 2 Q x 3.4 ps, random parts in root-sum-square with ours. An "
                   "inference, the lead's (fourth round, A3)")
RX_ST_INFERENCE_2G5 = ("At 2.5 GT/s the text states that the 100 MHz tone is used to reach the stressed eye's width "
                       "(note 10), channel loss its height (note 9), and gives no random-jitter figure. It does not "
                       "state that the width is a total at an error ratio (RP2), the clock the eye is seen against "
                       "(VRP2b), or the amplitude of the single 33 kHz tone the receiver's test applies at 2.5 and 5.0 "
                       "GT/s (RP2; VRP2 agrees the tone is single). The budget infers: a total at 1e-12, seen against "
                       "the same behavioural clock recovery as the transmit figures (first order, %.1f MHz), with no "
                       "further tone inside or beside it. An inference, the lead's (fifth round, A)" % CDR_CORNER_MHZ["2.5"])
RX_MARK = "leans on the receive-side inference of its rate (RX_ST_INFERENCE or RX_ST_INFERENCE_2G5, standing assumed)"
INFERENCE_MARK = ("leans on the inference that the de-emphasis's shift is data-dependent "
                  "(protocol_tx_limits.data_dependent_inference, standing assumed)")
# Every F1 and F3 pass-line key that reads the sum of jitter that is not data-dependent (u) or what the limits leave
# for it, and so leans on DD_INFERENCE. Its rests_on words carry INFERENCE_MARK (tests: the set of keys carrying the
# mark is exactly this list; a perturbation of the not-data-dependent sum and the limits finds no moving key off it).
# Two keys outside the pass lines read the sum too, and carry the inference in their own words: protocol_tx_limits.
# checks (each check's rests_on_inference, DD_INFERENCE) and protocol_tx_limits.usb_against_ours (reported both ways,
# shift_left_out and shift_counted).
INFERENCE_KEYS = {
    "F3": ["tx_stage_uncorrelated_ui_pp_line", "tx_stage_uncorrelated_binds", "tx_stage_uncorrelated_leaves_ui",
           "tx_stage_uncorrelated_sensitivity_ui_pp", "eye_with_shift_counted_report", "eye_with_shift_counted_head",
           "band_static_part_report",
           "pulse_width_reading_2g5_report"],
    "F1": ["ring_adjacent_edge_random_ps_rms_line", "ring_adjacent_edge_report"],
}
LOOP_BANDWIDTH_MHZ_GATE_M = 2.0               # the lead's word: gate M's figures are nearer 2 MHz (not read by SB)
SENSITIVITY_ADJACENT_PS = (0.3, 1.0)   # the report of the stage's share at other adjacent-edge figures
PULSE_TOLERANCE_UI = 1e-9      # a limit met with nothing to spare: equal within this is met (the float's tolerance)

LEAD_1210 = ("the lead's decision %d of 2026-12-10, made after the study's (BQ) figures and its verifier's (VBQ) "
             "were seen (post-hoc; the owner's to overrule)")
LEAD_THIRD = ("the lead's decision %s of 2026-12-10, third round (brief-SB3.md; the owner's to overrule), made after the "
              "owner's own copies of the PCI Express Base Specification (Revision 6.0) and USB 3.2 were read and checked "
              "(RP, VRP, RU, VRU) and after the verifier VSB checked the second round")
LEAD_FIFTH = ("the lead's decision %s of 2026-12-10, fifth round (brief-SB5.md; the owner's to overrule), made after "
              "the verifier VSB4 checked the fourth round")
LEAD_FOURTH = ("the lead's decision %s of 2026-12-10, fourth round (brief-SB4.md; the owner's to overrule), made after "
               "the verifier VSB3 checked the third round and the readers RP2, VRP2 and VRP2b read the stressed eye")


# ---------------------------------------------------------------- assumptions

ASSUMED = {
    "tx_stage_supply_tone": {
        "value": {"supply_share_pp": 0.02, "mhz": [1.0, 10.0, 100.0], "and_half_the_bit_rate": True},
        "standing": "assumed",
        "why": "the lead's stimulus (fourth round, B4): a tone on the output stage's supply of 2 percent of that supply "
               "peak to peak, at each of 1, 10 and 100 MHz and at half the bit rate, the worst taken; no neighbouring "
               "lane in the first version (one lane), so the line then holds nothing about crosstalk",
    },
    "incoming_where_unread_ui": {
        "value": 0.52,
        "why": "No receiver jitter figure was read for DisplayPort or 1000BASE-X. The largest figure read for any "
               "protocol (SATA at 6 Gb/s) stands in until a standard is read. PCI Express's stressed eye is applied "
               "at 2.5 and 5 Gb/s, per protocol (the lead's decision A1 of the fourth round).",
    },
    "protection_capacitance_pf": {
        "value": 0.25,
        "why": "PLAN D16. IHP's bond-pad model is empty (FINDINGS 35). About twice the 0.13 pF of the one "
               "design read that reached 6.25 Gb/s without an inductor.",
    },
    "tx_adjacent_edge_random_ps_rms": {
        "value": 0.5,
        "standing": "assumed",
        "what": "The RMS of the random part of one lone pulse's width: the edge that opens a bit against the edge that "
                "closes it. The same in ps at both rates (0.0025 UI at 5 Gb/s, 0.00125 at 2.5).",
        "why": "the lead's estimate, nothing measured: a ring near 1.25 GHz with a phase noise near -95 dBc/Hz at 1 MHz "
               "gathers about 0.2 ps over 200 ps, and two clock paths of a few gates add a few tenths each; the absolute "
               "allotment (tx_random_ui_rms) is mostly slow and common to neighbouring edges. Parcel F1 is to measure it.",
    },
    "bond_inductance_nh": {"value": 1.0, "why": "PLAN D16."},
    "termination_ohm": {"value": 50.0, "why": "Each side; 100 ohm differential."},
    "channel_loss_db_at_half_rate": {
        "range": [0.0, 6.0],
        "why": "Round 1 builds no equaliser. 6 dB is the low end of the equaliser range read once "
               "(FINDINGS 28). Round 3 sets the figure the lane is built for (PLAN section 4).",
    },
    "interpolator_load_in_ring_stage_inputs": {
        "range": [0.5, 1.0],
        "why": "One interpolator's input on one ring phase, in units of one ring stage's own input "
               "capacitance. F1 must pass with four interpolators at the top of the range and reports "
               "the bottom. F4's real cell replaces this at the seam test (PLAN section 6, Order 4).",
    },
    "ideal_phase_source": {
        "phases": 2 * N_INTERLEAVE,
        "spacing_deg": 360.0 / (2 * N_INTERLEAVE),
        "frequencies_ghz": [0.625, 1.25, 1.62],
        "edge_time_of_period": 0.10,
        "why": "F4's input until the seam test puts F1's ring in its place (PLAN section 6, Order 4): exact spacing, "
               "edges of a tenth of the period.",
    },
}


def r(x, n=4):
    return round(x, n)


# ---------------------------------------------------------------- the transmitter (F3)

TX_RATES_GBPS = [2.5, 5.0]          # PLAN F3 row: the first version's rates
TX_DEEMPHASIS_DB = [3.5, 6.0]       # PLAN F3 row: the simulated lines' cases at both rates


def with_protocols(rates):
    """Line rate in Gb/s -> the protocols spec/rates.json serves at it."""
    return {x["line_rate_gbps"]: list(x["protocols"]) for x in rates}


def _rate_of(where, key, proto, protos_at):
    try:
        gbps = float(key)
    except (TypeError, ValueError):
        raise SystemExit("%s: the rate is not a number" % where)
    if key != "%g" % gbps:
        raise SystemExit("%s: the rate is spelt %r; the tables key a rate as %r" % (where, key, "%g" % gbps))
    if gbps not in TX_RATES_GBPS:
        raise SystemExit("%s: not a rate the output stage is held at (%s)" % (where, TX_RATES_GBPS))
    if proto not in protos_at.get(gbps, []):
        raise SystemExit("%s: spec/rates.json does not serve %s at that rate" % (where, proto))
    return gbps


def _positive(where, name, v):
    if not isinstance(v, (int, float)) or isinstance(v, bool) or not v > 0 or v != v or v == float("inf"):
        raise SystemExit("%s: %s must be a positive number, not %r" % (where, name, v))


def check_protocol_table(protos_at):
    for proto, by_rate in PROTOCOL_TX_LIMITS.items():
        if not isinstance(by_rate, dict):
            raise SystemExit("protocol_tx_limits: %s's entry must be a table keyed by rate" % proto)
        for key, e in by_rate.items():
            where = "protocol_tx_limits: %s at %s Gb/s" % (proto, key)
            g = _rate_of(where, key, proto, protos_at)
            if not isinstance(e, dict) or not ENTRY_KEYS - OPTIONAL_ENTRY_KEYS <= set(e) <= ENTRY_KEYS:
                raise SystemExit("%s: an entry is limits, where, standing, standing_note, measured_at, includes and "
                                 "leaves_out (and random_informative_ps_rms and history), nothing else" % where)
            for word in WORD_KEYS + tuple(sorted({"history"} & set(e))):
                if not isinstance(e[word], str) or not e[word].strip():
                    raise SystemExit("%s: '%s' must be given in words" % (where, word))
            if not isinstance(e["limits"], dict) or not e["limits"]:
                raise SystemExit("%s: an entry holds at least one limit" % where)
            for kind, v in e["limits"].items():
                if kind not in LIMIT_KINDS:
                    raise SystemExit("%s: '%s' is not a kind of limit the script knows (%s)" % (where, kind, sorted(LIMIT_KINDS)))
                _positive(where, kind, v)
                if not v < 1000.0 / g:
                    raise SystemExit("%s: %s of %g ps is not under one UI (%g ps)" % (where, kind, v, 1000.0 / g))
            if "random_informative_ps_rms" in e:
                lo_hi = e["random_informative_ps_rms"]
                if not isinstance(lo_hi, list) or len(lo_hi) != 2:
                    raise SystemExit("%s: random_informative_ps_rms is a range [low, high]" % where)
                for v in lo_hi:
                    _positive(where, "random_informative_ps_rms", v)
                if not lo_hi[0] < lo_hi[1]:
                    raise SystemExit("%s: random_informative_ps_rms must rise (%r)" % (where, lo_hi))
    for proto, by_rate in PROTOCOL_TX_REPORTED.items():
        for key in (by_rate if isinstance(by_rate, dict) else ["?"]):
            where = "protocol_tx_limits (reported, nothing bound): %s at %s Gb/s" % (proto, key)
            _rate_of(where, key, proto, protos_at)
            if key in PROTOCOL_TX_LIMITS.get(proto, {}):
                raise SystemExit("%s: it is also entered as binding" % where)
    for g in TX_RATES_GBPS:
        key = "%g" % g
        if "PCI Express" not in protos_at.get(g, []):
            continue
        levels = PCIE_DEEMPHASIS_WINDOW_DB.get(key, {})
        want = sorted("%.1f" % x for x in PCIE_LEVELS_DB.get(key, []))
        if not want or sorted(levels) != want:
            raise SystemExit("de-emphasis at %s Gb/s: the windows are given for the levels %s; the table has %s"
                             % (key, sorted(levels), want))
        for level, (lo, hi) in sorted(levels.items()):
            if not lo < float(level) < hi:
                raise SystemExit("de-emphasis at %s Gb/s: the %s dB level is not inside its window %g to %g dB"
                                 % (key, level, lo, hi))


def shift_checks(g, u_eff, q, adjacent_ps=None):
    """Each PCI Express limit at rate g with u_eff in place of u: kind -> (ours, line, is a ceiling)."""
    e = PROTOCOL_TX_LIMITS["PCI Express"].get("%g" % g)
    out = {}
    if e is None:
        return out
    ui = 1000.0 / g
    lim = e["limits"]
    rr = ALLOT["tx_random_ui_rms"]
    if "uncorrelated_total_max_ps" in lim:
        out["uncorrelated_total_max_ps"] = (u_eff + 2.0 * q * rr, lim["uncorrelated_total_max_ps"] / ui, True)
    if "uncorrelated_deterministic_max_ps" in lim:
        out["uncorrelated_deterministic_max_ps"] = (u_eff, lim["uncorrelated_deterministic_max_ps"] / ui, True)
    if "pulse_width_total_max_ps" in lim:
        out["pulse_width_total_max_ps"] = (1.0 - u_eff - q * adjacent_ui(g, adjacent_ps),
                                           1.0 - lim["pulse_width_total_max_ps"] / (2.0 * ui), False)
    if "pulse_width_deterministic_max_ps" in lim:
        out["pulse_width_deterministic_max_ps"] = (2.0 * u_eff, lim["pulse_width_deterministic_max_ps"] / ui, True)
    return out


def tone_words():
    """The stage's supply tone in words, built from assumed.tx_stage_supply_tone."""
    v = ASSUMED["tx_stage_supply_tone"]["value"]
    f = ["%g" % x for x in v["mhz"]]
    return "%g percent of the supply peak to peak at %s and %s MHz%s" % (
        100.0 * v["supply_share_pp"], ", ".join(f[:-1]), f[-1], " and at half the bit rate" if v["and_half_the_bit_rate"] else "")


def adjacent_ui(g, adjacent_ps=None):
    """The random jitter between neighbouring edges, RMS, in UI at rate g."""
    if adjacent_ps is None:
        adjacent_ps = ASSUMED["tx_adjacent_edge_random_ps_rms"]["value"]
    return adjacent_ps * g / 1000.0


def leaves_for_uncorrelated(g, q, adjacent_ps=None):
    """What each limit of rate g leaves for u (the bounded jitter that is not data-dependent), in UI."""
    ui = 1000.0 / g
    rr = ALLOT["tx_random_ui_rms"]
    a = adjacent_ui(g, adjacent_ps)
    out = {}
    for proto in sorted(PROTOCOL_TX_LIMITS):
        e = PROTOCOL_TX_LIMITS[proto].get("%g" % g)
        if e is None:
            continue
        lim = e["limits"]
        if "uncorrelated_total_max_ps" in lim:
            out["%s's uncorrelated total" % proto] = lim["uncorrelated_total_max_ps"] / ui - 2.0 * q * rr
        if "uncorrelated_deterministic_max_ps" in lim:
            out["%s's uncorrelated deterministic" % proto] = lim["uncorrelated_deterministic_max_ps"] / ui
        if "pulse_width_total_max_ps" in lim:
            out["%s's pulse-width total" % proto] = lim["pulse_width_total_max_ps"] / (2.0 * ui) - q * a
        if "pulse_width_deterministic_max_ps" in lim:
            out["%s's pulse-width deterministic" % proto] = lim["pulse_width_deterministic_max_ps"] / (2.0 * ui)
    return out


def protocol_checks(q, u, band, ui_ps):
    """Each limit at each rate held to the budget by name, with its room; refuses one that is not met."""
    out = {}
    rr = ALLOT["tx_random_ui_rms"]
    for proto in sorted(PROTOCOL_TX_LIMITS):
        for key, e in sorted(PROTOCOL_TX_LIMITS[proto].items()):
            g = float(key)
            ui = ui_ps[g]
            lim = e["limits"]
            res = {}
            name = "protocol_tx_limits: %s at %s Gb/s" % (proto, key)

            def held(kind, ours, line, ceiling, words):
                bad = ours > line + PULSE_TOLERANCE_UI if ceiling else ours < line - PULSE_TOLERANCE_UI
                if bad:
                    raise SystemExit("%s: %s: %s = %.6f UI is %s the limit's %.6f UI" % (
                        name, kind, words, ours, "over" if ceiling else "under", line))
                room = (line - ours) if ceiling else (ours - line)
                res[kind] = {"limit_ps": lim[kind], "line_ui": r(line), "ours_ui": r(ours), "room_ui": r(room),
                             "room_ps": r(room * ui, 2), "met": True, "how": words,
                             "nothing_to_spare": abs(room) <= PULSE_TOLERANCE_UI,
                             "rests_on_inference": DD_INFERENCE + ": the stage's data-dependent closure and the "
                                                                  "de-emphasis's shift are left out of ours."}
            if "uncorrelated_total_max_ps" in lim:
                held("uncorrelated_total_max_ps", u[g] + 2.0 * q * rr, lim["uncorrelated_total_max_ps"] / ui, True,
                     "u + 2 Q r")
            if "uncorrelated_deterministic_max_ps" in lim:
                held("uncorrelated_deterministic_max_ps", u[g], lim["uncorrelated_deterministic_max_ps"] / ui, True, "u")
            if "pulse_width_total_max_ps" in lim:
                held("pulse_width_total_max_ps", 1.0 - u[g] - q * adjacent_ui(g),
                     1.0 - lim["pulse_width_total_max_ps"] / (2.0 * ui), False, "the shortest pulse 1 - u - Q a")
            if "pulse_width_deterministic_max_ps" in lim:
                held("pulse_width_deterministic_max_ps", 2.0 * u[g], lim["pulse_width_deterministic_max_ps"] / ui, True,
                     "2 u")
            if "random_informative_ps_rms" in e:
                lo, hi = e["random_informative_ps_rms"]
                ps = rr * ui
                res["random_informative_ps_rms"] = {
                    "range_ps_rms": [lo, hi], "ours_ps_rms": r(ps, 2), "report": True, "inside": lo <= ps <= hi,
                    "note": "Informative only (TTX-RJ): tx_random_ui_rms is %.2f ps RMS over the full band at %s Gb/s, %s "
                            "the range. The second round's 3.0 ps low-frequency figure is not in Revision 6.0's table; "
                            "it is history and is not checked." % (ps, key, "inside" if lo <= ps <= hi else "outside")}
            out.setdefault(proto, {})[key] = res
    return out


def transmit(q, out_rates, caps, protos_at):
    """F3's block, what its figures rest on, the protocol checks, the own-link report and the reports beside."""
    check_protocol_table(protos_at)
    duty = ALLOT["tx_duty_cycle_ui_pp"]
    plan = ALLOT["tx_bounded_ui_pp"]
    stage_u = ALLOT["tx_stage_uncorrelated_ui_pp"]
    rr = ALLOT["tx_random_ui_rms"]
    tx_random_at_ber = 2.0 * q * rr
    l_nh, r_ohm = ASSUMED["bond_inductance_nh"]["value"], ASSUMED["termination_ohm"]["value"]
    by_rate = {e["line_rate_gbps"]: e for e in out_rates.values()}
    ui_ps = {g: 1000.0 / g for g in TX_RATES_GBPS}
    spacing = {g: by_rate[g]["receiver"]["phase_spacing_ui_pp"] for g in TX_RATES_GBPS}
    band = {g: spacing[g] + duty for g in TX_RATES_GBPS}

    stage_dd, leaves, binds, stage_u_line, u = {}, {}, {}, {}, {}
    for g in TX_RATES_GBPS:
        stage_dd[g] = plan - band[g]
        if not stage_dd[g] > 0:
            raise SystemExit("the clock edge band at %g Gb/s (%.4f UI) takes the whole of the plan's tx_bounded_ui_pp "
                             "(%.4f UI): no data-dependent share is left for the output stage" % (g, band[g], plan))
        leaves[g] = leaves_for_uncorrelated(g, q)
        if leaves[g]:
            binds[g] = min(sorted(leaves[g]), key=lambda k: leaves[g][k])
            stage_u_line[g] = leaves[g][binds[g]] - band[g]
            if not stage_u_line[g] > 0:
                raise SystemExit("at %g Gb/s %s leaves %.4f UI for the jitter that is not data-dependent, and the clock "
                                 "edge band (%.4f UI) takes it all: no such share is left for the output stage"
                                 % (g, binds[g], leaves[g][binds[g]], band[g]))
        u[g] = band[g] + stage_u
    checks = protocol_checks(q, u, band, ui_ps)

    # the ring's line: the random jitter between neighbouring edges, where a pulse-width total limit was read
    ring, sensitivity = {}, {}
    for g in TX_RATES_GBPS:
        ui = ui_ps[g]
        for proto in sorted(PROTOCOL_TX_LIMITS):
            e = PROTOCOL_TX_LIMITS[proto].get("%g" % g)
            if e is None or "pulse_width_total_max_ps" not in e["limits"]:
                continue
            half = e["limits"]["pulse_width_total_max_ps"] / (2.0 * ui)
            line_ps = (half - band[g] - stage_u) / q * ui
            none_left_ps = (half - band[g]) / q * ui
            if not line_ps > 0:
                raise SystemExit("at %g Gb/s the clock edge band and the stage's allotment take the whole of %s's "
                                 "pulse-width limit: no random jitter between neighbouring edges is allowed" % (g, proto))
            ring["%g" % g] = {"line_ps_rms": r(line_ps, 3), "line_ui_rms": r(line_ps / ui, 5),
                              "assumed_ps_rms": ASSUMED["tx_adjacent_edge_random_ps_rms"]["value"],
                              "nothing_left_for_the_stage_ps_rms": r(none_left_ps, 3), "set_by": "%s's pulse-width total" % proto}
            sensitivity["%g" % g] = {"%g ps" % ps: r(leaves_for_uncorrelated(g, q, ps)[binds[g]] - band[g])
                                     for ps in SENSITIVITY_ADJACENT_PS}

    # the pad's cases: the simulated lines at the plan's levels; the reports with the shift counted at the table's
    # levels and at the top of each level's window (the pad's loss grows with the ratio, so the top is the worst a
    # compliant transmitter may show)
    def loss_of(g, db, c):
        return pad.pad_loss_ui(g, db, c, l_nh, r_ohm)

    cases, sim_lines, worst = {}, {}, {}
    for g in TX_RATES_GBPS:
        for db in TX_DEEMPHASIS_DB:
            for c in caps:
                loss = loss_of(g, db, c)
                sim = 1.0 - loss - plan
                if not sim > 0:
                    raise SystemExit("the simulated transmit line at %g Gb/s, %.1f dB, %.3f pF is not above 0 (%.4f UI)" % (g, db, c, sim))
                cases.setdefault("%g" % g, {}).setdefault("%.1f dB" % db, {})["%.3f pF" % c] = {
                    "pad_loss_ui": r(loss), "edge_band_ui": r(band[g]), "stage_data_dependent_ui": r(stage_dd[g]),
                    "eye_width_min_ui_simulated": r(sim)}
                sim_lines.setdefault("%g" % g, {}).setdefault("%.1f dB" % db, {})["%.3f pF" % c] = r(sim)
                if g not in worst or loss > worst[g][0]:
                    worst[g] = (loss, db, c)
    with_shift = {}
    for g in TX_RATES_GBPS:
        key = "%g" % g
        if "PCI Express" not in protos_at.get(g, []):
            continue
        rows = {}
        for level, (lo, hi) in sorted(PCIE_DEEMPHASIS_WINDOW_DB[key].items()):
            for db in (float(level), hi):
                for c in caps:
                    loss = loss_of(g, db, c)
                    row = {"pad_loss_ui": r(loss), "eye_at_ber_with_shift_ui": r(1.0 - u[g] - loss - tx_random_at_ber)}
                    for kind, (ours, line, ceiling) in sorted(shift_checks(g, u[g] + loss, q).items()):
                        row[kind] = {"ours_ui": r(ours), "line_ui": r(line),
                                     "met": (ours <= line + PULSE_TOLERANCE_UI) if ceiling else (ours >= line - PULSE_TOLERANCE_UI)}
                    rows["%.1f dB, %.3f pF" % (db, c)] = row
        kinds = sorted(k for k in rows[sorted(rows)[0]] if k.endswith("_ps"))
        fails = {k: sum(1 for v in rows.values() if not v[k]["met"]) for k in kinds}
        with_shift[key] = {
            "cases": rows, "fails_in_cases": fails, "case_count": len(rows),
            "note": "A report with no line: each limit with the de-emphasis's shift through the pad counted as if it were "
                    "not data-dependent (u + pad loss in place of u), for PCI Express's levels at this rate and the top of "
                    "each level's window. Fails, of %d cases: %s." % (
                        len(rows), ", ".join("%s %d" % kv for kv in sorted(fails.items())))}
    failing = ["%s at %s Gb/s in %d of %d cases" % (k, key, n, with_shift[key]["case_count"])
               for key in sorted(with_shift) for k, n in sorted(with_shift[key]["fails_in_cases"].items()) if n]
    shift_head = ("IF THE INFERENCE IS WRONG (if the de-emphasis's shift is not data-dependent jitter), the transmitter "
                  "fails %s." % ("; ".join(failing) if failing else "nothing"))

    band_static = {}
    for g in TX_RATES_GBPS:
        band_static["%g" % g] = {k: {"ours_ui": r(o), "line_ui": r(l)} for k, (o, l, c) in sorted(shift_checks(g, stage_u, q).items())}
    band_static["note"] = ("A report relied on by nothing (the lead's B3). The clock edge band is counted wholly as not "
                           "data-dependent. A static phase-spacing or duty error repeats with the 40-UI compliance pattern "
                           "(40 is a multiple of the four phases), so the specification's method would take it out with the "
                           "data-dependent part: the count is conservative. Here each check with the band's static part "
                           "left out (u = the stage's allotment alone). What of the band is not static, and would stay: "
                           "its movement during a capture with supply noise and temperature; the budget gives it no figure "
                           "of its own, and holds it inside the band.")
    pw25 = None
    e25 = PROTOCOL_TX_LIMITS["PCI Express"].get("2.5")
    if e25 is not None and 2.5 in u:
        half = e25["limits"]["uncorrelated_total_max_ps"] / (2.0 * ui_ps[2.5])
        ours = 1.0 - u[2.5] - q * adjacent_ui(2.5)
        pw25 = {"ours_shortest_pulse_ui": r(ours), "line_ui": r(1.0 - half), "met": ours >= 1.0 - half,
                "note": "A report with no line (the lead's B4): the note before Table 8-6 treats 2.5 GT/s jitter as pulse-"
                        "width jitter. Taking the 100 ps total that way, the shortest pulse 1 - u - Q a = %.4f UI against "
                        "1 - 100 / 800 = %.4f UI." % (ours, 1.0 - half)}

    deemph = {}
    for g in TX_RATES_GBPS:
        key = "%g" % g
        if "PCI Express" in protos_at.get(g, []):
            deemph[key] = PCIE_DEEMPHASIS_WINDOW_DB[key]

    rx_random = math.hypot(ALLOT["clock_random_ui_rms"], ALLOT["sampler_random_ui_rms"])
    own_link = {"about": "A report with no line (the lead's decision 5 of 2026-12-10): our own transmitter, at the case of "
                         "the largest pad loss, straight into our own receiver with no channel, closed as the receive "
                         "budget closes (bounded parts added, random parts in root-sum-square at the error ratio). The "
                         "de-emphasis's shift through the pad is counted here: our receiver sees it. The transmitter's "
                         "bounded part is the plan's 0.100 (its whole bounded allotment for our own link, the lead's "
                         "decision 3 of the third round) plus the stage's 0.010 of jitter that is not data-dependent (0.110 UI "
                         "in all, the lead's B7 of the fourth round) plus the pad's loss. Moved in the third round: 0.5668 "
                         "to 0.5793 used at 5 Gb/s, as the plan's 0.100 replaced 0.0875; moved again in the fourth by the 0.010.",
                "standing": "computed"}
    for g in TX_RATES_GBPS:
        loss, db, c = worst[g]
        rid = [k for k, v in out_rates.items() if v["line_rate_gbps"] == g][0]
        rx_bounded = RX_BOUNDED_UNROUNDED[rid]
        random_total = 2.0 * q * math.hypot(rx_random, rr)
        used = loss + plan + stage_u + rx_bounded + random_total
        own_link["%g" % g] = {
            "case": "%.1f dB, %.3f pF" % (db, c),
            "transmit_bounded_ui": r(loss + plan + stage_u),
            "receiver_bounded_ui": r(rx_bounded),
            "random_total_ui_at_ber": r(random_total),
            "used_ui": r(used),
            "left_ui": r(1.0 - used),
        }

    # the swing (the lead's decision 5)
    for kind, (lo, hi) in sorted(PCIE_SWING_MV_PP.items()):
        if not 0 < lo < hi:
            raise SystemExit("the %s swing's limits must rise from above 0 (%r)" % (kind, [lo, hi]))
    if abs(READ["transmit_swing_v"]["range"][0] * 1000.0 - PCIE_SWING_MV_PP["full"][0]) > 1e-9 or \
            abs(READ["transmit_swing_v"]["range"][1] * 1000.0 - PCIE_SWING_MV_PP["full"][1]) > 1e-9:
        raise SystemExit("read.transmit_swing_v (%r V) is not PCI Express's full swing (%r mVpp)"
                         % (READ["transmit_swing_v"]["range"], PCIE_SWING_MV_PP["full"]))
    swing_min = READ["transmit_swing_v"]["range"][0]

    usb = usb_report(q, band, stage_dd, stage_u, {db: max(loss_of(5.0, db, c) for c in caps) for db in USB_LEVELS_DB})

    third = LEAD_THIRD
    block = {
        "about": "F3's lines. Width: two lines for the output stage (what is data-dependent and what is not), the clock's "
                 "edge band, the ring's line for the random jitter between neighbouring edges, and the simulated line "
                 "per rate, de-emphasis and end of the capacitance range. Height, swing, de-emphasis and common mode "
                 "from PCI Express's table.",
        "pad_loss_and_band_by_case": cases,
        "capacitance_pf": [r(c, 3) for c in caps],
        "edge_band_ui_pp": {"%g" % g: r(band[g]) for g in TX_RATES_GBPS},
        "edge_band_note": DUTY_NOTE,
        "applied_phase_spacing_ui_pp": {"%g" % g: r(spacing[g]) for g in TX_RATES_GBPS},
        "applied_duty_cycle_ui_pp": duty,
        "tx_bounded_ui_pp": plan,
        "tx_bounded_note": "The plan's 0.100 UI is the line the simulated eye is held to at both rates: the clock's edge "
                           "band plus the output stage's data-dependent closure. With the stage's 0.010 UI of jitter that is "
                           "not data-dependent the transmitter's bounded parts add to 0.110 UI (the lead's B7, fourth round), "
                           "which the own-link report counts.",
        "tx_stage_data_dependent_ui_pp": {"%g" % g: r(stage_dd[g]) for g in TX_RATES_GBPS},
        "tx_stage_data_dependent_note": "The output stage's own closure of a lone pulse (ISI, by the specification's own "
                                        "words), which the protocol does not bind: the plan's 0.100 less the rate's edge "
                                        "band. Held through eye_width_min_ui_simulated: the stage simulated with the pad "
                                        "network, the clock errors applied to its edges inside the edge band (never added "
                                        "to a result), on the compliance pattern at the case's de-emphasis; the smallest "
                                        "eye width at the zero crossing over the pattern must be at least the case's line. "
                                        "The clock errors at their worst (the lead's decision C of the fifth round): each of the "
                                        "four phases at either end of its spacing range and each of the four clocks' duty at "
                                        "either end of its own range (DUTY_NOTE gives each clock its own), all 256 "
                                        "combinations, or the 128 with one phase held as the reference (a shift common to "
                                        "all edges moves no width). Or a subset, if the gate's writer shows from its own "
                                        "circuit which clock edge sets each bit's two boundaries and that the subset holds "
                                        "the worst case for every one of the four bit slots; the gate prints which "
                                        "combinations it applied and where the showing is. A subset with no such showing "
                                        "does not pass.",
        "tx_stage_uncorrelated_ui_pp_line": {"%g" % g: r(stage_u_line[g]) for g in sorted(stage_u_line)},
        "tx_stage_uncorrelated_binds": {"%g" % g: binds[g] for g in sorted(binds)},
        "tx_stage_uncorrelated_leaves_ui": {"%g" % g: {k: r(v) for k, v in sorted(leaves[g].items())} for g in sorted(leaves)},
        "tx_stage_uncorrelated_ui_pp_allotted": stage_u,
        "tx_stage_uncorrelated_note": "The output stage's jitter that is not data-dependent: the line is what the "
                                      "protocol limits of the rate leave after the clock's edge band and the random parts; "
                                      "the allotment (allotments.tx_stage_uncorrelated_ui_pp, 0.010 UI, the lead's figure) is "
                                      "what the checks hold. Held as a bounded part plus 2 Q times a random RMS (the lead's "
                                      "decision B of the fifth round; every figure assumed, the lead's). Bounded part: the "
                                      "stage with ideal clock edges on the compliance pattern, simulated once with the "
                                      "supply clean and, for each tone of assumed.tx_stage_supply_tone (" + tone_words() + "), with the tone on, "
                                      "at each of at least 8 phases of the tone spread evenly over a cycle (phase taken "
                                      "against the pattern's start). A crossing's displacement is its time with the tone less "
                                      "its time with the supply clean; the tone's figure is the largest displacement less "
                                      "the smallest, over every crossing of one whole pattern after settling and over every "
                                      "phase; the worst tone is the bounded part. No mean is taken out, so there is no blind "
                                      "spot: a tone locked to the pattern (half the bit rate is a harmonic of the 40-UI "
                                      "pattern's rate at both rates) moves the crossings differently at different phases, and "
                                      "a slow tone shifts them by different amounts at different phases, so both show across "
                                      "the phases even on a run of one pattern. Counting a tone locked to the pattern is "
                                      "conservative against the specification's method, which would call it data-dependent. "
                                      "Random part: 2 Q times the stage's own noise seen as timing, the output's noise "
                                      "integrated from 10 kHz to 20 GHz divided by the slowest slew at a zero crossing in the "
                                      "clean run, or transient noise over at least 1e4 crossings with its bandwidth stated; the "
                                      "gate prints which and the band (both bands assumed, the lead's, for gate F3's writer to "
                                      "argue otherwise with evidence). The sum must be at most the allotment, and is reported "
                                      "against the line. One lane in the first version, so no neighbouring lane: the line "
                                      "holds nothing about crosstalk. A run that applies no tone, fewer than 8 phases, or no "
                                      "noise says so and does not pass: with no stimulus it would show 0 and pass wrongly.",
        "tx_stage_uncorrelated_sensitivity_ui_pp": sensitivity,
        "tx_stage_uncorrelated_sensitivity_note": "A report with no line: the line at other figures of "
                                                  "tx_adjacent_edge_random_ps_rms. It hangs on a figure nobody has measured.",
        "ring_adjacent_edge_random_ps_rms_line": {k: v["line_ps_rms"] for k, v in ring.items()},
        "ring_adjacent_edge_note": "For the ring's gate (F1), at 5 Gb/s: the largest RMS random jitter between "
                                   "neighbouring edges the pulse-width total limit allows with the edge band fully used and "
                                   "the stage's uncorrelated part at its allotment. Measured as the RMS of the difference "
                                   "between neighbouring edges' displacements (edges one bit apart, at the output of the "
                                   "4-to-1 stage's clocks), from a transient noise run or a noise analysis over 10 kHz to "
                                   "2.5 GHz, over at least 1e5 cycles (both assumed, the lead's, for gate F1's writer to argue). Reported beside it: the value at which nothing "
                                   "is left for the stage (%s), and the 0.5 ps assumed until F1 measures it." % (
                                       ", ".join("%s ps RMS at %s Gb/s" % (v["nothing_left_for_the_stage_ps_rms"], k)
                                                 for k, v in sorted(ring.items()))),
        "ring_adjacent_edge_report": ring,
        "eye_width_min_ui_simulated": sim_lines,
        "eye_width_note": "A simulation shows only the bounded part, and it includes the de-emphasis's shift of the "
                          "crossings through the pad. So for each case the line is 1 UI less the ideal source's loss to "
                          "the pad network (spec/pad.py, solved exactly) less the plan's 0.100 (edge band plus the "
                          "stage's data-dependent closure).",
        "clock_error_combinations": {"all": 2 ** 8, "with_one_phase_as_reference": 2 ** 7},
        "eye_with_shift_counted_report": with_shift,
        "eye_with_shift_counted_head": shift_head,
        "band_static_part_report": band_static,
        "pulse_width_reading_2g5_report": pw25,
        "transmit_clock_random_ps_rms_at_5g": r(rr * 200.0, 2),
        "transmit_clock_note": "Inside Revision 6.0's informative random range at 5.0 GT/s (TTX-RJ, 1.4 to 3.6 ps RMS): see "
                               "protocol_tx_limits.checks.",
        "tx_adjacent_edge_random_ps_rms": ASSUMED["tx_adjacent_edge_random_ps_rms"]["value"],
        "eye_height_min_mv": {
            "%.1f dB" % de: r(1000.0 * swing_min * 10 ** (-de / 20.0) * ALLOT["tx_eye_height_keep"], 1)
            for de in TX_DEEMPHASIS_DB
        },
        "swing_full_mv_pp": PCIE_SWING_MV_PP["full"],
        "swing_low_mv_pp": PCIE_SWING_MV_PP["low"],
        "swing_note": "Full swing: the mean amplitude of transition bits at mid-bit over 500 repetitions of the compliance "
                      "pattern, into the compliance test load (which the text does not define). The low swing is "
                      "optional. " + SWING_OTHER_PLACES,
        "rates_gbps": TX_RATES_GBPS,
        "deemphasis_db": TX_DEEMPHASIS_DB,
        "deemphasis_window_db": deemph,
        "deemphasis_note": "The ratio of transition to non-transition amplitude at mid-bit over 500 repetitions of the "
                           "compliance pattern must lie in the window of the level asked: -3.5 dB at both rates, -6 dB "
                           "at 5.0 GT/s only. Replaces the second round's +-0.5 dB, read in two publishers' copies of "
                           "the Base 2.x tables. The output stage's gate reads it from here. The plan's 6 dB cases at "
                           "2.5 Gb/s stay among the simulated lines (the plan's row) but are not PCI Express cases and "
                           "are left out of the report with the shift counted.",
        "ac_common_mode_max_mv_pp": PCIE_OTHER["ac_common_mode_max_mv_pp"]["value"],
        "swing_min_v_reported_against": swing_min,
    }
    allot = "an allotment: the lead's proposal (see 'allotments'); nothing is measured behind it"
    plan_w = "the plan's row for this parcel"
    spec = "read, confirmed: " + PCIE + " (" + PCIE_STANDING_NOTE + ")"
    rests = {
        "pad_loss_and_band_by_case": "computed: pad_loss_ui by spec/pad.py (an ideal source into pad_model, solved exactly; "
                                     "held by tests to the study's and its verifier's figures and checked by VSB's own "
                                     "solver to 3e-9 UI), the band, the stage's data-dependent share and the line of each "
                                     "case; reported. Worked per case by " + LEAD_1210 % 1,
        "capacitance_pf": "pad_model.total_capacitance_pf: both ends carry a line, by " + LEAD_1210 % 1,
        "edge_band_ui_pp": "computed: the rate's phase_spacing_ui_pp (allotted) plus the duty-cycle range (allotted); one band for "
                           "every edge that bounds a bit, by " + LEAD_1210 % 2,
        "applied_phase_spacing_ui_pp": allot + "; the rate's own figure (rates.*.receiver.phase_spacing_ui_pp), where it was the "
                                               "D=1 figure at both rates before " + LEAD_1210 % 2,
        "applied_duty_cycle_ui_pp": allot + "; read as a range (0.010 either way) by " + LEAD_1210 % 2,
        "tx_bounded_ui_pp": allot + " (the plan's 0.100), the transmitter's whole bounded allotment for our own link, by "
                            + third % "3",
        "tx_stage_data_dependent_ui_pp": "computed: the plan's 0.100 less edge_band_ui_pp; not bound by the protocol, which "
                                         "takes data-dependent jitter out before its figures, by " + third % "2 and 3",
        "tx_stage_uncorrelated_ui_pp_line": "computed: the smallest of what the rate's limits leave for jitter that is not "
                                            "data-dependent, less edge_band_ui_pp; with Q(1e-12) on the random parts in place "
                                            "of the second round's 5 sigma; " + DD_INFERENCE.split(";")[0].lower() + "; by "
                                            + third % "1 and 3",
        "tx_stage_uncorrelated_binds": "computed: which limit sets the line at each rate, by " + third % "3",
        "tx_stage_uncorrelated_leaves_ui": "computed: what each limit read leaves at each rate, by " + third % "1",
        "tx_stage_uncorrelated_ui_pp_allotted": allot + "; a new allotment the lead's decision 2 of the third round asks "
                                                "for, its figure (0.010 UI at both rates) the lead's, by " + LEAD_FOURTH % "B7"
                                                + ". The gate's writer must apply each tone of assumed.tx_stage_supply_tone "
                                                "(assumed) at 8 or more phases against a clean run, taking no mean out, and "
                                                "add 2 Q times the stage's own random timing noise (10 kHz to 20 GHz, "
                                                "assumed), by " + LEAD_FIFTH % "B" + "; with no stimulus it would wrongly "
                                                "show 0",
        "tx_stage_uncorrelated_sensitivity_ui_pp": "computed, reported, no line: the line with tx_adjacent_edge_random_ps_rms "
                                                   "at %s ps, by " % " and ".join("%g" % p for p in SENSITIVITY_ADJACENT_PS)
                                                   + third % "4",
        "ring_adjacent_edge_random_ps_rms_line": "computed: (half the pulse-width total limit in UI - edge band - the stage's "
                                                 "uncorrelated allotment) / Q(1e-12), by " + third % "4" + "; moved to F1 "
                                                 "and its measurement stated (band and cycle count assumed) by "
                                                 + LEAD_FOURTH % "B4",
        "ring_adjacent_edge_report": "computed, reported: the line, the assumed figure and the value at which nothing is "
                                     "left for the stage, by " + third % "4",
        "eye_width_min_ui_simulated": "computed: 1 - pad_loss_ui - the plan's 0.100 for each case, by " + third % "3"
                                      + "; the clock errors applied at their worst as tx_stage_data_dependent_note says, by "
                                      + LEAD_FOURTH % "B4" + " and " + LEAD_FIFTH % "C" + ". Moved in the third round: down 0.0125 UI, as the plan's "
                                      "0.100 replaced 0.0875",
        "eye_with_shift_counted_report": "computed, reported, no line: the de-emphasis's shift counted as if it were not "
                                         "data-dependent, every limit in every case, PCI Express's levels only, by "
                                         + third % "2 and 6" + " and " + LEAD_FOURTH % "B1",
        "clock_error_combinations": "computed: four phases and four clocks' duty, each at either end of its range "
                                    "(2^8), or with one phase held as the reference (2^7), by " + LEAD_FIFTH % "C",
        "eye_with_shift_counted_head": "computed: what fails if the inference is wrong, by " + LEAD_FOURTH % "B1",
        "band_static_part_report": "computed, reported, relied on by nothing: each check with the band's static part left "
                                   "out, by " + LEAD_FOURTH % "B3",
        "pulse_width_reading_2g5_report": "computed, reported, no line: 2.5 GT/s's 100 ps read as pulse-width jitter (the note "
                                          "before Table 8-6), by " + LEAD_FOURTH % "B4",
        "transmit_clock_random_ps_rms_at_5g": allot,
        "tx_adjacent_edge_random_ps_rms": "assumed: " + ASSUMED["tx_adjacent_edge_random_ps_rms"]["why"],
        "eye_height_min_mv": "the smallest full swing (PCI Express's table, confirmed), de-emphasised, times an allotted share of 0.9",
        "swing_full_mv_pp": spec + "; Table 8-6, VTX-DIFF-PP (page 1348); by " + third % "5",
        "swing_low_mv_pp": spec + "; Table 8-6, VTX-DIFF-PP-LOW (page 1348); by " + third % "5",
        "rates_gbps": plan_w, "deemphasis_db": plan_w,
        "deemphasis_window_db": spec + "; Table 8-6, VTX-DE-RATIO-3.5dB and -6dB (pages 1348-1349); by " + third % "6",
        "ac_common_mode_max_mv_pp": spec + "; " + PCIE_OTHER["ac_common_mode_max_mv_pp"]["where"] + "; by " + third % "7",
        "swing_min_v_reported_against": "read, confirmed (PCI Express's table); reported, no pass",
    }
    for key in INFERENCE_KEYS["F3"]:
        if INFERENCE_MARK not in rests[key]:
            rests[key] = rests[key] + "; " + INFERENCE_MARK
    reports = {"usb": usb}
    return block, rests, checks, own_link, reports


USB_LEVELS_DB = (3.5, 4.0)     # USB's level and the top of its 3 to 4 dB window at the connector


def usb_report(q, band, stage_dd, stage_u, worst_usb):
    """USB's figures at the pad, informative, with ours reported against them both ways; nothing bound."""
    e = PROTOCOL_TX_REPORTED["USB"]["5"]["informative_at_pad"]
    g = 5.0
    ui = 1000.0 / g
    rr = ALLOT["tx_random_ui_rms"]
    a = adjacent_ui(g)
    bounded = band[g] + stage_dd[g] + stage_u                  # every bounded part of ours, shift left out
    ways = {"shift_left_out": bounded, "shift_counted": bounded + worst_usb[3.5],
            "shift_counted_at_4_0_db": bounded + worst_usb[4.0]}
    out = {}
    for way, b in sorted(ways.items()):
        rows = {
            "eye_min_ui": (1.0 - b - 2.0 * q * rr, e["eye_min_ui"], "min"),
            "deterministic_jitter_max_ui": (b, e["deterministic_jitter_max_ui"], "max"),
            "min_pulse_deterministic_ui": (1.0 - b, e["min_pulse_deterministic_ui"], "min"),
            "min_pulse_total_ui": (1.0 - b - q * a, e["min_pulse_total_ui"], "min"),
            "budget_tx_random_ps_rms": (rr * ui, e["budget_tx_row"]["random_ps_rms"], "max"),
            "budget_tx_deterministic_ps": (b * ui, e["budget_tx_row"]["deterministic_ps"], "max"),
            "budget_tx_total_ps": ((b + 2.0 * q * rr) * ui, e["budget_tx_row"]["total_ps"], "max"),
        }
        out[way] = {k: {"ours": r(o), "figure": f, "meets": (o >= f if s == "min" else o <= f)} for k, (o, f, s) in rows.items()}
    band_only = 1.0 - band[g]
    out["missed_on_the_allotments_worst_case"] = {
        "figure": "min_pulse_deterministic_ui", "usb_ui": e["min_pulse_deterministic_ui"],
        "ours_band_alone_ui": r(band_only), "short_by_ui": r(e["min_pulse_deterministic_ui"] - band_only),
        "note": "USB's informative deterministic smallest pulse is %.2f UI. Our clock edge band alone, at its allotted worst "
                "case (the phase spacing %.3f UI plus the duty range %.3f UI), leaves 1 - %.3f = %.3f UI: short by %.3f UI "
                "before the output stage adds anything. Nothing is bound to it; it is informative." % (
                    e["min_pulse_deterministic_ui"], band[g] - ALLOT["tx_duty_cycle_ui_pp"], ALLOT["tx_duty_cycle_ui_pp"],
                    band[g], band_only, e["min_pulse_deterministic_ui"] - band_only)}
    out["about"] = ("Ours against USB's informative figures at the pad (TP1), reported, nothing bound. 'Ours' is every "
                    "bounded part of our transmitter (edge band + the stage's data-dependent closure + the stage's "
                    "uncorrelated allotment), shift_counted adds the pad's largest loss at USB's 3.5 dB level (%.4f UI), "
                    "shift_counted_at_4_0_db at the top of USB's window (%.4f UI); random parts at Q(1e-12)." % (
                        worst_usb[3.5], worst_usb[4.0]))
    return out


LIMITS = {
    "about": "What this budget cannot show (written by SB in the fourth round before the file's own words were read, then "
             "compared with them; tests hold each sentence). Each is an assumption, an inference from a silent text, a "
             "thing no gate holds, or a thing that would change the answer.",
    "allotments_unmeasured": "Every allotment is a proposal; nothing behind any of them is measured.",
    "de_emphasis_shift": "That the de-emphasis's shift is data-dependent jitter is an inference; if it is wrong the "
                         "transmitter fails three of the four limits at 5 Gb/s.",
    "stressed_eye_5g": "What the 5.0 GT/s stressed eye's width holds (error ratio, random jitter inside, the clock) is not "
                       "stated; the receive line at 5 Gb/s rests on an inference.",
    "ssc_residual": "Whether the 75 ps residual at 33 kHz is inside the stressed eye is not stated.",
    "behavioural_clock_and_package": "Whether a behavioural clock recovery or a behavioural package is applied to the eye "
                                     "at the pins at 2.5 and 5.0 GT/s is not stated.",
    "gaussian_tails": "Every random part is taken as Gaussian to 1e-12 (Q = 7.03); a tail that is not Gaussian is not seen.",
    "edge_band_conservative": "The clock edge band is counted wholly as not data-dependent; that is conservative, and the "
                              "part of it that is not static has no figure of its own.",
    "adjacent_edge_unmeasured": "The random jitter between neighbouring edges (0.5 ps) is assumed; nobody has measured it.",
    "crosstalk_not_held": "One lane in the first version: no line holds crosstalk from a neighbouring lane.",
    "pins_or_pad": "Whether PCI Express's transmit figures are at the pins or the die pad is not chosen.",
    "pad_model": "The pad's loss is an ideal source into an assumed bond and termination; no extracted pad is in it.",
    "channel_isi": "No channel or test-channel intersymbol interference is in the receive sums; it must fit in left_ui.",
    "loop_unknown": "Our loop's order and real bandwidth, and a far end's jitter spectrum, are unknown; tracking is one "
                    "allotment.",
    "usb_far_end": "USB's normative figures at the connector and the far end cannot be checked by this budget alone.",
    "separate_clock": "Common clock only: the separate-reference-clock limits are read and not held.",
    "unread_protocols": "DisplayPort and 1000BASE-X receivers are unread; SATA's 0.52 stands in.",
    "test_duration": "No duration or bit count for PCI Express's receiver test was found.",
    "return_loss": "Return loss has no figure in the budget.",
    "generator_de_emphasis": "The stress generator's de-emphasis at 2.5 GT/s is not given.",
    "channel_minimum": "Reading Table 8-15's '<' as a minimum is an inference.",
    "stressed_eye_2g5": "At 2.5 GT/s the stressed eye's error ratio, the clock it is seen against and the 33 kHz tone's "
                        "amplitude are not stated; the receive line at 2.5 Gb/s rests on an inference too.",
    "supply_tone_stimulus": "The stage's supply tone's amplitude and frequencies are assumed, no supply network is "
                            "modelled, and nothing between the listed frequencies is tried. Eight phases of a tone can "
                            "miss a peak that falls between them, under-reading a single tone's peak to peak by up to "
                            "1 - cos(pi/8), 7.6 percent; how long 'after settling' is has no figure; and turning "
                            "noise into timing by the slowest slew takes the edge as a straight line there.",
    "subset_showing": "A gate may apply a subset of the clock errors' combinations on its writer's own showing of "
                      "which clock edge sets each bit's boundaries; no line of the budget judges that showing, so a "
                      "verifier of that gate must.",
    "incoming_meaning": "From the fifth round rates.*.incoming is the stimulus of the protocol that sets the rate's "
                        "margin; a reader expecting USB's figure there at 5 Gb/s is wrong (USB's is under by_protocol).",
    "clock_path_supply": "The supply tone is applied to the stage's supply with ideal clock edges: supply noise reaching "
                         "the stage through the clock path that feeds it is not tried.",
    "bounded_added_linearly": "Bounded parts are added linearly, which is conservative: their worst cases may not "
                              "coincide.",
    "combinations_physical": "Whether the four phase spacings' summing to one period makes some of the 256 "
                             "combinations impossible is not worked out; the count is an upper bound on what a gate "
                             "applies.",
    "common_mode_at_pins": "The common-mode tone is specified at the pins and applied at the sampler's inputs: what the "
                           "front end between them does to it (attenuation, or conversion to a differential signal) is "
                           "held by no line.",
    "common_mode_in_sums": "The receive sums count the common-mode tone only through the sampler's own lines (F2 met "
                           "with the tone on); nothing of it is in used_ui.",
    "width_at_1e12": "That the stressed eye's width is taken at 1e-12 at both rates is assumed: the text gives the "
                     "receiver's target error ratio, not the width's definition.",
    "random_independent": "Root-sum-square of the random parts assumes they are independent.",
    "channel_with_temperature": "The receiver must keep its error ratio as the channel's loss changes with temperature "
                                "and humidity (VRP2, p1369); no sum or line counts that change.",
    "ring_measurement": "The ring line's measurement band (10 kHz to 2.5 GHz) and cycle count (1e5) are assumed, the "
                        "lead's. Gate F1's README (its check 8) argues against both and proposes another, which this "
                        "file has not taken: for edges one bit apart and a phase spectrum falling as 1/f^2, the "
                        "band's upper edge leaves out about 12 percent of the rms (it should be 20 GHz or more, or no "
                        "band); the lower edge and the count do nothing for white noise, the count setting only the "
                        "uncertainty; flicker noise is the one thing the lower edge touches. Its proposal: the band "
                        "'edge to edge, sources white to at least 20 GHz' and a count set by the uncertainty wanted. "
                        "The gate measures edge to edge over 40 periods of a transient, with noise sources of its "
                        "own, and leaves flicker noise out.",
    "standing": "computed",
}

RX_BOUNDED_UNROUNDED = {}      # filled by build(): each rate's receiver bounded total before rounding (for sums)


def incomings(protos, gbps, ui_ps, q):
    """Each protocol the rate serves whose receiver figures were read -> its incoming stimulus (the lead's A1)."""
    out = {}
    key = "%g" % gbps
    if "USB" in protos:
        out["USB"] = {
            "bounded_ui": READ["usb_rx_sinusoidal_jitter_ps"]["value"] / ui_ps,
            "random_ui_rms": READ["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps,
            "standing": "confirmed",
            "source": "USB receiver test (FINDINGS table 2.3); its random part is applied here at %g, not the 1e-10 it was stated at" % BER,
            "note": "Intersymbol interference from the test channel was not read; it must fit in left_ui.",
        }
    if "PCI Express" in protos and key in PCIE_RX["stressed_eye"]:
        se = PCIE_RX["stressed_eye"][key]
        if "random_ps_rms" in se:
            rj = se["random_ps_rms"] / ui_ps
            out["PCI Express"] = {
                "bounded_ui": 1.0 - se["width_ui"] - 2.0 * q * rj, "random_ui_rms": rj, "standing": "assumed",
                "source": "PCI Express's stressed eye, %s; %s" % (PCIE_RX["where"], RX_ST_INFERENCE),
                "note": "Reading (i), the line. Two harsher readings are reported beside it (receive_side_report). The "
                        "120 MHz common-mode tone is beside the eye: a line for the sampler (pass_lines.F2).",
            }
        else:
            out["PCI Express"] = {
                "bounded_ui": 1.0 - se["width_ui"], "random_ui_rms": 0.0, "standing": "assumed",
                "source": "PCI Express's stressed eye, %s, taken whole as bounded. %s" % (PCIE_RX["where"], RX_ST_INFERENCE_2G5),
                "note": "The 120 MHz common-mode tone is beside the eye: a line for the sampler (pass_lines.F2).",
            }
    if protos == ["SATA"]:
        out["SATA"] = {"bounded_ui": READ["sata_total_jitter_ui"]["%.1f" % gbps], "random_ui_rms": 0.0,
                       "standing": "read once", "source": "SATA total jitter (FINDINGS 2.4), taken whole as bounded"}
    if protos == ["XAUI"]:
        out["XAUI"] = {"bounded_ui": READ["xaui_total_jitter_ui"]["value"], "random_ui_rms": 0.0,
                       "standing": "read once", "source": "XAUI (FINDINGS 2.4), taken whole as bounded"}
    if not out:
        out["unread"] = {"bounded_ui": ASSUMED["incoming_where_unread_ui"]["value"], "random_ui_rms": 0.0,
                         "standing": "assumed", "source": ASSUMED["incoming_where_unread_ui"]["why"]}
    return out


def receive_side_report(q, out_rates):
    """The receive side per protocol (the lead's A1 to A6 of the fourth round): each rate's sums, PCI Express's three
    readings at 5.0 GT/s, the 33 kHz residual and what tracking covers of it."""
    rx_random = math.hypot(ALLOT["clock_random_ui_rms"], ALLOT["sampler_random_ui_rms"])
    table = {}
    for rid, e in sorted(out_rates.items(), key=lambda kv: kv[1]["line_rate_gbps"]):
        if len(e["by_protocol"]) > 1 or "PCI Express" in e["by_protocol"]:
            table["%g" % e["line_rate_gbps"]] = {k: {"used_ui": v["used_ui"], "left_ui": v["left_ui"],
                                                     "standing": v["incoming"]["standing"]}
                                                 for k, v in e["by_protocol"].items()}
            table["%g" % e["line_rate_gbps"]]["left_set_by"] = e["left_set_by"]
            if e["by_protocol"][e["left_set_by"]]["incoming"]["standing"] == "assumed":
                table["%g" % e["line_rate_gbps"]]["left_note"] = RX_MARK
    readings = {}
    e5 = [v for v in out_rates.values() if v["line_rate_gbps"] == 5.0][0]
    rid5 = [k for k, v in out_rates.items() if v["line_rate_gbps"] == 5.0][0]
    se = PCIE_RX["stressed_eye"]["5"]
    ui = 200.0
    rj = se["random_ps_rms"] / ui
    closed = 1.0 - se["width_ui"]
    rxb = RX_BOUNDED_UNROUNDED[rid5]
    line = e5["by_protocol"]["PCI Express"]
    whole = closed + rxb + 2.0 * q * rx_random
    beside = closed + rxb + 2.0 * q * math.hypot(rx_random, rj)
    ideal_left = se["width_ui"] - 2.0 * q * rj
    readings["i_the_line"] = {"used_ui": line["used_ui"], "left_ui": line["left_ui"], "standing": "assumed",
                              "rests_on": RX_ST_INFERENCE}
    readings["ii_whole_closure_bounded"] = {
        "used_ui": r(whole), "left_ui": r(1.0 - whole), "standing": "computed",
        "rests_on": "the whole 0.68 UI closure taken as bounded, ours on top at 2 Q (the third round's sum); it counts the "
                    "stress's random jitter as if it were bounded, which the budget's method does not"}
    readings["iii_random_beside_the_eye"] = {
        "used_ui": r(beside), "left_ui": r(1.0 - beside), "standing": "computed",
        "ideal_receiver_eye_ui": r(ideal_left),
        "rests_on": "the 3.4 ps RMS added beside the 0.32 UI width, in root-sum-square with ours at 2 Q. The least likely "
                    "reading: an ideal receiver would then be left an eye of 0.32 - 2 Q x 0.017 = %.4f UI at 1e-12, a "
                    "test no receiver of the rate could be meant to pass with margin; but the text does not exclude it" % ideal_left}
    res = PCIE_RX["ssc_residual_5g_ps"]
    res_ui = res["value"] / ui
    fl = LOOP_BANDWIDTH_MHZ_GATE_M
    f = res["tone_khz"] / 1000.0
    loop_leaves = res_ui * f / math.hypot(f, fl)
    tracking_pp = 2.0 * ALLOT["tracking_ui_peak"]
    need = tracking_pp + (1.0 - whole)
    return {
        "about": "The receive closure per protocol (the lead's decision A1 of the fourth round): each rate's left_ui is the "
                 "smallest over the protocols it serves whose receiver figures were read, and rates.*.left_set_by names "
                 "it. At 2.5 GT/s PCI Express's line rests on an inference (RX_ST_INFERENCE_2G5, standing assumed); at "
                 "5.0 GT/s it is reading (i), an inference (RX_ST_INFERENCE, standing assumed), with the two harsher "
                 "readings reported beside it. Both records are in inference_records. Common clock only in the first "
                 "version (A6).",
        "inference_records": {"2.5": RX_ST_INFERENCE_2G5, "5": RX_ST_INFERENCE},
        "per_rate_and_protocol": table,
        "pcie_5g_readings": readings,
        "ssc_residual_5g": {
            "residual_ui_pp": r(res_ui), "tone_khz": res["tone_khz"],
            "first_order_loop_at_2_mhz_leaves_ui_pp": r(loop_leaves, 5),
            "tracking_allotted_ui_pp": r(tracking_pp),
            "tracking_for_reading_ii_to_close_ui_pp": r(need),
            "note": "A report, no line (the lead's A4). The readers cannot say whether the 75 ps residual at 33 kHz is "
                    "inside the stressed eye. It is slow against any loop we will build: a first-order loop at 2 MHz "
                    "leaves %.4f UI of it (75 ps = %.3f UI x 0.033 / sqrt(0.033^2 + 2^2)), well inside the %.3f UI pp the "
                    "tracking allotment holds (set by following USB's spread). The receiver's test applies a single 33 kHz "
                    "tone at 2.5 and 5.0 GT/s (RP2, VRP2); RP2 finds no amplitude for it in the text; at 5.0 GT/s VRP "
                    "infers the 75 ps residual is that tone's amplitude. Nothing of the tone is counted beyond this "
                    "residual. For reading (ii) to close, the tracking "
                    "error would have to stay within %.4f UI pp. Assumed: the residual is a sinusoid of that pp (a "
                    "triangle's higher harmonics would leave more, still small at 33 kHz), the loop is first order at the "
                    "lead's 2 MHz; gate M's pass lines do not move." % (loop_leaves, res_ui, tracking_pp, need),
        },
        "pcie": PCIE_RX,
        "standing": "computed",
    }


def loop_bandwidth_question():
    """The lead's question 10, answered with arithmetic and deciding nothing."""
    fl = LOOP_BANDWIDTH_MHZ_GATE_M
    rows = {}
    for key, fc in sorted(CDR_CORNER_MHZ.items()):
        tones = {}
        for f in (0.1, 0.5, 1.0, 2.0, 3.0, 5.0):
            spec_w = f / math.hypot(f, fc)
            ours_w = f / math.hypot(f, fl)
            tones["%g MHz" % f] = {"spec_weight": r(spec_w), "our_loop_weight": r(ours_w), "ratio": r(ours_w / spec_w, 3)}
        rows[key] = {"spec_corner_mhz": fc, "our_loop_mhz": fl, "largest_ratio": r(max(1.0, fc / fl), 3),
                     "tones": tones}
        det = PROTOCOL_TX_LIMITS["PCI Express"][key]["limits"]["uncorrelated_deterministic_max_ps"] * float(key) / 1000.0
        rows[key]["deterministic_limit_ui"] = r(det)
        rows[key]["tone_at_2_mhz_reaches_us_ui"] = r(det * tones["2 MHz"]["our_loop_weight"] / tones["2 MHz"]["spec_weight"])
        rows[key]["tone_bound_as_f_falls_ui"] = r(det * max(1.0, fc / fl))
    return {
        "about": "A question answered, deciding nothing (the lead's decision 10 of the third round; corrected by B5 of the fourth). The specification "
                 "measures a transmitter's jitter through a behavioural clock recovery, first order in the common-clock "
                 "case, whose error is a high-pass of corner fc (1.5 MHz at 2.5 GT/s, 5.0 MHz at 5.0 GT/s): a tone at f is "
                 "counted at weight f / sqrt(f^2 + fc^2). Our receiver's loop, taken as first order at gate M's figure of "
                 "about 2 MHz (the lead's word; the receive budget itself states no bandwidth, it allots tracking_ui_peak), "
                 "leaves a tone at weight f / sqrt(f^2 + fl^2). Where fl < fc (5.0 GT/s) a compliant far end's jitter "
                 "below fc is counted by the limits at less than our loop leaves of it: a tone well below both corners "
                 "reaches us up to fc / fl = 2.5 times as large as the limits count it. A tone is deterministic, so the "
                 "deterministic limit (0.15 UI at 5.0 GT/s), not the total, bounds it: a far end whose whole "
                 "deterministic allowance is a 2 MHz tone reaches us at 0.15 / 0.3714 x 0.7071 = 0.286 UI, and the bound "
                 "approaches 0.15 x 2.5 = 0.375 UI as the tone's frequency falls (by_rate). Where fl > fc (2.5 GT/s) our loop "
                 "tracks more than the reference does and nothing is uncounted. Not known: the far end's jitter spectrum "
                 "(so no figure in UI), our loop's order and real bandwidth, the transmitter PLL's and reference clock's "
                 "share in it. The receiver's own test applies a 33 kHz tone and random jitter whose band may start "
                 "anywhere from 1.5 to 10 MHz (Table 8-10 note 6), so its stimulus need not probe 2 to 5 MHz.",
        "by_rate": rows,
        "standing": "computed",
    }


def build():
    q = q_of(BER)
    with io.open(RATES, encoding="utf-8") as f:
        rates = json.load(f)["rates"]

    silicon_over_slow = RING_SILICON / RING_SLOW_EXTRACTED
    extracted_over_schematic = RING_EXTRACTED / RING_SCHEMATIC
    margin = {
        "about": "PLAN D13. One SG13G2 chip. A frequency a design needs must be shown this much higher in simulation at the slow corner.",
        "silicon_over_slow_extraction": r(silicon_over_slow),
        "extraction_over_schematic": r(extracted_over_schematic),
        "factor_on_extracted_layout": r(1.0 / silicon_over_slow),
        "factor_on_schematic": r(1.0 / (silicon_over_slow * extracted_over_schematic)),
        "lines_ghz": {},
        "standing": "computed",
        "standing_note": "from one reading of one chip (FINDINGS 38), which is read once",
    }
    for f_need in (0.625, 1.25, 1.62):
        margin["lines_ghz"]["%g" % f_need] = {
            "extracted": r(f_need / silicon_over_slow, 3),
            "schematic": r(f_need / (silicon_over_slow * extracted_over_schematic), 3),
        }

    rx_random = math.hypot(ALLOT["clock_random_ui_rms"], ALLOT["sampler_random_ui_rms"])
    out_rates = {}
    for rate in rates:
        gbps, div = rate["line_rate_gbps"], rate["divider"]
        ui_ps = 1000.0 / gbps
        step_ui = (N_INTERLEAVE / float(div)) / (2 ** ROTATOR_BITS)   # one period is N/D UI
        inl_ui = ALLOT["rotator_nonlinearity_turn_pp"] * N_INTERLEAVE / float(div)
        ring_ui = ALLOT["phase_spacing_ring_turn_pp"] * N_INTERLEAVE / float(div)
        bounded = (step_ui + inl_ui + ring_ui + ALLOT["phase_spacing_rotator_ui_pp"]
                   + 2.0 * ALLOT["tracking_ui_peak"] + ALLOT["loop_dither_ui_pp"] + ALLOT["sampler_window_ui_pp"])

        protos = rate["protocols"]
        by_proto = incomings(protos, gbps, ui_ps, q)
        sums = {}
        for proto, inc in by_proto.items():
            rt = 2.0 * q * math.hypot(rx_random, inc["random_ui_rms"])
            u_ = inc["bounded_ui"] + bounded + rt
            sums[proto] = (rt, u_, 1.0 - u_)
        sets = min(sorted(sums), key=lambda k: sums[k][2])
        random_total, used, left = sums[sets]
        if left < 0:
            raise SystemExit("budget does not close at %s Gb/s: %.3f UI used (%s's stimulus)" % (gbps, used, sets))
        incoming = dict(by_proto[sets])
        if len(by_proto) > 1:
            incoming["note"] = (incoming.get("note", "") + " This is %s's stimulus, the one that sets left_ui; each "
                                "protocol's sum is in by_protocol." % sets).strip()
        entry = {
            "line_rate_gbps": gbps,
            "protocols": protos,
            "divider": div,
            "ui_ps": r(ui_ps, 3),
            "incoming": {k: (r(v) if isinstance(v, float) else v) for k, v in incoming.items()},
            "receiver": {
                "rotator_step_ui": r(step_ui, 5),
                "rotator_nonlinearity_ui_pp": r(inl_ui, 5),
                "phase_spacing_ring_ui_pp": r(ring_ui, 5),
                "phase_spacing_rotator_ui_pp": ALLOT["phase_spacing_rotator_ui_pp"],
                "phase_spacing_ui_pp": r(ring_ui + ALLOT["phase_spacing_rotator_ui_pp"], 5),
                "tracking_ui_pp": r(2.0 * ALLOT["tracking_ui_peak"]),
                "loop_dither_ui_pp": ALLOT["loop_dither_ui_pp"],
                "sampler_window_ui_pp": ALLOT["sampler_window_ui_pp"],
                "bounded_total_ui": r(bounded),
                "random_ui_rms": r(rx_random, 5),
            },
            "random_total_ui_at_ber": r(random_total),
            "used_ui": r(used),
            "left_ui": r(left),
            "left_set_by": sets,
            "left_note": RX_MARK if by_proto[sets]["standing"] == "assumed" and sets == "PCI Express" else
                         "the margin's standing is that of what arrives (incoming.standing)",
            "by_protocol": {k: {"incoming": {a: (r(b) if isinstance(b, float) else b) for a, b in by_proto[k].items()},
                                "random_total_ui_at_ber": r(v[0]), "used_ui": r(v[1]), "left_ui": r(v[2])}
                            for k, v in sorted(sums.items())},
            "in_ps": {
                "phase_spacing_ring_pp": r(ring_ui * ui_ps, 2),
                "phase_spacing_rotator_pp": r(ALLOT["phase_spacing_rotator_ui_pp"] * ui_ps, 2),
                "tracking_peak": r(ALLOT["tracking_ui_peak"] * ui_ps, 2),
                "clock_random_rms": r(ALLOT["clock_random_ui_rms"] * ui_ps, 2),
                "sampler_random_rms": r(ALLOT["sampler_random_ui_rms"] * ui_ps, 2),
                "sampler_window_pp": r(ALLOT["sampler_window_ui_pp"] * ui_ps, 2),
            },
        }
        out_rates[rate["id"]] = entry
        RX_BOUNDED_UNROUNDED[rate["id"]] = bounded

    pad_hi = READ["pad_capacitance_pf"]["range"][1] + ASSUMED["protection_capacitance_pf"]["value"]
    pad_lo = READ["pad_capacitance_pf"]["range"][0] + ASSUMED["protection_capacitance_pf"]["value"]
    output_stage, f3_rests_on, protocol_results, own_link, tx_reports = transmit(q, out_rates, [pad_lo, pad_hi], with_protocols(rates))
    receive_side = receive_side_report(q, out_rates)
    loop_question = loop_bandwidth_question()

    top_clock_ghz = 1.5      # PLAN F2 row: the lane clock at 6 Gb/s
    meta_ratio = BER * ALLOT["sampler_metastability_share_of_ber"]
    q_meta = q_of(meta_ratio)
    half_input = 0.5 * ALLOT["sampler_smallest_input_mv_pp"]
    final_input = half_input - (q_meta - q) * ALLOT["sampler_input_noise_mv_rms_max"]
    if not final_input > 0:
        raise SystemExit("the metastability line leaves the sampler no input to resolve (%.3f mV): the noise scale "
                         "allotted is too large for the smallest input" % final_input)
    sampler = {
        "about": "F2's lines.",
        "common_mode_tone_line": {
            "tone_mv_pp": PCIE_RX["common_mode_tone"]["mv_pp"], "tone_mhz": PCIE_RX["common_mode_tone"]["mhz"],
            "differential_eye_mv_pp": {k: v["height_mv_pp"] for k, v in sorted(PCIE_RX["stressed_eye"].items())}},
        "common_mode_tone_note": "The sampler meets its lines (smallest_input_mv_pp, the resolve time, the offset and the "
                                 "metastability line) with this tone on its inputs' common mode, at the stressed eye's "
                                 "differential height of the rate (175 mVpp at 2.5 Gb/s, 100 mVpp at 5 Gb/s). PCI Express "
                                 "turns the tone on for the receiver's test after the eye is calibrated, so it is beside "
                                 "the eye, not inside it.",
        "smallest_input_mv_pp": ALLOT["sampler_smallest_input_mv_pp"],
        "smallest_input_note": "A contract (the lead's decision 6 of 2026-12-10): the differential eye at the sampler's input, "
                               "at the sampling instant, at the link's bit error ratio (%g). The link model and the receive "
                               "front end owe it; the sampler is held to it." % BER,
        "resolve_within_ps": r(0.5 * 1000.0 / top_clock_ghz, 1),
        "resolve_note": "half a lane clock period at 1.5 GHz",
        "offset_three_sigma_inside_mv": READ["sampler_offset_trim_mv"]["value"],
        "offset_note": "The trim range is the one read (FINDINGS 27). That three sigma of the spread must lie inside it is the lead's reading of 'inside the trim range'.",
        "metastability_error_ratio": meta_ratio,
        "metastability_final_input_max_mv": r(final_input, 2),
        "metastability_note": "The script's conversion of metastability_error_ratio to a circuit figure, not the gate's (the lead's "
                              "decision 7 of 2026-12-10). A data sampler errs this way only when its input at the sampling "
                              "instant is smaller than the smallest input it still resolves in the time allowed (its 'final "
                              "input'). With the contract of smallest_input_mv_pp (an eye of %g mV pp at %g, so %g mV either "
                              "side) and a Gaussian tail of scale sampler_input_noise_mv_rms_max (%g mV, allotted) below it, "
                              "the input is under the final input at a ratio of %g when final input <= %g - (Q(%g) - Q(%g)) x %g "
                              "= %g - %.4f x %g = %.2f mV. The line holds the largest final input the sampler shows within "
                              "the resolve time to this figure." % (
                                  ALLOT["sampler_smallest_input_mv_pp"], BER, half_input, ALLOT["sampler_input_noise_mv_rms_max"],
                                  meta_ratio, half_input, meta_ratio, BER, ALLOT["sampler_input_noise_mv_rms_max"],
                                  half_input, q_meta - q, ALLOT["sampler_input_noise_mv_rms_max"], final_input),
        "edge_sampler_note": "The edge sampler gets no metastability line: a late edge decision is a stale vote, not a bit error. "
                             "Its rate is a report handed to the loop's model (M).",
        "input_passes_ghz": 3.0,
    }

    pad_model = {
        "about": "PLAN D16. F3's eye-width lines are worked out at each end of the capacitance range (the lead's decision 1 "
                 "of 2026-12-10); before it F3 was held at the top and reported the bottom.",
        "topology": "Per side: an ideal source behind a resistance equal to the termination, the total capacitance (pad and "
                    "protection) to ground at the die, the bond wire, the termination to ground. spec/pad.py solves it.",
        "pad_capacitance_pf": READ["pad_capacitance_pf"],
        "protection_capacitance_pf": dict(ASSUMED["protection_capacitance_pf"], standing="assumed"),
        "bond_inductance_nh": dict(ASSUMED["bond_inductance_nh"], standing="assumed"),
        "termination_ohm": dict(ASSUMED["termination_ohm"], standing="assumed"),
        "total_capacitance_pf": [r(pad_lo, 3), r(pad_hi, 3)],
        "pole_with_25_ohm_ghz": [r(1e3 / (2 * math.pi * 25.0 * pad_hi), 2), r(1e3 / (2 * math.pi * 25.0 * pad_lo), 2)],
    }

    sat_ppm = 3.98 / (8 * 512) * 1e6     # research/plan_numbers.py block 4
    fastest = {d: max(x["line_rate_gbps"] for x in rates if x["divider"] == d) for d in DIVIDERS}
    pass_lines = {
        "M": {
            "transfer_peaking_within_db": 0.3,
            "transfer_bandwidth_within_percent": 15.0,
            "jitter_tolerance_within_factor": 2.0,
            "integral_path_saturates_ppm": r(sat_ppm, 1),
            "integral_path_within_percent": 1.0,
            "ramp_error_within_percent": 10.0,
            "steady_error_within_percent": 15.0,
            "tracking_error_ui_peak": ALLOT["tracking_ui_peak"],
            "loop_dither_ui_pp": ALLOT["loop_dither_ui_pp"],
            "control_step_per_word": {"step_ui": 1.0 / 64, "word_ui": 20, "limit_ppm": r(1e6 / (64 * 20), 1),
                                      "must_hold_ppm": 500.0, "must_lose_ppm": 5000.0},
        },
        "A": {"lookup_within_percent": 0.1, "spice_within_percent": 15.0,
              "spice_against_by_kit": {"ihp-sg13g2": "grid_points"},
              "chain_within_percent": 1.0,
              "spice_report_only": ["gf180mcuD"]},
        "D": {"codes": 268, "disparities": 2, "comma_lock_words": 4, "prbs_sync_words": 8,
              "max_run_length": 5, "max_running_sum": 3},
        "X": {"plate_within_percent": 10.0, "sg13g2_metal2_over_metal1_af_um2": 67.2,
              "resistance_within_percent": 10.0, "wire_against": "the kit's technology LEF",
              "wire_against_by_kit": {"ihp-sg13g2": "field_solve"},
              "wire_within_percent": 10.0, "coupling_within_percent": 10.0,
              "field_solve_settled_within_percent": 1.0, "field_solve_selfcheck_within_percent": 2.0,
              "doubled_ratio_within_percent": 10.0},
        "F1": {
            "schematic_line_ghz": margin["lines_ghz"]["1.25"]["schematic"],
            "interpolators_per_phase": N_INTERLEAVE,
            "phase_spacing_turn_pp": ALLOT["phase_spacing_ring_turn_pp"],
            "phase_spacing_ps_pp_at_ghz": {"%g" % f: r(ALLOT["phase_spacing_ring_turn_pp"] * 1000.0 / f, 2) for f in (1.25, 1.5, 1.62)},
            "phase_spacing_note": "Three sigma under mismatch, as a share of the oscillator's period at the frequency simulated. "
                                  "It is an error in time: one period is 4 bit times at D=1, so this share of a period is "
                                  "four times that share of a bit time there (0.0075 of a period is 0.030 UI), half that at D=2 "
                                  "and a quarter at D=4, as rates.*.receiver.phase_spacing_ring_ui_pp has it. The picosecond "
                                  "figures beside this note are the line.",
            "covers_band_at_fast_corner_ghz": BAND_GHZ,
            "reported_lines_ghz": {"1.62": margin["lines_ghz"]["1.62"]["schematic"],
                                   "0.625": margin["lines_ghz"]["0.625"]["schematic"]},
        },
        "F2": sampler,
        "F3": output_stage,
        "F4": {
            "rotator_bits": ROTATOR_BITS,
            "band_ghz": BAND_GHZ,
            "dividers": DIVIDERS,
            "phase_spacing_ui_pp_at_each_divider": ALLOT["phase_spacing_rotator_ui_pp"],
            "phase_spacing_ps_pp_at_fastest_rate": {
                str(d): {"line_rate_gbps": fastest[d], "ps": r(ALLOT["phase_spacing_rotator_ui_pp"] * 1000.0 / fastest[d], 2)}
                for d in DIVIDERS},
            "nonlinearity_turn_pp": ALLOT["rotator_nonlinearity_turn_pp"],
            "steps": "monotonic",
            "runt_pulses": 0,
        },
    }

    plan = "the plan's row for this parcel"
    allot = "an allotment: the lead's proposal (see 'allotments'); nothing is measured behind it"
    lead = "the lead's choice of tolerance; the plan gives the check and no number"
    rests_on = {
        "M": {
            "transfer_peaking_within_db": plan, "transfer_bandwidth_within_percent": plan, "jitter_tolerance_within_factor": plan,
            "integral_path_saturates_ppm": "computed from the paper's Table II: 3.98 steps of 1/512 UI per 8-UI word",
            "integral_path_within_percent": lead, "ramp_error_within_percent": lead,
            "steady_error_within_percent": lead + " (added after P0a's review, which showed check 2 could be passed with no saturation)",
            "tracking_error_ui_peak": allot, "loop_dither_ui_pp": allot,
            "control_step_per_word": plan + "; the limit is computed",
        },
        "A": {"lookup_within_percent": plan, "spice_within_percent": plan,
              "spice_against_by_kit": "decided by the lead on 2026-12-10 after the cause of SG13G2's chain reading 15.5 to 16.9 "
                                      "percent over its Liberty figure was shown by an investigator and a verifier with separate "
                                      "decks (the tables are right at their grid points for a driver-made edge; straight-line reading "
                                      "in the first load interval is 10 to 12.5 percent short; the chain's own edges and loads add "
                                      "about 5 points). The comparison was chosen after results were seen (post-hoc as a choice of "
                                      "comparison; the owner's to overrule); the line it is held to is the plan's and was not moved. "
                                      "A kit named here as grid_points has its SPICE held to its Liberty table at the table's own grid "
                                      "points (gate A's README); a kit not named here is held to its chain, as the plan says. "
                                      "Measured by gate A on 2026-12-10 (GA6, in env/run): SG13G2 at its grid points is within 4.8 "
                                      "percent of its table at every corner (19 of 24 entries counted; the 5 not counted are at the "
                                      "18.6 ps slew entry, faster than the reference inverter makes as a driver with nothing "
                                      "added). So the 15 percent line now bounds grid-point differences whose own spread is -3.2 to "
                                      "+4.8 percent (8.0 points, worst 4.8): the room is 10.2 points above and 11.8 below at the "
                                      "tightest corner (gate A's README, What check 6 cannot see).",
              "chain_within_percent": "the lead's assumption of 2026-12-10 (the owner's to overrule): the room between two honest "
                                      "decks of the same chain in the same simulator, set before any parcel's figure was seen. "
                                      "Two such decks: the verifier's separate deck of SG13G2's chain gave 111.64 ps at slow and "
                                      "71.507 ps at typical where the gate's gives 111.63 and 71.502 (under 0.01 percent apart).",
              "spice_report_only": "decided by the lead on 2026-12-10 after gate A's figures were seen (post-hoc; the owner's to "
                                   "overrule), and recorded here on the gate's verifier's finding that it lived only in the gate's "
                                   "authority file: a kit named here has its SPICE chain reported with no line. gf180mcuD: the kit's "
                                   "SPICE view of the cell has no parasitics and its Liberty table was characterised with them; the "
                                   "chain is 40 to 42 percent fast on the schematic and 21 to 24 percent fast with the layout "
                                   "extracted by Magic, so the plan's 15 would fail every correct tool there. The plan's row says "
                                   "the gate fails and the lead decides, in the ledger; this is that decision. By PLAN section 6 a "
                                   "kit whose SPICE check does not pass for a reason the lead cannot name is not yet shown to be "
                                   "described well enough to choose from: that holds for this kit. (ihp-sg13g2, named here until "
                                   "2026-12-10, is no longer: the cause of its chain's 15.5 to 16.9 percent was found, and it is "
                                   "held at its table's grid points, spice_against_by_kit.)"},
        "D": {"codes": plan + ": 256 data and 12 control code words", "disparities": plan,
              "comma_lock_words": "assumed by the lead on gate D's proposal (the plan gives no figure for the time to lock): "
                                  "four is room for a registered aligner with a stage or two of pipeline; the lead's "
                                  "decision, the owner's to overrule",
              "prbs_sync_words": "assumed by the lead on gate D's proposal (the plan gives no figure): 31 bits are four words "
                                 "at the narrowest width, and eight leaves as many again; the lead's decision, the owner's "
                                 "to overrule",
              "max_run_length": "computed by gate D from the published table over every pair of code words (its check T9); "
                                "the gate holds the table to this figure and the parcel's line to the table's",
              "max_running_sum": "computed by gate D from the published table in the same walk (T9), from a start of -1 or +1"},
        "X": {"plate_within_percent": plan, "sg13g2_metal2_over_metal1_af_um2": plan + "; computed by the lead from the kit's stack, checked once (PLAN [C 16])",
              "resistance_within_percent": plan, "wire_against": plan + "; holds for a kit not named in wire_against_by_kit",
              "wire_against_by_kit": "a departure from the plan's row for (c), decided by the lead on 2026-12-09 after gate X's figures "
                                     "were seen (post-hoc; the owner's to overrule): on SG13G2 the technology LEF's wire figure is "
                                     "18.8 percent under a field solve of the kit's own stack (68.78 against 84.75 aF/um), and "
                                     "Magic is 0.2 percent from the solve, so held to the LEF a correct extraction fails; where the "
                                     "kit's pinned files give the stack's permittivities the wire is held to the gate's field solve "
                                     "and the LEF's figure is reported beside it with no line",
              "wire_within_percent": "assumed by the lead on gate X's proposal: the plan's row gives (c) no number; this is the "
                                     "precision of (a) and (b) in the same row. Used where the wire is held to the LEF",
              "coupling_within_percent": "assumed by the lead on gate X's proposal: the precision of (a) and (b) in the plan's row. "
                                         "Used where the wire is held to the field solve",
              "field_solve_settled_within_percent": "gate X's: the gate solves at two refinements and refuses a figure that moves by "
                                                    "more than this between them (the gate's pair: 0.65 percent in its kept runs)",
              "field_solve_selfcheck_within_percent": "gate X's: a plate the stack gives by hand and a round wire with an exact "
                                                      "answer, solved before the figure is used (0.66 and 0.03 percent in the gate's kept runs)",
              "doubled_ratio_within_percent": "the plan's control (a copy of the extraction file with its capacitances doubled must "
                                              "fail), with a factor drawn for each kind of capacitance figure in each run (five "
                                              "kinds; 2.25 to 6.00 in whole hundredths, any two in a ratio of at least 5/4) in "
                                              "place of 2, and for the side structure a second copy with the sideoverlap kind at 1 "
                                              "[the lead's decisions of 2026-12-10 after verifiers WX, WX2 and WX3; the range and "
                                              "the ratio are gate X's writer's in place of the lead's 1.50 to 4.00, kept after the "
                                              "margins of the wrong flows were computed over the draws; the owner's to overrule]: "
                                              "every structure is extracted again with the copies; the plate per area must move by "
                                              "the overlap kind's factor, the side's top-to-bottom capacitance in the first copy "
                                              "over the second by the sideoverlap kind's, the Metal1 square to the substrate per "
                                              "area by the area kind's, the pair's coupling by the sidewall kind's, and each wire's "
                                              "capacitance by the ratio the kit's file's own area and perimeter terms give, each "
                                              "within this; the long wire's resistance must stay within this of unchanged. The "
                                              "plate is no longer held to miss (a) on the copy: that check could not fail (verifier "
                                              "WX3) and was taken out. Not held by the wire lines: a flow that moves wires by the "
                                              "perimeter kind's factor alone meets them at every draw (the writer's report) and, if it "
                                              "answers the squares, the side, the plate and the pair as it should, meets every other "
                                              "line too: no line of this gate catches it (the verifier WX6's arithmetic over 100000 "
                                              "draws a kit, not yet repeated by the writer; until 2026-12-10 this file said the "
                                              "square and the side catch it, which holds only for a flow that moves the squares by "
                                              "that factor as well). That the two copies' ratio is the sideoverlap "
                                              "kind's factor rests on the extractor's behaviour at seven probed seeds, not on a "
                                              "reading of its source"},
        "F1": {
            "schematic_line_ghz": "computed from one chip's ratio of silicon to simulation, read once (FINDINGS 38; see 'margin_d13')",
            "interpolators_per_phase": plan, "phase_spacing_turn_pp": allot, "phase_spacing_ps_pp_at_ghz": allot,
            "covers_band_at_fast_corner_ghz": plan, "reported_lines_ghz": "as schematic_line_ghz; reported, no pass",
        },
        "F2": {
            "smallest_input_mv_pp": allot + "; what it is (the eye at the sampling instant at the link's error ratio) is "
                                    + LEAD_1210 % 6,
            "resolve_within_ps": plan + ": half a lane clock period at 1.5 GHz",
            "offset_three_sigma_inside_mv": "one design's trim range, confirmed (FINDINGS 27); that three sigma must lie inside it is the lead's reading",
            "metastability_error_ratio": allot + ": a tenth of the bit error ratio",
            "metastability_final_input_max_mv": "computed from metastability_error_ratio, the contract of smallest_input_mv_pp and "
                                                "the allotted noise scale sampler_input_noise_mv_rms_max (the lead's assumption, "
                                                "set large on purpose; the link model owes a bound on it); the conversion is "
                                                + LEAD_1210 % 7,
            "input_passes_ghz": plan,
            "common_mode_tone_line": "read, confirmed: " + PCIE + ", Table 8-10 note 8 (page 1380), on the width and "
                                     "height rows at every rate; a line by " + LEAD_FOURTH % "A5" + ". The gate's writer "
                                     "must apply a 150 mVpp sinusoid at 120 MHz to both inputs together (common mode), with "
                                     "the differential input at the rate's stressed-eye height, and show every F2 line met "
                                     "with it on; the tone's phase against the sampling clock swept or argued worst",
        },
        "F3": f3_rests_on,
        "F4": {
            "rotator_bits": plan + " and D6", "band_ghz": plan + " and D6", "dividers": plan + " and D6",
            "phase_spacing_ui_pp_at_each_divider": allot, "phase_spacing_ps_pp_at_fastest_rate": allot,
            "nonlinearity_turn_pp": allot, "steps": plan, "runt_pulses": plan,
        },
    }
    for key in ("ring_adjacent_edge_random_ps_rms_line", "ring_adjacent_edge_report"):
        pass_lines["F1"][key] = pass_lines["F3"].pop(key)
        rests_on["F1"][key] = rests_on["F3"].pop(key)
    pass_lines["F1"]["ring_adjacent_edge_note"] = pass_lines["F3"].pop("ring_adjacent_edge_note")
    for parcel, keys in sorted(INFERENCE_KEYS.items()):
        for key in keys:
            if INFERENCE_MARK not in rests_on[parcel][key]:
                rests_on[parcel][key] = rests_on[parcel][key] + "; " + INFERENCE_MARK
    for parcel, held in pass_lines.items():
        named = set(k for k in held if k != "about" and not k.endswith("_note"))
        if named != set(rests_on[parcel]):
            raise SystemExit("pass lines of %s and what they rest on do not match: %s" % (parcel, sorted(named ^ set(rests_on[parcel]))))
        held["rests_on"] = rests_on[parcel]

    out = {
        "about": "Written by spec/budget.py. Do not edit: change the script and run it. Every pass line in round 1 is here.",
        "frame": {"n_interleave": N_INTERLEAVE, "dividers": DIVIDERS, "band_ghz": BAND_GHZ,
                  "rotator_bits": ROTATOR_BITS, "bit_error_ratio": BER, "q": r(q)},
        "read": READ,
        "allotments": dict(ALLOT, note=ALLOT_NOTE, standing="allotted"),
        "assumed": ASSUMED,
        "margin_d13": margin,
        "spread": SPREAD,
        "rates": out_rates,
        "receive_closure_note": "The receive closure above is not changed by the transmit budget (the lead's decision 5 of "
                                "2026-12-10): a receiver is held to the protocol's own test stimulus, which already stands for "
                                "a compliant transmitter and channel. own_link_report shows our own transmitter into our own "
                                "receiver with no channel, as a report with no line.",
        "own_link_report": own_link,
        "protocol_tx_limits": {
            "about": "The protocols' own transmit limits, by protocol and rate (Gb/s), each with where it is in the "
                     "specification, its standing, where it is measured, what it includes and what it leaves out (the "
                     "lead's decisions of 2026-12-10, third and fourth rounds). The script holds the budget to each binding limit, by "
                     "name, and stops if one is not met; 'checks' gives each with its room. 'reported' holds USB's entry, "
                     "against which nothing is bound, with ours reported against its figures at the pad.",
            "data_dependent_inference": {"words": DD_INFERENCE, "standing": "assumed",
                                         "standing_note": "an inference by three readers from the method, not the text's "
                                                          "statement; 'confirmed' would overstate it"},
            "limits": PROTOCOL_TX_LIMITS,
            "checks": protocol_results,
            "reported": PROTOCOL_TX_REPORTED,
            "usb_against_ours": tx_reports["usb"],
            "pcie_other_figures": PCIE_OTHER,
            "pcie_levels_db": PCIE_LEVELS_DB,
        },
        "receive_side_report": receive_side,
        "limits_of_this_budget": LIMITS,
        "loop_bandwidth_question": loop_question,
        "pad_model": pad_model,
        "channel": dict(ASSUMED["channel_loss_db_at_half_rate"], standing="assumed"),
        "stand_ins": {
            "interpolator_load": dict(ASSUMED["interpolator_load_in_ring_stage_inputs"], standing="assumed"),
            "ideal_phase_source": dict(ASSUMED["ideal_phase_source"], standing="assumed"),
        },
        "pass_lines": pass_lines,
    }
    with io.open(os.path.join(HERE, "standings.json"), encoding="utf-8") as f:
        words = json.load(f)["words"]

    def walk(node, where):
        if isinstance(node, dict):
            if "standing" in node and node["standing"] not in words:
                raise SystemExit("%s: the standing %r is not a word of spec/standings.json" % (where, node["standing"]))
            for key, val in node.items():
                walk(val, "%s.%s" % (where, key))
    walk(out, "targets")
    return out


def text():
    return json.dumps(build(), indent=2, sort_keys=True) + "\n"


def main(argv):
    new = text()
    if "--check" in argv:
        if not os.path.isfile(TARGETS):
            print("spec/targets.json is missing; run spec/budget.py")
            return 1
        with io.open(TARGETS, encoding="utf-8", newline="") as f:
            old = f.read()
        if old != new:
            print("spec/targets.json is not what spec/budget.py writes; run the script and commit both")
            return 1
        print("spec/targets.json matches spec/budget.py")
        return 0
    with io.open(TARGETS, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)
    b = json.loads(new)
    print("wrote spec/targets.json")
    print("rate      incoming  receiver(bounded)  random at 1e-12  used   left   [standing of what arrives]")
    for key in sorted(b["rates"], key=lambda k: b["rates"][k]["line_rate_gbps"]):
        e = b["rates"][key]
        inc = e["by_protocol"][e["left_set_by"]]["incoming"]
        print("%6.3f    %6.3f    %6.3f             %6.3f           %5.3f  %5.3f  [%s, set by %s]" % (
            e["line_rate_gbps"], inc["bounded_ui"], e["receiver"]["bounded_total_ui"],
            e["random_total_ui_at_ber"], e["used_ui"], e["left_ui"], inc["standing"], e["left_set_by"]))
    f3 = b["pass_lines"]["F3"]
    pt = b["protocol_tx_limits"]
    print("")
    print("transmit (F3): the plan's tx_bounded_ui_pp %.3f = edge band + the stage's data-dependent closure; "
          "simulated line = 1 - pad loss - %.3f" % (f3["tx_bounded_ui_pp"], f3["tx_bounded_ui_pp"]))
    for g in sorted(f3["edge_band_ui_pp"], key=float):
        print("  %s Gb/s: band %.4f; stage data-dependent %.4f; stage uncorrelated line %s (set by %s; allotted %.4f)" % (
            g, f3["edge_band_ui_pp"][g], f3["tx_stage_data_dependent_ui_pp"][g],
            "%.4f" % f3["tx_stage_uncorrelated_ui_pp_line"][g] if g in f3["tx_stage_uncorrelated_ui_pp_line"] else "-",
            f3["tx_stage_uncorrelated_binds"].get(g, "-"), f3["tx_stage_uncorrelated_ui_pp_allotted"]))
        for k, v in sorted(f3["tx_stage_uncorrelated_leaves_ui"].get(g, {}).items()):
            print("      leaves %-40s %.4f UI" % (k, v))
    print("  " + f3["eye_with_shift_counted_head"])
    for g, v in sorted(b["pass_lines"]["F1"]["ring_adjacent_edge_report"].items()):
        print("  ring (F1) at %s Gb/s: adjacent-edge random at most %.3f ps RMS (assumed %.1f; nothing left for the stage "
              "at %.3f)" % (g, v["line_ps_rms"], v["assumed_ps_rms"], v["nothing_left_for_the_stage_ps_rms"]))
    for g, s in sorted(f3["tx_stage_uncorrelated_sensitivity_ui_pp"].items()):
        print("  REPORT stage's uncorrelated line at %s Gb/s with the adjacent-edge random at %s" % (
            g, ", ".join("%s: %.4f UI" % kv for kv in sorted(s.items()))))
    print("rate   de-emph  C a side   pad loss  edge band  stage dd  simulated")
    for g in TX_RATES_GBPS:
        for db in TX_DEEMPHASIS_DB:
            for c in f3["capacitance_pf"]:
                e = f3["pad_loss_and_band_by_case"]["%g" % g]["%.1f dB" % db]["%.3f pF" % c]
                print("%4g   %4.1f dB  %.3f pF   %.4f    %.4f     %.4f    %.4f" % (
                    g, db, c, e["pad_loss_ui"], e["edge_band_ui"], e["stage_data_dependent_ui"], e["eye_width_min_ui_simulated"]))
    for g, w in sorted(f3["eye_with_shift_counted_report"].items()):
        print("  REPORT %s Gb/s, shift counted: %s" % (g, w["note"]))
        for k, v in sorted(w["cases"].items()):
            print("      %-20s loss %.4f  eye %.4f  %s" % (k, v["pad_loss_ui"], v["eye_at_ber_with_shift_ui"], "  ".join(
                "%s %.4f/%.4f%s" % (kind.replace("_max_ps", ""), c["ours_ui"], c["line_ui"], "" if c["met"] else " FAIL")
                for kind, c in sorted(v.items()) if isinstance(c, dict))))
    print("")
    print("protocol limits (each checked by name; room = how far inside the limit)")
    for proto, by_rate in sorted(pt["checks"].items()):
        for key, res in sorted(by_rate.items()):
            for kind, c in sorted(res.items()):
                if c.get("report"):
                    print("  %s %s Gb/s %-34s REPORT  %s" % (proto, key, kind, c["note"]))
                else:
                    print("  %s %s Gb/s %-34s %-6g ps: %s = %.4f against %.4f UI, room %+.4f UI (%+.2f ps)%s" % (
                        proto, key, kind, c["limit_ps"], c["how"], c["ours_ui"], c["line_ui"], c["room_ui"], c["room_ps"],
                        "  NOTHING TO SPARE" if c["nothing_to_spare"] else ""))
    u = pt["usb_against_ours"]
    print("  USB 5 Gb/s: nothing bound; ours against its informative figures at the pad:")
    for way in ("shift_left_out", "shift_counted", "shift_counted_at_4_0_db"):
        print("      %s: %s" % (way, ", ".join("%s %s %s %s" % (k, v["ours"], ">=" if k.startswith(("eye", "min")) else "<=",
                                                             v["figure"]) + ("" if v["meets"] else " MISSED")
                                             for k, v in sorted(u[way].items()))))
    print("      " + u["missed_on_the_allotments_worst_case"]["note"])
    print("")
    for key, v in sorted(b["receive_side_report"]["per_rate_and_protocol"].items()):
        print("receive side at %s Gb/s, per protocol: %s; left set by %s" % (key, ", ".join(
            "%s used %.4f left %.4f [%s]" % (k, x["used_ui"], x["left_ui"], x["standing"])
            for k, x in sorted(v.items()) if isinstance(x, dict)), v["left_set_by"]))
    for k, v in sorted(b["receive_side_report"]["pcie_5g_readings"].items()):
        print("  PCI Express 5 Gb/s reading %s: used %.4f, left %.4f" % (k, v["used_ui"], v["left_ui"]))
    print("  " + b["receive_side_report"]["ssc_residual_5g"]["note"])
    for key, v in sorted(b["loop_bandwidth_question"]["by_rate"].items()):
        print("loop question at %s Gb/s: spec corner %g MHz, our loop %g MHz, largest ratio %.3f; %s" % (
            key, v["spec_corner_mhz"], v["our_loop_mhz"], v["largest_ratio"],
            ", ".join("%s x%.3f" % (f, t["ratio"]) for f, t in sorted(v["tones"].items(), key=lambda kv: float(kv[0].split()[0])))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
