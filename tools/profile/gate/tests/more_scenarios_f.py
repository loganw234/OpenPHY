"""The sixth set of scenarios and breaks (gate A, GA10): what the verifier WA9 found unheld in the watch. See more_scenarios.py.

    worker_record_is_whole        a call or a profile command whose worker leaves no whole record (the tool exits 0 or 1 by
                                  os._exit, kills its own process, cuts the record short, or has it removed) fails `run` by
                                  name; a tool that writes a whole record itself is not seen (stated); a whole record passes
    watch_sees_every_start        in a worker process of its own, each way the standard library starts a process, with a Python
                                  child: multiprocessing by fork, spawn and forkserver, a ProcessPoolExecutor on each,
                                  multiprocessing.util.spawnv_passfds (_posixsubprocess.fork_exec), os.spawnv, os.spawnvp,
                                  os.spawnl, os.posix_spawn, os.posix_spawnp, os.system, os.popen, pty.spawn, subprocess with an
                                  executable other than argv[0], os.fork, os.execv (the worker replaced: no record); a start from a
                                  thread that outlives the command and from an exit function is seen; the worker ends at once
                                  after its record
    python_and_the_gate_by_word   is_python on python after each shell separator, with and without a space, on each side, and on
                                  the honest commands (--lang=python, python-notes.txt, python3-config, --python-version);
                                  names_the_gate for the gate's directory by a relative path, by the working directory, by '..',
                                  by a link, and not for a directory that only begins with the gate's path (gatekeeper/)

These run real processes (a stand-in tool that forks, exits or signals itself), so they need the image, where such a tool runs
inside the container only. A break of toolworker.py is run as a process: the broken text is started with its __file__ set to the
gate's toolworker.py (launch below), so that it is the gate's directory it watches.
"""
import io
import json
import os
import subprocess
import sys
import tempfile
import types

# runs a toolworker text (argv[1]) as the gate's toolworker.py (argv[2]) with the rest of argv as its own
LAUNCH = ("import sys\nsrc, real = sys.argv[1], sys.argv[2]\nsys.argv = [real] + sys.argv[3:]\n"
          "g = {'__name__': '__main__', '__file__': real, '__builtins__': __builtins__}\n"
          "exec(compile(open(src, encoding='utf-8').read(), real, 'exec'), g)\n")


