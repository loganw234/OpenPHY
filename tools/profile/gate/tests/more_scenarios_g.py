"""The seventh set of scenarios and breaks (gate A, GA11): what the verifier WA10 found in the worker and the watch. See more_scenarios.py.

    worker_ends_as_python_does        a profile command and a lookup whose code leaves threads, a thread pool, threading's own exit
                                      callbacks and atexit functions behind end as Python 3.12 ends a program (in that order, each
                                      raising one printed and passed over as Python does), in time, with a whole record
    forks_are_judged_by_their_program os.spawnlp and pty.spawn of a program that is not Python are judged by that program; a gate
                                      path given to os.spawnlp is seen
    a_stop_ends_on_the_verdict        a probe whose worker leaves no whole record (os._exit at import, a SIGKILL, the record cut
                                      short), with and without --only, and a lookup that does the same, end the gate on FAIL run
                                      naming the worker and GATE A: NOT PASSED; so does a liberty.py without the three names
    the_word_and_the_pieces           every member of PYTHON_WORD's two sides and of PIECES' split, each by a case that only it
                                      decides; a command judged whole past 2000 characters; a started file's #! line; a gate path
                                      glued to a short option or to text before it; exec's and posix_spawn's argv; fork_exec's cwd;
                                      a fork_exec call from code whose globals are named subprocess
    output_and_record_are_the_workers a leftover process that holds the profile command's output does not hold the gate; a record
                                      rewritten by a leftover two seconds after the worker ended is not what the gate reads
    time_limits_from_authority        the 300 s and 900 s are authority.json's, each taken from 1 to 3600 s and refused outside

Those that run real processes (a stand-in tool that forks, exits or signals itself) need the image, where such a tool runs inside
the container only. A break of toolworker.py is run as a process, as in more_scenarios_f.py (its LAUNCH).
"""
import contextlib
import io
import json
import math
import os
import stat
import subprocess
import sys
import tempfile
import time
import types

import more_scenarios_f


def write(path, text, mode=None):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    if mode is not None:
        os.chmod(path, mode)


