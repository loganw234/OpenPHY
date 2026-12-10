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
"""
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGETS = os.path.join(HERE, "targets.json")
RATES = os.path.join(HERE, "rates.json")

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
    "pcie_5g_low_frequency_jitter_ps_rms": {"value": 3.0, "standing": "read once", "source": "FINDINGS 2.4"},
    "transmit_swing_v": {"range": [0.8, 1.2], "standing": "confirmed", "source": "FINDINGS table 2.3; PCI Express and USB, differential peak to peak"},
    "deemphasis_db": {
        "pcie_2g5": [3.0, 3.5, 4.0],
        "pcie_5g0": [6.0],
        "displayport": [0.0, 3.5, 6.0, 9.5],
        "standing": "confirmed",
        "standing_note": "except the 6 dB at 5 GT/s, which was read once",
        "source": "FINDINGS table 2.3 and 2.4",
    },
    "displayport_levels_mv": {"value": [400, 600, 800, 1200], "standing": "confirmed", "source": "FINDINGS table 2.3"},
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
    "tx_bounded_ui_pp": 0.100,                # phase spacing, duty cycle and pad settling together (F3)
    "tx_duty_cycle_ui_pp": 0.020,             # the duty-cycle error F3 applies; inside tx_bounded_ui_pp
    "tx_random_ui_rms": 0.010,                # the transmit clock (round 2's loop; F1's ring inside it)
    "tx_eye_height_keep": 0.90,               # of the de-emphasised level, after the pad network (F3)
    # Sampler.
    "sampler_smallest_input_mv_pp": 50.0,     # differential, at the sampler's input (F2)
    "sampler_metastability_share_of_ber": 0.1,
}
ALLOT_NOTE = ("Every figure here is the lead's proposal. None is measured. Parcels M, F1, F2, F3 and F4 "
              "each report what they reach against their line, and a change here is a seam commit.")

# ---------------------------------------------------------------- assumptions

ASSUMED = {
    "incoming_where_unread_ui": {
        "value": 0.52,
        "why": "No receiver jitter figure was read for PCI Express, DisplayPort or 1000BASE-X. The largest "
               "figure read for any protocol (SATA at 6 Gb/s) stands in until a standard is read.",
    },
    "protection_capacitance_pf": {
        "value": 0.25,
        "why": "PLAN D16. IHP's bond-pad model is empty (FINDINGS 35). About twice the 0.13 pF of the one "
               "design read that reached 6.25 Gb/s without an inductor.",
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
        "why": "F4's input until F1's ring exists: exact spacing, edges of a tenth of the period.",
    },
}


def r(x, n=4):
    return round(x, n)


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
        incoming = {"bounded_ui": 0.0, "random_ui_rms": 0.0}
        if "USB" in protos:
            # The one case read in two parts. It is the binding one for 5 Gb/s.
            incoming = {
                "bounded_ui": READ["usb_rx_sinusoidal_jitter_ps"]["value"] / ui_ps,
                "random_ui_rms": READ["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps,
                "standing": "confirmed",
                "source": "USB receiver test (FINDINGS table 2.3); its random part is applied here at %g, not the 1e-10 it was stated at" % BER,
                "note": "Intersymbol interference from the test channel was not read; it must fit in left_ui. "
                        "No receiver figure was read for PCI Express at this rate; USB's stands for both.",
            }
        elif protos == ["SATA"]:
            incoming = {"bounded_ui": READ["sata_total_jitter_ui"]["%.1f" % gbps], "random_ui_rms": 0.0,
                        "standing": "read once", "source": "SATA total jitter (FINDINGS 2.4), taken whole as bounded"}
        elif protos == ["XAUI"]:
            incoming = {"bounded_ui": READ["xaui_total_jitter_ui"]["value"], "random_ui_rms": 0.0,
                        "standing": "read once", "source": "XAUI (FINDINGS 2.4), taken whole as bounded"}
        else:
            incoming = {"bounded_ui": ASSUMED["incoming_where_unread_ui"]["value"], "random_ui_rms": 0.0,
                        "standing": "assumed", "source": ASSUMED["incoming_where_unread_ui"]["why"]}

        random_total = 2.0 * q * math.hypot(rx_random, incoming["random_ui_rms"])
        used = incoming["bounded_ui"] + bounded + random_total
        left = 1.0 - used
        if left < 0:
            raise SystemExit("budget does not close at %s Gb/s: %.3f UI used" % (gbps, used))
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

    swing_min = READ["transmit_swing_v"]["range"][0]
    tx_width = 1.0 - (ALLOT["tx_bounded_ui_pp"] + 2.0 * q * ALLOT["tx_random_ui_rms"])
    # The D=1 figure. F3 applies it at both of its rates, which overstates it at 2.5 Gb/s (D=2).
    spacing = ALLOT["phase_spacing_ring_turn_pp"] * N_INTERLEAVE + ALLOT["phase_spacing_rotator_ui_pp"]
    if spacing + ALLOT["tx_duty_cycle_ui_pp"] > ALLOT["tx_bounded_ui_pp"]:
        raise SystemExit("the errors F3 applies are larger than the transmit side's bounded allotment")
    output_stage = {
        "about": "F3's lines. Height is the de-emphasised level at the smallest swing read, times what the pad network may keep.",
        "eye_width_min_ui_simulated": r(1.0 - ALLOT["tx_bounded_ui_pp"]),
        "eye_width_at_ber_ui": r(tx_width),
        "eye_width_note": "A simulation shows only the bounded part, so the line a simulated eye is held to is 1 UI less the bounded "
                          "allotment, with the phase-spacing and duty-cycle errors below applied. The width at the claim's bit error "
                          "ratio takes the random allotment off as well; it is computed, not simulated.",
        "applied_duty_cycle_ui_pp": ALLOT["tx_duty_cycle_ui_pp"],
        "transmit_clock_random_ps_rms_at_5g": r(ALLOT["tx_random_ui_rms"] * 200.0, 2),
        "transmit_clock_note": "PCI Express at 5 GT/s limits low-frequency jitter to %.1f ps RMS (read once, FINDINGS 2.4). "
                               "The allotment is inside it." % READ["pcie_5g_low_frequency_jitter_ps_rms"]["value"],
        "eye_height_min_mv": {
            "%.1f dB" % de: r(1000.0 * swing_min * 10 ** (-de / 20.0) * ALLOT["tx_eye_height_keep"], 1)
            for de in (3.5, 6.0)
        },
        "rates_gbps": [2.5, 5.0],
        "deemphasis_db": [3.5, 6.0],
        "applied_phase_spacing_ui_pp": r(spacing),
        "swing_min_v_reported_against": swing_min,
    }

    top_clock_ghz = 1.5      # PLAN F2 row: the lane clock at 6 Gb/s
    sampler = {
        "about": "F2's lines.",
        "smallest_input_mv_pp": ALLOT["sampler_smallest_input_mv_pp"],
        "resolve_within_ps": r(0.5 * 1000.0 / top_clock_ghz, 1),
        "resolve_note": "half a lane clock period at 1.5 GHz",
        "offset_three_sigma_inside_mv": READ["sampler_offset_trim_mv"]["value"],
        "offset_note": "The trim range is the one read (FINDINGS 27). That three sigma of the spread must lie inside it is the lead's reading of 'inside the trim range'.",
        "metastability_error_ratio": BER * ALLOT["sampler_metastability_share_of_ber"],
        "input_passes_ghz": 3.0,
    }

    pad_hi = READ["pad_capacitance_pf"]["range"][1] + ASSUMED["protection_capacitance_pf"]["value"]
    pad_lo = READ["pad_capacitance_pf"]["range"][0] + ASSUMED["protection_capacitance_pf"]["value"]
    pad_model = {
        "about": "PLAN D16. F3 must pass at the top of the capacitance range and reports the bottom.",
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
        "D": {"codes": 268, "disparities": 2},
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
                                   "the gate fails and the lead decides, in the ledger; this is that decision. By PLAN section 9 a "
                                   "kit whose SPICE check does not pass for a reason the lead cannot name is not yet shown to be "
                                   "described well enough to choose from: that holds for this kit. (ihp-sg13g2, named here until "
                                   "2026-12-10, is no longer: the cause of its chain's 15.5 to 16.9 percent was found, and it is "
                                   "held at its table's grid points, spice_against_by_kit.)"},
        "D": {"codes": plan + ": 256 data and 12 control code words", "disparities": plan},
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
                                              "fail); the plate must also move by 2 within this, which shows the flow used the copy"},
        "F1": {
            "schematic_line_ghz": "computed from one chip's ratio of silicon to simulation, read once (FINDINGS 38; see 'margin_d13')",
            "interpolators_per_phase": plan, "phase_spacing_turn_pp": allot, "phase_spacing_ps_pp_at_ghz": allot,
            "covers_band_at_fast_corner_ghz": plan, "reported_lines_ghz": "as schematic_line_ghz; reported, no pass",
        },
        "F2": {
            "smallest_input_mv_pp": allot, "resolve_within_ps": plan + ": half a lane clock period at 1.5 GHz",
            "offset_three_sigma_inside_mv": "one design's trim range, confirmed (FINDINGS 27); that three sigma must lie inside it is the lead's reading",
            "metastability_error_ratio": allot + ": a tenth of the bit error ratio", "input_passes_ghz": plan,
        },
        "F3": {
            "eye_width_min_ui_simulated": allot, "eye_width_at_ber_ui": allot + "; computed, not simulated",
            "applied_duty_cycle_ui_pp": allot, "transmit_clock_random_ps_rms_at_5g": allot,
            "eye_height_min_mv": "the smallest swing read (confirmed, FINDINGS table 2.3), de-emphasised, times an allotted share of 0.9",
            "rates_gbps": plan, "deemphasis_db": plan, "applied_phase_spacing_ui_pp": allot,
            "swing_min_v_reported_against": "read, confirmed (FINDINGS table 2.3); reported, no pass",
        },
        "F4": {
            "rotator_bits": plan + " and D6", "band_ghz": plan + " and D6", "dividers": plan + " and D6",
            "phase_spacing_ui_pp_at_each_divider": allot, "phase_spacing_ps_pp_at_fastest_rate": allot,
            "nonlinearity_turn_pp": allot, "steps": plan, "runt_pulses": plan,
        },
    }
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
        print("%6.3f    %6.3f    %6.3f             %6.3f           %5.3f  %5.3f  [%s]" % (
            e["line_rate_gbps"], e["incoming"]["bounded_ui"], e["receiver"]["bounded_total_ui"],
            e["random_total_ui_at_ber"], e["used_ui"], e["left_ui"], e["incoming"]["standing"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
