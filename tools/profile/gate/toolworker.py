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

The watch also sees every process the tool's code starts in this process (the interpreter's audit events
subprocess.Popen, os.system, os.exec, os.spawn, os.posix_spawn, os.fork, os.forkpty, os.startfile): each is written
into "started" (its command, cut). Into "stands_on" as well, so that the gate fails by name, go: any process a
lookup or a probe starts (a Liberty reader needs none); and, for the profile command, a process that is a Python
interpreter (its program, or a word of its command, is python...; a fork, which is this interpreter again) or whose
command names a path under the gate's directory. This is a tripwire for an honest mistake, not a wall: what a
child does is not watched (a process started by a library in C, below the interpreter, raises no event), and a
tool that wants to hide can (README, "What the independence check is").
The profile command is run here (through runpy, as __main__, with its own argv) for the same watch; its standard
output and error are the gate's to read, as before, and its exit code is this process's.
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
PYTHON_WORD = re.compile(r"(?:^|[\s/'\"=])python[0-9.]*(?:$|[\s'\"])")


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
        sys.addaudithook(self._hook)

    def forbidden(self, path):
        p = os.path.normcase(os.path.realpath(path))
        if not under(p, self.gate) or p == self.worker:
            return False
        return not (self.tool_area and under(p, self.tool_area))

    def note(self, text):
        if text not in self.found and len(self.found) < MOST:
            self.found.append(text[:200])

    def command_of(self, event, args):
        """The command of a process-starting audit event, as text."""
        if event in ("os.fork", "os.forkpty"):
            return "fork of this interpreter"
        if event == "os.system":
            return os.fsdecode(args[0]) if isinstance(args[0], (str, bytes)) else repr(args[0])
        if event in ("subprocess.Popen", "os.exec", "os.posix_spawn"):
            exe, argv = args[0], args[1]
        elif event == "os.spawn":
            exe, argv = args[1], args[2]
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
        return " ".join(words)

    def is_python(self, event, cmd):
        """A fork is this interpreter again; otherwise a word of the command that is python..., or this interpreter's path."""
        if event in ("os.fork", "os.forkpty"):
            return True
        return bool(PYTHON_WORD.search(cmd)) or sys.executable in cmd or os.path.realpath(sys.executable) in cmd

    def names_the_gate(self, cmd):
        return GATE_DIR in cmd or self.gate in cmd

    def _started(self, event, args):
        cmd = self.command_of(event, args)[:200]
        if cmd not in self.started and len(self.started) < MOST:
            self.started.append(cmd)
        if self.any_start:
            self.note("started a process, which a Liberty reader does not need: %s" % cmd)
        elif self.is_python(event, cmd):
            self.note("started a Python process: %s" % cmd)
        elif self.names_the_gate(cmd):
            self.note("started a process that names the gate's directory: %s" % cmd)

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
            if path.endswith(CODE_SUFFIXES) and self.forbidden(path):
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
        return list(self.found)

    def starts(self):
        return list(self.started)


def profile(tool_dir, kit, out, stands_path):
    """The parcel's write_profile.py as __main__, watched; returns the exit code."""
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
    finally:
        found = watch.stop()
        with open(stands_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"stands_on": found, "started": watch.starts()}, f)
    return code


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
    res["stands_on"] = watch.stop()
    res["started"] = watch.starts()
    with open(res_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
