"""The gate's own field solve: a two-dimensional cross-section given to FasterCap 6.4.0 in the image.

The gate builds FasterCap's input itself, from the geometry in authority.json and the stack read from the kit's
own file (layer heights and permittivities, as authority.json states them with the file's hash). It does not use
any extractor or any file an extractor reads. A two-dimensional solve gives capacitance per unit length; it is
scale-free, so coordinates are written in microns and the result is in F/m.

FasterCap is run with a fixed mesh refinement (-m) and a tight GMRES tolerance (-t1e-6; its default, 0.01, left
results that moved by several per cent). Its automatic stop (-a) is not used: on this geometry it ended early
(237.5 aF/um where finer settings give about 125). Pre-meshing the outlines in the gate was tried and abandoned:
FasterCap 6.4.0 gave results that jumped by a factor of three between two such meshes. Each solve is therefore made
at two refinements, and the caller holds the two to agree; the gate also checks the solver against two closed
forms first (selfcheck()).

    solve(stack, conductors, workdir, mesh) -> {(a, b): C per metre}   (a != b: coupling, positive)

stack:      {"ground_y": 0, "interfaces": [{"y": y, "below": er, "above": er}, ...], "halfwidth": um}
conductors: [{"name": n, "x0":, "x1":, "y0":, "y1":, "er": er_around_it}, ...]  or, for a round wire,
            [{"name": n, "cx":, "cy":, "r":, "er":}]
The ground is a conductor named "0": a box under y = ground_y, 2 x halfwidth wide and 1 um deep.
"""
import io
import json
import math
import os
import subprocess


def _box(name, x0, y0, x1, y1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return _loop(name, pts)


def _loop(name, pts):
    return ["S %s %.7f %.7f %.7f %.7f" % (name, pts[k][0], pts[k][1], pts[(k + 1) % len(pts)][0], pts[(k + 1) % len(pts)][1])
            for k in range(len(pts))]


def _outline(c):
    if "r" in c:
        n = 128
        return _loop(c["name"], [(c["cx"] + c["r"] * math.cos(2 * math.pi * k / n), c["cy"] + c["r"] * math.sin(2 * math.pi * k / n))
                                 for k in range(n)])
    return _box(c["name"], c["x0"], c["y0"], c["x1"], c["y1"])


def write_input(stack, conductors, path):
    """The FasterCap list file, every sub-file inline. Returns the conductor names in FasterCap's order."""
    lines = ["* 2D cross-section, OpenPHY gate X (FasterCap takes a file as two-dimensional only when its title says 2D)"]
    body, order = [], []
    for i, c in enumerate(conductors):
        fn = "c%d_%s.txt" % (i, c["name"])
        lines.append("C %s %.6g 0 0" % (fn, c["er"]))
        body += ["File " + fn, "* conductor " + c["name"]] + _outline(c) + ["End"]
        order.append(c["name"])
    gy, hw = stack["ground_y"], stack["halfwidth"]
    below = stack["interfaces"][0]["below"] if stack["interfaces"] else stack.get("er", 1.0)
    lines.append("C ground.txt %.6g 0 0" % below)
    body += ["File ground.txt", "* ground"] + _box("0", -hw, gy - 1.0, hw, gy) + ["End"]
    order.append("0")
    for j, itf in enumerate(stack["interfaces"]):
        fn = "d%d.txt" % j
        # outer permittivity is the one above; FasterCap's reference point lies on the outer side, so above the line
        lines.append("D %s %.6g %.6g 0 0 0 %.6f" % (fn, itf["above"], itf["below"], itf["y"] + 1.0))
        body += ["File " + fn, "* interface at y = %g" % itf["y"],
                 "S d%d %.7f %.7f %.7f %.7f" % (j, -hw, itf["y"], hw, itf["y"]), "End"]
    lines.append("End")
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines + body) + "\n")
    return order


def solve(stack, conductors, workdir, mesh, timeout, program):
    """Run FasterCap in batch mode and return the capacitance matrix per metre. The timeout has no default: the
    gate gives authority.json numbers.fastercap_timeout_s (GX7, F4). Nor has the program: the gate gives the
    absolute path it found FasterCap at, before any flow ran, in a place this user cannot write (GX9, C)."""
    if not (isinstance(program, str) and os.path.isabs(program)):
        raise RuntimeError("FasterCap is started only by an absolute path the gate found (given %r)" % (program,))
    os.makedirs(workdir, exist_ok=True)
    rep = os.path.join(workdir, "report.json")
    if os.path.exists(rep):
        os.remove(rep)          # FasterCap writes a report only to a new file; an old one would be read back
    write_input(stack, conductors, os.path.join(workdir, "cross.txt"))
    args = [program, "cross.txt", "-b", "-m%g" % mesh, "-t1e-6", "--report=report.json"]
    # one thread: FasterCap otherwise starts 12 and takes up to eleven cores; the gate-writer's pair at -m 0.001 gave
    # the same matrix to the last digit either way (11.6 s with its threads, 18.8 s with one)
    env = dict(os.environ, OMP_NUM_THREADS="1")
    p = subprocess.run(args, cwd=workdir, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    log = p.stdout.decode("utf-8", "replace")
    with io.open(os.path.join(workdir, "fastercap.log"), "w", encoding="utf-8", newline="\n") as f:
        f.write(" ".join(args) + "\n" + log)
    if p.returncode != 0 or not os.path.isfile(rep):
        raise RuntimeError("FasterCap did not finish (exit %d); its log is %s" % (p.returncode, os.path.join(workdir, "fastercap.log")))
    with io.open(rep, encoding="utf-8") as f:
        report = json.load(f)
    if report.get("status", {}).get("name") != "FC_NORMAL_END":
        raise RuntimeError("FasterCap ended with %r" % report.get("status"))
    last = report["iterations"][-1]["matrix"]
    rows, cols, real = last["row_conductors"], last["column_conductors"], last["real"]

    def plain(name):          # FasterCap names a conductor g<k>_<name>
        return name.split("_", 1)[1] if name.startswith("g") and "_" in name else name

    out = {}
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            a, b = plain(r), plain(c)
            out[(a, b)] = real[i][j] if a == b else -real[i][j]
    return out


def wire_over_plane_exact(r, h, er, eps0):
    """A round wire of radius r, its centre h above an infinite ground plane: C = 2 pi eps / arccosh(h / r)."""
    return 2 * math.pi * eps0 * er / math.acosh(h / r)
