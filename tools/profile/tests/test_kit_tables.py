"""liberty.py against the second reader on the kits' own files: every delay and slew table of the reference inverter
and of both arcs of the two-input NAND, in each kit's slow, typical and fast file (9 files, 108 tables), at the points
listed in points_for(); and the input pins' capacitances of both cells in the same files.

Runs in the image only (PDK_ROOT). Prints PA-REPORT lines with its counts and its worst difference.
"""
import math
import random
import time
import unittest

import pa_common as C

TOL = 1e-12          # of the largest magnitude in the table: the two readers differ by rounding only


def points_for(variables, axes, rng):
    """[(slew_ps, load_ff, kind)]: every grid point; the centre of every grid cell; every point halfway between two
    entries of one axis and on an entry of the other; each end of each axis exactly (the grid's corners and edges are
    among the grid points); one step of a float inside each end; 30 points at random inside; and outside: one step of
    a float beyond each end, 1 percent beyond, far beyond (twice the last entry, half the first), each with the other
    coordinate inside, and two points beyond both axes."""
    two = C.second()
    s_ax = [float(x) for x in axes[variables.index(two.SLEW)]]
    l_ax = [float(x) for x in axes[variables.index(two.LOAD)]]
    s_mid = [(a + b) / 2 for a, b in zip(s_ax, s_ax[1:])]
    l_mid = [(a + b) / 2 for a, b in zip(l_ax, l_ax[1:])]
    pts = [(s, l, "grid") for s in s_ax for l in l_ax]
    pts += [(s, l, "centre") for s in s_mid for l in l_mid]
    pts += [(s, l, "half-on-slew") for s in s_mid for l in l_ax]
    pts += [(s, l, "half-on-load") for s in s_ax for l in l_mid]
    sm, lm = s_mid[len(s_mid) // 2], l_mid[len(l_mid) // 2]
    pts += [(math.nextafter(s_ax[0], math.inf), lm, "just-inside"), (math.nextafter(s_ax[-1], -math.inf), lm, "just-inside"),
            (sm, math.nextafter(l_ax[0], math.inf), "just-inside"), (sm, math.nextafter(l_ax[-1], -math.inf), "just-inside")]
    pts += [(s_ax[0], lm, "end"), (s_ax[-1], lm, "end"), (sm, l_ax[0], "end"), (sm, l_ax[-1], "end")]
    for _ in range(30):
        pts.append((rng.uniform(s_ax[0], s_ax[-1]), rng.uniform(l_ax[0], l_ax[-1]), "random"))

    def below(x):
        return [math.nextafter(x, -math.inf), x - 0.01 * abs(x) if x else -1e-3, x * 0.5 if x > 0 else x - 1.0]

    def above(x):
        return [math.nextafter(x, math.inf), x + 0.01 * abs(x) if x else 1e-3, x * 2.0 if x > 0 else x + 1.0]

    for s in below(s_ax[0]) + above(s_ax[-1]):
        pts.append((s, lm, "outside"))
    for l in below(l_ax[0]) + above(l_ax[-1]):
        pts.append((sm, l, "outside"))
    pts.append((s_ax[-1] * 2.0, l_ax[-1] * 2.0, "outside-both"))
    pts.append((below(s_ax[0])[2], above(l_ax[-1])[2], "outside-both"))
    return pts


class KitTables(unittest.TestCase):

    def test_every_table_at_every_kind_of_point(self):
        C.need_pdk(self)
        lib = C.tool("liberty")
        two = C.second()
        t0 = time.time()
        n_tables = n_inside = n_outside = n_public = 0
        worst = (0.0, None)
        kinds = {}
        failures = []
        for kit, k in sorted(C.KITS.items()):
            for corner in C.CORNERS:
                path = C.timing_path(kit, corner)
                L = C.must(self, "%s %s: Library()" % (kit, corner), lib.Library, path)
                S = two.SecondLibrary(path)
                for cell in (k["inv"], k["nand"]):
                    pins = S.pins(cell)
                    inputs = sorted(n for n, (d, _) in pins.items() if d == "input")
                    outputs = sorted(n for n, (d, _) in pins.items() if d == "output")
                    self.assertEqual(len(outputs), 1, "%s %s: outputs %r" % (kit, cell, outputs))
                    self.assertEqual(len(inputs), 1 if cell == k["inv"] else 2, "%s %s: inputs %r" % (kit, cell, inputs))
                    out = outputs[0]
                    for inp in inputs:
                        public_done = False
                        for table in C.TABLES:
                            variables, axes, values = S.table(cell, out, inp, table)
                            self.assertEqual(sorted(variables), sorted([two.SLEW, two.LOAD]), "%s %s %s" % (kit, cell, table))
                            n_tables += 1
                            scale = float(max(abs(v) for row in values for v in row))
                            rng = random.Random("%s|%s|%s|%s|%s" % (kit, corner, cell, inp, table))
                            for s, l, kind in points_for(variables, axes, rng):
                                kinds[kind] = kinds.get(kind, 0) + 1
                                want = two.interpolate(variables, axes, values, s, l)
                                where = "%s %s %s %s->%s %s at (%r ps, %r fF, %s)" % (kit, corner, cell, inp, out, table, s, l, kind)
                                try:
                                    got, err = L.lookup(cell, out, inp, table, s, l), None
                                except lib.OutsideTableError as exc:
                                    got, err = None, exc
                                except Exception as exc:
                                    # any other error is a failure of this test, judged by its assertion below
                                    failures.append("%s: raised %s: %s" % (where, type(exc).__name__, exc))
                                    continue
                                if isinstance(want, list):
                                    n_outside += 1
                                    if err is None:
                                        failures.append("%s: answered %r; the second reader finds it beyond %r" % (where, got, want))
                                        continue
                                    f = C.message_faults(str(err), cell, table, want)
                                    if f:
                                        failures.append("%s: message %r: %s" % (where, str(err), "; ".join(f)))
                                else:
                                    n_inside += 1
                                    if err is not None:
                                        failures.append("%s: refused (%s); the second reader answers %r" % (where, err, float(want)))
                                        continue
                                    d = abs(got - float(want))
                                    if d / scale > worst[0]:
                                        worst = (d / scale, "%s: %r against %r" % (where, got, float(want)))
                                    if d > TOL * scale:
                                        failures.append("%s: %r against the second reader's %r" % (where, got, float(want)))
                                    if not public_done:
                                        pub = C.must(self, where + ": lookup()", lib.lookup, path, cell, out, inp, table, s, l)
                                        n_public += 1
                                        public_done = True
                                        if pub != got:
                                            failures.append("%s: lookup() gives %r, Library.lookup %r" % (where, pub, got))
        C.report("kit tables: %d tables, %d points inside, %d outside, %d through lookup(); kinds %s; worst |difference| / "
                 "largest |value| of its table %.3g (%s); %.1f s"
                 % (n_tables, n_inside, n_outside, n_public, sorted(kinds.items()), worst[0], worst[1], time.time() - t0))
        self.assertEqual(n_tables, 108)
        self.assertEqual(failures, [], "\n".join(failures[:40]) + ("\n... %d in all" % len(failures) if len(failures) > 40 else ""))

    def test_input_capacitances(self):
        C.need_pdk(self)
        lib = C.tool("liberty")
        two = C.second()
        failures, n = [], 0
        for kit, k in sorted(C.KITS.items()):
            for corner in C.CORNERS:
                path = C.timing_path(kit, corner)
                L = C.must(self, "%s %s: Library()" % (kit, corner), lib.Library, path)
                S = two.SecondLibrary(path)
                for cell in (k["inv"], k["nand"]):
                    pins = S.pins(cell)
                    inputs = sorted(p for p, (d, _) in pins.items() if d == "input")
                    got = {}
                    for p in inputs:
                        want = float(S.pin_capacitance_ff(cell, p))
                        where = "%s %s %s pin %s" % (kit, corner, cell, p)
                        a = C.must(self, where + ": Library", L.pin_capacitance_ff, cell, p)
                        b = C.must(self, where + ": pin_capacitance_ff()", lib.pin_capacitance_ff, path, cell, p)
                        n += 1
                        got[p] = a
                        if a != want or b != want:
                            failures.append("%s %s %s pin %s: %r and %r against the second reader's %r" % (kit, corner, cell, p, a, b, want))
                    if cell == k["nand"] and len(set(got.values())) != 2:
                        failures.append("%s %s %s: the two inputs give %r; the file's differ" % (kit, corner, cell, got))
        C.report("input capacitances: %d pins (inverter's input and the NAND's two, 9 files), each by Library and by "
                 "pin_capacitance_ff(), exactly the second reader's" % n)
        self.assertEqual(n, 27)
        self.assertEqual(failures, [], "\n".join(failures))


if __name__ == "__main__":
    unittest.main()
