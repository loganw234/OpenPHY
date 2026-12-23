"""The gate's own process, run with the tests' stand-in simulator (or the real one), for the tests of A (GF3R3): what a
parcel's process writes is never code to the gate.

    python3 -I -B cells/txstage/gate/tests/plant_run.py [--real] [--audit] -- GATE-OPTIONS...

It changes sys.path nowhere. It loads check.py from its file as the gate's own process does (SELF_CHECK on) and the
tests' module (for its Fake) by its path, then runs check.run(["check.py"] + GATE-OPTIONS). Without --real, the
simulator's run is the tests' Fake, its wave written to a file and read back by the gate's own read_wave() (so
numpy's file reading is the gate's, as in a real run). With --audit, an audit hook prints, at the end, every module
first imported after the first generator started ("LATE: name"), and the machine's PATH, sys.path and whether each
directory on them is writable by this process. The last line is "EXIT n", n the gate's exit code.
"""
import io
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)

argv = sys.argv[1:]
real = "--real" in argv[:argv.index("--")]
audit = "--audit" in argv[:argv.index("--")]
gate_args = argv[argv.index("--") + 1:]

STARTED = []
LATE = []


def hook(event, args):
    if event == "subprocess.Popen" and not STARTED:
        STARTED.append(1)
    elif event == "import" and STARTED and args[0] not in sys.modules:
        LATE.append(args[0])


if audit:
    sys.addaudithook(hook)


def load(name, path):
    m = types.ModuleType(name)
    m.__file__ = path
    sys.modules[name] = m
    with io.open(path, "rb") as f:
        exec(compile(f.read(), path, "exec", dont_inherit=True), m.__dict__)
    return m


saved = list(sys.path)
tests = load("f3tests", os.path.join(HERE, "test_gate_f3.py"))
if sys.path != saved:
    print("RUNNER: the tests' module changed sys.path")
check = tests.check
check.SELF_CHECK = True
# the tests' module and this file are the tests' stand-in, loaded from the tree by their paths: allowed as the gate's own
check.OWN_REAL = getattr(check, "OWN_REAL", set()) | {os.path.realpath(os.path.join(HERE, "test_gate_f3.py")), os.path.realpath(os.path.abspath(__file__)),
                   os.path.realpath(os.path.join(GATE, "stubs", "sst_stub.py"))}
import numpy as np            # noqa: E402  (Python's own; imported before the gate starts, as the gate imports it)
import tempfile               # noqa: E402

FAKE = tests.Fake()
TMP = tempfile.mkdtemp()
np.savetxt(os.path.join(TMP, "warm.txt"), np.zeros((2, 2)))   # numpy's writer's own imports, before the gate starts


def stand_in(job):
    data, t0, extra = FAKE.one(job)
    path = os.path.join(TMP, "w_%d.txt" % os.getpid())
    np.savetxt(path, data)
    return job["key"], (check.read_wave(path) if hasattr(check, "read_wave") else np.atleast_2d(np.loadtxt(path)), t0, extra), None


if not real:
    check.simulate = stand_in
code = check.run(["check.py"] + gate_args)
if audit:
    print("AUDIT python %s" % sys.version.split()[0])
    print("AUDIT uid %s" % (os.getuid() if hasattr(os, "getuid") else "n/a"))
    for name in sorted(set(LATE)):
        print("LATE: %s" % name)
    print("AUDIT late imports: %d" % len(set(LATE)))
    for d in os.environ.get("PATH", "").split(os.pathsep):
        print("PATH %s writable=%s" % (d, os.access(d, os.W_OK) if d else "n/a"))
    for d in sys.path:
        print("SYSPATH %s writable=%s" % (d, os.access(d, os.W_OK) if d and os.path.isdir(d) else "n/a"))
    print("AUDIT multiprocessing start method default: %s" % __import__("multiprocessing").get_start_method(allow_none=True))
print("EXIT %d" % code)
