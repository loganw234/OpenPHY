"""The gate's passing stub: a compact time-step model of a decimating digital clock-recovery loop.

It is the lead's, it is part of the gate, and it is not parcel M's model. It exists to show that the gate can
be passed and to show the calling convention. It models the loop and nothing else: no transmitter, no
channel, no pad, no rotator at the oscillator's frequency, no dividers.

One call:   simulate(config, phase_in_ui, seed) -> {"phase_out_ui": array, "freq_ppm": array}
The meaning of every config entry is in model/gate/README.md.
"""
import math

import numpy as np


def simulate(config, phase_in_ui, seed):
    W = int(config["word_ui"])
    N = int(config["latency_words"])
    S = float(config["dpc_steps_per_ui"])
    kp = float(config["phase_gain"])
    kf = float(config["freq_gain"])
    flim = config.get("freq_limit_steps_per_word")
    flim = float("inf") if flim is None else float(flim)
    mstep = config.get("max_steps_per_update")
    det = config["detector"]
    dec = config["decimation"]
    U = int(config.get("update_ui") or W)
    if W % U:
        raise ValueError("update_ui must divide word_ui")
    M = W // U                      # code updates per word; the frequency path is spread across them
    ramp = np.arange(1, M + 1) / float(M)
    sigma = float(config.get("random_jitter_ui_rms", 0.0))
    dens = float(config.get("transition_density", 0.5))

    phase_in = np.asarray(phase_in_ui, dtype=np.float64)
    n_ui = phase_in.size
    B = N * W                       # one block: the loop's latency, during which the output is already decided
    nblocks = -(-n_ui // B)
    pad = nblocks * B - n_ui
    if pad:
        phase_in = np.concatenate([phase_in, np.full(pad, phase_in[-1])])
    out = np.empty(nblocks * B)
    fout = np.empty(nblocks * B)
    rng = np.random.default_rng(seed)
    code = np.zeros(N * M)          # the codes the next block will see, one per update
    freq_w = np.zeros(N)
    f = 0.0                         # frequency register, in code steps per word
    acc = 0.0                       # phase register, in code steps
    c_last = 0.0
    bang = det["kind"] == "bang-bang"
    if dec["kind"] == "vote":
        g = int(dec["group_ui"])
        if W % g:
            raise ValueError("group_ui must divide word_ui")
    CH = max(1, (1 << 20) // B)     # blocks per batch of random numbers
    for b in range(nblocks):
        if bang and b % CH == 0:
            m = min(CH, nblocks - b) * B
            noise = rng.standard_normal(m) * sigma
            trans = rng.random(m) < dens
        lo = b * B
        po = np.repeat(code, U) / S
        out[lo:lo + B] = po
        fout[lo:lo + B] = np.repeat(freq_w, W)
        e = phase_in[lo:lo + B] - po
        if bang:
            o = (b % CH) * B
            pd = np.where(e + noise[o:o + B] >= 0.0, 1.0, -1.0) * trans[o:o + B]
        else:
            pd = det["gain_per_ui"] * e
        if dec["kind"] == "boxcar":
            v = pd.reshape(N, W).sum(axis=1)
        elif dec["kind"] == "vote":
            v = np.sign(pd.reshape(N, W // g, g).sum(axis=2)).sum(axis=1)
        elif dec["kind"] == "gain":
            v = dec["gain"] * pd.reshape(N, W).mean(axis=1)
        else:
            raise ValueError("decimation kind not known: %r" % dec["kind"])
        fs = f + kf * np.cumsum(v)
        if mstep is None and abs(fs).max() <= flim:
            accs = acc + np.cumsum(kp * v + fs)
            f = fs[-1]
            acc = accs[-1]
            if M == 1:
                code = np.floor(accs)
            else:
                code = np.floor((accs - fs)[:, None] + fs[:, None] * ramp[None, :]).ravel()
            freq_w = fs.copy()
        else:
            code = np.empty(N * M)
            freq_w = np.empty(N)
            for i in range(N):
                f = min(flim, max(-flim, f + kf * v[i]))
                base = acc + kp * v[i]
                acc = base + f
                freq_w[i] = f
                for s in range(M):
                    want = math.floor(base + f * ramp[s])
                    if mstep is not None:
                        want = c_last + min(mstep, max(-mstep, want - c_last))
                    code[i * M + s] = want
                    c_last = want
        c_last = code[-1]
    return {"phase_out_ui": out[:n_ui], "freq_ppm": fout[:n_ui] * (1e6 / (S * W))}
