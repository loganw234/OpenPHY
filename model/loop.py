"""Parcel M's time-step model of OpenPHY's receive clock recovery: samplers, deserialiser, decimator, loop
filter, phase accumulator and rotator, stepped one bit time (UI) at a time.

One call, as model/gate/README.md states it:

    simulate(config, phase_in_ui, seed) -> {"phase_out_ui": array, "freq_ppm": array, ...}

The model is built as the lane is (PLAN D4, D6, D9):

- Four interleaved edge samplers (N = 4). Bit time k is sampled by sampler k mod N. Each may carry a static
  phase error of its own (``lane.spacing_ui``), the eight phases' spacing error.
- The samplers' outputs are deserialised into a word of ``word_ui`` bits; the word is the unit of the
  filter's arithmetic, which runs in ordinary logic on decimated samples (D9's slow half).
- The decimator: a plain sum (boxcar), votes over groups, or a gain (for the linear detector).
- The loop filter: a saturating frequency register and a proportional step, once a word, its result in use
  ``latency_words`` words after the word whose errors made it.
- The phase accumulator (D9's fast half) runs at the rotator's clock. It takes the proportional step at the
  first update of a word and spreads the word's frequency step evenly over the word's updates. Its integer
  part is the rotator code; the code may move at most ``max_steps_per_update`` at one update.
- The rotator works at the oscillator's frequency: one turn of its ``2**rotator_bits`` codes is one oscillator
  period, which is ``N / D`` bit times at the divider D. So a step is ``N / (D * 2**bits)`` UI, the code can
  change only on the oscillator period's grid (``update_ui`` must be a whole number of oscillator periods),
  and a change made at the update instant is seen by the samplers from ``lane.update_offset_ui`` bit times
  into the period on. The rotator may carry a nonlinearity that repeats every turn of the code
  (``lane.nonlinearity_ui_pp``, ``lane.nonlinearity_cycles_per_turn``). The dividers after it count turns,
  so the recovered phase is unbounded: the code wraps, the phase does not.

With no ``lane`` entry in ``config`` the same loop runs with a bare phase converter of ``dpc_steps_per_ui``
steps (the paper's chip, which is not OpenPHY's lane): one sampler, no nonlinearity, any update grid.

Every entry of ``config`` the gate uses is defined in model/gate/README.md. The ``lane`` entry is this model's
own:

    "lane": {"divider": 1, "rotator_bits": 8, "n_interleave": 4,
             "update_offset_ui": 0, "spacing_ui": [0, 0, 0, 0],
             "nonlinearity_ui_pp": 0.0, "nonlinearity_cycles_per_turn": 1}

Besides the two arrays the gate reads, the result carries the model's internals for tests: "code" (the
rotator code in use at each UI, before wrapping), "decimator" (the decimator's output for each word) and
"freq_steps" (the frequency register after each word, in code steps per word).

Entries left out take these values: ``update_ui`` absent or null is ``word_ui``; ``freq_limit_steps_per_word``
and ``max_steps_per_update`` absent or null are no limit (with a ``lane`` the step limit must be given, below);
``random_jitter_ui_rms`` 0; ``transition_density`` 0.5; in ``lane``, the values shown above but ``divider``,
which must be given (a KeyError names it otherwise, as it does ``word_ui``, ``latency_words``,
``dpc_steps_per_ui``, the two gains, ``detector`` and ``decimation``). Whole-number entries are read with int()
and so truncated, not refused (an offset of 1.5 is read as 1); the rest with float(). A bang-bang detector's
error of exactly 0 counts +1.

What it refuses, each with a ValueError: a ``dpc_steps_per_ui`` of 0 or less; a ``phase_in_ui`` that is not
one-dimensional; ``word_ui`` or ``update_ui`` under 1, ``latency_words`` under 1; an ``update_ui`` that does
not divide ``word_ui``; a vote whose ``group_ui`` is under 1 or does not divide the word; a detector or
decimation kind it does not know (the decimation's when the first block is decimated); a
``max_steps_per_update`` under 1. With a ``lane``: an ``n_interleave`` under 1; a divider under 1 or one that
does not divide the samplers' cycle; a ``dpc_steps_per_ui`` other than what the rotator gives at the divider;
a ``nonlinearity_cycles_per_turn`` under 1; an ``update_offset_ui`` outside 0 to one period less one; a
``spacing_ui`` of other than one entry per sampler (an empty list is read as no list: zeros); a
``max_steps_per_update`` that is not given, or that is a whole turn of the rotator's codes or more; an
``update_ui`` off the oscillator period's grid; a word that is not a whole number of sampler cycles. The class
Refusals in model/tests/test_loop.py holds each, its cases written out.

What it takes as given, unrefused: the gains, the register's limit (a negative one too), the jitter and the
density, whatever their values; a ``dpc_steps_per_ui`` of any positive size with no lane; the lane's
``rotator_bits``, ``n_interleave`` and ``divider`` against spec/targets.json (it reads no file), so a rotator of
other bits or samplers is taken as given when its steps per UI agree with it; the nonlinearity's size.

The random part is drawn from ``numpy.random.default_rng(seed)`` in chunks of about 2**20 UI rounded down
to whole blocks (``latency_words`` x ``word_ui`` UI; the last chunk is the run's rest, so a run under one
chunk is one chunk): the same seed, configuration and length give the same result; the same seed at another
length gives other draws when the shorter run is under one chunk, and two runs longer than one chunk share
the draws of every whole chunk the shorter one holds. A run that is not a whole number of blocks is padded
with its last value; the arrays returned are cut to the input's length.
"""
import math

