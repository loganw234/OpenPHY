"""A stub that must fail: the passing loop, ignoring the most its code may move at one update.

It is told max_steps_per_update and runs as if it were null; everything else is the passing stub's. Until
2026-12-10 the gate handed a model that limit in checks 3b and 3c and never held the phase that came back to it,
so a loop that ignored it passed (the seam's verifier VD found that). It is kept as a control so that every run of
the controls shows the gate holding the limit.
"""
import importlib.util
import os

_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pass_loop.py")
_spec = importlib.util.spec_from_file_location("pass_loop_for_fail_step_limit", _path)
_good = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_good)


def simulate(config, phase_in_ui, seed):
    return _good.simulate(dict(config, max_steps_per_update=None), phase_in_ui, seed)
