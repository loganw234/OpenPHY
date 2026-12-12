"""SP1d A.1 (INSIDE the container the env/run under test starts, from the tree's root).

    python3 -I -B sp1probe/sp1d_facts.py OUT

Every variable of the command's environment, and of the image's own login environment (bash -lc, as before the
pin), with each entry of each one that names a place: owner, mode, exists, and writer_of (env/inside.py's: the
first of it and the directories above it the user can write; for an absent entry, whether it can be made).
Then python3's sys.path, ENABLE_USER_SITE and getusersitepackages(), with and without -I, under both.
"""
import importlib.util
import json
import os
import stat
import subprocess
import sys

OUT = sys.argv[1]
out = open(OUT, "w")


def say(s):
    out.write(s + "\n")
    out.flush()


ROOT = os.getcwd()
spec = importlib.util.spec_from_file_location("inside", os.path.join(ROOT, "env", "inside.py"))
inside = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inside)
say("uid %d euid %d groups %r" % (os.getuid(), os.geteuid(), os.getgroups()))


def entry_row(e):
    if not e.startswith("/"):
        return "%-60s not absolute" % e
    try:
        st = os.lstat(e)
        kind = "link->%s" % os.path.realpath(e) if stat.S_ISLNK(st.st_mode) else ("dir" if stat.S_ISDIR(st.st_mode) else "file")
        what = "uid %d mode %o %s" % (st.st_uid, stat.S_IMODE(st.st_mode), kind)
    except OSError as exc:
        what = "absent (%s)" % exc.strerror
    w = inside.writer_of(e)
    return "%-60s %-40s writer_of=%s" % (e, what, w)


def show(title, env):
    say("== %s: %d variables" % (title, len(env)))
    for k in sorted(env):
        v = env[k]
        if k == "HOSTNAME":
            say("%s=<not printed>" % k)
            continue
        say("%s=%s" % (k, v))
        if "/" in v:
            parts = [p for p in v.replace(";", ":").split(":")] if k != "TCLLIBPATH" else v.split()
            for p in parts:
                say("    " + entry_row(p.strip()) if p.strip() else "    (empty entry)")


show("the command's environment (env/run)", dict(os.environ))
login = subprocess.run(["/bin/bash", "-lc", "env -0"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL,
                       env={"HOME": os.environ.get("HOME", "/headless"), "PATH": "/usr/bin:/bin"}).stdout
# The login shell started from a near-empty environment: the image's ENV lines are not set (docker sets them on the
# container), so also show the login shell started from this environment with the image's own PATH.
loginenv = dict(l.split("=", 1) for l in login.decode("utf-8", "replace").split("\0") if "=" in l)
show("bash -lc from HOME and PATH only (what the login files add)", loginenv)
img = dict(os.environ)
img["PATH"] = "/headless/.local/bin:" + img["PATH"]
login2 = subprocess.run(["/bin/bash", "-lc", "env -0"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, env=img).stdout
l2 = dict(l.split("=", 1) for l in login2.decode("utf-8", "replace").split("\0") if "=" in l)
say("== bash -lc from this environment: variables that differ from the command's")
for k in sorted(set(l2) | set(os.environ)):
    if l2.get(k) != os.environ.get(k) and k not in ("SHLVL", "_", "OLDPWD"):
        say("%s: command %r ; login %r" % (k, os.environ.get(k), l2.get(k)))

PROBE = "import sys, site; print(sys.path, site.ENABLE_USER_SITE, site.getusersitepackages()); print(site.getsitepackages())"
for label, env in (("the command's environment", dict(os.environ)), ("bash -lc's environment (the old way)", l2)):
    for flags in ([], ["-I"]):
        r = subprocess.run(["python3"] + flags + ["-c", PROBE], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, stdin=subprocess.DEVNULL)
        say("== python3 %s under %s: exit %d" % (" ".join(flags) or "(no -I)", label, r.returncode))
        say(r.stdout.decode("utf-8", "replace").rstrip())
        lines = r.stdout.decode("utf-8", "replace").splitlines()
        if r.returncode == 0 and lines:
            import ast
            path, ens, us = lines[0].rsplit(" ", 2)[0], None, None
            try:
                sp = ast.literal_eval(lines[0][:lines[0].index("]") + 1])
            except Exception:
                sp = []
            for p in sp:
                say("    " + entry_row(p) if p else "    '' (the working directory: %s)" % os.getcwd())
            try:
                for p in ast.literal_eval(lines[1]):
                    say("    site dir " + entry_row(p))
            except Exception:
                pass
us = "/headless/.local/lib/python3.12/site-packages"
say("== user site " + entry_row(us))
for p in ("/headless", "/headless/.local", "/headless/.local/lib", "/tmp"):
    say("   " + entry_row(p))
say("== end")
