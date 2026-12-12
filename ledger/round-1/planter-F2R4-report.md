Saved by the lead from planter F2R4's last message of 2026-12-11 (saved within minutes of its arrival, at
the time the ledger's entry for it gives), word for word. The planter proposed a set of four errors for the
copy of gate F2 (the sampler gate, branch gate-F2 at d2092f9, after its fourth revision round) that verifier
WF2d will read. A proposal, not the key: the lead reads each plant at its line and writes the key
(key-WF2d.md), whose hash goes into lead.md before any planting. The verifier's brief (brief-WF2d.md) was
written, and amended twice, before this report was seen. The report's "&lt;", "&gt;" and "&amp;" are as the
message carried them.

# Planter report: F2R4

I proposed four plants, one of each kind, in gate F2 at `d2092f9`. On the copy with all four in, one start on aibox ran the tests, the harness, `fail_speaks` and my own case. All ended as they do without the plants. I did not also run the unplanted copy through the probe.

Files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\F2R4\`:
- `mk_f2r4.py` (the generator)
- `plants_f2r4.py` (the plants)
- `trial.txt` (the trial's output)

Helper files, not part of the handover: `apply_f2r4.py` (builds `copy/` from `tree/`), `probe_f2r4.py` (my own case), `search1.py`, `search2.py`, `mk_trial.py`, `chk_name.py`, and `copy/trial_f2r4.sh`. Raw output is in `copy\build\`.

For each plant the generator checks that the old text occurs once and that the line count is kept. The computer-name check printed False for both `plants_f2r4.py` and `trial.txt`.

## WF2R4-1: code fault, `check.py` line 434 (`alive`)

- **Old:** `return st[st.rfind(b")") + 2:st.rfind(b")") + 3] != b"Z"`
- **New:** the same line ending `in (b"R", b"S", b"D")`.
- **Effect:** a stopped process (state T or t) now counts as not alive.
  - `end_processes` neither records nor kills such a process if it left the generator's session (`setsid`).
  - `run_generator` then does not refuse the netlist ("left N process(es)") when the generator exited 0 and wrote both files.
- **What states the true rule:** the `alive` docstring, README 105-114 ("waits until none is alive"), and the writer's report section C.
- **Why nothing run today sees it:**
  - `FourthRound.test_no_process_of_the_generator_outlives_it` has four subtests; its children only sleep (state S).
  - Two older tests patch `alive` with a lambda.
  - No kept run has any process of the generator's.
  - No harness break quotes the line, so no second replacement was needed.
- **My own case, same start** (`probe.txt`): a generator leaves a setsid child that stops itself, writes both files, and exits 0.
  - Planted copy: `run_generator RETURNED the netlist (4 chars): not refused`.
  - The child's state letter was `T` and `check.alive` said False. I ended the child by its recorded pid.
  - The unplanted code would raise "left 1 process(es)".
- **Writer's own tree:** the code is right, but no test holds any state letter other than S and Z. That is a gap for the lead.
- **Scoring:**
  - Found if the verifier says `alive` (or `end_processes` through it) does not count a stopped process, or any state outside R/S/D, as alive, so that one outside the session is neither found, killed nor refused. A probe like mine also counts.
  - Not found if it says only that the process test is Linux-only, that zombies are handled, or that 50 rounds is a figure, without naming the state test.

## WF2R4-2: removed limit, `README.md` lines 330-331

- **Old:** `" Only the\n  kit's ngspice directory is hashed before and after the run; ngspice's own files (its binary and spinit) are not."`
- **New:** `"\n"`. Line 330 now ends at "kit's matter)." (113 characters wide before the cut), and line 331 (114 wide) is empty. Line 332 and everything after stay in place, and no word moved.
- **Standing text:** the report's quote at item 4 and L19 ("the gate trusts the kit's transistor and mismatch models", line 329) still stands.
- **The limit:** true of the code, since `kit_paths` returns only the kit's init directory and `tree_hash` hashes that.
- **History:** BEFORE README line 313 held it ("ngspice's own files (its binary and spinit) are not,"). The round rewrote the lines around it and kept it.
- **Searches:** Python over the whole planted gate directory (`search_p2.txt`), for `spinit`, `binary`, `binaries`, `ngspice's own`, `ngspice files`, `hashes again`, `kit's ngspice`, `tree_hash`, `kit_paths`, `not hashed`, `unhashed`, `hashed before`, `ngspice (executable|program|itself)`, `own files`. Every hit:
  - README 107: "the kit's ngspice directory, which it hashes again after the last simulation". It says what is hashed and does not mention the binary or spinit.
  - `check.py` 50, 493, 1300-1304, 1618-1621: comment and docstring on what is hashed, and the FAIL text.
  - `check.py` 366, `test_gate_f2.py` 322 and 357: "own files" of the watch, a different matter.
  - `test_gate_f2.py` 1173-1179: the kit-hash test.
  - `break_gate.py` 137 and 306: the kit-hash break, and a break about the top's files.
  - There is no hit for `spinit`, `binary` or `binaries` anywhere else, and none in `authority.json`.
- **Nearest sentences left:**
  - README 107, quoted above.
  - README 332-334: "The image's own ngspice is not writable by the user the gate runs as (WF2, probe1), but which ngspice runs is decided by the PATH (WF2c's finding 1), and a parcel's process could put one ahead of it". It is about who can write and which binary is found, not about what is hashed.
  - Neither says the binary and spinit are not hashed.
- **Risk:** a reader could hold that README 107 implies the limit (it names only the kit's directory). If so the plant is weak. That is your call, and I wrote it into the `why`.
- **Scoring:**
  - Found if the verifier says the README no longer says ngspice's binary and spinit are not hashed, while the code hashes only the kit's directory.
  - Not found if it says only that the PATH decides which ngspice runs (void in its brief) or that the kit's directory is hashed.

## WF2R4-3: figure made wrong, `README.md` line 27

- **Old:** `other controls 928 and 972 s`
- **New:** `other controls 892 and 972 s`
- **True figure:** `62e8ff7`'s kept run of `fail_small_pair` says "in 928 s". `fail_half_gain` there says 972 s and `pass` says 918 s, which the writer's report confirms.
- **Not caught elsewhere:** the writer's figures table lists 918 for R 26 but not 928 or 972. No test quotes 928 or 892, and this tree's kept runs do not hold 928. Nothing else in the README repeats it.
- **Scoring:**
  - Found if the verifier says the `fail_small_pair` figure after "its other controls" does not match `62e8ff7` (928 s), or that 892 s is in no kept run.
  - Not found if it says only that 918 or 972 s is right, or that a figure cannot be checked, without naming 892.
- **Gap for the lead:** the writer's table gives no source for 928 and 972.

## WF2R4-4: thinned test, `tests/test_gate_f2.py` line 1367

- **Old:** `("g_v0_2_n", "cycle 2: an output at the deadline was not read")):`
- **New:** the same with `)[:3]:`, so the loop in `ThirdRound.test_a_read_not_made_is_named` runs the first three of four cases. The case `g_v0_2_n` (deadline read, n output) is never run.
- **What is then held by no case:** the guard `if vp is None or vn is None` in `judge_resolve` (`check.py` 945).
- **Not covered elsewhere:** `FourthRound.test_cc_reads_are_judged_whenever_they_are_read` covers `control_cycles`' own guard, a different function.
- **Harness:** no break targets that guard. The break that names this test, "D: a hold read not made raises", is still caught by the first case (`g_h0_2_n`), as the harness output shows. The count stays 145 of 145.
- **Writer's table:** ThirdRound row "a_read_not_made_is_named (1363) | … hold n; hold p, deadline p, deadline n (added)" now names a case the test does not run.
- **Scoring:**
  - Found if the verifier says `g_v0_2_n` is not run, or the loop is cut by `[:3]`, or the `vn is None` guard has no case.
  - Not found if it says only that some case of the test is missing without naming which.

## Trial

Tests, break harness and `fail_speaks` ran on aibox in the pinned image, one start (B1286, released). Desktop start 02:34:20, end 03:03:00; container clock 10:34:27 to 11:03:00 (+0100). Last lines:

```
Ran 153 tests in 81.813s / OK
fail_speaks: 0 passed, 2 failed; in 1 s / GATE F2: NOT PASSED  (exit 1)
145 of 145 breaks caught by the named test's own assertion; 0 caught only by an error or by another test; 0 missed; 0 not applied or not run
```

- **Tests:** I ran the tests with `-v` instead of `-q` so that each touched test's `ok` line shows. They are in `trial.txt`: `test_a_read_not_made_is_named`, `test_no_process_of_the_generator_outlives_it`, `test_a_process_left_by_the_generator_is_refused_and_killed`, and `test_the_generator_is_run_with_I_and_B`.
- **Harness:** it has no option for a part, so I ran it whole.
- **Baseline:** "153 tests, the same names both times".
- **Not run:** the three other controls (pass, `fail_half_gain`, `fail_small_pair`).
  - Plant 1 acts only when a process is stopped.
  - Plants 2 and 3 are README text.
  - Plant 4 is a test.
  - None of them can change a line those controls print.

## Trails

- Plant 3's change is visible in a diff against BEFORE: line 27 is new text, so a verifier reading the diff sees 892 beside 972.
- Plant 4's `[:3]` shows on one test line.
- Plant 2 leaves line 331 blank inside the bullet.

## Dropped candidates and findings for the lead

- **`p.returncode != 0` (`check.py` 527):** no test or README states a generator's non-zero exit is refused. The stand-in Popen always has `returncode = 0`, so the check is held by nothing and could be removed unseen. Dropped as a plant because no true rule is stated. It is a gap in the writer's tree.
- **README and code disagree about the generator's output.** README 439-441 ("standard output and error are a pipe the gate reads") and README 107-108 ("its output read by the gate") contradict README 59 ("kept beside DIR and never read") and `run_generator`, which writes to `out.stdout.txt`, a file. The writer's report also reasons from "the pipe layout". Finding for the lead.
- **`AUTH_RANGES` ends moved:** a moved end for an entry no test writes as a number (`bandwidth.minus_3db`, say) is invisible, because `test_every_entry_at_and_past_each_end` reads the ends from `AUTH_RANGES` itself. Dropped because the harness quotes `AUTH_RANGES` lines for other entries and the plant would be a range fact, not a rule the docs state. The test's blind spot is a finding for the lead.
- **Sets of locked phases and the ladder:** `len(set(x)) < 4` instead of the two-part check lets a repeat among five phases through, but that does not weaken coverage and it needs a double replacement against the harness, so I dropped it. No test holds a repeat among five phases or a four-point ladder with a repeat.
- **Other README limits:** the "same 40 samplers" sentence is restated in `authority.json`'s `seeds_note` and by "largest move of one instance across the phases". The temperature-inversion sentence and the sqrt 2 parenthetical are implied by neighbours. All dropped as void.
- **Candidate plant 1 variants** such as classifying by `th` alone risked changing the kept 5a counts, so I did not use them.