def write(path, text):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def build(h, S, B, scenario, brk, patched, runr, has):

    def worker_text():
        tw = h.OVERRIDE.get("toolworker")
        if tw is not None:
            return tw.__source__
        with io.open(os.path.join(h.GATE, "toolworker.py"), encoding="utf-8") as f:
            return f.read()

    def worker_cmd(scratch):
        """The command that starts the worker as it is now (with a break of toolworker.py, if one is written in)."""
        src = os.path.join(scratch, "toolworker_under_test.py")
        write(src, worker_text())
        return [sys.executable, "-I", "-B", "-c", LAUNCH, src, os.path.join(h.GATE, "toolworker.py")]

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

    def profile_record(tool_dir, kit, scratch):
        """The worker run as the profile command for one kit; (its exit code, its record or None, why, its output)."""
        g_out = os.path.join(scratch, "%s.profile.json" % kit)
        stands = os.path.join(scratch, "stands_%s.json" % kit)
        p = subprocess.run(worker_cmd(scratch) + ["--profile", tool_dir, kit, g_out, stands], cwd=scratch, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        rec, why = h.load_check().read_record(stands)
        return p.returncode, rec, why, p.stdout.decode("utf-8", "replace")

    # ------------------------------------------------------------------ B: a worker that ends before writing
    LIB = ("import os, signal, sys\nclass OutsideTableError(ValueError):\n    pass\n"
           "def pin_capacitance_ff(*a):\n    return 1.0\n"
           "def lookup(path, cell, o, r, t, s, l):\n"
           "    if s == 1.0:\n        os._exit(0)\n"
           "    if s == 2.0:\n        os._exit(1)\n"
           "    if s == 3.0:\n        os.kill(os.getpid(), signal.SIGKILL)\n"
           "    if s == 4.0:\n        open(sys.argv[3], 'w').write('{\"ok\": true, \"value\": 1, \"stands_on\": [], \"sta')\n        os._exit(0)\n"
           "    if s == 5.0:\n        open(sys.argv[3], 'w').write('{\"ok\": true, \"value\": 9.0, \"stands_on\": [], \"started\": [], \"complete\": true}')\n"
           "        os._exit(0)\n"
           "    return 2.0\n")
    WP = ("import json, os, signal, subprocess, sys\nkit, out = sys.argv[1:3]\n"
          "stands = open('/proc/self/cmdline', 'rb').read().split(b'\\0')[-2].decode()\n"
          "json.dump({'x': 1}, open(out, 'w'))\n"
          "if kit == 'exit0':\n    os._exit(0)\n"
          "if kit == 'exit1':\n    os._exit(1)\n"
          "if kit == 'signal':\n    os.kill(os.getpid(), signal.SIGKILL)\n"
          "if kit == 'cut':\n    open(stands, 'w').write('{\"stands_on\": [], \"sta')\n    os._exit(0)\n"
          "if kit == 'removed':\n    subprocess.Popen(['sh', '-c', 'sleep 1; rm -f \"$0\"', stands])\n")

    @scenario("worker_record_is_whole", needs_image=True)
    def s_record(g):
        """GA10 (WA9's finding 2). A tool whose lookup ends the worker before the record is written (os._exit(0), os._exit(1), a
        SIGKILL to itself) or cuts the record short gives no answer, and the call is kept as unwatched by its cause; one that writes a
        whole record itself and exits is taken (stated: a tool written to get round the watch can); a call that returns is watched.
        The same for the profile command: exit 0 and 1 by os._exit, a SIGKILL, the record cut short; a command that ends normally
        leaves a whole record, and so does one whose child removes the record a second after the worker has ended (GA11: the gate
        reads the record when the worker ends, not when every holder of the output has let it go). check_independence then fails
        `run` by name, with each cause, and prints no PASS line; with every record whole it passes."""
        scratch = tempfile.mkdtemp(prefix="gateA_rec_")
        d = tempfile.mkdtemp(prefix="gateA_rec_tool_")
        write(os.path.join(d, "liberty.py"), LIB)
        write(os.path.join(d, "write_profile.py"), WP)
        with patched(g, subprocess=Shim(scratch)):
            tool = g.Tool(d, scratch=scratch)
            ok = tool.unwatched == []
            # a call that returns: watched, whole
            ok = ok and tool.lookup("p", "c", "o", "r", "t", 9.0, 1.0) == 2.0 and tool.unwatched == []
            if not ok:
                return False
            causes = {1.0: "wrote no record", 2.0: "wrote no record", 3.0: "wrote no record", 4.0: "cut short or is not JSON"}
            for s, cause in sorted(causes.items()):
                tool.unwatched[:] = []
                r = tool.ask("lookup", ["p", "c", "o", "r", "t", s, 1.0])
                ok = ok and r["ok"] is False and r["type"] == "NoAnswer" and len(tool.unwatched) == 1 and cause in tool.unwatched[0]
                if not ok:
                    return False
            # the stated limit: a whole record forged by the tool is taken
            tool.unwatched[:] = []
            ok = ok and tool.lookup("p", "c", "o", "r", "t", 5.0, 1.0) == 9.0 and tool.unwatched == []
            # check_independence on what was kept: every record whole passes; one not whole fails by name
            lines = h.run(g, g.check_independence, tool)
            ok = ok and [m for m, n, t in lines if n == "run" and m in ("PASS", "FAIL")] == ["PASS"]
            if not ok:
                return False
            kits = [types.SimpleNamespace(id=k) for k in ("fine", "exit0", "exit1", "signal", "cut", "removed")]
            out = g.write_profiles(kits, tool, scratch)
        un = list(tool.unwatched)
        ok = ok and out["fine"][0] is not None and out["removed"][0] is not None and len(un) == 4
        ok = ok and not any(u.startswith("the profile command for removed") for u in un)
        want = {"exit0": "wrote no record", "exit1": "wrote no record", "signal": "wrote no record", "cut": "cut short or is not JSON"}
        for kit, cause in want.items():
            ok = ok and any(u.startswith("the profile command for %s: " % kit) and cause in u for u in un)
        ok = ok and out["exit1"][0] is None and out["signal"][0] is None
        lines = h.run(g, g.check_independence, tool)
        fails = [t for m, n, t in lines if m == "FAIL" and n == "run"]
        ok = ok and not any(m == "PASS" and n == "run" for m, n, t in lines)
        ok = ok and len(fails) == 1 and fails[0].startswith("a worker of the tool's left no whole record of what the tool did")
        ok = ok and all(u in fails[0] for u in un)
        return ok

    for label, old, new, target in (
            ("a worker with no whole record passes run", '    if tool.unwatched:\n        say("FAIL", "run"', '    if False:\n        say("FAIL", "run"', "check.py"),
            ("a worker with no whole record still gets the PASS line", '    elif not tool.unwatched:\n        say("PASS"', '    else:\n        say("PASS"', "check.py"),
            ("an absent record is taken as nothing seen (WA9's finding 2)", 'except FileNotFoundError:\n        return None, "the worker wrote no record',
             'except FileNotFoundError:\n        return {"stands_on": [], "started": [], "complete": True}, ""\n        return None, "the worker wrote no record', "check.py"),
            ("a profile command with no whole record is not kept as unwatched", 'tool.note_unwatched("the profile command for %s: %s" % (k.id, why))', 'pass', "check.py"),
            ("the profile command's record is not marked finished", '"started": watch.starts(), "complete": True}', '"started": watch.starts()}', "toolworker.py"),
    ):
        brk(label, "worker_record_is_whole", old, new, target)

    # ------------------------------------------------------------------ A: every way of starting a process, in a real worker
    WAYS = {
        "mp_fork": "import multiprocessing as m\np = m.get_context('fork').Process(target=int)\np.start(); p.join()\n",
        "mp_spawn": "import multiprocessing as m\np = m.get_context('spawn').Process(target=int)\np.start(); p.join()\n",
        "mp_forkserver": "import multiprocessing as m\np = m.get_context('forkserver').Process(target=int)\np.start(); p.join()\n",
        "pool_fork": "import multiprocessing as m, concurrent.futures as c\nwith c.ProcessPoolExecutor(1, mp_context=m.get_context('fork')) as e:\n    e.submit(int).result()\n",
        "pool_spawn": "import multiprocessing as m, concurrent.futures as c\nwith c.ProcessPoolExecutor(1, mp_context=m.get_context('spawn')) as e:\n    e.submit(int).result()\n",
        "pool_forkserver": "import multiprocessing as m, concurrent.futures as c\nwith c.ProcessPoolExecutor(1, mp_context=m.get_context('forkserver')) as e:\n    e.submit(int).result()\n",
        "fork_exec": "import os\nfrom multiprocessing import util\nos.waitpid(util.spawnv_passfds(os.fsencode(sys.executable), [sys.executable, '-c', 'pass'], ()), 0)\n",
        "spawnv": "import os\nos.spawnv(os.P_WAIT, sys.executable, [sys.executable, '-c', 'pass'])\n",
        "spawnvp": "import os\nos.spawnvp(os.P_WAIT, 'python3', ['python3', '-c', 'pass'])\n",
        "spawnl": "import os\nos.spawnl(os.P_WAIT, sys.executable, 'x', '-c', 'pass')\n",
        "posix_spawn": "import os\nos.waitpid(os.posix_spawn(sys.executable, ['x', '-c', 'pass'], dict(os.environ)), 0)\n",
        "posix_spawnp": "import os\nos.waitpid(os.posix_spawnp('python3', ['python3', '-c', 'pass'], dict(os.environ)), 0)\n",
        "system": "import os\nos.system('python3 -c pass')\n",
        "popen": "import os\nos.popen('python3 -c pass').read()\n",
        "subprocess_run": "import subprocess\nsubprocess.run([sys.executable, '-c', 'pass'])\n",
        "pty_spawn": "import pty\npty.spawn([sys.executable, '-c', 'pass'])\n",
        "popen": "import os\nos.popen('python3 -c pass').read()\n",
        "pty_spawn": "import os, pty\nos.dup2(os.open(os.devnull, os.O_RDONLY), 0)\npty.spawn([sys.executable, '-c', 'pass'])\n",
        "exe_not_argv0": "import subprocess\nsubprocess.run(['true', '-c', 'pass'], executable=sys.executable)\n",
        "fork": "import os\npid = os.fork()\nif pid == 0:\n    os._exit(0)\nos.waitpid(pid, 0)\n",
        "thread_after": "import threading, time, subprocess\ndef late():\n    time.sleep(1.5)\n    subprocess.run([sys.executable, '-c', 'pass'])\n"
                        "threading.Thread(target=late).start()\n",
        "atexit_after": "import atexit, subprocess\natexit.register(lambda: subprocess.run([sys.executable, '-c', 'pass']))\n",
    }

    FORK_WAYS = ("fork", "mp_fork", "pool_fork")
    FORK_NOTE = "started a process by a fork of this interpreter (not through os.spawn* or pty.spawn), which fails whatever the fork then runs: "

    @scenario("watch_sees_every_start", needs_image=True)
    def s_every_start(g):
        """GA10 (WA9's finding 1). Each way in WAYS, as the whole of a profile command run by the worker in a process of its own,
        starts a Python child, and the record names a Python process (GA11: a fork other than os.spawn*'s and pty.spawn's is named
        as a fork, whatever it then runs; those two are named by the program they are given) and is whole; a command that
        starts nothing has an empty list. os.execv replaces the worker: no whole record, which the gate fails by name. After its
        record the worker ends at once: an object of the tool's that would start a process when it is freed at the end does not."""
        scratch = tempfile.mkdtemp(prefix="gateA_ways_")
        ok = True
        for way, body in sorted(WAYS.items()):
            d = tempfile.mkdtemp(prefix="gateA_way_")
            # under the guard that multiprocessing's spawn and forkserver need (their children import the main module again)
            guarded = "".join("    " + l + "\n" for l in (body + "open(out, 'w').close()").splitlines())
            write(os.path.join(d, "write_profile.py"), "import sys\nif __name__ == '__main__':\n    kit, out = sys.argv[1:3]\n" + guarded)
            code, rec, why, said = profile_record(d, way, scratch)
            # GA11 (WA10's finding 8): a fork that is not os.spawn*'s or pty.spawn's is named as a fork, the rest by their program
            want = FORK_NOTE if way in FORK_WAYS else "started a Python process: "
            seen = rec is not None and code == 0 and any(x.startswith(want) for x in rec["stands_on"])
            if not seen:
                h.tell("    watch_sees_every_start: %s not seen (exit %s, %s, %r) %r" % (way, code, why or "", (rec or {}).get("stands_on"),
                                                                              said.strip().splitlines()[-3:]))
            ok = ok and seen
        if not ok:
            return False
        d = tempfile.mkdtemp(prefix="gateA_way_")
        write(os.path.join(d, "write_profile.py"), "import sys\nkit, out = sys.argv[1:3]\nopen(out, 'w').close()\n")
        code, rec, why, said = profile_record(d, "none", scratch)
        ok = ok and code == 0 and rec is not None and rec["stands_on"] == [] and rec["started"] == []
        write(os.path.join(d, "write_profile.py"), "import os, sys\nos.execv(sys.executable, [sys.executable, '-c', 'pass'])\n")
        code, rec, why, said = profile_record(d, "execv", scratch)
        ok = ok and rec is None and "wrote no record" in why
        # nothing of the tool's runs after the record: a lookup's module holds an object that leaves a mark when it is freed
        mark_file = os.path.join(scratch, "freed_after_the_record")
        e = tempfile.mkdtemp(prefix="gateA_way_")
        write(os.path.join(e, "liberty.py"), "class OutsideTableError(ValueError):\n    pass\ndef lookup(*a):\n    return 1.0\n"
              "def pin_capacitance_ff(*a):\n    return 1.0\nclass Late(object):\n    def __del__(self):\n"
              "        open(%r, 'w').close()\nLATE = Late()\n" % mark_file)
        rq, rs = os.path.join(scratch, "q.json"), os.path.join(scratch, "r.json")
        write(rq, json.dumps({"op": "probe", "args": []}))
        p = subprocess.run(worker_cmd(scratch) + [e, rq, rs], cwd=scratch, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=120)
        rec, why = h.load_check().read_record(rs)
        ok = ok and p.returncode == 0 and rec is not None and rec["ok"] is True and not os.path.exists(mark_file)
        return ok

    for label, old, new in (
            ("the watch does not wrap fork_exec (WA9's finding 1: spawn, forkserver)", '        self._watch_fork_exec()\n', '\n'),
            ("a start through fork_exec is not noted", '            if watch.active and not by_popen(sys._getframe(1)):',
             '            if False:'),
            ("fork_exec's argv is not read", '            exe, argv, cwd = None, args[0], args[4]', '            exe, argv, cwd = None, (), args[4]'),
            ("an executable that differs from argv[0] is dropped (WA9's break)", '            if not words or words[0] != e:\n                words = [e] + words',
             '            if not words:\n                words = [e] + words'),
            ("a thread of the tool's is not waited for", '        while joined:', '        while False:'),
            ("the tool's exit functions are not run while watched", '        for entry in reversed(funcs):', '        for entry in ():'),
            ("the tool's exit functions are not taken by the watch", '        atexit.register, atexit.unregister = register, unregister\n', '\n'),
            ("the profile command's record is written before the tool's code has ended", '        last_of_the_tool(watch)\n    finally:', '        pass\n    finally:'),
            ("the worker does not end at once after its record", '    if END is not None:\n        END(code)', '    if False:\n        END(code)'),
    ):
        brk(label, "watch_sees_every_start", old, new, "toolworker.py")

    # ------------------------------------------------------------------ A: python as a word; the gate's directory by any spelling
    SEPARATORS = [";", "&&", "||", "|", "&", "(", "$(", "`"]

    @scenario("python_and_the_gate_by_word")
    def s_by_word(g):
        """GA10 (WA9's findings 5, 6, 7). is_python: python3 after each shell separator, with and without a space on each side, and
        before a closing ) or `, is a Python process; so are 'python', 'python3.12', '/usr/bin/python3', '"python3"'. Not: --lang=python,
        cat python-notes.txt, python3-config --cflags, tool --python-version, /usr/lib/python3/x, ipython. names_the_gate: a command
        given the gate's directory (or one under it) to work in; a relative path that, against its working directory, lies in the
        gate's directory; a '..' path into it; an absolute path; a link to it; an option's value that is such a path (--file=...);
        not a path under a directory that only begins with the gate's path (gatekeeper/), not the gate's parent, not the worker's own
        file. The interpreter's own path (and its real path) is a Python word. A file of the gate's opened through a link named
        notes.txt is seen; authority.json (data) is not."""
        tw = h.OVERRIDE.get("toolworker") or h.load_file("toolworker")
        w = tw.Watch(os.path.join(h.STUBS, "pass_tool"), any_start_is_a_fault=False)
        try:
            yes, no = [], []
            for sep in SEPARATORS:
                for left in ("", " "):
                    for right in ("", " "):
                        yes.append("true%s%s%spython3 -c pass" % (left, sep, right))
                yes.append("%spython3 -c pass" % sep)
            yes += ["python3 -c pass", "python -V", "python3.12 x.py", "/usr/bin/python3 x.py", "sh -c 'python3 x'", 'sh -c "python3"',
                    "x $(python3)", "x `python3`", "(python3)", "python3;true", "python3&&true", "python3|true", "python3&"]
            no += ["echo --lang=python", "cat python-notes.txt", "python3-config --cflags", "tool --python-version",
                   "cat /usr/lib/python3/x", "ipython", "echo pythonic", "cat notes.python", "ngspice -b deck.spice"]
            ok = all(w.is_python("os.system", c) for c in yes) and not any(w.is_python("os.system", c) for c in no)
            if not ok:
                h.tell("    python_and_the_gate_by_word: %r %r" % ([c for c in yes if not w.is_python("os.system", c)],
                                                                   [c for c in no if w.is_python("os.system", c)]))
                return False
            odd = tempfile.mkdtemp(prefix="gateA_interp_")
            os.symlink("/opt/elsewhere/realinterp", os.path.join(odd, "interp"))
            with patched(tw, sys=types.SimpleNamespace(executable=os.path.join(odd, "interp"))):
                ok = (w.is_python("os.system", os.path.join(odd, "interp") + " -c pass")
                      and w.is_python("os.system", "/opt/elsewhere/realinterp -c pass") and not w.is_python("os.system", "/opt/elsewhere/other"))
            if not ok:
                return False
            gate = tw.GATE_DIR
            parent = os.path.dirname(gate)
            here = os.getcwd()
            rel = os.path.relpath(os.path.join(gate, "libref.py"), here)
            sibling = gate + "keeper"
            link_dir = tempfile.mkdtemp(prefix="gateA_link_")
            link = os.path.join(link_dir, "g")
            os.symlink(gate, link)
            seen = [("cat libref.py", gate), ("ls", gate), ("/bin/ls", gate), ("/bin/ls", os.path.join(gate, "stubs")), ("ls", os.path.join(gate, "stubs")), ("cat %s" % rel, None),
                    ("cat ../gate/libref.py", os.path.join(gate, "stubs")), ("cat ./libref.py", gate),
                    ("cat %s/libref.py" % os.path.join(gate, "stubs", ".."), None), ("cat %s" % os.path.join(gate, "libref.py"), None),
                    ("cat %s/libref.py" % link, None), ("ls %s" % link, None), ("tool --file=%s" % os.path.join(gate, "libref.py"), None),
                    ("tool --file=libref.py", gate), ("cat 'libref.py'", gate), ("x;cat %s" % os.path.join(gate, "libref.py"), None),
                    # GA11 (WA10's K4 and finding 1): a quoted relative path from the gate's parent, which only the split at the quote
                    # finds (a quote case run in the gate's own directory is seen by the directory whatever the split)
                    ("cat 'gate/libref.py'", parent), ('cat "gate/libref.py"', parent)]
            unseen = [("cat %s/notes.txt" % sibling, None), ("ls %s" % parent, None), ("cat %s" % os.path.join(gate, "toolworker.py"), None),
                      ("ls", parent), ("cat libref.py", parent), ("ngspice -b deck.spice", None), ("cat 'gatekeeper/x'", parent),
                      ("echo %s" % ("a" * 300), None)]
            ok = all(w.names_the_gate(c, cwd) for c, cwd in seen) and not any(w.names_the_gate(c, cwd) for c, cwd in unseen)
            if not ok:
                h.tell("    python_and_the_gate_by_word: %r %r" % ([x for x in seen if not w.names_the_gate(*x)], [x for x in unseen if w.names_the_gate(*x)]))
                return False
            # the cwd a Popen is given is read from its event (executable, args, cwd, env), and a relative one against this process's
            w._hook("subprocess.Popen", ("cat", ["cat", "libref.py"], gate, None))
            w._hook("subprocess.Popen", ("cat", ["cat", "libref.py"], os.path.relpath(gate, here), None))
            w._hook("subprocess.Popen", ("cat", ["cat", "libref.py"], parent, None))
            # a file of the gate's opened through a link whose own name is no code file's
            txt = os.path.join(link_dir, "notes.txt")
            os.symlink(os.path.join(gate, "libref.py"), txt)
            w._hook("open", (txt, "r", 0))
            w._hook("open", (os.path.join(gate, "authority.json"), "r", 0))
            # (GA10) the os.spawn event (mode, path, args, env), raised where os.spawn* is not a fork and an exec (Windows; on
            # Linux os.spawn* raises os.fork and os.exec, held by watch_sees_every_start): its argv is read, so a shell whose
            # command runs python is seen
            w._hook("os.spawn", (os.P_WAIT, "/bin/sh", ["sh", "-c", "python3 -c pass"], None))
        finally:
            found = w.stop()
        spawned = [f for f in found if f.startswith("started a Python process: ")]
        return (ok and len(found) == 4 and found.count("opened libref.py") == 1 and spawned == ["started a Python process: /bin/sh sh -c python3 -c pass"]
                and all(f.startswith("started a process that names the gate's directory: cat libref.py (in ") for f in found
                        if f != "opened libref.py" and f not in spawned))

    for label, old, new in (
            ("python after a shell separator is no Python word (WA9's finding 6)", r"""(?:^|[\s/'\";&|(`])python""", r"""(?:^|[\s/'\"])python"""),
            ("python before a separator is no Python word", r"""python[0-9.]*(?=$|[\s'\";&|)`<>])""", r"""python[0-9.]*(?=$|[\s'\"])"""),
            ("python after = is a Python word again (WA9's finding 7)", r"""(?:^|[\s/'\";&|(`])python""", r"""(?:^|[\s/'\";&|(`=])python"""),
            ("python followed by - or a letter is a Python word", r"""python[0-9.]*(?=$|[\s'\";&|)`<>])""", r"""python[0-9.]*(?![0-9.])"""),
            ("the gate's directory is a plain prefix of the command (WA9's finding 7)", '        for piece in PIECES.split(cmd):\n            ways = [piece]',
             '        if GATE_DIR in cmd:\n            return True\n        for piece in PIECES.split(cmd):\n            ways = [piece]'),
            ("a relative path is not taken against the working directory (WA9's finding 5)", 'self.forbidden(os.path.join(where, os.path.expanduser(p)))',
             'self.forbidden(os.path.expanduser(p)) and os.path.isabs(p)'),
            ("the working directory itself is not looked at", '        if self.forbidden(where):\n            return True\n', ''),
            ("the cwd a Popen is given is not read", '            exe, argv, cwd = args[0], args[1], args[2]', '            exe, argv, cwd = args[0], args[1], None'),
            ("under() takes a directory that begins with the gate's path", '    return path == root or path.startswith(root + os.sep)', '    return path.startswith(root)'),
            ("python after a quote is no Python word (WA9's break)", r"""(?:^|[\s/'\";&|(`])python""", r"""(?:^|[\s/;&|(`])python"""),
            ("os.spawn's argv is dropped (WA9's break)", '            exe, argv = args[1], args[2]', '            exe, argv = args[1], ()'),
            ("this interpreter's path is not a Python word (WA9's break)", 'or sys.executable in cmd or os.path.realpath(sys.executable) in cmd', ''),
            ("a file of the gate's opened by a link with another name is not seen", 'if (path.endswith(CODE_SUFFIXES) or os.path.realpath(path).endswith(CODE_SUFFIXES)) and self.forbidden(path):',
             'if path.endswith(CODE_SUFFIXES) and self.forbidden(path):'),
            ("the gate's directory is not matched through a link (WA9's break: GATE_DIR only, not its realpath)",
             '        p = os.path.normcase(os.path.realpath(path))', '        p = os.path.normcase(os.path.abspath(path))'),
    ):
        brk(label, "python_and_the_gate_by_word", old, new, "toolworker.py")
    # GA11: since a path is also read from its first "/" on, --file=<the gate's absolute path> is seen without the split at "=", so
    # this break is judged by the_word_and_the_pieces, whose case x=gate/libref.py (from the gate's parent) only that split finds
    brk("an option's value is not split off", "the_word_and_the_pieces", 'PIECES = re.compile(r"[\\s\'\\";&|()`<>=:]+|\\$\\(")',
        'PIECES = re.compile(r"[\\s\'\\";&|()`<>:]+|\\$\\(")', "toolworker.py")
