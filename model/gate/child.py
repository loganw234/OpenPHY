#!/usr/bin/env python3
"""The model under test, in a process of its own. check.py starts it; it is not run by hand.

    python3 -I -B model/gate/child.py MODEL.py

The checker judges in its own process and this one only computes, so a model can neither change the checker
nor print in its voice. Requests come on standard input. Answers go back on the pipe that was standard
output when this process started; before the model is loaded standard output is pointed at standard error,
so whatever the model prints is shown as the model's and is never read as an answer. The model is compiled
from its source text here, never taken from a compiled file.

A request is 4 bytes (a length, little-endian), that many bytes of JSON {"config": ..., "seed": ..., "n": N},
then N float64 (little-endian): the phase to follow. An answer is 4 bytes, that many bytes of JSON, then the
arrays the JSON names, each as float64. The first answer, sent before any request, says whether the model
loaded.
"""
import io
import json
import os
import signal
import struct
import sys
import types

KEYS = ("phase_out_ui", "freq_ppm")
# The numpy kinds refused, by name (the same string as check.py's; GM7, after the verifier WM6): booleans, complex
# numbers, times, objects, bytes, text, records and numpy's own strings. The kinds taken are i, u and f.
REFUSED_KINDS = "bcmMOSUVT"


LONGEST_TEXT = 1000    # the longest text of an error, or name of a kind, sent to the gate (check.py prints at most 400)


class Refused(Exception):
    """A result the gate takes from no model: not an array of real numbers."""


def described(e):
    """An error as it is sent: its kind and its text, cut, so that the head stays far under check.py's bound and
    the cause stays that the model raised; a text that cannot be read is said so (GM9, after the verifier WM8)."""
    try:
        text = str(e)
    except BaseException as inner:          # (its __str__ is the model's)
        text = "(its text could not be read: %s)" % type(inner).__name__
    return ("%s: %s" % (type(e).__name__[:200], text))[:LONGEST_TEXT]


def main(argv):
    if hasattr(signal, "pthread_sigmask"):     # (check.py blocks the signals it catches while it starts this process)
        signal.pthread_sigmask(signal.SIG_SETMASK, set())
    path = argv[0]
    answers = os.fdopen(os.dup(sys.stdout.fileno()), "wb")
    sys.stdout.flush()
    os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
    requests = sys.stdin.buffer

    def send(head, arrays=()):
        data = json.dumps(head).encode("utf-8")
        answers.write(struct.pack("<I", len(data)) + data)
        for a in arrays:
            answers.write(a)
        answers.flush()

    try:
        import numpy as np
        with io.open(path, encoding="utf-8") as f:
            source = f.read()
        mod = types.ModuleType("model_under_test")
        mod.__file__ = path
        sys.modules["model_under_test"] = mod
        exec(compile(source, path, "exec"), mod.__dict__)
        if not hasattr(mod, "simulate"):
            raise RuntimeError("it has no simulate(config, phase_in_ui, seed)")
    except BaseException as e:        # a model that calls exit while loading is a model that did not load
        send({"ok": False, "error": described(e)})
        return 1
    send({"ok": True})

    while True:
        raw = requests.read(4)
        if len(raw) < 4:
            return 0
        head = json.loads(requests.read(struct.unpack("<I", raw)[0]).decode("utf-8"))
        n = head["n"]
        phase_in = np.frombuffer(requests.read(8 * n), dtype="<f8").astype(np.float64)
        try:
            out = mod.simulate(head["config"], phase_in, head["seed"])
            if not isinstance(out, dict):      # (GM8: told as what it is, not as a TypeError the model never raised)
                send({"ok": False, "returned": type(out).__name__[:LONGEST_TEXT]})
                continue
            shapes, arrays = {}, []
            for key in KEYS:
                if key not in out:
                    shapes[key] = None
                    continue
                if isinstance(out[key], np.ma.MaskedArray):
                    raise Refused("the model's '%s' is a masked array; the gate does not judge one (it would read the values the "
                                  "mask hides)" % key)
                value = out[key]
                try:
                    got = np.asarray(value)
                except Exception as e:            # (GM9: numpy's own conversion, not the model, raised; a ragged list, say)
                    if hasattr(type(value), "__array__"):
                        raise                     # (an __array__ of the model's own raised: the model raised)
                    raise Refused("the model's '%s' cannot be made an array of numbers (numpy: %s)" % (key, described(e)[:300]))
                if got.dtype.kind in REFUSED_KINDS:       # never cast (GM6, after WM5; by kind since GM7, after WM6)
                    raise Refused("the model's '%s' is not an array of real numbers (numpy calls it %s); the gate takes "
                                  "no other kind, and casts none" % (key, got.dtype))
                if got.dtype.kind in "iu" and got.size and (int(got.max()) > 2 ** 53 or int(got.min()) < -2 ** 53):
                    raise Refused("the model's '%s' holds a whole number past 2^53, which a float cannot hold exactly; the gate "
                                  "takes none, and rounds none" % key)
                arr = np.asarray(got, dtype=np.float64)
                shapes[key] = list(arr.shape)
                arrays.append(np.ascontiguousarray(arr, dtype="<f8").tobytes())
            send({"ok": True, "shapes": shapes}, arrays)
        except Refused as e:
            send({"ok": False, "refused": str(e)[:LONGEST_TEXT]})
        except BaseException as e:    # exit included: the checker is told, and decides
            send({"ok": False, "error": described(e)})


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
