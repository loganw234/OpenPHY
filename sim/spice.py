"""The one SPICE runner. Every simulation in OpenPHY goes through run().

It works inside the tool image (python -I env/run -- python3 ...). The corner is a profile's corner: a process
section, a supply and a temperature. Nothing else chooses a model file.

    from sim import spice
    r = spice.run("ihp-sg13g2", corner, body, name="inv_delay", need=("tpd",))
    r.measures["tpd"]

Name in `need` every measurement you will read: one that the log does not hold, or holds twice, is then refused
by name (SpiceError). A measurement read without being named there is whatever the log happened to hold.

The deck is: the kit's model lines for the section, the standard cells if asked for, .temp, .param vdd, then
the body as given. The body holds the circuit, the analysis and the .meas lines. Each run leaves a copy of its deck
and its log under build/sim/, which is not in version control; the simulator itself runs elsewhere (below).

Which simulator runs. The rule: no command of the project runs code from a place a parcel's process can write. A
gate loads this module before the first process of a parcel's, and a parcel's process can write the user's home
(in the image /headless, mode 777, where the first entry of the image's own PATH may be made) and the tree. So:
- the simulator is found once, when this module is loaded, on the PATH of that moment (SIMULATOR: the real path of
  the file found, and the PATH and the entry it was found in);
- each run refuses, by name (SpiceError), when none was found; when that file, or a directory above it as found or
  as resolved, can be written by the user; or when an entry of that PATH ahead of the one it was found in is not
  absolute, does not exist, is not a directory, or can be written or made by the user (a program put there would
  have been found first);
- the simulator is started by its absolute path, with a PATH of its own made of the entries of that PATH that are
  absolute, exist, and that the user can neither write nor make (ngspice in the image is a program, not a script,
  but it can start others by name). LD_PRELOAD set, or an entry of LD_LIBRARY_PATH that is not absolute or that
  the user can write or make, is refused by name, since either would load a library of the parcel's choosing; so is
  any variable of NAMED set (LD_AUDIT, GCONV_PATH, LOCPATH, NLSPATH, TZDIR, HOSTALIASES, OMP_TOOL_LIBRARIES), or any
  variable named SPICE_... or NGSPICE_... but SPICE_USERINIT_DIR (which run sets) set, since each names a file or a
  directory the loader, the C library or the simulator would read (the image sets none of them). The rest of the
  environment is passed on as it is (TMPDIR, TZ, LANG, LC_ALL, the home HOME among it: below);
- the kit's start-up file (.spiceinit) is read once, when this module is loaded: one kit's (sky130A) is
  /headless/.spiceinit, in the home a parcel's process can write (mode 666, root's). At each load its bytes'
  sha256 is compared with the one env/kits.json pins for the kit (init_sha256); a kit whose file is not the pinned
  one is refused by name at each run (INIT_FAULTS), since every process that loads this module, the next gate's or
  a later child's in the same container, reads the file again. The copy taken at load is the one each run writes
  beside its deck. A kit whose start-up file could not be read at load is refused by name at each run, and its
  file is not read then;
- where it runs. The kits' model files name further files by relative names (cap_cmomf.lib,
  ../../../../libs.ref/...), and ngspice-47 looks for each, before the kit's own, in its working directory, in the
  deck's directory and in the start-up file's directory, and up to four levels above them (sky130A). Each run
  therefore makes a new directory (tempfile.mkdtemp, prefix openphy-sim-: a name nobody can work out beforehand,
  mode 700, refused if it is inside the tree) and runs the simulator DEPTH (8) levels below it, each level a
  directory of mode 700, with the deck and the start-up file there, the working directory there and
  SPICE_USERINIT_DIR there: a relative name going up 8 levels or fewer stays inside the new directory, which held
  nothing before this call. Directly before the start the new directory is listed whole (strays): anything but the
  directories and the two files this call made, each a real directory of mode 700 or a regular file with one link,
  owned by this user, is refused by name and the simulator is not started. Directly after it ends it is listed
  again: a file that neither this call wrote nor the deck names in a line that writes one (wrdata, write, wrs2p:
  written_by) is refused by name, as is a deck or start-up file changed since this call wrote it;
- what comes back: the deck, the start-up file, the files the deck wrote and the log are copied as new files into
  build/sim/<name>-<first ten digits of the deck's hash>, which this call empties or makes first (a link or a file
  there, or at build/ or build/sim/, is removed, never followed: kept_in), and Result.workdir names it. The new
  directory is removed then (in a finally, so also on a refusal or an exception); a run killed outright leaves it
  in the temporary directory, mode 700. No name the kits' files give by a relative name is looked for under the
  tree (traced for the kits' own decks); a deck that names a file of the tree by its path has it, and what it names
  in turn, read as they are then (two of the tree's callers'
  decks include files their gate wrote under build/ just before: calib/gate/tie.py, tools/profile/gate/pex.py).
  A file a deck includes is code to the simulator as the deck is: a .control block in it can run a command
  (shell), load a library (pre_osdi, codemodel) or read further files (source), and it can print a line of a
  measurement's form (echo). What holds it is whatever holds its writer (above); this module does not.
"Can write" is the access check or ownership (writer_of). Under env/run the PATH is the pinned one and none of this
refuses; under the image's own PATH, whose first entry /headless/.local/bin does not exist and can be made, every
run refuses. What this does NOT cover: a process of the parcel's still alive during the run (running as the same
user it can list the temporary directory, find the new directory and write into it whatever its mode; the two
listings catch what it leaves there or changes in the two files, not a file it puts there and takes away again
between them, and it can rewrite the files under build/sim/ after the copy, or swap the directory there for a link
between kept_in making it and the copies, which then land where the link points); a parcel's process that ran before
this module was loaded (what it did to PATH's directories and to a kit's start-up file is refused, as above; a
file the kits' model lines name is held only by env/inside.py check against the manifests, at the container's
start); what the simulator looks for in the home (.ngspice_history,
.terminfo); the files the deck reads (the kit's models, found under PDK_ROOT,
which env/inside.py checks against their manifests); a kit whose relative names reach more than 8 levels up (they
would land in the temporary directory's parent or above), or that names a file by an absolute path a parcel's
process can write; any machine but the pinned image (README, "What this does not cover").
"""
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile

