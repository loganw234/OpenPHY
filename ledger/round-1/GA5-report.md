Saved by the lead from GA5's message of 2026-12-10 (received about 04:55), word for word, by a script from the
session's transcript. GA5 is the writer of gate A's fifth round. Not yet read by a verifier.

Report from GA5. Gate A's seven items are done and committed. Two gaps: I did not rerun `uncovered.py`, and I did not compute the gate hash.

**Commit:** `396cb46` on `gate-A5`, on top of `ed92c16`. The message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`, per the coordinator's correction. No push.

**Items 1 to 7: what I did, and what holds it**

1. **Independence from the gate's reader.** The worker (`toolworker.py`) and the profile command now run under an audit hook. It notes any code file opened from under the gate directory but outside the tool's own directory, and any module loaded from there. It also notes the gate directory on `sys.path`. Any of these fails a line named `run`. The profile command now runs through `toolworker.py --profile`.
   - Held by stub `fail_reads_the_gate` (the registered `wa_libref` control; the kept run fails only `run`) and scenarios `tool_does_not_stand_on_the_gate` and `watch_sees_what_it_must`.
   - "What it cannot stop" now says that a tool that reads the reader's text and runs it, or copies it, is not stopped. It also says a tool that exits or kills the worker before its result is written hides a leak. The defence is the lead's verifier reading the tool's source.

2. **Check 2.**
   - **Cases:** each end of each axis is now asked near (1.01 times the last entry, 0.99 times the first) and far. That is 8 cases per kit.
   - **Case guards:** the gate also checks its own cases (coverage, limit equal to the quoted axis end, near and far ratios, the other coordinate inside its axis).
   - **Message contract:** exact words are below.
   - Held by stub `fail_vague_refusal` (the `wa_vague` control; the kept run fails 24 check-2 lines only) and scenarios `refusal_message_is_judged`, `near_cases_are_refused` and `outside_cases_are_guarded`.
   - The verifier's three unseen message-test breaks are written as breaks, among them the digits of the cell name counting as figures of the message.

3. **The pin.** 1d asks `pin_capacitance_ff` for both inputs of each kit's NAND, in the slow file, against lines quoted in `authority.json`. 1a confirms each quoted pin line, so there are now 102 quoted lines per kit.
   - Held by stub `fail_any_pin` (the `wa_anypin` control; the kept run fails 3 lines of 1d) and scenario `pin_capacitance_tells_pins`.

4. **Where the lines live.** `spice_report_only` is read from `spec/targets.json` `pass_lines.A`. `pass_line_faults` checks the whole `pass_lines.A` block before anything runs. A kit named in the spec and not in `authority.json`, or the other way round, fails by name.
   - Held by scenario `pass_lines_are_read_whole` (its 22 breaks are in the 275) and `main_runs_what_is_named`.
   - `authority.json` now only keeps the reason for each report-only kit.

5. **Break harness.** All five rules are in force: baseline first, with a printed baseline line; a catch needs a scenario that held on the baseline and returns false; an anchor not found, a typing error or a raise is not a catch; every break is a `subTest`; skips are printed and counted, and none are allowed in the image.
   - The harness is tested by `test_harness_judges_a_break_by_the_rules`.
   - The verifier's four unseen breaks are added with scenarios.
   - The first full run showed 35 breaks that were not caught by the rules: 31 caught only by an exception and 4 missed. I fixed them.
     - Scenarios now return false instead of raising.
     - One break whose anchor matched two places is split in two.
     - I dropped one break (`authority.json decides which kit has no line`) because it is an equivalent mutant: the two lists are held equal, so the mutation changes nothing.
   - `one.py` follows the same rules.

6. **Documents.** README now says: the chain is `twolevel`; a call that prints is not a FAIL (`fail_speaks` prints and passes 1d); the quoted-line count is 102; the near cases, the NAND pins and the pass lines read whole; the harness rules; and the test counts. The `fail_speaks` stub docstring is corrected.

7. **Kept runs and tests.** All seven controls were regenerated on aibox on the final tree, then the tests were run on that same tree. The kept files were stripped of the carriage returns aibox adds, and I confirmed none remain (0 per file). I read the carriage-return count of `controls/` files and the `t_full3.txt` output.

**The exact words README requires of a refusal.** The message must hold:
1. the cell's name, as in the call;
2. the table's name;
3. the variable name of the axis that was passed, and not the variable name of the other axis;
4. the value asked for on that axis;
5. the end of that axis it passed.

Values 4 and 5 are in the call's units, as decimal numbers to within 1e-4. The digits of the cell's and table's names are not counted as figures. README states that a message naming both axes, or the other one, fails.

**Tests' last lines** (`controls/tests.txt`, full tests on the final tree, 967.867 s):
```
Ran 7 tests in 967.867s
OK
breaks: 275 of 275 caught, each by a scenario that held on the gate as it is (baseline 50 of 50; 0 breaks skipped for want of the image)
skipped for want of the image: 0 scenarios (in the image none may be skipped; this run is in the image)
```

**Each control's last line, and whether its kept run was replaced**

| Control | Last line | Kept run replaced? |
|---|---|---|
| `pass_tool` | `98 passed, 0 failed, 20 reports with no pass line, in 218 s`, then `GATE A: PASSED` | yes |
| `fail_axes_file_order` | `89 passed, 3 failed, 6 reports ... in 55 s`, then `GATE A: NOT PASSED` | yes |
| `fail_clamp` | `68 passed, 24 failed, 6 reports ... in 56 s`, then `GATE A: NOT PASSED` | yes |
| `fail_speaks` | `89 passed, 3 failed, 6 reports ... in 53 s`, then `GATE A: NOT PASSED` (fails 4b) | yes |
| `fail_vague_refusal` | `68 passed, 24 failed, 6 reports ... in 56 s`, then `GATE A: NOT PASSED` | new |
| `fail_any_pin` | `89 passed, 3 failed, 6 reports ... in 57 s`, then `GATE A: NOT PASSED` | new |
| `fail_reads_the_gate` | `91 passed, 1 failed, 6 reports ... in 67 s`, then `GATE A: NOT PASSED` | new |

`pass_tool_at_the_plans_15.txt` is left as it is. It is a record of why the SG13G2 line was moved, not a control.

**New controls, in registry form** (not added to `gates/parcels.json`, which is not mine). Each command is `tools/profile/gate/check.py --tool ... --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7`, and each must fail:
- `failing stub: a refusal too vague to say which axis` runs `--tool tools/profile/gate/stubs/fail_vague_refusal`; kept run `tools/profile/gate/controls/fail_vague_refusal.txt`.
- `failing stub: a pin capacitance that ignores the pin` runs `--tool tools/profile/gate/stubs/fail_any_pin`; kept run `tools/profile/gate/controls/fail_any_pin.txt`.
- `failing stub: a tool that stands on the gate's own reader` runs `--tool tools/profile/gate/stubs/fail_reads_the_gate`; kept run `tools/profile/gate/controls/fail_reads_the_gate.txt`.

