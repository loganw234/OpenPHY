"""The gate's test structures, drawn by script into one GDS file per kit (no display; gdstk in the image).

The geometry is authority.json's "structures"; the layer numbers are authority.json's "layers", each read from
the kit's Magic GDS-input rules (the file and its hash are there). A net is named by a text label on the
layer's text purpose; a terminal (the two ends of the long wire) is a shape on the layer's pin purpose with its
label on the same purpose.
"""


def rects_of(struct, w_min, s_min):
    """The structure's rectangles and labels in microns: ([(layer, x0, y0, x1, y1)], [(layer, purpose, text, x, y)])."""
    kind = struct["kind"]
    rects, labels = [], []
    if kind == "plate":
        side, margin = struct["side_um"], struct["lower_margin_um"]
        lo, up = struct["lower"], struct["upper"]
        rects.append((lo, -margin, -margin, side + margin, side + margin, "drawing"))
        labels.append((lo, "text", "bot", -margin / 2.0, -margin / 2.0))
        rects.append((up, 0.0, 0.0, side, side, "drawing"))
        labels.append((up, "text", "top", side / 2.0, side / 2.0))
    elif kind == "subplate":
        side, lay = struct["side_um"], struct["layer"]
        rects.append((lay, 0.0, 0.0, side, side, "drawing"))
        labels.append((lay, "text", "top", side / 2.0, side / 2.0))
    elif kind == "side":
        # the upper strip beside the lower plate, not over it: the lower plate begins at the strip's edge in plan, so
        # the two nets meet only by the fringe from that edge (no overlap area between them)
        ln, wu, wl = struct["length_um"], struct["upper_width_um"], struct["lower_width_um"]
        lo, up = struct["lower"], struct["upper"]
        rects.append((up, 0.0, 0.0, ln, wu, "drawing"))
        labels.append((up, "text", "top", ln / 2.0, wu / 2.0))
        rects.append((lo, 0.0, wu, ln, wu + wl, "drawing"))
        labels.append((lo, "text", "bot", ln / 2.0, wu + wl / 2.0))
    elif kind == "wire_r":
        ln, w, lay, pin = struct["length_um"], w_min, struct["layer"], struct["pin_um"]
        rects.append((lay, 0.0, 0.0, ln, w, "drawing"))
        rects.append((lay, 0.0, 0.0, pin, w, "pin"))
        rects.append((lay, ln - pin, 0.0, ln, w, "pin"))
        labels.append((lay, "pin", "a", pin / 2.0, w / 2.0))
        labels.append((lay, "pin", "b", ln - pin / 2.0, w / 2.0))
    elif kind == "wire_c":
        ln, w, lay = struct["length_um"], w_min, struct["layer"]
        rects.append((lay, 0.0, 0.0, ln, w, "drawing"))
        labels.append((lay, "text", "w", ln / 2.0, w / 2.0))
    elif kind == "pair":
        ln, w, s, lay = struct["length_um"], w_min, s_min, struct["layer"]
        rects.append((lay, 0.0, 0.0, ln, w, "drawing"))
        labels.append((lay, "text", "p", ln / 2.0, w / 2.0))
        rects.append((lay, 0.0, w + s, ln, 2 * w + s, "drawing"))
        labels.append((lay, "text", "n", ln / 2.0, w + s + w / 2.0))
    else:
        raise ValueError("no structure kind '%s'" % kind)
    return rects, labels


def write_gds(kit_auth, path):
    """One GDS file holding every structure of one kit as its own top cell. Returns the cell names."""
    import gdstk
    layers = kit_auth["layers"]
    lib = gdstk.Library(name="gateX", unit=1e-6, precision=1e-9)
    names = []
    for name, struct in sorted(kit_auth["structures"].items()):
        lay = struct.get("layer") or struct.get("lower")
        w_min = kit_auth["rules"][lay]["min_width_um"]
        s_min = kit_auth["rules"][lay]["min_space_um"]
        rects, labels = rects_of(struct, w_min, s_min)
        cell = lib.new_cell(name)
        for (lay, x0, y0, x1, y1, purpose) in rects:
            ln, dt = layers[lay][purpose]
            cell.add(gdstk.rectangle((x0, y0), (x1, y1), layer=ln, datatype=dt))
        for (lay, purpose, text, x, y) in labels:
            ln, dt = layers[lay][purpose]
            cell.add(gdstk.Label(text, (x, y), layer=ln, texttype=dt))
        names.append(name)
    lib.write_gds(path)
    return names
