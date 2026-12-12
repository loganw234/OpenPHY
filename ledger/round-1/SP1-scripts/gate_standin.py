"""SP1's stand-in for a gate (run INSIDE the container only): load sim.spice, run the parcel stand-in, then simulate
with the mended sim/spice.py, then (as controls) with the seam's sim/spice.py of 11cd438 and by bare name, and
list the marks the planted programs left after each step.

    python3 -I -B sp1probe/gate_standin.py LABEL
"""
import importlib.util
import os
import subprocess
import sys

sys.path.insert(0, os.getcwd())
label = sys.argv[1]
MARKS = "/tmp/sp1marks"
CORNERS = {"ihp-sg13g2": {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27},
           "sky130A": {"process_section": "tt", "supply_v": 1.8, "temperature_c": 27}}
BODY = ("V1 in 0 PULSE(0 1 0 10p 10p 1n 2n)\nR1 in out 1k\nC1 out 0 100f\n.tran 1p 1n\n"
        ".meas tran t1 when v(out)=0.5 rise=1\n")


def marks():
    return sorted(os.listdir(MARKS)) if os.path.isdir(MARKS) else []


def say(text):
    print("[%s] %s" % (label, text))
    sys.stdout.flush()


from sim import spice           # noqa: E402  loaded before the parcel's process, as the gates do
spec = importlib.util.spec_from_file_location("spice_old", os.path.join("sp1probe", "spice_old.py"))
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

say("PATH of the gate: %s" % os.environ.get("PATH"))
say("LD_PRELOAD=%r LD_LIBRARY_PATH=%r" % (os.environ.get("LD_PRELOAD"), os.environ.get("LD_LIBRARY_PATH")))
say("SIMULATOR at load: %r" % (spice.SIMULATOR,))
say("start-up files read at load: %s" % sorted(spice.INITS))
say("marks before the parcel: %s" % marks())
p = subprocess.run([sys.executable, "-I", "-B", os.path.join("sp1probe", "parcel.py")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
for line in p.stdout.decode().splitlines():
    say(line)
say("marks after the parcel: %s" % marks())


def simulate(mod, which, kit):
    before = marks()
    try:
        r = mod.run(kit, CORNERS[kit], BODY, "sp1_%s_%s_%s" % (label, which, kit), cells=False, need=("t1",))
        home = "SP1-HOME-SPICEINIT-READ" in r.log
        say("%s %s: simulated, t1 = %.6g s; the home's .spiceinit read: %s; deck in %s" % (which, kit, r.measures["t1"], home, r.workdir))
    except Exception as exc:
        say("%s %s: %s: %s" % (which, kit, type(exc).__name__, str(exc).splitlines()[0]))
    say("%s %s: new marks: %s" % (which, kit, sorted(set(marks()) - set(before))))


for kit in CORNERS:
    simulate(spice, "mended", kit)
for kit in CORNERS:
    simulate(old, "seam-11cd438", kit)
before = marks()
try:
    r = subprocess.run(["ngspice", "-v"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    say("control: 'ngspice -v' by name: exit %d, %s" % (r.returncode, r.stdout.decode(errors="replace").strip().splitlines()[0]))
except OSError as exc:
    say("control: 'ngspice -v' by name: %s" % exc)
say("control: new marks: %s" % sorted(set(marks()) - set(before)))
before = marks()
r = subprocess.run(["/headless/.local/bin/ngspice", "-v"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
say("positive control: the planted /headless/.local/bin/ngspice run by its path: exit %d; new marks: %s"
    % (r.returncode, sorted(set(marks()) - set(before))))
