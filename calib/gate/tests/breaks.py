"""Break gate X on purpose, one way at a time, run its tests, keep what they print, and put the file back."""
import io
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "calib", "gate", "controls", "breaks")
BREAKS = [
    ("one_sided", "calib/gate/check.py",
     "    return abs(got / want - 1.0) <= pct / 100.0",
     "    return got / want - 1.0 <= pct / 100.0"),
    ("say_unescaped", "calib/gate/check.py",
     '    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))',
     '    return str(text)'),
    ("widened_plate_line", "calib/gate/check.py",
     '    pl = lines("plate_within_percent")',
     '    pl = 2 * lines("plate_within_percent")'),
    ("widened_coupling_line", "calib/gate/check.py",
     "        return self.t[key]\n",
     '        return 2 * self.t[key] if key == "coupling_within_percent" else self.t[key]\n'),
    ("main_unwrapped", "calib/gate/check.py",
     "    try:\n        return run(argv)\n    except SystemExit:\n        raise\n    except BaseException as exc:",
     "    try:\n        return run(argv)\n    except SystemExit:\n        raise\n    except ArithmeticError as exc:"),
    ("skipped_resistance", "calib/gate/check.py",
     "    good = within(rr, hr, rl)",
     "    good = True"),
    ("skipped_doubled_control", "calib/gate/check.py",
     "        good = moved and fails",
     "        good = True"),
    ("reader_takes_dot_cards", "calib/gate/strict.py",
     '            if screen(path, n, raw) != "card":\n                continue',
     '            if screen(path, n, raw) != "card" or (raw.startswith(".") and not raw.lower().startswith((".subckt", ".ends"))):\n'
     '                continue          # the break: unknown dot-cards passed over as if they were comments'),
    ("passed_file_not_held", "calib/gate/check.py",
     "        if k not in found:\n            bad += 1",
     "        if False:\n            bad += 1"),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, rel, old, new in BREAKS:
        path = os.path.join(ROOT, rel)
        keep = path + ".keep"
        shutil.copyfile(path, keep)
        try:
            with io.open(path, encoding="utf-8") as f:
                text = f.read()
            if text.count(old) != 1:
                raise SystemExit("%s: the text to break is in %s %d times" % (name, rel, text.count(old)))
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text.replace(old, new))
            p = subprocess.run([sys.executable, "-I", "-m", "unittest", "discover", "-s", "calib/gate/tests", "-t", ".", "-q"],
                               cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            out = p.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
            # a break can let unprintable text through (say_unescaped does): keep it escaped, the file LF only
            out = "\n".join("".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in l)
                            for l in out.split("\n"))
            failed = [l for l in out.split("\n") if l.startswith("FAIL:") or l.startswith("ERROR:")]
            head = "break: %s\nfile: %s\nreplaced: %r\nwith:     %r\ntests exit %d; caught by: %s\n\n" % (
                name, rel, old, new, p.returncode, "; ".join(failed) or "NOTHING")
            with io.open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write(head + out)
            print("%-26s exit %d  %s" % (name, p.returncode, "; ".join(x.split(" (")[0] for x in failed) or "NOT CAUGHT"))
        finally:
            shutil.move(keep, path)


if __name__ == "__main__":
    main()
