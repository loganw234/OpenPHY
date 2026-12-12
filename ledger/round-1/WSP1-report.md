Saved by the lead from WSP1's last message of 2026-12-11 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WSP1 is the verifier of the simulator's path and the kit's
files (SP1 and SP1b, the branch seam-path at 3c8253b), on a copy the lead had planted errors in. The key to
the plants is key-WSP1.md (its hash stood in lead.md before the planting); the score is in lead.md. The
report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WSP1 report: the simulator's path and the kit's files

I worked on the copy `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WSP1\`; `tree\` is left as I received it. There were three runs on aibox, all through the start gate and env/run.
- **Run 0** (`work\a\build\wsp1\r0.txt`): load 9.69.
- **Run 1** (`work\b\build\wsp1\r1.txt` and the files beside it): container time 10:26:25 → 10:44:37, desktop 02:26 → 02:44. The 1-minute load was 9.99–11.51. It was booked as B1284 and released at 02:44:43.
- **Run 2** (`work\a\build\wsp1\r2.txt`): 10:48:05 → 10:48:06, load 11.21.

## Findings, most serious first

1. **The README miscounts the pinned PATH.** README line 197 says "(`image.path`: the image's own `PATH` less `/headless/.local/bin`; 12 entries, …)".
   - `env/kits.json` `image.path` has 11 entries (run 2: `11 [...]`), and run 0 lists 11.
   - 12 is the image's own login PATH, the one that still includes `/headless/.local/bin` (run 2: two ways, `12` both times).
   - SP1's report row "11 pinned entries | README 197 | … | 11" no longer matches the tree's text.
2. **A start-up file or deck removed during a run is never refused.** `sim/spice.py` line 254 is `for rel in sorted(set(dirs) & set(need)):`.
   - `dirs` holds directories and `need` holds the two files, so the intersection is always empty and "missing" is never reported.
   - The content check at lines 327–331 skips a file that is no longer there.
   - Probe (r1 lines 229, 232, 233): `strays` with `1/b` absent returns `[]`. A stand-in simulator that removes `.spiceinit` or `deck.spice` while it runs gives `{'t1': 1e-12}` with no refusal.
   - The README says nothing about a removed file: line 224 only names "a change to the deck or the start-up file". This is reachable only by a process left alive, which is a stated limit (219–225), but the code does not do what lines 222–225 describe for removal.
3. **The start-up file is not always the copy taken at load.** Lines 296–300 read `INITS` when it has the kit's file; otherwise they open the file at run time.
   - This contradicts docstring line 31, "The copy taken at load is the one each run writes", and README line 210, "It reads the kits' start-up files (`.spiceinit`) when loaded".
   - Run 1 C6: `/headless/.spiceinit` was removed before the load and written after it. `INITS` then lacked it, and the after-load file's mark reached the log (`init-mark-in-log=True`). The probe at r1 line 234 agrees.
   - Only a process that ran before the load can remove the file, so this widens the stated limit at 227–229 rather than opening a new way. The text is still false.
4. **Docstring line 49 is false for two callers.** It says "Nothing under the tree is read by the simulator while it runs." Two of the tree's own callers' decks `.include` tree files:
   - `calib/gate/tie.py` 226/255: `build/gateX/tie/ring_cone.spice`.
   - `tools/profile/gate/pex.py` 62/69: `build/pex/<kit>`.
   - Both are written by the gate itself just before, so only a live process could change them (README 219–221 and 240–242). README 265's "none was under the tree" holds only for the traced decks.
5. **Tests that do not hold their code.** Each of these breaks left every named test passing (r1 lines 355–364):
   - **G2:** a `.spiceinit` changed during the run is no longer refused. The code does refuse it: the watcher's `init` mode gave "1/2/3/4/5/6/7/8/.spiceinit (changed since this call wrote it)", r1 line 154.
   - **G4:** the directory-owner branch (lines 237–238) removed. This contradicts SP1b's table row at line 138, which claims "directory owner … another uid" at test 377.
   - **G5:** an empty `LD_LIBRARY_PATH` entry passed over. The code refuses it (probe at r1 line 194).
   - **G1:** a directory named `ngspice` taken as the simulator. The code passes it over (probe at r1 line 186).
   - **G3:** the case of a link at `build/` has no test. My break made 5 tests fail, but only by `FileNotFoundError` in setup, not by an assertion.
6. **`simulator()` lets through loader and ngspice variables, and README 208 is silent on them.** `LD_AUDIT`, `GCONV_PATH`, `NGSPICE_INPUT_DIR` and `SPICE_LIB_DIR` pass unrefused, and `HOME` passes through (probe, r1 lines 196–200). They come only from the gate's own environment, which env/run's login shell sets, so I found no way for a parcel to set them.
7. **`written_by` has no word boundary** (line 206). `'writer x'` is taken as `write` and names `rawspice.raw` (r1 line 218). `wrdata .spiceinit` would mark `.spiceinit` as written. The deck is the gate's, so this is minor.
8. **After `kept_in`, the copies follow a link.** If a live process swaps `keep` for a link between `kept_in` and `copy_new`, the copies land where the link points; `O_NOFOLLOW` guards only the last part of the path. This gives the same uid nothing new, and it falls under the live-process limit.
9. **`test_refusals_spice` now needs ngspice on PATH when it loads.** On the tree with no ngspice on PATH it gives 8 failures and 2 errors ("no simulator: ngspice was not on the PATH when sim/spice.py was loaded"). The before/ copy gives 11 OK. With the pinned PATH, both give 11 OK.
10. **Smaller points:**
    - SP1's cited `test_sim` lines sit one line before the current definitions; SP1b's edit shifted them.
    - Table D misses several by-name starts (see the program table below).
    - The parcels' "nothing printed changed" evidence used `fail_clamp`, which never simulates. I redid it on a control that does (below): it holds.

## My list of limits (written from the code first)

| # | limit | outcome |
|---|---|---|
| L1–L4 | a live process plants a file, changes the deck or init, or plants a directory between the listings or before the start | stated at README 219–225: "neither sees a file it put there and took away again between the two listings, which the simulator may have read" |
| L5 | relative names more than 8 levels up | stated at 268–269: "a kit whose relative names go up more than 8 levels" |
| L6 | an absolute name in a writable place | stated at 269–270: "a kit that names a file by an absolute path a parcel's process can write"; also 227–229 |
| L7 | `/headless/.spiceinit` changed before the load | stated at 227–229: "a start-up file the parcel changed in the home before the load … would be the one taken" |
| L8 | `INITS` fallback read at run time | **a finding** (finding 3) |
| L9–L11 | what the init, spinit, code models, OSDI and loader name | stated at 271–272: "The kits' own files (found under `PDK_ROOT`, which root owns…) and the simulator's own libraries and code models (under `/foss/tools`, root's)". Run 0: all root's; no RPATH or RUNPATH; the ld.so.conf directories are absent and cannot be made |
| L12, L13 | `LD_AUDIT`, `GCONV_PATH`, ngspice's own variables, `HOME` | **a finding** (finding 6, minor) |
| L14 | a gate that loads `sim.spice` after a parcel's process | stated at 227–229: "the checks above still refuse a simulator or a `PATH` the parcel could have made" |
| L15 | the tree's own files | stated at 240–242: "The tree itself, under `/foss/designs`, which a parcel's process can write" |
| L16 | decks that include tree files (tie, pex) | **a finding** (finding 4) |
| L17 | writable places under `PDK_ROOT` | **partly a finding**: `gf180mcuD/libs.tech/klayout/tech/macros` can be written (run 0). Only `klayout -v` runs, and ngspice never looks there (traces) |
| L18 | programs ngspice starts by name | the mend is at 209–210: "with a `PATH` of the entries that exist and cannot be written or made". Traces: one execve only, ngspice itself |
| L19 | the login shell's profile files | stated at 237–239 ("A login or interactive shell started after a parcel's process would read the home's `.bashrc`…") and in the old README 164–166 |
| L20 | entry kinds and links in env/run | stated at 197–198: "each a directory root owns, mode 755, or a link root owns in `/` to one" |
| L21 | other by-name programs | stated at 231–233: "Programs that gates start themselves by name …" |
| L22 | `/tmp` name squatting | stated in the docstring at 36: "a name nobody can work out beforehand" |
| L23 | copies under `build/sim` rewritten later | stated at 225–226: "It can also rewrite the copy under `build/sim/` after `run()` returns" |
| L24 | writes through a link after `kept_in` | **a finding** (finding 8, minor) |
| L25 | "missing" never reported | **a finding** (finding 2) |
| L26 | a deck naming a kit file in `wrdata` | minor; the deck is the gate's |
| L27 | another machine | stated at 275: "Any machine but the pinned image, and a user who is root." |

## The reports' lists of limits

**SP1's L1–L15, against the tree:**
- **L1 (mended):** holds.
  - Run 1 C1, with a wrapper in `/headless/.local/bin`, at the tree's top, in `build/` and in the cwd after the load, used the real ngspice (`SIMULATOR ('/foss/tools/ngspice/bin/ngspice', 0)`, no marks).
  - C2, C3 and C4, under the image's own PATH, were refused by name.
- **L2 (mended):** `inside.find_tool` with `.` first found `/foss/tools/bin/ngspice` (r1 line 247). Breaks R-I13 and R-I10 were caught.
- **L3 (stated):** the words are at README 231–233.
- **L4a (mended):** C9 shows a file appended after the load is not used (mark False). Finding 3 is the exception.
- **L4b (stated):** quoted at 227–229.
- **L4c (stated):** 234–236 ("the home's other files (`.magicrc`, `.klayout/`, `.xschem/` and the like…") and 272–273 ("The simulator also looks in the home for `.ngspice_history` and `.terminfo`"). My traces show exactly these two home names, both absent.
- **L5:** holds. Breaks R-S8 and the probes refuse `LD_PRELOAD=' '` and a writable or empty `LD_LIBRARY_PATH` entry.
- **L6:** superseded by SP1b. README 243 now reads "mended in `sim/spice.py`, within these limits".
- **L7:** break R-K19 is caught.
- **L8:** stated at 219–221.
- **L9:** stated at 236.
- **L10:** stated at 240–242.
- **L11:** stated at 271–272.
- **L12 (not open):** confirmed. One execve per trace.
- **L13:** confirmed by C2, C3 and C4.
- **L14:** break R-E1 is caught.
- **L15:** stated at 275.

**SP1b's limits (D, lines 168–173):**
- The live process: README 219–225, quoted above.
- More than 8 levels up: 268–269.
- An absolute path: 269–270.
- Any machine but the pinned image: 270.

All four are found at those lines. B.3 (lines 121–126) matches 222–225.

## The old README's limits, found again in tree\README.md

| old README line(s) | old limit | found again in the tree |
|---|---|---|
| 164–166 | login shell | unchanged at its own grain (the summary's diff showed no change outside 188–275) |
| 175 | environment checked once a run | unchanged |
| 163 | `OPENPHY_IN_IMAGE` | unchanged |
| 185–186 | (from the old README) | unchanged |
| 16 | (from the old README) | unchanged |

The new section (188–275) adds to these and drops none of them.

## The nine points

1. **The first hole and its variations.** I ran 9 cases (C1–C9) under the new code and 2 (C7, C8) under before/'s code.
   - C7 is the hole remade: the old code with the image's own PATH ran the wrapper (`"ran": "82 /headless/.local/bin/ngspice -b deck.spice"`).
   - C8, the old code under env/run alone, did not run it.
   - The PATH entries and the ngspice chain are in the tables below.
   - In the traces, ngspice looked in exactly two writable places outside the new directory: `/headless/.ngspice_history` and `/headless/.terminfo`. It also used `/tmp` and its own `/tmp/tmpf*` scratch file, opened for writing and then unlinked. It touched nothing under `/foss/designs` and nothing in the KLayout macros or pyopus.
2. **env/run and kits.json against before/.** Read line by line. The probes of `in_image_script` (r1 lines 236–244) allow `//usr//bin`, `/usr/bin/.`, `/-x`, `/a+b` and duplicates. All of these are inside the stated character set and none is a hole, since the list is the lead's. Newline, non-ASCII and bytes are refused.
3. **find, SIMULATOR and simulator() at unusual inputs.** Ten inputs (the table below).
   - Each gate that simulates loads the module after its own by-name tool probes. Gate X never imports it. Gate A's check imports it at 1298, before its tool at 1315. tie imports it at 262.
   - The file is not looked at again at run time except through `writer_of` at each `simulator()` call.