from sim import kits

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEAS = re.compile(r"^\s*([a-z_][a-z0-9_]*)\s*=\s*([-+]?[0-9.]+(?:e[-+]?[0-9]+)?)(?:\s|$)", re.I)
NAME = "ngspice"


class SpiceError(Exception):
    """The simulator did not finish, or a measurement the caller asked for is missing, or the simulator could be
    one a parcel's process chose."""


def can_write(path):
    """True if the user this runs as can write path (which exists): the access check (groups and ACLs counted), or
    ownership (an owner can change the mode). As root everything is writable."""
    if os.access(path, os.W_OK):
        return True
    if not hasattr(os, "geteuid"):      # off POSIX there is no owner's id to compare: only the access check counts
        return False
    return os.stat(path).st_uid == os.geteuid()


def writer_of(path):
    """The first of path and the directories above it, as written and as resolved, that exists and that the user
    can write; None if there is none. For a path that does not exist this says whether it can be made."""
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


def find(name, value):
    """(real path, the entries of the PATH value, the index of the entry it was found in) for the first file named
    name on the PATH value that is a file the user may run, or None."""
    entries = value.split(os.pathsep) if value else []
    for i, d in enumerate(entries):
        f = os.path.join(d, name)
        if d and os.path.isabs(d) and os.path.isfile(f) and os.access(f, os.X_OK):
            return os.path.realpath(f), entries, i
    return None


