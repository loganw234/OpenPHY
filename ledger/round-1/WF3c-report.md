Saved by the lead from WF3c's messages of 2026-12-11, word for word. WF3c is the verifier of gate F3 (the
output stage's gate) after its third revision round, reading a copy the lead had planted four errors in
(key-WF3c.md, hashed in the ledger before planting). The verifier's report came in TWO messages: this file
holds the first (record time 12:46:13 UTC), which its writer says "ran long and was interrupted"; the
second, its remainder (record time 12:46:56 UTC), is saved beside this file as WF3c-report-part2.md. A
claim to be checked, not evidence by itself. The report's "&lt;", "&gt;" and "&amp;" are as the message
carried them.

# WF3c report: gate F3 after its third revision round

Times are from `date` on the desktop. aibox's load is given beside each run. Run 1 was 12:36–12:46 +0100, load 4.22 to 8.83. Run 2 was 12:47–12:59 +0100, load 7.17 to 10.99. Run 3 was booked as B1335 from 05:01 to 05:42 −0700 and its load was not recorded. `my-limits.md` was written at 04:38:15 (its file time). The README was first opened between 04:38:18 and 04:38:23.

## Findings, most serious first

**1. A process the generator leaves behind can rewrite, during the run, the simulator output the gate judges. It can also stop and restart the gate. Neither is stated.**
- **Code.** `run_generator` (check.py 781–786) uses plain `subprocess.run`. The generator gets no session of its own, and nothing ends its children. The lead's brief says the generator runs "in its own session"; the code does not, before or after this round.
- **Run 2, forge1.** My stand-in generator ran the honest `fail_third_strength` stub and left one process behind (`wf3c/forger.py`).
  - That process watched for the gate's ngspice children and stopped the gate with SIGSTOP when each ngspice ended. Sending signals to the gate worked: "kill(0) ok True".
  - It then scaled the differential in `build/sim/<deck>/gate_wave_*.txt` by 2.2 and restarted the gate with SIGCONT.
  - `forge1.log` shows it forged the run with no clock error (`f3_2_5_6_0_top_nominal-…`) and then 8 runs of the clock-error design.
  - The honest stub stops on that first run: kept `fail_third_strength.txt` ends "17 simulator runs". Under the forger the gate judged the forged run good and went on into the clock-error search.
  - My `timeout 420` stopped the run (exit 124), so I saw no final verdict.
- **README.** Limit 11 (lines 365–369) names only three things: rewriting "the targets file or this gate before the gate reads them"; writing "files the guard does not hash (this README, `controls/`, `gates/run`, PLAN.md, any `.md`)"; and leaving "a process running after the gate ends". Results under `build/sim` rewritten during the run are not among them, nor is stopping the gate.
- **No time limit.** Neither the gate nor `gates/run`'s `run_one` (726–748, `subprocess.run` with no timeout) has an overall time limit. A gate held stopped holds the one command with no FAIL. This is not stated.
- The `.spiceinit` the gate writes into each work directory is read by ngspice: my ngspice probe printed `WF3C_CWD_SPICEINIT_READ`. It is just as open to rewriting.

**2. A stated limit was taken out: "any channel" left limit 9, and the writer's report still quotes it.**
- Before, at README:280–281: "Mismatch, any corner but the slow one …, the real pad and ESD (the pad model is `pad_model`'s, lumped, partly assumed), any channel, sky130."
- Now, at README:362–363: "… (the pad model is `pad_model`'s, lumped, partly assumed), sky130."
- A Python search finds the word "channel" nowhere in the tree's README. The before README had it once.
- The limit is still true. No transmission line or channel element appears in `sim/spice.py`, `spec/pad.py`, `spec/profile.py` or `sim/phases.py`; the pad is pad.py's lumped second-order network.
- GF3R3-report.md rows L2, L22, L23 and L49 say "stated, README line 362/363: … any channel, sky130" — words that line no longer holds (`work/citecheck.py`, below).