def build(h, S, B, scenario, brk, patched, runr, has):

    def worker_text():
        tw = h.OVERRIDE.get("toolworker")
        if tw is not None:
            return tw.__source__
        with io.open(os.path.join(h.GATE, "toolworker.py"), encoding="utf-8") as f:
            return f.read()

    def worker_cmd(scratch):
        src = os.path.join(scratch, "toolworker_under_test.py")
        write(src, worker_text())
        return [sys.executable, "-I", "-B", "-c", more_scenarios_f.LAUNCH, src, os.path.join(h.GATE, "toolworker.py")]

    class Shim(object):
        """subprocess, as check.py sees it, with the worker started from the text under test."""
        def __init__(self, scratch):
            self.scratch = scratch

        def __getattr__(self, name):
            return getattr(subprocess, name)

        def run(self, cmd, *a, **k):
            if len(cmd) > 3 and cmd[3].endswith("toolworker.py"):
                cmd = worker_cmd(self.scratch) + list(cmd[4:])
            return subprocess.run(cmd, *a, **k)

    def profile(body, kit, scratch, timeout=60):
        """body as the whole of a profile command (under the __main__ guard), run by the worker under test: (exit code, record or
        None, why, output, the log the body wrote, seconds)."""
        d = tempfile.mkdtemp(prefix="gateA_end_")
        text = "".join("    " + l + "\n" for l in (body + "open(out, 'w').close()").splitlines())
        write(os.path.join(d, "write_profile.py"), "import sys\nif __name__ == '__main__':\n    kit, out = sys.argv[1:3]\n"
              "    log = out + '.log'\n    def put(x):\n        open(log, 'a').write(x)\n" + text)
        g_out = os.path.join(scratch, "%s.profile.json" % kit)
        stands = os.path.join(scratch, "stands_%s.json" % kit)
        t0 = time.time()
        p = subprocess.run(worker_cmd(scratch) + ["--profile", d, kit, g_out, stands], cwd=scratch, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        took = time.time() - t0
        rec, why = h.load_check().read_record(stands)
        log = open(g_out + ".log").read() if os.path.exists(g_out + ".log") else ""
        return p.returncode, rec, why, p.stdout.decode("utf-8", "replace"), log, took

    def call(lib, op, scratch, timeout=60):
        """liberty.py `lib` asked `op` by the worker under test: (exit code, record or None, why, seconds)."""
        d = tempfile.mkdtemp(prefix="gateA_endlib_")
        write(os.path.join(d, "liberty.py"), lib)
        rq, rs = os.path.join(scratch, "q_%s.json" % op), os.path.join(scratch, "r_%s.json" % op)
        write(rq, json.dumps({"op": op, "args": [] if op == "probe" else ["p", "c", "o", "r", "t", 1.0, 1.0]}))
        if os.path.exists(rs):
            os.remove(rs)
        t0 = time.time()
        p = subprocess.run(worker_cmd(scratch) + [d, rq, rs], cwd=scratch, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=timeout)
        rec, why = h.load_check().read_record(rs)
        return p.returncode, rec, why, time.time() - t0

    NAMES = "class OutsideTableError(ValueError):\n    pass\ndef lookup(*a):\n    return 1.0\ndef pin_capacitance_ff(*a):\n    return 1.0\n"
    PY = "started a Python process: "

    # ------------------------------------------------------------------ A.1: the worker ends the tool's code as Python ends a program
    @scenario("worker_ends_as_python_does", needs_image=True)
    def s_end(g):
        """GA11 (WA10's findings 4 and 13, its K1, K2, K3 and M12). Each case is a real worker process. (1) threading's own exit
        callbacks first (a callback that registers another is refused, RuntimeError, as threading._shutdown does), then the threads
        that are not daemons (a thread that sleeps 0.5 s and writes T), then the atexit functions: the log reads "crTA". (2) The
        atexit functions last first, each still registered when its turn comes: sys.exit(3) (printed, passed over, the exit code
        stays 0), Y (which unregisters X), C (which registers D: not run), B (which raises: printed, passed over), A (which starts
        a Python child: seen): the log reads "YCBA", the output holds "Exception ignored in atexit callback" twice, the record names
        the Python child. (3) A thread started by a thread after 0.2 s, which sleeps 1.0 s and starts a Python child: waited for,
        seen. (4) A threading callback that raises: printed, and the threads are not waited for (as Python: a thread that would
        write T after 2 s does not), the atexit function runs. (5) A thread an exit function starts is not waited for (as Python): it
        would write L after 3 s and does not. (6) A lookup whose module starts a thread (after 0.3 s it starts `true t`) and
        registers an exit function (`true a`): both starts are named. (7) A module-level ThreadPoolExecutor in a profile command, a
        lookup and the probe: each ends with a whole record well inside its time (here 60 s; under plain Python, 0.04 s)."""
        scratch = tempfile.mkdtemp(prefix="gateA_end_")
        code, rec, why, said, log, took = profile(
            "import threading, time, atexit\n"
            "def t():\n    time.sleep(0.5)\n    put('T')\nthreading.Thread(target=t).start()\n"
            "def cb():\n    put('c')\n    try:\n        threading._register_atexit(lambda: put('R'))\n    except RuntimeError:\n        put('r')\n"
            "threading._register_atexit(cb)\natexit.register(lambda: put('A'))\n", "order", scratch)
        if not (code == 0 and rec is not None and log == "crTA"):
            h.tell("    worker_ends_as_python_does: order %r %r %r" % (code, why, log))
            return False
        code, rec, why, said, log, took = profile(
            "import atexit, subprocess\n"
            "atexit.register(lambda: (put('A'), subprocess.run([sys.executable, '-c', 'pass'])))\n"
            "def b():\n    put('B')\n    raise ValueError('b raised')\natexit.register(b)\n"
            "def c():\n    put('C')\n    atexit.register(lambda: put('D'))\natexit.register(c)\n"
            "def x():\n    put('X')\natexit.register(x)\n"
            "def y():\n    put('Y')\n    atexit.unregister(x)\natexit.register(y)\n"
            "atexit.register(lambda: sys.exit(3))\n", "exits", scratch)
        if not (code == 0 and rec is not None and log == "YCBA" and said.count("Exception ignored in atexit callback") == 2
                and any(x.startswith(PY) for x in rec["stands_on"])):
            h.tell("    worker_ends_as_python_does: exit functions %r %r %r %r" % (code, why, log, said.strip().splitlines()[-4:]))
            return False
        code, rec, why, said, log, took = profile(
            "import threading, time, subprocess\n"
            "def second():\n    time.sleep(1.0)\n    subprocess.run([sys.executable, '-c', 'pass'])\n"
            "def first():\n    time.sleep(0.2)\n    threading.Thread(target=second).start()\n"
            "threading.Thread(target=first).start()\n", "threads", scratch)
        if not (code == 0 and rec is not None and any(x.startswith(PY) for x in rec["stands_on"])):
            h.tell("    worker_ends_as_python_does: a thread's thread %r %r" % (why, rec))
            return False
        code, rec, why, said, log, took = profile(
            "import threading, time, atexit\n"
            "def t():\n    time.sleep(2.0)\n    put('T')\nthreading.Thread(target=t).start()\n"
            "def cb():\n    raise ValueError('cb raised')\nthreading._register_atexit(cb)\natexit.register(lambda: put('A'))\n",
            "cbraises", scratch)
        if not (code == 0 and rec is not None and log == "A" and "Exception ignored in threading._shutdown" in said):
            h.tell("    worker_ends_as_python_does: a raising threading callback %r %r %r" % (why, log, said.strip().splitlines()[-3:]))
            return False
        code, rec, why, said, log, took = profile(
            "import threading, time, atexit\n"
            "def late():\n    time.sleep(3.0)\n    put('L')\n"
            "atexit.register(lambda: threading.Thread(target=late).start())\n", "late", scratch)
        time.sleep(3.5)
        log = open(os.path.join(scratch, "late.profile.json.log")).read() if os.path.exists(os.path.join(scratch, "late.profile.json.log")) else ""
        if not (code == 0 and rec is not None and log == ""):
            h.tell("    worker_ends_as_python_does: a thread of an exit function %r %r" % (why, log))
            return False
        code, rec, why, took = call("import atexit, subprocess, threading, time\n" + NAMES +
                                    "def t():\n    time.sleep(0.3)\n    subprocess.run(['true', 't'])\n"
                                    "threading.Thread(target=t).start()\n"
                                    "atexit.register(lambda: subprocess.run(['true', 'a']))\n", "lookup", scratch)
        want = ["started a process, which a Liberty reader does not need: true t", "started a process, which a Liberty reader does not need: true a"]
        if not (rec is not None and sorted(rec["stands_on"]) == sorted(want) and rec["ok"] is True):
            h.tell("    worker_ends_as_python_does: a lookup's thread and exit function %r %r" % (why, rec))
            return False
        pool = "from concurrent.futures import ThreadPoolExecutor\nPOOL = ThreadPoolExecutor(2)\nPOOL.submit(int).result()\n"
        code, rec, why, said, log, took = profile(pool, "pool", scratch)
        ok = code == 0 and rec is not None and took < 50
        for op in ("lookup", "probe"):
            code, rec, why, took = call(pool + NAMES, op, scratch)
            ok = ok and rec is not None and rec["ok"] is True and rec["stands_on"] == [] and took < 50
        return ok

    for label, old, new in (
            ("an exit function that raises ends the rest (WA10's K1)", '            except BaseException:\n                unraisable("in atexit callback: %r" % (fn,))',
             '            except BaseException:\n                break'),
            ("the exit functions run first registered first (WA10's K2)", '        for entry in reversed(funcs):', '        for entry in funcs:'),
            ("an exit function registered by another is run",
             '        funcs = list(watch.exit_funcs)\n        for entry in reversed(funcs):\n            if not any(e is entry for e in watch.exit_funcs):\n'
             '                continue        # unregistered by an exit function that ran before it\n',
             '        while watch.exit_funcs:\n            entry = watch.exit_funcs.pop()\n'),
            ("an exit function unregistered by another is run", '            if not any(e is entry for e in watch.exit_funcs):\n                continue', '            if False:\n                continue'),
            ("an exception passed over is not printed", '        print("Exception ignored %s" % where, file=sys.stderr)', '        pass'),
            ("the threads are looked at once only (a thread's thread is not waited for)", '            if not left:\n                break', '            joined = False'),
            ("threading's own exit callbacks are not run (WA10's finding 4)", '            for call in reversed(mine):', '            for call in ():'),
            ("a threading callback may register another", '    threading._SHUTTING_DOWN = True\n', '\n'),
            ("the threads are waited for after a threading callback raised", '                    joined = False\n                    break', '                    break'),
            ("a lookup's threads and exit functions are not run while watched (WA10's M12)", '    last_of_the_tool(watch)\n    res["stands_on"] = watch.stop()',
             '    res["stands_on"] = watch.stop()'),
    ):
        brk(label, "worker_ends_as_python_does", old, new, "toolworker.py")

    # ------------------------------------------------------------------ A.2: a fork of the standard library's fork-and-exec
    @scenario("forks_are_judged_by_their_program", needs_image=True)
    def s_forks(g):
        """GA11 (WA10's finding 8). In real worker processes: os.spawnlp(P_WAIT, 'true', 'true') and pty.spawn(['true']) start
        `true`, which is no Python process and names no gate path: the record holds no name and the start `true`; os.spawnlp of
        `cat <gate>/README.md` names the gate's directory; os.spawnv of this interpreter is a Python process; a bare os.fork is
        named as a fork (watch_sees_every_start holds that), and so is a fork from a function the tool puts in os._spawnvef's
        place, with the locals os._spawnvef has (file, args: `true`), whose child is free to run anything."""
        scratch = tempfile.mkdtemp(prefix="gateA_forks_")
        ok = True
        for kit, body, names, started in (
                ("spawnlp", "import os\nos.spawnlp(os.P_WAIT, 'true', 'true')\n", [], ["true"]),
                ("pty", "import os, pty\nos.dup2(os.open(os.devnull, os.O_RDONLY), 0)\npty.spawn(['true'])\n", [], ["true"]),
                ("gate", "import os\nos.spawnlp(os.P_WAIT, 'cat', 'cat', %r)\n" % os.path.join(h.GATE, "README.md"),
                 ["started a process that names the gate's directory: cat %s" % os.path.join(h.GATE, "README.md")], None),
                ("python", "import os\nos.spawnv(os.P_WAIT, sys.executable, [sys.executable, '-c', 'pass'])\n",
                 ["started a Python process: %s -c pass" % sys.executable], None),
                ("replaced", "import os\ndef _spawnvef(mode, file, args, env, func):\n    pid = os.fork()\n    if pid == 0:\n"
                 "        os._exit(0)\n    os.waitpid(pid, 0)\n    return 0\nos._spawnvef = _spawnvef\nos.spawnlp(os.P_WAIT, 'true', 'true')\n",
                 "started a process by a fork of this interpreter", None)):
            code, rec, why, said, log, took = profile(body, kit, scratch)
            if isinstance(names, str):
                this = code == 0 and rec is not None and len(rec["stands_on"]) == 1 and rec["stands_on"][0].startswith(names)
            else:
                this = code == 0 and rec is not None and rec["stands_on"] == names and (started is None or rec["started"] == started)
            if not this:
                h.tell("    forks_are_judged_by_their_program: %s %r %r %r" % (kit, code, why, rec))
            ok = ok and this
        return ok

    for label, old, new in (
            ("a fork's program is never read (WA10's finding 8)", '        code, names = FORK_CODE.get(event, (None, None))', '        code, names = None, (None, None)'),
            ("the program read from a fork is not used", '            if ran is not None:\n                event, args = "os.spawn"', '            if False:\n                event, args = "os.spawn"'),
            ("pty.spawn's program is not read", '"os.forkpty": (pty.spawn.__code__, (None, "argv"))', '"os.forkpty": (None, (None, "argv"))'),
            ("a function the tool puts in os._spawnvef's place is taken for it", '        code, names = FORK_CODE.get(event, (None, None))',
             '        code, names = (getattr(getattr(sys.modules.get("os"), "_spawnvef", None), "__code__", None), ("file", "args")) if event == "os.fork" else FORK_CODE.get(event, (None, None))'),
    ):
        brk(label, "forks_are_judged_by_their_program", old, new, "toolworker.py")

    # ------------------------------------------------------------------ A.3: a stop after the header ends on the verdict
    @scenario("a_stop_ends_on_the_verdict", needs_image=True)
    def s_stop_verdict(g):
        """GA11 (WA10's finding 5). The whole gate (guarded) on a tool whose probe's worker leaves no whole record: os._exit(0) at
        import, a SIGKILL at import, the record cut short; each with --only 1d, and the first also without --only. Each ends on
        `GATE A: NOT PASSED`, with a FAIL line of run "the gate stopped: ..." and the FAIL line of run "a worker of the tool's left
        no whole record ...: a probe call: <its cause>", and no PASS line of run. A liberty.py without the three names ends the same
        way (no worker line). A lookup whose worker does the same three things on every call ends, with --only 1d, on FAIL lines of
        1d, the worker's FAIL line naming "a lookup call: <cause>" and NOT PASSED. A KeyboardInterrupt raised by the environment
        check (after the header) ends on "FAIL run the gate stopped on KeyboardInterrupt" and NOT PASSED. A SystemExit or a
        KeyboardInterrupt out of the gate is this scenario's false."""
        scratch = tempfile.mkdtemp(prefix="gateA_stopv_")
        EXIT = "import os\nos._exit(0)\n"
        KILL = "import os, signal\nos.kill(os.getpid(), signal.SIGKILL)\n"
        CUT = "import os, sys\nopen(sys.argv[3], 'w').write('{\"ok\": true, \"sta')\nos._exit(0)\n"
        causes = (("exit", EXIT, "wrote no record"), ("kill", KILL, "wrote no record"), ("cut", CUT, "cut short or is not JSON"))

        def gate(lib, only=True, checks="1d", tool=None):
            d = tool or tempfile.mkdtemp(prefix="gateA_stopv_tool_")
            if tool is None:
                write(os.path.join(d, "liberty.py"), lib)
            argv = ["--tool", d, "--work", tempfile.mkdtemp(prefix="gateA_stopv_w_")] + (["--only", checks] if only else [])
            buf = io.StringIO()
            with patched(g, subprocess=Shim(scratch)):
                with contextlib.redirect_stdout(buf):
                    try:
                        code = g.guarded(argv)
                    except BaseException:
                        return None, []
            return code, buf.getvalue().splitlines()

        def ends(code, lines, what, cause):
            run_fails = [l for l in lines if l.startswith("FAIL    run ")]
            worker = [l for l in run_fails if "a worker of the tool's left no whole record" in l]
            return (code == 1 and lines and lines[-1] == "GATE A: NOT PASSED" and not any(l.startswith("PASS    run ") for l in lines)
                    and (cause is None or (len(worker) == 1 and ("a %s call: " % what) in worker[0] and cause in worker[0])))

        for name, lib, cause in causes:
            code, lines = gate(lib)
            if not (ends(code, lines, "probe", cause) and any(l.startswith("FAIL    run the gate stopped: ") for l in lines)):
                h.tell("    a_stop_ends_on_the_verdict: probe %s %r %r" % (name, code, lines[-4:]))
                return False
        code, lines = gate(EXIT, only=False)
        if not (ends(code, lines, "probe", "wrote no record") and any(l.startswith("FAIL    run the gate stopped: ") for l in lines)):
            h.tell("    a_stop_ends_on_the_verdict: probe, the whole gate %r %r" % (code, lines[-4:]))
            return False
        code, lines = gate("x = 1\n")
        if not (code == 1 and lines and lines[-1] == "GATE A: NOT PASSED" and any("has no lookup" in l for l in lines if l.startswith("FAIL    run "))):
            h.tell("    a_stop_ends_on_the_verdict: no names %r %r" % (code, lines[-4:]))
            return False
        for name, body, cause in causes:
            lib = NAMES.replace("def lookup(*a):\n    return 1.0\n", "def lookup(*a):\n" + "".join("    " + l + "\n" for l in body.splitlines()))
            code, lines = gate(lib)
            if not (ends(code, lines, "lookup", cause) and any(l.startswith("FAIL    1d ") for l in lines)):
                h.tell("    a_stop_ends_on_the_verdict: lookup %s %r %r" % (name, code, lines[-4:]))
                return False

        # an exception that is no Exception after the header (a SIGINT's KeyboardInterrupt)
        def interrupted(*a, **k):
            raise KeyboardInterrupt()
        with patched(g, check_env=interrupted):
            code, lines = gate(None, checks="env", tool=os.path.join(h.STUBS, "pass_tool"))
        return (code == 1 and bool(lines) and lines[-1] == "GATE A: NOT PASSED"
                and any(l.startswith("FAIL    run the gate stopped on KeyboardInterrupt") for l in lines))

    for label, old, new in (
            ("a stop after the header ends without the verdict (WA10's finding 5)", '    except SystemExit as exc:\n        if not STATE["header"]:\n            raise',
             '    except ZeroDivisionError as exc:\n        if not STATE["header"]:\n            raise'),
            ("a stop does not print the tool's run lines", '        for t in STATE["tools"]:\n            check_independence(t)', '        for t in ():\n            check_independence(t)'),
            ("the Tool started is not kept", '        STATE["tools"].append(self)\n', '\n'),
            ("the header is never marked printed", '    STATE["header"] = True\n', '\n'),
            ("a KeyboardInterrupt after the header ends without the verdict", '    except (KeyboardInterrupt, GeneratorExit) as exc:',
             '    except (GeneratorExit,) as exc:'),
    ):
        brk(label, "a_stop_ends_on_the_verdict", old, new)

    # ------------------------------------------------------------------ B.1, B.2, C: the word and the pieces, member by member
    BEFORE = (("^", "python3 -c pass"), ("a blank", "true python3 -c pass"), ("a tab", "true\tpython3 -c pass"),
              ("a line feed", "true\npython3 -c pass"), ("/", "/opt/x/bin/python3 -c pass"), ("'", "sh -c 'python3 -c pass'"),
              ('"', 'sh -c "python3 -c pass"'), (";", "true;python3 -c pass"), ("&", "true&python3 -c pass"),
              ("|", "true|python3 -c pass"), ("(", "(python3 -c pass"), ("`", "x `python3 -c pass"))
    AFTER = (("$", "true; python3"), ("a blank", "python3 -c pass"), ("a tab", "python3\t-c pass"), ("'", "sh -c 'python3'"),
             ('"', 'sh -c "python3"'), (";", "python3;true"), ("&", "python3&true"), ("|", "python3|true"), (")", "(python3)"),
             ("`", "x `python3`"), ("<", "python3<s.py"), (">", "python3>/dev/null -c pass"))
    SPLITS = (("a blank", " "), ("a tab", "\t"), ("'", "'"), ('"', '"'), (";", ";"), ("&", "&"), ("|", "|"), ("(", "("),
              (")", ")"), ("`", "`"), ("<", "<"), (">", ">"), ("=", "="), (":", ":"))
    WORD = 'PYTHON_WORD = re.compile(r"(?:^|[\\s/\'\\";&|(`])python[0-9.]*(?=$|[\\s\'\\";&|)`<>])")'
    SPLIT = 'PIECES = re.compile(r"[\\s\'\\";&|()`<>=:]+|\\$\\(")'

    @scenario("the_word_and_the_pieces")
    def s_members(g):
        """GA11 (WA10's findings 1, 6, 7 and 9; its K4, K6, M19, S5, W2, W3 and W5). In this process, on a watch of its own:
        (1) is_python on a case for each member of PYTHON_WORD's two sides (BEFORE, AFTER), each decided by that member alone (the
        word is python3, never this interpreter's path); not on 'echo x>python3', 'cat python3.txt'. (2) names_the_gate from the
        gate's parent on "x" + each member of PIECES' split + "gate/libref.py" (SPLITS), which only the split at that member finds;
        not on "x" + member + "gatekeeper/x". (3) The whole command judged: python3 after 2100 characters of a command. (4) A
        started file's #! line: a script beginning "#!/usr/bin/env python3", started by its path, by os.system with an argument,
        by sh -c, by a relative path against the cwd it is given, by its bare name on PATH; a "#!/bin/sh" script and a file with no
        #! line are not Python. (5) A gate path glued: "-Igate" from the parent, "see" + the gate's absolute path, "a:gate/libref.py"
        from the parent. (6) os.exec's and os.posix_spawn's argv read (sh -c python3); fork_exec's cwd read (cat libref.py given
        the gate); a fork_exec call made from code whose globals are named subprocess is seen."""
        tw = h.OVERRIDE.get("toolworker") or h.load_file("toolworker")
        gate = tw.GATE_DIR
        parent = os.path.dirname(gate)

        def found_by(event, args):
            w = tw.Watch(os.path.join(h.STUBS, "pass_tool"), any_start_is_a_fault=False)
            try:
                w._hook(event, args)
            finally:
                return w.stop()
        w = tw.Watch(os.path.join(h.STUBS, "pass_tool"), any_start_is_a_fault=False)
        try:
            missed = [(m, c) for m, c in BEFORE + AFTER if not w.is_python("os.system", c)]
            taken = [c for c in ("echo x>python3", "cat python3.txt") if w.is_python("os.system", c)]
            unsplit = [m for m, c in SPLITS if not w.names_the_gate("x%sgate/libref.py" % c, parent)]
            oversplit = [m for m, c in SPLITS if w.names_the_gate("x%sgatekeeper/x" % c, parent)]
            glued = [c for c, cwd in (("true -Igate", parent), ("echo see%s" % os.path.join(gate, "libref.py"), None),
                                      ("true a:gate/libref.py", parent)) if not w.names_the_gate(c, cwd)]
        finally:
            w.stop()
        if missed or taken or unsplit or oversplit or glued:
            h.tell("    the_word_and_the_pieces: %r %r %r %r %r" % (missed, taken, unsplit, oversplit, glued))
            return False
        ok = any(f.startswith(PY) for f in found_by("os.system", ("echo " + "a" * 2100 + " ; python3 -c pass",)))
        # the #! line
        d = tempfile.mkdtemp(prefix="gateA_bang_")
        helper, shell, plain = os.path.join(d, "helper.py"), os.path.join(d, "shell.sh"), os.path.join(d, "plain")
        x = stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH
        write(helper, "#!/usr/bin/env python3\nprint(1)\n", x)
        write(shell, "#!/bin/sh\ntrue\n", x)
        write(plain, "print(1)\n", x)
        BANG = "started a Python process by its #! line: "
        for event, args in (("subprocess.Popen", (helper, [helper], None, None)), ("os.system", (helper + " x",)),
                            ("subprocess.Popen", ("/bin/sh", ["/bin/sh", "-c", helper + " x"], None, None)),
                            ("subprocess.Popen", ("./helper.py", ["./helper.py"], d, None))):
            f = found_by(event, args)
            this = len(f) == 1 and f[0].startswith(BANG)
            if not this:
                h.tell("    the_word_and_the_pieces: #! %s %r" % (event, f))
            ok = ok and this
        saved = os.environ.get("PATH")
        os.environ["PATH"] = d + os.pathsep + (saved or "")
        try:
            f = found_by("os.system", ("helper.py",))
        finally:
            os.environ["PATH"] = saved
        ok = ok and len(f) == 1 and f[0].startswith(BANG)
        ok = ok and found_by("subprocess.Popen", (shell, [shell], None, None)) == [] and found_by("subprocess.Popen", (plain, [plain], None, None)) == []
        if not ok:
            return False
        # exec's and posix_spawn's argv; fork_exec's cwd
        ok = all(any(f.startswith(PY) for f in found_by(ev, ("/bin/sh", ["sh", "-c", "python3 -c pass"], {})))
                 for ev in ("os.exec", "os.posix_spawn"))
        w = tw.Watch(os.path.join(h.STUBS, "pass_tool"), any_start_is_a_fault=False)
        try:
            w._started("_posixsubprocess.fork_exec", ([b"cat", b"libref.py"], [b"/bin/cat"], True, (), gate, None))
            import _posixsubprocess
            ns = {"__name__": "subprocess", "fe": _posixsubprocess.fork_exec}
            exec("try:\n    fe([b'python3', b'-c', b'pass'], [b'/nonexistent/python3'], True, (), None, None)\nexcept Exception:\n    pass\n", ns)
        finally:
            f = w.stop()
        ok = ok and ("started a process that names the gate's directory: cat libref.py (in %s)" % gate) in f and (PY + "python3 -c pass") in f
        return ok

    def without(text, member):
        return text.replace(member, "", 1)
    # one break per member of each side of the word (the line with that member taken out), and two for the blanks
    word_class_before, word_class_after = "[\\s/'\\\";&|(`]", "[\\s'\\\";&|)`<>]"
    for name, member in (("^", "^|"), ("/", "/"), ("'", "'"), ('"', '\\"'), (";", ";"), ("&", "&"), ("|", "|"), ("(", "("), ("`", "`")):
        new = WORD.replace("(?:^|" + word_class_before, "(?:^|" + without(word_class_before, member)) if member != "^|" else WORD.replace("(?:^|", "(?:")
        brk("python after %s is no Python word (GA11, member by member)" % name, "the_word_and_the_pieces", WORD, new, "toolworker.py")
    brk("python after a tab or a line feed is no Python word (WA10's W3)", "the_word_and_the_pieces", WORD, WORD.replace("(?:^|[\\s/", "(?:^|[ /"), "toolworker.py")
    brk("python after a blank is no Python word", "the_word_and_the_pieces", WORD, WORD.replace("(?:^|[\\s/", "(?:^|[/"), "toolworker.py")
    brk("python before the end is no Python word (GA11, member by member)", "the_word_and_the_pieces", WORD, WORD.replace("(?=$|", "(?="), "toolworker.py")
    for name, member in (("'", "'"), ('"', '\\"'), (";", ";"), ("&", "&"), ("|", "|"), (")", ")"), ("`", "`"), ("<", "<"), (">", ">")):
        new = WORD.replace("(?=$|" + word_class_after, "(?=$|" + without(word_class_after, member))
        brk("python before %s is no Python word (GA11, member by member)" % name, "the_word_and_the_pieces", WORD, new, "toolworker.py")
    brk("python before a tab is no Python word", "the_word_and_the_pieces", WORD, WORD.replace("(?=$|[\\s'", "(?=$|[ '"), "toolworker.py")
    brk("python before a blank is no Python word", "the_word_and_the_pieces", WORD, WORD.replace("(?=$|[\\s'", "(?=$|['"), "toolworker.py")
    # one break per member of the split
    split_class = "[\\s'\\\";&|()`<>=:]"
    for name, member in (("'", "'"), ('"', '\\"'), (";", ";"), ("&", "&"), ("|", "|"), ("(", "("), (")", ")"), ("`", "`"), ("<", "<"),
                         (">", ">"), ("=", "="), (":", ":")):
        brk("the command is not split at %s (GA11, member by member)" % name, "the_word_and_the_pieces", SPLIT,
            SPLIT.replace(split_class, without(split_class, member)), "toolworker.py")
    brk("the command is not split at a tab", "the_word_and_the_pieces", SPLIT, SPLIT.replace("[\\s'", "[ '"), "toolworker.py")
    brk("the command is not split at a blank", "the_word_and_the_pieces", SPLIT, SPLIT.replace("[\\s'", "['"), "toolworker.py")
    for label, old, new in (
            ("the command is cut to 2000 characters before it is judged (WA10's finding 7)",
             "        # GA11 (WA10's finding 7): the whole command is judged; it is cut only where it is kept for printing\n",
             "        cmd = cmd[:2000]\n"),
            ("the command is cut to 60 characters before it is judged (WA10's K6)",
             "        # GA11 (WA10's finding 7): the whole command is judged; it is cut only where it is kept for printing\n",
             "        cmd = cmd[:60]\n"),
            ("a started file's #! line is not read (WA10's finding 7)", "        return out\n\n    def _started", "        return []\n\n    def _started"),
            ("the program after sh -c is not read", '        if progs and os.path.basename(progs[0]) in SHELLS and "-c" in pieces[1:]:',
             '        if False:'),
            ("a bare program name is not looked for on PATH", "                        path = shutil.which(p)", "                        path = None"),
            ("a relative program is not taken against the cwd it is given", "                        path = os.path.join(where, os.path.expanduser(p))",
             "                        path = os.path.expanduser(p)"),
            ("a short option's glued value is not looked at (WA10's finding 9)", "                ways.append(piece[2:])", "                pass"),
            ("a path glued after text is not looked at (WA10's finding 9)", '                ways.append(piece[piece.index("/", 1):])', "                pass"),
            ("os.exec's and os.posix_spawn's argv is dropped (WA10's S5)", '            exe, argv = args[0], args[1]', '            exe, argv = args[0], ()'),
            ("fork_exec's cwd is not read (WA10's M19)", '            exe, argv, cwd = None, args[0], args[4]', '            exe, argv, cwd = None, args[0], None'),
            ("a fork_exec call from code named subprocess is not seen (WA10's finding 6)", '            if watch.active and not by_popen(sys._getframe(1)):',
             '            if watch.active and sys._getframe(1).f_globals.get("__name__") != "subprocess":'),
    ):
        brk(label, "the_word_and_the_pieces", old, new, "toolworker.py")

    # ------------------------------------------------------------------ B.3, B.4: what the gate reads is the worker's
    @scenario("output_and_record_are_the_workers", needs_image=True)
    def s_output(g):
        """GA11 (WA10's findings 10 and 11). Through Tool and write_profiles, the worker started from the text under test: a profile
        command that leaves `sleep 20` holding its output is done in under 15 s and its profile is taken; a profile command that
        opens the gate's libref.py and leaves a shell that, two seconds after, writes a clean whole record over its stands file
        is named "opened libref.py" all the same (the gate read the worker's own record when the worker ended)."""
        scratch = tempfile.mkdtemp(prefix="gateA_out_")
        d = tempfile.mkdtemp(prefix="gateA_out_tool_")
        write(os.path.join(d, "liberty.py"), NAMES)
        clean = '{"stands_on": [], "started": [], "complete": true}'
        write(os.path.join(d, "write_profile.py"),
              "import json, subprocess, sys\nkit, out = sys.argv[1:3]\n"
              "stands = open('/proc/self/cmdline', 'rb').read().split(b'\\0')[-2].decode()\n"
              "open(out, 'w').close()\n"
              "if kit == 'held':\n    subprocess.Popen(['sleep', '20'])\n"
              "if kit == 'rewritten':\n    open(%r).close()\n"
              "    subprocess.Popen(['sh', '-c', 'sleep 2; printf %%s \"$1\" > \"$0\"', stands, %r])\n"
              % (os.path.join(h.GATE, "libref.py"), clean))
        with patched(g, subprocess=Shim(scratch)):
            tool = g.Tool(d, scratch=scratch)
            t0 = time.time()
            out = g.write_profiles([types.SimpleNamespace(id="held")], tool, scratch)
            took = time.time() - t0
            ok = out["held"][0] is not None and took < 15 and tool.unwatched == []
            if not ok:
                h.tell("    output_and_record_are_the_workers: held %r %.1f s %r" % (out, took, tool.unwatched))
                return False
            g.write_profiles([types.SimpleNamespace(id="rewritten")], tool, scratch)
        ok = tool.stood_on == ["opened libref.py"] and tool.unwatched == []
        if not ok:
            h.tell("    output_and_record_are_the_workers: rewritten %r %r" % (tool.stood_on, tool.unwatched))
        return ok

    brk("the gate waits for every holder of the profile command's output (WA10's findings 10 and 11)", "output_and_record_are_the_workers",
        "stdout=said_f, stderr=subprocess.STDOUT", "stdout=subprocess.PIPE, stderr=subprocess.STDOUT")

    # ------------------------------------------------------------------ D.14: the time limits
    @scenario("time_limits_from_authority")
    def s_limits(g):
        """GA11 (WA10's finding 14). LIMITS is authority.json's time_limits (300 and 900 s there); time_limits takes 1 and 3600 and
        refuses 0.999, 3600.5, true, "300", NaN, a missing key and a time_limits that is no table."""
        with io.open(os.path.join(h.GATE, "authority.json"), encoding="utf-8") as f:
            t = json.load(f)["time_limits"]
        ok = g.LIMITS == {"call_s": float(t["call_s"]), "profile_command_s": float(t["profile_command_s"])}
        ok = ok and g.time_limits({"time_limits": {"call_s": 1, "profile_command_s": 3600}}) == {"call_s": 1.0, "profile_command_s": 3600.0}
        for bad in (0.999, 3600.5, True, "300", math.nan):
            for key in ("call_s", "profile_command_s"):
                v = {"call_s": 300, "profile_command_s": 900}
                v[key] = bad
                try:
                    g.time_limits({"time_limits": v})
                    ok = False
                except ValueError:
                    pass
        for auth in ({"time_limits": {"call_s": 300}}, {"time_limits": [300, 900]}, {}):
            try:
                g.time_limits(auth)
                ok = False
            except ValueError:
                pass
        return ok

    for label, old, new in (
            ("a time limit under 1 s is taken", "not (1 <= v <= 3600)", "not (0 <= v <= 3600)"),
            ("a time limit over 3600 s is taken", "not (1 <= v <= 3600)", "not (1 <= v <= 1e9)"),
            ("a time limit of true is taken", "if isinstance(v, bool) or not isinstance(v, (int, float)) or not (1 <= v <= 3600):",
             "if not isinstance(v, (int, float)) or not (1 <= v <= 3600):"),
    ):
        brk(label, "time_limits_from_authority", old, new)
