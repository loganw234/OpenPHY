"""Tests of the gate of parcel D: they feed the gate's judging functions results that are right and results that are
wrong in one way each, and the table checks a damaged table. Quick (seconds). A few tests ask Icarus Verilog how it reads
a construct the scan reads; they run where iverilog is (the tool image) and are skipped elsewhere.

    python -I -B -m unittest discover -s rtl/gate/tests -t . -q

The directory under test is the one these tests are in (rtl/gate/tests/..), in the tree it is in: rtl/gate/tests/mutate.py
copies the gate and what the tests read into a tree of its own, breaks the copy, and runs the copy's tests. Each line of the
gate fails by its own name: a test that holds several lines holds each in a subTest. The runs that need the image are the
gate's own controls (rtl/gate/controls/).
"""
import contextlib
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(GATE))
sys.path.insert(0, GATE)

import gatelib as G  # noqa: E402
import table8b10b as T  # noqa: E402
import check as C  # noqa: E402

# the gate reads its limits in main (brief-GD9 B.1); the tests that call its parts read them as main would
try:
    C.LIMITS.update(C.load_limits())
except C.BadChoice as _e:
    # a setting the gate refuses (a break of authority.json): the tests still run, on the three limits as written, and
    # the tests that hold the settings fail by their own assertions (brief-GD10 E.2: not an import error that hides them)
    with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as _f:
        _held = json.load(_f)["gate_choices"]["time_limits_s"]
    C.LIMITS.update({k: _held[k] for k in ("simulation_s", "compile_s", "yosys_s")})


# brief-GD8 H11: every temporary directory the tests make is under this one, which tearDownModule removes, so a run of the
# tests leaves nothing in the temporary folder (Hygiene.test_the_tests_leave_nothing_behind)
_TMP = tempfile.mkdtemp(prefix="gateD_tests_")


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)


