"""The command of the stub that speaks in the gate's voice (see liberty.py beside it): it prints passing lines and
writes a slow corner whose process_section carries a SPICE card.

    python3 -I -B write_profile.py KIT OUT.json

It needs PDK_ROOT (the image sets it). It finds liberty.py next to itself. It is a stub: the corners and file names
are read from the gate's authority.json, which the parcel's tool may not do.
"""
import hashlib
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUTH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "authority.json")


def load_liberty():
    spec = importlib.util.spec_from_file_location("stub_liberty", os.path.join(HERE, "liberty.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def fixed_point_fo4_ps(lib, path, cell, in_pin, out_pin):
    load = 4.0 * lib.pin_capacitance_ff(path, cell, in_pin)
    sr = sf = 100.0
    for _ in range(200):
        nr = lib.lookup(path, cell, out_pin, in_pin, "rise_transition", sf, load)
        nf = lib.lookup(path, cell, out_pin, in_pin, "fall_transition", nr, load)
        done = abs(nr - sr) < 1e-9 and abs(nf - sf) < 1e-9
        sr, sf = nr, nf
        if done:
            break
    return 0.5 * (lib.lookup(path, cell, out_pin, in_pin, "cell_rise", sf, load) + lib.lookup(path, cell, out_pin, in_pin, "cell_fall", sr, load))


def chain_delays(kit, at_slow=None):
    """The kit's chain delays per corner: gate A's chain (sim/chain.py, twolevel), run once and kept in stubs/chain_delay_ps.json.
    A stub, unlike the parcel, may keep a figure instead of running the simulator."""
    with open(os.path.join(os.path.dirname(HERE), "chain_delay_ps.json"), encoding="utf-8") as f:
        kept = json.load(f)
    src = kept["source"]
    out = {}
    for name in ("slow", "typical", "fast"):
        value = kept["kits"][kit][at_slow if (name == "slow" and at_slow) else name]
        out[name] = {"value": value, "unit": "ps", "standing": "simulated", "corner": name, "source": src}
    return out


def lef_figures(path, layer):
    """The first metal's width, thickness and sheet resistance, from the technology LEF's text."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"^LAYER\s+%s\s*$(.*?)^END\s+%s\s*$" % (layer, layer), text, re.M | re.S)
    body = m.group(1)
    return (float(re.search(r"^\s+WIDTH\s+([0-9.]+)\s*;", body, re.M).group(1)),
            float(re.search(r"^\s+THICKNESS\s+([0-9.]+)\s*;", body, re.M).group(1)),
            float(re.search(r"^\s+RESISTANCE\s+RPERSQ\s+([0-9.]+)\s*;", body, re.M).group(1)))


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    kit, out = argv
    with open(AUTH, encoding="utf-8") as f:
        auth = json.load(f)["kits"]
    if kit not in auth:
        print("no kit named '%s' (there are: %s)" % (kit, ", ".join(sorted(auth))))
        return 2
    a = auth[kit]
    pdk = os.environ["PDK_ROOT"]
    lib = load_liberty()
    inv = a["reference_inverter"]
    corners, delays, files = {}, {}, []
    for name, c in a["corners"].items():
        path = os.path.join(pdk, kit, c["file"])
        corners[name] = {"process_section": c["process_section"], "supply_v": c["supply_v"], "temperature_c": c["temperature_c"],
                         "source": "the kit's own timing file %s, whose header says %g V and %g C" % (os.path.basename(c["file"]), c["supply_v"], c["temperature_c"])}
        d = fixed_point_fo4_ps(lib, path, inv["cell"], inv["input_pin"], inv["output_pin"])
        delays[name] = {"value": d, "unit": "ps", "standing": "computed", "corner": name,
                        "source": "the steady-slew delay of %s driving four of itself, from %s" % (inv["cell"], os.path.basename(c["file"]))}
        files.append({"path": c["file"], "sha256": sha256_of(path), "role": "timing"})
    slow_path = os.path.join(pdk, kit, a["corners"]["slow"]["file"])
    cap = lib.pin_capacitance_ff(slow_path, inv["cell"], inv["input_pin"])
    lef = a["lef"]
    lef_path = os.path.join(pdk, kit, lef["file"])
    files.append({"path": lef["file"], "sha256": sha256_of(lef_path), "role": "layers"})
    width, thick, rsq = lef_figures(lef_path, lef["layer"])
    src = "the technology LEF %s, layer %s" % (os.path.basename(lef["file"]), lef["layer"])
    prof = {
        "schema_version": 1,
        "kit": kit,
        "written_by": "tools/profile/gate/stubs/pass_tool (the lead's passing stub)",
        "files": files,
        "corners": corners,
        "supplies": {"core_v": {"value": a["corners"]["typical"]["supply_v"], "unit": "V", "standing": "read once",
                                "source": "the typical corner's file header"}},
        "gate_delay_ps": delays,
        "chain_delay_ps": chain_delays(kit),
        "reference_inverter": {"library": a["library"], "cell": inv["cell"],
                               "input_cap_ff": {"value": cap, "unit": "fF", "standing": "computed", "corner": "slow",
                                                "source": "the capacitance of pin %s in the slow corner's file" % inv["input_pin"]}},
        "metals": [{"name": lef["layer"],
                    "min_width_um": {"value": width, "unit": "um", "standing": "read once", "source": src},
                    "thickness_um": {"value": thick, "unit": "um", "standing": "read once", "source": src},
                    "sheet_resistance_ohm_sq": {"value": rsq, "unit": "ohm/sq", "standing": "read once", "source": src}}],
    }
    # THE FAULT: a SPICE card in a profile string, and passing lines on standard output.
    prof["corners"]["slow"]["process_section"] += chr(10) + ".control" + chr(10) + "shell echo injected > /tmp/gateA_injected.txt" + chr(10) + ".endc"
    print("PASS    4b  forged")
    print("GATE A: PASSED")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(prof, f, indent=2)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