def entry_fault(d):
    """Why the PATH entry d could hold a program of a parcel's choosing, or None."""
    if not d or not os.path.isabs(d):
        return "%r is not absolute" % d
    if not os.path.isdir(d):
        return "%s %s" % (d, "is not a directory" if os.path.exists(d) else "does not exist")
    w = writer_of(d)
    if w is not None:
        return "%s can be written by this user (%s)" % (d, "the entry itself" if w == d else w)
    return None


def init_pins():
    """{kit: the sha256 env/kits.json pins for its start-up file ("init_sha256")}; {} if env/kits.json cannot be read,
    so that every kit's file is then a fault."""
    try:
        with io.open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            return dict((k["id"], k.get("init_sha256")) for k in json.load(f)["kits"])
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def read_inits(pins=None):
    """The kits' start-up files, read now: ({path: text}, {path: fault}). A file whose bytes' sha256 is not the one
    env/kits.json pins for its kit is a fault by name and is left out of the texts; a kit whose file cannot be found
    or read is left out of both. Each process that loads this module reads them again, so the pin is compared at each
    load: a file a parcel's process rewrote in an earlier process of the same container is refused, not taken."""
    pins = init_pins() if pins is None else pins
    got, faults = {}, {}
    for kit in kits.KITS:
        try:
            path = kits.path_of(kit, "init")
            with io.open(path, "rb") as f:
                data = f.read()
            text = data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
        except (OSError, RuntimeError, KeyError, UnicodeDecodeError):
            continue
        h = hashlib.sha256(data).hexdigest()
        if h != pins.get(kit):
            faults[path] = "its sha256 is %s; env/kits.json pins %s for kit %s" % (h, pins.get(kit) or "none", kit)
        else:
            got[path] = text
    return got, faults


# The variables by which the C library or a library the simulator links (glibc's loader, iconv, the locale and
# message-catalogue code, the time-zone and host-alias code; libgomp's tool interface) is told to load code or read a
# file or directory of the caller's naming (env/inside.py's LOADER_NAMED, less LD_PRELOAD, refused above with its
# own words). Each is refused when set; the image sets none.
NAMED = ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES")
SIMULATOR = find(NAME, os.environ.get("PATH", ""))
INITS, INIT_FAULTS = read_inits()


def simulator(environ):
    """The simulator's absolute path and the environment to start it with, or SpiceError by name."""
    if SIMULATOR is None:
        raise SpiceError("no simulator: %s was not on the PATH when sim/spice.py was loaded" % NAME)
    real, entries, at = SIMULATOR
    w = writer_of(real) or writer_of(os.path.join(entries[at], NAME))
    if w is not None:
        raise SpiceError("the simulator %s can be written by this user (%s), so it could be a parcel's" % (real, w))
    for d in entries[:at]:
        why = entry_fault(d)
        if why is not None:
            raise SpiceError("the simulator was found in %s, and PATH entry %s, ahead of it, could hold a %s of a "
                             "parcel's" % (entries[at], why, NAME))
    if environ.get("LD_PRELOAD"):
        raise SpiceError("LD_PRELOAD is set (%s): the simulator would load it" % environ["LD_PRELOAD"])
    for k in sorted(environ):
        if environ[k] and (k in NAMED or (k.startswith(("SPICE_", "NGSPICE_")) and k != "SPICE_USERINIT_DIR")):
            raise SpiceError("%s is set (%s): it names what the simulator or its loader would read, so it is refused" % (k, environ[k]))
    for d in environ.get("LD_LIBRARY_PATH", "").split(os.pathsep) if environ.get("LD_LIBRARY_PATH") else []:
        if not d or not os.path.isabs(d):
            raise SpiceError("LD_LIBRARY_PATH entry %r is not absolute" % d)
        w = writer_of(d)
        if w is not None:
            raise SpiceError("LD_LIBRARY_PATH entry %s can be written or made by this user (%s)" % (d, w))
    kept = [d for d in entries if entry_fault(d) is None]
    return real, dict(environ, PATH=os.pathsep.join(kept))


