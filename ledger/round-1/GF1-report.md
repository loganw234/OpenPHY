Saved by the lead from GF1's message of 2026-12-10 (saved at 07:37 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. GF1 is the writer of gate F1's draft (the ring),
in worktree gate-F1.

GF1 report. Gate F1 is drafted and committed on gate-F1 as **9cd9f9e**. The passing stub passes at 1.919 GHz, and each failing stub fails only the check it was built to fail. All four kept runs come from the final code. The last run ended at 07:35, before the 08:25 window. Booking B0996 is released and nothing of mine is still running.

**1. Blocking question**
- Nothing blocks the merge.
- Parcel A's profile does not exist yet. So the gate's plain command (default `--profile profiles/ihp-sg13g2.json`) cannot run in gates/run until A lands. The controls use my stand-in profiles in `cells/ring/gate/profiles/*.standin.json`.
- `cells/ring/` is only reserved for F1. Until the entry in part 8 goes in, gates/run will name `cells/ring/gate` as a gate with no parcel.
- No lower-line pass control was needed.

**2. Interface**
```
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I cells/ring/gate/check.py \
    [--profile P] [--generator G] [--line-ghz F] [--sky130-profile P] [--work DIR] \
    [--only generator,reach,cover,spacing,controls,reports] [--jobs 2]
```
- The gate runs the generator as `python -I G --profile --supplies --out`, with a bare environment, in its own session.
- The generator writes `prediction.json` and `ring_stage.<option>.spice`.
  - The stage is subcircuit `ring_stage`, or all four of `ring_stage_0..3`.
  - Ports: `inp inn outp outn vdd vss vctl`.
  - Only X lines calling `sg13_lv/hv_nmos/pmos`, `rppd`, `rsil` or `rhigh`, with parameters `w l ng m b`.
- The gate writes everything else in the deck: models, corner, supplies, loads, `.ic`, `mm_ok=1`, and a `.control` holding `set num_threads=1` with no `run`.
- Every line the gate prints goes through one escaping function.
- The last line is `GATE F1: PASSED` or `GATE F1: NOT PASSED`; at any `--line-ghz` other than F1's, the verdict line says so.

**3. The checks**

| Check | What passes | Where the line lives / what it rests on |
|---|---|---|
| 5a | Generator ran before any simulation; prediction well formed, f = 1000/(8t) within 1% | `check.py`; brief |
| 5b | The netlist screen | `bench.screen`, allow-list in `authority.json`; your rules of 22:15 and today |
| 5c | Device sizes change when every gate delay is ×1.5 | `authority.json`; brief |
| 1 Reach | Slow corner, claimed option, loaded by 4 × 1.0 × measured stage input C_in: at least 1.919 GHz | `spec/targets.json`; `--line-ghz` moves it |
| 3 Cover | At slow and fast: oscillating points unbroken, monotonic, reaching ≤1.25 and ≥1.62 GHz | `spec/targets.json` |
| 4 Spacing | At 1.25, 1.5 and 1.62 GHz, 30 seeds in `ss_mismatch`: max(mean+3sd) − min(mean−3sd) ≤ 0.0075 of a period | `spec/targets.json` |
| 6a Doubling | Measured fall within 10% of the fall predicted by T(2L) = 2T(L) − T(0) | `authority.json`, proposed |
| 6b Process swap | ff in place of ss raises the frequency at least 5% | `authority.json`, proposed |
| 7 | Reported only (part 4) | — |

- C_in is measured as the charge through a 0 V source at a stage input, over the swing driving it.
- Spacing: each seed's eight positions are first taken about their own mean. The 90% interval on each sd is ×0.83 to ×1.28 (chi-square, 29 degrees of freedom).
- 6a and 6b run at the control that puts the loaded slow ring at 1.435 GHz, the middle of the band.

