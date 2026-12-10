"""Tests of the gate of parcel D, with no simulator: they feed the gate's judging functions results that are right and
results that are wrong in one way each, and the table checks a damaged table. Quick (a few seconds).

    python -I -m unittest discover -s rtl/gate/tests -t . -q

The directory under test is rtl/gate, or the one named by GATE_D_DIR (rtl/gate/tests/mutate.py uses that to run these
tests against a copy of the gate with one deliberate break in it). The runs that need the image are the gate's own
controls (rtl/gate/controls/).
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.environ.get("GATE_D_DIR") or os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, GATE)

import gatelib as G  # noqa: E402
import table8b10b as T  # noqa: E402
import check as C  # noqa: E402

def jload(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


AUTH = jload(os.path.join(GATE, "authority.json"))
TABLE_PATH = os.path.join(ROOT, "third_party", "8b10b", "8b10b_a.mem")
RAW, ROWS, PROBLEMS = T.load(TABLE_PATH)
TABLE = T.Table(ROWS)
TARGETS = jload(os.path.join(ROOT, "spec", "targets.json"))
NAMES = lambda k, b: T.sym_name(k, b)


def table_text(rows_text):
    return "\n".join(rows_text).encode("ascii")


def lines_of_raw():
    return RAW.decode("ascii").split("\n")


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
        self.assertEqual(PROBLEMS, [])
        self.assertEqual(len(ROWS), 268)
        for name, ok, detail in T.check_rows(ROWS, AUTH["table"]["control_bytes"]):
            self.assertTrue(ok, (name, detail))
        self.assertEqual(T.construction_differences(ROWS, AUTH["sub_blocks"]), [])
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
        # swap the two columns' words of one symbol that has different words in the two columns: weights stay right
        # in that the RD- word keeps 5 or 6 ones only if we take care; D7.x's RD- and RD+ words are 111000 and 000111
        ln = lines_of_raw()
        i = 7
        r = ln[i]
        # give D7.0 the RD- word of D7.1 with the RD- word's last four bits of D7.0: still weight 6, still unique
        bad = r[:9] + r[9:15] + "1101" + r[19:]
        ln[i] = bad
        rows, _ = self.reparse(ln)
        res = {n: (ok, d) for n, ok, d in T.check_rows(rows, AUTH["table"]["control_bytes"])}
        diff = T.construction_differences(rows, AUTH["sub_blocks"])
        self.assertTrue(diff or not res["weights"][0] or not res["unique"][0])

    def test_flag_differences_are_reported(self):
        ln = lines_of_raw()
        r = ln[216]
        ln[216] = r[:29] + ("0" if r[29] == "1" else "1")
        rows, _ = self.reparse(ln)
        self.assertEqual(T.flag_report(rows), ["D24.6"])

    def test_bounds_from_the_table(self):
        run, peak, false = T.table_bounds(TABLE)
        self.assertEqual((run, peak), (5, 3))
        self.assertTrue(false and all(a == "K28.7" for a, _ in false))


class Bounds(unittest.TestCase):
    """The figures the gate derives from the table, worked a second way with none of table8b10b.py's code."""

    def test_run_and_sum_by_regex_and_accumulate(self):
        import itertools
        import re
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
        self.assertEqual((best_run, best_sum), (5, 3))
        self.assertEqual(T.table_bounds(TABLE)[:2], (best_run, best_sum))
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

    def test_disparity_error_not_flagged(self):
        rows = good_d_rows()
        rows[self.index_of("disp")][6] = "0"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D3"][0])

    def test_disparity_error_flagged_as_code_error(self):
        rows = good_d_rows()
        i = self.index_of("disp")
        rows[i][5], rows[i][6] = "1", "0"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D3"][0])

    def test_disparity_error_loses_the_byte(self):
        rows = good_d_rows()
        i = self.index_of("disp")
        rows[i][3] = "0"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D3"][0])

    def test_wrong_byte_and_wrong_k(self):
        rows = good_d_rows()
        i = self.index_of("ok")
        rows[i][3] = str((int(rows[i][3]) + 1) % 256)
        self.assertTrue(G.judge_decoder(rows, TABLE)["D1"][0])
        rows = good_d_rows()
        rows[i][4] = str(1 - int(rows[i][4]))
        self.assertTrue(G.judge_decoder(rows, TABLE)["D1"][0])

    def test_valid_word_flagged(self):
        rows = good_d_rows()
        i = self.index_of("ok")
        rows[i][6] = "1"
        self.assertTrue(G.judge_decoder(rows, TABLE)["D1"][0])

    def test_wrong_next_disparity(self):
        rows = good_d_rows()
        i = self.index_of("ok")
        rows[i][7] = str(1 - int(rows[i][7]))
        self.assertTrue(G.judge_decoder(rows, TABLE)["D4"][0])


