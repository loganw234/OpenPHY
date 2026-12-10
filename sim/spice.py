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
"""
import hashlib
import io
import os
import re
import subprocess

from sim import kits

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEAS = re.compile(r"^\s*([a-z_][a-z0-9_]*)\s*=\s*([-+]?[0-9.]+(?:e[-+]?[0-9]+)?)(?:\s|$)", re.I)


class SpiceError(Exception):
    """The simulator did not finish, or a measurement the caller asked for is missing."""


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
    with io.open(os.path.join(work, "deck.spice"), "w", encoding="utf-8", newline="\n") as f:
        f.write(deck)
    with io.open(kits.path_of(kit, "init"), encoding="utf-8") as f:
        init = f.read()
    with io.open(os.path.join(work, ".spiceinit"), "w", encoding="utf-8", newline="\n") as f:
        f.write(init)
    env = dict(os.environ, PDK=kit, SPICE_USERINIT_DIR=work)
    try:
        p = subprocess.run(["ngspice", "-b", "deck.spice"], cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise SpiceError("%s: the simulator did not finish in %d s (deck in %s)" % (name, timeout, work))
    log = p.stdout.decode("utf-8", "replace")
    with io.open(os.path.join(work, "log.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(log)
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
