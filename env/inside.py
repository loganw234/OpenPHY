"""Runs inside the tool image, started by env/run. Not for the host.

    python3 env/inside.py check     print each tool's version and build date; check every kit file against its manifest
    python3 env/inside.py write     write the manifests (the lead does this once, in P0b, and after any re-pin)

Before it looks at any tool it checks the PATH it was given (it is env/run's, env/kits.json "path"): each entry must
be absolute, exist, be a directory, and neither it nor any directory above it (as written and as resolved) may be
one the user this runs as can write. Each tool is then found on that PATH by this script itself, and run by the
absolute path found; a tool whose file, or a directory above it, the user can write is refused. Each refusal is a
line "FAIL   path ..." or "FAIL   tool ...". "Can write" (writer_of): the access check says so (os.access W_OK, which
counts the user's groups and ACLs), or the user owns it (an owner can change its mode at will). Both, because each
misses a case of the other: a directory of the user's own at mode 555 passes the access check, and one writable
through a group does not belong to the user. As root everything is writable, so as root the check refuses.

Then the Python every process of the command gets (python_faults: env/run's PYTHONPATH, env/kits.json
"pythonpath", checked entry by entry as PATH is; PYTHONNOUSERSITE=1; PYTHONDONTWRITEBYTECODE=1; no
PYTHONPYCACHEPREFIX; and python3, found on the PATH, run without -I in the working directory, whose search path after
its first entry must hold nothing this user can write or create), one line "FAIL   python ..." for each fault; and
what the dynamic loader is told (loader_faults: no LD_PRELOAD or LD_AUDIT, no LD_LIBRARY_PATH entry empty, relative,
or one this user can write or create), one line "FAIL   loader ..." for each.
"""
import glob
import hashlib
import io
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KITS = os.path.join(ROOT, "env", "kits.json")

VERSION_COMMANDS = {
    "ngspice": ["ngspice", "--version"],
    "magic": ["magic", "--version"],
    "klayout": ["klayout", "-v"],
    "netgen": ["netgen", "-batch", "quit"],
    "iverilog": ["iverilog", "-V"],
    "verilator": ["verilator", "--version"],
    "yosys": ["yosys", "-V"],
    "FasterCap": ["FasterCap", "-v"],
    "python3": ["python3", "-I", "-B", "-X", "pycache_prefix=/tmp/openphy-pycache-" + os.urandom(8).hex(), "-c", "import sys, numpy; print('Python', sys.version.split()[0], 'numpy', numpy.__version__)"],
}
KEEP = ("ngspice-", "creation date", "netgen 1", "klayout", "icarus verilog version", "verilator", "yosys", "fastercap version", "python")


def can_write(path):
    """True if the user this runs as can write path (which exists): the access check, or ownership. See the top."""
    return os.access(path, os.W_OK) or os.stat(path).st_uid == os.geteuid()


def writer_of(path):
    """The first of path and the directories above it, as written and as resolved, that exists and that the user
    can write (can_write); None if there is none. For a path that does not exist this is whether it can be made."""
    chain = []
    for p in (os.path.abspath(path), os.path.realpath(path)):
        while True:
            if p not in chain:
                chain.append(p)
            up = os.path.dirname(p)
            if up == p:
                break
            p = up
    for p in chain:
        if os.path.exists(p) and can_write(p):
            return p
    return None


def path_faults(value):
    """What is wrong with a PATH, entry by entry, as lines; empty if nothing is."""
    faults = []
    if not value:
        return ["the PATH is empty"]
    for d in value.split(os.pathsep):
        if not d or not os.path.isabs(d):
            faults.append("PATH entry %r is not an absolute directory (an empty or relative entry is the working directory)" % d)
        elif not os.path.exists(d):
            faults.append("PATH entry %s does not exist" % d)
        elif not os.path.isdir(d):
            faults.append("PATH entry %s is not a directory" % d)
        else:
            w = writer_of(d)
            if w is not None:
                faults.append("PATH entry %s can be written by this user (%s)" % (d, "the entry itself" if w == d else w))
    return faults


PYTHON_PROBE = ("import sys, site; print(repr((sys.path, bool(site.ENABLE_USER_SITE), sys.pycache_prefix, "
                "bool(sys.flags.dont_write_bytecode))))")


