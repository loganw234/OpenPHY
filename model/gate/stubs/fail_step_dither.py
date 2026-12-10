"""A stub that must fail: the passing loop, whose code also steps up by one and back down inside every update.

Everything else is the passing stub's, and its code still moves no more than the limit from one update to the
next: in any span of one update the net move is the passing stub's own. But the code changes up to three times
in each such span, not once: one step up a quarter of the way into the span and one step back down three
quarters of the way. Until 2026-12-10 the gate held the net move over a span of one update, so this stub passed
the step limit in checks 3b and 3c (the verifier WM3 found that, with models of the same kind: its finding 4).
The gate now holds the sum of the moves, and this stub fails the step limit by them. It is kept as a control
so that every run of the controls shows that. Its run is of check 3c alone, where the one step of dither is
too small to move the lock lines: in check 3b the same step lies outside the line with the spread off.
"""
import importlib.util
import os

import numpy as np

_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pass_loop.py")
_spec = importlib.util.spec_from_file_location("pass_loop_for_fail_step_dither", _path)
_good = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_good)


def simulate(config, phase_in_ui, seed):
    out = _good.simulate(config, phase_in_ui, seed)
    upd = int(config.get("update_ui") or config["word_ui"])
    k = np.arange(len(phase_in_ui)) % upd
    up = (k >= upd // 4) & (k < (3 * upd) // 4)          # one step up for half of each update, then back down
    return {"phase_out_ui": out["phase_out_ui"] + up / float(config["dpc_steps_per_ui"]), "freq_ppm": out["freq_ppm"]}
