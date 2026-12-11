"""Every comparison of a figure in check.py written with within() or apart() (round 8's form), and the breaks whose text
takes in that comparison, with their scenario.  python3 -I -B comparisons.py

The calls are read from check.py's syntax tree (GA10, WA9's finding 11: a text search counted a docstring's within(...) as
a comparison), so a docstring, a comment or a string that names within() is not a call. A comparison with no break is
printed "NO BREAK". A break is counted for a comparison when its old text contains the comparison's own call, as written
in the file, and its new text does not. Test: test_gate.TestGate.test_comparisons_read_the_syntax_tree."""
import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

NAMES = ("within", "apart")


def calls_in(src):
    """[(line, the call's text as written)] for every call of within() or apart() by name in the source, in file order."""
    out = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in NAMES:
            out.append((node.lineno, node.col_offset, ast.get_source_segment(src, node)))
    return [(n, text) for n, _c, text in sorted(out)]


def main():
    import test_gate as h
    with open(os.path.join(h.GATE, "check.py"), encoding="utf-8") as f:
        src = f.read()
    calls = calls_in(src)
    bare = 0
    for n, call in calls:
        hits = [(e[0], e[1]) for e in h.BREAKS if (e[3] if len(e) > 3 else "check.py") == "check.py"
                and call in e[2][0] and call not in e[2][1]]
        if not hits:
            bare += 1
        print("check.py:%d  %s  %s" % (n, call, "; ".join("'%s' (%s)" % hb for hb in hits) if hits else "NO BREAK"))
    print("comparisons: %d calls of within/apart in check.py; %d with no break that takes the call out" % (len(calls), bare))


if __name__ == "__main__":
    main()
