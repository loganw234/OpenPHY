"""What parcel A's tests share: where the tool under test is, the kits' files as the tests name them, and the contract's
corners.

The tool is loaded by its path, never by name (under `python3 -I` the image's own module named `liberty` would be
taken). PA_TOOL_DIR, if set, names the directory the tool is taken from (the breaks run the tests on a broken copy);
otherwise it is tools/profile/ of this tree.

The kits' file names below are the tests' own, written from the kits' directories (r01-explore1), not taken from the
tool: a test that compared the tool's choice of file with itself would hold nothing. The corners are gate A's README's
table "The corners, fixed here", the contract.
"""
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.environ.get("PA_TOOL_DIR") or os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PDK = os.environ.get("PDK_ROOT")

KITS = {
    "ihp-sg13g2": {
        "lib_dir": "libs.ref/sg13g2_stdcell/lib",
        "files": {"slow": "sg13g2_stdcell_slow_1p08V_125C.lib.gz", "typical": "sg13g2_stdcell_typ_1p20V_25C.lib.gz",
                  "fast": "sg13g2_stdcell_fast_1p32V_m40C.lib.gz"},
        "inv": "sg13g2_inv_1", "nand": "sg13g2_nand2_1", "library": "sg13g2_stdcell",
        "lef": "libs.ref/sg13g2_stdcell/lef/sg13g2_tech.lef",
        "spice": "libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice",
        "first_metal": "Metal1",
    },
    "sky130A": {
        "lib_dir": "libs.ref/sky130_fd_sc_hd/lib",
        "files": {"slow": "sky130_fd_sc_hd__ss_100C_1v60.lib.gz", "typical": "sky130_fd_sc_hd__tt_025C_1v80.lib.gz",
                  "fast": "sky130_fd_sc_hd__ff_n40C_1v95.lib.gz"},
        "inv": "sky130_fd_sc_hd__inv_1", "nand": "sky130_fd_sc_hd__nand2_1", "library": "sky130_fd_sc_hd",
        "lef": "libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef",
        "spice": "libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice",
        "first_metal": "met1",
    },
    "gf180mcuD": {
        "lib_dir": "libs.ref/gf180mcu_fd_sc_mcu7t5v0/lib",
        "files": {"slow": "gf180mcu_fd_sc_mcu7t5v0__ss_125C_4v50.lib.gz", "typical": "gf180mcu_fd_sc_mcu7t5v0__tt_025C_5v00.lib.gz",
                  "fast": "gf180mcu_fd_sc_mcu7t5v0__ff_n40C_5v50.lib.gz"},
        "inv": "gf180mcu_fd_sc_mcu7t5v0__inv_1", "nand": "gf180mcu_fd_sc_mcu7t5v0__nand2_1", "library": "gf180mcu_fd_sc_mcu7t5v0",
        "lef": "libs.ref/gf180mcu_fd_sc_mcu7t5v0/techlef/gf180mcu_fd_sc_mcu7t5v0__nom.tlef",
        "spice": "libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice",
        "first_metal": "Metal1",
    },
}

# gate A's README, "The corners, fixed here": process section, supply in V, temperature in C
CONTRACT = {
    "ihp-sg13g2": {"slow": ("ss", 1.08, 125.0), "typical": ("tt", 1.2, 25.0), "fast": ("ff", 1.32, -40.0)},
    "sky130A": {"slow": ("ss", 1.6, 100.0), "typical": ("tt", 1.8, 25.0), "fast": ("ff", 1.95, -40.0)},
    "gf180mcuD": {"slow": ("ss", 4.5, 125.0), "typical": ("typical", 5.0, 25.0), "fast": ("ff", 5.5, -40.0)},
}
CORNERS = ("slow", "typical", "fast")
TABLES = ("cell_rise", "cell_fall", "rise_transition", "fall_transition")
# the units the README names ("Units"), each with what it is in ps or fF, written here from the units' definitions
TIME_UNITS_PS = {"s": "1e12", "ms": "1e9", "us": "1e6", "ns": "1e3", "ps": "1", "fs": "1e-3"}
CAP_UNITS_FF = {"pf": "1e3", "ff": "1"}


def load_path(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def tool(name):
    """The tool's module (liberty or write_profile) from TOOL, loaded once."""
    key = "pa_under_test_" + name
    if key not in sys.modules:
        load_path(key, os.path.join(TOOL, name + ".py"))
    return sys.modules[key]


def second():
    key = "pa_second_reader"
    if key not in sys.modules:
        load_path(key, os.path.join(HERE, "pa_second_reader.py"))
    return sys.modules[key]


def timing_path(kit, corner):
    k = KITS[kit]
    return os.path.join(PDK, kit, k["lib_dir"], k["files"][corner])


def need_pdk(case):
    """Fails (never skips: a skipped test would count as passed) when the kits' files are not there."""
    if not PDK or not os.path.isdir(PDK):
        case.fail("PDK_ROOT is not set: this test runs in the image (python -I env/run -- ...)")


NUMBER = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
SLEW_VAR = "input_net_transition"
LOAD_VAR = "total_output_net_capacitance"


def message_faults(msg, cell, table, passed, all_vars=(SLEW_VAR, LOAD_VAR)):
    """What an OutsideTableError's message lacks, by the contract (gate A's README, "What the message must hold"): the
    cell; the table; for each axis passed (variable, value asked for, end passed) its variable, and the value and the
    end as numbers within 1e-4 of themselves, relative (the cell's and the table's names are taken out before numbers are
    read, so their digits are not read); and, when one axis is passed, no other variable's name. [] when it holds all."""
    faults = []
    if cell not in msg:
        faults.append("no cell name")
    if table not in msg:
        faults.append("no table name")
    rest = msg.replace(cell, " ").replace(table, " ")
    nums = []
    for m in NUMBER.finditer(rest):
        try:
            nums.append(float(m.group()))
        except ValueError:
            pass

    def has(x):
        return any(abs(n - x) <= 1e-4 * max(abs(x), 1e-300) for n in nums)

    for var, value, end in passed:
        if var not in msg:
            faults.append("no variable %s" % var)
        if not has(value):
            faults.append("no value %r" % value)
        if not has(end):
            faults.append("no end %r" % end)
    if len(passed) == 1:
        for other in all_vars:
            if other != passed[0][0] and other in msg:
                faults.append("names the other axis %s" % other)
    return faults


def must(case, what, fn, *args):
    """fn(*args), a call of the tool that must answer: whatever it raises is a failed assertion of the case
    (case.fail, naming what and the exception), not an error of the test. So a broken tool that raises where it should
    answer is judged by an assertion (tests/breaks.py counts only those as caught)."""
    try:
        return fn(*args)
    except Exception as exc:
        case.fail("%s: raised %s: %s" % (what, type(exc).__name__, exc))


def must_refuse(case, kind, what, fn, *args):
    """fn(*args), a call of the tool that must raise kind (an exception class): its answer, or an exception of another
    class, is a failed assertion of the case. Returns the exception."""
    try:
        got = fn(*args)
    except Exception as exc:
        if not isinstance(exc, kind):
            case.fail("%s: raised %s (%s), not %s" % (what, type(exc).__name__, exc, kind.__name__))
        return exc
    case.fail("%s: answered %r; %s was wanted" % (what, got, kind.__name__))


def report(line):
    """A line the report quotes: written to standard error, flushed, so that it stands in the run's output."""
    sys.stderr.write("PA-REPORT " + line + "\n")
    sys.stderr.flush()