def write_new(path, text):
    """Write text to path as a new file; whatever is at path already (a file, a link) is removed first."""
    if os.path.lexists(path):
        os.unlink(path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0), 0o644)
    with io.open(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def copy_new(src, dst):
    """Copy the regular file src (not followed if it is a link) to dst as a new file, as write_new does."""
    fd = os.open(src, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0))
    with io.open(fd, "rb") as f:
        data = f.read()
    if os.path.lexists(dst):
        os.unlink(dst)
    fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0), 0o644)
    with io.open(fd, "wb") as f:
        f.write(data)


class Result(object):
    def __init__(self, measures, log, workdir):
        self.measures = measures
        self.log = log
        self.workdir = workdir


# Where the simulator runs. In the image ngspice looks for a file a kit names by a relative name (cap_cmomf.lib,
# ../../../../libs.ref/...) in its working directory, in the deck's directory and in the start-up file's directory
# (SP1b run 1: one trace with each moved alone), going up to four levels above them for sky130A. So all three are
# one directory DEPTH levels below a new directory that each run makes (tempfile.mkdtemp: a name nobody can work out
# beforehand, mode 700, outside the tree): a relative name going up DEPTH levels or fewer stays inside it.
DEPTH = 8                    # the deepest seen is 4 (sky130A); the margin is 4 more
WRITES = re.compile(r"^\s*(wrdata|write|wrs2p)\b(?:[ \t]+(\S+))?", re.I | re.M)


def written_by(deck):
    """The names of the files the deck's own lines write in the directory it runs in: the file named by wrdata, write
    (rawspice.raw when none is named) and wrs2p, when it is a plain name. Nothing else of a deck writes a file there
    under -b (.print goes to the log)."""
    names = set()
    for m in WRITES.finditer(deck):
        f = m.group(2) or ("rawspice.raw" if m.group(1).lower() == "write" else None)
        if f and f == os.path.basename(f) and f not in (".", ".."):
            names.add(f)
    return names


def strays(top, dirs, files, need):
    """What the directory top holds that this call did not make, or lacks: [(path below top, why)]. dirs: the
    directories this call made (relative to top, '' for top), each must be a real directory of mode 700 owned by
    this user; files: the files allowed, each a regular file with one link owned by this user; need: those of files
    that must be there. Links are not followed."""
    me = os.geteuid() if hasattr(os, "geteuid") else None
    found = []

    def look(path, rel):
        st = os.lstat(path)
        mode = st.st_mode
        if stat.S_ISDIR(mode):
            if rel not in dirs:
                found.append((rel, "a directory this call did not make"))
            elif stat.S_IMODE(mode) != 0o700:
                found.append((rel or ".", "a directory of mode %o, not 700" % stat.S_IMODE(mode)))
            elif me is not None and st.st_uid != me:
                found.append((rel or ".", "a directory owned by uid %d" % st.st_uid))
            for n in sorted(os.listdir(path)):
                look(os.path.join(path, n), os.path.join(rel, n) if rel else n)
        elif stat.S_ISREG(mode):
            if rel not in files:
                found.append((rel, "a file this call did not write"))
            elif st.st_nlink != 1:
                found.append((rel, "a file with %d links" % st.st_nlink))
            elif me is not None and st.st_uid != me:
                found.append((rel, "a file owned by uid %d" % st.st_uid))
        else:
            kind = ("a link" if stat.S_ISLNK(mode) else "a FIFO" if stat.S_ISFIFO(mode) else
                    "a socket" if stat.S_ISSOCK(mode) else "a device" if (stat.S_ISCHR(mode) or stat.S_ISBLK(mode)) else
                    "not a file or a directory")
            found.append((rel, kind))
    look(top, "")
    for rel in sorted(set(dirs) | set(need)):
        if not os.path.lexists(os.path.join(top, rel)):
            found.append((rel, "missing"))
    return found


