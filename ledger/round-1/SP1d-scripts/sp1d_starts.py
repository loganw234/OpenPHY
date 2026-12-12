"""SP1d B.7: every place in the tree's Python code (and env/run, gates/run, which have no .py ending) that starts a
program or looks one up by name, with its first word as written and how that word is found.

    python -I sp1probe/sp1d_starts.py ROOT OUT

A start is a call of subprocess.run/Popen/call/check_call/check_output, os.system, os.exec*, os.spawn*, os.popen,
asyncio create_subprocess_*, or shutil.which. The first word is the first element of the argument list as written
(a literal, a name, an expression). Kind: "absolute" (a literal starting with /, or sys.executable), "by name" (a
literal without /), "which" (shutil.which: by name, on the PATH of that moment), "shell" (a string run by a shell:
its first word by name), or "expression" (worked out at run time: the line says from what).
"""
import ast
import os
import sys

ROOT, OUT = sys.argv[1], sys.argv[2]
SKIP = {".git", "sp1probe", "research", "third_party", "build", "__pycache__", ".ledger"}
STARTS = {"run", "Popen", "call", "check_call", "check_output", "system", "popen", "create_subprocess_exec",
          "create_subprocess_shell", "which", "getoutput", "getstatusoutput"}
STARTS |= {"exec" + s for s in ("l", "le", "lp", "lpe", "v", "ve", "vp", "vpe")}
STARTS |= {"spawn" + s for s in ("l", "le", "lp", "lpe", "v", "ve", "vp", "vpe")}
MODULES = {"subprocess", "os", "shutil", "asyncio", "sp", "subprocess_"}


def files():
    for base, dirs, names in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for n in sorted(names):
            p = os.path.join(base, n)
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            if n.endswith(".py") or rel in ("env/run", "gates/run"):
                yield p, rel


def src(node, text):
    s = ast.get_source_segment(text, node) or ast.dump(node)
    return " ".join(s.split())[:90]


def kind_of(func, args, keywords, text):
    if func == "which":
        return "which", src(args[0], text) if args else "?"
    if not args:
        return "expression", "(no positional argument)"
    a = args[0]
    shell = func in ("system", "popen", "create_subprocess_shell", "getoutput", "getstatusoutput") or any(
        k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value is True for k in keywords)
    first = a
    if isinstance(a, (ast.List, ast.Tuple)) and a.elts:
        first = a.elts[0]
    elif isinstance(a, ast.BinOp) and isinstance(a.left, (ast.List, ast.Tuple)) and a.left.elts:
        first = a.left.elts[0]
    word = src(first, text)
    if shell:
        return "shell", word
    if isinstance(first, ast.Constant) and isinstance(first.value, str):
        return ("absolute" if first.value.startswith("/") else "by name"), word
    if word in ("sys.executable",):
        return "absolute", word
    return "expression", word


rows = []
for path, rel in files():
    try:
        text = open(path, encoding="utf-8").read()
        tree = ast.parse(text)
    except (SyntaxError, UnicodeDecodeError, ValueError):
        rows.append((rel, 0, "?", "unparsed", ""))
        continue
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if isinstance(f, ast.Attribute) and f.attr in STARTS and isinstance(f.value, ast.Name) and f.value.id in MODULES:
            name = f.attr
        elif isinstance(f, ast.Name) and f.id in ("Popen", "check_output", "check_call", "which"):
            name = f.id
        else:
            continue
        if name == "run" and not (isinstance(f.value, ast.Name) and f.value.id in ("subprocess", "sp", "subprocess_")):
            continue
        kind, word = kind_of(name, node.args, node.keywords, text)
        rows.append((rel, node.lineno, name, kind, word))

with open(OUT, "w", encoding="utf-8") as out:
    out.write("| file | line | call | kind | first word as written |\n|---|---|---|---|---|\n")
    for r in rows:
        out.write("| %s | %d | %s | %s | `%s` |\n" % (r[0], r[1], r[2], r[3], r[4].replace("|", "\\|")))
    counts = {}
    for r in rows:
        counts[r[3]] = counts.get(r[3], 0) + 1
    out.write("\n%d starts and look-ups: %s\n" % (len(rows), ", ".join("%s %d" % kv for kv in sorted(counts.items()))))
print(len(rows))
