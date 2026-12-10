"""python -I env/run -- python3 -I rtl/gate/tests/fuzz_strip.py 3000 SEED     (about three minutes in the image)
Differential test of the scan's comment stripper against the compiler (Icarus, -g2001).
A random file is made from comment-like tokens and one sentinel statement, `assign y = undefined_sentinel_name;`.
The compiler sees the sentinel as code exactly when it reports that name as unbound (or reports nothing else wrong and
the name is there); inside a comment it reports nothing. The stripper sees it as code when the name is in its output.
A file the compiler accepts apart from the sentinel, where the stripper hid the sentinel, is a hole."""
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import gatelib as G  # noqa: E402

N = int(sys.argv[1])
seed = int(sys.argv[2])
rng = random.Random(seed)
TOK = ["/*", "*/", "//", "\n", " ", "(*", "*)", "(*/", "/*/", "*)/", "wire w;", "(* a = 1 *)", "(* a", "(* a = 1 //", "(* a = 1 /*",
       "(* a = 1 *) /* c */", "*", "/", "(", ")", "@(*)", "'b1", "1'b/*c*/1"]
SENT = " assign y = undefined_sentinel_name; "
os.chdir(tempfile.mkdtemp())
stats = {"clean": 0, "sentinel_code": 0, "syntax": 0}
holes = []
over = 0
for n in range(N):
    k = rng.randint(2, 12)
    toks = [rng.choice(TOK) for _ in range(k)]
    toks.insert(rng.randint(0, k), SENT)
    src = "module hidden(input a, output y);\n" + "".join(toks) + "\nendmodule\n"
    with open("fz.v", "w", newline="\n") as f:
        f.write(src)
    r = subprocess.run(["iverilog", "-g2001", "-o", "fz.vvp", "-s", "hidden", "fz.v"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = r.stdout.decode("utf-8", "replace")
    code = G.strip_comments(src)
    stripper_sees = "undefined_sentinel_name" in code
    if r.returncode == 0:
        cls = "clean"       # the compiler took the sentinel for comment (or a harmless text): nothing unbound
    else:
        lines = [l for l in out.splitlines() if l.strip()]
        only_bind = lines and all("undefined_sentinel_name" in l or "error(s) during elaboration" in l for l in lines)
        cls = "sentinel_code" if only_bind else "syntax"
    stats[cls] += 1
    if cls == "clean" and stripper_sees:
        over += 1       # the stripper keeps text the compiler ignores: harmless (the scan is stricter)
    if cls == "sentinel_code" and not stripper_sees:
        holes.append(src)
print("files", N, "seed", seed, stats, "stripper stricter (harmless):", over, "HOLES:", len(holes))
for h in holes[:5]:
    print("--- hole")
    print(h)
