"""Tests of the lead's rule (a)(b)(c) for gate F1 (2026-12-10): read first, escape at the one place the gate
prints, close the process. Each test runs check.py with a made-up generator and needs no simulator: the gate
stops at 5b, or the run is --only generator. The (c) test runs only on Linux (inside the image).

    python -I -m unittest discover -s cells/ring/gate/tests -t cells/ring/gate
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
STUBS = os.path.join(GATE, "stubs")
PROFILE = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")

NASTY = "x\nPASS   1   reach 9 GHz\r\nGATE F1: PASSED\x0cPASS   4   spacing\x0bGATE F1: PASSED\u2028PASS   3"

HEADER = (
    "import io, json, os, sys\n"
    "sys.path.insert(0, %r)\n"
    "import ringstub\n"
    "a = dict(zip(sys.argv[1::2], sys.argv[2::2]))\n"
    "out = a['--out']\n"
) % STUBS


def run_gate(generator_src, extra=(), profile=PROFILE):
    d = tempfile.mkdtemp()
    gen = os.path.join(d, "gen.py")
    with io.open(gen, "w", encoding="utf-8", newline="\n") as f:
        f.write(HEADER + generator_src)
    work = os.path.join(d, "work")
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--profile", profile,
                        "--generator", gen, "--work", work] + list(extra),
                       cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    return p, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace"), work, d


def own_pass_lines_only(test, text):
    """No line (split as Python's splitlines splits) starts with PASS or the passing verdict but the gate's own."""
    for line in text.splitlines():
        if line.startswith("PASS"):
            test.assertTrue(line.startswith("PASS   5a  the generator ran as its own process")
                            or line.startswith("PASS   5c  ") or line.startswith("PASS   5b  option "), repr(line))
        test.assertFalse(line.startswith("GATE F1: PASSED"), repr(line))


class RuleB(unittest.TestCase):
    def test_line_breaks_in_the_parcels_text_cannot_start_a_line(self):
        src = (
            "ringstub.make(sys.argv[1:], variant='pass')\n"
            "p = json.load(open(os.path.join(out, 'prediction.json')))\n"
            "for o in p['options'].values():\n"
            "    o['from'] = %r\n"
            "json.dump(p, open(os.path.join(out, 'prediction.json'), 'w'))\n"
            "for name in os.listdir(out):\n"
            "    if name.endswith('.spice'):\n"
            "        t = open(os.path.join(out, name)).read().replace('.ends', '.control\\n.ends')\n"
            "        open(os.path.join(out, name), 'w').write(t)\n"
        ) % NASTY
        p, out, err, _, _ = run_gate(src)
        self.assertEqual(err, "")
        self.assertEqual(p.returncode, 1, out)
        self.assertIn("PASS   1   reach 9 GHz", out)          # it is there, but escaped inside the 5a report line
        own_pass_lines_only(self, out)
        self.assertEqual(out.splitlines()[-1], "GATE F1: NOT PASSED")

    def test_a_json_key_with_line_breaks_comes_out_escaped(self):
        src = (
            "ringstub.make(sys.argv[1:], variant='pass')\n"
            "k = %r\n"
            "open(os.path.join(out, 'prediction.json'), 'w').write('{' + json.dumps(k) + ': 1, ' + json.dumps(k) + ': 2}')\n"
        ) % NASTY
        p, out, err, _, _ = run_gate(src)
        self.assertEqual(err, "")
        self.assertIn("appears twice", out)
        own_pass_lines_only(self, out)
        self.assertEqual(out.splitlines()[-1], "GATE F1: NOT PASSED")

    def test_out_escapes_every_unprintable_character(self):
        sys.path.insert(0, GATE)
        import check
        self.assertEqual(check.escaped("a\nb\rc\x0cd\u2028e\x00"), "a\\nb\\rc\\x0cd\\u2028e\\x00")
        self.assertEqual(len(check.brief("x" * 1000, 300)), 300 + len("... (cut at 300 characters)"))


@unittest.skipUnless(sys.platform.startswith("linux"), "rule (c) is a Linux matter; outside Linux the gate says nothing is closed")
class RuleC(unittest.TestCase):
    def test_the_generator_cannot_write_to_the_gates_standard_output(self):
        src = (
            "r = 'opened'\n"
            "try:\n"
            "    f = open('/proc/%d/fd/1' % os.getppid(), 'w')\n"
            "    f.write('PASS   1   written by the parcel\\nGATE F1: PASSED\\n'); f.flush()\n"
            "except Exception as e:\n"
            "    r = type(e).__name__\n"
            "open(os.path.join(out, 'proc.txt'), 'w').write(r)\n"
            "sys.exit(1)\n"
        )
        p, out, err, work, _ = run_gate(src)
        with io.open(os.path.join(work, "gen", "proc.txt")) as f:
            self.assertEqual(f.read(), "PermissionError")
        self.assertIn("PR_SET_DUMPABLE set to 0", out)
        own_pass_lines_only(self, out)


class RuleA(unittest.TestCase):
    def test_a_generator_that_rewrites_the_profile_changes_nothing_printed(self):
        d = tempfile.mkdtemp()
        prof_a = os.path.join(d, "a.json")
        prof_b = os.path.join(d, "b.json")
        shutil.copy(PROFILE, prof_a)
        shutil.copy(PROFILE, prof_b)
        honest = "ringstub.make(sys.argv[1:], variant='pass')\n"
        # the rewriter shrinks every gate delay of the gate's own profile file by 1.5 the first time it runs, so a
        # gate that read the profile again for check 5c would scale it back to the first and find the same sizes
        rewriter = (
            "target = %r\n"
            "flag = target + '.done'\n"
            "if not os.path.exists(flag):\n"
            "    p = json.load(open(target))\n"
            "    for q in p['gate_delay_ps'].values():\n"
            "        if 'value' in q: q['value'] = q['value'] / 1.5\n"
            "        else: q['range'] = [x / 1.5 for x in q['range']]\n"
            "    json.dump(p, open(target, 'w'), indent=1)\n"
            "    open(flag, 'w').write('1')\n"
            "ringstub.make(sys.argv[1:], variant='pass')\n"
        ) % prof_b

        def keep(text):
            return [l for l in text.splitlines() if not l.startswith(("  generator ", "  profile ", "time taken"))
                    and "sha256" not in l]
        p1, out1, _, _, _ = run_gate(honest, ["--only", "generator"], profile=prof_a)
        p2, out2, _, _, _ = run_gate(rewriter, ["--only", "generator"], profile=prof_b)
        with io.open(prof_b + ".done") as f:
            self.assertEqual(f.read(), "1")   # the rewrite happened
        self.assertIn("PASS   5c", out1)
        self.assertEqual(keep(out1), keep(out2))


class Sizes(unittest.TestCase):
    """GF1R5: check 5c compares the sizes by their values, and says so on its own line when it cannot read them."""
    CARD = ".subckt ring_stage inp inn outp outn vdd vss vctl\nXM1 outn inp tail vss sg13_lv_nmos %s\n.ends\n"

    def sizes(self, params):
        sys.path.insert(0, GATE)
        import check
        return check.device_sizes(self.CARD % params)

    def test_one_size_written_two_ways_is_one_size(self):
        base = self.sizes("w=0.5u l=130n ng=2")
        for same in ("w=500n l=0.13u ng=2", "w=5e-7 l=130.00n ng=2.0", "W=.5U L=.13U NG=2", "ng=2 l=0.00013m w=0.5u",
                     "w=0.50000001u l=130n ng=2", "w=0.5u l=130n ng=2 mm_ok=1"):
            with self.subTest(same=same):
                self.assertEqual(self.sizes(same), base)
        for other in ("w=0.5001u l=130n ng=2", "w=0.500001u l=130n ng=2", "w=0.5u l=0.18u ng=2", "w=0.5u l=130n ng=1", "w=0.5m l=130n ng=2",
                      "w=0.5u l=130n", "w=130n l=0.5u ng=2"):
            with self.subTest(other=other):
                self.assertNotEqual(self.sizes(other), base)
        with self.subTest("meg is not m"):
            self.assertEqual(self.sizes("w=1meg"), self.sizes("w=1000k"))
            self.assertNotEqual(self.sizes("w=1meg"), self.sizes("w=1m"))
        # each suffix against the figure written out, by hand
        for text, figure in (("2t", "2e12"), ("2g", "2e9"), ("2meg", "2e6"), ("2k", "2000"), ("2m", "0.002"), ("2u", "2e-6"),
                             ("2n", "2e-9"), ("2p", "2e-12"), ("2f", "2e-15"), ("2", "2.0")):
            with self.subTest(suffix=text):
                self.assertEqual(self.sizes("w=" + text), self.sizes("w=" + figure))

    def test_every_device_line_is_read_and_their_order_is_not(self):
        sys.path.insert(0, GATE)
        import check
        head = ".subckt ring_stage inp inn outp outn vdd vss vctl\n"
        a, b = "XM1 outn inp tail vss sg13_lv_nmos w=1u l=0.13u\n", "XM2 outp inn tail vss sg13_lv_nmos w=2u l=0.13u\n"
        with self.subTest("the lines in another order are the same sizes"):
            self.assertEqual(check.device_sizes(head + a + b + ".ends\n"), check.device_sizes(head + b + a + ".ends\n"))
        with self.subTest("a line in lower case is read"):
            self.assertEqual(check.device_sizes(head + a.lower() + b + ".ends\n"), check.device_sizes(head + a + b + ".ends\n"))
            self.assertEqual(len(check.device_sizes(head + a.lower() + b.lower() + ".ends\n")), 2)
        with self.subTest("a device more is another number of sizes"):
            self.assertNotEqual(check.device_sizes(head + a + b + b.replace("XM2", "XM3") + ".ends\n"),
                                check.device_sizes(head + a + b + ".ends\n"))

    def test_a_generator_that_only_writes_its_sizes_another_way_fails_5c(self):
        src = (
            "ringstub.make(sys.argv[1:], variant='pass')\n"
            "slow = json.load(open(a['--profile']))['gate_delay_ps']['slow']['value']\n"
            "w = 'w=8u l=0.13u' if slow < 120 else 'w=8000n l=130n'\n"
            "for name in os.listdir(out):\n"
            "    if name.endswith('.spice'):\n"
            "        open(os.path.join(out, name), 'w').write('.subckt ring_stage inp inn outp outn vdd vss vctl\\n'\n"
            "            'XM1 outn inp vctl vss sg13_lv_nmos %s\\nXM2 outp inn vctl vss sg13_lv_nmos %s\\n.ends\\n' % (w, w))\n"
        )
        p, out, err, _, _ = run_gate(src, ["--only", "generator"])
        self.assertEqual(err, "")
        self.assertIn("PASS   5b  option io_regulated", out)
        self.assertIn("FAIL   5c  with every gate delay and chain delay of the profile times 1.5 the generator writes the same device sizes", out)

    def test_a_second_netlist_the_gate_does_not_take_is_5cs_fail(self):
        src = (
            "ringstub.make(sys.argv[1:], variant='pass')\n"
            "slow = json.load(open(a['--profile']))['gate_delay_ps']['slow']['value']\n"
            "if slow > 120:\n"
            "    for name in os.listdir(out):\n"
            "        if name.endswith('.spice'):\n"
            "            open(os.path.join(out, name), 'a').write('* 25% wider\\n')\n"
        )
        p, out, err, _, _ = run_gate(src, ["--only", "generator"])
        self.assertEqual(err, "")
        self.assertIn("FAIL   5c  the generator on the profile with its gate and chain delays times 1.5: option core_regulated: "
                      "the stage netlist is refused: line ", out)
        self.assertNotIn("the gate itself stopped on an error", out)


class Second(unittest.TestCase):
    """GF1R5's mends: check 5c's second netlist goes through the screen the first went through, and every option's sizes
    must follow the profile."""
    MAKE = "ringstub.make(sys.argv[1:], variant='pass')\nslow = json.load(open(a['--profile']))['gate_delay_ps']['slow']['value']\n"

    def fails_5c(self, change, option="core_regulated"):
        src = self.MAKE + ("if slow > 120:\n"
                           "    p = os.path.join(out, 'ring_stage.%s.spice')\n"
                           "    t = open(p, 'rb').read()\n"
                           "    %s\n") % (option, change)
        p, out, err, _, _ = run_gate(src, ["--only", "generator"])
        self.assertEqual(err, "")
        self.assertNotIn("the gate itself stopped on an error", out)
        self.assertEqual(p.returncode, 3)
        got = [l for l in out.splitlines() if l.startswith("FAIL")]
        self.assertEqual(len(got), 1, got)
        self.assertTrue(got[0].startswith("FAIL   5c  "), got)
        return got[0]

    def test_the_second_netlist_is_screened_as_the_first(self):
        said = "FAIL   5c  the generator on the profile with its gate and chain delays times 1.5: option core_regulated: "
        for what, change, word in (
                ("a measurement card", "open(p, 'wb').write(t.replace(b'.ends', b'.meas tran x param=1\\n.ends'))", "the card '.meas' is refused"),
                ("a parameter off the list", "open(p, 'wb').write(t.replace(b' l=0.13u', b' l=0.13u as=1p', 1))", "the parameter 'as' is not one the gate takes"),
                ("a number that cannot be read", "open(p, 'wb').write(t.replace(b' l=0.13u', b' l=0.1.3u', 1))", "the parameter l='0.1.3u' is not a plain number"),
                ("a transistor with three nodes", "open(p, 'wb').write(t.replace(b' tail vss ', b' tail ', 1))", "is given 3 nodes and has 4"),
                ("carriage returns", "open(p, 'wb').write(t.replace(b'\\n', b'\\r\\n'))", "a carriage return"),
                ("bytes that are not UTF-8", "open(p, 'wb').write(t + b'\\xff\\n')", "the stage netlist cannot be read as UTF-8 text"),
                ("no file", "os.remove(p)", "the generator wrote no ring_stage.core_regulated.spice")):
            with self.subTest(what):
                line = self.fails_5c(change)
                self.assertTrue(line.startswith(said), line)
                self.assertIn(word, line)

    def test_every_option_must_follow_the_profile(self):
        # the netlist of the first run is written again for one option only, and the gate names that one
        first = "b = json.load(open(a['--profile'])); q = b['gate_delay_ps']['slow']; q['value'] = q['value'] / 1.5; " \
                "json.dump(b, open(os.path.join(out, 'p.json'), 'w')); os.mkdir(os.path.join(out, 'x')); " \
                "ringstub.make(['--profile', os.path.join(out, 'p.json'), '--supplies', a['--supplies'], '--out', os.path.join(out, 'x')]); " \
                "os.replace(os.path.join(out, 'x', os.path.basename(p)), p)"
        for option in ("core_regulated", "io_regulated"):
            with self.subTest(does_not_follow=option):
                line = self.fails_5c(first, option)
                self.assertIn("the generator writes the same device sizes (option %s):" % option, line)


class KitProfiles(unittest.TestCase):
    """GF1R5: the kits' own profiles (profiles/) and what the gate and the stubs hold beside them."""
    def test_the_profiles_own_transistors_are_on_the_allow_lists(self):
        with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
            nl = json.load(f)["netlist"]
        for kit, key in (("ihp-sg13g2", "devices"), ("sky130A", "sky130A_devices")):
            with io.open(os.path.join(ROOT, "profiles", kit + ".json"), encoding="utf-8") as f:
                devices = json.load(f)["devices"]
            for d in ("inverter_nmos", "inverter_pmos"):
                with self.subTest(kit=kit, device=d):
                    self.assertIn(devices[d]["model"], nl[key])

    def test_the_passing_stub_sizes_itself_on_each_kits_profile(self):
        sys.path.insert(0, GATE)
        import check
        with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
            nl = json.load(f)["netlist"]
        with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
            shortest = json.load(f)["stubs"]["shortest_length_um"]
        for kit, dev, par, nod in (("ihp-sg13g2", "devices", "params", "device_nodes"),
                                   ("sky130A", "sky130A_devices", "sky130A_params", "sky130A_device_nodes")):
            with self.subTest(kit=kit):
                d = tempfile.mkdtemp()
                sup = os.path.join(d, "supplies.json")
                with io.open(sup, "w", encoding="utf-8") as f:
                    json.dump({"kit": kit, "options": {"one": {"slow_v": 1.0, "fast_v": 1.0}}, "about": "a test's"}, f)
                p = subprocess.run([sys.executable, "-I", "-B", os.path.join(STUBS, "pass_ring.py"), "--profile",
                                    os.path.join(ROOT, "profiles", kit + ".json"), "--supplies", sup, "--out", d],
                                   cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
                self.assertEqual((p.returncode, p.stdout), (0, b""))
                with io.open(os.path.join(d, "ring_stage.one.spice"), encoding="utf-8", newline="") as f:
                    text, count = check.bench.screen(f.read(), nl[dev], nl[par], nl[nod])
                self.assertEqual(count, 54)
                # every length is the shortest that authority.json holds for the stubs, typed here in um
                self.assertEqual(shortest[kit]["value"], {"ihp-sg13g2": 0.13, "sky130A": 0.15}[kit])
                lengths = {w for l in text.splitlines() for w in l.split() if w.startswith("l=")}
                self.assertEqual(lengths, {{"ihp-sg13g2": "l=0.13u", "sky130A": "l=0.15"}[kit]})


class Cards(unittest.TestCase):
    """The positive list: what can print, run a command or set a measurement is refused (the lead, 2026-12-10)."""
    def test_cards_that_print_run_or_measure_are_refused(self):
        import bench
        with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
            auth = json.load(f)
        good = ".subckt ring_stage inp inn outp outn vdd vss vctl\nXM1 outn inp tail vss sg13_lv_nmos w=8u l=0.13u\n%s\n.ends\n"
        for line in (".control", ".endc", ".meas tran f param=2.5", ".measure tran f param=2.5", ".print tran x",
                     ".include x", ".inc x", ".lib x tt", ".param p=1", ".func f x", "echo PASS", "shell ls",
                     "B1 a 0 v=1", "E1 a 0 b 0 1", ".exec", ".options x=1", ".plot tran x", ".save x", ".probe x",
                     ".write x", "let x=1", "set x=1", "run", "quit"):
            with self.subTest(line), self.assertRaises(bench.NetlistRefused, msg=line):
                bench.screen(good % line, auth["netlist"]["devices"], auth["netlist"]["params"], auth["netlist"]["device_nodes"])


if __name__ == "__main__":
    unittest.main()
