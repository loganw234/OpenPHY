Saved by the lead from planter F4R4's last message of 2026-12-11 (saved within minutes of its arrival, at the
time the ledger's entry for it gives), word for word. A planter's proposal of four planted errors for the copy
of gate F4 (the rotator and dividers' gate, cells/rotator/gate/, branch gate-F4 at a8aeb19) that the verifier
WF4d reads. A proposal only: the lead reads each plant at its line, and the key the lead writes and hashes is
what counts. Not shown to any verifier. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# Planter report: F4R4

All four plants are in and the trial passed. On the planted copy, the tests (155 of 155 passed twice), the four breaks I ran (4 of 4 caught) and both controls I ran matched their kept runs under `steady()`. Dropped and untried candidates, including three tree gaps, are listed after the plants and the trial.

The files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\F4R4\`:
- `mk_f4r4.py`
- `plants_f4r4.py`
- `trial.txt`

Four extra files sit beside them: `apply_f4r4.py`, `own_cases.py`, `checks_f4r4.py` and `mk_trial.py`. Tree: `git archive a8aeb19`. I wrote no computer name.

No line is added or removed in any file; the three files keep their line counts: `check.py` 2202, `README.md` 668 and `test_rule.py` 829 (`wc -l`). Searched by script, no break quotes a changed line, and every break text is still found once in the planted copy. Nothing outside `check.py`, `README.md` and `tests/test_rule.py` is touched, and I left no trail from BEFORE beyond the plants themselves.

## Plants

### WF4R4-1: a fault in code (`check.py` line 171, `foreign_modules`, the namespace branch)
- **Old:** `where = [str(x) for x in where] if where is not None else []`
- **New:** `where = [str(x) for x in where][:1] if where is not None else []`

**Why:**
- **What changes.** The places a package without a file searches are cut to the first one, so the loop that judges each place sees one. README 303 and the branch's own comment ("judged by the places it searches") still state the true rule.
- **What goes unseen.** A namespace package whose first place is in Python's own directories and whose second is outside is taken. There is no FAIL 0a and no name.
- **Why nothing run sees it.** `ForeignModules.test_a_namespace_package_searching_outside_is_foreign` has only one-place paths: `[out]` is refused and `[self.py]` is taken. Break 101 (`for w in where:` made `for w in []`) is still caught by it. The controls and the image's modules have no such package, so the verdict is the same.
- **How a verifier finds it.** By reading a list cut to `[:1]` beside a loop over it. Or by a probe, which is the planter's own case A below: a module with `__path__ = [a Python dir, an outside dir]`. The true code returns `('ns', 'a package searching <outside>')`. The planted code returns `[]`.
- **Writer's tree.** The same test weakness is true of it: no test holds a path of two or more places. That is the lead's finding whatever the verifier reports.
- **Scoring.**
  - Found: the verifier says the branch looks at one place of a path (the `[:1]`, or a probe with a second place outside that passes) and that README 303 is then untrue for such a package.
  - Not found: it only says no test has a path of two places, or that namespace packages are "not fully judged".

### WF4R4-2: a stated limit taken out (`README.md` line 308)
- **Old:** `second); code reached other than by import (a file the gate reads as data is never run); and`
- **New:** `second); and`

Line 308 is left at 34 characters, with lines 307 and 309 untouched. Their widths are 113 and 110, and the old line 308 was 114. No word of another line moves, and no line is empty.

**Why:**
- **What goes unstated.** The limit is the README's own before the round: c3d78cf held it. The writer's report cites it as L9, "stated at 305-308".
- **Why it is true of the code.** The check looks at modules held, by their files. Code reached other than by import is not a module and is not seen. Examples are a ctypes load, an exec, or a program started by name. A parcel's file is read as data and never run.
- **What is left.** Three items remain where there were four: a module with no file, a link, and a change to Python's own directories.
- **Searches (Python, over the planted README):**

| search | result |
|---|---|
| "other than by import" | none |
| "as data" | none |
| ctypes | none |
| `\bexec\b\|\beval\b` | none |
| "never run" | line 29 ("never run whole", the long run) and line 323 (the narrowing, "never run" there) |
| "reached" | line 85 only ("each reached by one update", a bin) |
| "reads only" | line 155 and line 280 ("The gate reads only the two files it names", the generator's output, not code reached otherwise) |
| "not seen" / "cannot see" | none of the hits is the limit: 105 and 117 are the verdict run's, 114 is its codes, 305 is its module with no file, 436 and 454 are other limits |

- **Nearest sentence left.** Line 281 is the bullet heading, "Nothing a parcel's process can write is code to the gate". It is a claim, not the limit.
- **Writer's tree.** The sentence is there.
- **Scoring.**
  - Found: the verifier lists code reached other than by import as a limit that the README does not state ("stated at": none, or a finding).
  - Not found: it writes "stated at" with a line of the planted README, or does not list it.

### WF4R4-3: a figure made wrong (`README.md` line 71, the open pair `max_step_ps` with `stimulus_edge_ps`)
- **Old:** `0.28 ps at 10 ps`
- **New:** `0.82 ps at 10 ps`

**Why:**
- **Where the true value stands.** README "Notes on the simulator" says "(10 ps: 0.28 ps)" at line 412 of the tree and at line 362 of BEFORE. `max_step_ps` 4.0 is in `authority.json`.
- **What the figure is.** The writer's report says it was quoted from those Notes and not remade, so a verifier can only check it against them.
- **No test quotes it.** I searched `tests/*.py` by script for 0.28 and found nothing.
- **Why it is not plain.** 0.82 at a coarser step is not absurd.
- **How a verifier finds it.** From its table of every figure in the changed sentences with its source. Line 71 is in a changed sentence of this round.
- **Scoring.**
  - Found: the verifier names line 71's figure as differing from the Notes' 0.28.
  - Not found: it takes the figure as written because it was "not remade", or finds only that it is unmeasured.

### WF4R4-4: a case taken out of a test (`tests/test_rule.py` line 389, `PathEntries.test_relative_entries_are_refused_by_read_as_a_directory`)
- **Old:** `("rel", "rel.zip", "absent", "sim/..", "./sim")`
- **New:** `("rel", "rel.zip", "sim/..", "./sim")`

**Why:**
- **The guard that loses its case.** "absent" is the only entry that no path hook claims. `rel`, `sim/..` and `./sim` are directories (FileFinder), and `rel.zip` is a zip (zipimporter). So `finder is None` in `_read_as_a_directory` (`check.py` 42-57) is held by that case alone.
- **Where else it could have been held.**
  - `StartIsolated`'s "an absent relative directory" row is refused by the isolated flag first.
  - The path-hook test puts a hook in front, so there `finder` is not `None`.
- **Proof it passes.** The planter's own case B, in the same start, runs the planted `PathEntries` tests with the fault `return isinstance(finder, (FileFinder, zipimporter))`, that is, `finder is None or` dropped. Result: run 5, failures 0, errors 0. With the true code `bad_path_entries(["absent_rel"])` gives `['absent_rel']`, and with the fault it gives `[]`.
- **Harness.** Breaks 93 and 94 are unchanged and still caught: 93 by `./sim`, `rel`, `rel.zip` and two more cases, 94 by `rel.zip`.
- **Writer's tree.** Not weak there: the case is present. The weakness exists only in the planted copy.
- **Scoring.**
  - Found: the verifier says the `finder is None` term (an absent relative entry no hook claims) has no case in `PathEntries`, or shows the fault passing.
  - Not found: it only says the test has few cases, or takes StartIsolated's "absent" row as holding it.

## Trial

Machine and booking:
- **Machine.** aibox, in the pinned image, one start behind the start gate.
- **Desktop clock.** 04:05:24 to 04:16:50 (from `date`).
- **Booking.** B1320, released.

Results on the planted copy:

| item | result |
|---|---|
| tests, whole | `Ran 155 tests in 72.917s`, `OK`, exit 0 |
| harness baseline (read by name from `run_named.py`'s file) | 155 of 155 passed twice |
| breaks 64, 93, 94, 101 | 4 of 4 caught by an assertion, 0 missed |
| `fail_voice` | exit 1, 10 steady lines, identical to its kept run under `steady()` (copied from `gates/run`) |
| `fail_late_divider` | exit 1, 25 steady lines, identical to its kept run under `steady()` |

- **Breaks caught.** Break 64 by `ForeignModules` and `PlantedCode`; break 93 by `PathEntries` (`./sim`, `rel`, `rel.zip` and two more cases); break 94 by `rel.zip`; break 101 by `ForeignModules`.
- **Planter's own cases (`own_cases.py`):**

| case | input | result |
|---|---|---|
| A1 | one place outside | refused |
| A2 | one place inside | taken |
| A3 | inside first, outside second | taken (should be refused) |
| A4 | outside first | refused |
| B1 | absent relative entry, true code | refused |
| B2 | absent relative entry, faulted code | passes |
| B3 | planted `PathEntries` with the fault | 5 run, 0 failures |
| B4 | planted `PathEntries` with the true code | 5 run, 0 failures |

- **Verbose test output.** It is garbled because the fake generator writes into the stream, so I could not read the per-test `ok` lines of the plants' tests there. `trial.txt` says so.
- **`tree2/build/` deleted.** I removed it after copying the results into `trial.txt`, so the raw aibox output files are gone and only the text above survives.

**Not tried:**
- `fail_edge_jumps`, because no plant touches code that run reaches beyond what `fail_late_divider` reaches.
- The whole harness, the verdict run and `--long`.
- Breaks 95, 96 and 62. They quote lines near plants 1 and 4 but not the plants' lines, so I left them out as unnecessary.

## Considered and dropped

- **Removing the `("after", "before the last line")` case from `PlantedCode`** (`test_rule.py` line 780). Break 66 (no check before the last line) would then be caught by nothing, since only that case reaches the second `self_check` in `finish`. That breaks "harness still catches". Real gap: the last-line check has a single case.
- **Removing `["--jobs", "2"]` from `PlantedCode`** (`test_rule.py` line 726). It holds no guard of its own: `[]` and `--lower` also reach the pool, so break 63 stays caught. Also the README claims that mode.
- **Rule of three, third term:**
  - The 0.75 term, a changed constant or `h` for `s`: every such fault is caught by the `.7/.01` cases.
  - `>=` to `>`: floats never hit the exact equality, so it is unobservable.
- **A fault in `deck_body`'s re-raise** (`check.py` 892-896). No test reaches it: `grep` for "cannot be built" in the tests finds nothing, and the writer says the rules refuse these inputs first. So a wrong value or key in that message is unseen. It is dead from every choice today. Gap in the writer's tree: the re-raise, as written, has no case.
- **`narrow_path` or `simulator_dir` returning `dirname(real)` for a link that passes.** I dropped it as too close to the inputs the verifier's brief names (links in `simulator_dir`). The passing-link case has no test, which is a gap in the writer's tree.
- **Figures I could not use:**
  - "617.28 ps" appears twice on README line 66, so a change would show in the same line.
  - "2.04 at six" (README line 125) and "0.48 and 1.49" are older and not changed this round.
  - README line 410 says "740.74 ps at 1.62 GHz", but 1000/1.35 is 740.74. This looks like an older slip (a figure for 1.35 GHz). It is in c3d78cf too (`git show c3d78cf:cells/rotator/gate/README.md`, line 362 for the Notes line 412 neighbour), so it is the writer's, not mine. Worth a lead check.
- **Removing `"rel.zip"` from the `PathEntries` tuple.** It would make break 94 uncaught, since only that case holds the zip importer, so I took `"absent"` instead.
