"""Must-fail stub: an extractor ('stub-gap') that reads SG13G2's Metal1-to-Metal2 gap as 0.96 um.

It is Magic on SG13G2, run by the passing stub, on the kit's own extraction file (ihp-sg13g2-extract.tech, which
it names as its extraction file), with one thing wrong: before Magic reads the file, every line that gives
Metal2's capacitance over Metal1 per area ('defaultoverlap allm2 metal2 allm1 metal1 <C>', 67.225 in the nominal
style) has its figure multiplied by 0.540 / 0.960, the right gap over the misread one, which gives 37.81
aF/um^2. Everything else is Magic's own, and it reads whichever file the gate hands it (the kit's, or the gate's
changed copy through replace.json), so the plate is the only thing wrong with it. Magic on SG13G2 and sky130A is
offered too, through the passing stub, because the gate requires Magic on SG13G2. Its passed.json claims
'stub-gap' passed. The gate must fail it for the plate, and for nothing else.
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)          # python -I does not put the script's directory on the path
import pass_flow                  # noqa: E402

KIT = "ihp-sg13g2"
MISREAD = 0.540 / 0.960
OVERLAP = re.compile(r"^(\s*defaultoverlap\s+allm2\s+metal2\s+allm1\s+metal1\s+)([0-9.]+)(.*)$")


def misread(src, dst):
    """Copy src to dst with the Metal2-over-Metal1 area figure read for a 0.96 um gap. Returns how many lines."""
    out, n = [], 0
    with io.open(src, encoding="utf-8", errors="surrogateescape") as f:
        for line in f.read().split("\n"):
            m = OVERLAP.match(line)
            if m:
                line = "%s%r%s" % (m.group(1), float(m.group(2)) * MISREAD, m.group(3))
                n += 1
            out.append(line)
    with io.open(dst, "w", encoding="utf-8", errors="surrogateescape", newline="\n") as f:
        f.write("\n".join(out))
    return n


def main(argv):
    cmd = argv[0]
    if cmd == "offers":
        data = {"offers": [{"extractor": "stub-gap", "kit": KIT, "version": "stub-gap 2 (Magic %s, gap read as 0.96 um)" % pass_flow.magic_version()}] +
                          [{"extractor": e, "kit": k, "version": "magic " + pass_flow.magic_version()} for e, k in pass_flow.OFFERS],
                "not_offered": [{"extractor": e, "kit": k, "reason": r} for e, k, r in pass_flow.NOT_OFFERED]}
        with io.open(argv[1], "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=1)
    elif cmd == "files" and argv[1] == "stub-gap":
        with io.open(argv[3], "w", encoding="utf-8", newline="\n") as f:
            json.dump({"extraction_files": pass_flow.extraction_files(KIT)}, f)
    elif cmd == "extract" and argv[1] == "stub-gap":
        kit, gds, cell, out = argv[2:6]
        if kit != KIT:
            raise SystemExit("stub-gap is offered on %s only" % KIT)
        orig = pass_flow.extraction_files(KIT)[0]
        src = orig
        if len(argv) > 6:
            with io.open(argv[6], encoding="utf-8") as f:
                src = json.load(f)["replace"].get(orig, orig)
        os.makedirs("misread", exist_ok=True)
        dst = os.path.abspath(os.path.join("misread", os.path.basename(orig)))
        if not misread(src, dst):
            raise SystemExit("no Metal2-over-Metal1 overlap line in %s" % src)
        pass_flow.extract(KIT, gds, cell, out, {orig: dst})
    else:
        pass_flow.main(argv)


if __name__ == "__main__":
    main(sys.argv[1:])
