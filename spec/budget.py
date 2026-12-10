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
    "pcie_5g_deemphasis_tolerance_db": {
        "value": 0.5,
        "levels_db": {"3.5": [3.0, 4.0], "6.0": [5.5, 6.5]},
        "standing": "confirmed",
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
    "tx_bounded_ui_pp": 0.100,                # the clock edge band and the output stage's own closure together (F3),
                                              # the de-emphasis's own shift of the crossings through the pad left out
                                              # (as PCI Express measures at 5.0 GT/s). The plan's figure, now a ceiling:
                                              # each rate's figure is worked out in pass_lines.F3 (at most this)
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
              "tx_bounded_ui_pp here is the plan's 0.100, a ceiling: each rate's figure is the smaller of it and what "
              "each protocol limit read for the rate leaves, worked out in pass_lines.F3. The output stage's own share "
              "(tx_stage_ui_pp) is not here: it is what the rate's tx_bounded_ui_pp leaves after its clock edge band.")

DUTY_NOTE = ("tx_duty_cycle_ui_pp is a range: any clock's high time lies within 0.020 UI of half its period (0.010 "
             "either way). So every rising and falling edge that bounds a bit lies in a band of the rate's phase "
             "spacing plus this range (edge_band_ui_pp), whichever way a stage forms its windows. A gate that applies "
             "clock errors applies them to the edges, inside that band, and never adds them to a result. No gate yet "
             "holds the duty range: the output stage's gate draft applied +-0.020, which is twice it.")

# The protocols' own transmit limits, entered by the lead's decision 3 of 2026-12-10 (second round), as read by the
# research RT and checked by its verifier VRT against the saved documents: protocol -> rate ("%g" Gb/s) -> entry.
# The kinds of limit the script knows; each is checked by name (or reported) in transmit().
LIMIT_KINDS = {
    "eye_width_min_ui": "eye width at the error ratio, at least (UI)",
    "deterministic_jitter_max_ui": "deterministic jitter above 1.5 MHz, at most (UI)",
    "smallest_pulse_min_ui": "smallest pulse, at least (UI)",
    "low_frequency_jitter_max_ps_rms": "random jitter from 10 kHz to 1.5 MHz, at most (ps RMS)",
    "median_to_max_jitter_max_ui": "median-to-maximum jitter, at most (UI)",
}
ENTRY_KEYS = {"limits", "source", "standing", "standing_note", "measured_at", "includes", "leaves_out",
              "deemphasis_shift_left_out", "deemphasis_shift_standing", "level_note"}
OPTIONAL_ENTRY_KEYS = {"standing_note", "deemphasis_shift_standing", "level_note"}
# whether the protocol's measurement leaves the de-emphasis's shift of the crossings out, as read
SHIFT_READ = ("read", "not read")
SHIFT_STANDING_5G = (
    "for the eye width and for the smallest pulse, two publishers, each of the specification's own tables or method: the "
    "IDT datasheet's note 10 on its copy of the Base 2.1 table (seen in the saved page by two verifiers), and a LeCroy "
    "operator's manual for its PCI Express 2.0 package, Revision A, February 2008, which cites Base 2.0 (read in a text "
    "extraction of the PDF by the researcher, a verifier and the lead; the page image was not seen); for the "
    "deterministic jitter above 1.5 MHz, those two and a Tektronix methods document that quotes a draft's note requiring "
    "it while saying its own tool does not do it. Nothing read contradicts it; nothing read says it for 2.5 GT/s; the "
    "specification itself was not read")
PCIE_SOURCES = ("Two publishers' documents that quote the PCI Express Base specification's transmitter table: an IDT "
                "datasheet's Table 19 (with its notes) and a Tektronix test guide's Table 2. The specification itself was "
                "not read. Read by research RT, checked by its verifier VRT against the saved documents (2026-12-10)")