def python_faults(environ, python, cwd):
    """What is wrong with the Python that every process of the command gets, as lines; empty if nothing is. The
    environment env/run gives (environ): PYTHONPATH set, every entry as a PATH entry must be (path_faults);
    PYTHONNOUSERSITE=1 (no user site: a .pth file in a site directory runs at every start of Python);
    PYTHONDONTWRITEBYTECODE=1; no PYTHONPYCACHEPREFIX (a place compiled files are read from in place of a module's
    source). Then python (a file) is run in that environment, without -I, in cwd, and what it says is looked at:
    no user site, no compiled-file prefix, and every entry of its search path but the first (the script's own
    directory, or for -c the working directory) absolute and neither writable nor creatable by this user
    (writer_of), or, if not absolute (a name a path hook of the image claims), naming nothing in cwd."""
    faults = []
    value = environ.get("PYTHONPATH", "")
    if not value:
        faults.append("PYTHONPATH is not set (env/run sets the list env/kits.json pins)")
    else:
        faults += ["PYTHONPATH" + f[len("PATH"):] if f.startswith("PATH") else "PYTHONPATH: " + f for f in path_faults(value)]
    if environ.get("PYTHONNOUSERSITE") != "1":
        faults.append("PYTHONNOUSERSITE is not 1, so the user's site directory is on the path")
    if environ.get("PYTHONDONTWRITEBYTECODE") != "1":
        faults.append("PYTHONDONTWRITEBYTECODE is not 1")
    if environ.get("PYTHONPYCACHEPREFIX"):
        faults.append("PYTHONPYCACHEPREFIX is set (%s): compiled files would be read from there" % environ["PYTHONPYCACHEPREFIX"])
    try:
        out = subprocess.run([python, "-c", PYTHON_PROBE], env=dict(environ), cwd=cwd, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120).stdout.decode("utf-8", "replace")
        import ast
        path, user_site, prefix, no_write = ast.literal_eval(out.strip().splitlines()[-1])
    except (OSError, subprocess.TimeoutExpired, ValueError, SyntaxError, IndexError) as exc:
        return faults + ["%s could not say its search path (%s)" % (python, exc)]
    if user_site:
        faults.append("%s has the user's site directory on (site.ENABLE_USER_SITE)" % python)
    if prefix:
        faults.append("%s reads compiled files from %s (sys.pycache_prefix)" % (python, prefix))
    if not no_write:
        faults.append("%s writes compiled files (sys.flags.dont_write_bytecode is off)" % python)
    for entry in path[1:]:
        if not os.path.isabs(entry):
            if os.path.lexists(os.path.join(cwd, entry)):
                faults.append("%s search path entry %r is not absolute and names %s, which would be searched" % (python, entry, os.path.join(cwd, entry)))
            continue
        w = writer_of(entry)
        if w is not None:
            faults.append("%s search path entry %s can be written or created by this user (%s)" % (python, entry, w))
    return faults


def loader_faults(environ):
    """What is wrong with what the dynamic loader is told, as lines: LD_PRELOAD or LD_AUDIT set to anything but the
    empty string, or an entry of LD_LIBRARY_PATH empty, not absolute, or one this user can write or create (writer_of)."""
    faults = ["%s is set (%s)" % (k, environ[k]) for k in ("LD_PRELOAD", "LD_AUDIT") if environ.get(k)]
    value = environ.get("LD_LIBRARY_PATH")
    for d in value.split(os.pathsep) if value is not None else []:
        if not d or not os.path.isabs(d):
            faults.append("LD_LIBRARY_PATH entry %r is not absolute (an empty or relative entry is the working directory)" % d)
        else:
            w = writer_of(d)
            if w is not None:
                faults.append("LD_LIBRARY_PATH entry %s can be written or created by this user (%s)" % (d, w))
    return faults


def find_tool(name, value):
    """(the file the PATH value finds for name, None) or (None, why): this script's own search, as the shell's."""
    for d in value.split(os.pathsep):
        f = os.path.join(d, name)
        if os.path.isfile(f) and os.access(f, os.X_OK):
            w = writer_of(f)
            if w is not None:
                return None, "is refused: %s can be written by this user (%s)" % (f, "the file itself" if w in (f, os.path.realpath(f)) else w)
            return f, None
    return None, "is not on the path"