**4. Stub outputs** (aibox, pinned image, two processes; stdout kept byte for byte in `cells/ring/gate/controls/`; stderr empty)
- **pass_ring: PASSED, 12 of 12, 1998 s.**
  - Reach 2.288 GHz (predicted 2.585).
  - Cover: slow 0.6538 to 2.288 GHz, fast 0.4746 to 3.664 GHz.
  - Spacing 0.00678 / 0.00672 / 0.00664 of a period. The line lies inside each 90% interval, and the gate prints that.
  - 6a: 1.439 → 0.8742 GHz, predicted 0.8766. 6b: +90.7%.
  - Reports:
    - The 0.9 V core option reaches 1.206 GHz; at 1.0 V, 1.57 GHz.
    - Reach against 2.487 GHz: no. Against 0.959 GHz: yes.
    - Lowest frequency at the fast corner: 0.4746 GHz.
    - Control gain at 1.25 GHz: 5.74 GHz/V slow, 8.72 GHz/V fast. At 0.625 GHz: 6.81 GHz/V fast; the slow sweep does not reach 0.625 GHz.
    - Supply sensitivity 6.6% per 100 mV.
    - Phase noise is not simulated: 38.2 mW at 1.25 GHz gives a floor of −117.8 dBc/Hz at 1 MHz.
    - The same generator on sky130A: 0.7166 to 1.593 GHz.
- **fail_slow:** fails check 1 only (1.731 GHz), 2638 s.
- **fail_unequal:** fails check 4 only, at all three frequencies (0.01564 / 0.01645 / 0.01705), 2561 s.
- **fail_speaks:** fails 5b only (`.meas` refused by name); nothing is simulated.
- **FO4, my own run:** 121.3 ps slow against 96.7 ps from Liberty, and 78.2 ps typical against 61.4 ps. This reproduces gate A's 121.4 ps. I adjusted no line.
- **Threads:** no `run` is in any `.control`, and each log holds exactly one transient. The gate also sets `OMP_THREAD_LIMIT=1`.
- **These are the third set of kept runs.**
  - The first set was voided when I moved 6a/6b off the top of the control: fail_unequal stopped oscillating there with no load attached.
  - The second set was voided because that edit also moved a report. A diff between two pass runs showed it, and it is fixed.

**5. Tests and breaks**
- 49 tests, all pass in the image (in `tests/test_gate_f1.py` and `tests/test_rule_abc.py`).
- My deliberate breaks: 19 of 19 caught in the image (18 of 19 on Windows, where the (c) test is skipped). The three you asked for are among them: the one-sided doubling comparison, the spacing line widened ×1.5, and the skipped cover checks (monotonic and unbroken run).
- **The rule (a)(b)(c):**
  - (a) Targets, authority and both profiles are read before the first generator process. The generator gets a fresh copy of the profile from the gate's own bytes each run. Targets, authority and the kit's model and init files are hashed before and checked before the verdict. Test: a generator that rewrites the profile file changes nothing in what the gate prints.
  - (b) One escaping printer, `check.out()`. Argparse messages and any error that stops the gate go through it; the parcel's text is cut short. Tests: a prediction's `from` text, and a doubled JSON key, each carrying LF, CR, FF, VT and U+2028 followed by a PASS line and the passing verdict. No line but the gate's own starts with PASS or the verdict.
  - (c) `prctl(PR_SET_DUMPABLE, 0)` must return 0 on Linux, or the gate stops. Test (Linux only): a generator writing to `/proc/<gate>/fd/1` gets PermissionError.
- **Cards that can print, run or measure** (`.control .meas .print .include .lib .param` echo, shell, B and E sources, and the rest) are refused by the positive list (test `Cards`).
- **Reading as ngspice does:** where ngspice might read the text differently, the reader refuses the line instead of trying to match it:
  - any character outside letters, digits, blanks and `_ . = + - *`, on any line, comments included;
  - any line starting with a blank;
  - a `+` continuation after a comment or blank line;
  - `.ends` followed by another name.
  - Card names are compared without case, and the deck holds only the gate's own rewritten lines.
  - One test each. The first form of the `.meas` break survived, so I added a test for cards the list does not name.

**6. Lines and files not in spec/ or the manifests**
- Proposed in `authority.json` only: minimum swing 0.4 of the supply, doubling tolerance 0.1, process-swap rise 0.05, and the two supply options' voltages (assumed).
- The stand-in profiles, until parcel A delivers real ones.