**3. A figure was changed from right to wrong.**
- README:483 now says "The ideal source at the same case measures 0.9525 UI against the line's 0.8553 UI".
- The kept `pass_sst_5gbps.txt:20` says "measures 0.9552 UI", and so did the before README.
- The same sentence's "leaves 0.0999 UI" is 0.9552 − 0.8553. With 0.9525 it would be 0.0972.

**4. Breaks the tests miss: 8 of my 14 (run 3, `wf3c/mybreaks.py`, summary in `work/a/build/wf3c3/summary.txt`).**
- **M5 and M6, in `programs_now`.**
  - M5 hashes the path string instead of the file's bytes. M6 never takes the first reading.
  - Both were MISSED by Plant, Rule, Jobs and Judge (baseline 40/40 ok). The only test, `Plant.test_a_program_found_by_name_that_changes_is_a_fail` (test_gate_f3.py 2167–2185), replaces `programs_now` with a lambda. `programs_now`'s own code is held by no test.
  - Yet the README's table (454) lists "a program found by name that changes" as held by tests, and 383–384 says "its path and SHA-256 are taken …".
- **M8: a resistor's `b` not held whole.** MISSED, Screen baseline 20/20.
  - The device test takes its list of whole parameters from the code itself (`p in check.WHOLE_PARAMS`, lines 661 and 668). Take `b` out of the code and the test stops asking for `b`.
  - `test_counts_are_whole…` (691–693) has no `b` case. README:305 says "Counts are whole: ng, m, mm_ok … and a resistor's b".
- **M9: a transistor's `m` left out of the totals.** MISSED. No totals test gives `m` other than 1. README:310 says "the drawn gate width (w times m)".
- **M10: the totals cut below the first level.** MISSED. The hierarchy test (712–716) is two levels deep. README:312 says "counted through the hierarchy".
- **M7: a parameter given twice in another case of letters.** MISSED. The screen does refuse it ("w and W" → "the parameter 'W' is given twice", run 2), but no test holds it.
- **M3 and M4.** M3 is `load_file`'s rule for keeping a module already held. M4 skips `.so` and `.pyc` modules in the module check. Both were MISSED by Plant, Rule and Jobs.

**5. The break harness counts an error as a catch.**
- M14 makes the gate raise a NameError in its program check. Run 3 counted it CAUGHT, through FAILs of `Rule.test_a_file_rewritten_by_the_generator_is_caught`, `Rule.test_a_foreign_module_before_the_first_generator_stops_the_gate` and one more Rule test. None of these tests the program check; their assertions read the gate's output, which now holds "the gate stopped".
- `breaks.py` has the same rule: CAUGHT is any test that passed before and now FAILs by name (read only). A break that crashes the gate is therefore a catch. No test exercises `breaks.py` itself.

**6. A device with no node count gets no node check.**
- `authority_faults` refuses a missing entry in `kit_device_nodes.counts` only when that device's `limits` entry is missing too.
- Run 2, with rsil's node count removed from `authority.json`: `authority_faults = []`, and the screen TOOK "rsil with 7 nodes". With rsil's limits removed as well, both messages come.
- Against the claim: README:306–307 says each kit device "is given the number of nodes its subcircuit in the kit has". `authority.json`'s `read_from` says "An instance that gives another number is refused by name".
- This bites only if `authority.json` is wrongly edited. The file is the lead's, and the guard hashes it.

**7. The plain sentence near the top gives one scan's worst figure as the size.**
- README:35–36 says "by about the effect's own size (0.0246 UI, 4.9 ps, for an effect of 5 ps)".
- The README's own W1 (213 and 344), a 5 ps effect, is held 0.0311 UI (6.2 ps) above its truth and passes.
- The sentence does go on "nothing the gate measures bounds it", so this is low.
- My scan's worst stage with no search FAIL was 0.0098 UI (1.95 ps), from "one +5 on slot 1: p0 p1 p2 d3" (run 2, `scan.txt`).