4. **run().** Read line by line, plus the live watcher (6 modes; r1 lines 117–183).
   - `pre`: refused before the start.
   - `remove` and `leave` on ihp: refused after the end.
   - `init` (a rewrite between the first listing and the start): refused only after the end, so the simulator had already run with the rewritten file. That is inside stated 219–220.
   - The sky130A and gf180 `remove` modes planted 0 files (my name list was ihp's), so they show nothing.
   - My live decks failed on their own (a `.dc` line with nothing saved), so the "clean" lines say "simulator failed". The refusals came from the listings, which are checked first.
   - Lookup traces: I parsed all four kits' traces myself (the in-container parse had failed).
   - `Result.workdir`: no caller reads files there (stated 226).
5. **Comparing a control and running the tests.**
   - **Control:** gate A `fail_chain_at_typical` (`--only env,4a,4b,4c,6`, which simulates in check 6) gave exit 1 in 709 s at load ≈10.7. 86 lines, 86 kept, 0 lines differ under `steady()`, and 78 of them are check 6's.
   - **test_env:** 32 tests, OK, 1 skipped, twice.
   - **test_sim:** 35 tests, OK, twice.
   - **test_run under `-X pycache_prefix`:** the two tests fail on the tree and identically on before/'s files, so they fail without the parcels.
   - **test_run plain:** the tree's one failure is void. It is the registry check refusing my own `wsp1/` files by name ("20 FAILED").
6. **Every program start, against SP1's table D.** I listed 153 lines of starts (`work\starts.txt`). By-name starts missing from table D:
   - env/run 144: `docker`, on the host.
   - env/run 265: `ssh`, and the remote `python`, by name on the other machine.
   - `calib/gate/stubs/pass_flow.py` 48 and 84: `magic` (a stub).
   - rtl/gate check.py 257/315/551/710/731/1081 and gatelib 276: run by absolute paths from `shutil.which`, so the PATH still decides. This is stated at 232.
   - Test files: test_env 267 `docker`; the rtl tests' `iverilog`.
   - All of these are on the host, are stubs, or come under 231–233.
7. **Tests and breaks.** I read the tests assertion by assertion; the cases are set beside each condition in the table below.
   - Breaks remade from the reports: 16. All were caught by an assertion: R-E4, E3, E7, E1, I13, I10, S6, S8, S12, K2, K13, K16, K19, K22, K1, K15.
   - Breaks of my own: 10, all caught. W1–W3 in env/run; W4–W6 in find and simulator; W7–W10 in run().
   - Gap probes: 5. Four passed every test (finding 5); G3 failed only by error.
8. **Figures.** In the table below.
9. **Anything else.**
   - At the end of run 1, one `openphy-sim-*` directory was left in the container's `/tmp`. The likely source is break R-K22, which skips the removal by design; I did not establish it. The container is gone.
   - In `gates/run` IN_IMAGE mode, one container runs every gate, so README 205–206 ("before its first process of a parcel's") holds per process only. Covered generically at 227–229.

## Tables

**The PATH's entries** (runs 0 and 2)

| entry | owner / mode | writer_of |
|---|---|---|
| /foss/tools/bin, /foss/tools/sak, /usr/local/sbin, /usr/local/bin, /usr/sbin, /usr/bin, /foss/tools/kactus2, /foss/tools/klayout, /foss/tools/osic-multitool | uid 0, 755 | None |
| /sbin, /bin | links root owns, to root's 755 directories | None |
| /headless/.local/bin (the image's own first entry; not pinned) | absent; can be made (/headless and .local are 777) | itself |

**ngspice and what it loads**

- `/foss/tools/bin/ngspice` → `/foss/tools/ngspice/bin/ngspice`, an ELF root owns, ngspice-47. No RPATH or RUNPATH; libraries from `/usr/lib/x86_64-linux-gnu`.
- `LD_LIBRARY_PATH`: 8 entries, each with `writer_of` None (r1 lines 209–216).
- spinit, the code models and OSDI: under `/foss/tools/ngspice`, root's.

**Functions probed** (r1 lines 185–247)

| function | inputs tried |
|---|---|
| `find` | trailing slash; a directory named ngspice ahead; two candidates; not executable; none; an empty first entry |
| `simulator` | a directory ahead; an empty entry ahead; a writable middle link (accepted; the realpath it starts is root's, so harmless); `LD_LIBRARY_PATH=':'`; a writable entry; `LD_AUDIT`, `GCONV_PATH`, `NGSPICE_INPUT_DIR`, `SPICE_LIB_DIR`, `HOME`; `LD_PRELOAD=' '` |
| `writer_of` | `''` (gives the cwd); `/tmp/../usr/bin`; `/headless/.spiceinit` |
| `can_write` | the mount |
| `entry_fault` | `/tmp/..`; `/usr/bin/` |
| `written_by` | 12 lines |
| `strays` | `need` absent; a socket |
| `kept_in` | a link at `build` |
| `run` | the stand-in removes `.spiceinit`; removes the deck; `INITS` lacks the kit |
| `in_image_script` | 9 inputs |
| `inside.path_faults`, `inside.find_tool` | 3 inputs |

**Cases set beside each code condition, member by member**

`find`:

| member | case |
|---|---|
| `isfile` | none in the tests (G1) |
| `X_OK` | a case |
| not absolute | a case |

`entry_fault`:

| member | case |
|---|---|
| not absolute | a case |
| not a directory | a case (W6 caught) |
| absent | a case (R-S6) |
| writable | a case |

`simulator`:

| member | case |
|---|---|
| none found | a case |
| `writer_of(real)` | a case |
| `writer_of` of the entry's own path | a case (W5) |
| `LD_PRELOAD` | a case (R-S8) |
| `LD_LIBRARY_PATH` relative | a case |
| `LD_LIBRARY_PATH` empty | none (G5) |
| `LD_LIBRARY_PATH` writable | a case |

`strays`:

| member | case |
|---|---|
| directory not made | a case |
| directory mode | a case |
| directory owner | none (G4) |
| file not written | a case |
| file nlink | a case |
| file owner | a case |
| link | a case |
| FIFO | a case |
| socket | none |
| device | none |
| missing | none, and the code is dead (finding 2) |

After-run content check:

| member | case |
|---|---|
| deck | a case (R-K15) |
| `.spiceinit` | none (G2) |

`written_by`:

| member | case |
|---|---|
| `wrdata` | a case |
| `write` | none |
| `wrs2p` | none |
| comment line | a case |

`kept_in`:

| member | case |
|---|---|
| link at keep | a case |
| file at keep | a case |
| link at `build/sim` | a case |
| link at `build` | none |

**Programs started by name:** see point 6. In the traced runs the only program started was ngspice, by its absolute path.

**Figures**

| figure | where | source | value redone |
|---|---|---|---|
| 12 entries | README 197 | kits.json and run 2 | **11** pinned; 12 is the image's own ✗ |
| uid 1000 | README 191 | r1 line 3 | 1000 ✓ |
| mode 777 | README 191 | run 0 | ✓ |
| mode 755 | README 198 | run 0 | ✓ |
| exit code 3 | README 198 | env/run code; break R-E7 | ✓ |
| `.spiceinit` 666, `.bashrc` 666 | README 229, 237 | run 0 | ✓ |
| ngspice-47 | README 245 | run 0 | ✓ |
| up to four levels | README 246–247, 251 | my trace: sky130A `..` counts {0: 196, 1: 34, 2: 88, 3: 356, 4: 74}, none 5 | 4 ✓ |
| 8 levels, margin 4 | 251; code 205 | `DEPTH = 8` | 8 − 4 = 4 ✓ |
| mode 700 | 250 | code 310 | ✓ |
| two files, one link | 254 | `ours`; nlink check | ✓ |
| six names, up to 8 | 261 | `RELATIVE` | ✓ |
| 3 kits + a cell deck each | 262–263 | SP1b B.1; I traced 3 RC decks + sky130A cells | 3 + 1 seen by me |
| 21 / 375 / 3 lookups in the new directory | SP1b B.1 | my traces | 21 (19 + 2), 375, 3 (1 + 2) ✓; 0 outside `W/1` |
| 97 / 61 / 178 | SP1b 115 | my sky130A trace placed on the old layout | 97 + 61 + 178 (176 + 2) ✓; 37 more at `/foss`. SP1's own row 202 had "176 + 2" |
| 336 | SP1b | arithmetic | ✓ |
| test_sim 35 (from 28) | SP1b 150 | run 1 | 35 ✓; 28 not redone (before/ has 4, before SP1) |
| test_env 32, 1 skipped | SP1b 157 | run 1 | ✓ |
| `[:10]` | docstring 46 | code 293 | ✓ |
| t1 = 7.43572e-11 | SP1b 110 | r1, all kits | ✓ |

## What I did not check, and ran versus read

- **Not done:**
  - A live plant that is read and then removed before the end. My sky130A and gf180 plants missed.
  - Whether a planted `.ngspice_history` or `.terminfo` is read in batch mode.
  - test_run whole, and `test_refusals_run`.
  - SP1b's 24 breaks beyond my 16 remade.
  - SP1's 28-test count.
  - The KLayout macros' use by any tool.
- **Read only:**
  - The gates' call order.
  - tie.py and pex.py.
  - The README against the old README.
  - Table D.
  - The test texts.
- **Ran:** everything in the tables above that names r0, r1 or r2.
- Nothing ran past an hour; I had no long run to hand back.

**Answer:** After SP1 and SP1b, under env/run's pinned PATH, a parcel's process can no longer decide which program a gate runs as its simulator (C1, plus C2–C4 refused by name), nor put a file in front of a kit's file by relative name (every relative lookup stayed inside the new mode-700 directory). It can still change what the simulator reads in two ways:
- **A process of its own still alive during the run** can rewrite the deck or start-up file before the start (refused only after the simulator has run), or remove one of them without any refusal (finding 2). It can also put a file in the new directory and take it away between the two listings. The README states this at 219–225, except for removal.
- **A process that ran before the gate loaded `sim/spice.py`** can set sky130A's `/headless/.spiceinit` (stated at 227–229). By removing that file before the load and writing it after, it can also decide the text used at every later run (finding 3, not stated).