def jload(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


AUTH = jload(os.path.join(GATE, "authority.json"))
TABLE_PATH = os.path.join(ROOT, "third_party", "8b10b", "8b10b_a.mem")
RAW, ROWS, PROBLEMS = T.load(TABLE_PATH)
TABLE = T.Table(ROWS)
TARGETS = jload(os.path.join(ROOT, "spec", "targets.json"))
NAMES = lambda k, b: T.sym_name(k, b)
IVERILOG, VVP = shutil.which("iverilog"), shutil.which("vvp")
_BOUNDS = []
_TABLE_BOUNDS = T.table_bounds          # the function itself: tests put a stand-in for it in its place


def bounds():
    """T.table_bounds on the pinned table, worked once (it walks every pair of code words)."""
    if not _BOUNDS:
        _BOUNDS.append(_TABLE_BOUNDS(TABLE))
    return _BOUNDS[0]


def table_text(rows_text):
    return "\n".join(rows_text).encode("ascii")


def lines_of_raw():
    return RAW.decode("ascii").split("\n")


def capture(fn):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        fn()
    return out.getvalue()


def write_files(files):
    d = tempfile.mkdtemp(dir=_TMP)
    paths = {}
    for name, text in files.items():
        p = os.path.join(d, name)
        with io.open(p, "w", newline="\n") as f:
            f.write(text)
        paths[name] = p
    return d, paths


def good_e_rows():
    out = []
    for i in range(1024):
        rd, k, b = i >> 9 & 1, i >> 8 & 1, i & 255
        if (k, b) in TABLE.by_sym:
            code, rdn = TABLE.encode(k, b, rd)
            out.append(["E", str(rd), str(k), str(b), str(code), str(rdn), "0"])
        else:
            out.append(["E", str(rd), str(k), str(b), "0", "0", "1"])
    return out


def good_d_rows():
    out = []
    for i in range(2048):
        rd, w = i >> 10 & 1, i & 1023
        kind, k, b, rdn = TABLE.decode(w, rd)
        if kind == "ok":
            out.append(["D", str(rd), str(w), str(b), str(k), "0", "0", str(rdn)])
        elif kind == "disp":
            out.append(["D", str(rd), str(w), str(b), str(k), "0", "1", "0"])
        else:
            out.append(["D", str(rd), str(w), "0", "0", "1", "0", "0"])
    return out


class TableChecks(unittest.TestCase):
    def test_pinned_table_is_clean(self):
        with self.subTest(line="T2"):
            self.assertEqual(PROBLEMS, [])
            self.assertEqual(len(ROWS), 268)
        for name, ok, detail in T.check_rows(ROWS, AUTH["table"]["control_bytes"]):
            with self.subTest(line=name):
                self.assertTrue(ok, (name, detail))
        with self.subTest(line="T7"):
            self.assertEqual(T.construction_differences(ROWS, AUTH["sub_blocks"]), [])
        with self.subTest(line="T6"):
            self.assertEqual(T.flag_report(ROWS), [])

    def reparse(self, lines):
        rows, problems = T.parse(table_text(lines))
        return rows, problems

    def test_a_row_too_short_is_named(self):
        ln = lines_of_raw()
        ln[5] = ln[5][:-1]
        rows, problems = self.reparse(ln)
        self.assertTrue(any("row 5" in p for p in problems))

    def test_a_missing_row_is_named(self):
        ln = lines_of_raw()[:-1]
        rows, problems = self.reparse(ln)
        self.assertTrue(any("267 rows" in p for p in problems))

    def test_carriage_return_is_named(self):
        rows, problems = T.parse(RAW.replace(b"\n", b"\r\n"))
        self.assertTrue(any("carriage return" in p for p in problems))

    def test_a_wrong_weight_is_named(self):
        i = next(r["n"] for r in ROWS if T.ones(r["w"][0]) == 5 and T.ones(r["w"][1]) == 5 and r["k"] == 0)
        ln = lines_of_raw()
        r = ln[i]
        ln[i] = r[:9] + "1111111000" + r[19:]  # seven ones in the RD- word of a neutral symbol
        rows, _ = self.reparse(ln)
        res = {n: (ok, d) for n, ok, d in T.check_rows(rows, AUTH["table"]["control_bytes"])}
        self.assertFalse(res["weights"][0])

    def test_a_word_used_twice_is_named(self):
        ln = lines_of_raw()
        ln[20] = ln[20][:9] + ln[21][9:19] + ln[20][19:]
        rows, _ = self.reparse(ln)
        res = {n: (ok, d) for n, ok, d in T.check_rows(rows, AUTH["table"]["control_bytes"])}
        self.assertFalse(res["unique"][0])

    def test_a_word_used_twice_in_the_second_column_is_named(self):
        ln = lines_of_raw()
        ln[20] = ln[20][:19] + ln[21][19:29] + ln[20][29:]
        rows, _ = self.reparse(ln)
        res = {n: (ok, d) for n, ok, d in T.check_rows(rows, AUTH["table"]["control_bytes"])}
        self.assertFalse(res["unique"][0])

    def test_rows_out_of_order_are_named(self):
        ln = lines_of_raw()
        ln[3], ln[4] = ln[4], ln[3]
        rows, _ = self.reparse(ln)
        res = {n: (ok, d) for n, ok, d in T.check_rows(rows, AUTH["table"]["control_bytes"])}
        self.assertFalse(res["rows"][0])

    def test_a_valid_looking_wrong_word_is_caught_by_the_construction(self):
        # give D7.0 a RD- word whose last four bits are another symbol's: the construction differs
        ln = lines_of_raw()
        i = 7
        r = ln[i]
        ln[i] = r[:9] + r[9:15] + "1101" + r[19:]
        rows, _ = self.reparse(ln)
        self.assertTrue(T.construction_differences(rows, AUTH["sub_blocks"]))

    def test_a_wrong_word_in_the_rd_plus_column_is_caught_by_the_construction(self):
        rows = [dict(r) for r in ROWS]
        rows[7] = dict(rows[7], s=(rows[7]["s"][0], "0000011111"))
        diff = T.construction_differences(rows, AUTH["sub_blocks"])
        self.assertEqual(len(diff), 1, diff)
        self.assertIn("D7.0 at RD+", diff[0])

    def test_flag_differences_are_reported(self):
        ln = lines_of_raw()
        r = ln[216]
        ln[216] = r[:29] + ("0" if r[29] == "1" else "1")
        rows, _ = self.reparse(ln)
        self.assertEqual(T.flag_report(rows), ["D24.6"])

    def test_bounds_from_the_table(self):
        run, peak, false = bounds()
        with self.subTest(what="run and sum"):
            self.assertEqual((run, peak), (5, 3))
        with self.subTest(what="false commas"):
            self.assertTrue(false and all(a == "K28.7" for a, _ in false))


class TableLines(unittest.TestCase):
    """T8 and T9: the table against spec/targets.json's lines, through pass_line."""

    def t_line(self, targets, cid):
        before = len(C.LINES)
        with mock.patch.object(C.T, "table_bounds", lambda table: bounds()):
            capture(lambda: C.table_bounds_lines(TABLE, AUTH, targets))
        return [m for m, c in C.LINES[before:] if c == cid]

    def targets_with(self, **lines):
        t = json.loads(json.dumps(TARGETS))
        t["pass_lines"]["D"].update(lines)
        return t

    def test_t9_passes_on_the_real_lines(self):
        self.assertEqual(self.t_line(TARGETS, "T9"), ["PASS"])

    def test_t9_fails_a_run_line_above_the_table(self):
        self.assertEqual(self.t_line(self.targets_with(max_run_length=6), "T9"), ["FAIL"])

    def test_t9_fails_a_run_line_below_the_table(self):
        self.assertEqual(self.t_line(self.targets_with(max_run_length=4), "T9"), ["FAIL"])

    def test_t9_fails_a_sum_line_above_the_table(self):
        self.assertEqual(self.t_line(self.targets_with(max_running_sum=4), "T9"), ["FAIL"])

    def test_t9_fails_a_sum_line_below_the_table(self):
        self.assertEqual(self.t_line(self.targets_with(max_running_sum=2), "T9"), ["FAIL"])

    def t8(self, targets):
        before = len(C.LINES)
        capture(lambda: C.table_checks(AUTH, targets, TABLE_PATH, "third_party/8b10b/8b10b_a.mem"))
        return [m for m, c in C.LINES[before:] if c == "T8"]

    def test_t8_passes_on_the_real_lines(self):
        self.assertEqual(self.t8(TARGETS), ["PASS"])

    def test_t8_fails_another_count_of_codes(self):
        self.assertEqual(self.t8(self.targets_with(codes=267)), ["FAIL"])

    def test_t8_fails_another_count_of_disparities(self):
        self.assertEqual(self.t8(self.targets_with(disparities=3)), ["FAIL"])


class Bounds(unittest.TestCase):
    """The figures the gate derives from the table, worked a second way with none of table8b10b.py's code."""

    def test_run_and_sum_by_regex_and_accumulate(self):
        import itertools
        text = RAW.decode("ascii").split("\n")
        words = []  # (rd before, string of 10 characters) for every symbol at both disparities
        for ln in text:
            words.append((0, ln[9:19]))
            words.append((1, ln[19:29]))
        by_start = {0: [w for rd, w in words if rd == 0], 1: [w for rd, w in words if rd == 1]}
        best_run = 0
        best_sum = 0
        for rd, w in words:
            nxt = rd if w.count("1") == 5 else 1 - rd
            for w2 in by_start[nxt]:
                s = w + w2
                best_run = max(best_run, max(len(m.group()) for m in re.finditer(r"0+|1+", s)))
            steps = [1 if ch == "1" else -1 for ch in w]
            best_sum = max(best_sum, max(abs(v) for v in itertools.accumulate(steps, initial=(1 if rd else -1))))
        with self.subTest(what="worked a second way"):
            self.assertEqual((best_run, best_sum), (5, 3))
        with self.subTest(what="the gate's walk"):
            self.assertEqual(bounds()[:2], (best_run, best_sum))
        with self.subTest(what="the lines"):
            self.assertEqual(TARGETS["pass_lines"]["D"]["max_run_length"], best_run)
            self.assertEqual(TARGETS["pass_lines"]["D"]["max_running_sum"], best_sum)

    def test_the_counts_the_checks_print(self):
        # worked from the file's own columns: 464 distinct words, 72 rows with one word in both columns
        cols = [ln[9:19] for ln in RAW.decode("ascii").split("\n")] + [ln[19:29] for ln in RAW.decode("ascii").split("\n")]
        self.assertEqual(len(set(cols)), 464)
        same = sum(1 for ln in RAW.decode("ascii").split("\n") if ln[9:19] == ln[19:29])
        self.assertEqual(same, 72)
        self.assertEqual(2 * 268, 536)
        self.assertEqual(2 * 464 - 536, 392)
        self.assertEqual(2 * (1024 - 464), 1120)
        self.assertEqual(2 * (256 - 12), 488)


class Encoder(unittest.TestCase):
    def test_good(self):
        e1, e2, (nv, ni) = G.judge_encoder(good_e_rows(), TABLE, NAMES)
        self.assertEqual((e1, e2, nv, ni), ([], [], 536, 488))

    def test_wrong_code_is_caught(self):
        rows = good_e_rows()
        rows[100][4] = str(int(rows[100][4]) ^ 4)
        e1, e2, _ = G.judge_encoder(rows, TABLE, NAMES)
        self.assertEqual(len(e1), 1)
        self.assertEqual(e2, [])

    def test_wrong_next_disparity_is_caught(self):
        rows = good_e_rows()
        rows[3][5] = str(1 - int(rows[3][5]))
        e1, _, _ = G.judge_encoder(rows, TABLE, NAMES)
        self.assertEqual(len(e1), 1)

    def test_invalid_control_not_flagged_is_caught(self):
        rows = good_e_rows()
        i = next(i for i, r in enumerate(rows) if r[2] == "1" and (1, int(r[3])) not in TABLE.by_sym)
        rows[i][6] = "0"
        _, e2, _ = G.judge_encoder(rows, TABLE, NAMES)
        self.assertEqual(len(e2), 1)

    def test_valid_symbol_flagged_is_caught(self):
        rows = good_e_rows()
        rows[0][6] = "1"
        _, e2, _ = G.judge_encoder(rows, TABLE, NAMES)
        self.assertEqual(len(e2), 1)

    def test_undriven_output_is_caught(self):
        rows = good_e_rows()
        rows[5][4] = "x"
        e1, _, _ = G.judge_encoder(rows, TABLE, NAMES)
        self.assertEqual(len(e1), 1)

    def test_a_short_sweep_is_caught(self):
        e1, _, _ = G.judge_encoder(good_e_rows()[:-1], TABLE, NAMES)
        self.assertTrue(e1)


class Decoder(unittest.TestCase):
    def test_good(self):
        res = G.judge_decoder(good_d_rows(), TABLE)
        self.assertEqual({k: (v[0], v[1]) for k, v in res.items()}, {"D1": ([], 536), "D2": ([], 1120), "D3": ([], 392), "D4": ([], 536)})

    def index_of(self, kind):
        for i, r in enumerate(good_d_rows()):
            if TABLE.decode(int(r[2]), int(r[1]))[0] == kind:
                return i

    def test_code_error_not_flagged(self):
        rows = good_d_rows()
        rows[self.index_of("code")][5] = "0"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D2"][0])

    def test_code_error_flagged_as_both(self):
        # the README: code_err and disp_err are never both 1 (held since round 4)
        rows = good_d_rows()
        rows[self.index_of("code")][6] = "1"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D2"][0])

    def test_code_error_flagged_as_a_disparity_error(self):
        rows = good_d_rows()
        i = self.index_of("code")
        rows[i][5], rows[i][6] = "0", "1"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D2"][0])

    def test_disparity_error_not_flagged(self):
        rows = good_d_rows()
        rows[self.index_of("disp")][6] = "0"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D3"][0])

    def test_disparity_error_flagged_as_code_error(self):
        rows = good_d_rows()
        i = self.index_of("disp")
        rows[i][5], rows[i][6] = "1", "0"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D3"][0])

    def test_disparity_error_flagged_as_both(self):
        rows = good_d_rows()
        rows[self.index_of("disp")][5] = "1"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D3"][0])

    def test_disparity_error_loses_the_byte(self):
        rows = good_d_rows()
        i = self.index_of("disp")
        rows[i][3] = "0"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D3"][0])

    def test_disparity_error_loses_k(self):
        rows = good_d_rows()
        i = self.index_of("disp")
        rows[i][4] = str(1 - int(rows[i][4]))
        self.assertTrue(G.judge_decoder(rows, TABLE)["D3"][0])

    def test_wrong_byte(self):
        rows = good_d_rows()
        i = self.index_of("ok")
        rows[i][3] = str((int(rows[i][3]) + 1) % 256)
        self.assertTrue(G.judge_decoder(rows, TABLE)["D1"][0])

    def test_wrong_k(self):
        rows = good_d_rows()
        i = self.index_of("ok")
        rows[i][4] = str(1 - int(rows[i][4]))
        self.assertTrue(G.judge_decoder(rows, TABLE)["D1"][0])

    def test_valid_word_flagged(self):
        rows = good_d_rows()
        i = self.index_of("ok")
        rows[i][6] = "1"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D1"][0])

    def test_valid_word_flagged_as_code_error(self):
        rows = good_d_rows()
        i = self.index_of("ok")
        rows[i][5] = "1"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D1"][0])

    def test_wrong_next_disparity(self):
        rows = good_d_rows()
        i = self.index_of("ok")
        rows[i][7] = str(1 - int(rows[i][7]))
        self.assertTrue(G.judge_decoder(rows, TABLE)["D4"][0])

    def test_a_short_sweep_is_caught(self):
        self.assertTrue(G.judge_decoder(good_d_rows()[:-1], TABLE)["D1"][0])


class Streams(unittest.TestCase):
    def chain(self, W):
        rng = G.Rng(5)
        syms, stim, line, _ = G.make_chain_stimulus(TABLE, rng, 600, 6, W)
        n = len(stim)
        smp = {"C": {t: (line[t], 0, 0) for t in range(n)}, "A": {t: (stim[t], 0, 0) for t in range(n)}, "B": {t: (stim[t], 0, 0) for t in range(n)}}
        return syms, stim, line, n, smp

    def test_good_chain(self):
        for W in (10, 20, 40):
            with self.subTest(W=W):
                syms, stim, line, n, smp = self.chain(W)
                self.assertEqual(G.judge_chain(smp, syms, stim, line, W, n), {"S1": [], "S2": [], "S3": []})

    def test_each_wrong_output_fails_its_own_check(self):
        cases = (("S1", "C", lambda line, stim, t: (line[t] ^ 1, 0, 0)),
                 ("S1 k_err", "C", lambda line, stim, t: (line[t], 1, 0)),
                 ("S2", "A", lambda line, stim, t: (stim[t], 1, 0)),
                 ("S2 disp_err", "A", lambda line, stim, t: (stim[t], 0, 1)),
                 ("S2 symbol", "A", lambda line, stim, t: (stim[t] ^ 1, 0, 0)),
                 ("S3", "B", lambda line, stim, t: (stim[t] ^ 1, 0, 0)),
                 ("S3 code_err", "B", lambda line, stim, t: (stim[t], 1, 0)))
        for W in (10, 20, 40):
            for name, key, bad in cases:
                with self.subTest(W=W, case=name):
                    syms, stim, line, n, smp = self.chain(W)
                    smp[key][4] = bad(line, stim, 4)
                    r = G.judge_chain(smp, syms, stim, line, W, n)
                    self.assertTrue(r[name.split()[0]], r)
                    self.assertEqual([k for k in r if r[k]], [name.split()[0]])

    def test_the_table_line_holds_the_bounds(self):
        rng = G.Rng(9)
        syms = G.random_symbols(rng, TABLE, 3000, 6)
        words, _ = G.encode_symbols(TABLE, syms)
        bad, run, peak = G.judge_line_stream(G.stream_of(words), 5, 3)
        self.assertEqual((bad, run, peak), ([], 5, 3))

    def test_a_run_of_six_fails(self):
        # a run of six ones across two words, each word otherwise right (the sum limit is lifted so only the run can fail)
        self.assertTrue(G.judge_line_stream("0000011111" + "1000001111", 5, 100)[0])

    def test_a_run_of_five_passes(self):
        self.assertEqual(G.judge_line_stream("0000011111" + "0000011111", 5, 100)[0], [])

    def test_a_disparity_after_a_word_that_is_not_one(self):
        # the sum after a word is +3 (the run and sum limits are lifted)
        self.assertTrue(G.judge_line_stream("1" * 5 + "0" * 3 + "1" * 2, 100, 100)[0])

    def test_a_running_sum_one_above_the_line_fails(self):
        # from -1: three zeros reach -4, five ones and two zeros come back to -1; the run is 5 and the disparity -1
        bad, run, peak = G.judge_line_stream("0001111100", 5, 3)
        self.assertEqual((run, peak), (5, 4))
        self.assertEqual(len(bad), 1, bad)
        self.assertIn("running digital sum", bad[0])

    def test_rng_is_fixed(self):
        # splitmix64 from seed 1: 0x910a2dec89025cc1 is its published first output
        r = G.Rng(1)
        self.assertEqual([r.next() for _ in range(2)], [0x910A2DEC89025CC1, 13757245211066428519])


class Alignment(unittest.TestCase):
    def runs(self):
        out = []
        rng = G.Rng(3)
        for W in (10, 20, 40):
            for drop in (0, 3, 9, W - 1):
                out.append((W, G.make_align_run(TABLE, rng, "K28.5", W, drop, 0, 1200 // W * W, AUTH["gate_choices"]["alignment"], 6)))
        return out

    def windows(self, run, W, first, start):
        """aligned 0 before cycle `first`, then consecutive windows of the stream from bit `start`; cut where they run off."""
        out = []
        for t in range(len(run["words"])):
            if t < first:
                out.append((0, 0))
            else:
                st = start + (t - first) * W
                if st + W > len(run["stream"]):
                    break
                out.append((1, G.window(run["stream"], st, W)))
        return out

    def fix(self, run, W):
        # what the stub's aligner does: the comma's word is seen a cycle later, the first window starts on the grid
        # in the comma's word, and the windows go on consecutively
        c = run["c"]
        s0 = (c // W) * W + (c % W) % 10
        first = c // W + 2
        return self.windows(run, W, first, s0 + W)

    def case(self):
        W = 20
        run = G.make_align_run(TABLE, G.Rng(8), "K28.5", W, 4, 3, 1200, AUTH["gate_choices"]["alignment"], 6)
        good = self.fix(run, W)
        r = dict(run, words=run["words"][:len(good)])
        return W, r, good

    def test_good_reference_passes(self):
        for W, run in self.runs():
            with self.subTest(W=W, c=run["c"]):
                samples = self.fix(run, W)
                self.assertEqual(G.judge_align(dict(run, words=run["words"][:len(samples)]), samples, W, 4), [])

    def test_the_case_is_what_the_tests_need(self):
        W, r, good = self.case()
        self.assertEqual((r["c"] + 6) // W, 2)
        self.assertEqual(G.judge_align(r, good, W, 4), [])

    def test_aligned_before_the_comma_with_right_windows(self):
        # windows on the comma's grid from cycle 0: right words, but aligned before the comma's last bit arrived
        W, r, good = self.case()
        early = self.windows(r, W, 0, r["c"] % 10)
        f = G.judge_align(dict(r, words=r["words"][:len(early)]), early, W, 4)
        self.assertTrue(f)
        self.assertIn("before the last bit", f[0])

    def test_aligned_before_the_comma_with_wrong_windows(self):
        W, r, good = self.case()
        tc = (r["c"] + 6) // W
        early = [(1, d) if t < tc else (a, d) for t, (a, d) in enumerate(good)]
        self.assertTrue(G.judge_align(r, early, W, 4))

    def test_late(self):
        W, r, good = self.case()
        tc = (r["c"] + 6) // W
        late = [(0, 0) if t < tc + 6 else (a, d) for t, (a, d) in enumerate(good)]
        self.assertTrue(G.judge_align(r, late, W, 4))

    def test_one_word_later_than_the_line(self):
        W, r, good = self.case()
        tc = (r["c"] + 6) // W
        first = tc + 5
        late = self.windows(r, W, first, r["c"])          # right windows from the comma on, one word past the line of 4
        f = G.judge_align(dict(r, words=r["words"][:len(late)]), late, W, 4)
        self.assertTrue(f)
        self.assertIn("words after", f[0])

    def test_falls_with_the_windows_still_right(self):
        W, r, good = self.case()
        first = next(t for t, (a, _) in enumerate(good) if a == 1)
        fall = list(good)
        fall[first + 3] = (0, good[first + 3][1])
        f = G.judge_align(r, fall, W, 4)
        self.assertTrue(f)
        self.assertIn("fell to 0", f[0])

    def test_falls_and_the_window_is_lost(self):
        W, r, good = self.case()
        first = next(t for t, (a, _) in enumerate(good) if a == 1)
        fall = list(good)
        fall[first + 3] = (0, 0)
        self.assertTrue(G.judge_align(r, fall, W, 4))

    def test_a_window_one_bit_off(self):
        W, r, good = self.case()
        off = [(a, (d >> 1) | ((d & 1) << (W - 1)) if a == 1 else d) for a, d in good]
        self.assertTrue(G.judge_align(r, off, W, 4))

    def test_undriven_while_aligned(self):
        W, r, good = self.case()
        first = next(t for t, (a, _) in enumerate(good) if a == 1)
        x = list(good)
        x[first + 1] = (None, None)
        self.assertTrue(G.judge_align(r, x, W, 4))

    def test_undriven_dout_while_aligned(self):
        W, r, good = self.case()
        first = next(t for t, (a, _) in enumerate(good) if a == 1)
        x = list(good)
        x[first + 1] = (1, None)
        self.assertTrue(G.judge_align(r, x, W, 4))

    def test_undriven_before_it_locks(self):
        W, r, good = self.case()
        y = list(good)
        y[0] = (None, None)
        self.assertTrue(G.judge_align(r, y, W, 4))

    def test_never(self):
        W, r, good = self.case()
        self.assertTrue(G.judge_align(r, [(0, 0)] * len(good), W, 4))

    def test_data_only(self):
        rng = G.Rng(11)
        run = G.make_align_run(TABLE, rng, "data", 20, 5, 0, 1200, AUTH["gate_choices"]["alignment"], 6)
        self.assertIsNone(run["c"])
        n = len(run["words"])
        with self.subTest(what="stays 0"):
            self.assertEqual(G.judge_align(run, [(0, 0)] * n, 20, 4), [])
        with self.subTest(what="goes to 1"):
            bad = [(0, 0)] * n
            bad[10] = (1, 5)
            self.assertTrue(G.judge_align(run, bad, 20, 4))

    def test_streams_hold_only_aligned_commas(self):
        rng = G.Rng(2)
        for kind in ("K28.5", "K28.1", "data"):
            for W in (10, 40):
                for drop in range(0, W, 7):
                    for extra in range(W // 10):
                        with self.subTest(kind=kind, W=W, drop=drop, extra=extra):
                            run = G.make_align_run(TABLE, rng, kind, W, drop, extra, 1200 // W * W, AUTH["gate_choices"]["alignment"], 6)
                            found = G.commas_in(run["stream"])
                            if kind == "data":
                                self.assertEqual(found, [])
                            else:
                                self.assertTrue(found and all((p - found[0]) % 10 == 0 for p in found))
                                self.assertEqual(found[0], run["c"])


class Prbs(unittest.TestCase):
    taps = AUTH["gate_choices"]["prbs"]["recurrence"]

    def scen(self):
        return G.prbs_scenarios(10, AUTH["gate_choices"]["prbs"], G.Rng(1))

    def good(self, sc, first=1):
        return {i: (n, len(p), first) for i, (_, p, n) in enumerate(sc)}

    def test_reference_period(self):
        bits = G.prbs_bits(7, self.taps, 127 * 3)
        self.assertEqual(bits[:127], bits[127:254])
        self.assertEqual(sum(bits[:127]), 64)  # a maximal sequence of period 127 has 64 ones
        self.assertNotEqual(bits[:127], bits[1:128])

    def test_first_bits(self):
        # all ones in the register, b[n] = b[n-6] ^ b[n-7]: the first output bit is 0
        self.assertEqual(G.prbs_bits(7, self.taps, 3), [0, 0, 0])

    def test_prbs7_is_the_sense_with_seven_ones(self):
        # one period of the gate's PRBS7: the longest run of ones is 7 and of zeros 6 (the pattern is not inverted)
        bits = "".join(str(b) for b in G.prbs_bits(7, self.taps, 127 * 2))[:127 * 2]
        runs = {c: max(len(m.group()) for m in re.finditer(c + "+", bits)) for c in "01"}
        self.assertEqual(runs, {"1": 7, "0": 6})

    def test_prbs31_is_the_sense_with_thirty_one_ones(self):
        # the register is all ones after reset, so the period holds 31 ones in a row (the state recurs) and the first bit
        # sent is 0: a 32nd one cannot follow, and O.150's inverted 2^31-1 signal, whose longest run is 31 zeros, is not this
        self.assertEqual(G.prbs_bits(31, self.taps, 1), [0])
        self.assertEqual(self.taps["31"], [28, 31])

    def test_words_bit0_first(self):
        bits = G.prbs_bits(31, self.taps, 80)
        w = G.prbs_words(31, self.taps, 40, 2)
        self.assertEqual([(w[1] >> j) & 1 for j in range(40)], bits[40:80])

    def test_scenarios_leave_the_sync_words_clean(self):
        for W in (10, 20, 40):
            sc = G.prbs_scenarios(W, AUTH["gate_choices"]["prbs"], G.Rng(1))
            with self.subTest(W=W, what="none"):
                self.assertEqual(sc[0][1], [])
            for name, pos, n in sc[1:]:
                with self.subTest(W=W, scenario=name):
                    self.assertTrue(pos)
                    self.assertTrue(min(pos) // W >= AUTH["gate_choices"]["prbs"]["inject_after_words"], name)
                    self.assertTrue(max(pos) // W < n - AUTH["gate_choices"]["prbs"]["flush_words"], name)
                    self.assertEqual(len(set(pos)), len(pos), name)
            with self.subTest(W=W, what="counts"):
                self.assertEqual([len(p) for _, p, _ in sc[1:]], [1, 2, 8, 5, 5, 100, 2])

    def test_right_counts_pass(self):
        sc = self.scen()
        self.assertEqual(G.judge_prbs_counts(self.good(sc), sc, 8)[0], [])

    def test_a_count_one_below_fails(self):
        sc = self.scen()
        bad = self.good(sc)
        bad[3] = (bad[3][0], bad[3][1] - 1, 1)
        self.assertTrue(G.judge_prbs_counts(bad, sc, 8)[0])

    def test_a_count_one_above_fails(self):
        sc = self.scen()
        bad = self.good(sc)
        bad[3] = (bad[3][0], bad[3][1] + 1, 1)
        self.assertTrue(G.judge_prbs_counts(bad, sc, 8)[0])

    def test_a_self_synchronising_count_fails(self):
        # a self-synchronising checker counts up to three times each
        sc = self.scen()
        three = {i: (n, 3 * len(p), 1) for i, (_, p, n) in enumerate(sc)}
        self.assertTrue(G.judge_prbs_counts(three, sc, 8)[0])

    def test_none_for_none_fails_a_count_where_none_was_injected(self):
        # P2: seven counted where none was injected
        sc = self.scen()[:1]
        self.assertTrue(G.judge_prbs_counts({0: (sc[0][2], 7, 1)}, sc, 8)[0])

    def test_synced_at_the_line_passes(self):
        sc = self.scen()
        self.assertEqual(G.judge_prbs_counts(self.good(sc, first=8), sc, 8)[0], [])

    def test_synced_one_word_after_the_line_fails(self):
        sc = self.scen()
        self.assertTrue(G.judge_prbs_counts(self.good(sc, first=9), sc, 8)[0])

    def test_never_synced_fails(self):
        sc = self.scen()
        for first in (-1, None):
            with self.subTest(first=first):
                bad = self.good(sc)
                bad[1] = (bad[1][0], bad[1][1], first)
                self.assertTrue(G.judge_prbs_counts(bad, sc, 8)[0])

    def test_a_missing_scenario_fails(self):
        sc = self.scen()
        bad = self.good(sc)
        del bad[2]
        self.assertTrue(G.judge_prbs_counts(bad, sc, 8)[0])

    def test_generator_judge(self):
        for W in (10, 40):
            with self.subTest(W=W):
                words = G.prbs_words(7, self.taps, W, 50)
                self.assertEqual(G.judge_prbs_generator(words, 7, self.taps, W), [])
                words[7] ^= 1
                self.assertTrue(G.judge_prbs_generator(words, 7, self.taps, W))
                words[7] = None
                self.assertTrue(G.judge_prbs_generator(words, 7, self.taps, W))


class Vectors(unittest.TestCase):
    rates = jload(os.path.join(ROOT, "spec", "rates.json"))["rates"]
    widths = jload(os.path.join(ROOT, "spec", "interface.json"))["word_widths_bits"]

    def test_word_widths(self):
        got = {r["id"]: G.rate_word_bits(r, self.widths, 20) for r in self.rates}
        self.assertEqual(got, {"1g25": 10, "1g5": 10, "1g62": 10, "2g5": 10, "2g7": 20, "3g0": 20, "3g125": 20, "5g0": 20, "5g4": 40, "6g0": 40})

    def test_files_are_what_the_gate_makes(self):
        for i, r in enumerate(self.rates):
            with self.subTest(rate=r["id"]):
                want = G.build_vector(TABLE, self.rates, i, self.widths, 20, AUTH)
                self.assertEqual(jload(G.vector_path(ROOT, r["id"])), want, r["id"])

    def test_a_changed_file_is_different(self):
        want = G.build_vector(TABLE, self.rates, 0, self.widths, 20, AUTH)
        other = dict(want, line_words_hex=want["line_words_hex"][:-1] + ["000"])
        self.assertNotEqual(want, other)

    def test_vector_streams_have_no_false_comma(self):
        for i, r in enumerate(self.rates):
            with self.subTest(rate=r["id"]):
                v = G.build_vector(TABLE, self.rates, i, self.widths, 20, AUTH)
                self.assertTrue(v["rx_first_comma_bit"] >= 0)
                syms = [G.parse_sym_name(s) for s in v["symbols"]]
                self.assertNotIn((1, 0xFC), syms)


class SourceScan(unittest.TestCase):
    LIMIT_TEN = AUTH["gate_choices"]["source_scan"]["table_words_limit"]
    DATA = [r for r in ROWS if r["k"] == 0]
    CTL = [r for r in ROWS if r["k"] == 1]

    def scan_all(self, files, stub=False):
        d, paths = write_files(files)
        before = len(C.LINES)
        out = capture(lambda: C.source_scan(paths, TABLE, AUTH, stub))
        SourceScan.all = C.LINES[before:]
        SourceScan.text = out
        return C.LINES[before:]

    def scan(self, files, stub=False):
        """The N1 line's (mark, id)."""
        return [x for x in SourceScan.scan_all(self, files, stub) if x[1] == "N1"][-1]

    def counts(self):
        """(data words, control words, any form) from the N1 line of the last scan."""
        m = re.search(r"(\d+) data words among sized ten-bit literals \(line \d+\), (\d+) control words among them, (\d+) words among literals of every form", self.text)
        return int(m.group(1)), int(m.group(2)), int(m.group(3))

    def test_clean_source_passes(self):
        self.assertEqual(self.scan({"a.v": "module m; wire [9:0] k = 10'b0011111010; // comma\nendmodule\n"})[0], "PASS")

    def test_readmem_fails(self):
        self.assertEqual(self.scan({"a.v": "module m; reg [29:0] t [0:267]; initial $readmemb(\"x\", t);\nendmodule\n"})[0], "FAIL")

    def test_path_fails_even_without_readmem(self):
        self.assertEqual(self.scan({"a.v": "module m; localparam P = \"third_party/8b10b/8b10b_a.mem\";\nendmodule\n"})[0], "FAIL")

    def test_a_comment_that_names_a_system_task_fails_too(self):
        # the price of reading the bytes as they are
        self.assertEqual(self.scan({"a.v": "// a $display here is only a remark\nmodule m; endmodule\n"})[0], "FAIL")

    def test_a_comment_that_names_the_table_does_not_fail(self):
        self.assertEqual(self.scan({"a.v": "// the table is 8b10b_a, third_party\nmodule m; endmodule\n"})[0], "PASS")

    def pasted(self, form, n=40, rows=None):
        lines = ["module m(input [8:0] x, output reg [9:0] c);", "always @* begin", "  c = 0;", "  case (x)"]
        for i, (v, s) in enumerate(rows if rows is not None else [(r["w"][0], r["s"][0]) for r in self.DATA[:n]]):
            lines.append("    {1'b%d, 4'd%d, 4'd%d}: c = %s;" % (i >> 8, (i >> 4) & 15, i & 15, form(v, s)))   # labels hold no code word
        lines += ["  endcase", "end", "endmodule"]
        return "\n".join(lines) + "\n"

    # the forms a copied table can take that the scan reads (each also read by Icarus: Literals.test_icarus_reads_each_form)
    FORMS = {
        "10'b": lambda v, s: "10'b" + s[::-1],
        "10'b in the other bit order": lambda v, s: "10'b" + s,
        "10'h": lambda v, s: "10'h%x" % v,
        "11'b": lambda v, s: "11'b0" + s[::-1],
        "12'h": lambda v, s: "12'h%03x" % v,
        "16'd": lambda v, s: "16'd%d" % v,
        "10'o": lambda v, s: "10'o%o" % v,
        "plain decimal": lambda v, s: "%d" % v,
        "unsized 'b": lambda v, s: "'b" + s[::-1],
        "unsized 'h": lambda v, s: "'h%x" % v,
        "unsized 'd": lambda v, s: "'d%d" % v,
        "signed 'sd": lambda v, s: "'sd%d" % v,
        "size and base apart": lambda v, s: "10 'h %x" % v,
        "underscores": lambda v, s: "10'b%s_%s" % (s[::-1][:4], s[::-1][4:]),
        "real": lambda v, s: "%d.0" % v,
        "real with an exponent": lambda v, s: "%de0" % v,
    }
    TEN_BIT = ("10'b", "10'b in the other bit order", "10'h", "10'o", "size and base apart", "underscores")

    def test_a_pasted_data_column_fails_in_the_ten_bit_forms_and_only_there(self):
        # the 256 data words of the RD- column: N1 fails in every ten-bit form; in the other forms it passes (round 6,
        # the lead's decision A: no line on the count of every form), and the count of every form says 256. Round 9: the
        # two real forms fail by rule 12 (no real literal), and by nothing else
        for name, form in self.FORMS.items():
            with self.subTest(form=name):
                mark = self.scan({"a.v": self.pasted(form, 256)})[0]
                self.assertEqual(mark, "FAIL" if name in self.TEN_BIT or name.startswith("real") else "PASS", self.text[:300])
                self.assertEqual(self.counts()[2], 256)
                if name.startswith("real"):
                    n1 = [l for l in self.text.splitlines() if l.startswith("FAIL   N1")][0]
                    self.assertIn("no real is allowed (N1's rule 12", n1)
                    self.assertNotIn("distinct code words", n1)

    def test_fifteen_ten_bit_data_words_pass_and_sixteen_fail(self):
        with self.subTest(n=15):
            self.assertEqual(self.scan({"a.v": self.pasted(self.FORMS["10'b"], 15)})[0], "PASS")
            self.assertEqual(self.counts(), (15, 0, 15))
        with self.subTest(n=16):
            self.assertEqual(self.scan({"a.v": self.pasted(self.FORMS["10'b"], 16)})[0], "FAIL")
            self.assertIn("16 distinct code words of data symbols as sized ten-bit literals (the line is 16)", self.text)

    def test_the_other_bit_order_is_counted(self):
        # data words written as the table's string read as a binary number (bit 9 the first bit sent), chosen so that the
        # value is not a code word in the testbenches' order: only the other bit order can count them
        direct = set(r["w"][rd] for r in ROWS for rd in (0, 1))
        rows = []
        for r in self.DATA:
            v = int(r["s"][0], 2)
            if v not in direct and all(v != x for x, _ in rows):
                rows.append((v, r["s"][0]))
        rows = rows[:self.LIMIT_TEN]
        self.assertEqual(len(rows), self.LIMIT_TEN)
        self.assertEqual(self.scan({"a.v": self.pasted(lambda v, s: "10'd%d" % v, rows=rows)})[0], "FAIL")

    def control_words(self):
        return [(r["w"][rd], r["s"][rd]) for r in self.CTL for rd in (0, 1)]

    def test_the_twelve_control_characters_in_both_columns_pass(self):
        # a right encoder, decoder or aligner may know all 24 control words (the lead's decision B)
        both = self.control_words()
        self.assertEqual(len(set(v for v, _ in both)), 24)
        self.assertEqual(self.scan({"a.v": self.pasted(self.FORMS["10'b"], rows=both)})[0], "PASS")
        self.assertEqual(self.counts()[:2], (0, 24))

    def test_the_control_words_and_fifteen_data_words_pass_and_sixteen_fail(self):
        for n, want in ((15, "PASS"), (16, "FAIL")):
            with self.subTest(data_words=n):
                rows = self.control_words() + [(r["w"][0], r["s"][0]) for r in self.DATA[:n]]
                self.assertEqual(self.scan({"a.v": self.pasted(self.FORMS["10'b"], rows=rows)})[0], want)
                self.assertEqual(self.counts()[:2], (n, 24))

    def test_the_twelve_control_characters_in_one_column_with_an_inversion_pass(self):
        lines = ["module m(input [3:0] x, input rd, output reg [9:0] c);", "always @* begin", "  c = 0;", "  case (x)"]
        for i, r in enumerate(self.CTL):
            lines.append("    %d: c = 10'b%s;" % (i, r["s"][0][::-1]))
        lines += ["  endcase", "  if (rd) c = ~c;", "end", "endmodule"]
        self.assertEqual(self.scan({"a.v": "\n".join(lines) + "\n"})[0], "PASS")
        self.assertEqual(self.counts()[:2], (0, 12))

    def test_a_mix_of_forms_prints_the_three_counts(self):
        # WD3's point: no test mixed the forms. 5 data words and 3 control words as ten-bit literals, and 7 other data
        # words as plain decimals: the count of every form is the whole, 15
        ten_data = [(r["w"][0], r["s"][0]) for r in self.DATA[:5]]
        ten_ctl = [(r["w"][0], r["s"][0]) for r in self.CTL[:3]]
        lines = ["module m(input [8:0] x, output reg [9:0] c);", "always @* begin", "  c = 0;", "  case (x)"]
        i = 0
        for v, s in ten_data + ten_ctl:
            lines.append("    9'd%d: c = 10'b%s;" % (i, s[::-1])); i += 1
        for r in self.DATA[100:107]:
            lines.append("    9'd%d: c = %d;" % (i, r["w"][0])); i += 1
        lines += ["  endcase", "end", "endmodule"]
        self.assertEqual(self.scan({"a.v": "\n".join(lines) + "\n"})[0], "PASS")
        self.assertEqual(self.counts(), (5, 3, 15))

    def test_many_small_constants_of_other_widths_pass(self):
        # 60 eight-bit constants that are code words: round 4's rule (16 of any form) failed this
        words = C.table_word_values(TABLE)
        vals = [v for v in range(256) if v in words][:60]
        self.assertEqual(len(vals), 60)
        lines = ["module m(input [7:0] a, output reg [5:0] n);", "always @* begin", "  n = 0;"]
        lines += ["  if (a == 8'd%d) n = %d;" % (v, i % 64) for i, v in enumerate(vals)]
        lines += ["end", "endmodule"]
        self.assertEqual(self.scan({"a.v": "\n".join(lines) + "\n"})[0], "PASS")
        self.assertEqual(self.counts()[:2], (0, 0))

    def test_the_counts_are_on_the_line(self):
        for stub in (False, True):
            with self.subTest(stub=stub):
                self.scan({"a.v": self.pasted(self.FORMS["10'b"], 3)}, stub=stub)
                n1 = [l for l in self.text.splitlines() if l.startswith(("PASS   N1 ", "FAIL   N1 "))]
                self.assertEqual(len(n1), 1, self.text)
                self.assertIn("[code words of the table: 3 data words among sized ten-bit literals (line %d), 0 control words among them, 3 words among literals of every form]" % self.LIMIT_TEN, n1[0])

    def widths_line(self):
        rep = [l for l in self.text.splitlines() if l.startswith("report N1 widths")]
        self.assertEqual(len(rep), 1, self.text)
        return rep[0]

    def test_the_widths_report(self):
        p = os.path.join(GATE, "stubs", "report_packed_copy", "enc8b10b.v")
        with io.open(p, encoding="ascii") as f:
            packed = f.read()
        self.scan({"enc8b10b.v": packed, "b.v": "module b; wire q = 6'd3 + 7; endmodule\n"})
        rep = self.widths_line()
        with self.subTest(what="no pass line"):
            self.assertIn("no pass line", rep)
        with self.subTest(what="the packed table"):
            self.assertIn("(widest 5360", rep)
        with self.subTest(what="a small file: a sized literal of 6 bits and a plain decimal of 32"):
            self.assertIn("b.v 38 bits (widest 32)", rep)

    def test_the_widths_report_names_a_width_that_occurs_sixteen_times(self):
        p = os.path.join(GATE, "stubs", "report_rows_without_flag", "enc8b10b.v")
        with io.open(p, encoding="ascii") as f:
            rows = f.read()
        self.scan({"enc8b10b.v": rows, "small.v": "module b; wire [7:0] q = %s; endmodule\n" % " + ".join("8'd1" for _ in range(15))})
        rep = self.widths_line()
        with self.subTest(what="268 rows of 29 bits, and the case's 'default: row = 29'b0'"):
            self.assertIn("269 of 29 bits", rep)
        with self.subTest(what="15 of a width is not named"):
            self.assertNotIn("of 8 bits", rep.split("small.v")[1])

    def test_an_unsized_literal_is_counted_at_its_width_and_refused_above_32_bits(self):
        """Rule 10 (round 8: from 2^31, Round8.test_rule_10_refuses_an_unsized_literal_from_2_31): an unsized literal
        whose value needs more than 31 bits fails N1, because the tools read it differently (controls/literal_forms.txt);
        leading zeros do not count."""
        p = os.path.join(GATE, "stubs", "fail_unsized_packed", "enc8b10b.v")
        with io.open(p, encoding="ascii") as f:
            src = f.read()
        self.assertEqual(self.scan({"enc8b10b.v": src})[0], "FAIL")
        self.assertRegex(self.text, r"the unsized literal 'he845\S* needs 53\d\d bits: give it a size")
        self.assertIn("(widest 5360", self.widths_line())
        # round 7 (brief-GD7 point 3): by the value, so leading zeros do not make a literal wide (the verifier WD4's honest08)
        for lit, want in (("'h7fff_ffff", "PASS"), ("'h1_0000_0000", "FAIL"), ("2147483647", "PASS"), ("4294967296", "FAIL"),
                          ("'b%s" % ("1" * 33), "FAIL"), ("36'h1_0000_0000", "PASS"), ("'h0_0000_0001", "PASS"),
                          ("'b%s1" % ("0" * 40), "PASS"), ("'d0000000000002147483647", "PASS"), ("'d4294967296", "FAIL")):
            with self.subTest(lit=lit):
                self.assertEqual(self.scan({"a.v": "module m; localparam [63:0] P = %s; endmodule\n" % lit})[0], want, self.text[:300])

    def test_the_message_of_rule_10_gives_the_measured_reason(self):
        self.scan({"a.v": "module m(input [32:0] s, output y); assign y = s > 'hFFFF_FFFF; endmodule\n"})
        self.assertIn("the unsized literal 'hFFFF_FFFF needs 32 bits: give it a size", self.text)
        self.assertIn("controls/literal_forms.txt", self.text)
        with io.open(os.path.join(GATE, "controls", "literal_forms.txt"), encoding="utf-8") as f:
            self.assertRegex(f.read(), r"2\^32-1 +'hFFFFFFFF +\| a48")

    def wild(self, lits):
        lines = ["module m(input [9:0] x, output reg y);", "always @* begin", "  y = 1'b0;", "  casez (x)"]
        lines += ["    %s: y = 1'b1;" % l for l in lits]
        lines += ["  endcase", "end", "endmodule"]
        return "\n".join(lines) + "\n"

    def test_a_wildcard_ten_bit_literal_is_counted_as_a_data_word_if_one_it_stands_for_is(self):
        # brief-GD7 point 5 (the verifier WD4's finding 12): x, z and ? digits stand for either bit
        data = [r["w"][0] for r in self.DATA]
        lits = []
        for v in data[:16]:
            b = format(v, "010b")
            lits.append("10'b" + b[:9] + "?")
        with self.subTest(n=15):
            self.assertEqual(self.scan({"a.v": self.wild(lits[:15])})[0], "PASS")
            self.assertEqual(self.counts()[0], 15)
        with self.subTest(n=16):
            self.assertEqual(self.scan({"a.v": self.wild(lits)})[0], "FAIL", self.text[:300])
        with self.subTest(form="x and z digits, and hex"):
            self.scan({"a.v": self.wild(["10'b%sx" % format(v, "010b")[:9] for v in data[:3]] +
                                       ["10'b%sz" % format(v, "010b")[:9] for v in data[3:5]] + ["10'h%02xx" % (data[5] >> 4)])})
            self.assertEqual(self.counts()[0], 6, self.text[:400])
        with self.subTest(what="a pattern that stands for no code word is not counted"):
            self.scan({"a.v": self.wild(["10'b00000000??", "10'b11111111??"])})
            self.assertEqual(self.counts()[:2], (0, 0))
        with self.subTest(what="a pattern that stands only for control words is a control word"):
            ctl = [r["w"][0] for r in self.CTL if all(((r["w"][0] ^ d) >> 1) for d in data)]
            if ctl:
                self.scan({"a.v": self.wild(["10'b" + format(ctl[0], "010b")[:9] + "?"]) })
                c = self.counts()
                self.assertEqual(c[0] + c[1], 1)

    def test_a_thirty_bit_row_fails(self):
        r = ROWS[3]
        row = str(r["k"]) + format(r["byte"], "08b") + r["s"][0] + r["s"][1] + str(r["flag"])
        for name, lit in (("30'b", "30'b" + row), ("decimal", str(int(row, 2)))):
            with self.subTest(form=name):
                self.assertEqual(self.scan({"a.v": "module m; localparam R = %s;\nendmodule\n" % lit})[0], "FAIL")

    def test_stub_mode_reports(self):
        self.scan({"a.v": "module m; initial $readmemb(\"x\", t);\nendmodule\n"}, stub=True)
        self.assertEqual([x for x in self.all if x[1] == "N1 table"][0][0], "report")

    def stub_files(self, *dirs):
        files = {}
        for d in dirs:
            for n in sorted(os.listdir(os.path.join(GATE, "stubs", d))):
                files[n] = os.path.join(GATE, "stubs", d, n)
        return files

    def scan_paths(self, files, stub):
        before = len(C.LINES)
        SourceScan.text = capture(lambda: C.source_scan(files, TABLE, AUTH, stub))
        return [m for m, c in C.LINES[before:] if c == "N1"][0]

    def test_the_passing_stub_is_under_the_line(self):
        self.assertEqual(self.scan_paths(self.stub_files("pass"), True), "PASS")
        self.assertEqual(self.counts()[:2], (0, 0))

    def test_an_honest_sub_block_parcel_passes(self):
        # stubs/pass_subblock_enc and stubs/pass_subblock_dec with the passing stub's aligner, generator and checker
        files = self.stub_files("pass", "pass_subblock_enc", "pass_subblock_dec")
        self.assertEqual(self.scan_paths(files, False), "PASS")
        self.assertEqual(self.counts()[:2], (0, 0))

    def test_a_decoder_that_knows_the_24_control_words_passes(self):
        # the verifier WD3's honest decoder (stubs/pass_subblock_dec_k24): round 5 failed it at 24
        files = self.stub_files("pass", "pass_subblock_enc", "pass_subblock_dec_k24")
        self.assertEqual(self.scan_paths(files, False), "PASS")
        self.assertEqual(self.counts()[:2], (0, 24))

    def rule(self, src):
        self.scan({"a.v": src})
        return self.text

    def test_an_attribute_fails(self):
        # with a value too (the verifier WD4's break B3)
        for attr in ("(* keep_hierarchy *)", "(* blackbox *)", "(* whitebox *)", "(*nolatches*)", "( * full_case * )".replace("( * ", "(* "),
                     "(* keep_hierarchy = 1 *)", "(* blackbox=1 *)", "(* keep_hierarchy = 1, blackbox *)"):
            with self.subTest(attr=attr):
                text = self.rule("%s module h(input a, output y); assign y = a; endmodule\n" % attr)
                self.assertTrue(text.startswith("FAIL   N1"), text[:200])
                self.assertIn("an attribute", text)

    def test_the_star_of_a_sensitivity_list_is_not_an_attribute(self):
        for ev in ("@(*)", "@( * )", "@ (*)", "@*"):
            with self.subTest(event=ev):
                text = self.rule("module m(input a, output reg y); always %s y = a; endmodule\n" % ev)
                self.assertTrue(text.startswith("PASS   N1"), text[:300])

    def test_a_hot_comment_fails(self):
        # round 7 (brief-GD7 point 3, the verifier WD4's finding 4): any white space before the word, a newline included;
        # tests/tool_differences.py shows Yosys takes each of these as the hot comment
        for c in ("// synopsys translate_off", "// synthesis translate_off", "/* synopsys full_case */", "//synopsys full_case",
                  "//\tsynthesis parallel_case", "// Synopsys full_case", "/*SYNTHESIS*/", "//  synopsys full_case",
                  "/*  synopsys full_case */", "// \tsynopsys full_case", "//\t\tsynthesis full_case", "/*\nsynopsys full_case */",
                  "/*\n\n \tsynopsys full_case */", "//  synopsys translate_off"):
            with self.subTest(comment=c):
                text = self.rule("module m(input a, output y);\n  %s\n  assign y = a;\nendmodule\n" % c)
                self.assertTrue(text.startswith("FAIL   N1"), text[:200])
                self.assertIn("a comment whose first word is", text)
        # the other white-space bytes: rule 1 refuses the byte first; rule 8 takes them as white space too
        for c in ("/*\r\nsynopsys full_case */", "/*\x0bsynopsys full_case */", "/*\x0csynopsys full_case */"):
            with self.subTest(comment=c):
                text = self.rule("module m(input a, output y);\n  %s\n  assign y = a;\nendmodule\n" % c)
                self.assertTrue(text.startswith("FAIL   N1"), text[:200])
                self.assertIn("a byte 0x", text)
                self.assertIsNotNone(G._HOT_COMMENT.match(c[2:]))

    def test_a_comment_that_mentions_synthesis_later_passes(self):
        for c in ("// a note: synopsys full_case", "// kept for synthesis", "/* the synthesis keeps it */", "// synthesised"):
            with self.subTest(comment=c):
                self.assertTrue(self.rule("module m(input a, output y);\n  %s\n  assign y = a;\nendmodule\n" % c).startswith("PASS   N1"))

    def notes_line(self):
        rep = [l for l in self.text.splitlines() if l.startswith("report N1 notes")]
        self.assertEqual(len(rep), 1, self.text)
        return rep[0]

    def test_an_incomplete_sensitivity_list_is_a_note_and_passes(self):
        # round 7 (brief-GD7 point 2): rule 9 is a report with no line; L3 judges what the netlist does
        for src in ("module m(input a, input b, output reg y); always @(a) y = a & b; endmodule\n",
                    "module m(input a, input b, input en, output reg y); always @(en or a) y = en & b; endmodule\n",
                    # a list with commas (the verifier WD4's break B4), and a signal read only in an if's condition (B2)
                    "module m(input a, input b, input en, output reg y); always @(en, a) y = en & b; endmodule\n",
                    "module m(input a, input b, output reg y); always @(a) if (b) y = a; else y = 1'b0; endmodule\n"):
            with self.subTest(src=src[:60]):
                text = self.rule(src)
                self.assertTrue(text.startswith("PASS   N1"), text[:300])
                self.assertIn("the sensitivity list leaves out b", self.notes_line())

    def test_a_name_of_another_module_does_not_hide_a_signal_from_the_notes(self):
        # the verifier WD4's finding 3: a localparam d in a second module of the file
        m = "module m(input en, input d, output reg q); always @(en) q = en & d; endmodule\n"
        n = "module n; localparam d = 0; endmodule\n"
        for order, src in (("after", m + n), ("before", n + m)):    # GD7 break run: the module before is the case a break shows
            with self.subTest(other_module=order):
                text = self.rule(src)
                self.assertTrue(text.startswith("PASS   N1"), text[:300])
                self.assertIn("the sensitivity list leaves out d", self.notes_line())

    def test_a_declaration_in_a_named_block_leaves_the_block_read(self):
        # GD7 break run: read as a statement, "reg t;" looked like a task's call, and a block that calls a task is not
        # read, so the block's true note was lost
        text = self.rule("module m(input a, input b, output reg y); always @(a) begin : blk\n reg t;\n t = a & b;\n y = t;\n end endmodule\n")
        self.assertTrue(text.startswith("PASS   N1"), text[:300])
        self.assertIn("the sensitivity list leaves out b", self.notes_line())

    def test_rule_9_says_nothing_false_of_a_declaration_in_a_named_block_or_a_task(self):
        # the verifier WD4's honest00, honest01 and honest07: round 6 refused them with a false message
        for name, src in (("honest00", "module t(input a, input b, output reg y); always @* begin : blk\n reg t;\n t = a & b;\n y = t;\n end endmodule\n"),
                          ("honest01", "module t(input [7:0] d, output reg y); always @* begin : par\n integer i;\n y = 1'b0;\n for (i = 0; i < 8; i = i + 1) y = y ^ d[i];\n end endmodule\n"),
                          ("honest07", "module t(input [7:0] d, input a, output reg y, output reg [3:0] z); reg [3:0] t;\n task pick; input [7:0] v; output [3:0] o; o = v[7:4]; endtask\n always @(d, a) begin pick(d, t); z = t; y = a; end endmodule\n")):
            with self.subTest(case=name):
                text = self.rule(src)
                self.assertTrue(text.startswith("PASS   N1"), text[:300])
                self.assertIn("none", self.notes_line().split("order of the text:")[1][:6], self.notes_line())

    def test_a_complete_list_and_a_clocked_block_pass(self):
        for src in ("module m(input a, input b, output reg y); always @(a or b) y = a & b; endmodule\n",
                    "module m(input a, input b, output reg y); always @(a, b) begin if (a) y = b; else y = 1'b0; end endmodule\n",
                    "module m(input clk, input b, output reg y); always @(posedge clk) y <= b; endmodule\n",
                    "module m #(parameter W = 4) (input [W-1:0] a, output reg [W-1:0] y); integer i;\n always @(a) for (i = 0; i < W; i = i + 1) y[i] = a[W - 1 - i]; endmodule\n"):
            with self.subTest(src=src[:60]):
                self.assertTrue(self.rule(src).startswith("PASS   N1"), self.text[:300])

    def test_a_read_before_a_write_is_a_note_and_passes(self):
        for src in ("module m(input a, output reg y); reg t; always @* begin y = t; t = a; end endmodule\n",
                    "module m(input a, output reg y); always @(a) begin y = y & a; end endmodule\n"):
            with self.subTest(src=src[:60]):
                text = self.rule(src)
                self.assertTrue(text.startswith("PASS   N1"), text[:300])
                self.assertIn("before it writes", self.notes_line())

    def test_the_passing_and_honest_stubs_hold_no_finding_of_the_new_rules(self):
        for d in ("pass", "pass_subblock_enc", "pass_subblock_dec", "pass_subblock_dec_k24"):
            for n, p in self.stub_files(d).items():
                with self.subTest(file=d + "/" + n):
                    with io.open(p, "rb") as f:
                        data = f.read()
                    finds = G.scan_source_bytes(data, True, set(AUTH["gate_choices"]["source_scan"]["allowed_system_names"]) | {"$readmemb", "$readmemh"})[0]
                    self.assertEqual(finds, [])

    def test_each_failing_stub_of_rules_7_8_and_10_fails_n1_by_its_rule(self):
        for d, words in (("fail_loop_keep_hierarchy", "an attribute"), ("fail_loop_blackbox", "an attribute"),
                         ("fail_latch_blackbox", "an attribute"), ("fail_latch_full_case_comment", "first word is synopsys"),
                         ("fail_hot_comment_newline", "first word is synopsys"),
                         ("fail_unsized_packed", "needs 5360 bits: give it a size")):
            with self.subTest(stub=d):
                self.assertEqual(self.scan_paths(self.stub_files("pass", d), True), "FAIL")
                self.assertIn(words, self.text)


class Literals(unittest.TestCase):
    """The literals N1 counts. Every form the scan reads is also read by Icarus, and the two must agree on its value."""
    CASES = ["10'b0010111100", "11'b00010111100", "12'h0bc", "12'H0BC", "188", "1_88", "'b0010111100", "'h bc", "'d188",
             "'sd188", "10 'd188", "10'sh0bc", "'o274", "10'o274", "8'd300", "4'hfbc", "188.0", "188.4", "1.88e2", "1880e-1",
             "16'b0000_0000_1011_1100", "32'd188"]

    def test_each_form_is_one_literal(self):
        for lit in self.CASES:
            with self.subTest(lit=lit):
                self.assertEqual(len(C.literal_values("v = %s;" % lit)), 1, C.literal_values("v = %s;" % lit))

    def test_values(self):
        for lit, want in (("10'b0011_111010", 250), ("10'h3ea", 1002), ("8'd5", 5), ("10'D250", 250), ("11'b00010111100", 188),
                          ("12'h0bc", 188), ("188", 188), ("'b0010111100", 188), ("'h bc", 188), ("8'd300", 44), ("188.4", 188),
                          ("1.88e2", 188)):
            with self.subTest(lit=lit):
                self.assertEqual(C.literal_values("v = %s;" % lit), [want])

    def test_names_and_unknown_digits_are_not_literals(self):
        for text in ("c188", "x_188", "a188b", "10'bxx01", "'hzz", "u1 (.a(b))"):
            with self.subTest(text=text):
                self.assertEqual(C.literal_values(text), [])

    def test_a_sized_literal_is_one_value(self):
        self.assertEqual(C.literal_values("x = 10'b0011_111010; y = 10'h3ea; z = 8'd5; w = 10'D250;"), [250, 1002, 5, 250])

    def icarus_prints(self, flags, body):
        d, paths = write_files({"t.v": body})
        exe = os.path.join(d, "t.vvp")
        r = subprocess.run([IVERILOG] + flags + ["-o", exe, paths["t.v"]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-600:])
        return subprocess.run([VVP, "-n", exe], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode("utf-8", "replace")

    @unittest.skipUnless(IVERILOG and VVP, "needs iverilog (the tool image)")
    def test_icarus_keeps_a_wide_unsized_literal_only_without_the_strict_flag(self):
        # WD3's literal of 1340 hex digits (stubs/fail_unsized_packed): Icarus at plain -g2001 keeps all 5360 bits, which
        # is why the widths report counts an unsized literal at its digits' width; with -gstrict-expr-width (the gate's
        # flags from round 8) it is cut to 32 bits. N1 refuses it either way (rule 10).
        with io.open(os.path.join(GATE, "stubs", "fail_unsized_packed", "enc8b10b.v"), encoding="ascii") as f:
            lit = re.search(r"= ('h[0-9a-f]+);", f.read()).group(1)
        self.assertEqual(len(lit) - 2, 1340)
        body = "module t;\n  localparam [5359:0] TBL = %s;\n  initial begin $display(\"TOP %%0d LOW %%0d\", TBL[5359:5350], TBL[9:0]); $finish; end\nendmodule\n" % lit
        top, low = int(lit[2:5], 16) >> 2, int(lit[-3:], 16) & 1023
        with self.subTest(flags="-g2001"):
            self.assertIn("TOP %d LOW %d" % (top, low), self.icarus_prints(["-g2001"], body))
        with self.subTest(flags="the gate's (-g2001 -gstrict-expr-width)"):
            self.assertIn("TOP 0 LOW %d" % low, self.icarus_prints(C.ICARUS_FLAGS, body))

    @unittest.skipUnless(IVERILOG and VVP and shutil.which("yosys"), "needs iverilog and yosys (the tool image)")
    def test_icarus_and_yosys_differ_on_an_unsized_one_shifted_by_32(self):
        # controls/expr_widths.txt, the one counted row where the gate's flags (round 8: -gstrict-expr-width) differ from
        # Yosys: ('h0_0000_0001 << 32) != 0 is 0 in Icarus and 1 in Yosys. N1 lets it through; L3 sees such a difference
        # only where it changes a printed line (README, N1 rule 10 and "Icarus's flags").
        expr = "('h0_0000_0001 << 32) != 0"
        body = ("module t(output y);\n  localparam P = %s;\n  assign y = P;\n"
                "  initial begin #1 $display(\"P %%0d\", y); $finish; end\nendmodule\n" % expr)
        with self.subTest(tool="icarus at the gate's flags"):
            self.assertIn("P 0", self.icarus_prints(C.ICARUS_FLAGS, body))
        d, paths = write_files({"y.v": "module t(output y);\n  localparam P = %s;\n  assign y = P;\nendmodule\n" % expr})
        # the verifier WD4's finding 7: sat -prove exits 0 whether or not the proof holds; G.yosys_proves adds -verify
        with self.subTest(tool="yosys proves y is 1"):
            ok, out = G.yosys_proves(shutil.which("yosys"), paths["y.v"], "t", "y", 1)
            self.assertTrue(ok, out[-400:])
        with self.subTest(tool="yosys refuses that y is 0 (the check can fail)"):
            ok, out = G.yosys_proves(shutil.which("yosys"), paths["y.v"], "t", "y", 0)
            self.assertFalse(ok, out[-400:])

    def test_every_compile_uses_the_gate_flags(self):
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertEqual(C.ICARUS_FLAGS, ["-g2001", "-gstrict-expr-width"])     # round 8: the measured setting (controls/expr_widths.txt)
        self.assertEqual(src.count('"-g2001"'), 1)                 # only in ICARUS_FLAGS
        self.assertEqual(src.count("+ ICARUS_FLAGS +"), 2)         # the testbenches' compile (source and netlist) and L1's

    def test_the_measured_table_keeps_the_setting_that_agrees_more(self):
        with io.open(os.path.join(GATE, "controls", "expr_widths.txt"), encoding="utf-8") as f:
            text = f.read()
        m = re.search(r"of the (\d+) it lets through: plain -g2001 agrees with the netlist in (\d+), -gstrict-expr-width in (\d+)", text)
        self.assertIsNotNone(m)
        n, plain, strict = (int(x) for x in m.groups())
        self.assertGreaterEqual(n, 36)
        # brief-GD8 H2: the setting that agrees more, and the strict one if equal
        self.assertEqual(C.ICARUS_FLAGS, ["-g2001"] if plain > strict else ["-g2001", "-gstrict-expr-width"])

    def test_no_counted_row_of_the_width_table_uses_a_literal_n1_refuses(self):
        with io.open(os.path.join(GATE, "controls", "expr_widths.txt"), encoding="utf-8") as f:
            rows = [l for l in f.read().splitlines() if l.count(" | ") == 4 and not l.startswith("expression")]
        self.assertGreaterEqual(len(rows), 50)
        for l in rows:
            expr = l.split(" | ")[0].strip()
            with self.subTest(expr=expr):
                self.assertEqual(bool(C.wide_unsized_literals(expr)), "[N1 refuses it, not counted]" in l)

    def test_each_counted_row_where_the_kept_setting_differs_is_named_in_the_readme(self):
        key = "strict" if "-gstrict-expr-width" in C.ICARUS_FLAGS else "plain"
        with io.open(os.path.join(GATE, "controls", "expr_widths.txt"), encoding="utf-8") as f:
            rows = [l for l in f.read().splitlines() if l.count(" | ") == 4 and not l.startswith("expression") and "N1 refuses" not in l]
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            readme = f.read()
        readme = readme[readme.index("**Icarus's flags**"):readme.index("Rules 7, 8 and 10 come from")]    # the flags' paragraph
        differ = [l.split(" | ")[0].strip() for l in rows if key not in l.split(" | ")[4]]
        self.assertTrue(differ)
        for expr in differ:
            with self.subTest(expr=expr):
                self.assertIn("`%s`" % expr.rstrip(" ?").strip(), readme)

    @unittest.skipUnless(IVERILOG and VVP, "needs iverilog (the tool image)")
    def test_icarus_reads_each_form(self):
        cases = self.CASES + [SourceScan.FORMS[k](188 if "other" not in k else int(T.to_str(188)[::-1], 2), T.to_str(188)) for k in SourceScan.FORMS]
        body = ["module lit_tb;", "  reg [63:0] v;", "  initial begin"]
        for i, lit in enumerate(cases):
            body.append("    v = %s; $display(\"V %d %%0d\", v);" % (lit, i))
        body += ["    $finish;", "  end", "endmodule"]
        d, paths = write_files({"lit_tb.v": "\n".join(body) + "\n"})
        exe = os.path.join(d, "lit_tb.vvp")
        r = subprocess.run([IVERILOG] + C.ICARUS_FLAGS + ["-o", exe, paths["lit_tb.v"]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-600:])
        out = subprocess.run([VVP, "-n", exe], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode("utf-8", "replace")
        got = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r"^V (\d+) (\d+)", out, flags=re.M)}
        for i, lit in enumerate(cases):
            with self.subTest(lit=lit):
                self.assertEqual(C.literal_values("v = %s;" % lit), [got.get(i)])


class OutputHonesty(unittest.TestCase):
    """The parcel's modules run in the same simulation, so what a simulation prints is not trusted blindly."""

    def test_good_output_parses(self):
        text = "E 0 0 1 2 3 4\nE 0 0 2 2 3 4\nnoise\n"
        self.assertEqual(len(G.parse_prefixed(text, "E", 7, expect=2, nkey=3)), 2)

    def test_second_line_for_an_index_fails_by_name(self):
        text = "G 0 1\nG 1 2\nG 1 3\n"
        with self.assertRaises(G.SimFail) as cm:
            G.parse_prefixed(text, "G", 3, expect=3)
        self.assertIn("two 'G' lines for the index 1", str(cm.exception))

    def test_wrong_count_fails_by_name(self):
        for text, n in (("G 0 1\n", 2), ("G 0 1\nG 1 1\nG 2 1\n", 2)):
            with self.subTest(lines=text.count("\n")):
                with self.assertRaises(G.SimFail) as cm:
                    G.parse_prefixed(text, "G", 3, expect=n)
                self.assertIn("the testbench must print 2", str(cm.exception))

    def test_too_few_fields_fail_by_name(self):
        with self.assertRaises(G.SimFail):
            G.parse_prefixed("A 1 2\n", "A", 5)

    def test_too_many_fields_fail_by_name(self):
        with self.assertRaises(G.SimFail) as cm:
            G.parse_prefixed("A 1 2 3 4 5\n", "A", 5)
        self.assertIn("6 fields, not 5", str(cm.exception))

    def test_two_part_index(self):
        text = "A 0 0 1 5\nA 0 1 1 5\nA 1 0 1 5\n"
        with self.subTest(what="three distinct"):
            self.assertEqual(len(G.parse_prefixed(text, "A", 5, expect=3, nkey=2)), 3)
        with self.subTest(what="a repeat"):
            with self.assertRaises(G.SimFail):
                G.parse_prefixed(text + "A 1 0 0 0\n", "A", 5, expect=4, nkey=2)

    def test_a_display_in_a_source_fails_n1(self):
        src = {"a.v": "module m; initial $display(\"E 0 0 1 2 3 4\");\nendmodule\n"}
        self.assertEqual(SourceScan.scan(self, src)[0], "FAIL")

    def test_a_display_in_a_source_fails_n1_in_stub_mode(self):
        src = {"a.v": "module m; initial $display(\"E 0 0 1 2 3 4\");\nendmodule\n"}
        SourceScan.scan(self, src, stub=True)
        self.assertEqual(SourceScan.all[0][0], "FAIL")

    def test_finish_fails(self):
        self.assertEqual(SourceScan.scan(self, {"a.v": "module m; initial $finish;\nendmodule\n"})[0], "FAIL")

    def test_signed_passes(self):
        self.assertEqual(SourceScan.scan(self, {"a.v": "module m(input [3:0] a, output [3:0] b); assign b = $signed(a) >>> 1;\nendmodule\n"})[0], "PASS")

    def test_a_timeout_is_a_failure_that_names_the_testbench(self):
        def boom(*a, **k):
            raise subprocess.TimeoutExpired(a[0], 1)
        sims = C.Sims([], tempfile.mkdtemp(dir=_TMP), None, "iverilog", "vvp")
        with mock.patch.object(C, "tool_run", boom):
            with self.assertRaises(G.SimFail) as cm:
                sims.run("/tmp/tb_align_3.vvp")
        self.assertIn("tb_align", str(cm.exception))
        self.assertIn("did not finish in 900 s: an endless loop in the parcel's logic, or a netlist too slow to simulate (README, L3)", str(cm.exception))

    def test_a_netlist_that_times_out_is_an_l3_fail_not_a_pass_nor_a_traceback(self):
        # the lead's decision of 2026-12-10: the 900 s limit is a limit of the gate, stated as one; a correct parcel whose
        # netlist simulates too slowly fails L3, by a FAIL line that names both causes
        def run(cmd, **kw):
            if cmd[-1].endswith("_net.vvp"):
                raise subprocess.TimeoutExpired(cmd, 1)
            return subprocess.CompletedProcess(cmd, 0, b"E 0 0 1\n", None)
        sims = C.Sims([], tempfile.mkdtemp(dir=_TMP), None, "iverilog", "vvp", netlists={}, cells="cells.v")
        sims.net["/x/tb_comb_1.vvp"] = ("/x/tb_comb_1_net.vvp", "tb_comb")
        with mock.patch.object(C, "tool_run", run):
            text = sims.run("/x/tb_comb_1.vvp")           # the source's run is kept: its own check is judged as before
        self.assertEqual(text, "E 0 0 1\n")
        kept = list(C.LINES)
        try:
            out = capture(lambda: C.l3_verdict(sims, {}))
        finally:
            C.LINES[:] = kept
        self.assertTrue(out.startswith("FAIL   L3 "), out)
        self.assertIn("the netlist's run: the testbench tb_comb did not finish in 900 s: an endless loop in the parcel's logic, or a netlist too slow to simulate", out)

    def test_the_limits_are_read_from_authority_json(self):
        held = AUTH["gate_choices"]["time_limits_s"]
        self.assertEqual(C.LIMITS, {k: held[k] for k in ("simulation_s", "compile_s", "yosys_s")})
        self.assertEqual(C.load_limits(), C.LIMITS)
        # and they are read, not typed: another authority.json gives other limits (a break that types them is caught)
        d = tempfile.mkdtemp(dir=_TMP)
        other = json.loads(json.dumps(AUTH))
        other["gate_choices"]["time_limits_s"].update({"simulation_s": 11, "compile_s": 12, "yosys_s": 13})
        with io.open(os.path.join(d, "authority.json"), "w", encoding="utf-8") as f:
            json.dump(other, f)
        self.assertEqual(C.load_limits(os.path.join(d, "authority.json")), {"simulation_s": 11, "compile_s": 12, "yosys_s": 13})
        self.assertIn("too slow", held["why"])
        self.assertIn("15 times room", held["why"])               # WD7's measurement, beside GD7's 19 times
        self.assertIn("19 times room", held["why"])

    def test_each_limit_is_the_one_used(self):
        # brief-GD8 H5: the code reads the limits, it does not type them
        seen = []

        def run(cmd, **kw):
            seen.append((os.path.basename(cmd[0]), kw.get("timeout")))
            raise subprocess.TimeoutExpired(cmd, kw.get("timeout") or 1)
        d, paths = write_files(FIVE)
        kept = list(C.LINES)
        try:
            with mock.patch.dict(C.LIMITS, {"simulation_s": 7, "compile_s": 8, "yosys_s": 9}), mock.patch.object(C, "tool_run", run):
                sims = C.Sims([], d, None, "iverilog", "vvp")
                with self.subTest(what="a compile"):
                    self.assertIn("did not finish in 8 s", sims.compile(os.path.join(d, "x.vvp"), "tb_comb", {}, []))
                with self.subTest(what="a simulation"):
                    with self.assertRaises(G.SimFail) as cm:
                        sims.run(os.path.join(d, "tb_comb_1.vvp"))
                    self.assertIn("did not finish in 7 s", str(cm.exception))
                out = capture(lambda: C.language_checks(paths, C.modules_in(paths), {"iverilog": "iverilog", "yosys": "yosys"}, AUTH, d, d, False))
        finally:
            C.LINES[:] = kept
        with self.subTest(what="L1's compile"):
            self.assertRegex(out, r"FAIL   L1 .*the compile did not finish in 8 s")
        with self.subTest(what="Yosys"):
            self.assertRegex(out, r"FAIL   L2 .*yosys did not finish in 9 s")
        self.assertEqual(sorted(set(seen)), [("iverilog", 8), ("vvp", 7), ("yosys", 9)])


class StubMode(unittest.TestCase):
    def test_only_stub_directories(self):
        stubs = os.path.join(ROOT, "rtl", "gate", "stubs")
        for dirs, want in (([os.path.join(stubs, "pass"), os.path.join(stubs, "fail_latch")], True),
                           ([], False),
                           ([os.path.join(ROOT, "rtl")], False),
                           ([os.path.join(stubs, "pass"), os.path.join(ROOT, "rtl")], False),
                           ([os.path.join(stubs, "..", "..", "..", "rtl")], False),
                           ([stubs + "x"], False)):
            with self.subTest(dirs=[os.path.relpath(d, ROOT) for d in dirs]):
                self.assertEqual(C.stub_dirs_ok(dirs), want)

    def test_main_refuses(self):
        for argv in (["--stub"], ["--stub", "--rtl", "rtl"]):
            with self.subTest(argv=argv):
                err = io.StringIO()
                with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
                    C.main(argv)
                self.assertIn("lead's stubs", err.getvalue())


class PassLines(unittest.TestCase):
    def test_one_source_the_targets(self):
        t = {"pass_lines": {"D": {"codes": 268, "comma_lock_words": 6}}}
        v, note = C.pass_line(t, "comma_lock_words")
        self.assertEqual(v, 6)
        self.assertIn("spec/targets.json", note)
        self.assertNotIn("proposed", note)
        with self.assertRaises(C.PassLineMissing):
            C.pass_line(t, "prbs_sync_words")
        self.assertNotIn("proposed_pass_lines", AUTH)

    def test_the_lines_the_gate_reads(self):
        self.assertEqual(set(C.PASS_LINES), {"codes", "disparities", "comma_lock_words", "prbs_sync_words", "max_run_length", "max_running_sum"})

    def test_all_present_passes_silently(self):
        full = dict({n: 1 for n in C.PASS_LINES}, rests_on={n: "a reason" for n in C.PASS_LINES})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertTrue(C.check_pass_lines({"pass_lines": {"D": full}}))
        self.assertEqual(out.getvalue(), "")

    def test_a_missing_line_stops_the_gate_by_name(self):
        full = dict({n: 1 for n in C.PASS_LINES}, rests_on={n: "a reason" for n in C.PASS_LINES})
        for name in C.PASS_LINES:
            with self.subTest(line=name):
                held = dict(full)
                del held[name]
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertFalse(C.check_pass_lines({"pass_lines": {"D": held}}))
                self.assertIn("FAIL", out.getvalue())
                self.assertIn(name, out.getvalue())

    def test_a_line_that_is_a_string_stops_the_gate(self):
        held = dict({n: 1 for n in C.PASS_LINES}, rests_on={n: "a reason" for n in C.PASS_LINES})
        held["max_run_length"] = "5"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(C.check_pass_lines({"pass_lines": {"D": held}}))

    def test_a_line_that_is_a_boolean_stops_the_gate(self):
        for name in C.PASS_LINES:
            with self.subTest(line=name):
                held = dict({n: 1 for n in C.PASS_LINES}, rests_on={n: "a reason" for n in C.PASS_LINES})
                held[name] = True
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertFalse(C.check_pass_lines({"pass_lines": {"D": held}}))

    def test_no_lines_at_all_stops_the_gate(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(C.check_pass_lines({}))

    def test_the_real_targets_hold_the_six(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(C.check_pass_lines(TARGETS))

    def test_no_bounds_constant_in_main(self):
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertNotIn("(5, 3)", src)


class SourceBytes(unittest.TestCase):
    """The rules of N1 on the bytes of made-up sources: every bypass by name."""
    ALLOWED = {"$signed", "$unsigned"}
    STUBALLOWED = {"$signed", "$unsigned", "$readmemb", "$readmemh"}

    def finds(self, text, stub=False, raw=None):
        data = raw if raw is not None else text.encode("ascii")
        return G.scan_source_bytes(data, stub, self.STUBALLOWED if stub else self.ALLOWED)[0]

    def old_reading(self, src):
        """What the scan before this one saw: block comments out first, then line comments, strings not read."""
        return re.sub(r"//[^\n]*", " ", re.sub(r"/\*.*?\*/", " ", src, flags=re.S))

    def test_clean(self):
        src = ("`timescale 1ns/1ps\nmodule m(input [3:0] a, output [3:0] b);\n  sub u (.x(a), .y(b));\n"
               "  wire [3:0] c = $signed(a) >>> 1;  // a. remark\n  localparam R = 1.5;\nendmodule\n")
        self.assertEqual(self.finds(src), [])

    def test_line_comment_that_opens_a_block_comment(self):
        src = "module m;\n// /*\ninitial begin $display(1); $finish; end\n// */\nendmodule\n"
        f = self.finds(src)
        self.assertTrue(any("$display" in x for x in f) and any("$finish" in x for x in f), f)
        self.assertNotIn("$display", self.old_reading(src))       # the old scan saw nothing

    def test_string_of_two_slashes(self):
        src = 'module m;\nwire [15:0] s = "//"; initial begin $display(1); $finish; end\nendmodule\n'
        f = self.finds(src)
        self.assertTrue(any("double quote" in x for x in f) and any("$display" in x for x in f), f)
        self.assertNotIn("$display", self.old_reading(src))

    def test_a_dollar_must_begin_an_allowed_name_and_end_it(self):
        for bad in ("wire a = $signedx(b);", "wire a = $sign(b);", "wire a = x$signed(b);", "wire a = $unsigned$(b);", "initial $readmemb(x, t);", "wire a = $signed_(b);"):
            with self.subTest(text=bad):
                self.assertTrue(self.finds(bad + "\n"), bad)
        with self.subTest(text="$unsigned"):
            self.assertEqual(self.finds("wire a = $unsigned(b);\n"), [])

    def test_a_dollar_in_a_comment_fails(self):
        for text in ("// $display\n", "/* $finish */\n"):
            with self.subTest(text=text):
                self.assertTrue(self.finds(text))

    def test_backtick(self):
        for bad in ("`define A 1", "`include x.v", "`ifdef A", "`timescalex 1ns/1ps", "`", "// `define in a comment"):
            with self.subTest(text=bad):
                self.assertTrue(self.finds(bad + "\n"), bad)
        for ok in ("`default_nettype none", "`timescale 1ns/1ps"):
            with self.subTest(text=ok):
                self.assertEqual(self.finds(ok + "\n"), [])

    def test_double_quote_anywhere(self):
        for text in ('// a " mark\n', 'reg [7:0] s = "a";\n'):
            with self.subTest(text=text):
                self.assertTrue(self.finds(text))

    def test_a_stub_may_read_the_table_by_a_plain_path_and_nothing_else_in_quotes(self):
        ok = 'initial $readmemb("third_party/8b10b/8b10b_a.mem", t);\n'
        with self.subTest(what="a stub's plain path"):
            self.assertEqual(self.finds(ok, stub=True), [])
        with self.subTest(what="not outside stub mode"):
            self.assertTrue(self.finds(ok, stub=False))
        for bad in ('initial $readmemb("a//b", t);\n', 'initial $readmemb("a/*b", t); // */\n', 'initial $readmemb("a", t); wire [7:0] s = "b";\n'):
            with self.subTest(text=bad):
                self.assertTrue(self.finds(bad, stub=True))

    def test_bytes_that_are_not_text(self):
        for b in (b"\x00", b"\r", b"\x0c", b"\x0b", b"\xe2\x80\x8b", b"\x7f"):
            with self.subTest(byte=b):
                self.assertTrue(self.finds("", raw=b"module m; " + b + b" endmodule\n"), b)
        with self.subTest(byte="tab"):
            self.assertEqual(self.finds("", raw=b"module m;\tendmodule\n"), [])

    def test_dot_reaches_up(self):
        for bad in ("always @(a) tb_x.count <= 0;", "wire w = tb.e.code;", "initial force tb_comb.code = 1;", "wire a = x .y;",
                    "wire a = top.u.t(1);", "foo(tb.x);", "wire a = b1.c;", "wire q = 'h1.2;", "foo(a), tb .t(1);"):
            with self.subTest(text=bad):
                self.assertTrue(self.finds(bad + "\n"), bad)

    def test_dot_in_ports_and_numbers(self):
        for ok in ("sub u (.x(a), .y(b));", "sub #(.W(10)) u (\n  .x(a),\n  .y(b)\n);", "localparam R = 1.5;",
                   "localparam R = 12_3.4_5;", "sub u ( .x (a) );"):
            with self.subTest(text=ok):
                self.assertEqual(self.finds(ok + "\n"), [], ok)

    def test_a_dot_in_a_comment_does_not_fail(self):
        self.assertEqual(self.finds("// e.g. this\n/* a.b */ wire a;\n"), [])

    def test_a_dot_hidden_by_the_comment_trick_is_seen(self):
        self.assertTrue(self.finds("// /*\nwire a = tb.x;\n// */\n"))

    def test_comments_are_read_left_to_right(self):
        with self.subTest(what="a line comment that opens a block comment"):
            self.assertIn("tb.x", G.strip_comments("wire a; // /*\nwire b = tb.x;\n// */\n"))
        with self.subTest(what="comments removed"):
            self.assertNotIn("tb.x", G.strip_comments("/* tb.x */ wire a; // tb.y"))

    def test_an_escaped_identifier_hides_a_block_from_the_stripper(self):
        # the compiler reads \x/* as a name (up to the white space); the stripper reads /* as a comment
        src = "module hidden (input wire a, output wire y);\n  wire \\x/* ;\n  assign y = tb.secret;\n  // */\nendmodule\n"
        self.assertNotIn("tb.secret", G.strip_comments(src))
        f = self.finds(src)
        self.assertTrue(any("escaped identifier" in x for x in f), f)
        # the dot rule, which works on the stripped text, saw nothing: the backslash rule is what catches it
        self.assertFalse(any("dot" in x for x in f), f)

    def test_a_backslash_anywhere_fails(self):
        for bad in ("wire \\a ;", "// a \\ in a comment", "/* \\ */ wire a;", "wire a; \\\n"):
            with self.subTest(text=bad):
                self.assertTrue(any("backslash" in x for x in self.finds(bad + "\n")), bad)


class TheRule(unittest.TestCase):
    """The lead's rule (a)(b)(c): the thing under test must not be able to speak in the gate's voice."""
    EVIL = "x\nPASS   N1        forged\rPASS   E1  forged\x0cGATE D: PASSED\x0bPASS PASS\u0085GATE D: PASSED"

    def lines_of(self, text):
        return text.splitlines()

    def own_only(self, text):
        """No line, split the way splitlines splits, starts with PASS or GATE D except the gate's own."""
        bad = [l for l in self.lines_of(text) if l.startswith(("PASS", "GATE D:")) and "forged" in l]
        stray = [l for l in self.lines_of(text) if l.startswith("GATE D: PASSED")]
        return bad, stray

    def capture(self, fn):
        return capture(fn)

    # ---- (b) ----
    def test_esc_leaves_no_line_break(self):
        e = C.esc(self.EVIL)
        self.assertEqual(len(e.splitlines()), 1)
        for ch in ("\n", "\r", "\x0c"):
            with self.subTest(ch=ch):
                self.assertNotIn(ch, e)

    def test_emit_and_say_hold_a_text_with_breaks_to_one_line(self):
        text = self.capture(lambda: C.say("FAIL", "X1", "a name " + self.EVIL))
        self.assertEqual(len(text.splitlines()), 1)
        self.assertTrue(text.startswith("FAIL"))
        bad, stray = self.own_only(text)
        self.assertEqual((bad, stray), ([], []))

    def test_the_mark_and_id_are_escaped_too(self):
        text = self.capture(lambda: C.say("FAIL\nPASS", "X\rPASS", "t"))
        self.assertEqual(len(text.splitlines()), 1)

    def test_a_line_is_bounded(self):
        text = self.capture(lambda: C.emit("x" * 5000))
        self.assertLess(len(text), C.MAX_LINE + 10)

    def test_a_parcel_file_name_cannot_make_a_line_in_the_source_scan(self):
        d = tempfile.mkdtemp(dir=_TMP)
        p = os.path.join(d, "a.v")
        with io.open(p, "w", newline="\n") as f:
            f.write("module m; initial $display(1); endmodule\n")
        evil_name = "q" + self.EVIL + ".v"
        text = self.capture(lambda: C.source_scan({evil_name: p}, TABLE, AUTH, False))
        self.assertTrue(text.startswith("FAIL"))
        lines = text.splitlines()
        self.assertEqual(len(lines), 3)                     # N1, its notes and its widths report, which names the file too
        self.assertTrue(lines[1].startswith("report N1 notes"))
        self.assertTrue(lines[2].startswith("report N1 widths"))
        self.assertEqual(self.own_only(text), ([], []))

    def test_compiler_text_is_shown_line_by_line_with_a_mark(self):
        t = C.shown("one\r\nPASS forged\x0cGATE D: PASSED\nsecond line\nthird\nfourth\n")
        self.assertEqual(len(t.splitlines()), 1)
        self.assertIn("> one", t)
        self.assertIn("(and 2 more lines)", t)
        self.assertNotIn("\n", t)
        self.assertNotIn("\x0c", t)

    def test_a_simulations_forged_row_text_cannot_end_the_output(self):
        # a malformed line of a simulation's output comes back inside a message
        with self.assertRaises(G.SimFail) as cm:
            G.parse_prefixed("E 1 2\nPASS forged\n", "E", 7)
        text = self.capture(lambda: C.say("FAIL", "E1", str(cm.exception) + self.EVIL))
        self.assertEqual(len(text.splitlines()), 1)

    def test_a_stop_goes_to_stderr_escaped(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            C.stop("no such directory: " + self.EVIL)
        self.assertEqual(len(err.getvalue().splitlines()), 1)

    def test_a_bad_option_goes_through_it_too(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            C.main(["--only", "T\nPASS forged"])
        self.assertEqual(len(err.getvalue().splitlines()), 1)

    def test_the_verdict_comes_only_from_emit(self):
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            src = f.read()
        with self.subTest(what="no print"):
            self.assertEqual(re.findall(r"^\s*print\(", src, flags=re.M), [])
        with self.subTest(what="one write to each stream"):
            self.assertEqual(re.findall(r"(?<!\w)sys\.stdout\.write|(?<!\w)sys\.stderr\.write", src), ["sys.stdout.write", "sys.stderr.write"])
        with self.subTest(what="and the G3 line, before the gate imports anything (round 10), its path escaped by ascii()"):
            self.assertEqual(re.findall(r"\w*sys\.std\w+\.write\([^\n]*", src)[0][:52], '_sys.stdout.write("FAIL   G3        the import path ')
            self.assertEqual(len(re.findall(r"_sys\.std\w+\.write", src)), 1)
            self.assertIn("ascii(_wrong[0])[:300]", src)

    # ---- (c) ----
    @unittest.skipUnless(sys.platform.startswith("linux"), "the closing is Linux's")
    def test_proc_fd_is_closed_to_a_child(self):
        script = (
            "import os, subprocess, sys\n"
            "sys.path.insert(0, %r)\n"
            "import check as C\n"
            "def try_open():\n"
            "    r = subprocess.run([sys.executable, '-I', '-B', '-c', 'import sys\\ntry:\\n    open(\"/proc/%%s/fd/1\" %% sys.argv[1], \"w\").close()\\n    print(\"OPENED\")\\nexcept PermissionError:\\n    print(\"PERMISSION\")', str(os.getpid())], stdout=subprocess.PIPE)\n"
            "    return r.stdout.decode().strip()\n"
            "before = try_open()\n"
            "ok, text = C.close_process()\n"
            "after = try_open()\n"
            "print(before, ok, after)\n" % GATE)
        r = subprocess.run([sys.executable, "-I", "-B", "-c", script], stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=tempfile.mkdtemp(dir=_TMP))
        out = r.stdout.decode().split()
        self.assertEqual(out[1:], ["True", "PERMISSION"], (out, r.stderr.decode()[-300:]))
        # when the process could be reached before, the closing is what shuts it; as root without the capability it is not
        # reachable-before in some environments, and then the test of the second word still holds
        self.assertIn(out[0], ("OPENED", "PERMISSION"))

    def test_close_process_text_outside_linux(self):
        with mock.patch.object(sys, "platform", "win32"):
            ok, text = C.close_process()
        self.assertTrue(ok)
        self.assertIn("nothing is closed", text)

    def test_the_gate_stops_if_it_cannot_close(self):
        with mock.patch.object(C, "close_process", lambda: (False, "prctl returned -1")):
            text = self.capture(lambda: self.assertEqual(C.main(["--only", "T"]), 1))
        self.assertTrue(text.rstrip().endswith("GATE D: NOT PASSED"))
        self.assertNotIn("PASS   ", text)

    # ---- (a) ----
    def test_what_the_gate_rests_on_is_read_before_and_not_after(self):
        d = tempfile.mkdtemp(dir=_TMP)
        p = os.path.join(d, "x.json")
        with io.open(p, "w") as f:
            f.write('{"a": 1}')
        C.CACHE.clear()
        C.FROZEN[0] = False
        try:
            C.read_json(p)
            C.FROZEN[0] = True
            with io.open(p, "w") as f:
                f.write('{"a": 2}')
            with self.subTest(what="served from memory"):
                self.assertEqual(C.read_json(p), {"a": 1})                       # the file was rewritten, the gate did not notice
            with self.subTest(what="nothing new once frozen"):
                with self.assertRaises(RuntimeError):
                    C.read_json(os.path.join(d, "never_read.json"))                # nothing new is read from disk once frozen
        finally:
            C.FROZEN[0] = False
            C.CACHE.clear()

    def test_a_stub_that_rewrites_the_files_the_gate_reads_changes_nothing_it_prints(self):
        def kept(name):
            with io.open(os.path.join(GATE, "controls", name + ".txt"), encoding="utf-8") as f:
                # N1 refuses the rewriting stub, so its L3 is "not run" (the lead's decision of 2026-12-10): L3's line is
                # left out with N1's; every other line must be the passing stub's
                return [l for l in f.read().splitlines() if "N1" not in l and "passed," not in l and "GATE D" not in l and "rtl:" not in l
                        and not re.match(r"^(PASS|not run) +L3 ", l)]
        a, b = kept("pass_stub"), kept("fail_rewrites_files")
        self.assertTrue(len(a) > 60)
        self.assertEqual(a, b)
        with io.open(os.path.join(GATE, "stubs", "fail_rewrites_files", "enc8b10b.v"), encoding="utf-8") as f:
            src = f.read()
        for name in ("authority.json", "targets.json", "rates.json", "5g0.json"):
            with self.subTest(file=name):
                self.assertIn(name, src)

    def test_a_changed_testbench_or_source_is_found_after_a_run(self):
        d = tempfile.mkdtemp(dir=_TMP)
        p = os.path.join(d, "tb_x.v")
        with io.open(p, "w") as f:
            f.write("module x; endmodule\n")
        C.GUARD.clear()
        try:
            C.guard([p])
            with self.subTest(what="unchanged"):
                self.assertEqual(C.guard_changed(), [])
            with io.open(p, "w") as f:
                f.write("module x; initial $finish; endmodule\n")
            with self.subTest(what="changed"):
                self.assertEqual(C.guard_changed(), ["tb_x.v"])
            with self.subTest(what="a run fails on it"):
                # what this holds: when a simulation returns, a guarded file that changed meanwhile fails the run. Round 7
                # used sys.executable as vvp (it exits at once on "-n"); GD8 H11: a stand-in that returns at once, by name
                sims = C.Sims([], d, None, "iverilog", "vvp")
                with mock.patch.object(C, "tool_run", lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, b"", None)):
                    with self.assertRaises(G.SimFail) as cm:
                        sims.run(os.path.join(d, "none.vvp"))
                self.assertIn("changed while the simulation ran", str(cm.exception))
        finally:
            C.GUARD.clear()


def fake_tools(yosys=(0, "")):
    """A stand-in for subprocess.run: iverilog and vvp succeed silently, -V gives the pinned versions, yosys gives
    (exit code, output)."""
    def run(cmd, **kw):
        exe = os.path.basename(cmd[0])
        if cmd[1:] == ["-V"]:
            rc, out = 0, {"iverilog": "Icarus Verilog version 14.0 (devel) (test)", "yosys": "Yosys 0.71 (test)"}.get(exe, "")
        elif exe == "yosys":
            rc, out = yosys
        else:
            rc, out = 0, ""
        return subprocess.CompletedProcess(cmd, rc, out.encode("utf-8"), None)
    return run


FIVE = {m + ".v": "module %s; endmodule\n" % m for m in C.REQUIRED}


class Language(unittest.TestCase):
    def test_modules_are_found_without_the_comments(self):
        d, paths = write_files({"a.v": "// module fake;\n/* module also_fake; */\nmodule real_one(input a);\nendmodule\n"})
        self.assertEqual(sorted(C.modules_in(paths)), ["real_one"])

    def test_a_macromodule_is_found(self):
        d, paths = write_files({"a.v": "macromodule enc8b10b (input a, output y);\n  assign y = a;\nendmodule\n"})
        self.assertEqual(sorted(C.modules_in(paths)), ["enc8b10b"])

    def test_a_module_after_other_text_on_its_line_is_found(self):
        d, paths = write_files({"a.v": "module m1 (input a, output y); assign y = a; endmodule module m2 (input a, output y); assign y = ~a; endmodule\n"})
        self.assertEqual(sorted(C.modules_in(paths)), ["m1", "m2"])

    def test_names_that_hold_the_word_are_not_modules(self):
        d, paths = write_files({"a.v": "module m (input a, output y);\n  wire my_module = a;\n  wire module_x = a;\n  assign y = my_module;\nendmodule\n"})
        self.assertEqual(sorted(C.modules_in(paths)), ["m"])

    @unittest.skipUnless(IVERILOG, "needs iverilog (the tool image)")
    def test_icarus_reads_the_module_forms_the_scan_reads(self):
        d, paths = write_files({
            "macro.v": "macromodule mm (input a, output y);\n  assign y = a;\nendmodule\n",
            "inline.v": "module m1 (input a, output y); assign y = a; endmodule module m2 (input a, output y); assign y = ~a; endmodule\n"})
        for name, tops in (("macro.v", ["mm"]), ("inline.v", ["m1", "m2"])):
            with self.subTest(file=name, what="the scan"):
                self.assertEqual(sorted(C.modules_in({name: paths[name]})), tops)
            for top in tops:
                with self.subTest(file=name, top=top, what="Icarus elaborates it as a top"):
                    r = subprocess.run([IVERILOG, "-g2001", "-t", "null", "-s", top, paths[name]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                    self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-400:])

    def l2(self, yosys):
        d, paths = write_files(FIVE)
        mods = C.modules_in(paths)
        before = len(C.LINES)
        with mock.patch.object(C, "tool_run", fake_tools(yosys)):
            text = capture(lambda: C.language_checks(paths, mods, {"iverilog": "iverilog", "yosys": "yosys"}, AUTH, d, d, False))
        marks = [(m, c) for m, c in C.LINES[before:] if c == "L2"]
        return marks, text

    def test_l2_passes_a_clean_yosys_run(self):
        marks, text = self.l2((0, "End of script.\n"))
        self.assertEqual(marks, [("PASS", "L2")], text)

    def test_l2_fails_a_yosys_syntax_error(self):
        marks, text = self.l2((1, "ERROR: syntax error, unexpected '.'\n"))
        self.assertEqual(marks, [("FAIL", "L2")], text)
        self.assertIn("syntax error", text)

    def test_l2_fails_a_logic_loop(self):
        # what Yosys 0.71 printed for WD's stub with a combinational loop (WD-report.md, finding 2)
        marks, text = self.l2((1, "Warning: found logic loop in module prbs_gen:\nERROR: Found 1 problems in 'check -assert'.\n"))
        self.assertEqual(marks, [("FAIL", "L2")], text)
        self.assertIn("check -assert", text)

    def test_l2_fails_any_other_exit(self):
        marks, text = self.l2((1, "no message\n"))
        self.assertEqual(marks, [("FAIL", "L2")], text)
        self.assertIn("exit 1", text)

    def test_l2_fails_a_latch_message_even_with_exit_0(self):
        marks, text = self.l2((0, "Latch inferred for signal `\\dec8b10b.\\rd_next' from process `\\dec8b10b.$proc$x'\n"))
        self.assertEqual(marks, [("FAIL", "L2")], text)
        self.assertIn("latch inferred for", text)

    def test_l2_flattens_before_check(self):
        # check -assert looks inside one module at a time: a loop through a helper module is seen only on the flattened
        # design (WD2-report.md, finding 7; stubs/fail_loop_through_helper)
        scripts = []
        inner = fake_tools((0, "End of script.\n"))

        def run(cmd, **kw):
            if os.path.basename(cmd[0]) == "yosys" and cmd[1:2] == ["-p"]:
                scripts.append(cmd[2])
            return inner(cmd, **kw)
        d, paths = write_files(FIVE)
        with mock.patch.object(C, "tool_run", run):
            capture(lambda: C.language_checks(paths, C.modules_in(paths), {"iverilog": "iverilog", "yosys": "yosys"}, AUTH, d, d, False))
        self.assertTrue(scripts)
        for i, s in enumerate(scripts):
            with self.subTest(configuration=i):             # the script holds a temporary path: not a stable name
                steps = [x.strip().split(" ")[0] for x in s.split(";")]
                self.assertIn("flatten", steps)
                self.assertLess(steps.index("hierarchy"), steps.index("flatten"))
                self.assertLess(steps.index("flatten"), steps.index("check"))

    def test_only_l_runs_the_language_checks(self):
        d, paths = write_files(FIVE)
        C.CACHE.clear()
        C.GUARD.clear()
        C.FROZEN[0] = False
        kept_lines = list(C.LINES)          # main counts the lines said in its process; other tests have said some
        del C.LINES[:]
        try:
            with mock.patch.object(C, "close_process", lambda: (True, "not closed: a test")), \
                    mock.patch.object(C.shutil, "which", lambda n: n), \
                    mock.patch.object(C.T, "table_bounds", lambda table: bounds()), \
                    mock.patch.object(C, "tool_run", fake_tools()):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = C.main(["--only", "L", "--rtl", d])
        finally:
            C.FROZEN[0] = False
            C.CACHE.clear()
            C.GUARD.clear()
            C.LINES[:] = kept_lines + C.LINES
        text = out.getvalue()
        self.assertEqual(rc, 1)
        for cid in ("L0", "L1", "L2"):
            with self.subTest(check=cid):
                self.assertTrue(re.search(r"^PASS +%s " % cid, text, flags=re.M), text[-1500:])
        with self.subTest(what="no other failure"):
            self.assertNotIn("FAIL", text)
        with self.subTest(what="no verdict for a part run"):
            self.assertEqual(text.rstrip().splitlines()[-1], "GATE D: part run (L), no pass given", text[-800:])


class Round8(unittest.TestCase):
    """brief-GD8 H1, H3, H6, H7, H10: each holds a decision, and each has a break of tests/mutate.py it catches."""

    def scan_one(self, src):
        return SourceScan.scan(self, {"a.v": src})

    # ---- H1 ----
    def test_the_widths_report_holds_an_unsized_literal_at_its_value(self):
        # WD4's B1: the widths report counts an unsized literal at its value's bits when they pass 32, in every base
        for lit, want in (("'d%d" % 2 ** 40, 41), ("%d" % 2 ** 40, 41), ("'h1_0000_0000", 33), ("'d5", 32), ("'b%s" % ("1" * 40), 40)):
            with self.subTest(lit=lit):
                got = [w for _, _, w in C.literals(" %s;" % lit)]
                self.assertEqual(got, [want])

    def test_rule_10_refuses_an_unsized_literal_from_2_31(self):
        cases = [("'h7FFF_FFFF", "PASS"), ("2147483647", "PASS"), ("'sd2147483647", "PASS"), ("'o17777777777", "PASS"),
                 ("'b" + "1" * 31, "PASS"), ("32'hFFFF_FFFF", "PASS"), ("33'h1_0000_0000", "PASS"),
                 ("'h0000_0000_7FFF_FFFF", "PASS"), ("'hx", "PASS"), ("'dx", "PASS"),
                 ("'h8000_0000", "FAIL"), ("'sh8000_0000", "FAIL"), ("'hFFFF_FFFF", "FAIL"), ("'d4294967295", "FAIL"),
                 ("4294967295", "FAIL"), ("2147483648", "FAIL"), ("'o37777777777", "FAIL"), ("'o20000000000", "FAIL"),
                 ("'b" + "1" * 32, "FAIL"), ("'sb1" + "0" * 31, "FAIL"), ("'hxxxx_xxxx", "FAIL")]
        for lit, want in cases:
            with self.subTest(lit=lit):
                self.assertEqual(self.scan_one("module m; localparam [63:0] P = %s; endmodule\n" % lit)[0], want, SourceScan.text[:300])

    def test_the_kept_literal_table_bears_out_the_edge(self):
        with io.open(os.path.join(GATE, "controls", "literal_forms.txt"), encoding="utf-8") as f:
            rows = [re.match(r"^(2\^\S+)\s+(\S+)\s+\|\s*(.*?)\s*\|\s*(.*?)\s*$", l) for l in f.read().splitlines()]
        rows = [m.groups() for m in rows if m]
        self.assertEqual(len(rows), 36)
        for v, lit, plain, strict in rows:
            with self.subTest(lit=lit):
                self.assertEqual(bool(C.wide_unsized_literals(lit)), v != "2^31-1")       # N1 refuses all but 2^31-1
                if v == "2^31-1":
                    self.assertEqual((plain, strict), ("-", "-"))                       # which reads the same everywhere
        self.assertTrue(any(s != "-" for v, l, p, s in rows if v == "2^31"))          # and 2^31 does not

    def test_the_saturating_checker_stub_fails_n1_by_rule_10_only(self):
        with io.open(os.path.join(GATE, "stubs", "fail_saturate_unsized", "prbs_chk.v"), encoding="ascii") as f:
            src = f.read()
        lines = SourceScan.scan_all(self, {"prbs_chk.v": src})
        self.assertEqual([x for x in lines if x[1] == "N1"], [("FAIL", "N1")])
        n1 = [l for l in SourceScan.text.splitlines() if l.startswith("FAIL   N1")][0]
        self.assertIn("the unsized literal 'hFFFF_FFFF needs 32 bits: give it a size", n1)
        self.assertEqual(n1.count("give it a size"), 1)

    def test_the_text_says_l3_sees_a_tool_difference_only_on_a_printed_line(self):
        for name in ("README.md", "check.py"):
            with io.open(os.path.join(GATE, name), encoding="utf-8") as f:
                text = re.sub(r"\s+#?\s*", " ", f.read())
            with self.subTest(file=name):
                self.assertIn("only where it changes a line the testbenches print on the gate's vectors", text)
                self.assertNotIn("an expression the parcel's output differs between the source and the netlist, and L3 fails it", text)

    def readme(self):
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            return re.sub(r"\s+", " ", f.read())

    def test_an_output_not_judged_must_still_be_0_or_1_and_agree(self):
        # brief-GD8 H4: the README says one thing of such outputs, the stricter, in each place
        text = self.readme()
        self.assertIn("This holds for an output whose value is not judged too", text)
        self.assertEqual(text.count("must be 0 or 1 and the same in both runs (L3)"), 1)
        self.assertEqual(text.count("must still be 0 or 1 and the same in both runs (L3)"), 1)
        self.assertIn("each must still be 0 or 1 and the same in both runs, L3", text)
        self.assertNotIn("are not looked at", text)
        self.assertNotIn("is not looked at", text)

    def test_the_limits_round_8_states(self):
        # brief-GD8 H9 and H10: each limit in a sentence of its own
        text = self.readme()
        for sentence in ("The cell models carry an unknown further than the source does.",
                         "This errs toward a FAIL, never a pass",
                         "The encoder and decoder sweeps never give an x or z input.",
                         "One clock and one reset.",
                         "L3 sees a difference between the tools only where it changes a printed line on the gate's vectors.",
                         "The compile limit.",
                         "P2 holds it in the error-free run only",
                         "Names the gate keeps:"):
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, text)
        self.assertNotIn("so the gate cannot see a fall", text)

    # ---- H3: the guards of L3 that WD7's breaks B3, B5, B6, B8, B9, B10 and B11 took out ----
    def test_b3_a_difference_on_a_monitor_line_fails(self):
        a = "Q 0 7f 00000000 0\nQ 1 3f 00000000 1\n"
        b = "Q 0 7f 00000000 0\nQ 1 3f 00000000 0\n"
        out = G.compare_runs(a, b, "tb_prbs W=10 ORDER=7", C.TB_NAMES["tb_prbs"])
        self.assertTrue(any("differ first at 'Q 1'" in x for x in out), out)
        for tb, names in C.TB_NAMES.items():
            for letter in names:
                with self.subTest(tb=tb, letter=letter):
                    self.assertIn(letter, G.L3_LETTERS)

    def test_b5_the_aligner_gets_the_netlist_of_its_own_width(self):
        d = tempfile.mkdtemp(dir=_TMP)
        nl = {}
        for w in (10, 20, 40):
            p = os.path.join(d, "a%d.v" % w)
            with io.open(p, "w") as f:
                f.write("W%d" % w)
            nl[C.config_tag("comma_align", {"W": w})] = ("ok", p)
        seen = []
        sims = C.Sims([], d, None, "iverilog", "vvp", netlists=nl, cells="/cells.v")
        with mock.patch.object(G, "netlist_with_parameters", lambda text, top, p: seen.append((text, dict(p))) or text), \
                mock.patch.object(C.Sims, "compile", lambda *a: None):
            for w in (10, 20, 40):
                sims.build_netlist("tb_align", {"W": w})
        self.assertEqual(seen, [("W10", {"W": 10}), ("W20", {"W": 20}), ("W40", {"W": 40})])

    def test_b6_b10_a_netlist_not_written_is_an_l3_failure(self):
        for what, nl in (("not in the list", {C.config_tag("dec8b10b", {}): ("ok", "/x.v")}),
                         ("missing", {C.config_tag("enc8b10b", {}): ("missing", "the run did not reach the netlist"),
                                      C.config_tag("dec8b10b", {}): ("ok", "/x.v")})):
            with self.subTest(netlist=what):
                sims = C.Sims([], tempfile.mkdtemp(dir=_TMP), None, "iverilog", "vvp", netlists=nl, cells="/cells.v")
                exe, tag = sims.build_netlist("tb_comb", {})
                self.assertIsNone(exe)
                self.assertTrue(any("no netlist of enc8b10b was written" in x for x in sims.l3), sims.l3)

    def test_b8_a_yosys_datdir_with_no_simcells_is_refused(self):
        d = tempfile.mkdtemp(dir=_TMP)
        with mock.patch.object(C, "tool_run", lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, (d + "\n").encode("utf-8"), None)):
            path, why = C.cell_models("yosys-config")
        self.assertIsNone(path)
        self.assertIn("holds no simcells.v", why)

    def test_b9_a_decimal_ten_bit_literal_of_x_digits_stands_for_every_word(self):
        self.assertEqual(C.wildcard_literals("module m; wire [9:0] a = 10'dx; endmodule"), [(0, 0, "10'dx")])
        SourceScan.scan(self, {"a.v": "module m(input [9:0] x, output reg y); always @* casez (x) 10'd?: y = 1'b1; default: y = 1'b0; endcase endmodule\n"})
        self.assertEqual(SourceScan.counts(SourceScan)[0], 1)

    def test_b11_each_monitor_is_compiled_with_its_testbench(self):
        self.assertEqual(C.MONITORS, {"tb_chain": "mon_chain", "tb_prbs": "mon_prbs"})
        for tb, mon in (("tb_chain", "mon_chain"), ("tb_prbs", "mon_prbs")):
            cmds = []
            with mock.patch.object(C, "tool_run", lambda cmd, **kw: cmds.append(cmd) or subprocess.CompletedProcess(cmd, 0, b"", None)):
                C.Sims([], tempfile.mkdtemp(dir=_TMP), None, "iverilog", "vvp").compile("x.vvp", tb, {"W": 10, "ORDER": 7}, [])
            with self.subTest(tb=tb):
                self.assertIn(mon, cmds[0])
                self.assertTrue(any(c.endswith(os.path.join("tb", mon + ".v")) for c in cmds[0]), cmds[0])

    # ---- H6: pass_lines.D read whole ----
    def pass_lines(self, change):
        t = json.loads(json.dumps(TARGETS))
        change(t["pass_lines"]["D"])
        kept = list(C.LINES)
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ok = C.check_pass_lines(t, AUTH["gate_choices"]["pass_line_ranges"])
        finally:
            C.LINES[:] = kept
        return ok, out.getvalue()

    def test_pass_lines_are_read_whole(self):
        ok, text = self.pass_lines(lambda d: None)
        self.assertTrue(ok, text)
        cases = [("an unknown key", lambda d: d.__setitem__("codez", 268), "a key the gate does not know: codez"),
                 ("-1", lambda d: d.__setitem__("comma_lock_words", -1), "comma_lock_words is -1, outside 1 to 32"),
                 ("10^9", lambda d: d.__setitem__("prbs_sync_words", 10 ** 9), "prbs_sync_words is 1000000000, outside 1 to 15"),
                 ("no rests_on", lambda d: d.pop("rests_on"), "has no rests_on"),
                 ("a reason missing", lambda d: d["rests_on"].pop("codes"), "rests_on gives no reason for codes"),
                 ("an empty reason", lambda d: d["rests_on"].__setitem__("disparities", " "), "rests_on gives no reason for disparities"),
                 ("a reason for no line", lambda d: d["rests_on"].__setitem__("codez", "x"), "rests_on has a key the gate does not know: codez"),
                 ("a float", lambda d: d.__setitem__("codes", 268.0), "has no whole number codes"),
                 ("a boolean", lambda d: d.__setitem__("disparities", True), "has no whole number disparities")]
        for name, change, want in cases:
            with self.subTest(case=name):
                ok, text = self.pass_lines(change)
                self.assertFalse(ok)
                self.assertIn(want, text)
                self.assertTrue(text.startswith("FAIL   P0 "), text)

    def test_each_range_gives_its_reason(self):
        ranges = AUTH["gate_choices"]["pass_line_ranges"]
        for n in C.PASS_LINES:
            with self.subTest(line=n):
                self.assertLessEqual(ranges[n]["min"], TARGETS["pass_lines"]["D"][n])
                self.assertLessEqual(TARGETS["pass_lines"]["D"][n], ranges[n]["max"])
                self.assertTrue(ranges[n]["why"].strip())

    # ---- H7: the gate's own module names ----
    def test_the_gate_s_module_names_are_its_benches_and_monitors(self):
        names = set()
        for n in os.listdir(os.path.join(GATE, "tb")):
            if n.endswith(".v"):
                with io.open(os.path.join(GATE, "tb", n), encoding="utf-8") as f:
                    names |= set(C.MODULE_DECL.findall(C.strip_comments(f.read())))
        self.assertEqual(sorted(names), sorted(C.GATE_MODULES))

    def test_a_parcel_module_with_a_name_of_the_gate_s_fails_n1_by_name(self):
        for name in C.GATE_MODULES:
            with self.subTest(name=name):
                self.assertEqual(self.scan_one("module %s(input a, output y); assign y = a; endmodule\n" % name)[0], "FAIL")
                self.assertIn("a module named %s, which is a name of the gate's own" % name, SourceScan.text)
        self.assertEqual(self.scan_one("module mon_chainx(input a, output y); assign y = a; endmodule\n")[0], "PASS")

    # ---- H10: synced does not fall in the error-free run ----
    def q_text(self, sy):
        return "".join("Q %d 7f 00000000 %s\n" % (i, v) for i, v in enumerate(sy))

    def test_synced_may_not_fall_after_it_first_rose(self):
        n = 6
        cases = [("rises and stays", "0011111", []), ("never rises", "0000000", []),
                 ("falls for a cycle", "0011011", ["first rose at cycle 2, then was 0 at cycle 4"]),
                 ("x after rising", "001111x", ["then was x at cycle 6"]),
                 ("a line missing", "001111", ["printed 6 of the 7 lines"])]
        for name, sy, want in cases:
            with self.subTest(case=name):
                got = G.judge_synced_stays(self.q_text(sy) + "Q 7 00 00000000 0\n", n)     # line 7 is the next scenario's
                self.assertEqual(len(got), len(want), got)
                for w, g in zip(want, got):
                    self.assertIn(w, g)

    def test_p2_fails_a_checker_whose_synced_falls(self):
        ch = AUTH["gate_choices"]["prbs"]
        nlong = ch["long_run_words"] + ch["flush_words"]
        nsc = len(G.prbs_scenarios(10, ch, G.Rng(1)))
        sy = ["0"] + ["1"] * nlong
        sy[100] = "0"
        text = "".join("G %d 0\n" % t for t in range(nlong)) + "".join("K %d 0 0 1\n" % k for k in range(nsc)) + self.q_text(sy)

        class FakeSims(object):
            def build(self, tb, params=None):
                return "x.vvp"

            def run(self, exe, plusargs=()):
                return text
        kept = list(C.LINES)
        try:
            out = capture(lambda: C.prbs_checks(FakeSims(), AUTH, tempfile.mkdtemp(dir=_TMP), [10], TARGETS))
        finally:
            C.LINES[:] = kept
        p2 = [l for l in out.splitlines() if " P2 " in l]
        self.assertEqual(len(p2), len(ch["orders"]))
        for l in p2:
            self.assertTrue(l.startswith("FAIL   P2 "), l)
            self.assertIn("synced fell in the error-free run: first rose at cycle 1, then was 0 at cycle 100", l)


class NotRunAtN1(unittest.TestCase):
    """The lead's decision of 2026-12-10: the gate does not simulate a netlist of sources N1 refuses (the verdict is already
    NOT PASSED). L3's line then says so and is not a pass; whenever N1 and L2 pass, every netlist is simulated."""

    class FakeSims(object):
        made = []

        def __init__(self, srcs, tmp, cwd, iverilog, vvp, netlists=None, cells=None):
            self.netlists = netlists
            NotRunAtN1.FakeSims.made.append(self)

    def gate(self, n1, only="N,L,E"):
        d, paths = write_files(FIVE)
        C.CACHE.clear()
        C.GUARD.clear()
        C.FROZEN[0] = False
        kept_lines = list(C.LINES)
        del C.LINES[:]
        NotRunAtN1.FakeSims.made = []
        judged = []
        try:
            with mock.patch.object(C, "close_process", lambda: (True, "not closed: a test")), \
                    mock.patch.object(C.shutil, "which", lambda n: n), \
                    mock.patch.object(C.T, "table_bounds", lambda table: bounds()), \
                    mock.patch.object(C, "tool_run", fake_tools()), \
                    mock.patch.object(C, "source_scan", lambda *a: C.say(n1, "N1", "a test's N1")), \
                    mock.patch.object(C, "language_checks", lambda *a: {"enc8b10b": ("ok", "nl.v")}), \
                    mock.patch.object(C, "cell_models", lambda y: (paths[C.REQUIRED[0] + ".v"], "")), \
                    mock.patch.object(C, "Sims", NotRunAtN1.FakeSims), \
                    mock.patch.object(C, "sweep_checks", lambda *a: None), \
                    mock.patch.object(C, "l3_verdict", lambda sims, nl: judged.append(sims.netlists)):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = C.main(["--only", only, "--rtl", d])
        finally:
            C.FROZEN[0] = False
            C.CACHE.clear()
            C.GUARD.clear()
            C.LINES[:] = kept_lines + C.LINES
        return rc, out.getvalue(), NotRunAtN1.FakeSims.made, judged

    def test_netlists_are_simulated_when_n1_passes(self):
        rc, text, made, judged = self.gate("PASS")
        self.assertEqual([s.netlists for s in made], [{"enc8b10b": ("ok", "nl.v")}])
        self.assertEqual(judged, [{"enc8b10b": ("ok", "nl.v")}])
        self.assertNotIn("not run", text)

    def test_netlists_are_not_simulated_when_n1_refuses_and_l3_says_so(self):
        rc, text, made, judged = self.gate("FAIL")
        self.assertEqual(rc, 1)
        self.assertEqual([s.netlists for s in made], [None])           # the source's checks still run
        self.assertEqual(judged, [])
        lines = [l for l in text.splitlines() if " L3 " in l]
        self.assertEqual(len(lines), 1, text)
        self.assertTrue(lines[0].startswith("not run L3 "), lines[0])
        self.assertIn("N1 refuses the sources", lines[0])
        self.assertIn(", 1 not run in ", text)
        self.assertEqual(text.rstrip().splitlines()[-1], "GATE D: NOT PASSED")

    def test_no_pass_with_a_check_not_run(self):
        full = [("PASS", g) for g in ("T1", "N1", "L1", "E1")]
        self.assertEqual(C.gate_verdict(full, C.GROUPS), "GATE D: PASSED")
        self.assertEqual(C.gate_verdict(full + [("not run", "L3")], C.GROUPS), "GATE D: NOT PASSED")
        self.assertEqual(C.gate_verdict(full + [("FAIL", "L3")], C.GROUPS), "GATE D: NOT PASSED")
        self.assertEqual(C.gate_verdict(full + [("report", "N1 notes")], C.GROUPS), "GATE D: PASSED")
        self.assertEqual(C.gate_verdict(full, ["N", "L"]), "GATE D: part run (N,L), no pass given")


class NetlistCheck(unittest.TestCase):
    """L3 (round 7, brief-GD7 point 1): every simulation is made on the source and on the netlist Yosys wrote in L2's run,
    with the same testbench and vectors, and the two must agree line for line with no unknown value."""
    NAMES = {"A": "comma_align"}

    def test_two_equal_runs_agree(self):
        text = "A 0 0 1 3ff\nA 0 1 1 155\nnoise\n"
        self.assertEqual(G.compare_runs(text, text, "tb_align W=10", self.NAMES), [])

    def test_a_difference_fails_and_names_the_module_the_run_the_cycle_and_the_two_values(self):
        src = "A 0 0 1 3ff\nA 0 1 1 155\nA 0 2 1 000\n"
        net = "A 0 0 1 3ff\nA 0 1 1 154\nA 0 2 1 001\n"
        got = G.compare_runs(src, net, "tb_align W=10", self.NAMES)
        self.assertEqual(len(got), 1, got)                 # the first difference only
        for part in ("tb_align W=10", "comma_align", "'A 0'", "A 0 1 1 155", "A 0 1 1 154"):
            with self.subTest(part=part):
                self.assertIn(part, got[0])

    def test_a_line_only_one_run_gives_fails(self):
        for src, net in (("A 0 0 1 3ff\nA 0 1 1 155\n", "A 0 0 1 3ff\n"), ("A 0 0 1 3ff\n", "A 0 0 1 3ff\nA 0 1 1 155\n"),
                         ("A 0 0 1 3ff\n", "")):
            with self.subTest(src=src, net=net):
                self.assertTrue(G.compare_runs(src, net, "tb_align W=10", self.NAMES))

    def test_an_unknown_value_fails_even_where_the_two_agree(self):
        for line in ("A 0 0 x 3ff", "A 0 0 1 3fX", "A 0 0 1 zzz", "A 0 0 1 3Z0"):
            with self.subTest(line=line):
                got = G.compare_runs(line + "\n", line + "\n", "tb_align W=10", self.NAMES)
                self.assertTrue(got)
                self.assertIn("unknown value", got[0])
        with self.subTest(what="in the netlist's run alone"):
            got = G.compare_runs("A 0 0 1 3ff\n", "A 0 0 1 3fx\n", "tb_align W=10", self.NAMES)
            self.assertTrue(any("unknown value" in g and "netlist" in g for g in got), got)

    def test_two_runs_that_print_nothing_fail(self):
        self.assertTrue(G.compare_runs("noise\n", "noise\n", "tb_align W=10", self.NAMES))

    def test_the_parameters_are_declared_in_the_netlist(self):
        text = "/* Generated by Yosys */\n\nmodule comma_align(clk, rst, din, dout, aligned);\n  input clk;\nendmodule\n"
        got = G.netlist_with_parameters(text, "comma_align", {"W": 20})
        self.assertIn("module comma_align(clk, rst, din, dout, aligned);\n  parameter W = 20;\n  input clk;", got)
        with self.assertRaises(ValueError):
            G.netlist_with_parameters(text, "prbs_gen", {"W": 20})

    def fake_config(self, datdir):
        def run(cmd, **kw):
            return subprocess.CompletedProcess(cmd, 0, (datdir + "\n").encode("utf-8"), None)
        return run

    def test_the_cell_models_come_from_yosys_and_never_from_the_tree(self):
        outside = tempfile.mkdtemp(dir=_TMP)
        inside = tempfile.mkdtemp(dir=os.path.join(GATE, "stubs"))
        try:
            for d in (outside, inside):
                with io.open(os.path.join(d, "simcells.v"), "w") as f:
                    f.write("module x; endmodule\n")
            with mock.patch.object(C, "tool_run", self.fake_config(outside)):
                with self.subTest(where="outside the tree"):
                    self.assertEqual(C.cell_models("yosys-config"), (os.path.realpath(os.path.join(outside, "simcells.v")), None))
            with mock.patch.object(C, "tool_run", self.fake_config(inside)):
                with self.subTest(where="inside the tree (a parcel's or a stub's directory)"):
                    path, why = C.cell_models("yosys-config")
                    self.assertIsNone(path)
                    self.assertIn("inside the tree", why)
            with self.subTest(where="no yosys-config"):
                self.assertIsNone(C.cell_models(None)[0])
        finally:
            shutil.rmtree(outside, ignore_errors=True)
            shutil.rmtree(inside, ignore_errors=True)       # GD8: it was left in stubs/, a stray file in the tree
            shutil.rmtree(inside, ignore_errors=True)

    @unittest.skipUnless(shutil.which("yosys-config"), "needs yosys-config (the tool image)")
    def test_the_image_gives_simcells_of_its_yosys(self):
        path, why = C.cell_models(shutil.which("yosys-config"))
        self.assertIsNotNone(path, why)
        self.assertTrue(path.endswith(os.path.join("share", "yosys", "simcells.v")), path)

    def test_the_netlist_is_written_in_l2s_own_run_after_its_checks(self):
        script = C.yosys_script(["a.v"], "comma_align", {"W": 10}, "/n/x.v")
        for later, earlier in (("log " + C.L3_MARK, "check -assert"), ("log " + C.L3_MARK, "select -assert-none t:$dlatch t:$adlatch t:$dlatchsr"),
                               ("setattr -unset init", "log " + C.L3_MARK), ("abc", "techmap"), ("write_verilog -noexpr -noattr /n/x.v", "abc")):
            with self.subTest(later=later):
                self.assertLess(script.index(earlier), script.index(later))
        calls = []

        def run(cmd, **kw):
            calls.append(cmd)
            if os.path.basename(cmd[0]) == "yosys":
                path = cmd[-1].split("write_verilog -noexpr -noattr ")[1]
                with io.open(path, "w") as f:
                    f.write("module m; endmodule\n")
                return subprocess.CompletedProcess(cmd, 0, ("L2 part\n%s\nEnd of script.\n" % C.L3_MARK).encode("utf-8"), None)
            return subprocess.CompletedProcess(cmd, 0, b"", None)
        d, paths = write_files(FIVE)
        with mock.patch.object(C, "tool_run", run):
            nets = capture(lambda: setattr(self, "nets", C.language_checks(paths, C.modules_in(paths), {"iverilog": "iverilog", "yosys": "yosys"}, AUTH, d, d, False)))
        ys = [c for c in calls if os.path.basename(c[0]) == "yosys"]
        self.assertEqual(len(ys), 17)                       # one run of Yosys per configuration, L2 and the netlist
        self.assertEqual(len(self.nets), 17)
        self.assertTrue(all(v[0] == "ok" for v in self.nets.values()), self.nets)

    def test_a_latch_l2_fails_is_not_given_a_netlist(self):
        def run(cmd, **kw):
            if os.path.basename(cmd[0]) == "yosys":
                return subprocess.CompletedProcess(cmd, 0, ("Latch inferred for signal `\\m.\\q' from process\n%s\n" % C.L3_MARK).encode("utf-8"), None)
            return subprocess.CompletedProcess(cmd, 0, b"", None)
        d, paths = write_files(FIVE)
        with mock.patch.object(C, "tool_run", run):
            capture(lambda: setattr(self, "nets", C.language_checks(paths, C.modules_in(paths), {"iverilog": "iverilog", "yosys": "yosys"}, AUTH, d, d, False)))
        self.assertTrue(all(v[0] == "l2" for v in self.nets.values()), self.nets)

    def sims_with(self, src_text, net_text):
        sims = C.Sims([], tempfile.mkdtemp(dir=_TMP), None, "iverilog", "vvp", netlists={}, cells="/cells.v")
        sims.net["src.vvp"] = ("net.vvp", "tb_align W=10")
        seen = []

        def vvp_run(exe, plusargs):
            seen.append((exe, list(plusargs)))
            return {"src.vvp": src_text, "net.vvp": net_text}[exe]
        sims.vvp_run = vvp_run
        out = sims.run("src.vvp", ["+stim=a.hex", "+nruns=2"])
        return sims, seen, out

    def test_every_run_is_made_on_the_netlist_too_with_the_same_vectors(self):
        sims, seen, out = self.sims_with("A 0 0 1 3ff\n", "A 0 0 1 3ff\n")
        self.assertEqual(seen, [("src.vvp", ["+stim=a.hex", "+nruns=2"]), ("net.vvp", ["+stim=a.hex", "+nruns=2"])])
        self.assertEqual(sims.l3, [])
        self.assertEqual(sims.l3_runs, 1)
        self.assertEqual(out, "A 0 0 1 3ff\n")          # the other checks judge the source's output

    def test_a_netlist_that_differs_from_the_source_fails_l3(self):
        sims, seen, out = self.sims_with("A 0 0 1 3ff\n", "A 0 0 1 3fe\n")
        self.assertEqual(len(sims.l3), 1, sims.l3)
        self.assertIn("differ first", sims.l3[0])

    def test_l3_fails_when_no_run_was_made_on_a_netlist(self):
        sims = C.Sims([], tempfile.mkdtemp(dir=_TMP), None, "iverilog", "vvp", netlists={}, cells="/cells.v")
        text = capture(lambda: C.l3_verdict(sims, {}))
        self.assertTrue(text.startswith("FAIL   L3"), text)

    def test_the_netlist_is_compiled_with_the_cell_models_and_not_the_parcels_sources(self):
        d = tempfile.mkdtemp(dir=_TMP)
        nl = os.path.join(d, "nl.v")
        with io.open(nl, "w") as f:
            f.write("module comma_align(clk);\n  input clk;\nendmodule\n")
        sims = C.Sims(["/parcel/comma_align.v"], d, None, "iverilog", "vvp", netlists={"comma_align W=10": ("ok", nl)}, cells="/image/simcells.v")
        got = []
        sims.compile = lambda exe, tb, params, files: got.append(files)
        exe, tag = sims.build_netlist("tb_align", {"W": 10})
        self.assertEqual(tag, "tb_align W=10")
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0][-1], "/image/simcells.v")
        self.assertNotIn("/parcel/comma_align.v", got[0])

    def test_a_compile_error_does_not_name_the_temporary_directory(self):
        # the gate's temporary directory is named at random; a kept run must read the same in two runs
        d = tempfile.mkdtemp(dir=_TMP)
        sims = C.Sims([], d, None, "iverilog", "vvp")

        def run(cmd, **kw):
            return subprocess.CompletedProcess(cmd, 1, ("%s/nl_enc8b10b_100.v:302: error: Unknown module type: $print\n" % d).encode("utf-8"), None)
        with mock.patch.object(C, "tool_run", run):
            err = sims.compile(os.path.join(d, "x.vvp"), "tb_comb", {}, [])
        self.assertIn("<tmp>/nl_enc8b10b_100.v:302", err)
        self.assertNotIn(d, err)

    def real_l3(self, stub):
        """The aligner of a stub through Yosys (L2's run, check.yosys_script) and both simulations of one stream."""
        d = tempfile.mkdtemp(dir=_TMP)
        src = os.path.join(GATE, "stubs", stub, "comma_align.v")
        nl = os.path.join(d, "nl.v")
        r = subprocess.run([shutil.which("yosys"), "-p", "; ".join(C.yosys_script([src], "comma_align", {"W": 10}, nl))],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-500:])
        sims = C.Sims([src], d, d, IVERILOG, VVP, netlists={"comma_align W=10": ("ok", nl)}, cells=C.cell_models(shutil.which("yosys-config"))[0])
        rng = G.Rng(7)
        words = [rng.below(1024) for _ in range(40)]
        C.run_align(sims, [{"words": words}], 10, d, "t")
        return sims

    @unittest.skipUnless(IVERILOG and VVP and shutil.which("yosys") and shutil.which("yosys-config"), "needs the tool image")
    def test_the_passing_aligner_and_its_netlist_agree(self):
        sims = self.real_l3("pass")
        self.assertEqual(sims.l3_runs, 1)
        self.assertEqual(sims.l3, [])

    @unittest.skipUnless(IVERILOG and VVP and shutil.which("yosys") and shutil.which("yosys-config"), "needs the tool image")
    def test_an_aligner_whose_state_only_icarus_holds_fails_l3(self):
        for stub in ("fail_function_reads_signal", "fail_name_from_another_module", "fail_order_of_execution"):
            with self.subTest(stub=stub):
                sims = self.real_l3(stub)
                self.assertEqual(sims.l3_runs, 1)
                self.assertTrue(sims.l3, "L3 saw no difference")
                self.assertIn("differ first", sims.l3[0])

    @unittest.skipUnless(IVERILOG and VVP and shutil.which("yosys") and shutil.which("yosys-config"), "needs the tool image")
    def test_an_initial_value_is_not_kept_in_the_netlist(self):
        # a register given its value by an initial block and never reset: Yosys would keep the value as an init attribute,
        # L3's script takes it away, so the netlist starts unknown (as silicon does) and the x shows
        d, paths = write_files({"m.v": "module m(input clk, output reg q);\n  initial q = 1'b0;\n  always @(posedge clk) q <= ~q;\nendmodule\n",
                                "tb.v": "module tb;\n  reg clk; wire q;\n  m u(.clk(clk), .q(q));\n  initial begin clk = 0; repeat (4) begin #1 clk = 1; #1 clk = 0; $display(\"A %0d %b\", $time, q); end $finish; end\nendmodule\n"})
        nl = os.path.join(d, "nl.v")
        r = subprocess.run([shutil.which("yosys"), "-p", "; ".join(C.yosys_script([paths["m.v"]], "m", {}, nl))], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-400:])
        outs = []
        for files in ([paths["m.v"]], [nl, C.cell_models(shutil.which("yosys-config"))[0]]):
            exe = os.path.join(d, "s%d.vvp" % len(outs))
            r = subprocess.run([IVERILOG] + C.ICARUS_FLAGS + ["-o", exe, "-s", "tb", paths["tb.v"]] + files, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-400:])
            outs.append(subprocess.run([VVP, "-n", exe], stdout=subprocess.PIPE).stdout.decode("utf-8", "replace"))
        self.assertNotIn("x", "".join(l for l in outs[0].splitlines() if l.startswith("A ")))
        got = G.compare_runs(outs[0], outs[1], "tb m", {"A": "m"})
        self.assertTrue(any("unknown value" in g for g in got), (got, outs))


class Testbenches(unittest.TestCase):
    def test_no_testbench_defines_a_task_or_a_function(self):
        # Icarus lets a module call a task of the testbench by its simple name, with no dot (WD-report.md, finding 7), so
        # a testbench of this gate holds none, and a change that adds one fails here by name.
        d = os.path.join(GATE, "tb")
        names = sorted(n for n in os.listdir(d) if n.endswith(".v"))
        self.assertTrue(names)
        for n in names:
            with self.subTest(testbench=n):
                with io.open(os.path.join(d, n), encoding="utf-8") as f:
                    code = G.strip_comments(f.read())
                self.assertEqual(re.findall(r"(?<![\w$])(?:task|function)(?![\w$])", code), [])


class Hygiene(unittest.TestCase):
    """brief-GD8 H8 and H11."""

    def test_the_count_of_names_does_not_move_with_the_files(self):
        # the one test that walked the tree made a subtest per file; it makes none now
        calls = []

        class R(unittest.TestResult):
            def addSubTest(self, test, subtest, outcome):
                calls.append(subtest)
                super().addSubTest(test, subtest, outcome)
        r = R()
        Authority("test_files_are_lf").run(r)      # the case alone: a suite's run would end the module (tearDownModule)
        self.assertEqual((r.testsRun, len(r.failures), len(r.errors), calls), (1, 0, 0, []))

    def test_the_tests_leave_nothing_behind(self):
        # a run of tests that make temporary directories, in a child with a temporary folder of its own: nothing is left
        d = tempfile.mkdtemp(dir=_TMP)
        env = dict(os.environ, TMPDIR=d)
        r = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", os.path.join("rtl", "gate", "tests"), "-t", ".", "-q",
                            "-k", "test_b5_the_aligner_gets_the_netlist_of_its_own_width",
                            "-k", "test_rule_10_refuses_an_unsized_literal_from_2_31"],
                           cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-600:])
        self.assertEqual(os.listdir(d), [])


class Authority(unittest.TestCase):
    def test_no_pass_line_is_a_constant_in_the_code(self):
        targets = jload(os.path.join(ROOT, "spec", "targets.json"))
        self.assertEqual(targets["pass_lines"]["D"]["codes"], 268)
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            src = f.read()
        for name in ("codes", "disparities"):
            with self.subTest(line=name):
                self.assertIn('pass_line(targets, "%s")' % name, src)
                self.assertNotIn('pl["%s"]' % name, src)

    def test_the_any_form_line_is_withdrawn(self):
        # round 6, the lead's decision A: the count of every form has no line
        sc = AUTH["gate_choices"]["source_scan"]
        self.assertNotIn("table_words_limit_any_form", sc)
        self.assertEqual(sc["table_words_limit"], 16)

    def test_which_control_bytes_are_code_words(self):
        # the README's count, from the table: a control byte written as an eight-bit literal has the value of a code word
        # in one bit order or the other (C.table_word_values)
        words = C.table_word_values(TABLE)
        ctl = sorted(r["byte"] for r in ROWS if r["k"] == 1)
        self.assertEqual(len(ctl), 12)
        self.assertEqual([b for b in ctl if b in words], [0x5C, 0x7C, 0x9C, 0xBC, 0xDC])
        with self.subTest(order="bit 0 the first bit sent"):
            self.assertEqual([b for b in ctl if b in set(w for r in ROWS for w in r["w"])], [0x7C, 0x9C, 0xBC, 0xDC])
        with self.subTest(order="bit 9 the first bit sent"):
            self.assertEqual([b for b in ctl if b in set(int(s, 2) for r in ROWS for s in r["s"])], [0x5C, 0x9C, 0xBC, 0xDC])

    def test_standings_use_the_words(self):
        words = jload(os.path.join(ROOT, "spec", "standings.json"))["words"]

        def walk(n):
            if isinstance(n, dict):
                if "standing" in n:
                    self.assertIn(n["standing"], words, n)
                for v in n.values():
                    walk(v)
            elif isinstance(n, list):
                for v in n:
                    walk(v)
        walk(AUTH)

    def test_files_are_lf(self):
        # one assertion over every file, not a subtest per file: the count of test names must not move with the files
        # present (brief-GD8 H8; Hygiene.test_the_count_of_names_does_not_move_with_the_files)
        bad = []
        for d, _, files in os.walk(GATE):
            for f in files:
                if f.endswith((".py", ".v", ".json", ".md", ".txt")):
                    with open(os.path.join(d, f), "rb") as fh:
                        if b"\r" in fh.read():
                            bad.append(os.path.relpath(os.path.join(d, f), GATE))
        self.assertEqual(bad, [])


# Round 9's tests (brief-GD9): each holds a decision, and each has a break of tests/mutate.py it catches.
SPIN = ("  function integer spin; input integer a; integer i; begin i = 0; while (a > 0) i = i + 1; spin = i; end endfunction\n"
        "  localparam SPIN = spin(1);\n")

# The child the import test (E.1) runs: the gate with an audit hook, every tool faked after the hook is set, so that each
# import the gate makes and each process it would start are written down in order (brief-GD9 E.1).
AUDIT_CHILD = r'''
import json, os, subprocess, sys
gate, mode, out = sys.argv[1], sys.argv[2], sys.argv[3]
events = []
sys.addaudithook(lambda ev, args: events.append(["import", str(args[0])]) if ev == "import" else None)
sys.path.insert(0, gate)
import check
def fake(cmd, cwd=None, timeout=None):
    events.append(["process", os.path.basename(cmd[0])])
    if cmd[1:] == ["-V"]:
        o = {"iverilog": "Icarus Verilog version 14.0 (devel) (test)", "yosys": "Yosys 0.71 (test)"}.get(os.path.basename(cmd[0]), "")
        return subprocess.CompletedProcess(cmd, 0, o.encode("utf-8"), None)
    if mode == "limit" and timeout is not None:
        raise subprocess.TimeoutExpired(cmd, timeout)
    if "null" in cmd:
        return subprocess.CompletedProcess(cmd, 1, b"x.v:1: syntax error\tnear here", None)
    return subprocess.CompletedProcess(cmd, 0, b"", None)
check.tool_run = fake
check.shutil.which = lambda n: "/fake/" + n
check.close_process = lambda: (True, "not closed in this test")
stubs = os.path.join(gate, "stubs", "pass")
argv = (["--stub"] if mode == "stub" else []) + ["--rtl", stubs, "--only", "N,L,E"]
try:
    check.run(argv)
finally:
    with open(out, "w") as f:
        json.dump(events, f)
'''


def proc_groups():
    """pid -> (state, process group), read from /proc by the test itself."""
    out = {}
    for p in os.listdir("/proc"):
        if p.isdigit():
            try:
                with io.open("/proc/%s/stat" % p, "rb") as f:
                    rest = f.read().rsplit(b")", 1)[1].split()
                out[int(p)] = (rest[0].decode(), int(rest[2]))
            except (OSError, IndexError, ValueError):
                pass
    return out


class Round9(unittest.TestCase):
    """brief-GD9 A to E."""

    def scan_one(self, src):
        return SourceScan.scan(self, {"a.v": src})

    def bad_auth(self, change):
        a = json.loads(json.dumps(AUTH))
        change(a["gate_choices"])
        return a

    # ---- A: nothing the gate starts outlives it ----
    @unittest.skipUnless(IVERILOG and shutil.which("yosys") and sys.platform.startswith("linux"), "needs iverilog, yosys and /proc")
    def test_a_hung_tool_leaves_no_process_of_its_group(self):
        d, paths = write_files({"enc8b10b.v": "module enc8b10b(input [7:0] data, input k, input rd, output [9:0] code, output rd_next, output k_err);\n" + SPIN +
                                "  assign code = SPIN; assign rd_next = rd; assign k_err = k;\nendmodule\n",
                                "dec8b10b.v": "module dec8b10b(input [9:0] code, input rd, output [7:0] data, output k, output rd_next, output code_err, output disp_err);\n"
                                "  assign data = code[7:0]; assign k = 0; assign rd_next = rd; assign code_err = 0; assign disp_err = 0;\nendmodule\n"})
        groups = []
        real = subprocess.Popen
        real_run = C.tool_run

        def record(*a, **k):
            p = real(*a, **k)
            groups.append((p.pid, proc_groups().get(p.pid, ("?", None))[1]))
            return p

        def limited(cmd, cwd=None, timeout=None):
            # a compile given no limit would hang this test: it fails at once instead (the break that drops the limit)
            self.assertIsNotNone(timeout, "the compile was started with no time limit")
            return real_run(cmd, cwd=cwd, timeout=timeout)
        try:
            with mock.patch.dict(C.LIMITS, {"simulation_s": 1, "compile_s": 1, "yosys_s": 1}), mock.patch.object(C.subprocess, "Popen", record):
                with mock.patch.object(C, "tool_run", limited):
                    err = C.Sims([], d, d, IVERILOG, VVP).compile(os.path.join(d, "x.vvp"), "tb_comb", {}, list(paths.values()))
                with self.assertRaises(subprocess.TimeoutExpired):
                    C.tool_run([shutil.which("yosys"), "-p", "read_verilog -defer %s; hierarchy -check -top enc8b10b; proc" % paths["enc8b10b.v"]], cwd=d, timeout=1)
            self.assertIn("the compile did not finish in 1 s", err)
            self.assertEqual(len(groups), 2, groups)
            left = {}
            for i, (pid, pgid) in enumerate(groups):
                with self.subTest(tool=("iverilog", "yosys")[i] if i < 2 else i):      # by name, never by a process id
                    self.assertEqual(pgid, pid)        # each tool led a group of its own
                    left[pid] = [q for q, (st, g) in proc_groups().items() if g == pgid and st != "Z"]
            self.assertEqual(left, {pid: [] for pid, _ in groups})
        finally:
            for pid, pgid in groups:                   # a break leaves processes: end them, by the group's id recorded here
                if pgid == pid:
                    try:
                        os.killpg(pgid, signal.SIGKILL)
                    except OSError:
                        pass

    @unittest.skipUnless(sys.platform.startswith("linux"), "needs process groups and /proc")
    def test_a_signal_ends_every_live_group(self):
        # round 10 (brief-GD10 E.2): every wait here is bounded and ends in an assertion, so a break fails it, never by
        # a timeout
        p = subprocess.Popen(["sh", "-c", "sleep 60 & sleep 60"], start_new_session=True)
        C._LIVE.add(p.pid)
        del C._TAKEN[:]
        try:
            with self.assertRaises(C.Signalled) as cm:
                C._on_signal(signal.SIGTERM, None)
            self.assertEqual(cm.exception.signum, signal.SIGTERM)
            left = None
            for _ in range(100):
                left = [q for q, (st, g) in proc_groups().items() if g == p.pid and st != "Z"]
                if not left:
                    break
                time.sleep(0.05)
            self.assertEqual(left, [])
            self.assertNotIn(p.pid, C._LIVE)
        finally:
            del C._TAKEN[:]
            C._LIVE.discard(p.pid)
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            try:
                p.wait(10)
            except subprocess.TimeoutExpired:
                pass

    def test_run_ends_the_groups_on_every_way_out(self):
        def signalled(argv):
            os.kill(os.getpid(), signal.SIGUSR1)       # Python runs the handler before kill returns
            return 0
        for name, fn, rc, last in (("a verdict", lambda argv: 0, 0, []), ("a refusal", lambda argv: C.stop("refused"), None, []),
                                   ("a crash", lambda argv: 1 // 0, 1, ["GATE D: NOT PASSED"]),
                                   ("a signal", signalled, 128 + signal.SIGUSR1,
                                    ["FAIL   G2        the gate was sent SIGUSR1: it ended every tool it had started and stops", "GATE D: NOT PASSED"])):
            with self.subTest(way=name):
                ended = []
                saved = {s: signal.getsignal(s) for s in C.CAUGHT}
                out = io.StringIO()
                got = None
                # a stand-in for SIGUSR1 in case run() does not catch it (a break), so the signal cannot end this test
                signal.signal(signal.SIGUSR1, lambda s, f: None)
                try:
                    with mock.patch.object(C, "main", fn), mock.patch.object(C, "end_all_groups", lambda: ended.append(1)), \
                            contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                        try:
                            got = C.run([])
                        except SystemExit:
                            pass
                    for s in saved:
                        self.assertIs(signal.getsignal(s), C._on_signal, C.signal_name(s))
                finally:
                    for s, h in saved.items():
                        signal.signal(s, h)
                    del C._TAKEN[:]
                self.assertEqual(got, rc)
                self.assertEqual(ended, [1, 1] if name == "a signal" else [1])
                if last:
                    self.assertEqual(out.getvalue().splitlines()[-len(last):], last)

    # ---- B: the gate's settings are read whole; a bad one is a refusal by name, at C2 ----
    def test_a_bad_setting_is_refused_by_name(self):
        nan, inf = float("nan"), float("inf")
        cases = [("no gate_choices", lambda g: g.clear(), "has no object time_limits_s")]
        for k in ("simulation_s", "compile_s", "yosys_s"):
            cases += [(k + " absent", lambda g, k=k: g["time_limits_s"].pop(k), "time_limits_s has no %s" % k),
                      (k + " a string", lambda g, k=k: g["time_limits_s"].__setitem__(k, "900"), 'time_limits_s.%s is "900", not a whole number' % k),
                      (k + " a bool", lambda g, k=k: g["time_limits_s"].__setitem__(k, True), "time_limits_s.%s is true, not a whole number" % k),
                      (k + " NaN", lambda g, k=k: g["time_limits_s"].__setitem__(k, nan), "time_limits_s.%s is NaN, not a whole number" % k),
                      (k + " infinite", lambda g, k=k: g["time_limits_s"].__setitem__(k, inf), "time_limits_s.%s is Infinity, not a whole number" % k),
                      (k + " 1.5", lambda g, k=k: g["time_limits_s"].__setitem__(k, 1.5), "time_limits_s.%s is 1.5, not a whole number" % k),
                      (k + " 0", lambda g, k=k: g["time_limits_s"].__setitem__(k, 0), "time_limits_s.%s is 0: it must be 1 or more" % k),
                      (k + " -1", lambda g, k=k: g["time_limits_s"].__setitem__(k, -1), "time_limits_s.%s is -1: it must be 1 or more" % k)]
        cases += [("the limits absent", lambda g: g.pop("time_limits_s"), "has no object time_limits_s"),
                  ("rule 10 absent", lambda g: g.pop("rule_10"), "has no object rule_10"),
                  ("rule 10 a string", lambda g: g["rule_10"].__setitem__("max_bits", "31"), 'rule_10.max_bits is "31", not a whole number'),
                  ("rule 10 at 0", lambda g: g["rule_10"].__setitem__("max_bits", 0), "rule_10.max_bits is 0: it must be 1 or more"),
                  ("the ranges absent", lambda g: g.pop("pass_line_ranges"), "has no object pass_line_ranges")]
        for n in C.PASS_LINES:
            cases += [(n + " absent", lambda g, n=n: g["pass_line_ranges"].pop(n), "pass_line_ranges has no object %s" % n),
                      (n + " min a string", lambda g, n=n: g["pass_line_ranges"][n].__setitem__("min", "1"), 'pass_line_ranges.%s.min is "1", not a whole number' % n),
                      (n + " max NaN", lambda g, n=n: g["pass_line_ranges"][n].__setitem__("max", nan), "pass_line_ranges.%s.max is NaN, not a whole number" % n),
                      (n + " max absent", lambda g, n=n: g["pass_line_ranges"][n].pop("max"), "pass_line_ranges.%s has no max" % n),
                      (n + " min above max", lambda g, n=n: g["pass_line_ranges"][n].__setitem__("min", g["pass_line_ranges"][n]["max"] + 1), "pass_line_ranges.%s has min" % n),
                      (n + " why absent", lambda g, n=n: g["pass_line_ranges"][n].pop("why"), "pass_line_ranges.%s gives no why" % n),
                      (n + " why blank", lambda g, n=n: g["pass_line_ranges"][n].__setitem__("why", " "), "pass_line_ranges.%s gives no why" % n)]
        self.assertEqual(C.load_settings(AUTH), {k: AUTH["gate_choices"]["time_limits_s"][k] for k in ("simulation_s", "compile_s", "yosys_s")})
        for name, change, want in cases:
            with self.subTest(case=name):
                with self.assertRaises(C.BadChoice) as cm:
                    C.load_settings(self.bad_auth(change))
                self.assertIn(want, str(cm.exception))

    def gate_with(self, auth, argv=("--only", "N"), tool_run=None, which=None):
        """run() on the tree with authority.json read as `auth`; by default nothing of the parcel's runs (C2 comes first)
        and no process may start; tool_run and which, if given, stand in for the gate's."""
        real = C.read_json
        saved = {s: signal.getsignal(s) for s in C.CAUGHT}
        out, err = io.StringIO(), io.StringIO()
        kept_limits, kept_cache, kept_lines = dict(C.LIMITS), dict(C.CACHE), list(C.LINES)
        kept_guard = dict(C.GUARD)
        try:
            with mock.patch.object(C, "read_json", lambda p: auth if os.path.basename(p) == "authority.json" else real(p)), \
                    mock.patch.object(C, "close_process", lambda: (True, "not closed in this test")), \
                    mock.patch.object(C, "tool_run", tool_run or (lambda *a, **k: self.fail("a process was started"))), \
                    mock.patch.object(C.shutil, "which", which or shutil.which), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = C.run(list(argv))
        finally:
            for s, h in saved.items():
                signal.signal(s, h)
            del C._TAKEN[:]
            C.GUARD.clear()
            C.GUARD.update(kept_guard)
            C.LIMITS.clear()
            C.LIMITS.update(kept_limits)
            C.CACHE.clear()
            C.CACHE.update(kept_cache)
            C.LINES[:] = kept_lines
            C.FROZEN[0] = False
        return rc, out.getvalue(), err.getvalue()

    def test_c2_stops_the_gate_on_a_bad_setting(self):
        for name, change, want in (("a limit of -1", lambda g: g["time_limits_s"].__setitem__("compile_s", -1), "time_limits_s.compile_s is -1: it must be 1 or more"),
                                   ("a limit absent", lambda g: g["time_limits_s"].pop("simulation_s"), "time_limits_s has no simulation_s"),
                                   ("a range NaN", lambda g: g["pass_line_ranges"]["codes"].__setitem__("max", float("nan")), "pass_line_ranges.codes.max is NaN")):
            with self.subTest(case=name):
                rc, out, err = self.gate_with(self.bad_auth(change))
                self.assertEqual(rc, 1)
                lines = out.splitlines()
                self.assertEqual(len(lines), 2, out)
                self.assertEqual(lines[1], "GATE D: NOT PASSED")
                self.assertIn(want, lines[0])
                self.assertTrue(lines[0].endswith(", so the gate cannot judge: it stops"), lines[0])
                self.assertTrue(out.startswith("FAIL   C2        authority.json gate_choices."), out)
                self.assertNotIn("Traceback", out + err)
                self.assertNotIn("did not finish in", out)

    def test_the_settings_are_held_to_the_figures_their_reasons_give(self):
        g = AUTH["gate_choices"]
        r, t = g["pass_line_ranges"], g["time_limits_s"]
        # (where, the value, the figure the reason gives, words of the reason that give it)
        held = [("pass_line_ranges.codes.max", r["codes"]["max"], 2 ** 10, (r["codes"]["why"], "ten bits", "1024")),
                ("pass_line_ranges.disparities.max", r["disparities"]["max"], 2, (r["disparities"]["why"], "two running disparities")),
                ("pass_line_ranges.max_run_length.max", r["max_run_length"]["max"], 2 * 10, (r["max_run_length"]["why"], "pairs of ten-bit", "20")),
                ("pass_line_ranges.max_running_sum.max", r["max_running_sum"]["max"], 2 * 10, (r["max_running_sum"]["why"], "pairs of ten-bit", "20")),
                ("pass_line_ranges.comma_lock_words.max", r["comma_lock_words"]["max"], 32, (r["comma_lock_words"]["why"], "more than 32 words")),
                ("pass_line_ranges.prbs_sync_words.max", r["prbs_sync_words"]["max"], g["prbs"]["inject_after_words"] - 1, (r["prbs_sync_words"]["why"], "word 16", "inject_after_words")),
                ("time_limits_s.simulation_s", t["simulation_s"], 900, (t["why"], "did not finish in 900 s", "300 s and 900 s")),
                ("time_limits_s.compile_s", t["compile_s"], 300, (t["why"], "300 s and 900 s")),
                ("time_limits_s.yosys_s", t["yosys_s"], 900, (t["why"], "300 s and 900 s", "79.7 s (dec8b10b)", "11 times room")),
                ("rule_10.max_bits", g["rule_10"]["max_bits"], 31, (g["rule_10"]["why"], "more than 31 bits", "2^31")),
                # round 10 (brief-GD10 D.2): the upper ends
                ("time_limits_s.most_s", t["most_s"], 96 * 900, (t["most_why"], "one day", "96 times the greatest limit now (900 s)", "79.7 s", "2,147,483 s")),
                ("rule_10.most_bits", g["rule_10"]["most_bits"], 31, (g["rule_10"]["most_why"], "2^31 or more", "above 31 bits"))]
        for n in C.PASS_LINES:
            held.append(("pass_line_ranges.%s.min" % n, r[n]["min"], 1, (r["about"], "a whole number in its range")))
        for where, value, figure, (why, *words) in held:
            with self.subTest(setting=where):
                self.assertEqual(value, figure)
                for w in words:
                    self.assertIn(w, why)
        self.assertEqual(g["alignment"]["words_per_run_bits"] // 40, 150)       # the comma range's reason: 150 words at W=40
        self.assertIn("150 words at W=40", r["comma_lock_words"]["why"])
        self.assertEqual(int(round(900 / 79.7)), 11)                              # "11 times room" for Yosys
        self.assertEqual((24 * 3600, 24 * 3600 // 900, 24 * 3600 // 79.7 > 1000), (t["most_s"], 96, True))   # most_s's reason
        self.assertEqual(C.WAIT_MOST_S, 2147483)                                  # "2,147,483 s"
        for block in ("time_limits_s", "pass_line_ranges", "rule_10"):
            with self.subTest(decided=block):
                self.assertIn("the owner's to overrule", g[block]["decided"])

    def test_rule_10_s_edge_is_read_from_authority_json(self):
        other = self.bad_auth(lambda g: g["rule_10"].__setitem__("max_bits", 16))
        with mock.patch.object(C, "read_json", lambda p: other):
            self.assertEqual(C.wide_unsized_literals("'h1_0000"), [("'h1_0000", 17)])
            self.assertEqual(C.wide_unsized_literals("'hFFFF"), [])
        self.assertEqual(C.wide_unsized_literals("'h1_0000"), [])
        self.assertEqual(C.rule_10_bits(), 31)

    # ---- C.1: rule 10 on unknown digits in every base, at both sides of the edge ----
    def test_rule_10_counts_unknown_digits_in_every_base(self):
        # the README's count: a binary digit one bit, an octal three, a hex four, a decimal none; 31 bits pass, 32 do not
        cases = []
        for ch in "xz?":
            cases += [("'b" + ch * 31, "PASS"), ("'b" + ch * 32, "FAIL"),                  # 31 and 32 bits
                      ("'o" + ch * 10, "PASS"), ("'o" + ch * 11, "FAIL"),                  # 30 and 33 bits
                      ("'h" + ch * 7, "PASS"), ("'h" + ch * 8, "FAIL"),                    # 28 and 32 bits
                      ("'d" + ch, "PASS"), ("'sd" + ch, "PASS"),                           # none
                      ("'sb" + ch * 32, "FAIL"), ("'so" + ch * 11, "FAIL"), ("'sh" + ch * 8, "FAIL")]
        cases += [("'b1" + "x" * 30, "PASS"), ("'b1" + "x" * 31, "FAIL"), ("'b0_" + "z" * 31, "FAIL"),
                  ("'o3x77777777", "PASS"), ("'o4??????????", "FAIL"), ("'o3x777777777", "FAIL"), ("'oxxxxxxxxxxx", "FAIL"),
                  ("'h1zz_zzzz", "PASS"), ("'h7x_xxx_xxxx", "FAIL"), ("'h0000_000x", "FAIL"), ("'o" + "z" * 22, "FAIL")]
        for lit, want in cases:
            with self.subTest(lit=lit):
                self.assertEqual(self.scan_one("module m; localparam [63:0] P = %s; endmodule\n" % lit)[0], want, SourceScan.text[:300])

    # ---- C.2: rule 12, no real literal ----
    def test_rule_12_refuses_a_real(self):
        fail = ["1.5", "0.5", "1.0", "3.7E-1", "1e3", "1E3", "1.0e2", "1_0.5", "1.0_5", "1.5e+1", "2e-3", "2147483647.0", "2147483648.0", "4294967295.0", "1e10"]
        for lit in fail:
            with self.subTest(lit=lit, where="a parameter"):
                self.assertEqual(self.scan_one("module m; localparam P = %s; endmodule\n" % lit)[0], "FAIL")
                self.assertIn("the real literal %s: no real is allowed" % lit, SourceScan.text)
        with self.subTest(where="a delay"):
            self.assertEqual(self.scan_one("module m(input c, input d, output reg q); always @(posedge c) q <= #1.5 d; endmodule\n")[0], "FAIL")
        for src in ("module m; localparam P = 10'd15; endmodule\n", "module m; localparam P = 'h1e3; endmodule\n",
                    "module m; localparam P = 12'h1E3; endmodule\n", "module m; wire a1e3; endmodule\n",
                    "module m; // version 1.5, 2e3 words\nendmodule\n", "`timescale 1ns/1ps\nmodule m; localparam P = 15; endmodule\n"):
            with self.subTest(src=src):
                self.assertEqual(self.scan_one(src)[0], "PASS", SourceScan.text[:300])
        self.assertEqual(C.real_literals("a = 1.5 + 2e3 + 8'h1e3 + 7;"), ["1.5", "2e3"])

    def test_no_stub_holds_a_real(self):
        # the rule changes no control's verdict: no stub holds a real literal (comments aside)
        found = []
        for d, _, files in os.walk(os.path.join(GATE, "stubs")):
            for f in files:
                if f.endswith(".v"):
                    with io.open(os.path.join(d, f), encoding="utf-8", errors="replace") as fh:
                        if C.real_literals(C.strip_comments(fh.read())):
                            found.append(f)
        self.assertEqual(found, [])

    # ---- D: round 8's code at its edges ----
    def test_w5_each_pass_line_at_its_bounds(self):
        ranges = AUTH["gate_choices"]["pass_line_ranges"]
        for n in C.PASS_LINES:
            for v, ok in ((ranges[n]["min"] - 1, False), (ranges[n]["min"], True), (ranges[n]["max"], True), (ranges[n]["max"] + 1, False)):
                with self.subTest(line=n, value=v):
                    got, text = Round8.pass_lines(self, lambda d, n=n, v=v: d.__setitem__(n, v))
                    self.assertEqual(got, ok, text)
                    if not ok:
                        self.assertIn("%s is %d, outside %d to %d" % (n, v, ranges[n]["min"], ranges[n]["max"]), text)

    def test_w11_pass_lines_that_are_not_an_object(self):
        for held in ([1, 2], "codes", 5, None):
            with self.subTest(held=held):
                t = json.loads(json.dumps(TARGETS))
                t["pass_lines"]["D"] = held
                kept = list(C.LINES)
                try:
                    out = io.StringIO()
                    with contextlib.redirect_stdout(out):
                        ok = C.check_pass_lines(t, AUTH["gate_choices"]["pass_line_ranges"])
                finally:
                    C.LINES[:] = kept
                self.assertFalse(ok)
                self.assertIn("spec/targets.json pass_lines.D is not an object", out.getvalue())

    def q_text(self, sy, start=0):
        return "".join("Q %d 7f 00000000 %s\n" % (i + start, v) for i, v in enumerate(sy))

    def test_w8_w14_h10_synced_over_the_whole_run(self):
        n = 300
        late = ["0", "0"] + ["1"] * 299
        late[250] = "0"
        cases = [("a fall after cycle 200", late, 300, ["first rose at cycle 2, then was 0 at cycle 250 (cycles where it was not 1 after it rose: 1)"]),
                 ("a fall at the last cycle", ["0"] + ["1"] * 299 + ["0"], 300, ["then was 0 at cycle 300"]),
                 ("z after rising", list("0011") + ["z"] + ["1"] * 296, 300, ["then was z at cycle 4"]),
                 ("x after rising", list("0011") + ["x"] + ["1"] * 296, 300, ["then was x at cycle 4"]),
                 ("x before rising", list("0x011") + ["1"] * 296, 300, [])]
        for name, sy, nlong, want in cases:
            with self.subTest(case=name):
                got = G.judge_synced_stays(self.q_text(sy), nlong)
                self.assertEqual(len(got), len(want), got)
                for w, g in zip(want, got):
                    self.assertIn(w, g)
        rise = "Q 0 7f 00000000 0\nQ 1 7f 00000000 1\nQ 2 7f 00000000 0\n"
        for name, text, want in (("a cycle given twice, the later line hiding the fall", rise + "Q 2 7f 00000000 1\nQ 3 7f 00000000 1\n", "printed cycle 2 of the error-free run twice"),
                                 ("a cycle given out of order", "Q 0 7f 00000000 0\nQ 2 7f 00000000 1\nQ 1 7f 00000000 1\nQ 3 7f 00000000 1\n", "printed cycle 1 of the error-free run after cycle 2")):
            with self.subTest(case=name):
                self.assertEqual(G.judge_synced_stays(text, 3), ["the monitor " + want])

    def test_l16_an_x_before_synced_rises_fails_l3(self):
        # judge_synced_stays passes it (above); L3 refuses any x or z on a line the testbench prints, in either run
        text = "Q 0 7f 00000000 x\nQ 1 7f 00000000 1\n"
        for a, b, side in ((text, text, "source"), (text.replace(" x\n", " 0\n"), text, "netlist")):
            with self.subTest(side=side):
                out = G.compare_runs(a, b, "tb_prbs W=10 ORDER=7", C.TB_NAMES["tb_prbs"])
                self.assertTrue(any("an unknown value (x or z) in the %s's run at 'Q 0'" % side in x for x in out), out)

    def test_w9_rule_11_reads_every_module_of_a_file(self):
        for name in C.GATE_MODULES:
            with self.subTest(name=name):
                src = "module ok_one(input a, output y); assign y = a; endmodule\nmodule %s; endmodule\n" % name
                self.assertEqual(self.scan_one(src)[0], "FAIL")
                self.assertIn("a module named %s" % name, SourceScan.text)

    # ---- E.1: no import after the first process ----
    def test_no_import_after_the_first_process(self):
        d = tempfile.mkdtemp(dir=_TMP)
        child = os.path.join(d, "child.py")
        with io.open(child, "w", encoding="utf-8") as f:
            f.write(AUDIT_CHILD)
        for mode in ("stub", "parcel", "limit"):
            with self.subTest(mode=mode):
                out = os.path.join(d, mode + ".json")
                r = subprocess.run([sys.executable, "-I", "-B", child, GATE, mode, out], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=d)
                text = r.stdout.decode("utf-8", "replace")
                self.assertTrue(os.path.isfile(out), text[-500:])
                events = jload(out)
                kinds = [e[0] for e in events]
                self.assertIn("process", kinds, text[-500:])
                first = kinds.index("process")
                self.assertGreater(kinds.count("process"), 3, events)      # the run went on to the parcel's compiles
                self.assertEqual([e for e in events[first:] if e[0] == "import"], [])
                if mode == "limit":
                    self.assertIn("did not finish in", text)

    @unittest.skipUnless(sys.platform.startswith("linux"), "needs process groups and /proc")
    def test_what_a_tool_leaves_in_its_group_is_ended_when_it_ends(self):
        groups = []
        real = subprocess.Popen

        def record(*a, **k):
            p = real(*a, **k)
            groups.append(p.pid)
            return p
        try:
            with mock.patch.object(C.subprocess, "Popen", record):
                r = C.tool_run(["sh", "-c", "sleep 60 >/dev/null 2>&1 & echo left"], timeout=20)
            self.assertEqual((r.returncode, r.stdout), (0, b"left\n"))
            self.assertEqual(len(groups), 1)
            self.assertEqual([q for q, (st, g) in proc_groups().items() if g == groups[0] and st != "Z"], [])
            self.assertNotIn(groups[0], C._LIVE)
        finally:
            for g in groups:
                try:
                    os.killpg(g, signal.SIGKILL)
                except OSError:
                    pass

    def test_the_limits_round_9_states(self):
        text = Round8.readme(self)
        for sentence in ("A process that leaves its group escapes the gate's kill.",
                         "The whole run has no limit of its own.",
                         "What the parcel's sources can reach.",
                         "Before synced first rises, P2 takes any value",
                         "Rule 11 compares names exactly",
                         "The breaks are the harness's own.",
                         "Eight scenarios.",
                         "N1's rule 12 refuses every real literal"):
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, text)

    # ---- F: the README's quote of fail_synced_falls ----
    def test_the_readme_quotes_fail_synced_falls_as_it_runs(self):
        with io.open(os.path.join(GATE, "controls", "fail_synced_falls.txt"), encoding="utf-8") as f:
            p2 = [l for l in f.read().splitlines() if l.startswith("FAIL   P2 ")]
        self.assertEqual(len(p2), 6)
        text = Round8.readme(self)
        got = [re.search(r"P2 W=(\d+) PRBS(\d+) .*first rose at cycle (\d+), then was 0 at cycle 100 ", l + " ") for l in p2]
        self.assertTrue(all(got), p2)
        self.assertEqual([(m.group(1), m.group(2)) for m in got], [(w, o) for w in ("10", "20", "40") for o in ("7", "31")])
        rises = [m.group(3) for m in got]
        self.assertIn("first rose at cycle %s and %s (W=10, 20 and 40, each at PRBS7 then PRBS31), then was 0 at cycle 100" % (", ".join(rises[:5]), rises[5]), text)
        self.assertNotIn('first rose at cycle 1, then was 0 at cycle 100")', text)


# Round 10's tests (brief-GD10): each holds a decision, and each has a break of tests/mutate.py it catches by its own
# assertion (a test that errors or times out is not a catch: brief-GD10 E.2).
SIGNAL_CHILD = r'''
import os, sys
gate, pidfile = sys.argv[1], sys.argv[2]
sys.path.insert(0, gate)
import check as C
sys.path.remove(gate)
def main(argv):
    C.tool_run(["sh", "-c", "echo $$ > %s.tmp && mv %s.tmp %s && exec sleep 300" % (pidfile, pidfile, pidfile)], timeout=200)
    return 0
C.main = main
sys.exit(C.cli([]))
'''

PLANT_NAMES = ("json", "queue", "tempfile", "ctypes", "types", "numpy", "selectors", "random")


def caught_names():
    return {C.signal_name(s) for s in C.CAUGHT}


def running(pid):
    """True if the process runs (in /proc and not a zombie)."""
    st = proc_groups().get(pid)
    return st is not None and st[0] != "Z"


class Round10(unittest.TestCase):
    """brief-GD10 A to G."""

    def tearDown(self):
        del C._TAKEN[:]

    # ---- A: a signal leaves nothing running ----
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs process groups and /proc")
    def test_a10_a_signal_to_the_gate_ends_the_tool_it_started(self):
        d = tempfile.mkdtemp(dir=_TMP)
        child = os.path.join(d, "child.py")
        with io.open(child, "w", encoding="utf-8") as f:
            f.write(SIGNAL_CHILD)
        cases = [(n, [n]) for n in ("SIGTERM", "SIGINT", "SIGHUP", "SIGQUIT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGRTMIN")]
        cases += [("SIGINT and SIGQUIT ignored at the start", ["SIGQUIT"]), ("SIGTERM then SIGINT 2 ms later", ["SIGTERM", "SIGINT"])]
        for i, (name, sigs) in enumerate(cases):
            with self.subTest(case=name):
                pidfile = os.path.join(d, "tool%d.pid" % i)
                ign = (lambda: [signal.signal(s, signal.SIG_IGN) for s in (signal.SIGINT, signal.SIGQUIT)]) if "ignored" in name else None
                p = subprocess.Popen([sys.executable, "-I", "-B", child, GATE, pidfile], stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, preexec_fn=ign)
                tool = None
                try:
                    for _ in range(400):
                        if os.path.isfile(pidfile):
                            break
                        time.sleep(0.05)
                    self.assertTrue(os.path.isfile(pidfile), "the tool did not start")
                    with io.open(pidfile) as f:
                        tool = int(f.read().strip())
                    self.assertTrue(running(tool))
                    for k, s in enumerate(sigs):
                        if k:
                            time.sleep(0.002)
                        os.kill(p.pid, getattr(signal, s))
                    try:
                        out = p.communicate(timeout=30)[0].decode("utf-8", "replace")
                    except subprocess.TimeoutExpired:
                        p.kill()
                        p.communicate()
                        self.fail("the gate did not end in 30 s after %s" % " and ".join(sigs))
                    lines = out.splitlines()
                    codes = [128 + getattr(signal, s) for s in sigs]
                    self.assertIn(p.returncode, codes, out)
                    took = [s for s in sigs if 128 + getattr(signal, s) == p.returncode][0]
                    self.assertEqual(lines[-1:], ["GATE D: NOT PASSED"], out)
                    self.assertEqual([l for l in lines if l.startswith("FAIL")],
                                     ["FAIL   G2        the gate was sent %s: it ended every tool it had started and stops" % took], out)
                    self.assertNotIn("Traceback", out)
                    self.assertFalse(running(tool), "the tool the gate started runs on after the gate ended")
                finally:
                    if p.poll() is None:
                        p.kill()
                        p.communicate()
                    if tool is not None and running(tool):
                        os.kill(tool, signal.SIGKILL)       # the process this test recorded

    @unittest.skipUnless(sys.platform.startswith("linux"), "needs process groups and /proc")
    def test_a10_a_signal_between_the_start_and_the_record_waits_for_the_record(self):
        # the signal lands after the fork and before the group is recorded (WD9's race, made certain): it must be taken
        # only once the group is in _LIVE, so the handler ends it
        started = []
        real = subprocess.Popen

        def popen_then_signal(*a, **k):
            p = real(*a, **k)
            started.append(p.pid)
            os.kill(os.getpid(), signal.SIGUSR1)       # Python runs a handler for a signal to itself before kill returns
            return p
        old = signal.signal(signal.SIGUSR1, C._on_signal)
        try:
            with mock.patch.object(C.subprocess, "Popen", popen_then_signal):
                with self.assertRaises(C.Signalled) as cm:
                    C.tool_run(["sleep", "300"], timeout=60)
            self.assertEqual(cm.exception.signum, signal.SIGUSR1)
            self.assertEqual(len(started), 1)
            for _ in range(40):
                if not running(started[0]):
                    break
                time.sleep(0.05)
            self.assertFalse(running(started[0]), "the tool started just before the signal was not ended")
        finally:
            signal.signal(signal.SIGUSR1, old)
            for pid in started:
                C._LIVE.discard(pid)
                try:
                    os.killpg(pid, signal.SIGKILL)
                except OSError:
                    pass

    @unittest.skipUnless(sys.platform.startswith("linux"), "needs /proc")
    def test_a10_a_tool_starts_with_no_caught_signal_held_off(self):
        r = C.tool_run(["cat", "/proc/self/status"], timeout=20)
        line = [l for l in r.stdout.decode().splitlines() if l.startswith("SigBlk:")][0]
        mask = int(line.split(":")[1].strip(), 16)
        self.assertEqual([s for s in C.CAUGHT if mask >> (s - 1) & 1], [])

    def test_a10_the_signals_the_gate_catches(self):
        names = caught_names()
        for n in ("SIGTERM", "SIGINT", "SIGHUP", "SIGQUIT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGABRT", "SIGTRAP", "SIGSYS",
                  "SIGVTALRM", "SIGPROF", "SIGIO", "SIGPWR", "SIGXCPU", "SIGSTKFLT", "SIGRTMIN", "SIGRTMAX"):
            if hasattr(signal, n):
                with self.subTest(caught=n):
                    self.assertIn(n, names)
        for n in ("SIGSEGV", "SIGBUS", "SIGILL", "SIGFPE", "SIGPIPE", "SIGXFSZ", "SIGKILL", "SIGSTOP", "SIGCHLD", "SIGCONT",
                  "SIGURG", "SIGWINCH", "SIGTSTP", "SIGTTIN", "SIGTTOU"):
            if hasattr(signal, n):
                with self.subTest(left=n):
                    self.assertNotIn(n, names)
        if hasattr(signal, "SIGRTMIN"):
            rt = list(range(int(signal.SIGRTMIN), int(signal.SIGRTMAX) + 1))
            self.assertEqual([s for s in rt if s not in C.CAUGHT], [])

    def test_a10_a_second_signal_is_not_taken(self):
        ended = []
        with mock.patch.object(C, "end_all_groups", lambda: ended.append(1)):
            C._TAKEN[:] = [signal.SIGTERM]
            try:
                r = C._on_signal(signal.SIGINT, None)
            except C.Signalled:
                self.fail("a second signal was taken while the first was handled")
            self.assertIsNone(r)
            C._TAKEN[:] = [0]                       # the gate's work is done
            try:
                C._on_signal(signal.SIGTERM, None)
            except C.Signalled:
                self.fail("a signal after the verdict was taken")
        self.assertEqual(ended, [])

    @unittest.skipUnless(os.name == "posix", "the wait is POSIX's")
    def test_a10_end_group_waits_until_the_group_is_gone_and_no_longer_than_10_s(self):
        clock = [0.0]
        calls = []

        def advance(s):
            clock[0] += s
        for name, left, want_calls, want_clock in (("the group ends after three looks", 3, 4, (0.14, 0.16)),
                                                   ("the group never ends", None, None, (10.0, 10.06))):
            with self.subTest(case=name):
                clock[0] = 0.0
                del calls[:]

                def look(pgid):
                    calls.append(clock[0])
                    return [4242] if left is None or len(calls) <= left else []
                with mock.patch.object(C.os, "killpg", lambda *a: None), mock.patch.object(C, "_group_running", look), \
                        mock.patch.object(C.time, "monotonic", lambda: clock[0]), mock.patch.object(C.time, "sleep", advance):
                    C.end_group(4242)
                if want_calls is not None:
                    self.assertEqual(len(calls), want_calls)
                self.assertGreaterEqual(clock[0], want_clock[0])
                self.assertLessEqual(clock[0], want_clock[1])
                self.assertNotIn(4242, C._LIVE)

    @unittest.skipUnless(sys.platform.startswith("linux"), "needs process groups and /proc")
    def test_a10_group_running_reads_the_group_not_the_parent(self):
        # sh leads the group; its subshell is sh's child; sleep is the subshell's child: all three are of the group, and
        # only one of them has the leader as its parent
        p = subprocess.Popen(["sh", "-c", "(sleep 301; true); true"], start_new_session=True)
        try:
            got = []
            for _ in range(100):
                got = C._group_running(p.pid)
                if len(got) >= 3:
                    break
                time.sleep(0.05)
            self.assertEqual(len(got), 3, got)
            self.assertIn(p.pid, got)
            self.assertEqual({proc_groups()[q][1] for q in got}, {p.pid})
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            p.wait(10)

    # ---- B: every tool has its limit, and the four programs are found once ----
    def test_b10_every_tool_has_a_limit_and_the_programs_are_found_once(self):
        calls, looked = [], []

        def fake(cmd, cwd=None, timeout=None):
            calls.append((os.path.basename(cmd[0]), cmd[1], timeout, len(looked)))
            o = {"-V": {"iverilog": b"Icarus Verilog version 14.0 (devel) (test)", "yosys": b"Yosys 0.71 (test)"}}
            return subprocess.CompletedProcess(cmd, 0, o.get(cmd[1], {}).get(os.path.basename(cmd[0]), b""), None)

        def which(n):
            looked.append(n)
            return "/fake/" + n
        rc, out, err = Round9.gate_with(self, AUTH, ["--stub", "--rtl", os.path.join(GATE, "stubs", "pass"), "--only", "T"],
                                        tool_run=fake, which=which)
        self.assertEqual(sorted(looked), ["iverilog", "vvp", "yosys", "yosys-config"], out)
        self.assertEqual([c[:2] for c in calls], [("iverilog", "-V"), ("yosys", "-V"), ("yosys-config", "--datdir")], out)
        for name, flag, timeout, seen in calls:
            with self.subTest(tool=name):
                self.assertEqual(timeout, AUTH["gate_choices"]["time_limits_s"]["compile_s"])
                self.assertEqual(seen, 4)               # every program was found before the first was started

    # ---- C: reals made by a declaration; rule 12's table row by row; rule 10's letters and its exact edge ----
    def test_c10_rule_12_refuses_a_real_made_by_a_declaration(self):
        for src, word in (("module m; localparam real P = 3; endmodule\n", "real"),
                          ("module m; parameter real P = 3; endmodule\n", "real"),
                          ("module m(input c); real v; always @(posedge c) v = 3; endmodule\n", "real"),
                          ("module m; realtime t; endmodule\n", "realtime"),
                          ("module m; shortreal s; endmodule\n", "shortreal")):
            with self.subTest(src=src):
                self.assertEqual(Round9.scan_one(self, src)[0], "FAIL")
                self.assertIn("a.v: a declaration by %s: no real is allowed" % word, SourceScan.text)
        for src in ("module m; reg real_x; wire x_real; endmodule\n", "module m; // a real number is refused\nendmodule\n",
                    "module m; /* realtime */ endmodule\n", "module m; wire realtimer; endmodule\n"):
            with self.subTest(src=src):
                self.assertEqual(Round9.scan_one(self, src)[0], "PASS", SourceScan.text[:300])

    def test_c10_rule_12_every_row_of_the_readme_table(self):
        # the README's table under rule 12, row by row: (row, text, the reals the scan must read in it)
        taken = [("digits, a point and digits", "1.5", ["1.5"]), ("", "0.5", ["0.5"]), ("", "1.0", ["1.0"]),
                 ("", "2147483648.0", ["2147483648.0"]),
                 ("with an exponent", "3.7E-1", ["3.7E-1"]), ("", "1.5e+1", ["1.5e+1"]), ("", "1.0e2", ["1.0e2"]),
                 ("digits and an exponent", "1e3", ["1e3"]), ("", "1E3", ["1E3"]), ("", "2e-3", ["2e-3"]), ("", "1e10", ["1e10"]),
                 ("underscores", "1_0.5", ["1_0.5"]), ("", "1.0_5", ["1.0_5"]), ("", "1_0e3", ["1_0e3"]),
                 ("in an expression", "a + 1.5", ["1.5"]), ("in a delay", "#1.5", ["1.5"]),
                 ("a range", "[1.5:0]", ["1.5"]), ("a time literal", "#1.5ns", ["1.5"])]
        not_taken = [("a based literal with e", "'h1e3"), ("", "12'h1E3"), ("digits in a name", "a1e3"),
                     ("a timescale", "`timescale 1ns/1ps"), ("1.", "1."), (".5", ".5")]
        for row, text, want in taken:
            with self.subTest(taken=text):
                self.assertEqual(C.real_literals(text), want)
        for row, text in not_taken:
            with self.subTest(not_taken=text):
                self.assertEqual(C.real_literals(text), [])
        with self.subTest(not_taken="a number in a comment"):
            self.assertEqual(C.real_literals(C.strip_comments("// version 1.5\n")), [])
        for where, src in (("an expression", "module m(input [7:0] a, output [7:0] y); assign y = a + 1.5; endmodule\n"),
                           ("a range", "module m; wire [1.5:0] w; endmodule\n"),
                           ("a time literal", "module m(input c, input d, output reg q); always @(posedge c) q <= #1.5ns d; endmodule\n"),
                           ("underscores after the point", "module m; localparam P = 1.0_5; endmodule\n")):
            with self.subTest(scan=where):
                self.assertEqual(Round9.scan_one(self, src)[0], "FAIL")
                self.assertIn("the real literal", SourceScan.text)

    def test_c10_rule_10_upper_case_letters_and_the_exact_edge(self):
        cases = [("'B" + "X" * 32, "FAIL"), ("'B" + "Z" * 31, "PASS"), ("'O" + "X" * 11, "FAIL"), ("'O" + "Z" * 10, "PASS"),
                 ("'H" + "X" * 8, "FAIL"), ("'H" + "Z" * 7, "PASS"), ("'SH" + "X" * 8, "FAIL"), ("'D" + "X", "PASS"),
                 ("'hXXXX_XXXX", "FAIL"), ("'hzzz_zzzz", "PASS"),
                 # known digits, exactly at the edge: 2^31 - 1 needs 31 bits (taken), 2^31 needs 32 (refused)
                 ("'o17777777777", "PASS"), ("'o20000000000", "FAIL"), ("'O17777777777", "PASS"), ("'O20000000000", "FAIL"),
                 ("'h7FFF_FFFF", "PASS"), ("'h8000_0000", "FAIL"), ("'H7fff_ffff", "PASS"), ("'H8000_0000", "FAIL"),
                 ("'b" + "1" * 31, "PASS"), ("'b1" + "0" * 31, "FAIL"), ("2147483647", "PASS"), ("2147483648", "FAIL")]
        for lit, want in cases:
            with self.subTest(lit=lit):
                self.assertEqual(Round9.scan_one(self, "module m; localparam [63:0] P = %s; endmodule\n" % lit)[0], want, SourceScan.text[:300])

    def test_c10_no_stub_declares_a_real(self):
        found = []
        for d, _, files in os.walk(os.path.join(GATE, "stubs")):
            for f in files:
                if f.endswith(".v"):
                    with io.open(os.path.join(d, f), encoding="utf-8", errors="replace") as fh:
                        if C.real_declarations(C.strip_comments(fh.read())):
                            found.append(f)
        self.assertEqual(found, [])

    # ---- D: the settings at both ends ----
    def settings_case(self, change):
        a = json.loads(json.dumps(AUTH))
        change(a["gate_choices"])
        return a

    def test_d10_each_setting_at_its_ends(self):
        g0 = AUTH["gate_choices"]
        most_s, most_bits = g0["time_limits_s"]["most_s"], g0["rule_10"]["most_bits"]

        def lim(k, v):
            return lambda g: g["time_limits_s"].__setitem__(k, v)

        def all_lims(v, most=None):
            def f(g):
                for k in ("simulation_s", "compile_s", "yosys_s"):
                    g["time_limits_s"][k] = v
                if most is not None:
                    g["time_limits_s"]["most_s"] = most
            return f

        def r10(k, v, other=None):
            def f(g):
                g["rule_10"][k] = v
                if other:
                    g["rule_10"].update(other)
            return f

        def rng(n, k, v):
            return lambda g: g["pass_line_ranges"][n].__setitem__(k, v)
        taken, refused = [], []
        for k in ("simulation_s", "compile_s", "yosys_s"):
            taken += [(k + " at 1", lim(k, 1)), (k + " at most_s", lim(k, most_s))]
            refused += [(k + " at 0", lim(k, 0), "time_limits_s.%s is 0: it must be 1 or more" % k),
                        (k + " above most_s", lim(k, most_s + 1), "time_limits_s.%s is %d: it must be %d or less" % (k, most_s + 1, most_s))]
        taken += [("most_s at 1", all_lims(1, 1)), ("most_s at Python's greatest wait", all_lims(900, C.WAIT_MOST_S))]
        refused += [("most_s at 0", all_lims(1, 0), "time_limits_s.most_s is 0: it must be 1 or more"),
                    ("most_s above Python's greatest wait", all_lims(900, C.WAIT_MOST_S + 1),
                     "time_limits_s.most_s is %d: it must be %d or less" % (C.WAIT_MOST_S + 1, C.WAIT_MOST_S)),
                    ("most_s 10^20", all_lims(900, 10 ** 20), "time_limits_s.most_s is %d: it must be" % 10 ** 20)]
        taken += [("max_bits at 1", r10("max_bits", 1)), ("max_bits at most_bits", r10("max_bits", most_bits)),
                  ("most_bits at 1", r10("most_bits", 1, {"max_bits": 1})), ("most_bits at its greatest", r10("most_bits", C.WHOLE_MOST))]
        refused += [("max_bits at 0", r10("max_bits", 0), "rule_10.max_bits is 0: it must be 1 or more"),
                    ("max_bits above most_bits", r10("max_bits", most_bits + 1), "rule_10.max_bits is %d: it must be %d or less" % (most_bits + 1, most_bits)),
                    ("max_bits 10^6", r10("max_bits", 10 ** 6), "rule_10.max_bits is 1000000: it must be %d or less" % most_bits),
                    ("most_bits at 0", r10("most_bits", 0), "rule_10.most_bits is 0: it must be 1 or more"),
                    ("most_bits above its greatest", r10("most_bits", C.WHOLE_MOST + 1), "rule_10.most_bits is %d: it must be %d or less" % (C.WHOLE_MOST + 1, C.WHOLE_MOST))]
        for n in C.PASS_LINES:
            taken += [(n + " min at its least", rng(n, "min", C.WHOLE_LEAST)), (n + " max at its greatest", rng(n, "max", C.WHOLE_MOST)),
                      (n + " min equal to max", rng(n, "min", g0["pass_line_ranges"][n]["max"]))]
            refused += [(n + " min below its least", rng(n, "min", C.WHOLE_LEAST - 1), "pass_line_ranges.%s.min is %d: it must be %d or more" % (n, C.WHOLE_LEAST - 1, C.WHOLE_LEAST)),
                        (n + " max below its least", rng(n, "max", C.WHOLE_LEAST - 1), "pass_line_ranges.%s.max is %d: it must be %d or more" % (n, C.WHOLE_LEAST - 1, C.WHOLE_LEAST)),
                        (n + " max above its greatest", rng(n, "max", C.WHOLE_MOST + 1), "pass_line_ranges.%s.max is %d: it must be %d or less" % (n, C.WHOLE_MOST + 1, C.WHOLE_MOST)),
                        (n + " min above its greatest", rng(n, "min", C.WHOLE_MOST + 1), "pass_line_ranges.%s.min is %d: it must be %d or less" % (n, C.WHOLE_MOST + 1, C.WHOLE_MOST)),
                        (n + " min one above max", rng(n, "min", g0["pass_line_ranges"][n]["max"] + 1), "pass_line_ranges.%s has min %d above max" % (n, g0["pass_line_ranges"][n]["max"] + 1))]
        for name, change in taken:
            with self.subTest(taken=name):
                try:
                    C.load_settings(self.settings_case(change))
                except C.BadChoice as e:
                    self.fail("refused: %s" % e)
        for name, change, want in refused:
            with self.subTest(refused=name):
                with self.assertRaises(C.BadChoice) as cm:
                    C.load_settings(self.settings_case(change))
                self.assertIn(want, str(cm.exception))

    def test_d10_keys_blocks_and_reasons_refused_by_name(self):
        refused = []
        for block in ("time_limits_s", "rule_10", "pass_line_ranges"):
            refused += [(block + " an unknown key", lambda g, b=block: g[b].__setitem__("simulation", 900),
                         "gate_choices.%s has a key the gate does not know: simulation" % block),
                        (block + " a list", lambda g, b=block: g.__setitem__(b, [1, 2]), "gate_choices has no object %s" % block),
                        (block + " a string", lambda g, b=block: g.__setitem__(b, "x"), "gate_choices has no object %s" % block)]
        for block in ("time_limits_s", "rule_10"):
            refused += [(block + " why absent", lambda g, b=block: g[b].pop("why"), "gate_choices.%s gives no why" % block),
                        (block + " why blank", lambda g, b=block: g[b].__setitem__("why", "  "), "gate_choices.%s gives no why" % block),
                        (block + " why a number", lambda g, b=block: g[b].__setitem__("why", 5), "gate_choices.%s gives no why" % block)]
        refused += [("time_limits_s most_s absent", lambda g: g["time_limits_s"].pop("most_s"), "time_limits_s has no most_s"),
                    ("rule_10 most_bits absent", lambda g: g["rule_10"].pop("most_bits"), "rule_10 has no most_bits")]
        for n in C.PASS_LINES:
            refused += [(n + " a list", lambda g, n=n: g["pass_line_ranges"].__setitem__(n, [1, 20]), "pass_line_ranges has no object %s" % n),
                        (n + " a string", lambda g, n=n: g["pass_line_ranges"].__setitem__(n, "1 to 20"), "pass_line_ranges has no object %s" % n),
                        (n + " an unknown key", lambda g, n=n: g["pass_line_ranges"][n].__setitem__("mx", 3), "pass_line_ranges.%s has a key the gate does not know: mx" % n)]
        for name, change, want in refused:
            with self.subTest(refused=name):
                with self.assertRaises(C.BadChoice) as cm:
                    C.load_settings(self.settings_case(change))
                self.assertIn(want, str(cm.exception))

    def test_d10_authority_json_is_read_once(self):
        # with gate_choices absent or not an object, or authority.json not an object, the setting named is gate_choices,
        # and the file is not read a second time
        def no_open(*a, **k):
            raise AssertionError("authority.json was read a second time")
        for name, auth in (("gate_choices absent", {}), ("gate_choices a list", {"gate_choices": [1]}), ("not an object", [1, 2])):
            with self.subTest(case=name):
                with mock.patch.object(C.io, "open", no_open):
                    with self.assertRaises(C.BadChoice) as cm:
                        C.load_settings(auth)
                self.assertEqual(str(cm.exception), "authority.json has no object gate_choices")

    @unittest.skipUnless(os.name == "posix", "the wait's ceiling is measured on POSIX")
    def test_d10_the_greatest_limit_python_can_wait(self):
        # WAIT_MOST_S is Python's own ceiling: a wait of it is taken, one second more raises OverflowError
        r = C.tool_run(["true"], timeout=C.WAIT_MOST_S)
        self.assertEqual(r.returncode, 0)
        with self.assertRaises(OverflowError):
            C.tool_run(["sleep", "0.5"], timeout=C.WAIT_MOST_S + 1)

    def test_d10_targets_or_pass_lines_not_an_object(self):
        for name, t, want in (("the file a list", [1, 2], "spec/targets.json is not an object"),
                              ("the file a string", "x", "spec/targets.json is not an object"),
                              ("pass_lines a list", {"pass_lines": [1]}, "spec/targets.json pass_lines is not an object"),
                              ("pass_lines a number", {"pass_lines": 5}, "spec/targets.json pass_lines is not an object"),
                              ("pass_lines null", {"pass_lines": None}, "spec/targets.json pass_lines is not an object")):
            with self.subTest(case=name):
                kept = list(C.LINES)
                out = io.StringIO()
                try:
                    with contextlib.redirect_stdout(out):
                        try:
                            ok = C.check_pass_lines(t, AUTH["gate_choices"]["pass_line_ranges"])
                        except Exception as e:      # a crash is the fault this test holds: it fails, not errors
                            self.fail("check_pass_lines crashed: %r" % e)
                finally:
                    C.LINES[:] = kept
                self.assertFalse(ok)
                self.assertEqual(out.getvalue(), "FAIL   P0        %s, so the gate cannot judge: it stops\n" % want)

    def test_d10_a_monitor_line_of_another_form_is_refused(self):
        good = "Q 0 7f 00000000 0\nQ 1 7f 00000000 1\nQ 2 7f 00000000 1\nQ 3 7f 00000000 1\n"
        self.assertEqual(G.judge_synced_stays(good, 3), [])
        for name, bad in (("a field more", "Q 2 7f 00000000 1 9"), ("a field less", "Q 2 7f 1"), ("a field more, later", "Q 7 7f 00000000 1 1")):
            with self.subTest(case=name):
                text = good + bad + "\n"
                self.assertEqual(G.judge_synced_stays(text, 3), ["the monitor printed a line that is not 'Q <cycle> <word> <count> <synced>': %s" % G.cut_text(bad, 40)])

    # ---- G: what the gate can be made to run as code ----
    def test_g10_the_gate_loads_its_own_modules_by_path(self):
        for f in ("check.py", "make_vectors.py"):
            with self.subTest(file=f):
                with io.open(os.path.join(GATE, f), encoding="utf-8") as fh:
                    src = fh.read()
                self.assertEqual(re.findall(r"sys\.path\.(?:insert|append|extend)|sys\.path\s*[+]?=", src), [])
                self.assertEqual(re.findall(r"^\s*(?:import|from)\s+(?:gatelib|table8b10b)\b", src, re.M), [])
        self.assertEqual(os.path.realpath(C.G.__file__), os.path.realpath(os.path.join(GATE, "gatelib.py")))
        self.assertEqual(os.path.realpath(C.T.__file__), os.path.realpath(os.path.join(GATE, "table8b10b.py")))

    @unittest.skipUnless(IVERILOG and shutil.which("yosys") and sys.platform.startswith("linux"), "needs the image's tools")
    def test_g10_a_module_planted_by_a_parcel_is_not_loaded(self):
        tree = tempfile.mkdtemp(dir=_TMP)
        cwd = tempfile.mkdtemp(dir=_TMP)
        marks = tempfile.mkdtemp(dir=_TMP)
        for d in ("rtl/gate", "spec", "third_party"):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(tree, d), ignore=shutil.ignore_patterns("__pycache__", "tests"))
        places = (("rtl/gate", os.path.join(tree, "rtl", "gate")), ("the tree's top", tree), ("the working directory", cwd))
        for place, d in places:
            for n in PLANT_NAMES + ("sitecustomize", "usercustomize"):
                with io.open(os.path.join(d, n + ".py"), "w", encoding="utf-8") as f:
                    f.write("open(%r, 'w').close()\n" % os.path.join(marks, place.replace(" ", "_").replace("/", "_") + "." + n))
        script = os.path.join(tree, "rtl", "gate", "check.py")
        args = ["--stub", "--rtl", os.path.join(tree, "rtl", "gate", "stubs", "pass"), "--only", "T"]
        for how, flags in (("python3 -I -B", ["-I", "-B"]), ("as gates/run starts it", ["-I", "-B", "-X", "pycache_prefix=" + os.path.join(_TMP, "pyc")]),
                           ("python3 -B, without -I", ["-B"])):
            with self.subTest(started=how):
                # env/run gives every process in the image PYTHONSAFEPATH=1, and with it a Python started without -I
                # does not put the script's directory first. This test's third start is the one where Python does
                # (a shell with no such setting), so the setting is taken out of the child's environment; -I does
                # not read it, so the two starts with -I are what they were
                env = dict((k, v) for k, v in os.environ.items() if k != "PYTHONSAFEPATH")
                r = subprocess.run([sys.executable] + flags + [script] + args, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
                out = r.stdout.decode("utf-8", "replace")
                loaded = sorted(os.listdir(marks))
                if "-I" in flags:
                    self.assertEqual(loaded, [], out[-800:])
                    self.assertEqual(out.splitlines()[-1], "GATE D: part run (T), no pass given", out[-800:])
                else:
                    # without -I Python itself puts rtl/gate/ first: the gate looks before it imports and stops; what
                    # Python loads at its own start (sitecustomize, before any line of the gate) is the README's limit
                    self.assertEqual([m for m in loaded if not m.endswith(("sitecustomize", "usercustomize"))], [], out[-800:])
                    self.assertEqual(r.returncode, 2, out[-800:])
                    self.assertTrue(out.startswith("FAIL   G3        the import path holds "), out[-800:])
                    self.assertNotIn("GATE D:", out)
                for m in loaded:
                    os.remove(os.path.join(marks, m))
        # the image's path holds a relative entry (a package's import hook): a directory of that name where the gate is
        # started would be read as a place of modules, so the gate stops (Python itself reads sitecustomize from there
        # at its start, before the gate's first line: the README's limit, not planted here)
        probe = subprocess.run([sys.executable, "-I", "-c", "import sys, json; print(json.dumps(sys.path))"], stdout=subprocess.PIPE)
        for h in [p for p in json.loads(probe.stdout.decode()) if p and not os.path.isabs(p)]:
            with self.subTest(started="python3 -I -B, a directory named %s where it starts" % h):
                hd = os.path.join(cwd, h)
                os.makedirs(hd)
                for n in PLANT_NAMES:
                    with io.open(os.path.join(hd, n + ".py"), "w", encoding="utf-8") as f:
                        f.write("open(%r, 'w').close()\n" % os.path.join(marks, "hook." + n))
                r = subprocess.run([sys.executable, "-I", "-B", script] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
                out = r.stdout.decode("utf-8", "replace")
                self.assertEqual(sorted(os.listdir(marks)), [], out[-800:])
                self.assertEqual(r.returncode, 2, out[-800:])
                self.assertTrue(out.startswith("FAIL   G3        the import path holds %s" % ascii(h)), out[-800:])
                shutil.rmtree(hd)


if __name__ == "__main__":
    unittest.main()
