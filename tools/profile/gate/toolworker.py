#!/usr/bin/env python3
"""Runs one call of the parcel's liberty.py, or the parcel's profile command, in a process of its own, so that
neither ever runs inside the gate.

    python3 -I -B toolworker.py TOOL_DIR REQUEST.json RESULT.json
    python3 -I -B toolworker.py --profile TOOL_DIR KIT OUT.json STANDS_ON.json

The gate reads RESULT.json and nothing this process prints (its standard output and error are discarded by the
gate). REQUEST.json is {"op": "probe" | "lookup" | "pin_cap", "args": [...]}. RESULT.json is
{"ok": true, "value": number} or {"ok": false, "outside": bool, "type": name, "message": text}, and in both cases
"stands_on": a list of texts (see below); "probe" answers {"ok": true, "value": 1} when liberty.py has lookup,
pin_capacitance_ff and OutsideTableError. Whatever the tool does besides returning (printing, exiting, writing other
files) leaves the gate's verdict alone: the gate's own process holds the verdict and never imports the tool.

The tool must not stand on the gate's own reader. Around the tool's code this process watches for the gate's own
Python files (everything under the gate's directory except this file, and except the tool's own directory when the
tool is a stub kept under the gate's directory):
  - a module that the tool's code brought in whose file lies there;
  - a source or compiled file there that is opened (an import, or a read of the text);
  - the gate's directory itself put on sys.path.
Each is written into "stands_on" (and into STANDS_ON.json for the profile command), and the gate fails by name on
any. It watches and does not block, so that the tool goes on and everything else it does is judged as before.

The watch also sees the processes the tool's code starts in this process through the interpreter (the audit events
subprocess.Popen, os.system, os.exec, os.spawn, os.posix_spawn, os.fork, os.forkpty, os.startfile, and a call of
_posixsubprocess.fork_exec made through the module, which is how multiprocessing's spawn and forkserver start theirs):
each is written into "started" (its command, cut, with the directory it is given when one is). Into "stands_on" as
well, so that the gate fails by name, go: any process a lookup or a probe starts (a Liberty reader needs none); and,
for the profile command, a process that is a Python interpreter (PYTHON_WORD below, or this interpreter's path; a
fork, which is this interpreter again) or that is given the gate's directory to work in or names a path that, taken
against the directory it works in, lies under the gate's directory (names_the_gate). This is a tripwire for an honest
mistake, not a wall: what a child does is not watched, a process started from C below the interpreter raises no
event, and a tool that wants to hide can (README, "What the independence check is").
The profile command is run here (through runpy, as __main__, with its own argv) for the same watch; its standard
output and error are the gate's to read, as before, and its exit code is this process's.

The record (the call's result file, the profile command's stands-on file) is written last, after the tool's code has ended: its threads that are not
daemons are waited for and the exit functions it registered are run while the watch still sees them; then the record
is written, marked "complete", and the process ends at once (os._exit), so nothing of the tool's runs after it. A
tool that ends this process before that (an exit of its own, a signal, os._exit) leaves no whole record, and the gate
fails `run` by name on that (check.read_record).
"""
import importlib.util
import json
import os
import re
import runpy
import sys

WORKER = os.path.realpath(os.path.abspath(__file__))
GATE_DIR = os.path.dirname(WORKER)
CODE_SUFFIXES = (".py", ".pyc", ".pyo", ".pyd", ".so")
MOST = 8      # names kept
STARTS = {"subprocess.Popen", "os.system", "os.exec", "os.spawn", "os.posix_spawn", "os.fork", "os.forkpty", "os.startfile"}
# "python" as a word that starts a program: at the start, or after a blank, a path's "/", a quote, or a shell's separator
# (; & | ( ` and so $( && ||), with or without a space; and ended by the end, a blank, a quote, or one of those separators. Not
# after "=" (an option's value names a language, as in --lang=python, and starts nothing) nor "-" (--python-version), and not
# followed by "-" or a letter (python3-config, python-notes.txt).
PYTHON_WORD = re.compile(r"(?:^|[\s/'\";&|(`])python[0-9.]*(?=$|[\s'\";&|)`])")
# the pieces of a command that may be paths: split at blanks, quotes, shell separators and "=" (an option's value)
PIECES = re.compile(r"[\s'\";&|()`<>=]+|\$\(")


