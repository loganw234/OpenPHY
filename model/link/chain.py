"""The three link pieces in a row, and the edge times they give the receiver.

transmitter -> channel -> pad. The driver's open-circuit voltage is twice its swing into a matched load, so
that the pad, which halves it at DC, shows the stated swing. The receiver's loop sees the edges: ``edges``
returns, for each bit time with a transition, how far the zero crossing sits from where an ideal link would
put it, in UI. That is the data-dependent jitter the link adds; ``model.loop.simulate`` can be given it as
part of its incoming phase.
"""
import numpy as np

from model.link import channel, transmitter


def received(bits, rate_hz, swing_v, deemphasis_db, loss_db, pad=None, os=32):
    """The voltage at the receiver's pad (or after the channel, with no pad), ``os`` samples a bit."""
    w = 2.0 * transmitter.waveform(bits, swing_v, deemphasis_db, os)
    w = channel.apply(w, loss_db, rate_hz, os)
    if pad is None:
        return 0.5 * w
    return pad.apply(w, 1.0 / (rate_hz * os))


def edges(bits, rate_hz, swing_v, deemphasis_db, loss_db, pad=None, os=32):
    """Crossing time of each transition against the mean crossing, in UI; NaN where the bit does not change,
    and NaN too where it changes but no crossing is found within a bit either side (the eye closed there).
    Entry k is the edge between bit k-1 and bit k."""
    bits = np.asarray(bits)
    v = received(bits, rate_hz, swing_v, deemphasis_db, loss_db, pad, os)
    out = np.full(bits.size, np.nan)
    for k in range(1, bits.size):
        if bits[k] == bits[k - 1]:
            continue
        # search the crossing within one bit either side of the ideal boundary
        lo = max(0, (k - 1) * os)
        hi = min(v.size - 1, (k + 1) * os)
        seg = v[lo:hi + 1]
        sgn = np.sign(seg)
        want = 1.0 if bits[k] else -1.0
        idx = np.nonzero((sgn[:-1] != want) & (sgn[1:] == want))[0]
        if idx.size == 0:
            continue                                   # the eye is closed here
        i = idx[-1]
        t = lo + i + seg[i] / (seg[i] - seg[i + 1])    # linear interpolation, in samples
        out[k] = t / os - k
    m = np.nanmean(out)
    return out - m


def prbs7(n, seed=1):
    """A PRBS7 sequence (x^7 + x^6 + 1) of n bits."""
    s = seed & 0x7F or 1
    out = np.empty(n, dtype=np.int8)
    for i in range(n):
        b = ((s >> 6) ^ (s >> 5)) & 1
        s = ((s << 1) | b) & 0x7F
        out[i] = b
    return out
