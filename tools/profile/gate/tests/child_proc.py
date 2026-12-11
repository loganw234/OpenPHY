"""Child of the test of the /proc route: loads the gate's text given as a file in a fresh process, makes a Tool of the
stub that tries to write into /proc/<gate>/fd/1, and lets the Tool's probe start it. The stub records what happened in
its working directory, which is the Tool's scratch directory, as proc_result.txt.

    python -I -B child_proc.py CHECK_COPY.py SCRATCH_DIR
"""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(os.path.dirname(HERE), "check.py")


def main(argv):
    src = open(argv[1], encoding="utf-8").read()
    mod = types.ModuleType("check_under_test")
    mod.__file__ = CHECK
    exec(compile(src, CHECK, "exec"), mod.__dict__)
    mod.Tool(os.path.join(HERE, "proc_stub"), argv[2])
    print("done")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