def under(path, root):
    return path == root or path.startswith(root + os.sep)


class Watch(object):
    """What the tool's code touches of the gate's own Python files, from the moment it is started until it is stopped."""

    def __init__(self, tool_dir, any_start_is_a_fault=True):
        self.gate = os.path.normcase(os.path.realpath(GATE_DIR))
        self.worker = os.path.normcase(WORKER)
        tool = os.path.normcase(os.path.realpath(tool_dir))
        # a stub kept under the gate's directory may use its own files; the real tool's directory holds the gate's
        # directory and so allows nothing of it
        self.tool_area = tool if (under(tool, self.gate) and tool != self.gate) else None
        self.found = []
        self.started = []       # every process the tool's code started here: its command, cut
        self.any_start = any_start_is_a_fault
        self.modules_before = set(sys.modules)
        self.path_before = list(sys.path)
        self.active = True
        import atexit
        import threading
        self.threads_before = {t.ident for t in threading.enumerate()}
        self.exit_funcs = []    # what the tool's code gave atexit.register: run by last_of_the_tool while watched
        self._atexit = (atexit, atexit.register, atexit.unregister)

        def register(fn, *a, **k):
            self.exit_funcs.append((fn, a, k))
            return fn

        def unregister(fn):
            self.exit_funcs[:] = [e for e in self.exit_funcs if e[0] != fn]
        atexit.register, atexit.unregister = register, unregister
        sys.addaudithook(self._hook)
        self._watch_fork_exec()

    def _watch_fork_exec(self):
        """multiprocessing's spawn and forkserver start their process by _posixsubprocess.fork_exec, which raises no audit
        event: the function is wrapped here (multiprocessing looks it up on the module at each call), so that such a start is
        seen like any other, and so is a tool's own call of it. A Popen raises its own event, so a call made by the subprocess
        module itself is not written twice. A copy of the function bound before the watch began (subprocess's own name for it
        in some versions, or the tool's) is not wrapped."""
        try:
            import _posixsubprocess
        except ImportError:
            return
        real = _posixsubprocess.fork_exec
        self._fork_exec = (_posixsubprocess, real)
        watch = self

        def fork_exec(*a, **k):
            if watch.active and sys._getframe(1).f_globals.get("__name__") != "subprocess":
                try:
                    watch._started("_posixsubprocess.fork_exec", a)
                except Exception:
                    watch.note("started a process the watch could not read (_posixsubprocess.fork_exec)")
            return real(*a, **k)
        _posixsubprocess.fork_exec = fork_exec

    def forbidden(self, path):
        p = os.path.normcase(os.path.realpath(path))
        if not under(p, self.gate) or p == self.worker:
            return False
        return not (self.tool_area and under(p, self.tool_area))

    def note(self, text):
        if text not in self.found and len(self.found) < MOST:
            self.found.append(text[:200])

    def command_of(self, event, args):
        """The command of a process-starting event, as text."""
        return self.start_of(event, args)[0]

    def start_of(self, event, args):
        """(the command as text, the working directory the process is given or None for this process's own)."""
        if event in ("os.fork", "os.forkpty"):
            return "fork of this interpreter", None
        if event == "os.system":
            return (os.fsdecode(args[0]) if isinstance(args[0], (str, bytes)) else repr(args[0])), None
        cwd = None
        if event == "subprocess.Popen":
            exe, argv, cwd = args[0], args[1], args[2]
        elif event in ("os.exec", "os.posix_spawn"):
            exe, argv = args[0], args[1]
        elif event == "os.spawn":
            exe, argv = args[1], args[2]
        elif event == "_posixsubprocess.fork_exec":
            # fork_exec(args, executable_list, close_fds, pass_fds, cwd, env, ...): the program is argv's (the list of
            # places it is looked for is not the command)
            exe, argv, cwd = None, args[0], args[4]
        else:
            exe, argv = args[0], ()
        if isinstance(argv, (str, bytes)):
            words = [os.fsdecode(argv)]
        else:
            words = [os.fsdecode(a) if isinstance(a, (str, bytes)) else str(a) for a in (argv or ())]
        if isinstance(exe, (str, bytes)):
            e = os.fsdecode(exe)
            if not words or words[0] != e:
                words = [e] + words
        if cwd is not None:
            cwd = os.fsdecode(cwd) if isinstance(cwd, (str, bytes)) else os.fspath(cwd)
        return " ".join(words), cwd

    def is_python(self, event, cmd):
        """A fork is this interpreter again; otherwise a word of the command that is python..., or this interpreter's path."""
        if event in ("os.fork", "os.forkpty"):
            return True
        return bool(PYTHON_WORD.search(cmd)) or sys.executable in cmd or os.path.realpath(sys.executable) in cmd

    def names_the_gate(self, cmd, cwd=None):
        """The process is given the gate's directory (or one under it) to work in, or a piece of its command is a path that,
        taken against the directory it works in, lies there: compared part by part after links and '..' are resolved, so a
        path that only begins with the gate's path (gatekeeper/) is not the gate's."""
        here = os.getcwd()
        where = os.path.join(here, cwd) if cwd else here
        if self.forbidden(where):
            return True
        for piece in PIECES.split(cmd):
            try:
                if piece and self.forbidden(os.path.join(where, os.path.expanduser(piece))):
                    return True
            except ValueError:      # a piece no path can be (a NUL in it)
                continue
        return False

    def _started(self, event, args):
        cmd, cwd = self.start_of(event, args)
        cmd = cmd[:2000]
        shown = cmd[:200] + ("" if cwd is None else " (in %s)" % cwd[:100])
        if shown not in self.started and len(self.started) < MOST:
            self.started.append(shown)
        if self.any_start:
            self.note("started a process, which a Liberty reader does not need: %s" % shown)
        elif self.is_python(event, cmd):
            self.note("started a Python process: %s" % shown)
        elif self.names_the_gate(cmd, cwd):
            self.note("started a process that names the gate's directory: %s" % shown)

    def _hook(self, event, args):
        if not self.active:
            return
        if event in STARTS:
            try:
                self._started(event, args)
            except Exception:
                self.note("started a process the watch could not read (%s)" % event)
            return
        if event != "open":
            return
        try:
            path = args[0]
            if isinstance(path, int):
                return
            path = os.fsdecode(path)
            # GA10 (WA9's finding 5): the name the file is opened by, or the name it resolves to (a link named notes.txt)
            if (path.endswith(CODE_SUFFIXES) or os.path.realpath(path).endswith(CODE_SUFFIXES)) and self.forbidden(path):
                self.note("opened %s" % os.path.relpath(os.path.realpath(path), self.gate).replace(os.sep, "/"))
        except Exception:
            return

    def scan(self):
        """Look at the modules and the path as they are now."""
        for name in sorted(set(sys.modules) - self.modules_before):
            f = getattr(sys.modules.get(name), "__file__", None)
            if isinstance(f, str) and self.forbidden(f):
                self.note("module %s" % name)
        for entry in sys.path:
            if entry in self.path_before or not isinstance(entry, str):
                continue
            if os.path.normcase(os.path.realpath(entry or ".")) == self.gate:
                self.note("the gate's directory is on sys.path")

    def stop(self):
        self.scan()
        self.active = False
        # put back what the watch replaced (the worker ends at once after this; a test that runs the worker in its own
        # process goes on with its own)
        mod, reg, unreg = self._atexit
        mod.register, mod.unregister = reg, unreg
        if getattr(self, "_fork_exec", None):
            self._fork_exec[0].fork_exec = self._fork_exec[1]
        return list(self.found)

    def starts(self):
        return list(self.started)


