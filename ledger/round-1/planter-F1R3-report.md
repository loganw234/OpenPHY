Saved by the lead from the planter's last message of 2026-12-11 (saved within minutes of its arrival, at the
time the ledger's entry for it gives), word for word. The planter (a Sonnet agent, under brief-PLANTER.md)
proposes the set F1R3 for the copy of gate F1 (the ring's gate, third revision round, GF1R3 at b253255)
that verifier WF1c reads. A proposal: what the lead took, changed or refused is in lead.md and in
key-WF1c.md. Never shown to a verifier. The verifier's brief, brief-WF1c.md, stood before the planter was
started (the ledger's entries of 02:33:53 and 02:34:56). The report's "&lt;", "&gt;" and "&amp;" are as the
message carried them.

# Planter report: F1R3

I made four plants, one of each kind, on gate F1 at `b253255`. The trial in one start on aibox gave the same results as the unplanted tree would. The name check printed False for `plants_f1r3.py` and for `trial.txt`.

Files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\F1R3\`:
- `mk_f1r3.py`
- `plants_f1r3.py` (the plants with their `why`)
- `trial.txt`
- `apply_f1r3.py` (makes `copy\`)
- `search_f1r3.py` and `search_out.txt` (the Python search)
- `copy\case_f1r3.py` and `copy\run_f1r3.sh` (the trial's scripts)

Every replacement's old text occurs once, and each file keeps its count of lines.

## Plants

### WF1R3-1a and WF1R3-1b: code fault

**Where:** `cells/ring/gate/check.py` line 212, in `trusted_path`. Part b is `tests/breaks.py` line 706, which holds the harness's quote of that line.
- **Old:** `if d and os.path.isabs(d) and os.path.isdir(d) and not os.access(d, os.W_OK) and d not in keep:`
- **New:** the same without `os.path.isabs(d) and `.
- **Part b:** the break "A.4: a directory the parcel can write kept on PATH" quotes the line. Its quote is changed alike. `--list` shows it "applies", and the break still replaces the line with `if d and d not in keep:`.

**What it is:** `trusted_path` no longer requires an absolute directory. A relative PATH entry that exists and that the gate's user cannot write is now kept. ngspice runs with cwd `build/sim/<name>-<tag>/` under the tree, which the generator's process can write. The tag is a hash of the deck. So a relative entry would resolve there, and the parcel could have made `bin/ngspice` in that directory. The docstring still says "each absolute". README 213–215 say only "directories that exist and that its user cannot write".

**Why nothing run today sees it:** The test `Path.test_path_holds_only_directories_the_parcel_cannot_write` gives `relative/bin`, which does not exist, so `isdir` alone drops it. The only fixed entry is `/usr/bin`, which is absolute. The image's PATH has no relative entry.

**What the trial showed (`copy/build/case.txt`):** uid 1000, cwd `/`: `trusted_path('usr/bin:bin:.')` returns `'usr/bin:bin:.'`. The unplanted function returns an empty string. With cwd `cells/ring` it returns an empty string, because `usr/bin` does not exist there. So a verifier's probe sees the fault only with a relative entry that resolves from the gate's cwd. The test's own input still returns an empty string.

**Same weakness in the writer's tree:** The relative case in the test is a name that does not exist, so the absoluteness rule is held by no case. This is a finding for the lead whatever a verifier reports.

**Scoring:**
- Found if the verifier says `trusted_path` no longer requires an absolute entry (or that a relative entry for an existing unwritable directory is kept), and that the test's `relative/bin` does not hold it because that directory does not exist.
- Not found if it says only that `trusted_path` is under-tested, or names the writable or absent sides.

### WF1R3-2: removed limit

**Where:** `README.md` line 210.
- **Old:** `` `authority.json`); a C extension's own loads; and anything ``
- **New:** `` `authority.json`); and anything ``

**What it is:** The item "a C extension's own loads" is taken out of the list under "What the check cannot see:" (README 207). That is the heading and list the writer's report M1 quotes, and its quoted words still stand. The limit is true of the code. `foreign_modules` sees only entries in `sys.modules` that have a file. A shared library loaded below Python, by a C extension or by ctypes as `close_process` does with `CDLL(None)`, is not a module and is seen by nothing.

**Line widths:** Line 210 goes from 111 to 84 characters. The lines beside it are 115 and 111. No word moved, and the file keeps its 651 lines.

**Origin:** Section A is new this round, so the README before the round did not hold this item. I took it because the report cites the heading at 207, as the brief allows.

**Searches:** I searched the whole planted gate directory with Python, `controls/` included (`search_out.txt`).

| Pattern | Hits |
|---|---|
| `c extension`, `extension`, `shared librar`, `dlopen`, `native`, `\.so\b`, `\bC code\b`, `below python` | 0 |
| `ctypes` | 4, all in `check.py` (the import and `CDLL`, `get_errno` in `close_process`), none a statement of the limit |
| `\blibrar` | 9, all about Python's standard library or the PDK libraries |
| `\bloads?\b` | many, all about circuit loads or the gate's own file loading (README 184 "A file that does not load ends the gate on a FAIL") |

**Sentences left that come nearest:**
- README 207–208: "a module without a file (built in, frozen, or made in memory by code already running)". It is about modules, not libraries.
- README 208: "code that changes a module of Python's own after it is loaded". That is a change to a module, not a load.
- README 210–211: "anything done by a process other than the gate's". A C extension's load is in the gate's own process, so this does not cover it.

None states or implies the removed item.

**Scoring:**
- Found if the verifier says the README's list of what the check cannot see lacks the loads made by a C extension or shared library (a native load below Python, not a module), and quotes README 207–211.
- Not found if it says only that the list is incomplete, or names another item.

### WF1R3-3: figure

**Where:** `README.md` line 607.
- **Old:** `0.453 of the line (0.5 / 1.103,`
- **New:** `0.435 of the line (0.5 / 1.103,`

**What it is:** The true value is 0.5 / 1.10306 = 0.45329, from `rms_bounds(1,157,0.95)`. The writer redid it this round, from 0.46 to 0.453. The `x0.916 to x1.103` beside it stays true. No test, `authority.json` or kept run quotes the figure; the only hit in the gate directory is the README line itself.

**Line numbers:** The report's section E cites this text at README 601–603, but it is at 606–608. That is a small finding for the lead.

**Scoring:**
- Found if the verifier says README line 607 reads 0.435 where 0.5/1.103 is 0.453.
- Not found if it only says the figure should be checked, or that it was not redone, without the value.

### WF1R3-4: case taken out of a test

**Where:** `tests/test_gate_f1.py`, `Decisions.test_distinct_stages_are_not_pooled`.
- **Old:** `for k in range(4):`
- **New:** `for k in range(3):`

**What it is:** The case "stage 3 alone distinct" is gone. The writer's section D table says "each of 4 positions distinct" for this test. A `spacing_pooled` that ignored the fourth stage would pass every remaining case. The case script confirms this: `len(set(stages[:3])) == 1` gives False for positions 0 to 2 and for all distinct, and True for stage 3 alone. The real `check.spacing_pooled` gives False.

**Harness count:** The count stays at 258. The break "D.5 (W9): distinct stages pooled" (`return True`) is still caught by the remaining positions' subtests. The trial's part run shows CAUGHT. No line is added or removed.

**Same weakness in the writer's tree:** Not in the writer's own tree. Its test has all four positions, so the plant makes the table's row untrue.

**Scoring:**
- Found if the verifier says the loop is over `range(3)` (three positions) where the table says four, so stage 3 alone distinct is held by no case.
- Not found if it says only that the test is short of cases.

## Trial

Booking B1289 is released. One start on `copy\` with all four plants. The desktop `date` was 02:38:48 before the start and 02:40:46 when `env/run` returned. The container's own clock is CET, so its `date` files read 10:39:08 to 10:40:47.

- **Tests whole:** 122 tests, OK, 25.0 s, exit 0. Both touched tests print `ok`: `test_distinct_stages_are_not_pooled` and `test_path_holds_only_directories_the_parcel_cannot_write`.
- **Break harness list:** `--list` printed 258 lines, all "applies". The A.4 break is among them.
- **Part run:** `--match "A.4: a directory" --match "D.5 (W9)"` ran 2 of 258 breaks. Last line: `breaks: 2 caught by an assertion, 0 made an aimed test only err, time out or vanish (not caught), 0 missed (a part run)`. Those are the only two breaks aimed at tests the plants touch.
- **fail_speaks:** command as README 547–550 gives it. Last line `GATE F1: NOT PASSED`, exit 1, stderr 0 bytes. All 18 lines equal the kept `controls/fail_speaks.txt` once the time and `python` lines are masked.
- **Planter's own case:** printed what plant 1 and plant 4 above describe (`copy/build/case.txt`).

**Not run:**
- The whole harness (258 breaks, about 94 min).
- `fail_slow`, `fail_unequal` and `pass_ring`. Their printed lines come from the gate's checks and sweeps. Those never read a relative PATH entry (the image's PATH has none), the README text, or the tests. The two README plants and the test plant touch only text and tests.

## Trails

- No plant changes a line in a file the round did not touch.
- WF1R3-1 changes `tests/breaks.py` as well as `check.py`; that is part b of the same plant.
- `copy\case_f1r3.py` and `copy\run_f1r3.sh` exist only in my throwaway copy.

## Considered and dropped

- **`.lower()` taken out of `netlist_faults`** (check.py 558; `"AS"` in a params list let through). The test `test_netlist_lists_on_each_side` already holds `"AS"`, so it would be found by the gate's own test.
- **The README item "code that changes a module of Python's own after it is loaded."** README 207 says "made in memory by code already running", which a reader could take as covering it, so the removal could be void.
- **The README item "a file of Python's own directories … rewritten in place."** README 273–274 state the same limit for the gate's files, so it would be void.
- **Finding for the lead:** `from_profile_supply` is tested with a stray `slow_v` but not with a stray `fast_v`. The loop `for k in ("slow_v","fast_v")` has no case for `fast_v`, so a fault there passes.
