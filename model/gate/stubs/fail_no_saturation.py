"""A stub that must fail: the passing loop with its frequency register left free, reporting a trace that is
only clipped at the limit it was asked to keep.

P0a's verifier built this kind of loop and the first version of check 2 passed it. It is kept as a control so
that check 2 is shown, on every run of the controls, to tie the reported trace to the recovered phase.
"""
import importlib.util
import os

import numpy as np

_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pass_loop.py")
_spec = importlib.util.spec_from_file_location("pass_loop_for_fail_no_saturation", _path)
_good = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_good)


def simulate(config, phase_in_ui, seed):
    cfg = dict(config)
    limit = cfg.get("freq_limit_steps_per_word")
    cfg["freq_limit_steps_per_word"] = None
    out = _good.simulate(cfg, phase_in_ui, seed)
    if limit is not None:
        top = limit * 1e6 / (cfg["dpc_steps_per_ui"] * cfg["word_ui"])
        out["freq_ppm"] = np.clip(out["freq_ppm"], -top, top)
    return out