def tool_lines(tool):
    """(the file found, the line's text), or (None, the rest of a FAIL line)."""
    path, why = find_tool(VERSION_COMMANDS[tool][0], os.environ.get("PATH", ""))
    if path is None:
        return None, why
    try:
        out = subprocess.run([path] + VERSION_COMMANDS[tool][1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120).stdout.decode("utf-8", "replace")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, "is not on the path (could not run: %s)" % exc
    lines = [l.strip(" *\t") for l in out.splitlines() if l.strip()]
    if tool == "magic":
        picked = lines[:1]
    else:
        picked = [l for l in lines if any(k in l.lower() for k in KEEP)][:2]
    built = ""
    if path and os.path.exists(path):
        import time
        built = time.strftime("%Y-%m-%d", time.gmtime(os.path.getmtime(os.path.realpath(path))))
    return path, "; ".join(picked) + ("  [file dated %s]" % built if built else "")


def manifest_of(kit, pdk_root):
    base = os.path.join(pdk_root, kit["id"])
    seen = set()
    for pat in kit["patterns"]:
        hits = glob.glob(os.path.join(base, pat), recursive=True)
        files = [h for h in hits if os.path.isfile(h)]
        if not files:
            raise SystemExit("kit %s: the pattern '%s' matches no file in the image" % (kit["id"], pat))
        seen.update(files)
    rows = []
    for path in sorted(seen):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        rows.append("%s  %d  %s" % (h.hexdigest(), os.path.getsize(path), os.path.relpath(path, base)))
    return "\n".join(rows) + "\n"


def main(argv):
    mode = argv[0] if argv else "check"
    with io.open(KITS, encoding="utf-8") as f:
        cfg = json.load(f)
    image = cfg["image"]
    bad = 0
    print("image  %s:%s  %s" % (image["name"], image["tag"], image["digest"]))
    print("       IIC_OSIC_TOOLS_VERSION=%s  PDK_ROOT=%s" % (os.environ.get("IIC_OSIC_TOOLS_VERSION"), os.environ.get("PDK_ROOT")))
    if os.environ.get("IIC_OSIC_TOOLS_VERSION") != image["tag"]:
        print("FAIL   the image says its version is %r, env/kits.json says %r" % (os.environ.get("IIC_OSIC_TOOLS_VERSION"), image["tag"]))
        bad += 1
    faults = path_faults(os.environ.get("PATH", ""))
    for f in faults:
        print("FAIL   path   %s" % f)
    if faults:
        print("ENVIRONMENT: NOT AS PINNED (%d): no tool was looked at" % (bad + len(faults)))
        return 1
    print("path   %d entries, each a directory this user can neither write nor create" % len(os.environ["PATH"].split(os.pathsep)))
    python, why = find_tool("python3", os.environ["PATH"])
    faults = python_faults(os.environ, python, os.getcwd()) if python else ["python3 %s" % why]
    for f in faults:
        print("FAIL   python %s" % f)
    if not faults:
        print("python %d entries on PYTHONPATH; no user site, no compiled-file prefix; no entry of its search path after the first can be written or created by this user"
              % len(os.environ["PYTHONPATH"].split(os.pathsep)))
    lfaults = loader_faults(os.environ)
    for f in lfaults:
        print("FAIL   loader %s" % f)
    if not lfaults:
        print("loader no LD_PRELOAD, no LD_AUDIT; %d entries on LD_LIBRARY_PATH, none this user can write or create"
              % len([d for d in os.environ.get("LD_LIBRARY_PATH", "").split(os.pathsep) if d]))
    bad += len(faults) + len(lfaults)
    for tool in image["tools"]:
        path, text = tool_lines(tool)
        if not path:
            print("FAIL   tool %s %s" % (tool, text))
            bad += 1
        else:
            print("tool   %-10s %s" % (tool, text))
    for kit in cfg["kits"]:
        base = os.path.join(image["pdk_root"], kit["id"])
        if not os.path.isdir(base):
            print("FAIL   kit %s is not in the image at %s" % (kit["id"], base))
            bad += 1
            continue
        with io.open(os.path.join(base, kit["source_file"]), encoding="utf-8") as f:
            source = " ".join(f.read().split())
        now = manifest_of(kit, image["pdk_root"])
        target = os.path.join(ROOT, kit["manifest"])
        if mode == "write":
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with io.open(target, "w", encoding="utf-8", newline="\n") as f:
                f.write(now)
            print("wrote  %s: %d files, source %s" % (kit["manifest"], now.count("\n"), source))
            continue
        if not os.path.isfile(target):
            print("FAIL   kit %s has no manifest at %s" % (kit["id"], kit["manifest"]))
            bad += 1
            continue
        with io.open(target, encoding="utf-8", newline="") as f:
            old = f.read()
        if old == now:
            print("kit    %-11s %d files match their hashes; source %s" % (kit["id"], now.count("\n"), source))
        else:
            a, b = set(old.splitlines()), set(now.splitlines())
            for line in sorted(a - b)[:5]:
                print("FAIL   kit %s: in the manifest and not in the image as recorded: %s" % (kit["id"], line.split("  ")[-1]))
            for line in sorted(b - a)[:5]:
                print("FAIL   kit %s: in the image and not in the manifest as recorded: %s" % (kit["id"], line.split("  ")[-1]))
            bad += 1
    if bad:
        print("ENVIRONMENT: NOT AS PINNED (%d)" % bad)
        return 1
    print("ENVIRONMENT: as pinned" if mode != "write" else "manifests written")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