def last_of_the_tool(watch):
    """Let what the tool's code left running end while the watch still sees it: every thread it started that is not a
    daemon is waited for, and the exit functions it registered (atexit.register, taken by the watch) are run now, last
    first. The worker then ends by os._exit, so nothing of the tool's runs after the watch has written what it saw. A
    daemon thread still running is cut off by that exit; what it starts before the record is written is seen."""
    import threading
    me = threading.current_thread()
    for t in list(threading.enumerate()):
        if t is not me and t.ident not in watch.threads_before and not t.daemon and t.is_alive():
            try:
                t.join()
            except Exception:
                pass
    while watch.exit_funcs:
        fn, a, k = watch.exit_funcs.pop()
        try:
            fn(*a, **k)
        except BaseException:
            pass


def finish(path, record, code):
    """Write what the watch saw, then end this process at once (see last_of_the_tool)."""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(record, f)
    for s in (sys.stdout, sys.stderr):
        try:
            s.flush()
        except Exception:
            pass
    if END is not None:
        END(code)
    return code     # run in another process's own interpreter (the tests): its caller goes on


END = None          # os._exit when this file is the worker process itself (below)


def profile(tool_dir, kit, out, stands_path):
    """The parcel's write_profile.py as __main__, watched; ends this process with the command's exit code."""
    watch = Watch(tool_dir, any_start_is_a_fault=False)
    code = 0
    try:
        script = os.path.join(tool_dir, "write_profile.py")
        sys.argv = [script, kit, out]
        try:
            runpy.run_path(script, run_name="__main__")
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
            if not isinstance(exc.code, (int, type(None))):
                print(exc.code, file=sys.stderr)
        except BaseException:
            import traceback
            traceback.print_exc()
            code = 1
        last_of_the_tool(watch)
    finally:
        found = watch.stop()
        record = {"stands_on": found, "started": watch.starts(), "complete": True}
    return finish(stands_path, record, code if 0 <= code < 256 else 1)


