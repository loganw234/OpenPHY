"""A channel with a stated loss: a first-order low-pass whose loss at half the bit rate is the figure given.

spec/targets.json gives the channel only as a loss at half rate, 0 to 6 dB, assumed (round 1 builds no
equaliser). A single pole is the plainest response that has exactly that loss there and none at DC. It is
not a model of a real backplane (whose loss grows with frequency faster than one pole's); it is the stand-in
the plan's row asks for, and nothing here claims more.
"""
import math

import numpy as np


def pole_hz(loss_db, rate_hz):
    """The pole that gives ``loss_db`` of loss at half the bit rate. Zero loss is no channel (an infinite pole)."""
    if loss_db <= 0.0:
        return math.inf
    g2 = 10.0 ** (loss_db / 10.0)                   # |H|^-2 = 1 + (f / fp)^2 at f = rate / 2
    return 0.5 * rate_hz / math.sqrt(g2 - 1.0)


def response(f_hz, loss_db, rate_hz):
    """The complex response at frequencies ``f_hz``."""
    fp = pole_hz(loss_db, rate_hz)
    f = np.asarray(f_hz, dtype=np.float64)
    if math.isinf(fp):
        return np.ones_like(f, dtype=complex)
    return 1.0 / (1.0 + 1j * f / fp)


def apply(wave, loss_db, rate_hz, os):
    """The channel's output for a waveform sampled ``os`` times a bit: the pole, discretised exactly for a
    signal held constant over each sample (step invariance)."""
    fp = pole_hz(loss_db, rate_hz)
    w = np.asarray(wave, dtype=np.float64)
    if math.isinf(fp):
        return w.copy()
    a = math.exp(-2.0 * math.pi * fp / (rate_hz * os))
    out = np.empty_like(w)
    y = w[0]
    for i in range(w.size):
        y = a * y + (1.0 - a) * w[i]
        out[i] = y
    return out
