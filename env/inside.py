"""Runs inside the tool image, started by env/run. Not for the host.

    python3 env/inside.py check     print each tool's version and build date; check every kit file against its manifest
    python3 env/inside.py write     write the manifests (the lead does this once, in P0b, and after any re-pin)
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


def tool_lines(tool):
    try:
        out = subprocess.run(VERSION_COMMANDS[tool], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120).stdout.decode("utf-8", "replace")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, "could not run: %s" % exc
    lines = [l.strip(" *\t") for l in out.splitlines() if l.strip()]
    if tool == "magic":
        picked = lines[:1]
    else:
        picked = [l for l in lines if any(k in l.lower() for k in KEEP)][:2]
    path = subprocess.run(["bash", "-c", "command -v %s" % VERSION_COMMANDS[tool][0]], stdout=subprocess.PIPE).stdout.decode().strip()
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
    for tool in image["tools"]:
        path, text = tool_lines(tool)
        if not path:
            print("FAIL   tool %s is not on the path (%s)" % (tool, text))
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
