#!/usr/bin/env python3
"""Writes the ten rate test vectors of parcel D's gate, rtl/gate/vectors/<rate id>.json, from the published table.

    python -I rtl/gate/make_vectors.py            write the files
    python -I rtl/gate/make_vectors.py --check    say whether the files on disk are what this would write

The gate (check R1) regenerates every vector in memory and compares it with the file, so a hand-edited vector fails.
The parcel does not write or read these files except through the gate.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def own_module(name):
    """brief-GD10 G: the gate's own module, loaded from its file by path (compiled from source, no cached bytecode) and
    put in sys.modules; nothing is added to sys.path, as check.own_module does."""
    import types
    path = os.path.join(HERE, name + ".py")
    mod = types.ModuleType(name)
    mod.__file__ = path
    with io.open(path, "rb") as f:
        code = compile(f.read(), path, "exec")
    sys.modules[name] = mod
    exec(code, mod.__dict__)
    return mod


T = own_module("table8b10b")
G = own_module("gatelib")


def read_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv):
    auth = read_json(os.path.join(HERE, "authority.json"))
    targets = read_json(os.path.join(ROOT, "spec", "targets.json"))
    rates = read_json(os.path.join(ROOT, "spec", "rates.json"))["rates"]
    widths = read_json(os.path.join(ROOT, "spec", "interface.json"))["word_widths_bits"]
    word_ui = targets["pass_lines"]["M"]["control_step_per_word"]["word_ui"]
    _, rows, problems = T.load(os.path.join(ROOT, "third_party", "8b10b", "8b10b_a.mem"))
    if problems:
        raise SystemExit("the table is damaged: " + "; ".join(problems[:3]))
    table = T.Table(rows)
    differ = 0
    for i, r in enumerate(rates):
        vec = G.build_vector(table, rates, i, widths, word_ui, auth)
        path = G.vector_path(ROOT, r["id"])
        text = "{\n" + ",\n".join(" %s: %s" % (json.dumps(k), json.dumps(v)) for k, v in vec.items()) + "\n}\n"
        if "--check" in argv:
            have = read_json(path) if os.path.isfile(path) else None
            if have != vec:
                differ += 1
                print("differs: %s" % r["id"])
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with io.open(path, "w", newline="\n", encoding="utf-8") as f:
                f.write(text)
            print("wrote %s  (%d-bit words, %d words)" % (os.path.relpath(path, ROOT).replace(os.sep, "/"), vec["word_bits"], len(vec["line_words_hex"])))
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