PROTOCOL_TX_LIMITS = {
    "PCI Express": {
        "5": {
            "limits": {"eye_width_min_ui": 0.75, "deterministic_jitter_max_ui": 0.15, "smallest_pulse_min_ui": 0.9,
                       "low_frequency_jitter_max_ps_rms": 3.0},
            "source": PCIE_SOURCES + " (the low-frequency figure also in a TI datasheet)",
            "standing": "confirmed",
            "standing_note": "two publishers of one specification's tables, not the specification",
            "measured_at": "the transmitter's pins, into the compliance load (de-embedded to the pins). The smallest pulse: "
                           "the smallest lone pulse seen in a capture of 1e6 UI of the compliance pattern, not carried to an "
                           "error ratio (the researcher's second answer, checked)",
            "includes": "random jitter, at 1e-12, in the eye width. In the smallest pulse, the random part of a lone pulse's "
                        "width: the lead's reading of 'the smallest pulse seen in a capture of 1e6 UI', not a document's "
                        "statement; the limit's row in the IDT table says nothing about random jitter either way",
            "deemphasis_shift_left_out": "read",
            "deemphasis_shift_standing": SHIFT_STANDING_5G,
            "leaves_out": "spread-spectrum and reference-clock jitter; and the de-emphasis's own timing jitter, removed by "
                          "an additional high-pass function before the eye width, the deterministic jitter and the "
                          "smallest pulse are figured",
            "level_note": "Both levels are specified at 5.0 GT/s (five publishers: PLX, IDT, Agilent, Tektronix, LeCroy), "
                          "each with a tolerance of 0.5 dB; the link partner's bit selects, and -6 dB is selected when that "
                          "bit is 0 (one publisher, a PLX erratum); what a link uses when no bit is sent was not read. So a "
                          "transmitter cannot offer one level only, and both stay held.",
        },
        "2.5": {
            "limits": {"eye_width_min_ui": 0.75, "median_to_max_jitter_max_ui": 0.125},
            "source": PCIE_SOURCES,
            "standing": "confirmed",
            "standing_note": "two publishers of one specification's tables, not the specification",
            "measured_at": "the transmitter's pins, into the compliance load",
            "includes": "random jitter, at 1e-12, in the eye width",
            "deemphasis_shift_left_out": "not read",
            "leaves_out": "spread-spectrum and reference-clock jitter. Whether the de-emphasis's shift of the crossings "
                          "is inside the eye at this rate: not read",
        },
    },
}
PROTOCOL_TX_NOT_BINDING = {
    "USB": {
        "5": "No entry that binds. The limits read (total jitter at most 0.66 UI and deterministic jitter at most 0.43 UI, "
             "at 1e-12) are at the far end of a reference channel after a reference equaliser, not at the transmitter, "
             "and the specification was not read (its download asks for an agreement). A datasheet the research found "
             "is marked confidential and nothing from it is used.",
    },
}
SENSITIVITY_ADJACENT_PS = (0.3, 1.0)   # the report of the stage's share at other adjacent-edge figures
PULSE_TOLERANCE_UI = 1e-9      # a limit met with nothing to spare: equal within this is met (the float's tolerance)

LEAD_1210 = ("the lead's decision %d of 2026-12-10, made after the study's (BQ) figures and its verifier's (VBQ) "
             "were seen (post-hoc; the owner's to overrule)")