class Streams(unittest.TestCase):
    def test_chain(self):
        for W in (10, 20, 40):
            rng = G.Rng(5)
            syms, stim, line, _ = G.make_chain_stimulus(TABLE, rng, 600, 6, W)
            n = len(stim)
            smp = {"C": {t: (line[t], 0, 0) for t in range(n)}, "A": {t: (stim[t], 0, 0) for t in range(n)}, "B": {t: (stim[t], 0, 0) for t in range(n)}}
            r = G.judge_chain(smp, syms, stim, line, W, n)
            self.assertEqual(r, {"S1": [], "S2": [], "S3": []})
            smp["C"][3] = (line[3] ^ 1, 0, 0)
            self.assertTrue(G.judge_chain(smp, syms, stim, line, W, n)["S1"])
            smp["A"][4] = (stim[4], 1, 0)
            self.assertTrue(G.judge_chain(smp, syms, stim, line, W, n)["S2"])
            smp["B"][5] = (stim[5] ^ 1, 0, 0)
            self.assertTrue(G.judge_chain(smp, syms, stim, line, W, n)["S3"])

    def test_line_bounds_hold_for_the_table_and_fail_for_others(self):
        rng = G.Rng(9)
        syms = G.random_symbols(rng, TABLE, 3000, 6)
        words, _ = G.encode_symbols(TABLE, syms)
        bad, run, peak = G.judge_line_stream(G.stream_of(words), 5, 3)
        self.assertEqual(bad, [])
        self.assertEqual((run, peak), (5, 3))
        # a run of six ones across two words, each word otherwise right (the sum limit is lifted so only the run can fail)
        self.assertTrue(G.judge_line_stream("0000011111" + "1000001111", 5, 100)[0])
        self.assertEqual(G.judge_line_stream("0000011111" + "0000011111", 5, 100)[0], [])
        # the sum after a word is not +-1 (the run limit is lifted)
        self.assertTrue(G.judge_line_stream("1" * 5 + "0" * 3 + "1" * 2, 100, 100)[0])
        # the running sum goes beyond the table's
        self.assertTrue(G.judge_line_stream("0000011111" + "0000011111", 100, 3)[0])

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

    def fix(self, run, W):
        # what the stub's aligner does: the comma's word is seen a cycle later, the first window starts on the grid
        # in the comma's word, and the windows go on consecutively
        c = run["c"]
        s0 = (c // W) * W + (c % W) % 10
        first = c // W + 2
        out = []
        for t in range(len(run["words"])):
            if t < first:
                out.append((0, 0))
            else:
                st = s0 + (t - first + 1) * W
                out.append((1, G.window(run["stream"], st, W)) if st + W <= len(run["stream"]) else (1, None))
        return out

    def test_good_reference_passes(self):
        for W, run in self.runs():
            samples = self.fix(run, W)
            # drop the tail where the window would run off the stream
            n = max(t for t, (a, d) in enumerate(samples) if d is not None or a == 0) + 1
            samples = samples[:n]
            self.assertEqual(G.judge_align(dict(run, words=run["words"][:n]), samples, W, 4), [], (W, run["c"]))

    def test_too_early_late_dropped_and_shifted(self):
        W = 20
        run = G.make_align_run(TABLE, G.Rng(8), "K28.5", W, 4, 3, 1200, AUTH["gate_choices"]["alignment"], 6)
        self.assertEqual((run["c"] + 6) // W, 2)
        good = self.fix(run, W)
        n = max(t for t, (a, d) in enumerate(good) if d is not None or a == 0) + 1
        good = good[:n]
        r = dict(run, words=run["words"][:n])
        tc = (run["c"] + 6) // W
        # aligned before the comma has arrived
        early = [(1, d) if t < tc else (a, d) for t, (a, d) in enumerate(good)]
        self.assertTrue(G.judge_align(r, early, W, 4))
        # not aligned within the line
        late = [(0, 0) if t < tc + 6 else (a, d) for t, (a, d) in enumerate(good)]
        self.assertTrue(G.judge_align(r, late, W, 4))
        # falls out of alignment
        first = next(t for t, (a, _) in enumerate(good) if a == 1)
        fall = list(good)
        fall[first + 3] = (0, 0)
        self.assertTrue(G.judge_align(r, fall, W, 4))
        # a window one bit off
        off = [(a, (d >> 1) | ((d & 1) << (W - 1)) if a == 1 else d) for a, d in good]
        self.assertTrue(G.judge_align(r, off, W, 4))
        # undriven
        x = list(good)
        x[first + 1] = (None, None)
        self.assertTrue(G.judge_align(r, x, W, 4))
        # undriven before it locks
        y = list(good)
        y[0] = (None, None)
        self.assertTrue(G.judge_align(r, y, W, 4))
        # never
        self.assertTrue(G.judge_align(r, [(0, 0)] * n, W, 4))

    def test_data_only(self):
        rng = G.Rng(11)
        run = G.make_align_run(TABLE, rng, "data", 20, 5, 0, 1200, AUTH["gate_choices"]["alignment"], 6)
        self.assertIsNone(run["c"])
        n = len(run["words"])
        self.assertEqual(G.judge_align(run, [(0, 0)] * n, 20, 4), [])
        bad = [(0, 0)] * n
        bad[10] = (1, 5)
        self.assertTrue(G.judge_align(run, bad, 20, 4))

    def test_streams_hold_only_aligned_commas(self):
        rng = G.Rng(2)
        for kind in ("K28.5", "K28.1", "data"):
            for W in (10, 40):
                for drop in range(0, W, 7):
                    for extra in range(W // 10):
                        run = G.make_align_run(TABLE, rng, kind, W, drop, extra, 1200 // W * W, AUTH["gate_choices"]["alignment"], 6)
                        found = G.commas_in(run["stream"])
                        if kind == "data":
                            self.assertEqual(found, [])
                        else:
                            self.assertTrue(found and all((p - found[0]) % 10 == 0 for p in found))
                            self.assertEqual(found[0], run["c"])


class Prbs(unittest.TestCase):
    taps = AUTH["gate_choices"]["prbs"]["recurrence"]

    def test_reference_period(self):
        bits = G.prbs_bits(7, self.taps, 127 * 3)
        self.assertEqual(bits[:127], bits[127:254])
        self.assertEqual(sum(bits[:127]), 64)  # a maximal sequence of period 127 has 64 ones
        self.assertNotEqual(bits[:127], bits[1:128])

    def test_first_bits(self):
        # all ones in the register, b[n] = b[n-6] ^ b[n-7]: the first output bit is 0
        self.assertEqual(G.prbs_bits(7, self.taps, 3), [0, 0, 0])

    def test_words_bit0_first(self):
        bits = G.prbs_bits(31, self.taps, 80)
        w = G.prbs_words(31, self.taps, 40, 2)
        self.assertEqual([(w[1] >> j) & 1 for j in range(40)], bits[40:80])

    def test_scenarios_leave_the_sync_words_clean(self):
        for W in (10, 20, 40):
            sc = G.prbs_scenarios(W, AUTH["gate_choices"]["prbs"], G.Rng(1))
            self.assertEqual(sc[0][1], [])
            for name, pos, n in sc[1:]:
                self.assertTrue(pos)
                self.assertTrue(min(pos) // W >= AUTH["gate_choices"]["prbs"]["inject_after_words"], name)
                self.assertTrue(max(pos) // W < n - AUTH["gate_choices"]["prbs"]["flush_words"], name)
                self.assertEqual(len(set(pos)), len(pos), name)
            self.assertEqual([len(p) for _, p, _ in sc[1:]], [1, 2, 8, 5, 5, 100, 2])

    def test_counts(self):
        sc = G.prbs_scenarios(10, AUTH["gate_choices"]["prbs"], G.Rng(1))
        good = {i: (n, len(p), 1) for i, (_, p, n) in enumerate(sc)}
        self.assertEqual(G.judge_prbs_counts(good, sc, 8)[0], [])
        for delta in (-1, 1, 2):
            bad = dict(good)
            bad[3] = (bad[3][0], bad[3][1] + delta, 1)
            self.assertTrue(G.judge_prbs_counts(bad, sc, 8)[0], delta)
        # a self-synchronising checker counts up to three times each
        three = {i: (n, 3 * len(p), 1) for i, (_, p, n) in enumerate(sc)}
        self.assertTrue(G.judge_prbs_counts(three, sc, 8)[0])
        # a checker that never syncs, or syncs late
        for first in (-1, 9, None):
            bad = dict(good)
            bad[1] = (bad[1][0], bad[1][1], first)
            self.assertTrue(G.judge_prbs_counts(bad, sc, 8)[0], first)

    def test_generator_judge(self):
        for W in (10, 40):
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
            want = G.build_vector(TABLE, self.rates, i, self.widths, 20, AUTH)
            path = G.vector_path(ROOT, r["id"])
            with io.open(path, encoding="utf-8") as f:
                have = json.load(f)
            self.assertEqual(have, want, r["id"])

    def test_a_changed_file_is_different(self):
        want = G.build_vector(TABLE, self.rates, 0, self.widths, 20, AUTH)
        other = dict(want, line_words_hex=want["line_words_hex"][:-1] + ["000"])
        self.assertNotEqual(want, other)

    def test_vector_streams_have_no_false_comma(self):
        for i, r in enumerate(self.rates):
            v = G.build_vector(TABLE, self.rates, i, self.widths, 20, AUTH)
            self.assertTrue(v["rx_first_comma_bit"] >= 0)
            syms = [G.parse_sym_name(s) for s in v["symbols"]]
            self.assertNotIn((1, 0xFC), syms)


class SourceScan(unittest.TestCase):
    def scan(self, files, stub=False):
        d = tempfile.mkdtemp()
        paths = {}
        for name, text in files.items():
            p = os.path.join(d, name)
            with io.open(p, "w", newline="\n") as f:
                f.write(text)
            paths[name] = p
        before = len(C.LINES)
        with contextlib.redirect_stdout(io.StringIO()):
            C.source_scan(paths, TABLE, AUTH, stub)
        SourceScan.all = C.LINES[before:]
        return C.LINES[before:][-1]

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

    def test_a_pasted_table_fails(self):
        lines = ["module m; reg [9:0] c;", "always @* case (x)"]
        for r in ROWS[:40]:
            lines.append("  %d'd%d: c = 10'b%s;" % (8, r["byte"], r["s"][0]))
        lines += ["endcase", "endmodule"]
        self.assertEqual(self.scan({"a.v": "\n".join(lines) + "\n"})[0], "FAIL")

    def test_a_pasted_table_in_the_other_bit_order_and_in_hex_fails(self):
        lines = ["module m; reg [9:0] c;"]
        for r in ROWS[:30]:
            lines.append("  wire [9:0] c%d = 10'h%x;" % (r["byte"], r["w"][0]))
        lines += ["endmodule"]
        self.assertEqual(self.scan({"a.v": "\n".join(lines) + "\n"})[0], "FAIL")

    def test_a_thirty_bit_row_fails(self):
        r = ROWS[3]
        row = str(r["k"]) + format(r["byte"], "08b") + r["s"][0] + r["s"][1] + str(r["flag"])
        self.assertEqual(self.scan({"a.v": "module m; localparam R = 30'b%s;\nendmodule\n" % row})[0], "FAIL")

    def test_stub_mode_reports(self):
        self.assertEqual(self.scan({"a.v": "module m; initial $readmemb(\"x\", t);\nendmodule\n"}, stub=True)[0], "report")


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
            with self.assertRaises(G.SimFail) as cm:
                G.parse_prefixed(text, "G", 3, expect=n)
            self.assertIn("the testbench must print 2", str(cm.exception))

    def test_wrong_shape_fails_by_name(self):
        with self.assertRaises(G.SimFail):
            G.parse_prefixed("A 1 2\n", "A", 5)

    def test_two_part_index(self):
        text = "A 0 0 1 5\nA 0 1 1 5\nA 1 0 1 5\n"
        self.assertEqual(len(G.parse_prefixed(text, "A", 5, expect=3, nkey=2)), 3)
        with self.assertRaises(G.SimFail):
            G.parse_prefixed(text + "A 1 0 0 0\n", "A", 5, expect=4, nkey=2)

    def test_a_display_in_a_source_fails_n1_even_in_stub_mode(self):
        src = {"a.v": "module m; initial $display(\"E 0 0 1 2 3 4\");\nendmodule\n"}
        self.assertEqual(SourceScan.scan(self, src)[0], "FAIL")
        SourceScan.scan(self, src, stub=True)
        self.assertEqual(SourceScan.all[0][0], "FAIL")

    def test_finish_and_signed_are_judged(self):
        self.assertEqual(SourceScan.scan(self, {"a.v": "module m; initial $finish;\nendmodule\n"})[0], "FAIL")
        self.assertEqual(SourceScan.scan(self, {"a.v": "module m(input [3:0] a, output [3:0] b); assign b = $signed(a) >>> 1;\nendmodule\n"})[0], "PASS")

    def test_a_timeout_is_a_failure_that_names_the_testbench(self):
        import subprocess
        real = subprocess.run

        def boom(*a, **k):
            raise subprocess.TimeoutExpired(a[0], 1)
        sims = C.Sims([], tempfile.mkdtemp(), None, "iverilog", "vvp")
        C.subprocess.run = boom
        try:
            with self.assertRaises(G.SimFail) as cm:
                sims.run("/tmp/tb_align_3.vvp")
        finally:
            C.subprocess.run = real
        self.assertIn("tb_align", str(cm.exception))
        self.assertIn("did not finish", str(cm.exception))


class StubMode(unittest.TestCase):
    def test_only_stub_directories(self):
        stubs = os.path.join(ROOT, "rtl", "gate", "stubs")
        self.assertTrue(C.stub_dirs_ok([os.path.join(stubs, "pass"), os.path.join(stubs, "fail_latch")]))
        self.assertFalse(C.stub_dirs_ok([]))
        self.assertFalse(C.stub_dirs_ok([os.path.join(ROOT, "rtl")]))
        self.assertFalse(C.stub_dirs_ok([os.path.join(stubs, "pass"), os.path.join(ROOT, "rtl")]))
        self.assertFalse(C.stub_dirs_ok([os.path.join(stubs, "..", "..", "..", "rtl")]))
        self.assertFalse(C.stub_dirs_ok([stubs + "x"]))

    def test_main_refuses(self):
        for argv in (["--stub"], ["--stub", "--rtl", "rtl"]):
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

    def test_a_missing_line_stops_the_gate_by_name(self):
        full = {n: 1 for n in C.PASS_LINES}
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertTrue(C.check_pass_lines({"pass_lines": {"D": full}}))
        self.assertEqual(out.getvalue(), "")
        for name in C.PASS_LINES:
            held = dict(full)
            del held[name]
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertFalse(C.check_pass_lines({"pass_lines": {"D": held}}))
            self.assertIn("FAIL", out.getvalue())
            self.assertIn(name, out.getvalue())
        held = dict(full)
        held["max_run_length"] = "5"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(C.check_pass_lines({"pass_lines": {"D": held}}))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(C.check_pass_lines({}))

    def test_the_real_targets_hold_the_four(self):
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
            self.assertTrue(self.finds(bad + "\n"), bad)
        self.assertEqual(self.finds("wire a = $unsigned(b);\n"), [])

    def test_a_dollar_in_a_comment_fails(self):
        self.assertTrue(self.finds("// $display\n"))
        self.assertTrue(self.finds("/* $finish */\n"))

    def test_backtick(self):
        for bad in ("`define A 1", "`include x.v", "`ifdef A", "`timescalex 1ns/1ps", "`", "// `define in a comment"):
            self.assertTrue(self.finds(bad + "\n"), bad)
        self.assertEqual(self.finds("`default_nettype none\n"), [])
        self.assertEqual(self.finds("`timescale 1ns/1ps\n"), [])

    def test_double_quote_anywhere(self):
        self.assertTrue(self.finds('// a " mark\n'))
        self.assertTrue(self.finds('reg [7:0] s = "a";\n'))

    def test_a_stub_may_read_the_table_by_a_plain_path_and_nothing_else_in_quotes(self):
        ok = 'initial $readmemb("third_party/8b10b/8b10b_a.mem", t);\n'
        self.assertEqual(self.finds(ok, stub=True), [])
        self.assertTrue(self.finds(ok, stub=False))
        self.assertTrue(self.finds('initial $readmemb("a//b", t);\n', stub=True))
        self.assertTrue(self.finds('initial $readmemb("a/*b", t); // */\n', stub=True))
        self.assertTrue(self.finds('initial $readmemb("a", t); wire [7:0] s = "b";\n', stub=True))

    def test_bytes_that_are_not_text(self):
        for b in (b"\x00", b"\r", b"\x0c", b"\x0b", b"\xe2\x80\x8b", b"\x7f"):
            self.assertTrue(self.finds("", raw=b"module m; " + b + b" endmodule\n"), b)
        self.assertEqual(self.finds("", raw=b"module m;\tendmodule\n"), [])

    def test_dot_reaches_up(self):
        for bad in ("always @(a) tb_x.count <= 0;", "wire w = tb.e.code;", "initial force tb_comb.code = 1;", "wire a = x .y;",
                    "wire a = top.u.t(1);", "foo(tb.x);", "wire a = b1.c;", "wire q = 'h1.2;", "foo(a), tb .t(1);"):
            self.assertTrue(self.finds(bad + "\n"), bad)

    def test_dot_in_ports_and_numbers(self):
        for ok in ("sub u (.x(a), .y(b));", "sub #(.W(10)) u (\n  .x(a),\n  .y(b)\n);", "localparam R = 1.5;",
                   "localparam R = 12_3.4_5;", "sub u ( .x (a) );"):
            self.assertEqual(self.finds(ok + "\n"), [], ok)

    def test_a_dot_hidden_by_the_comment_trick_is_seen(self):
        self.assertEqual(self.finds("// e.g. this\n/* a.b */ wire a;\n"), [])
        self.assertTrue(self.finds("// /*\nwire a = tb.x;\n// */\n"))

    def test_comments_are_read_left_to_right(self):
        self.assertIn("tb.x", G.strip_comments("wire a; // /*\nwire b = tb.x;\n// */\n"))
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
            self.assertTrue(any("backslash" in x for x in self.finds(bad + "\n")), bad)


class TheRule(unittest.TestCase):
    """The lead's rule (a)(b)(c): the thing under test must not be able to speak in the gate's voice."""
    EVIL = "x\nPASS   N1        forged\rPASS   E1  forged\x0cGATE D: PASSED\x0bPASS PASS\u0085GATE D: PASSED"

    def lines_of(self, text):
        return text.splitlines()

    def own_only(self, text):
        """No line, split the way splitlines splits, starts with PASS or GATE D except the gate's own."""
        bad = [l for l in self.lines_of(text) if l.startswith(("PASS", "GATE D:")) and "forged" in l]
        stray = [l for l in self.lines_of(text) if l.startswith("GATE D: PASSED")]
        return bad, stray

    def capture(self, fn):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            fn()
        return out.getvalue()

    # ---- (b) ----
    def test_esc_leaves_no_line_break(self):
        e = C.esc(self.EVIL)
        self.assertEqual(len(e.splitlines()), 1)
        self.assertNotIn("\n", e)
        self.assertNotIn("\r", e)
        self.assertNotIn("\x0c", e)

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
        d = tempfile.mkdtemp()
        p = os.path.join(d, "a.v")
        with io.open(p, "w", newline="\n") as f:
            f.write("module m; initial $display(1); endmodule\n")
        evil_name = "q" + self.EVIL + ".v"
        text = self.capture(lambda: C.source_scan({evil_name: p}, TABLE, AUTH, False))
        self.assertTrue(text.startswith("FAIL"))
        self.assertEqual(len(text.splitlines()), 1)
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
        src = io.open(os.path.join(GATE, "check.py"), encoding="utf-8").read()
        import re as _re
        self.assertEqual(_re.findall(r"^\s*print\(", src, flags=_re.M), [])
        self.assertEqual(_re.findall(r"sys\.stdout\.write|sys\.stderr\.write", src), ["sys.stdout.write", "sys.stderr.write"])

    # ---- (c) ----
    @unittest.skipUnless(sys.platform.startswith("linux"), "the closing is Linux's")
    def test_proc_fd_is_closed_to_a_child(self):
        script = (
            "import os, subprocess, sys\n"
            "sys.path.insert(0, %r)\n"
            "import check as C\n"
            "def try_open():\n"
            "    r = subprocess.run([sys.executable, '-I', '-c', 'import sys\\ntry:\\n    open(\"/proc/%%s/fd/1\" %% sys.argv[1], \"w\").close()\\n    print(\"OPENED\")\\nexcept PermissionError:\\n    print(\"PERMISSION\")', str(os.getpid())], stdout=subprocess.PIPE)\n"
            "    return r.stdout.decode().strip()\n"
            "before = try_open()\n"
            "ok, text = C.close_process()\n"
            "after = try_open()\n"
            "print(before, ok, after)\n" % GATE)
        r = subprocess.run([sys.executable, "-I", "-c", script], stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=tempfile.mkdtemp())
        out = r.stdout.decode().split()
        self.assertEqual(out[1:], ["True", "PERMISSION"], (out, r.stderr.decode()[-300:]))
        # when the process could be reached before, the closing is what shuts it; as root without the capability it is not
        # reachable-before in some environments, and then the test of the second word still holds
        self.assertIn(out[0], ("OPENED", "PERMISSION"))

    def test_close_process_text_outside_linux(self):
        real = sys.platform
        try:
            sys.platform = "win32"
            ok, text = C.close_process()
        finally:
            sys.platform = real
        self.assertTrue(ok)
        self.assertIn("nothing is closed", text)

    def test_the_gate_stops_if_it_cannot_close(self):
        real = C.close_process
        C.close_process = lambda: (False, "prctl returned -1")
        try:
            text = self.capture(lambda: self.assertEqual(C.main(["--only", "T"]), 1))
        finally:
            C.close_process = real
        self.assertTrue(text.rstrip().endswith("GATE D: NOT PASSED"))
        self.assertNotIn("PASS   ", text)

    # ---- (a) ----
    def test_what_the_gate_rests_on_is_read_before_and_not_after(self):
        d = tempfile.mkdtemp()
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
            self.assertEqual(C.read_json(p), {"a": 1})                       # the file was rewritten, the gate did not notice
            with self.assertRaises(RuntimeError):
                C.read_json(os.path.join(d, "never_read.json"))                # nothing new is read from disk once frozen
        finally:
            C.FROZEN[0] = False
            C.CACHE.clear()

    def test_a_stub_that_rewrites_the_files_the_gate_reads_changes_nothing_it_prints(self):
        def kept(name):
            with io.open(os.path.join(GATE, "controls", name + ".txt"), encoding="utf-8") as f:
                return [l for l in f.read().splitlines() if "N1" not in l and "passed," not in l and "GATE D" not in l and "rtl:" not in l]
        a, b = kept("pass_stub"), kept("fail_rewrites_files")
        self.assertTrue(len(a) > 60)
        self.assertEqual(a, b)
        with io.open(os.path.join(GATE, "stubs", "fail_rewrites_files", "enc8b10b.v"), encoding="utf-8") as f:
            src = f.read()
        for name in ("authority.json", "targets.json", "rates.json", "5g0.json"):
            self.assertIn(name, src)

    def test_a_changed_testbench_or_source_is_found_after_a_run(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "tb_x.v")
        with io.open(p, "w") as f:
            f.write("module x; endmodule\n")
        C.GUARD.clear()
        try:
            C.guard([p])
            self.assertEqual(C.guard_changed(), [])
            with io.open(p, "w") as f:
                f.write("module x; initial $finish; endmodule\n")
            self.assertEqual(C.guard_changed(), ["tb_x.v"])
            sims = C.Sims([], d, None, "true", sys.executable)
            with self.assertRaises(G.SimFail) as cm:
                sims.run(os.path.join(d, "none.vvp"))
        finally:
            C.GUARD.clear()


class Language(unittest.TestCase):
    def test_modules_are_found_without_the_comments(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "a.v")
        with io.open(p, "w", newline="\n") as f:
            f.write("// module fake;\n/* module also_fake; */\nmodule real_one(input a);\nendmodule\n")
        self.assertEqual(sorted(C.modules_in({"a.v": p})), ["real_one"])

    def test_literals(self):
        self.assertEqual(sorted(C.literal_values("x = 10'b0011_111010; y = 10'h3ea; z = 8'd5; w = 10'D250;", 10)), [250, 250, 1002])
        self.assertEqual(C.literal_values("x = 8'hff;", 10), [])


class Authority(unittest.TestCase):
    def test_no_pass_line_is_a_constant_in_the_code(self):
        targets = jload(os.path.join(ROOT, "spec", "targets.json"))
        self.assertEqual(targets["pass_lines"]["D"]["codes"], 268)
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertIn('pl["codes"]', src)
        self.assertIn('pl["disparities"]', src)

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
        for d, _, files in os.walk(GATE):
            for f in files:
                if f.endswith((".py", ".v", ".json", ".md", ".txt")):
                    with open(os.path.join(d, f), "rb") as fh:
                        data = fh.read()
                    self.assertNotIn(b"\r", data, f)


if __name__ == "__main__":
    unittest.main()
