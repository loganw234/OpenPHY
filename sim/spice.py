"""The one SPICE runner. Every simulation in OpenPHY goes through run().

It works inside the tool image (python -I env/run -- python3 ...). The corner is a profile's corner: a process
section, a supply and a temperature. Nothing else chooses a model file.

    from sim import spice
    r = spice.run("ihp-sg13g2", corner, body, name="inv_delay", need=("tpd",))
    r.measures["tpd"]

Name in `need` every measurement you will read: one that the log does not hold, or holds twice, is then refused
by name (SpiceError). A measurement read without being named there is whatever the log happened to hold.

The deck is: the kit's model lines for the section, the standard cells if asked for, .temp, .param vdd, then
the body as given. The body holds the circuit, the analysis and the .meas lines. Each run leaves its deck and
its log under build/sim/, which is not in version control.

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
  the user can write or make, is refused by name, since either would load a library of the parcel's choosing;
- the kit's start-up file (.spiceinit) is read once, when this module is loaded: one kit's (sky130A) is
  /headless/.spiceinit, in the home a parcel's process can write. The copy taken at load is the one each run
  writes beside its deck. A kit whose start-up file could not be read at load is read at the run, as before;
- the deck, the start-up file and the log are written as new files, each one that is there already (a link a
  parcel's process left, say) removed first;
- the deck goes to the simulator on its input, and the simulator is started in its own directory (held to be one
  the user can neither write nor make): ngspice looks for a file a kit's file names as relative in the directory it
  runs in and in the directory of the deck's file (SP1's runs in the image saw it look in the work directory for
  ihp-sg13g2's and gf180mcuD's models, and for sky130A's under build/ and the tree's top by ../../ and ../../../,
  all places a parcel's process can make). The deck file is still written, for the reader.
"Can write" is the access check or ownership (writer_of). Under env/run the PATH is the pinned one and none of this
refuses; under the image's own PATH, whose first entry /headless/.local/bin does not exist and can be made, every
run refuses. What this does NOT cover: a process of the parcel's still alive during the run (it can rewrite the deck
or the start-up file between their writing and the simulator's reading of them); a parcel's process that ran before
this module was loaded (what it did to PATH's directories is refused, as above, but a start-up file it changed in
the home before the load would be the one taken); the files the deck reads (the kit's models, found under PDK_ROOT,
which env/inside.py checks against their manifests).
"""
import hashlib
import io
import os
import re
import subprocess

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
    return os.access(path, os.W_OK) or os.stat(path).st_uid == os.geteuid()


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


def read_inits():
    """The kits' start-up files, read now: {path: text}. A kit whose file cannot be found or read is left out."""
    got = {}
    for kit in kits.KITS:
        try:
            path = kits.path_of(kit, "init")
            with io.open(path, encoding="utf-8") as f:
                got[path] = f.read()
        except (OSError, RuntimeError, KeyError, UnicodeDecodeError):
            pass
    return got


SIMULATOR = find(NAME, os.environ.get("PATH", ""))
INITS = read_inits()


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


class Result(object):
    def __init__(self, measures, log, workdir):
        self.measures = measures
        self.log = log
        self.workdir = workdir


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
    work = os.path.join(ROOT, "build", "sim", "%s-%s" % (re.sub(r"[^A-Za-z0-9_.-]", "_", name), tag))
    os.makedirs(work, exist_ok=True)
    write_new(os.path.join(work, "deck.spice"), deck)
    init_path = kits.path_of(kit, "init")
    if init_path in INITS:
        init = INITS[init_path]                 # as it was when this module was loaded
    else:
        with io.open(init_path, encoding="utf-8") as f:
            init = f.read()
    write_new(os.path.join(work, ".spiceinit"), init)
    program, env = simulator(dict(os.environ, PDK=kit, SPICE_USERINIT_DIR=work))
    # The deck goes in on the simulator's input, and it is started in its own directory (held above to be one this user
    # can neither write nor make): ngspice looks for a name a kit's file gives as relative (sky130A's ../../libs.ref/...,
    # ihp-sg13g2's cap_cmomf.lib and the like) in the directory it runs in and in the deck file's directory, and the work
    # directory is under build/, which a parcel's process can write. The start-up file is read from SPICE_USERINIT_DIR.
    try:
        p = subprocess.run([program, "-b"], input=deck.encode("utf-8"), cwd=os.path.dirname(program), env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired:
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
                found.setdefault(m.group(1).lower(), []).append(float(m.group(2)))
            except ValueError:
                pass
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