LEAD_1210_SECOND = (
    "the lead's decisions of 2026-12-10 (the owner's to overrule), made after a study and its verifier showed that an "
    "ideal source could not meet 0.9 UI at 5 Gb/s once the pad was counted (it loses %.4f UI to the pad at 6 dB and "
    "%.3f pF), after the pad's loss was measured to be nothing without de-emphasis (at most %.4f UI in all six cases "
    "of 0.364, 0.484 and 1.016 pF at both rates), and after the output-stage stub's own cost at 2.5 Gb/s (0.0285 to "
    "0.0352 UI) was seen: the plan's 0.100 is kept as a ceiling, and each rate's tx_bounded_ui_pp is the smaller of it "
    "and what each protocol limit read for the rate leaves (%s); the stage's share is what that leaves after the clock "
    "edge band (%.4f UI at 5 Gb/s, %.4f at 2.5). The order of events: at 05:04 the lead set the stage's share at 5 Gb/s "
    "to 0.030 UI, what the 0.100 leaves after the band and what the smallest-pulse limit was then taken to leave, before "
    "the researcher's answer on how the smallest pulse is measured (the smallest lone pulse in a capture of 1e6 UI, with "
    "random jitter not taken out); corrected between 05:08 and 05:11 the same morning, after it, to %.4f, with the pulse's random part counted as "
    "pulse_capture_sigmas times tx_adjacent_edge_random_ps_rms. The simulated line is allowed the de-emphasis's shift on "
    "top because the protocol's own measurement at 5.0 GT/s, as read, leaves it out (%s)")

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
    "tx_adjacent_edge_random_ps_rms": {
        "value": 0.5,
        "standing": "assumed",
        "what": "The RMS of the random part of one lone pulse's width: the edge that opens a bit against the edge that "
                "closes it. The same in ps at both rates (0.0025 UI at 5 Gb/s, 0.00125 at 2.5).",
        "why": "the lead's estimate, nothing measured: a ring near 1.25 GHz with a phase noise near -95 dBc/Hz at 1 MHz "
               "gathers about 0.2 ps over 200 ps, and two clock paths of a few gates add a few tenths each; the absolute "
               "allotment (tx_random_ui_rms) is mostly slow and common to neighbouring edges. Parcel F1 is to measure it.",
    },
    "pulse_capture_sigmas": {
        "value": 5.0,
        "standing": "assumed",
        "why": "a capture of 1e6 UI of the compliance pattern holds at most about 5e5 lone pulses; the smallest of 5e5 "
               "draws from a normal spread is expected near 4.6 sigma; 5 is used (the lead's choice)",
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


# ---------------------------------------------------------------- the transmitter (F3)

TX_RATES_GBPS = [2.5, 5.0]          # PLAN F3 row: the first version's rates
TX_DEEMPHASIS_DB = [3.5, 6.0]       # PLAN F3 row

def with_protocols(rates):
    """Line rate in Gb/s -> the protocols spec/rates.json serves at it."""
    return {x["line_rate_gbps"]: list(x["protocols"]) for x in rates}


def _rate_of(where, key, proto, protos_at):
    try:
        gbps = float(key)
    except (TypeError, ValueError):
        raise SystemExit("%s: the rate is not a number" % where)
    if gbps not in TX_RATES_GBPS:
        raise SystemExit("%s: not a rate the output stage is held at (%s)" % (where, TX_RATES_GBPS))
    if proto not in protos_at.get(gbps, []):
        raise SystemExit("%s: spec/rates.json does not serve %s at that rate" % (where, proto))
    return gbps


def check_protocol_table(protos_at):
    for proto, by_rate in PROTOCOL_TX_LIMITS.items():
        if not isinstance(by_rate, dict):
            raise SystemExit("protocol_tx_limits: %s's entry must be a table keyed by rate" % proto)
        for key, e in by_rate.items():
            where = "protocol_tx_limits: %s at %s Gb/s" % (proto, key)
            _rate_of(where, key, proto, protos_at)
            if not isinstance(e, dict) or not ENTRY_KEYS - OPTIONAL_ENTRY_KEYS <= set(e) <= ENTRY_KEYS:
                raise SystemExit("%s: an entry is limits, source, standing, measured_at, includes, leaves_out and "
                                 "deemphasis_shift_left_out (and a standing_note, a deemphasis_shift_standing and a "
                                 "level_note), nothing else" % where)
            words = ["source", "measured_at", "includes", "leaves_out"] + sorted(OPTIONAL_ENTRY_KEYS & set(e))
            for word in words:
                if not isinstance(e[word], str) or not e[word].strip():
                    raise SystemExit("%s: '%s' must be given in words" % (where, word))
            if e["deemphasis_shift_left_out"] not in SHIFT_READ:
                raise SystemExit("%s: deemphasis_shift_left_out must be one of %s" % (where, list(SHIFT_READ)))
            if (e["deemphasis_shift_left_out"] == "read") != ("deemphasis_shift_standing" in e):
                raise SystemExit("%s: a deemphasis_shift_standing is given exactly when the shift is read to be left out" % where)
            if not isinstance(e["limits"], dict) or not e["limits"]:
                raise SystemExit("%s: an entry holds at least one limit" % where)
            for kind, v in e["limits"].items():
                if kind not in LIMIT_KINDS:
                    raise SystemExit("%s: '%s' is not a kind of limit the script knows (%s)" % (where, kind, sorted(LIMIT_KINDS)))
                top = float("inf") if kind.endswith("_ps_rms") else 1.0
                if not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 < v <= top:
                    raise SystemExit("%s: %s must be a positive number%s, not %r" % (
                        where, kind, "" if top == float("inf") else " of UI, at most 1", v))
    for proto, by_rate in PROTOCOL_TX_NOT_BINDING.items():
        for key, words in (by_rate.items() if isinstance(by_rate, dict) else [("?", None)]):
            where = "protocol_tx_limits (not binding): %s at %s Gb/s" % (proto, key)
            _rate_of(where, key, proto, protos_at)
            if not isinstance(words, str) or not words.strip():
                raise SystemExit("%s: why it does not bind must be given in words" % where)
            if key in PROTOCOL_TX_LIMITS.get(proto, {}):
                raise SystemExit("%s: it is also entered as binding" % where)


def pulse_random_ui(g, adjacent_ps=None):
    """The random part of a lone pulse's width counted against the smallest pulse, in UI at rate g."""
    if adjacent_ps is None:
        adjacent_ps = ASSUMED["tx_adjacent_edge_random_ps_rms"]["value"]
    return ASSUMED["pulse_capture_sigmas"]["value"] * adjacent_ps * g / 1000.0


def bounded_by_rate(g, tx_random_at_ber, adjacent_ps=None):
    """What each limit read for rate g leaves for tx_bounded_ui_pp, and the smaller of the plan's 0.100 and them.

    Returns (value, what binds, {what: what it leaves})."""
    leaves = {"the plan's %.3f" % ALLOT["tx_bounded_ui_pp"]: ALLOT["tx_bounded_ui_pp"]}
    for proto in sorted(PROTOCOL_TX_LIMITS):
        e = PROTOCOL_TX_LIMITS[proto].get("%g" % g)
        if e is None:
            continue
        lim = e["limits"]
        if "eye_width_min_ui" in lim:
            leaves["%s's eye width" % proto] = 1.0 - lim["eye_width_min_ui"] - tx_random_at_ber
        if "deterministic_jitter_max_ui" in lim:
            leaves["%s's deterministic jitter" % proto] = lim["deterministic_jitter_max_ui"]
        if "smallest_pulse_min_ui" in lim:
            leaves["%s's smallest pulse" % proto] = 1.0 - lim["smallest_pulse_min_ui"] - pulse_random_ui(g, adjacent_ps)
    binds = min(sorted(leaves), key=lambda k: leaves[k])
    return leaves[binds], binds, leaves


def protocol_checks(tx_bounded, band, stage, eye_at_ber, with_pad, ui_ps, protos_at):
    """Each protocol limit at each rate held to the budget, by name; returns the checks with their room."""
    out = {}
    for proto in sorted(PROTOCOL_TX_LIMITS):
        for key, e in sorted(PROTOCOL_TX_LIMITS[proto].items()):
            g = float(key)
            lim = e["limits"]
            res = {}
            name = "protocol_tx_limits: %s at %s Gb/s" % (proto, key)
            if "eye_width_min_ui" in lim:
                v = lim["eye_width_min_ui"]
                if eye_at_ber[g] < v - PULSE_TOLERANCE_UI:
                    raise SystemExit("%s: the eye width at the error ratio, 1 - tx_bounded_ui_pp - 2 x Q x tx_random_ui_rms "
                                     "= %.4f UI, is under the limit of %.4f UI" % (name, eye_at_ber[g], v))
                lo, hi = min(with_pad[g]), max(with_pad[g])
                shift = ("that it is left out rests on these readings: " + e["deemphasis_shift_standing"] + "."
                         if e["deemphasis_shift_left_out"] == "read" else "whether it is left out at this rate has not been read.")
                res["eye_width_min_ui"] = {
                    "limit": v, "ours": r(eye_at_ber[g]), "room": r(eye_at_ber[g] - v), "met": True,
                    "with_pad_loss_report": [r(lo), r(hi)],
                    "with_pad_loss_note": "A report with no line: the eye at the error ratio with the pad's loss counted is %.4f to "
                                          "%.4f UI over the four cases. If the de-emphasis's shift were counted inside the limit, "
                                          "%s at %s Gb/s would meet %.2f at this random allotment; %s" % (
                                              lo, hi, "no case" if hi < v else ("every case" if lo >= v else "not every case"),
                                              key, v, shift)}
            if "deterministic_jitter_max_ui" in lim:
                v = lim["deterministic_jitter_max_ui"]
                if tx_bounded[g] > v + PULSE_TOLERANCE_UI:
                    raise SystemExit("%s: tx_bounded_ui_pp (%.4f UI) is over the deterministic-jitter limit of %.4f UI"
                                     % (name, tx_bounded[g], v))
                res["deterministic_jitter_max_ui"] = {"limit": v, "ours": r(tx_bounded[g]), "room": r(v - tx_bounded[g]),
                                                      "met": True}
            if "smallest_pulse_min_ui" in lim:
                v = lim["smallest_pulse_min_ui"]
                rnd = pulse_random_ui(g)
                ours = 1.0 - tx_bounded[g] - rnd
                if ours < v - PULSE_TOLERANCE_UI:
                    raise SystemExit("%s: the smallest pulse, 1 - tx_bounded_ui_pp - pulse_capture_sigmas x "
                                     "tx_adjacent_edge_random = %.6f UI, is under the limit of %.4f UI (by more than the "
                                     "tolerance of %g UI)" % (name, ours, v, PULSE_TOLERANCE_UI))
                exact = abs(ours - v) <= PULSE_TOLERANCE_UI
                res["smallest_pulse_min_ui"] = {
                    "limit": v, "ours": r(ours), "room": r(ours - v), "met": True, "tolerance_ui": PULSE_TOLERANCE_UI,
                    "random_part_ui": r(rnd, 5),
                    "note": ("Met with nothing to spare (equal within %g UI, the tolerance for the float): this limit sets "
                             "tx_bounded_ui_pp at this rate. " % PULSE_TOLERANCE_UI if exact
                             else "Met with %.4f UI to spare. " % (ours - v))
                            + "The lone pulse's random part, %g x %g ps RMS, is %.5f UI; the stage's share after the clock edge "
                              "band of %.4f UI is %.4f UI." % (ASSUMED["pulse_capture_sigmas"]["value"],
                                                               ASSUMED["tx_adjacent_edge_random_ps_rms"]["value"], rnd,
                                                               band[g], stage[g])}
            if "low_frequency_jitter_max_ps_rms" in lim:
                v = lim["low_frequency_jitter_max_ps_rms"]
                ps = ALLOT["tx_random_ui_rms"] * ui_ps[g]
                res["low_frequency_jitter_max_ps_rms"] = {
                    "limit": v, "ours_full_band": r(ps, 2), "report": True,
                    "note": "A report with no line: tx_random_ui_rms is %.2f ps RMS over the full band at %s Gb/s. How much of it "
                            "lies between 10 kHz and 1.5 MHz is not known." % (ps, key)}
            if "median_to_max_jitter_max_ui" in lim:
                res["median_to_max_jitter_max_ui"] = {
                    "limit": lim["median_to_max_jitter_max_ui"], "report": True,
                    "note": "Not checked: the budget holds no figure of this kind (a median-to-maximum spread of the "
                            "crossings); the output stage's gate can measure it."}
            out.setdefault(proto, {})[key] = res
    return out


def transmit(q, out_rates, caps, protos_at):
    """F3's block, what its figures rest on, the per-case figures, the own-link report and the protocol checks."""
    check_protocol_table(protos_at)
    duty = ALLOT["tx_duty_cycle_ui_pp"]
    tx_random_at_ber = 2.0 * q * ALLOT["tx_random_ui_rms"]
    l_nh, r_ohm = ASSUMED["bond_inductance_nh"]["value"], ASSUMED["termination_ohm"]["value"]
    by_rate = {e["line_rate_gbps"]: e for e in out_rates.values()}
    ui_ps = {g: 1000.0 / g for g in TX_RATES_GBPS}
    spacing = {g: by_rate[g]["receiver"]["phase_spacing_ui_pp"] for g in TX_RATES_GBPS}
    band = {g: spacing[g] + duty for g in TX_RATES_GBPS}
    tx_bounded, binds, leaves, stage, eye_at_ber = {}, {}, {}, {}, {}
    for g in TX_RATES_GBPS:
        tx_bounded[g], binds[g], leaves[g] = bounded_by_rate(g, tx_random_at_ber)
        stage[g] = tx_bounded[g] - band[g]
        if not stage[g] > 0:
            raise SystemExit("the clock edge band at %g Gb/s (%.4f UI) takes the whole of tx_bounded_ui_pp (%.4f UI, set by %s): "
                             "no share is left for the output stage" % (g, band[g], tx_bounded[g], binds[g]))
        eye_at_ber[g] = 1.0 - tx_bounded[g] - tx_random_at_ber
        if not eye_at_ber[g] > 0:
            raise SystemExit("the transmit eye closes at the error ratio at %g Gb/s (%.4f UI)" % (g, eye_at_ber[g]))

    # a report with no line: the stage's share where a smallest-pulse limit was read, at other adjacent-edge figures
    sensitivity = {}
    for g in TX_RATES_GBPS:
        if not any("smallest pulse" in k for k in leaves[g]):
            continue
        sensitivity["%g" % g] = {"%g ps" % ps: r(bounded_by_rate(g, tx_random_at_ber, ps)[0] - band[g])
                                 for ps in SENSITIVITY_ADJACENT_PS}

    cases, sim_lines, with_pad, worst = {}, {}, {}, {}
    for g in TX_RATES_GBPS:
        for db in TX_DEEMPHASIS_DB:
            for c in caps:
                loss = pad.pad_loss_ui(g, db, c, l_nh, r_ohm)
                sim = 1.0 - loss - tx_bounded[g]
                if not sim > 0:
                    raise SystemExit("the simulated transmit line at %g Gb/s, %.1f dB, %.3f pF is not above 0 (%.4f UI)" % (g, db, c, sim))
                cases.setdefault("%g" % g, {}).setdefault("%.1f dB" % db, {})["%.3f pF" % c] = {
                    "pad_loss_ui": r(loss), "edge_band_ui": r(band[g]), "stage_ui": r(stage[g]),
                    "eye_width_min_ui_simulated": r(sim),
                    "eye_width_at_ber_ui_without_pad_loss": r(eye_at_ber[g]),
                    "eye_width_at_ber_ui_with_pad_loss": r(sim - tx_random_at_ber)}
                sim_lines.setdefault("%g" % g, {}).setdefault("%.1f dB" % db, {})["%.3f pF" % c] = r(sim)
                with_pad.setdefault(g, []).append(sim - tx_random_at_ber)
                if g not in worst or loss > worst[g][0]:
                    worst[g] = (loss, db, c)
    checks = protocol_checks(tx_bounded, band, stage, eye_at_ber, with_pad, ui_ps, protos_at)
    tol = READ["pcie_5g_deemphasis_tolerance_db"]
    for level, (lo, hi) in tol["levels_db"].items():
        if abs((hi - lo) / 2.0 - tol["value"]) > 1e-9 or abs((hi + lo) / 2.0 - float(level)) > 1e-9:
            raise SystemExit("the de-emphasis tolerance of %g dB is not the range read at the %s dB level (%g to %g dB)"
                             % (tol["value"], level, lo, hi))

    rx_random = math.hypot(ALLOT["clock_random_ui_rms"], ALLOT["sampler_random_ui_rms"])
    own_link = {"about": "A report with no line (the lead's decision 5 of 2026-12-10): our own transmitter, at the case of "
                         "the largest pad loss, straight into our own receiver with no channel, closed as the receive "
                         "budget closes (bounded parts added, random parts in root-sum-square at the error ratio). The "
                         "de-emphasis's shift through the pad is counted here: our receiver sees it.",
                "standing": "computed"}
    for g in TX_RATES_GBPS:
        loss, db, c = worst[g]
        random_total = 2.0 * q * math.hypot(rx_random, ALLOT["tx_random_ui_rms"])
        used = loss + tx_bounded[g] + by_rate[g]["receiver"]["bounded_total_ui"] + random_total
        own_link["%g" % g] = {
            "case": "%.1f dB, %.3f pF" % (db, c),
            "transmit_bounded_ui": r(loss + tx_bounded[g]),
            "receiver_bounded_ui": by_rate[g]["receiver"]["bounded_total_ui"],
            "random_total_ui_at_ber": r(random_total),
            "used_ui": r(used),
            "left_ui": r(1.0 - used),
        }

    # the lead's measurement behind decision 1: the pad's loss with no de-emphasis, in six cases
    zero_db = [pad.pad_loss_ui(g, 0.0, c, l_nh, r_ohm) for g in TX_RATES_GBPS
               for c in (READ["pad_capacitance_pf"]["range"][0] + READ["protection_that_reached_6g25_pf"]["value"], caps[0], caps[-1])]
    top = worst[max(TX_RATES_GBPS)]
    bind_words = "; ".join("at %g Gb/s %s, %.4f UI" % (g, binds[g], tx_bounded[g]) for g in sorted(TX_RATES_GBPS, reverse=True))
    second = LEAD_1210_SECOND % (top[0], top[2], max(zero_db), bind_words, stage[5.0], stage[2.5], stage[5.0],
                                 SHIFT_STANDING_5G)

    swing_min = READ["transmit_swing_v"]["range"][0]
    block = {
        "about": "F3's lines. Height is the de-emphasised level at the smallest swing read, times what the pad network may keep. "
                 "Width is worked out per rate, de-emphasis and end of the capacitance range.",
        "pad_loss_and_band_by_case": cases,
        "capacitance_pf": [r(c, 3) for c in caps],
        "edge_band_ui_pp": {"%g" % g: r(band[g]) for g in TX_RATES_GBPS},
        "edge_band_note": DUTY_NOTE,
        "applied_phase_spacing_ui_pp": {"%g" % g: r(spacing[g]) for g in TX_RATES_GBPS},
        "applied_duty_cycle_ui_pp": duty,
        "tx_bounded_ui_pp": {"%g" % g: r(tx_bounded[g]) for g in TX_RATES_GBPS},
        "tx_bounded_binds": {"%g" % g: binds[g] for g in TX_RATES_GBPS},
        "tx_bounded_leaves_ui": {"%g" % g: {k: r(v) for k, v in sorted(leaves[g].items())} for g in TX_RATES_GBPS},
        "tx_bounded_note": "Worked out, not typed: at each rate the smaller of the plan's 0.100 and what each protocol limit "
                           "read for the rate leaves (the eye: 1 - limit - 2 x Q x tx_random_ui_rms; the deterministic "
                           "jitter: the limit; the smallest pulse: 1 - limit - pulse_capture_sigmas x "
                           "tx_adjacent_edge_random_ps_rms in UI). It is the clock edge band plus the stage's own closure; "
                           "the de-emphasis's shift through the pad is left out of it.",
        "tx_stage_ui_pp": {"%g" % g: r(stage[g]) for g in TX_RATES_GBPS},
        "tx_stage_note": "Not an allotment of its own: what tx_bounded_ui_pp leaves after the rate's clock edge band. A "
                         "stage is held to it through the simulated line, with the clock errors applied to its edges.",
        "tx_stage_sensitivity_ui_pp": sensitivity,
        "tx_stage_sensitivity_note": "A report with no line: the stage's share at other figures of "
                                     "tx_adjacent_edge_random_ps_rms. The stage's allotment at 5 Gb/s hangs on a figure "
                                     "nobody has measured.",
        "eye_width_min_ui_simulated": sim_lines,
        "eye_width_at_ber_ui": {"%g" % g: r(eye_at_ber[g]) for g in TX_RATES_GBPS},
        "eye_width_note": "A simulation shows only the bounded part, and it does include the de-emphasis's shift of the "
                          "crossings through the pad. So for each case the line a simulated eye is held to, with the clock "
                          "errors applied to the edges inside the edge band (never added to a result), is 1 UI less the ideal "
                          "source's loss to the pad network (spec/pad.py, solved exactly) less the rate's tx_bounded_ui_pp. "
                          "The width at the claim's bit error ratio leaves the shift out, as PCI Express's measurement at "
                          "5.0 GT/s does as read: 1 - tx_bounded_ui_pp - 2 x Q x tx_random_ui_rms; it is computed, not "
                          "simulated, and held to the protocol's limit in protocol_tx_limits.",
        "transmit_clock_random_ps_rms_at_5g": r(ALLOT["tx_random_ui_rms"] * 200.0, 2),
        "transmit_clock_note": "PCI Express at 5 GT/s limits low-frequency jitter to %.1f ps RMS (read once, FINDINGS 2.4). "
                               "The allotment is inside it." % READ["pcie_5g_low_frequency_jitter_ps_rms"]["value"],
        "tx_adjacent_edge_random_ps_rms": ASSUMED["tx_adjacent_edge_random_ps_rms"]["value"],
        "pulse_capture_sigmas": ASSUMED["pulse_capture_sigmas"]["value"],
        "eye_height_min_mv": {
            "%.1f dB" % de: r(1000.0 * swing_min * 10 ** (-de / 20.0) * ALLOT["tx_eye_height_keep"], 1)
            for de in TX_DEEMPHASIS_DB
        },
        "rates_gbps": TX_RATES_GBPS,
        "deemphasis_db": TX_DEEMPHASIS_DB,
        "deemphasis_tolerance_db": READ["pcie_5g_deemphasis_tolerance_db"]["value"],
        "deemphasis_tolerance_note": "The de-emphasis a stage gives must lie within this of the level asked, the same at both "
                                     "levels and both rates. At 2.5 Gb/s only the -3.5 dB level is a PCI Express case; the "
                                     "tolerance is applied at 6 dB there as the lead's choice. The output stage's gate reads "
                                     "it from here.",
        "swing_min_v_reported_against": swing_min,
    }
    allot = "an allotment: the lead's proposal (see 'allotments'); nothing is measured behind it"
    plan = "the plan's row for this parcel"
    rests = {
        "deemphasis_tolerance_db": "read, confirmed: PCI Express at 5.0 GT/s, -3.5 dB level 3.0 to 4.0 dB and -6 dB level 5.5 "
                                   "to 6.5 dB, in two publishers' documents that quote the Base 2.x tables (read.pcie_5g_"
                                   "deemphasis_tolerance_db); a later revision's wider range is one reading and not used; at "
                                   "2.5 Gb/s applied at 6 dB as the lead's choice (the lead's decision of 2026-12-10, moving "
                                   "the figure from the output stage's gate, where it was its writer's assumption)",
        "pad_loss_and_band_by_case": "computed: pad_loss_ui by spec/pad.py (an ideal source into pad_model, solved exactly; "
                                     "held by tests to the study's and its verifier's figures), the band, the stage's share "
                                     "and the lines of each case; reported. Worked per case by " + LEAD_1210 % 1,
        "capacitance_pf": "pad_model.total_capacitance_pf: both ends carry a line, by " + LEAD_1210 % 1,
        "edge_band_ui_pp": "computed: the rate's phase_spacing_ui_pp (allotted) plus the duty-cycle range (allotted); one band for "
                           "every edge that bounds a bit, by " + LEAD_1210 % 2,
        "applied_phase_spacing_ui_pp": allot + "; the rate's own figure (rates.*.receiver.phase_spacing_ui_pp), where it was the "
                                               "D=1 figure at both rates before " + LEAD_1210 % 2,
        "applied_duty_cycle_ui_pp": allot + "; read as a range (0.010 either way) by " + LEAD_1210 % 2,
        "tx_bounded_ui_pp": "computed: the smaller of the plan's 0.100 (an allotment) and what each protocol limit read for "
                            "the rate leaves, by " + second,
        "tx_bounded_binds": "computed: which of those sets tx_bounded_ui_pp at each rate, by " + second,
        "tx_bounded_leaves_ui": "computed: what the plan and each protocol limit read leave at each rate, by " + second,
        "tx_stage_ui_pp": "computed, not an allotment of its own: tx_bounded_ui_pp less edge_band_ui_pp, by " + second,
        "tx_stage_sensitivity_ui_pp": "computed, reported, no line: tx_stage_ui_pp with tx_adjacent_edge_random_ps_rms at %s ps, "
                                      "by " % " and ".join("%g" % p for p in SENSITIVITY_ADJACENT_PS) + second,
        "tx_adjacent_edge_random_ps_rms": "assumed: " + ASSUMED["tx_adjacent_edge_random_ps_rms"]["why"],
        "pulse_capture_sigmas": "assumed: " + ASSUMED["pulse_capture_sigmas"]["why"],
        "eye_width_min_ui_simulated": "computed: 1 - pad_loss_ui - tx_bounded_ui_pp (the rate's) for each case, by " + second,
        "eye_width_at_ber_ui": "computed, not simulated: 1 - tx_bounded_ui_pp - 2 x Q x tx_random_ui_rms (the de-emphasis's shift "
                               "left out, as the protocol's measurement at 5.0 GT/s leaves it out as read); held to the "
                               "protocol's eye limit in protocol_tx_limits, by " + second,
        "transmit_clock_random_ps_rms_at_5g": allot,
        "eye_height_min_mv": "the smallest swing read (confirmed, FINDINGS table 2.3), de-emphasised, times an allotted share of 0.9",
        "rates_gbps": plan, "deemphasis_db": plan,
        "swing_min_v_reported_against": "read, confirmed (FINDINGS table 2.3); reported, no pass",
    }
    return block, rests, checks, own_link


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

    pad_hi = READ["pad_capacitance_pf"]["range"][1] + ASSUMED["protection_capacitance_pf"]["value"]
    pad_lo = READ["pad_capacitance_pf"]["range"][0] + ASSUMED["protection_capacitance_pf"]["value"]
    output_stage, f3_rests_on, protocol_results, own_link = transmit(q, out_rates, [pad_lo, pad_hi], with_protocols(rates))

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
                                      "18.6 ps slew entry, faster than the driver makes with nothing added).",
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
                                   "described well enough to choose from: that holds for this kit. It no longer holds for "
                                   "ihp-sg13g2, whose 15.5 to 16.9 percent has a shown cause (spice_against_by_kit)"},
        "D": {"codes": plan + ": 256 data and 12 control code words", "disparities": plan,
              "comma_lock_words": "assumed by the lead on gate D's proposal: the plan says only 'within a stated number of words'; "
                                  "four is room for a registered aligner with a stage or two of pipeline",
              "prbs_sync_words": "assumed by the lead on gate D's proposal: 31 bits are four words at the narrowest width, "
                                 "and eight leaves as many again",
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
                                              "fail), with a factor drawn for each kind of capacitance figure in each run (1.50 to "
                                              "3.00, any two at least 0.30 apart) in place of 2 [the lead's decisions of 2026-12-10 "
                                              "after verifiers WX and WX2; the owner's to overrule]: every structure is extracted "
                                              "again with the copies; the plate per area must move by the overlap kind's factor, "
                                              "the pair's coupling by the sidewall kind's, and each wire's capacitance by the ratio "
                                              "the kit's file's own area and perimeter terms give, each within this; the long "
                                              "wire's resistance must stay within this of unchanged; and on SG13G2 the plate must "
                                              "then miss (a)"},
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
        },
        "F3": f3_rests_on,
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
        "receive_closure_note": "The receive closure above is not changed by the transmit budget (the lead's decision 5 of "
                                "2026-12-10): a receiver is held to the protocol's own test stimulus, which already stands for "
                                "a compliant transmitter and channel. own_link_report shows our own transmitter into our own "
                                "receiver with no channel, as a report with no line.",
        "own_link_report": own_link,
        "protocol_tx_limits": {
            "about": "The protocols' own transmit limits, by protocol and rate (Gb/s), each with where it was read, its "
                     "standing, where it is measured, what it includes and what it leaves out (the lead's decision 3 of "
                     "2026-12-10, second round). The script holds the budget to each, by name, and stops if one is not met; "
                     "'checks' gives each with its room, and the reports with no line beside them.",
            "limits": PROTOCOL_TX_LIMITS,
            "not_binding": PROTOCOL_TX_NOT_BINDING,
            "checks": protocol_results,
        },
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
    f3 = b["pass_lines"]["F3"]
    print("")
    print("transmit (F3): tx_bounded_ui_pp per rate = edge band + stage; simulated line = 1 - pad loss - tx_bounded_ui_pp")
    for g in sorted(f3["tx_bounded_ui_pp"], key=float):
        print("  %s Gb/s: tx_bounded_ui_pp %.4f, set by %s (leaves: %s)" % (
            g, f3["tx_bounded_ui_pp"][g], f3["tx_bounded_binds"][g],
            ", ".join("%s %.4f" % kv for kv in sorted(f3["tx_bounded_leaves_ui"][g].items()))))
    for g, s in sorted(f3["tx_stage_sensitivity_ui_pp"].items()):
        print("  REPORT stage's share at %s Gb/s with the adjacent-edge random at %s; %s" % (
            g, ", ".join("%s: %.4f UI" % kv for kv in sorted(s.items())), f3["tx_stage_sensitivity_note"]))
    print("rate   de-emph  C a side   pad loss  edge band  stage    simulated  at 1e-12 without / with pad loss")
    for g in TX_RATES_GBPS:
        for db in TX_DEEMPHASIS_DB:
            for c in f3["capacitance_pf"]:
                e = f3["pad_loss_and_band_by_case"]["%g" % g]["%.1f dB" % db]["%.3f pF" % c]
                print("%4g   %4.1f dB  %.3f pF   %.4f    %.4f     %.4f   %.4f     %.4f / %.4f" % (
                    g, db, c, e["pad_loss_ui"], e["edge_band_ui"], e["stage_ui"], e["eye_width_min_ui_simulated"],
                    e["eye_width_at_ber_ui_without_pad_loss"], e["eye_width_at_ber_ui_with_pad_loss"]))
    print("")
    print("protocol limits (each checked by name; room = how far inside the limit)")
    for proto, by_rate in sorted(b["protocol_tx_limits"]["checks"].items()):
        for key, res in sorted(by_rate.items()):
            for kind, c in sorted(res.items()):
                if c.get("report"):
                    print("  %s %s Gb/s %-32s limit %-6g REPORT  %s" % (proto, key, kind, c["limit"], c["note"]))
                else:
                    print("  %s %s Gb/s %-32s limit %-6g ours %-7g room %+.4f%s" % (
                        proto, key, kind, c["limit"], c["ours"], c["room"],
                        "  " + c["note"] if "note" in c else ""))
                    if "with_pad_loss_note" in c:
                        print("      REPORT  %s" % c["with_pad_loss_note"])
    for proto, by_rate in sorted(b["protocol_tx_limits"]["not_binding"].items()):
        for key, words in sorted(by_rate.items()):
            print("  %s %s Gb/s: not binding. %s" % (proto, key, words))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
