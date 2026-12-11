"""Is a fresh run the kept one, as gates/run compares them?  python3 -I -B kept_same.py KEPT FRESH [FRESH ...]

Each FRESH file is compared with KEPT after gates/run's own steady() (the time in " in N s" and the python line masked).
Prints one line per file, "same" or the first lines that differ; exits 1 if any differs."""
import difflib
import importlib.machinery
import importlib.util
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))


def steady_of_gates_run():
    loader = importlib.machinery.SourceFileLoader("gates_run_kept", os.path.join(ROOT, "gates", "run"))
    spec = importlib.util.spec_from_loader("gates_run_kept", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod.steady


def main(argv):
    steady = steady_of_gates_run()
    kept = steady(open(argv[0], encoding="utf-8").read())
    bad = 0
    for path in argv[1:]:
        fresh = steady(open(path, encoding="utf-8").read())
        if fresh == kept:
            print("same     %s against %s (%d lines)" % (path, argv[0], len(kept)))
        else:
            bad += 1
            print("DIFFERS  %s against %s" % (path, argv[0]))
            for line in list(difflib.unified_diff(kept, fresh, lineterm="", n=0))[:12]:
                print("    " + line[:200])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
