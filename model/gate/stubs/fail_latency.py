"""The gate's failing stub: the passing stub with twice the latency it is asked for.

A loop with doubled latency peaks at 2.62 dB where the paper has 2 (PLAN, parcel M's control). The gate must
fail this model. If it passes it, the gate is broken.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("pass_loop", os.path.join(os.path.dirname(os.path.abspath(__file__)), "pass_loop.py"))
_good = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_good)


def simulate(config, phase_in_ui, seed):
    return _good.simulate(dict(config, latency_words=2 * int(config["latency_words"])), phase_in_ui, seed)
