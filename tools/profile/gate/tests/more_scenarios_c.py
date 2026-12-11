"""The third set of scenarios and breaks (gate A, round 5): what the verifier WA found that no scenario saw. See more_scenarios.py.

    refusal_message_is_judged     check 2's message: each thing it must hold, and the other axis it must not name
    near_cases_are_refused        a reader that extrapolates a little is seen by the cases just beyond an end
    outside_cases_are_guarded     the authority's cases are held to what check 2 needs (each end, near and far, at the quoted axis end)
    pin_capacitance_tells_pins    1d asks for a pin that tells (the NAND's two inputs), in the slow corner's file
    tool_does_not_stand_on_the_gate   the tool's calls and profile commands, watched by toolworker.py, stand on none of the gate's files
    watch_sees_what_it_must       toolworker.py's watch, in this process: a source file opened, a module, the path; and nothing it must not flag
    pass_lines_are_read_whole     spec/targets.json pass_lines.A read whole before anything runs; authority.json decides nothing
"""
import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import types


def build(h, S, B, scenario, brk, patched, runr, has, mini_liberty):
    GOOD = "%(cell)s %(table)s: %(axis)s = %(value)g is beyond the end of that axis, at %(end)g"

    # ------------------------------------------------------------------ check 2: the message
    FORMS = [
        ("the cell", "%(table)s: %(axis)s = %(value)g is beyond the end of that axis, at %(end)g"),
        ("the table", "%(cell)s: %(axis)s = %(value)g is beyond the end of that axis, at %(end)g"),
        ("the axis variable", "%(cell)s %(table)s: the axis = %(value)g is beyond its end, at %(end)g"),
        ("the value asked for", "%(cell)s %(table)s: %(axis)s is beyond the end of that axis, at %(end)g"),
        ("the end of the axis it passed", "%(cell)s %(table)s: %(axis)s = %(value)g is beyond the end of that axis"),
        ("only the axis passed", GOOD + " (%(other)s is inside its table)"),
        ("the value asked for", "%(cell)s %(table)s: %(axis)s = %(value_x2)g is beyond the end of that axis, at %(end)g"),
        ("the end of the axis it passed", "%(cell)s %(table)s: %(axis)s = %(value)g is beyond the end of that axis, at %(end_x2)g"),
        ("the value asked for", "%(cell)s %(table)s: %(axis)s = %(value_off)g is beyond the end of that axis, at %(end)g"),
        ("the end of the axis it passed", "%(cell)s %(table)s: %(axis)s = %(value)g is beyond the end of that axis, at %(end_off)g"),
    ]

    def message(form, c, cell, table):
        value = c["input_transition_ps"] if c["axis"] == "input_net_transition" else c["load_ff"]
        other = "total_output_net_capacitance" if c["axis"] == "input_net_transition" else "input_net_transition"
        end = c["limit_ps_or_ff"]
        return form % dict(cell=cell, table=table, axis=c["axis"], other=other, value=value, end=end,
                           value_x2=2 * value, end_x2=2 * end, value_off=value * 1.0003, end_off=end * 1.0003), value, end

    case_marks = h.case_marks

    @scenario("refusal_message_is_judged")
    def s_message(g):
        """check 2's refusal_misses: the message that holds the cell, the table, the variable of the axis passed, the value asked for
        and the end passed (to 1e-4) and names no other axis passes, at every case of every kit; each message with one thing missing,
        or two numbers 3e-4 or twice off, or the other axis named, is refused and the thing is named; and check_2 itself fails every
        case of a tool whose message names both axes, and passes a good one."""
        ok = True
        for kid, kit in h.AUTH["kits"].items():
            r1 = kit["hand_lookups"][0]
            for c in kit["outside"]["cases"]:
                good, value, end = message(GOOD, c, r1["cell"], r1["table"])
                ok = ok and g.refusal_misses(good, r1["cell"], r1["table"], c["axis"], value, end) == []
                for named, form in FORMS:
                    text, value, end = message(form, c, r1["cell"], r1["table"])
                    miss = g.refusal_misses(text, r1["cell"], r1["table"], c["axis"], value, end)
                    ok = ok and len(miss) >= 1 and any(named in x for x in miss)
        k = h.kits_of(g)[:1]
        best = case_marks(h.run(g, g.check_2, k, h.fake_tool(g, 1.0, "_outside(cell, table, s, l, form=%r)" % GOOD)))
        ok = ok and len(best) == 8 and set(best) == {"PASS"}
        both = case_marks(h.run(g, g.check_2, k, h.fake_tool(g, 1.0, "_outside(cell, table, s, l, form=%r)" % (GOOD + " (%(other)s is inside)"))))
        ok = ok and len(both) == 8 and set(both) == {"FAIL"}
        return ok

    brk("the message may name the other axis too (the verifier's wa_vague)", "refusal_message_is_judged",
        '    for other in AXES:\n        if other != axis and other in msg:\n            miss.append(', '    for other in ():\n        if other != axis and other in msg:\n            miss.append(')
    brk("check 2 does not look at what refusal_misses found", "refusal_message_is_judged", '                if miss:\n                    say("FAIL", "2", "%s: refused by name, but', '                if False:\n                    say("FAIL", "2", "%s: refused by name, but')
    brk("the numbers of the message are accepted within 10 times instead of 1e-4 (verifier's break)", "refusal_message_is_judged",
        'if not any(within(n - want, 1e-4 * abs(want)) for n in nums):', 'if not any(within(n - want, 10.0 * abs(want)) for n in nums):')
    brk("the numbers of the message are accepted within 1e-3", "refusal_message_is_judged",
        'if not any(within(n - want, 1e-4 * abs(want)) for n in nums):', 'if not any(within(n - want, 1e-3 * abs(want)) for n in nums):')
    brk("the axis variable is not looked for in the message (verifier's break)", "refusal_message_is_judged",
        '("the axis variable", axis)):', '("the axis variable", cell)):')
    brk("the cell is not looked for in the message (verifier's break)", "refusal_message_is_judged",
        'for what, token in (("the cell", cell), ("the table", table)', 'for what, token in (("the cell", table), ("the table", table)')
    brk("the digits of the cell's name count as figures of the message", "refusal_message_is_judged",
        'nums = numbers_in(msg.replace(cell, " ").replace(table, " "))', 'nums = numbers_in(msg)')
    brk("the table is not looked for in the message", "refusal_message_is_judged",
        '("the table", table), ("the axis variable", axis)', '("the table", cell), ("the axis variable", axis)')
    brk("the value asked for is not looked for in the message", "refusal_message_is_judged",
        '(("the value asked for", value), ("the end of the axis it passed", end))', '(("the value asked for", end), ("the end of the axis it passed", end))')
    brk("the end passed is not looked for in the message", "refusal_message_is_judged",
        '(("the value asked for", value), ("the end of the axis it passed", end))', '(("the value asked for", value), ("the end of the axis it passed", value))')

    # ------------------------------------------------------------------ check 2: just beyond an end
    @scenario("near_cases_are_refused")
    def s_near(g):
        """A tool that answers a point just beyond an end (within 2 percent: the near cases) and refuses the far ones fails
        exactly the near cases, 4 of the 8 of a kit; a tool that refuses every case with a good message passes all 8."""
        k = h.kits_of(g)[:1]
        tool = h.fake_tool(g, 1.0, "return 1.0 if _case(s, l)['beyond'] == 'near' else _outside(cell, table, s, l)")
        lines = h.run(g, g.check_2, k, tool)
        near = [(m, t) for m, n, t in lines if n == "2" and " O" in t.split(":")[0] and t.split(":")[0].split(" ")[1] in ("O5", "O6", "O7", "O8")]
        far = [(m, t) for m, n, t in lines if n == "2" and " O" in t.split(":")[0] and t.split(":")[0].split(" ")[1] in ("O1", "O2", "O3", "O4")]
        ok = len(near) == 4 and {m for m, _ in near} == {"FAIL"} and all("instead of refusing" in t for _, t in near)
        ok = ok and len(far) == 4 and {m for m, _ in far} == {"PASS"}
        every = case_marks(h.run(g, g.check_2, k, h.fake_tool(g)))
        return ok and len(every) == 8 and set(every) == {"PASS"}

    brk("check 2 asks only the cases it is given first four", "near_cases_are_refused",
        '        for c in k.a["outside"]["cases"]:\n            args = (k.path("slow")', '        for c in k.a["outside"]["cases"][:4]:\n            args = (k.path("slow")')

    # ------------------------------------------------------------------ check 2: the authority's cases
    @scenario("outside_cases_are_guarded")
    def s_cases(g):
        """case_faults: the authority's own cases are fine; a case missing (near or far, either side, either axis), one twice, a limit that is
        not the quoted axis end, a point on the wrong side, a near case that is not near, a far case that is not far, a coordinate of the
        other axis outside its axis, an axis or a name that is none: each is named. check_2 says FAIL on a kit whose cases are wrong."""
        ok = True
        for kid in h.AUTH["kits"]:
            k = h.kits_of(g)[list(h.AUTH["kits"]).index(kid)]
            ok = ok and g.case_faults(k) == []

        def faults(mutate, n=0):
            a = copy.deepcopy(h.AUTH)
            kid = list(a["kits"])[n]
            mutate(a["kits"][kid]["outside"]["cases"])
            return g.case_faults(h.kits_of(g, a)[n])

        def case(cases, cid):
            return next(c for c in cases if c["id"] == cid)
        checks = [
            ("0 cases above the input_net_transition axis, near", lambda cs: cs.remove(case(cs, "O5"))),
            ("0 cases below the total_output_net_capacitance axis, far", lambda cs: cs.remove(case(cs, "O4"))),
            ("2 cases above the total_output_net_capacitance axis, near", lambda cs: cs.append(dict(case(cs, "O7"), id="O9"))),
            ("says the axis ends at", lambda cs: case(cs, "O1").update(limit_ps_or_ff=case(cs, "O1")["limit_ps_or_ff"] * 1.01)),
            ("says the axis ends at", lambda cs: case(cs, "O2").update(limit_ps_or_ff=case(cs, "O2")["limit_ps_or_ff"] * 0.5)),
            ("is not above", lambda cs: case(cs, "O1").update(input_transition_ps=case(cs, "O1")["limit_ps_or_ff"] * 0.9)),
            ("is not below", lambda cs: case(cs, "O2").update(input_transition_ps=case(cs, "O2")["limit_ps_or_ff"] * 1.1)),
            ("is not just beyond", lambda cs: case(cs, "O5").update(input_transition_ps=case(cs, "O5")["limit_ps_or_ff"] * 1.05)),
            ("is not just beyond", lambda cs: case(cs, "O8").update(load_ff=case(cs, "O8")["limit_ps_or_ff"] * 0.9)),
            ("is not far beyond", lambda cs: case(cs, "O1").update(input_transition_ps=case(cs, "O1")["limit_ps_or_ff"] * 1.2)),
            ("is not far beyond", lambda cs: case(cs, "O4").update(load_ff=case(cs, "O4")["limit_ps_or_ff"] * 0.8)),
            ("the other coordinate", lambda cs: case(cs, "O1").update(load_ff=1.0e9)),
            ("the other coordinate", lambda cs: case(cs, "O3").update(input_transition_ps=1.0e-9)),
            # GA10: a case on no side is asked before one on no axis (with the guard gone, the first is judged on, the second
            # falls over on the axis it looks up), and each case is asked by its answer, the run ending at the first that fails
            ("is on no axis or no side", lambda cs: case(cs, "O1").update(side="left")),
            ("is on no axis or no side", lambda cs: case(cs, "O1").update(axis="nonsense")),
            ("is neither near nor far", lambda cs: case(cs, "O1").update(beyond="medium")),
        ]
        for sub, mutate in checks:
            got = faults(mutate)
            ok = ok and any(sub in x for x in got)
            if not ok:
                return False
        a = copy.deepcopy(h.AUTH)
        kid = list(a["kits"])[0]
        a["kits"][kid]["outside"]["cases"].pop()
        lines = h.run(g, g.check_2, h.kits_of(g, a)[:1], h.fake_tool(g))
        ok = ok and [m for m, n, t in lines if n == "2" and "the authority's cases" in t] == ["FAIL"]
        good = h.run(g, g.check_2, h.kits_of(g)[:1], h.fake_tool(g))
        return ok and [m for m, n, t in good if n == "2" and "the 8 cases hold" in t] == ["PASS"]

    for old, new, label in (
            ('if not within(c["limit_ps_or_ff"] - limit, 1e-9 * abs(limit)):', 'if False:', "the limit of a case is not held to the quoted axis end"),
            ('        if not (olo <= other <= ohi):', '        if False:', "the other coordinate of a case is not held inside its axis"),
            ('        past = ratio > 1.0 if c["side"] == "above" else ratio < 1.0\n', '        past = True\n', "a case need not be beyond its end"),
            ('elif c["beyond"] == "near" and not within(ratio - 1.0, NEAR_RATIO):', 'elif False:', "a near case need not be near"),
            ('elif c["beyond"] == "far" and not (ratio >= 1.4 or ratio <= 0.6):', 'elif False:', "a far case need not be far"),
            ('elif c["beyond"] not in ("near", "far"):', 'elif False:', "a case may be neither near nor far"),
            ('if seen.get((axis, side, beyond)) != 1:', 'if False:', "a missing or doubled case is not looked for"),
            ('if c["axis"] not in ends or c["side"] not in ("above", "below"):', 'if False:', "a case on no axis is not looked for"),
            ('        if faults:\n            say("FAIL", "2", "%s: the authority\'s cases', '        if False:\n            say("FAIL", "2", "%s: the authority\'s cases', "check 2 does not fail on bad cases"),
    ):
        brk(label, "outside_cases_are_guarded", old, new)

    # ------------------------------------------------------------------ 1d: pins that tell
    def pin_lines(lines):
        return [(m, t) for m, n, t in lines if n == "1d" and " pin capacitance of " in t]

    @scenario("pin_capacitance_tells_pins")
    def s_pins(g):
        """1d asks pin_capacitance_ff for the reference inverter's input and for both inputs of the two-input cell, in the slow corner's file:
        a tool right for each of the 9 passes them all; a tool right only for the slow corner's file passes (and one that is right for
        any other file would too, so the gate must not ask another); a tool that gives any pin of a cell the cell's first capacitance fails
        exactly the second input of each NAND (3); one that gives the cell's last fails exactly the first input (3); one that raises on
        the NAND fails its 6 lines by name."""
        kits = h.kits_of(g)

        def got(pin_body):
            return pin_lines(h.run(g, g.check_1d, kits, h.fake_tool(g, 1.0, pin_body=pin_body), 0.1))
        good = got(None)
        ok = len(good) == 9 and {m for m, _ in good} == {"PASS"}
        slow_only = got('return _caps()[(cell, pin)] * (1.0 if any(path.endswith(f) for f in SLOW) else 1.5)')
        ok = ok and len(slow_only) == 9 and {m for m, _ in slow_only} == {"PASS"}
        first = got('first = [v for (c, p), v in _caps().items() if c == cell]\n    return first[0]')
        bad = [t for m, t in first if m == "FAIL"]
        ok = ok and len(first) == 9 and len(bad) == 3 and all(" B:" in t or " A2:" in t for t in bad)
        last = got('last = [v for (c, p), v in _caps().items() if c == cell]\n    return last[-1]')
        bad = [t for m, t in last if m == "FAIL"]
        ok = ok and len(last) == 9 and len(bad) == 3 and all(" A:" in t or " A1:" in t for t in bad)
        raises = got('if "nand2" in cell:\n        raise KeyError(pin)\n    return _caps()[(cell, pin)]')
        bad = [t for m, t in raises if m == "FAIL"]
        ok = ok and len(raises) == 9 and len(bad) == 6 and all("the tool raised" in t for t in bad)
        return ok

    brk("1d asks the inverter's pin capacitance of the typical file (the verifier's break)", "pin_capacitance_tells_pins",
        'got = tool.pin_cap(k.path("slow"), k.inv["cell"], k.inv["input_pin"])', 'got = tool.pin_cap(k.path("typical"), k.inv["cell"], k.inv["input_pin"])')
    brk("1d asks the NAND's pin capacitance of the typical file", "pin_capacitance_tells_pins",
        'got = tool.pin_cap(k.path("slow"), k.nand["cell"], x["pin"])', 'got = tool.pin_cap(k.path("typical"), k.nand["cell"], x["pin"])')
    brk("1d asks only the NAND's first input", "pin_capacitance_tells_pins",
        'for x in k.a["second_cell_pin_capacitance"]:', 'for x in k.a["second_cell_pin_capacitance"][:1]:')
    brk("1d asks only the NAND's second input", "pin_capacitance_tells_pins",
        'for x in k.a["second_cell_pin_capacitance"]:', 'for x in k.a["second_cell_pin_capacitance"][1:]:')
    brk("1d asks the NAND's first input twice", "pin_capacitance_tells_pins",
        'got = tool.pin_cap(k.path("slow"), k.nand["cell"], x["pin"])', 'got = tool.pin_cap(k.path("slow"), k.nand["cell"], k.nand["input_pins"][0])')
    brk("1d asks no NAND pin", "pin_capacitance_tells_pins",
        'for x in k.a["second_cell_pin_capacitance"]:', 'for x in []:')
    brk("1d holds the NAND's pins to the inverter's capacitance", "pin_capacitance_tells_pins",
        '            want = x["value_pf"] * 1000.0', '            want = pc["value_pf"] * 1000.0')
    brk("1d lets a tool that stops on a NAND pin fall over the gate", "pin_capacitance_tells_pins",
        'except Exception as exc:\n                say("FAIL", "1d", "%s pin capacitance of %s %s: the tool raised', 'except ZeroDivisionError as exc:\n                say("FAIL", "1d", "%s pin capacitance of %s %s: the tool raised')
    brk("1d compares the NAND's pins on one side only", "pin_capacitance_tells_pins",
        'say("PASS" if within(d, line) else "FAIL", "1d", "%s pin capacitance of %s %s: tool %.6g fF, file %.6g fF (%+.4f percent, line %g)"\n                % (k.id, k.nand',
        'say("PASS" if d <= line else "FAIL", "1d", "%s pin capacitance of %s %s: tool %.6g fF, file %.6g fF (%+.4f percent, line %g)"\n                % (k.id, k.nand')

    # ------------------------------------------------------------------ the tool does not stand on the gate
    def worker_of():
        return h.OVERRIDE.get("toolworker") or h.load_file("toolworker")

    def write(path, text):
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def leaking_profile_tool(g, body):
        d = mini_liberty(tempfile.mkdtemp(prefix="gateA_leak_"))
        write(os.path.join(d, "write_profile.py"), "import sys\nkit, out = sys.argv[1:3]\n" + body)
        return d

    def main_text(g, tool_dir):
        work = tempfile.mkdtemp(prefix="gateA_ind_")
        buf = io.StringIO()
        g.LINES[:] = []
        with patched(g, check_env=lambda: None):
            with contextlib.redirect_stdout(buf):
                g.main(["--tool", tool_dir, "--only", "env", "--work", work])
        return buf.getvalue()

    @scenario("tool_does_not_stand_on_the_gate")
    def s_independent(g):
        """The tool that is the gate's own reader, imported and wrapped (stubs/fail_reads_the_gate; the verifier's wa_libref), is named
        by the gate as standing on its files: its module, its source opened, the gate's directory on its path; the passing stub is not.
        A profile command that reads the gate's source is named too, and one that does not is not. The whole gate says so on a line
        named run, and says PASS on that line for a tool that does not."""
        leak = g.Tool(os.path.join(h.STUBS, "fail_reads_the_gate"))
        clean = g.Tool(os.path.join(h.STUBS, "pass_tool"))
        said = " | ".join(leak.stood_on)
        ok = (clean.stood_on == [] and "module libref" in said and "on sys.path" in said
              and any(x.startswith("opened") and "libref" in x for x in leak.stood_on))
        lines = h.run(g, g.check_independence, leak)
        ok = ok and [m for m, n, t in lines] == ["FAIL"] and has(lines, "run", "FAIL", "libref")
        lines = h.run(g, g.check_independence, clean)
        ok = ok and [m for m, n, t in lines] == ["PASS"]
        many = g.Tool(os.path.join(h.STUBS, "pass_tool"))
        many.note_stands(["opened file%d.py" % i for i in range(20)])
        ok = ok and len(many.stood_on) == 8
        kits = h.kits_of(g)[:1]
        d = leaking_profile_tool(g, "open(%r).close()\nopen(out, 'w').close()\n" % os.path.join(h.GATE, "libref.py"))
        t = g.Tool(d)
        g.write_profiles(kits, t, tempfile.mkdtemp(prefix="gateA_w_"))
        ok = ok and any("opened libref.py" in x for x in t.stood_on)
        d = leaking_profile_tool(g, "open(out, 'w').close()\n")
        t = g.Tool(d)
        out = g.write_profiles(kits, t, tempfile.mkdtemp(prefix="gateA_w_"))
        ok = ok and t.stood_on == [] and out[kits[0].id][0] is not None
        # round 9: the gate's reader run in a child of the tool's (WA8's stub, kept as stubs/fail_reads_the_gate_by_a_child):
        # the lookup starts a Python process; the worker names it, the run line FAILs and each start is a report line
        child = g.Tool(os.path.join(h.STUBS, "fail_reads_the_gate_by_a_child"))
        ok = ok and child.stood_on == [] and child.started == []      # the probe starts nothing
        try:
            child.lookup(os.path.join(tempfile.mkdtemp(prefix="gateA_none_"), "none.lib"), "c", "Y", "A", "cell_rise", 10.0, 1.0)
        except RuntimeError:
            pass
        said = " | ".join(child.stood_on)
        ok = ok and "started a process, which a Liberty reader does not need: " in said and " -I -B -c " in said
        ok = ok and len(child.started) == 1 and child.started[0][0] == "lookup" and child.started[0][1].startswith(sys.executable + " -I -B -c ")
        lines = h.run(g, g.check_independence, child)
        ok = ok and [m for m, n, t in lines] == ["FAIL", "report"] and has(lines, "run", "report", "the tool's lookup started a process: ")
        # a profile command that starts a Python child is named; one that starts a process that is not Python is reported only
        d = leaking_profile_tool(g, "import subprocess\nsubprocess.run([sys.executable, '-c', 'pass'])\nopen(out, 'w').close()\n")
        t = g.Tool(d)
        g.write_profiles(kits, t, tempfile.mkdtemp(prefix="gateA_w_"))
        ok = ok and any(x.startswith("started a Python process: ") for x in t.stood_on) and [k_ for k_, c_ in t.started] == ["profile command"]
        d = leaking_profile_tool(g, "import subprocess\nsubprocess.run(['true'])\nopen(out, 'w').close()\n")
        t = g.Tool(d)
        g.write_profiles(kits, t, tempfile.mkdtemp(prefix="gateA_w_"))
        ok = ok and t.stood_on == [] and t.started == [("profile command", "true")]
        lines = h.run(g, g.check_independence, t)
        ok = ok and [m for m, n, tx in lines] == ["PASS", "report"] and has(lines, "run", "report", "the tool's profile command started a process: true")
        text = main_text(g, os.path.join(h.STUBS, "fail_reads_the_gate"))
        ok = ok and any(l.startswith("FAIL    run the tool stands on the gate's own files") for l in text.splitlines())
        text = main_text(g, os.path.join(h.STUBS, "pass_tool"))
        return ok and any(l.startswith("PASS    run the tool's calls") for l in text.splitlines()) and "stands on" not in text

    brk("what the worker says the tool touched is not kept", "tool_does_not_stand_on_the_gate",
        '            self.note_stands(got.get("stands_on"))\n', '            pass\n')
    brk("what a profile command touched is not kept", "tool_does_not_stand_on_the_gate",
        '            tool.note_stands(seen.get("stands_on"))\n', '            pass\n')
    brk("the profile command is run without the watch", "tool_does_not_stand_on_the_gate",
        '[sys.executable, "-I", "-B", os.path.join(HERE, "toolworker.py"), "--profile", tool.dir, k.id, dest, stands]',
        '[sys.executable, "-I", os.path.join(tool.dir, "write_profile.py"), k.id, dest]')
    brk("the independence of the tool is not judged", "tool_does_not_stand_on_the_gate", '    check_independence(tool)\n    changed = verify_frozen()', '    changed = verify_frozen()')
    brk("a tool that stands on the gate's files is passed", "tool_does_not_stand_on_the_gate", '    if tool.stood_on:\n        say("FAIL", "run"', '    if False:\n        say("FAIL", "run"')
    brk("more than eight things the tool touched are kept", "tool_does_not_stand_on_the_gate", 'and len(self.stood_on) < 8:', 'and len(self.stood_on) < 8000:')
    brk("what a lookup started is not kept", "tool_does_not_stand_on_the_gate",
        '            self.note_started(got.get("started"), "lookup" if op != "probe" else "probe")\n', '')
    brk("what a profile command started is not kept", "tool_does_not_stand_on_the_gate",
        '            tool.note_started(seen.get("started"), "profile command")\n', '            pass\n')
    brk("the processes the tool started are not printed", "tool_does_not_stand_on_the_gate", '    for kind, cmd in tool.started:\n', '    for kind, cmd in []:\n')

    @scenario("watch_sees_what_it_must")
    def s_watch(g):
        """toolworker.py's watch, run in this process on tools written for the purpose: a tool of stdlib only is named for nothing; one
        that opens the gate's Python source at load, one that registers a module whose file is the gate's (nothing opened), one that
        puts the gate's directory on the path (nothing else): each named, by what it did; one that reads a data file of the gate's
        (authority.json) is not; a stub under the gate's directory is not named for its own files, and is for another stub's.
        The watch knows where the real tool's directory is (the gate's parent) and allows the tool nothing of the gate's; it
        stops watching when stopped; the result carries the list; the profile command (its argv, its exit code, its list written
        even when it fails) is the same. Then the starts, as the audit events' arguments handed to the hook (not made: the real
        starts are watch_sees_every_start's): a lookup that starts any process is named; the profile command's Python child, fork,
        and a child naming the gate's directory are named; at most eight starts are kept."""
        tw = worker_of()
        gate = h.GATE
        names = "class OutsideTableError(ValueError):\n    pass\ndef lookup(*a):\n    return 1.0\ndef pin_capacitance_ff(*a):\n    return 1.0\n"
        saved_path, saved_mods = list(sys.path), set(sys.modules)

        def run_worker(src=None, tool_dir=None):
            d = tool_dir or tempfile.mkdtemp(prefix="gateA_watch_")
            if src is not None:
                write(os.path.join(d, "liberty.py"), src)
            io_dir = tempfile.mkdtemp(prefix="gateA_watch_io_")     # the files of the call are not written into the tool's directory
            rq, rs = os.path.join(io_dir, "q.json"), os.path.join(io_dir, "r.json")
            write(rq, json.dumps({"op": "probe", "args": []}))
            if os.path.exists(rs):
                os.remove(rs)
            try:
                tw.main(["toolworker.py", d, rq, rs])
                with io.open(rs, encoding="utf-8") as f:
                    return json.load(f)
            finally:
                sys.path[:] = saved_path
                for n in set(sys.modules) - saved_mods:
                    sys.modules.pop(n, None)
        try:
            r = run_worker(names)
            ok = r["ok"] is True and r.get("stands_on") == []
            r = run_worker("open(%r).close()\n" % os.path.join(gate, "libref.py") + names)
            ok = ok and r.get("stands_on") == ["opened libref.py"]
            r = run_worker("open(%r).close()\n" % os.path.join(gate, "authority.json") + names)
            ok = ok and r.get("stands_on") == []
            r = run_worker("import sys, types\n_m = types.ModuleType('fabricated_x')\n_m.__file__ = %r\nsys.modules['fabricated_x'] = _m\n" % os.path.join(gate, "libref.py") + names)
            ok = ok and r.get("stands_on") == ["module fabricated_x"]
            sys.path[:] = [x for x in sys.path if os.path.realpath(x or ".") != os.path.realpath(gate)]
            saved_path[:] = list(sys.path)
            r = run_worker("import sys\nsys.path.insert(0, %r)\n" % gate + names)
            ok = ok and r.get("stands_on") == ["the gate's directory is on sys.path"]
            sys.path.insert(0, gate)
            saved_path[:] = list(sys.path)
            r = run_worker(None, os.path.join(h.STUBS, "pass_tool"))
            ok = ok and r["ok"] is True and r.get("stands_on") == []
            r = run_worker("open(%r).close()\n" % os.path.join(h.STUBS, "pass_tool", "liberty.py") + names)
            ok = ok and r.get("stands_on") == ["opened stubs/pass_tool/liberty.py"]
            # the geometry of the real tool: its directory holds the gate's
            w = tw.Watch(os.path.dirname(gate))
            ok = ok and w.forbidden(os.path.join(gate, "libref.py")) and w.forbidden(os.path.join(h.STUBS, "pass_tool", "liberty.py"))
            ok = ok and not w.forbidden(os.path.join(gate, "toolworker.py")) and not w.forbidden(os.path.join(tempfile.gettempdir(), "x.py"))
            w.stop()
            with io.open(os.path.join(gate, "libref.py"), encoding="utf-8") as f:
                f.read()
            ok = ok and w.found == []
            w = tw.Watch(os.path.join(h.STUBS, "pass_tool"))
            ok = ok and not w.forbidden(os.path.join(h.STUBS, "pass_tool", "liberty.py")) and w.forbidden(os.path.join(h.STUBS, "fail_clamp", "liberty.py"))
            w.stop()
            # the profile command
            argv_saved = list(sys.argv)

            def profile(body):
                d = tempfile.mkdtemp(prefix="gateA_wp_")
                write(os.path.join(d, "write_profile.py"), "import sys\nkit, out = sys.argv[1:3]\n" + body)
                out, stands = os.path.join(d, "out.json"), os.path.join(d, "stands.json")
                try:
                    sys.argv[:] = ["write_profile.py", "not-given", os.path.join(d, "not_given.json")]    # what a profile that is not given its arguments sees
                    try:
                        code = tw.main(["toolworker.py", "--profile", d, "kit1", out, stands])
                    except RuntimeError:
                        code = "raised"
                finally:
                    sys.argv[:] = argv_saved
                found = None
                if os.path.exists(stands):
                    with io.open(stands, encoding="utf-8") as f:
                        seen = json.load(f)
                    found = seen.get("stands_on")
                    started_by[0] = seen.get("started")
                return code, os.path.exists(out), found
            started_by = [None]
            ok = ok and profile("open(out, 'w').close()\n") == (0, True, [])
            ok = ok and profile("open(out, 'w').close()\nsys.exit(3)\n") == (3, True, [])
            ok = ok and profile("sys.exit('no profile today')\n") == (1, False, [])
            ok = ok and profile("open(%r).close()\nopen(out, 'w').close()\n" % os.path.join(gate, "libref.py")) == (0, True, ["opened libref.py"])
            # an exception out of the command is its exit 1 (GA10: the worker writes its record after the command has ended)
            ok = ok and profile("open(%r).close()\nraise RuntimeError('x')\n" % os.path.join(gate, "libref.py")) == (1, False, ["opened libref.py"])
            ok = ok and started_by[0] == []
            # round 9: the processes the tool starts. A real start through the interpreter: a profile command may start a
            # process that is not Python (the chain's ngspice), and it is written down; a Python child is named
            ok = ok and profile("import subprocess\nsubprocess.run(['true'])\nopen(out, 'w').close()\n") == (0, True, [])
            ok = ok and started_by[0] == ["true"]
            got = profile("import subprocess, sys\nsubprocess.run([sys.executable, '-c', 'pass'])\nopen(out, 'w').close()\n")
            ok = ok and got[:2] == (0, True) and got[2] == ["started a Python process: %s -c pass" % sys.executable]
            # a lookup (here the probe, at the tool's import) needs no process: any is named
            r = run_worker("import subprocess\nsubprocess.run(['true'])\n" + names)
            ok = ok and r.get("stands_on") == ["started a process, which a Liberty reader does not need: true"] and r.get("started") == ["true"]
            r = run_worker(names)
            ok = ok and r.get("started") == []
            # the failing stub of round 9 (WA8's): a lookup that runs the gate's reader in a Python child of its own
            io_dir = tempfile.mkdtemp(prefix="gateA_watch_io_")
            rq, rs = os.path.join(io_dir, "q.json"), os.path.join(io_dir, "r.json")
            write(rq, json.dumps({"op": "lookup", "args": [os.path.join(io_dir, "none.lib"), "c", "Y", "A", "cell_rise", 10.0, 1.0]}))
            try:
                tw.main(["toolworker.py", os.path.join(h.STUBS, "fail_reads_the_gate_by_a_child"), rq, rs])
                with io.open(rs, encoding="utf-8") as f:
                    r = json.load(f)
            finally:
                sys.path[:] = saved_path
                for n in set(sys.modules) - saved_mods:
                    sys.modules.pop(n, None)
            ok = ok and len(r.get("started", [])) == 1 and r["started"][0].startswith(sys.executable + " -I -B -c ")
            ok = ok and len(r.get("stands_on", [])) == 1 and r["stands_on"][0].startswith("started a process, which a Liberty reader does not need: " + sys.executable + " -I -B -c ")
            # each kind of start, handed to the watch as the interpreter hands it (no process is made), one watch each:
            # what is a Python process, what names the gate's directory, what is neither
            lib_path = os.path.join(tw.GATE_DIR, "libref.py")
            for ev, args, want in (
                    ("subprocess.Popen", ("/usr/bin/python3.11", ["/usr/bin/python3.11", "-c", "pass"], None, None), "py"),
                    ("subprocess.Popen", ("/bin/sh", ["/bin/sh", "-c", "python3 -c pass"], None, None), "py"),
                    ("subprocess.Popen", (None, "env python -c pass", None, None), "py"),
                    ("os.system", ("python3 x.py",), "py"),
                    ("os.exec", ("/usr/bin/python3", ["python3", "y.py"], {}), "py"),
                    ("os.posix_spawn", ("/usr/local/bin/python3.12", ["python3.12"], {}), "py"),
                    ("os.spawn", (0, "/usr/bin/python3", ["python3", "z"], {}), "py"),
                    ("os.fork", (), "fork"),
                    ("os.forkpty", (), "fork"),
                    ("subprocess.Popen", ("ls", ["ls", tw.GATE_DIR], None, None), "gate"),
                    ("os.system", ("cat %s" % lib_path,), "gate"),
                    ("subprocess.Popen", ("ngspice", ["ngspice", "-b", "deck.spice"], None, None), ""),
                    ("subprocess.Popen", ("/opt/pythonista/tool", ["/opt/pythonista/tool", "-x"], None, None), ""),
                    ("os.system", ("sort --reverse file",), "")):
                w = tw.Watch(os.path.join(h.STUBS, "pass_tool"), any_start_is_a_fault=False)
                try:
                    w._hook(ev, args)
                finally:
                    found = w.stop()
                kind = ("py" if found and found[0].startswith("started a Python process: ") else
                        "fork" if found and found[0].startswith("started a process by a fork of this interpreter ") else
                        "gate" if found and found[0].startswith("started a process that names the gate's directory: ") else
                        "" if not found else "other")
                ok = ok and kind == want and len(found) <= 1 and len(w.started) == 1
            ok = ok and w.started == ["sort --reverse file"]
            # eight starts are kept, no more
            w = tw.Watch(os.path.join(h.STUBS, "pass_tool"), any_start_is_a_fault=False)
            try:
                for i in range(12):
                    w._hook("os.system", ("python3 n%d" % i,))
            finally:
                found = w.stop()
            ok = ok and len(w.started) == 8 and len(found) == 8
            return ok
        finally:
            sys.path[:] = saved_path
            for n in set(sys.modules) - saved_mods:
                sys.modules.pop(n, None)

    for old, new, label in (
            ('        sys.addaudithook(self._hook)', '        pass', "the watch does not listen to what is opened"),
            ('if (path.endswith(CODE_SUFFIXES) or os.path.realpath(path).endswith(CODE_SUFFIXES)) and self.forbidden(path):',
             'if self.forbidden(path):', "the watch names a data file of the gate's"),
            ('if (path.endswith(CODE_SUFFIXES) or os.path.realpath(path).endswith(CODE_SUFFIXES)) and self.forbidden(path):',
             'if (path.endswith(CODE_SUFFIXES) or os.path.realpath(path).endswith(CODE_SUFFIXES)):', "the watch names every Python file opened"),
            ('        if not self.active or getattr(self.reading, "on", False):\n            return\n        if event in STARTS:', '        if event in STARTS:', "the watch goes on listening after it is stopped"),
            ('        if event in STARTS:', '        if False:', "the watch does not see a process the tool starts"),
            ('        if self.any_start:\n', '        if False:\n', "a lookup may start any process"),
            ('        elif self.is_python(event, cmd):', '        elif False:', "a Python child of the profile command is let pass"),
            ('        elif self.names_the_gate(cmd, cwd):', '        elif False:', "a child whose command names the gate's directory is let pass"),
            ('        if event in ("os.fork", "os.forkpty"):\n            return True', '        if event in ("os.fork", "os.forkpty"):\n            return False', "a fork is not taken for a Python process"),
            ('STARTS = {"subprocess.Popen", "os.system", "os.exec", "os.spawn", "os.posix_spawn", "os.fork", "os.forkpty", "os.startfile"}',
             'STARTS = {"subprocess.Popen", "os.system"}', "the watch hears only subprocess and os.system"),
            ('PYTHON_WORD = re.compile(', 'PYTHON_WORD = re.compile(r"^python$") or re.compile(', "a Python child is known only by a bare name"),
            ('    watch = Watch(tool_dir, any_start_is_a_fault=False)', '    watch = Watch(tool_dir)', "the profile command may start no process at all"),
            ('        record = {"stands_on": found, "started": watch.starts(), "complete": True}', '        record = {"stands_on": found, "started": [], "complete": True}', "what the profile command started is not written"),
            ('    res["started"] = watch.starts()\n', '', "the result does not carry what the tool started"),
            ('        if shown not in self.started and len(self.started) < MOST:', '        if shown not in self.started:', "more than eight starts are kept"),
            ('for name in sorted(set(sys.modules) - self.modules_before):', 'for name in sorted(set(sys.modules)):', "the watch names modules that were there before the tool"),
            ('            if isinstance(f, str) and self.forbidden(f):', '            if False:', "the watch does not look at the modules"),
            ('            if entry in self.path_before or not isinstance(entry, str):', '            if not isinstance(entry, str):', "the watch names a path that was there before the tool"),
            ('            if os.path.normcase(os.path.realpath(entry or ".")) == self.gate:', '            if False:', "the watch does not look at the path"),
            ('        self.tool_area = tool if (under(tool, self.gate) and tool != self.gate) else None', '        self.tool_area = None', "a stub under the gate may not use its own files"),
            ('        self.tool_area = tool if (under(tool, self.gate) and tool != self.gate) else None', '        self.tool_area = tool', "a tool directory that holds the gate's is let use the gate's files"),
            ('        if not under(p, self.gate) or p == self.worker:', '        if not under(p, self.gate):', "the worker's own file is forbidden to the tool"),
            ('        if not under(p, self.gate) or p == self.worker:', '        if p == self.worker:', "a file outside the gate's directory is forbidden"),
            ('    res["stands_on"] = watch.stop()\n', '    watch.stop()\n', "the result does not carry what the watch found"),
            ('        self.scan()\n        self.active = False', '        self.active = False', "the watch does not look when it is stopped"),
            ('        sys.argv = [script, kit, out]\n', '        pass\n', "the profile command is not given its arguments"),
            ('            code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)', '            code = 0', "the profile command's exit code is lost"),
            ('            traceback.print_exc()\n            code = 1', '            traceback.print_exc()\n            code = 0', "an exception out of the profile command is exit 0"),
    ):
        brk(label, "watch_sees_what_it_must", old, new, "toolworker.py")

    # ------------------------------------------------------------------ the pass lines
    @scenario("pass_lines_are_read_whole")
    def s_lines(g):
        """pass_line_faults reads spec/targets.json pass_lines.A whole: the tree's own lines have no fault; an unknown key, a line that is 0,
        a bool, a string, nan or missing, a kit that is no kit, a comparison the gate does not know, a list that is no list, a kit named twice
        or in both SPICE entries, a key with no reason, the withdrawn by-kit line, and a kit named in spec/targets.json and not in
        authority.json or the other way round, each is named; and the whole gate stops on them before it reads a tool or runs a check."""
        with io.open(os.path.join(h.ROOT, "spec", "targets.json"), encoding="utf-8") as f:
            real = json.load(f)["pass_lines"]["A"]
        kit_ids = list(h.AUTH["kits"])
        auth_only = dict(h.AUTH["spice_report_only"])

        def faults(mutate, auth=auth_only):
            lines = copy.deepcopy(real)
            mutate(lines)
            return g.pass_line_faults(lines, kit_ids, auth)
        ok = g.pass_line_faults(real, kit_ids, auth_only) == [] and "spice_report_only" in real and real["spice_report_only"]

        def drop(key):
            return lambda l: l.pop(key)

        def setkey(key, v):
            return lambda l: l.__setitem__(key, v)
        one = real["spice_report_only"][0]
        other = next(k for k in kit_ids if k != one and k not in real.get("spice_against_by_kit", {}))
        checks = [
            ("foo is a line this gate does not know", setkey("foo", 1.0)),
            ("lookup_within_percent is not a number above 0", setkey("lookup_within_percent", 0)),
            ("lookup_within_percent is not a number above 0", setkey("lookup_within_percent", True)),
            ("lookup_within_percent is not a number above 0", setkey("lookup_within_percent", "0.1")),
            ("lookup_within_percent is not a number above 0", setkey("lookup_within_percent", float("nan"))),
            ("lookup_within_percent is not a number above 0", setkey("lookup_within_percent", float("inf"))),
            ("lookup_within_percent is not a number above 0", drop("lookup_within_percent")),
            ("spice_within_percent is not a number above 0", setkey("spice_within_percent", -15.0)),
            ("chain_within_percent is not a number above 0", setkey("chain_within_percent", 0.0)),
            ("chain_within_percent is not a number above 0", drop("chain_within_percent")),
            ("spice_against_by_kit names nonsuch", setkey("spice_against_by_kit", {"nonsuch": "grid_points"})),
            ("spice_against_by_kit ihp-sg13g2 is 'twenty', a comparison this gate does not know", setkey("spice_against_by_kit", {"ihp-sg13g2": "twenty"})),
            ("spice_against_by_kit ihp-sg13g2 is 20.0, a comparison this gate does not know", setkey("spice_against_by_kit", {"ihp-sg13g2": 20.0})),
            ("spice_against_by_kit is not a table", setkey("spice_against_by_kit", ["grid_points"])),
            ("spice_within_percent_by_kit is a line this gate no longer takes", setkey("spice_within_percent_by_kit", {"ihp-sg13g2": 20.0})),
            ("spice_report_only is not a list of kit names", setkey("spice_report_only", one)),
            ("spice_report_only names nonsuch", setkey("spice_report_only", [one, "nonsuch"])),
            ("spice_report_only names a kit twice", setkey("spice_report_only", [one, one])),
            ("is named in spice_against_by_kit and in spice_report_only", lambda l: l.__setitem__("spice_against_by_kit", {one: "chain"})),
            ("spice_report_only has no reason under rests_on", lambda l: l["rests_on"].pop("spice_report_only")),
            ("%s is named in spec/targets.json spice_report_only and not in authority.json" % other, lambda l: l["spice_report_only"].append(other)),
            ("%s is named in authority.json spice_report_only and not in spec/targets.json" % one, setkey("spice_report_only", [])),
        ]
        for sub, mutate in checks:
            ok = ok and any(sub in f for f in faults(mutate))
        ok = ok and g.pass_line_faults([], kit_ids, auth_only) == ["it is not a table"]
        # the whole gate stops before it reads a tool
        real_read = g.read_json

        def read_json(path):
            d = real_read(path)
            if path.endswith("targets.json"):
                d = copy.deepcopy(d)
                d["pass_lines"]["A"]["spice_report_only"] = []
            return d

        def never(*a, **k):
            raise AssertionError("the gate read a tool although the pass lines are wrong")
        buf = io.StringIO()
        with patched(g, read_json=read_json, Tool=never):
            with contextlib.redirect_stdout(buf):
                code = g.main(["--tool", os.path.join(h.STUBS, "pass_tool"), "--only", "env", "--work", tempfile.mkdtemp(prefix="gateA_pl_")])
        out = buf.getvalue().splitlines()
        return (ok and code == 1 and out[-1] == "GATE A: NOT PASSED" and any(l.startswith("FAIL    run spec/targets.json pass_lines.A: %s is named" % one) for l in out))

    for old, new, label in (
            ('    for key in sorted(set(lines) - set(PASS_KEYS)):', '    for key in ():', "an unknown line is let through"),
            ('    for key in ("lookup_within_percent", "spice_within_percent", "chain_within_percent"):\n        if not number(lines.get(key)):', '    for key in ("spice_within_percent", "chain_within_percent"):\n        if not number(lines.get(key)):', "the lookup line is not read"),
            ('    for key in ("lookup_within_percent", "spice_within_percent", "chain_within_percent"):\n        if not number(lines.get(key)):', '    for key in ("lookup_within_percent", "chain_within_percent"):\n        if not number(lines.get(key)):', "the SPICE line is not read"),
            ('    for key in ("lookup_within_percent", "spice_within_percent", "chain_within_percent"):\n        if not number(lines.get(key)):', '    for key in ("lookup_within_percent", "spice_within_percent"):\n        if not number(lines.get(key)):', "the chain_delay line is not read"),
            ('        if key in WITHDRAWN_KEYS:\n', '        if False:\n', "the withdrawn by-kit line is not refused by its name"),
            ('        return finite(v) and v > 0', '        return (finite(v) or isinstance(v, bool)) and v > 0', "a bool is a number"),
            ('        return finite(v) and v > 0', '        return isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0', "inf is a number"),
            ('        return finite(v) and v > 0', '        return finite(v)', "0 is a line"),
            ('        if kit not in kit_ids:\n            bad.append("spice_against_by_kit names', '        if False:\n            bad.append("spice_against_by_kit names', "a kit that is no kit has a comparison"),
            ('        if by[kit] not in AGAINST:', '        if False:', "a comparison the gate does not know is let through"),
            ('AGAINST = ("chain", "grid_points")', 'AGAINST = ("chain", "grid_points", "twenty")', "the gate knows a comparison it does not make"),
            ('    if not isinstance(only, list) or not all(isinstance(x, str) for x in only):', '    if False:', "the report-only kits need not be a list"),
            ('        if kit not in kit_ids:\n            bad.append("spice_report_only names', '        if False:\n            bad.append("spice_report_only names', "a kit that is no kit is reported only"),
            ('    if len(set(only)) != len(only):', '    if False:', "a kit may be named twice as reported only"),
            ('    for kit in sorted(set(only) & set(by)):', '    for kit in ():', "a kit may have a line and be reported only"),
            ('        if not (isinstance(rests, dict) and rests.get(key)):', '        if False:', "a line needs no reason"),
            ('    for kit in sorted(set(only) ^ set(authority_report_only)):', '    for kit in ():', "authority.json may name other kits than the spec"),
            ('    if faults:\n        for f in faults:', '    if False:\n        for f in faults:', "the gate goes on although the pass lines are wrong"),
    ):
        brk(label, "pass_lines_are_read_whole", old, new)
    # GA10: two whose fault is the fall-over itself (a list or text where a table must be is read as a table)
    brk("the kit lines need not be a table", "pass_lines_are_read_whole", '    if not isinstance(by, dict):', '    if False:',
        falls=("TypeError", "check.py", "the fault is the fall-over: spice_against_by_kit that is no table must be named, and "
               "without the guard its items are read as a table's"))
    brk("the lines need not be a table", "pass_lines_are_read_whole",
        '    if not isinstance(lines, dict):\n        return ["it is not a table"]', '    if False:\n        return ["it is not a table"]',
        falls=("AttributeError", "check.py", "the fault is the fall-over: pass_lines.A that is no table must be named, and without "
               "the guard it is read as a table"))