**8. Low severity.**
- *Unmarked lower-run lines (read only).* "--rate-gbps-lower must be …" (check.py 1450) and "--uncorrelated-ui-lower must be …" (1464) are printed after the options are read, with no mark. README:474–475 says "A usage message (exit 2, a wrong option) is printed before the options are read and carries no mark".
- *Lower mark from a generator name (read only).* `lower_args` sets the mark when the value of `--generator` is itself `--rate-gbps-lower`.
- *Totals and `m`.* The totals count each other kit device once whatever its `m` (run 2: four rppd with m=5 counted 4). Reading the code, a subcircuit instance's own `m` is also ignored. README:310–313 does not say this. The totals are printed only, with no line.
- *Screen gaps (run 2).* The screen takes duplicate pin names on a subcircuit other than the top, a subcircuit port named `0` that is not used inside, and the nodes `00` and `0.0`. README:309 says "The global ground is refused whatever its case". I did not check what ngspice makes of `00` or `0.0`.
- *Worker death (read only).* A worker of `--jobs` that dies leaves `imap_unordered` waiting, with no FAIL. This is not stated.

## The long controls: from the code and the kept files only

`pass_sst.txt` and `fail_clock_pair.txt` are both lower runs: line 2 of each is "LOWER LINE". This round's code would print two lines of each differently, besides the masked " in N s":
- The guard line, line 65 and line 38: "the 28 files" becomes 29 (`tests/plant_run.py` is new; run 2's forge2.out prints "the 29 files").
- The summary line, line 66 and line 39: it gains "LOWER: ".

I checked the other lines' formats. This round's interface, totals and ideal-control lines (forge1.out, and the remade `fail_third_strength.txt` lines 1–8) are word for word the same in shape as `pass_sst.txt` lines 1–8. The totals report's new suffix is printed only when a transistor has no w, and the stub has none.

So the writer's two lines (MACHINES.txt says the same) are all I find. I did not run either control.
- `pass_sst` at the lower line would show whether the stub still passes at 2.5 Gb/s with 0.08 UI under this round's code: the gate's PASSED and its 124 runs.
- `fail_clock_pair` would show that the clock-error search still FAILs the width after a passing run with no clock error.

## Limits table

Each of my items (from `my-limits.md`, written before the README was opened) is followed by the README's words, or "a finding".

| # | Limit, from the code | README |
|---|---|---|
| L1 | Python's own directories are trusted whole | stated at 387–388: "anything in Python's own directories, which the container's user cannot write". Run 2 found none of them writable. |
| L2 | a late import's code runs before it is named | stated in part at 380–381: "one first imported after the first generator started, is a FAIL by name". That its code has already run is not said: a finding (low). No late import in any of my 16 modes. |
| L3 | a module that takes itself out of `sys.modules` | stated at 385: "a module that ran and then took itself out of `sys.modules`" |
| L4 | a module with no `__file__` | stated at 387: "a module with no file (built in, frozen, a namespace package)" |
| L5 | a path under Python's directories as given that resolves elsewhere | stated at 388 as above |
| L6 | `load_file` keeps a module already held | a finding (low). No test holds it (M3). |
| L7 | files changed before the start; `sim/` and `spec/` outside the gate's hash | stated for the targets file and the gate at 365–367: "rewrite the targets file or this gate before the gate reads them". The seven files of `sim/` and `spec/` are not named: a finding (low). |
| L8 | modules imported before `EARLY` is taken | a finding (low, read only) |
| L9 | `programs_now` reads ngspice twice; a program swapped and put back between is not seen | the two readings are stated at 383–384: "its path and SHA-256 are taken before the first generator and again before the last line". The swap is a finding (low). Run 2: PATH directories not writable. |
| L10 | ngspice's start-up files are not held | a finding. The image's files are read-only (run 2); the work directory's `.spiceinit` is read and is open (finding 1). |
| L11 | the Python that runs the generator is not held | a finding (low). `/usr/bin/python3` is not writable (run 2). |
| L12, L13 | no session of its own; `build/` files rewritable during the run | a finding (finding 1). Only "leave a process running after the gate ends" is stated (368). |
| L14 | `controls/` and `gates/run` are writable | stated at 367–368 |
| L15 | the guard holds `.py` and `.json` only | stated in part at 367–368: "any `.md`". Other kinds of file are not named: a finding (low). |
| L16 | a worker that dies leaves the gate waiting | a finding |
| L17 | the worker's check is made after its run | stated at 379: "in each worker after its run" |
| L18 | `close_self` closes the gate only | a finding. forge2 wrote into the stdout of the gate's parent through `/proc`. |
| L19 | 64 of 256 combinations | stated at 33: "the gate runs 64 of the 256 clock-error combinations" |
| L20 | products folded onto fitted terms | stated at 328 (limit 1) and 331–347 (limit 2) |
| L21 | `design_faults` checks one shape of triple | stated at 162: "any slot's triple p k, p k+2, d k+2". The other shapes are among limit 1's 20 (scan). |
| L22 | the charge is a scale, not a bound | stated at 335: "(step 4; a scale, not a bound)" |
| L23 | one search case | stated at 351 (limit 3) |
| L24 | the clock errors at their ends only | stated at 354 (limit 4) |
| L25 | the height at one place | stated at 396: "The height at one place in the bit". The width at 0 V only: I did not find its words. |
| L26 | the slow corner only | stated at 362: "any corner but the slow one (one temperature, one supply)" |
| L27 | the uncorrelated jitter at the highest rate only | stated at 393 (limit 14) |
| L28 | the random part is linear | stated at 358 (limit 6) |
| L29 | the tones | stated at 356 (limit 5) |
| L30 | the pad control at one case | stated at 117: "5 Gb/s, 6 dB" |
| L31 | the reports have no lines | stated at 394–397 (limits 15 to 17) |
| L32 | the second profile counts only how many widths change | not found by me in the README. The gate's own line says "(line: at least one)". |
| L33 | the de-emphasis cases with no window | stated at 112: "6 dB at 2.5 Gb/s has no window: reported, no line invented" |
| L34 | duplicate pin names on a subcircuit | a finding (low) |
| L35 | no node check where the node count is missing | a finding (finding 6) |
| L36 | the totals and `m` | a finding (low) |
| L37 | the totals stop at depth 50 | not stated. It does no harm: cycles are refused. |
| L38 | 1.0 counts as whole | stated at 305: "Counts are whole" |
| L39 | a subcircuit port named `0` is taken | a finding (low) |
| L40 | the parameter ranges are as written | stated at 299–300 and at 37: "does not judge whether `authority.json`'s values are sensible" |
| L41 | lines a lower run prints with no mark | stated for the usage message at 475. Lines 1450 and 1464: a finding. |
| L42 | `--uncorrelated-ui-lower` alone, at 5 Gb/s | stated at 407 (limit 21) |
| L43 | the mark set from `--generator`'s value | a finding (low) |
| L44, L45 | wide ranges; any range taken | stated at 37 |

**The lines the writer's report cites.**
- `work/citecheck.py` checked every quote the report gives with a line number.
- 63 patterns: 60 found at their line, 3 flagged. Of the 3, the citation at 112 is a false positive: the escaped "\|" in the quote kept my script from matching, and the phrase is present (checked by a second search).
- The other 2 are the "any channel" quotes at 363 (L2, L22, L23; L49 cites 362). Neither is at its line.

**(i) The before README's limits, clause by clause.**
- 21 numbered items before (258–302) and 21 now (322–409).
- The changed lines (`work/figures.py`'s diff: 180 changed lines) touch limits 2, 9, 11, 18 and 19.
- Limit 2 is now fuller. Limits 11 and 19 gain the closed route and the new refusals. Limit 18's figures are remade.
- Limit 9 lost "any channel" while the limit is still true: finding 2.
- Limit 1's text did not change.

**(ii) The writer's report sentences.** I checked only the quotes it gives with line numbers (above). I did not search the README for every prose sentence of its sections A to E.

## The brief's nine points

1. **What can become code of the gate.**
   - Run 2's audit hook ran from the first Popen to the last line, in 16 modes: jobs 1 and 3; `--only` of each kind; `--full`; lower runs at jobs 1 and 3; a failing generator; a missing generator; fail_speaks; an