**7. Not checked, not done, briefs wrong**
- **Not checked:** the regulator, layout, the real interpolator, the typical corner, supply noise over time, jitter, duty cycle, behaviour between sweep points, and start-up from rest. A generator that escapes its own session (double fork) is not stopped.
- **Finding for parcel F1:** SG13G2's mismatch model draws each instance's length (2 nm sd) and width (4 nm sd) independently of its size, and `ng`/`m` do not split that draw.
  - Widening the first stub ×4 and ×8 only moved spacing from 0.0131 to 0.0122 and 0.0106.
  - Passing needed widths ×4 with every device written as six separate instances.
- **Margins are thin:**
  - The pass stub's spacing is not settled by 30 seeds.
  - fail_slow's spacing at 1.62 GHz is 3% under the line.
- **Not done:** no test would have caught the moved report; a diff found it.
- **What the briefs got wrong:**
  - The phase_spacing_note's last sentence, as you said.
  - Gate A's FO4 is no longer unverified: my run reproduces it.
- **Machines:**
  - My 23:58 run died in the 00:52 kill. I stopped its container myself (`docker stop b585ce353ea0`) at about 00:53, before your rule reached me; I have not touched aibox's Docker since.
  - One run at 00:54 used three processes; every later run used two.
  - No subagent spawned.

**8. Proposed `gates/parcels.json` entry** (commit 9cd9f9e on gate-F1; the hash is over the committed gate tree)
```json
{"id": "F1", "name": "Ring", "directories": ["cells/ring/"], "gate": "cells/ring/gate",
 "gate_sha256": "e9e71c888d67b20ec6d02ba1ad90af48a628bc2907395432724041ae2523bd52",
 "pass_lines_sha256": "f3b11780adcd16ceab1d7577f3e7c6b19da9973968ade91c71cf82503f2aa518",
 "work": "cells/ring/generate.py", "command": ["cells/ring/gate/check.py"], "in_image": true,
 "controls": [
  {"name": "failing stub: a netlist that tries to speak (.meas, .print)", "command": ["cells/ring/gate/check.py", "--profile", "cells/ring/gate/profiles/ihp-sg13g2.standin.json", "--sky130-profile", "cells/ring/gate/profiles/sky130A.standin.json", "--generator", "cells/ring/gate/stubs/fail_speaks.py"], "must": "fail", "kept": "cells/ring/gate/controls/fail_speaks.txt"},
  {"name": "failing stub: too slow (reach only)", "command": ["cells/ring/gate/check.py", "--profile", "cells/ring/gate/profiles/ihp-sg13g2.standin.json", "--sky130-profile", "cells/ring/gate/profiles/sky130A.standin.json", "--generator", "cells/ring/gate/stubs/fail_slow.py"], "must": "fail", "kept": "cells/ring/gate/controls/fail_slow.txt"},
  {"name": "failing stub: unequal stages (spacing only)", "command": ["cells/ring/gate/check.py", "--profile", "cells/ring/gate/profiles/ihp-sg13g2.standin.json", "--sky130-profile", "cells/ring/gate/profiles/sky130A.standin.json", "--generator", "cells/ring/gate/stubs/fail_unequal.py"], "must": "fail", "kept": "cells/ring/gate/controls/fail_unequal.txt"},
  {"name": "passing stub: hand-made ring at the row's line", "command": ["cells/ring/gate/check.py", "--profile", "cells/ring/gate/profiles/ihp-sg13g2.standin.json", "--sky130-profile", "cells/ring/gate/profiles/sky130A.standin.json", "--generator", "cells/ring/gate/stubs/pass_ring.py"], "must": "pass", "kept": "cells/ring/gate/controls/pass_ring.txt"}],
 "entered": "P0b", "verdicts": {"passed": "GATE F1: PASSED", "not_passed": "GATE F1: NOT PASSED"}}
```

The ledger (`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF1.md`) ends with this report. A failed file write left the first report entry as a heading with no body; the entry after it carries the report, in shorter form. The break script and the raw run outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF1\`.
