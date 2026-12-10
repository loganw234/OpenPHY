"""A transmitter with de-emphasis: a two-tap driver, sampled ``os`` times a bit.

A bit that differs from the one before it is sent at the full level, swing / 2; a bit that repeats the one
before it is sent de-emphasised, lower by ``deemphasis_db``. That is the usual definition (PCI Express, USB):
de-emphasis in dB = 20 log10(transition level / repeated level). The swing is differential peak to peak of
the transition bits, into a matched load.
"""
import numpy as np


def taps(swing_v, deemphasis_db):
    """Cursor and post-cursor weights (c0, c1) of y[k] = c0 s[k] - c1 s[k-1], with s = +1 or -1."""
    full = 0.5 * swing_v                            # the transition bit's level
    low = full * 10.0 ** (-deemphasis_db / 20.0)    # the repeated bit's level
    return 0.5 * (full + low), 0.5 * (full - low)


def levels(bits, swing_v, deemphasis_db):
    """One level per bit, in volts, differential."""
    s = 2.0 * np.asarray(bits, dtype=np.float64) - 1.0
    c0, c1 = taps(swing_v, deemphasis_db)
    prev = np.concatenate([[s[0]], s[:-1]])         # the bit before the first is taken to be the same bit
    return c0 * s - c1 * prev


def waveform(bits, swing_v, deemphasis_db, os=32):
    """The driver's output, ``os`` samples a bit, ideal edges (the pad and channel shape them)."""
    return np.repeat(levels(bits, swing_v, deemphasis_db), os)