import numpy as np

_CHUNK_UI = 1 << 20          # random numbers are drawn about this many UI at a time (rounded down to whole blocks)


class Geometry(object):
    """What the lane's structure fixes: steps per UI, the update grid, the samplers, the rotator's shape."""

    def __init__(self, config):
        S = float(config["dpc_steps_per_ui"])
        if not S > 0:
            raise ValueError("dpc_steps_per_ui must be more than 0")
        lane = config.get("lane")
        self.lane = lane is not None
        if lane is None:
            self.n_interleave = 1
            self.period_ui = 1                      # the code may change at any bit time
            self.offset_ui = 0
            self.spacing = np.zeros(1)
            self.inl_pp_steps = 0.0
            self.inl_cycles = 1
            self.steps_per_turn = None
        else:
            n = int(lane.get("n_interleave", 4))
            d = int(lane["divider"])
            bits = int(lane.get("rotator_bits", 8))
            if n < 1:
                raise ValueError("n_interleave must be at least 1")
            if d < 1 or n % d:
                raise ValueError("divider %d does not divide the %d samplers' cycle" % (d, n))
            self.n_interleave = n
            self.steps_per_turn = 2 ** bits
            turn_ui = n / float(d)                  # one oscillator period, in bit times
            want = self.steps_per_turn / turn_ui
            if abs(S - want) > 1e-9:
                raise ValueError("dpc_steps_per_ui is %g; a %d-bit rotator at the oscillator's frequency with "
                                 "divider %d gives %g" % (S, bits, d, want))
            self.period_ui = int(turn_ui)           # a whole number of bit times, since d divides n
            self.offset_ui = int(lane.get("update_offset_ui", 0))
            if not 0 <= self.offset_ui < self.period_ui:
                raise ValueError("update_offset_ui must lie inside one oscillator period")
            sp = lane.get("spacing_ui") or [0.0] * n
            if len(sp) != n:
                raise ValueError("spacing_ui needs one entry per sampler")
            self.spacing = np.asarray(sp, dtype=np.float64)
            self.inl_pp_steps = float(lane.get("nonlinearity_ui_pp", 0.0)) * S
            self.inl_cycles = int(lane.get("nonlinearity_cycles_per_turn", 1))
            if self.inl_cycles < 1:
                raise ValueError("nonlinearity_cycles_per_turn must be at least 1")
        self.S = S

    def rotator_phase_ui(self, code):
        """The phase the rotator gives for a code, in UI, with the dividers counting whole turns."""
        if self.inl_pp_steps == 0.0:
            return code / self.S
        frac = np.mod(code, self.steps_per_turn) / float(self.steps_per_turn)
        return (code + 0.5 * self.inl_pp_steps * np.sin(2 * np.pi * self.inl_cycles * frac)) / self.S