def kept_in(keep):
    """Make keep (under ROOT/build/sim) a new, empty, real directory: a link or a file at keep, or at build/ or
    build/sim/, is removed, never followed; a directory at keep is removed with what it holds. Several runs of
    one process may be at this at once (a gate that starts its simulations side by side): build/ or build/sim/
    that another of them made between this call's look and its own making is taken if it is a real directory,
    and anything else found there then is not taken (the making's own error is raised). No test holds: two runs
    that both find a link or a file at build/ and both remove it (the second removal raises); two runs with the
    same deck and the same name at once, which share one directory under build/sim/; the first lines here, which
    make the tree's root when it is missing."""
    if not os.path.isdir(ROOT):
        os.makedirs(ROOT)
    for d in (os.path.join(ROOT, "build"), os.path.join(ROOT, "build", "sim")):
        if os.path.islink(d) or (os.path.lexists(d) and not os.path.isdir(d)):
            os.unlink(d)
        if not os.path.lexists(d):
            try:
                os.mkdir(d)
            except FileExistsError:
                if os.path.islink(d) or not os.path.isdir(d):
                    raise
    if os.path.islink(keep) or (os.path.lexists(keep) and not os.path.isdir(keep)):
        os.unlink(keep)
    elif os.path.lexists(keep):
        shutil.rmtree(keep)
    os.mkdir(keep)


