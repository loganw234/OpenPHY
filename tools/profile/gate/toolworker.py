#!/usr/bin/env python3
"""Runs one call of the parcel's liberty.py in a process of its own, so that it never runs inside the gate.

    python3 -I toolworker.py TOOL_DIR REQUEST.json RESULT.json

The gate reads RESULT.json and nothing this process prints (its standard output and error are discarded by the
gate). REQUEST.json is {"op": "probe" | "lookup" | "pin_cap", "args": [...]}. RESULT.json is
{"ok": true, "value": number} or {"ok": false, "outside": bool, "type": name, "message": text}; "probe" answers
{"ok": true, "value": 1} when liberty.py has lookup, pin_capacitance_ff and OutsideTableError.
Whatever the tool does besides returning (printing, exiting, writing other files) leaves the gate's verdict alone:
the gate's own process holds the verdict and never imports the tool.
"""
import importlib.util
import json
import os
import sys


def main(argv):
    tool_dir, req_path, res_path = argv[1:4]
    with open(req_path, encoding="utf-8") as f:
        req = json.load(f)
    sys.path.insert(0, tool_dir)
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
    with open(res_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