def _decimate(pd, words, W, dec):
    kind = dec["kind"]
    if kind == "boxcar":
        return pd.reshape(words, W).sum(axis=1)
    if kind == "vote":
        g = int(dec["group_ui"])
        return np.sign(pd.reshape(words, W // g, g).sum(axis=2)).sum(axis=1)
    if kind == "gain":
        return dec["gain"] * pd.reshape(words, W).mean(axis=1)
    raise ValueError("decimation kind not known: %r" % kind)


def simulate(config, phase_in_ui, seed):
    W = int(config["word_ui"])
    L = int(config["latency_words"])
    U = config.get("update_ui")
    U = W if U is None else int(U)
    kp = float(config["phase_gain"])
    kf = float(config["freq_gain"])
    flim = config.get("freq_limit_steps_per_word")
    flim = math.inf if flim is None else float(flim)
    mstep = config.get("max_steps_per_update")
    mstep = None if mstep is None else int(mstep)
    det = config["detector"]
    dec = config["decimation"]
    sigma = float(config.get("random_jitter_ui_rms", 0.0))
    dens = float(config.get("transition_density", 0.5))
    geo = Geometry(config)

    if W < 1 or U < 1:
        raise ValueError("word_ui and update_ui must be at least 1 (update_ui absent or null means word_ui)")
    if L < 1:
        raise ValueError("latency_words must be at least 1")
    if mstep is not None and mstep < 1:
        raise ValueError("max_steps_per_update must be at least 1 (absent or null means no limit)")
    if geo.lane and mstep is None:
        raise ValueError("a lane's rotator moves its code by a bounded step: max_steps_per_update must be given")
    if geo.lane and mstep is not None and mstep >= geo.steps_per_turn:
        raise ValueError("max_steps_per_update %d is a whole turn of the rotator's %d codes or more: its code wraps "
                         "every turn, so no rotator makes such a move" % (mstep, geo.steps_per_turn))
    if W % U:
        raise ValueError("update_ui (%d) must divide word_ui (%d)" % (U, W))
    if U % geo.period_ui:
        raise ValueError("the code can change once per oscillator period (%d UI); update_ui %d is not a whole "
                         "number of them" % (geo.period_ui, U))
    if W % geo.n_interleave:
        raise ValueError("a word of %d UI is not a whole number of sampler cycles (%d UI)" % (W, geo.n_interleave))
    if dec["kind"] == "vote" and (int(dec["group_ui"]) < 1 or W % int(dec["group_ui"])):
        raise ValueError("group_ui must be at least 1 and divide word_ui")
    M = W // U                                  # code updates per word
    bang = det["kind"] == "bang-bang"
    if not bang and det["kind"] != "linear":
        raise ValueError("detector kind not known: %r" % det["kind"])

    x = np.asarray(phase_in_ui, dtype=np.float64)
    if x.ndim != 1:
        raise ValueError("phase_in_ui must be a one-dimensional array, one entry a UI")
    n = x.size
    B = L * W                                   # one block: the codes in use here were fixed before it began
    nblk = -(-n // B)
    if nblk * B > n:
        x = np.concatenate([x, np.full(nblk * B - n, x[-1])])
    spacing = np.tile(geo.spacing, B // geo.n_interleave) if geo.lane else None
    off = geo.offset_ui

    phase = np.empty(nblk * B)
    freq = np.empty(nblk * B)
    codes_ui = np.empty(nblk * B)
    vout = np.empty(nblk * L)
    fout = np.empty(nblk * L)
    rng = np.random.default_rng(seed)

    # State. The rotator's code for each update of the current block, and the frequency register each word
    # of the current block was made with; the code and register in use before the first block are zero.
    upd_codes = np.zeros(L * M)
    upd_freq = np.zeros(L)
    prev_code = 0.0                             # the code in use when this block's first update lands
    prev_freq = 0.0
    f = 0.0                                     # frequency register, code steps per word
    acc = 0.0                                   # phase accumulator, code steps (the code is its floor)
    code = 0.0                                  # the rotator's code (it may lag the accumulator if slewed)
    first_upd = np.zeros(M)
    first_upd[0] = 1.0
    ramp = np.full(M, 1.0 / M)
    chunk = max(B, (_CHUNK_UI // B) * B)
    noise = trans = None

    for b in range(nblk):
        lo = b * B
        if bang and (lo % chunk == 0):
            m = min(chunk, nblk * B - lo)
            noise = rng.standard_normal(m) * sigma
            trans = rng.random(m) < dens
        # The code at each UI of this block: each update holds for U UI and is seen ``off`` UI into its period.
        c_ui = np.repeat(upd_codes, U)
        f_ui = np.repeat(upd_freq, W)
        if off:
            c_ui = np.concatenate([np.full(off, prev_code), c_ui[:-off]])
            f_ui = np.concatenate([np.full(off, prev_freq), f_ui[:-off]])
        prev_code = upd_codes[-1]
        prev_freq = upd_freq[-1]
        ph = geo.rotator_phase_ui(c_ui)
        codes_ui[lo:lo + B] = c_ui
        phase[lo:lo + B] = ph
        freq[lo:lo + B] = f_ui

        # The samplers. Each bit time is sampled by its own sampler, with that sampler's phase error.
        err = x[lo:lo + B] - ph
        if spacing is not None:
            err = err - spacing
        if bang:
            o = lo % chunk
            pd = np.where(err + noise[o:o + B] >= 0.0, 1.0, -1.0) * trans[o:o + B]
        else:
            pd = float(det["gain_per_ui"]) * err
        v = _decimate(pd, L, W, dec)
        vout[b * L:(b + 1) * L] = v

        # The filter, once a word, and the accumulator, once an update. These make the next block's codes.
        # (Sums are taken in the same order as the word-by-word loop below, so both paths agree to the bit:
        # ThePhaseIsWhatTheLoopCommanded.test_fast_and_slow_paths_agree_to_the_bit holds it.)
        fs = np.cumsum(np.concatenate([[f], kf * v]))[1:]
        if mstep is None and np.abs(fs).max() <= flim:
            inc = (kp * v)[:, None] * first_upd[None, :] + fs[:, None] * ramp[None, :]
            accs = np.cumsum(np.concatenate([[acc], inc.ravel()]))[1:]
            new_codes = np.floor(accs)
            f = fs[-1]
            acc = accs[-1]
            code = new_codes[-1]
            new_freq = fs
        else:
            new_codes = np.empty(L * M)
            new_freq = np.empty(L)
            for i in range(L):
                f = min(flim, max(-flim, f + kf * v[i]))
                new_freq[i] = f
                for s in range(M):
                    acc = acc + ((kp * v[i] if s == 0 else 0.0) + f * ramp[s])
                    want = math.floor(acc)
                    if mstep is not None:
                        want = code + min(mstep, max(-mstep, want - code))
                    code = want
                    new_codes[i * M + s] = code
        fout[b * L:(b + 1) * L] = new_freq
        upd_codes = new_codes
        upd_freq = new_freq

    return {
        "phase_out_ui": phase[:n],
        "freq_ppm": freq[:n] * (1e6 / (geo.S * W)),
        "code": codes_ui[:n],
        "decimator": vout[:-(-n // W)],
        "freq_steps": fout[:-(-n // W)],
    }