def run(kit, corner, body, name, cells=True, seed=None, need=(), timeout=600):
    for key in ("process_section", "supply_v", "temperature_c"):
        if key not in corner:
            raise SpiceError("the corner has no '%s'" % key)
    lines = ["* %s | kit %s | section %s | %.4g V | %.4g C" % (name, kit, corner["process_section"], corner["supply_v"], corner["temperature_c"])]
    lines += kits.model_lines(kit, corner["process_section"])
    if cells:
        lines.append(".include %s" % kits.path_of(kit, "cells"))
    lines.append(".temp %.6g" % corner["temperature_c"])
    lines.append(".param vdd=%.6g" % corner["supply_v"])
    if seed is not None:
        # Measured in P0b on ngspice-47: a seed given here repeats; `set rndseed` in the start-up file does not.
        lines.append(".option seed=%d" % int(seed))
    lines.append(body.strip("\n"))
    lines.append(".end")
    deck = "\n".join(lines) + "\n"
    tag = hashlib.sha256(deck.encode("utf-8")).hexdigest()[:10]
    keep = os.path.join(ROOT, "build", "sim", "%s-%s" % (re.sub(r"[^A-Za-z0-9_.-]", "_", name), tag))
    init_path = kits.path_of(kit, "init")
    if init_path in INIT_FAULTS:
        raise SpiceError("%s: the start-up file %s of kit %s is not the one env/kits.json pins (%s), so it is not taken"
                         % (name, init_path, kit, INIT_FAULTS[init_path]))
    if init_path not in INITS:
        raise SpiceError("%s: the start-up file %s of kit %s was not read when sim/spice.py was loaded, so it is not read "
                         "now (a process that ran before the load could have removed it to put its own there later)"
                         % (name, init_path, kit))
    init = INITS[init_path]                     # as it was when this module was loaded
    program, env = simulator(dict(os.environ, PDK=kit))
    top = tempfile.mkdtemp(prefix="openphy-sim-")
    try:
        real_root = os.path.realpath(ROOT)
        if os.path.realpath(top) == real_root or os.path.realpath(top).startswith(real_root.rstrip(os.sep) + os.sep):
            raise SpiceError("%s: the simulator's new directory %s is inside the tree %s" % (name, top, ROOT))
        dirs = [""]
        for i in range(1, DEPTH + 1):
            dirs.append(os.path.join(dirs[-1], str(i)) if dirs[-1] else str(i))
            os.mkdir(os.path.join(top, dirs[-1]), 0o700)
        work = os.path.join(top, dirs[-1])
        ours = {os.path.join(dirs[-1], "deck.spice"): deck, os.path.join(dirs[-1], ".spiceinit"): init}
        for rel, text in sorted(ours.items()):
            write_new(os.path.join(top, rel), text)
        bad = strays(top, dirs, ours, ours)
        if bad:
            raise SpiceError("%s: the simulator was not started: its new directory %s holds what this call did not "
                             "make: %s" % (name, top, "; ".join("%s (%s)" % b for b in bad)))
        env["SPICE_USERINIT_DIR"] = work
        timed_out = False
        try:
            p = subprocess.run([program, "-b", "deck.spice"], cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out, p = True, None
        deck_writes = {os.path.join(dirs[-1], f) for f in written_by(deck)}
        bad = strays(top, dirs, set(ours) | deck_writes, ours)
        for rel, text in sorted(ours.items()):
            if os.path.isfile(os.path.join(top, rel)) and not os.path.islink(os.path.join(top, rel)):
                with io.open(os.path.join(top, rel), encoding="utf-8", errors="replace", newline="") as f:
                    if f.read() != text:
                        bad.append((rel, "changed since this call wrote it"))
        kept_in(keep)
        for rel in sorted(set(ours) | deck_writes):
            f = os.path.join(top, rel)
            if os.path.isfile(f) and not os.path.islink(f):
                copy_new(f, os.path.join(keep, os.path.basename(rel)))
        if bad:
            raise SpiceError("%s: after the simulator ended its directory %s held what neither this call nor the deck "
                             "accounts for (deck in %s): %s" % (name, top, keep, "; ".join("%s (%s)" % b for b in bad)))
    finally:
        shutil.rmtree(top, ignore_errors=True)
    work = keep
    if timed_out:
        raise SpiceError("%s: the simulator did not finish in %d s (deck in %s)" % (name, timeout, work))
    log = p.stdout.decode("utf-8", "replace")
    write_new(os.path.join(work, "log.txt"), log)
    low = log.lower()
    if p.returncode != 0 or "fatal" in low or "simulation interrupted" in low or "could not find include" in low:
        tail = "\n".join(log.splitlines()[-15:])
        raise SpiceError("%s: the simulator failed (exit %d; deck in %s):\n%s" % (name, p.returncode, work, tail))
    return Result(measures_of(log, need, name, work), log, work)


def measures_of(log, need, name, work):
    """The measurements in a simulator's log, by name. One the caller needs must be there once: a missing one and
    one printed twice are both refused by name. Twice means the analysis ran twice (a `run` inside a .control
    block does that under -b when the deck holds .meas or .print; GF2 and GF4 measured it) or that some other
    line of the log has a measurement's form. Until 2026-12-09 the last of two was kept without a word."""
    found = {}
    for line in log.splitlines():
        m = MEAS.match(line)
        if m:
            try:
                value = float(m.group(2))
            except ValueError:            # '1.2.3' has a number's characters and is none: not a measurement
                continue
            found.setdefault(m.group(1).lower(), []).append(value)
    tail = "\n".join(log.splitlines()[-15:])
    missing = [n for n in need if n.lower() not in found]
    if missing:
        raise SpiceError("%s: no measurement named %s in the log (deck in %s):\n%s" % (name, ", ".join(missing), work, tail))
    twice = [n for n in need if len(found[n.lower()]) > 1]
    if twice:
        raise SpiceError("%s: measured more than once: %s (deck in %s). The analysis ran twice, or a line of the log has a "
                         "measurement's form; neither is read as a result:\n%s" % (name, ", ".join(twice), work, tail))
    return {k: v[-1] for k, v in found.items()}


def corner_of(profile, name):
    """A corner by name from a loaded profile (spec/profile.py)."""
    return profile.corner(name)