def main(argv):
    if argv[1] == "--profile":
        return profile(*argv[2:6])
    tool_dir, req_path, res_path = argv[1:4]
    with open(req_path, encoding="utf-8") as f:
        req = json.load(f)
    sys.path.insert(0, tool_dir)
    watch = Watch(tool_dir)
    res = {"ok": False, "outside": False, "type": "NoAnswer", "message": "the tool gave no answer"}
    try:
        spec = importlib.util.spec_from_file_location("liberty_under_test", os.path.join(tool_dir, "liberty.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if req["op"] == "probe":
            missing = [n for n in ("lookup", "pin_capacitance_ff", "OutsideTableError") if not hasattr(mod, n)]
            if missing:
                res = {"ok": False, "outside": False, "type": "MissingName", "message": "liberty.py has no " + ", ".join(missing)}
            else:
                res = {"ok": True, "value": 1}
        else:
            try:
                fn = mod.lookup if req["op"] == "lookup" else mod.pin_capacitance_ff
                res = {"ok": True, "value": float(fn(*req["args"]))}
            except BaseException as exc:
                res = {"ok": False, "outside": isinstance(exc, mod.OutsideTableError), "type": type(exc).__name__,
                       "message": str(exc)[:2000]}
    except BaseException as exc:
        res = {"ok": False, "outside": False, "type": type(exc).__name__, "message": str(exc)[:2000]}
    last_of_the_tool(watch)
    res["stands_on"] = watch.stop()
    res["started"] = watch.starts()
    res["complete"] = True
    return finish(res_path, res, 0)


if __name__ == "__main__":
    END = os._exit
    sys.exit(main(sys.argv))