Also kept: `tools/profile/gate/controls/tests.txt`, the last lines of the tests.

**Found beyond the verifier**
- The gate writes `__pycache__` into its own directory on aibox, because it is not run with `-B`. `git status` ignores it. The `fail_reads_the_gate` leak line therefore names `__pycache__/libref.cpython-312.pyc`, not `libref.py`.
- `authority.json` still carries stale "Not enforced until spec/targets.json holds it" text in the by-kit reason. I left it alone, as ordered.
- WA's `wa_swapslew` stub passes at sky130 slow (-0.08 percent). I did not address it.
- A cell name's digits could satisfy a missing end value (for example the `_1` in `sg13g2_inv_1` against an axis end of 1). I fixed it by scrubbing the cell and table names before reading numbers.
- A break in my own new tests ("profile command is not given its arguments") made the test run write stray files into the tree. I fixed it, and the final tree is clean.

**Not done or not run**
- I did not rerun `uncovered.py`, so the README's "Untested, by name" list is the pre-round-5 list and says so.
- I did not compute the gate hash.
- I did not edit `gates/parcels.json`, so the three new controls are unregistered until the lead adds them. `gates/run` was not run.
- The case-by-case check-2 inventory of the verifier's finding 7 was not needed. The "sky130A reported only" plant is not in my tree: the spec already says `gf180mcuD`.
- One residual weakness in the harness: a break text that has a typing error surfacing as something other than `SyntaxError` or `NameError`, inside the seven scenarios that turn "the gate fell over" into false, would count as caught. README says so.
- The two bookings I made (B0988, B0990) were released. I booked B0991-style window for the last test run, and it is not yet released; it expires on its own.
