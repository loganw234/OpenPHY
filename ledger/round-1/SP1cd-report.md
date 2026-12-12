Saved by the lead from the simulator path writer's last message of 2026-12-11 (saved within minutes of its
arrival, at the time the ledger's entry for it gives), word for word. One message holds two reports: SP1c (the
branch seam-path merged with the seam's tip 97a6c3e: merge commit 6e1009b) and SP1d (the home's Python
directories and what the verifier WSP1 found: commits 6884b6b, 88b6a88, 37fe692 on top). Read by no verifier
when saved. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# SP1c report: the simulator path on the seam's tip

**Merge commit: 6e1009b** on `seam-path`. It is a merge, not a rebase: parents 3c8253b and 97a6c3e. Every check passed in run B: the four test files, 37 breaks out of 37 caught by an assertion, and `test_run` 172 OK.

## How each conflict region was resolved, and why
1. **`env/run`, the entry region.** The seam had `ENTRY` and the Python `TIED`; my side had `PATH_SAFE` and `in_image_script`. I kept both whole.
   - `in_image_script(path)` now returns `"PATH=<pinned>; export PATH; " + ENTRY` (line 135 at 6e1009b).
   - Why: the pin has to be in the same shell, ahead of the `exec`. Then the `python3` that `ENTRY` execs is found on the pinned list, and so is everything below it.
   - The comment above `ENTRY` and the module docstring's paragraph on `PATH` were rewritten to say this.
2. **`env/run`, the `docker()` arguments.** The line is now `"--entrypoint", "/bin/bash", ref, "-lc", script, "env-run", TIED] + inner` (line 216).
   - Why: `script` carries the pin, and `TIED` stays `$1` for the seam's `ENTRY`.
   - The bad-list refusal (`if script is None`, line 205, exit 3) was kept unchanged.
3. **`tests/test_env.py`, the stand-in test in `OneCall` (line 447).** The assertion at line 467 now checks the whole list after `-lc` in one assertion: `["-lc", "PATH=…; export PATH; " + ENTRY, "env-run", TIED, <command>]`.
   - `the_entry` (line 251) now runs `["/bin/bash", "-c", in_image_script(entry_path()), "env-run", TIED] + command`. It has no `-l`.
   - `entry_path` (line 240) gives the pinned list where `python3` is on it (in the image), and otherwise a fallback.

## Points 1 to 7 (lines are at 6e1009b)
1. **Both properties hold at once.**
   - Process 1 is the seam's Python `TIED`: it calls `prctl` before it starts the command (exit 125 if that fails) and gives exit codes 127 and 126.
   - Every program found by name is found on the pinned list.
   - Tests and breaks:
     - Tied `test_the_entrys_python3_the_command_and_what_it_starts_are_found_on_the_pinned_list_only` (652): a directory first on `PATH` holds a fake `python3` and a fake command; neither runs.
     - Break P1 (pin taken out) and P2 (pin after the `exec`) are caught by 447, 790 and 652.
     - P4 (the old shell `TIED` put back) fails 9 tests, among them 670 and 690.
   - Real run: point 7.
2. **Programs found by name from docker's start until the command runs** (from the strace in run B, with the image's `PATH`, `/headless/.local/bin` first):

   | # | program | started by | found how | `PATH` at that moment |
   |---|---|---|---|---|
   | 1 | `/bin/bash` | docker, `--entrypoint` | absolute | (not searched) |
   | 2 | `/usr/bin/locale-check` | `/etc/profile.d/01-locale-fix.sh` (login file) | absolute in the trace; a `locale-check` planted in `/headless/.local/bin` did not run | the login shell's own: `/headless/.local/bin` + the 11 pinned entries |
   | 3 | `python3` (the `exec` in `ENTRY`) | process 1 | by name → `/usr/bin/python3` | the pinned list (11 entries) |
   | 4 | the command's first word | `TIED`'s `Popen` | by name: 5 ENOENT, then the 6th entry `/usr/bin` | the pinned list |

   - No other `execve` happened in either case (absent, or planted with `locale-check`, `id`, `python3`, `groups`, `cat`, `dircolors`, `lesspipe`). Planted ran: none.
   - Login files opened: `/etc/profile` and `/etc/profile.d/*` (root's, 644). There is no `.bash_profile`, `.bash_login` or `.profile`. `/headless/.bashrc` (666) is not opened.
3. **A bad pinned list is refused.** Exit 3, nothing run, the text unchanged.
   - Tests: PinnedPath 794 and 801. The 801 assertion holds the exact text "pins no PATH … nothing was run".
   - Break P5 (refusal taken out) is caught by 794 and 801; E2–E8 are caught too.
4. **The text is true of the merged code.** Changed sentences: README 232–234, 285, the `.bashrc` bullet (328–330) and the new login-files bullet (331); the `env/run` docstring and comments.

   | figure | where | source | redone |
   |---|---|---|---|
   | 11 entries | README 287 | `kits.json image.path` | 11 (run A: 11 of 11 equal) |
   | exit code 3 | README 288 | `env/run` 205–207 | 3 (P5, E7) |
   | 137 for SIGKILL | README 252 (the seam's) | 128+9 | held by no test at 6e1009b (see SP1d B.8) |
   | mode 777 `/headless` | README 280 | facts run | 777 |

5. **The whole list after `-lc` is held in one assertion** (467). The stand-in carries the pin.
   - What of the real entry no test runs: `-l`, so the image's login files; and docker's `--entrypoint`. Only the strace runs (A, B) cover those.
   - Tests that use `ENTRY`, `TIED` or `in_image_script`: OneCall 447; PinnedPath 790, 794, 801, 835; Tied 584, 608, 646, 652, 670, 690, 725, 744 (all through `the_entry`). The `FAKE_DOCKER` stand-in runs `args[index("env-run")+2:]`.
6. **Breaks, run B: 37 of 37 caught by an assertion, none by an error only.**
   - P1 pin out (3 tests); P2 pin after the `exec` (3); P3 `ENTRY` without the pin in the docker arguments (447); P4 shell `TIED` back (9); P5 bad-list refusal out (2).
   - E1–E8.
   - SP1b's K1–K24, all caught.
7. **Real run (run A).**
   - `/proc/1/cmdline` is `python3 -I -B -X pycache_prefix=/tmp/openphy-pycache-entry-1 -c …`; Name python3, uid 1000.
   - Another process of the same user gets Permission denied on `/proc/1/environ`, `fd/0`, `fd/1` and `mem`.
   - The command's `PATH` equals the pinned list, 11 of 11 entries.
   - A `/headless/.local/bin/ngspice` planted there:
     - `spice.SIMULATOR` is `/foss/tools/ngspice/bin/ngspice`.
     - A shell, `subprocess` and `which` all find `/foss/tools/bin/ngspice`.
     - No mark was left.

## Runs (desktop times from `date`)

| run | start-call | slot | end | load (start / end) | result |
|---|---|---|---|---|---|
| A | 02:41:02 | 02:41:21 | 02:42:20 | 11.07 / 10.41 | point 7 above; `test_env` "Ran 39 tests … OK (skipped=1)"; `test_sim` "Ran 35 tests … OK" |
| B (booking B1291, released 03:08:53) | 02:43:10 | 02:43:21 | 03:08:48 | 10.70 / 10.08 | see below |

Run B's last lines:
- trace exit 0
- `test_env` "Ran 39 tests in 47.995s OK (skipped=1)"
- `test_sim` "Ran 35 tests OK"
- `test_refusals_spice` "Ran 11 tests OK"
- `test_chain` "Ran 4 tests OK"
- "BREAKS 37: caught by a test's own assertion 37, by an error only 0, missed 0; 656 s"
- `test_run` "Ran 172 tests in 812.230s OK"

The skipped test is `OneCall.test_output_exit_code_and_written_files_come_back_and_nothing_is_left_there`, which needs a real container.

## Limits (6e1009b README, quoted)
- What the login files start by name before the pin: stated, README 331: "What the image's login files start by name, before the pinned `PATH` is set: they run with the login shell's own `PATH`, whose first entry `/headless/.local/bin` can be made."
- Login files run in process 1 before it closes itself: stated, README 232: "they are the pinned image's."
- A process of a parcel's still alive: stated, README 309: "A process of a parcel's that is still alive while the gate goes on."
- Programs gates start by name: stated, README 321–323: "Programs that gates start themselves by name … run any other way, they are not covered."
- A login shell started later: stated, README 328: "no command of `env/run`, `env/inside.py` or `sim/spice.py` starts one then."
- Any machine but the pinned image: stated, README 370: "Any machine but the pinned image, and a user who is root."

## Where the brief did not fit, and what is unverified
- **First trace in the wrong `PATH`.** Run A's trace used the Debian default `PATH`, not the image's; run B redid it with `/headless/.local/bin` first.
- **Process 1 is bash first.** It runs the login files before it becomes `TIED` (stated at 232).
- **Unverified:**
  - whether the login files start anything else under conditions other than the two traced;
  - that `/proc/1` is closed to root (not tried).
- **Rule broken:** an empty here-document (`python - <<'X'`) was run once by mistake. It ran nothing.

# SP1d report: the home's Python directories and what WSP1 found

**Commits on top of 6e1009b:**
- **6884b6b** (A, B.8, B.9)
- **88b6a88** (B)
- **37fe692** (a test for `write_new` and `copy_new`)

A, every item of B and B.9 are done. Every break of this round was caught by an assertion. The one SP1 break that no test caught (S15) now has a test.

## A. The home's Python directories

**A.1, the facts.** Facts run on 6e1009b (start-call 03:11:33, slot 03:12:00, end 03:12:08; load 7.99). Every variable of the command's environment that names a place:

| variable | entries (owner, mode) | writable or makeable | outcome |
|---|---|---|---|
| `PATH` | 11 pinned, root 755 (`/sbin`, `/bin` links root owns) | none | pinned (SP1) |
| `PYTHONPATH` (image's) | `/headless/.local/lib/python3.12/site-packages` (absent); `/usr/lib/python312.zip` (absent); stdlib, lib-dynload, `/usr/local/…/dist-packages`; the relative `__editable__.kqcircuits-4.9.14.finder.__path_hook__`; `/usr/lib/python3/dist-packages`; 6 under `/foss/tools` (all root 755) | the home's entry can be made (writer `/headless/.local`); the relative entry resolves to `/foss/designs/__editable__…` (writer `/foss/designs`) | **pinned**: `kits.json image.pythonpath`, 10 entries |
| user site (`python3` without `-I`: `ENABLE_USER_SITE` True, `/headless/.local/lib/python3.12/site-packages`) | absent | makeable | **pinned**: `PYTHONNOUSERSITE=1`; checked |
| `PYTHONPYCACHEPREFIX` | `/tmp/pycache`, absent | writer `/tmp` | **pinned**: taken away, with `PYTHONDONTWRITEBYTECODE=1`; checked |
| `LD_LIBRARY_PATH` | 8 entries, all root 755 | none | **checked** (`FAIL   loader`) |
| `LD_PRELOAD`, `LD_AUDIT` | not set | — | **checked** |
| `KLAYOUT_HOME`; `KLAYOUT_PATH`'s first entry | `/headless/.klayout`, mode 777 | yes | **stated**, README 364–366. Not used: the only KLayout the tree starts is `klayout -v` (`inside.py`), which ran no planted autorun macro (run 2, 4c) |
| `CPATH`, `LIBRARY_PATH` | root's, plus a trailing empty entry | the working directory | **stated**, README 367. No C compiler is started (search of the tree) |
| `XDG_RUNTIME_DIR` | `/tmp/runtime-1000`, the user's own, 700 | yes | **stated**, README 367; not used by any tool the tree starts |
| `HOME` | `/headless`, 777 | yes | **stated**, README 344, 405 |
| `XDG_DATA_DIRS`, `PDK*`, `SPICE_USERINIT_DIR`, `TOOLS`, `SAK`, `UVM_HOME`, `EXAMPLES`, `NO_VNC_HOME`, `STARTUPDIR`, `_LLN_OVERRIDE_OPENROAD`, `SHELL` | root's | no | nothing to do |
| `DESIGNS`, `PWD` | `/foss/designs`, the tree, 777 | yes | the tree: stated, README "The tree itself" item |
| `PYTHONHOME`, `PYTHONSTARTUP`, `PYTHONUSERBASE`, `TCLLIBPATH`, `PERL5LIB`, `GEM_*`, `NODE_PATH`, `XDG_CONFIG_HOME` | not set | — | a `PYTHONHOME` would show in the sys.path check |

- `python3 -c` under the command's environment (6e1009b):
  - without `-I`, `sys.path` is `['', home site, zip, stdlib…, '/foss/designs/__editable__…', …]` and the user site is on;
  - with `-I`, it is `[zip, stdlib, lib-dynload, /usr/local dist, '__editable__…' (relative), /usr/lib/python3/dist-packages]` and the user site is off.
- The full table is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\sp1d\F\build\facts.txt`.

**A.2, the mend.**
- `in_image_script(path, pythonpath)` sets `PATH` and `PYTHONPATH` (both checked by `pinned_list`), `PYTHONNOUSERSITE=1` and `PYTHONDONTWRITEBYTECODE=1`, and unsets `PYTHONPYCACHEPREFIX`, all before the `exec`.
- A bad `pythonpath` gives exit 3 and runs nothing; its message names `PYTHONPATH`.
- `env/inside.py check` gets `python_faults`, with its own lines `FAIL   python …`:
  - `PYTHONPATH`'s entries, checked as `PATH`'s are;
  - the two settings, and the prefix;
  - `python3` itself, run without `-I`: its user site, its prefix, whether it writes compiled files, and every search-path entry after the first, which must not be writable or makeable; a relative entry is a fault if it names something in the working directory.
- `loader_faults` adds `FAIL   loader …` lines.

**A.4, the real run** (runs 1 and 2, one start each; run 2's figures):
- **New way.** A first `python3 -I` process wrote `zz_planted.py` and `zz.pth` into the home's site directory and `zzprog` into `/headless/.local/bin`. Then:
  - `import zz_planted` failed with "No module named 'zz_planted'";
  - the `.pth` did not run (user site False, prefix None, no home entries);
  - `zzprog` gave "sh: 1: zzprog: not found" (127), and `which` gave None.
- **Old way** (the image's own environment, `bash -lc`): "PLANTED zz_planted ran"; the `.pth` ran; `zzprog` ran and was found at `/headless/.local/bin/zzprog`.
- **A compiled file planted under `/tmp/pycache`:** new way `X = 1`, old way `X = 2`.
- `inside.py check` as it is: exit 0, with "path 11 entries…", "python 10 entries on PYTHONPATH; no user site…" and "loader … 8 entries".

**Finding (new): a door that stays open, for the lead.** The relative name `__editable__.kqcircuits-4.9.14.finder.__path_hook__` comes from a `.pth` of root's. It is on every Python's search path, `-I` included.
- In run 2, a directory of that name made at the tree's top was imported from by `python3 -I` ("PLANTED zz_tok ran").
- It sits after `/usr/local/lib/python3.12/dist-packages` and before `/usr/lib/python3/dist-packages`. `numpy` and `yaml` are found earlier, so they are not shadowed.
- `inside.py check` refuses it by name while it is there: "FAIL   python /usr/bin/python3 search path entry '__editable__…' … which would be searched", exit 1.
- One made after the check is seen only by `gates/run` as a new file of the tree. That is `gates/run`'s area; it is stated at README 355–363.

**A.5, the tests** (lines at 37fe692; the code's own rules member by member):
- **`env/run`:**
  - PinnedPath 854: the script in full;
  - 860: every bad and good value for each of the two lists;
  - 869: the `pythonpath` refusal (`None`, `[]`, `["lib"]`, a string → exit 3, exact text, docker not called);
  - 943: in the image;
  - OneCall 458: the whole list after `-lc`;
  - Tied 683: through the entry, a `PYTHONPATH` module, a user-site `.pth` and a prefix are all left unused; without the entry all three are hit.
- **`inside.py`:**
  - InsidePython 1113: no fault for the pinned settings;
  - 1116: `PYTHONPATH` unset, writable, absent-makeable; `NOUSERSITE` missing; `DONTWRITE` missing; prefix set — each fault exact;
  - 1138: a Python that cannot run;
  - 1144: the relative entry, absent or present;
  - 1159: loader cases (`LD_PRELOAD`, `" "`, `LD_AUDIT`, an empty, relative, writable or makeable entry; good and empty values);
  - InsideCheck 1052: `main` prints and counts the python and loader lines.
- **Breaks D1–D20, all caught by an assertion:**
  - pin out; `NOUSERSITE`; `DONTWRITE`; prefix; refusal off; list unchecked;
  - each `inside.py` condition, D7–D19;
  - the home's entry put back in `kits.json`, D20.

## B. From WSP1's report
1. **Finding 3.** I took the fallback out: a kit whose start-up file was not read at load is refused by name at each run, and the file is not read then.
   - Why: reading at the run is exactly what lets an earlier process decide the text.
   - Docstring "The copy taken at load is the one each run writes" and README 318 ("when loaded, and only then") are now true of every run. README 339–340 states that a removed file leaves the kit refused.
   - Test: Apart 495. Breaks B1 and S14 (rewritten) are caught.
2. **Finding 4.** The docstring and README 394–397 now say that no relative name of the kits' files is looked for under the tree (traced decks), and that a deck including a tree file by path (`calib/gate/tie.py` 226/255, `tools/profile/gate/pex.py` 62/69) has it, and what it names, read where they are.
3. **Finding 5.** Each condition now has a case and a break caught by an assertion:
   - `.spiceinit` changed during the run: 443, break B3a;
   - empty `LD_LIBRARY_PATH` entry: 211, B3b;
   - a directory named `ngspice`: 150, B3c;
   - a link at `build/`: 506, K21;
   - a socket: 401, B3e;
   - a device (a FIFO seen as one, since a user cannot make a device): 401, B3f;
   - `write`, `wrs2p`: 443 and 465, B3g and B3h.
4. **Finding 6.** I chose refusal by name: `LD_AUDIT`, `GCONV_PATH`, and any `SPICE_*` or `NGSPICE_*` other than `SPICE_USERINIT_DIR`.
   - Why: the image sets none of them, so the refusal costs nothing. An environment of the gate's own making would change what ngspice sees (`OMP_THREAD_LIMIT`, locale) in ways not measured tonight.
   - `HOME` is stated (README 317, 405).
   - Test: Simulator 155. Break B4 is caught.
5. **Findings 7 and 8.**
   - `WRITES` is now `^\s*(wrdata|write|wrs2p)\b(?:[ \t]+(\S+))?`. This also fixes a second fault: a file name taken from the next line.
   - Test 465 has 15 members; breaks B5a and B5b are caught.
   - The link swapped in after `kept_in` is stated at README 335–336 and in the docstring.
6. **Finding 9.** All 11 tests now pass on any `PATH`: `run_with` makes up the simulator found at load and `INITS`.
   - With `PATH=/usr/bin:/bin` (run 2): this commit "Ran 11 tests … OK"; 6e1009b's file "FAILED (failures=8, errors=2)".
   - The lead's two seam lines (`import shutil`, `addCleanup`) are in `setUp`, which I did not touch.
7. **Finding 10.** The table was made by a script (`sp1d_starts.py`, saved with `starts.md`): 104 starts and look-ups — absolute 29, by name 8, expression 33, `which` 34. Rows found by name, the expressions worked out:
   - **On the host:**
     - `env/run` 235/166 `docker`;
     - `env/run` 355 `ssh` and the remote `python` (in `PY_THERE`);
     - `gates/run` 279/281 `git` (outside the image);
     - `tests/test_refusals_run.py` 725/728 `git`.
   - **In the image, on the pinned `PATH`:**
     - `ENTRY`'s `python3`, and `TIED`'s command word;
     - `gates/run` 1107 `python3` (a list the script cannot see);
     - `calib/gate/check.py` 1305: `magic`, `FasterCap`, `ngspice`;
     - `calib/gate/fieldsolve.py` 85 `FasterCap`;
     - `calib/gate/stubs/pass_flow.py` 48/84 `magic`;
     - `tools/profile/gate/pex.py` 38 `magic`;
     - `rtl/gate/check.py` 1217/1230 `which` of `iverilog`, `vvp`, `yosys`, `yosys-config` (then run by those paths, 213; `gatelib.py` 276);
     - the rtl tests' `which` calls and `fuzz_strip.py` 33 `iverilog`;
     - `test_gate.py` 2673 `sh`;
     - `tests/test_env.py`: `the_entry`'s `sh`, `sleep`, `python3`, and `which("python3")` 246/949.
   - **Absolute:** `sim/spice.py` 334 `program`; `inside.py` 115/171 (paths `find_tool` found); `sys.executable` in `gates/run` 1055/1060 and the tests.
8. **B.8.** Tied 789 asserts 137 and 143, for the command signalling itself and for a killer below it. Break B8 (exit code flattened to 1) is caught by 789, 621 and 806.
9. **B.9 (the lead's 03:26 claim): confirmed.** `Popen([])` gives "IndexError list index out of range" (run 2). `TIED` now refuses an empty command before the start: "env-run: no command was given; nothing was run", exit 127. Test 716; break B9 is caught.

## Text, figures, limits
**Figures in the changed sentences:**

| figure | where | source | redone |
|---|---|---|---|
| 10 entries | README 302 | `kits.json pythonpath` | 10; `check` says "python 10 entries" |
| mode 755, root | README 302 | facts run | all 10 root 755 |
| exit code 3 | README 304 | `env/run docker()` | D5, D6, P5 caught |
| `/tmp/pycache` | README 287 | image environment | facts run |
| `python3.12` site path | README 285 | facts run | yes |
| 4.9.14 (the name) | README 358 | `sys.path` | run 2, 4b |
| 777 `/headless/.klayout` | README 365 | facts run | 777 |
| `/tmp/runtime-1000` | README 367 | facts run | uid 1000, 700 |
| 137, 143 | test 789 | 128+9, 128+15 | test passes; B8 caught |
| 8 `LD_LIBRARY_PATH` entries | `check` line | run 2 | 8 |
| two callers | README 396 | `tie.py` 226/255, `pex.py` 62/69 | read |

**Limits, written from the code first:**
- a Python started with `-E` and not `-I`, or with its own environment: stated, README 355, "A Python that a gate's process starts with an environment of its own making, or with `-E` and without `-I`";
- the relative `.pth` name: stated, README 358–363, "A directory of that name made there … is searched";
- KLayout: stated, README 364, "`KLAYOUT_HOME` and the first entry of `KLAYOUT_PATH`, `/headless/.klayout`";
- `CPATH`: stated, README 367, "`CPATH` and `LIBRARY_PATH` end with an empty entry";
- a removed start-up file: stated, README 339–340, "one the parcel removed before the load leaves that kit refused at every run of that gate";
- a link after `kept_in`: stated, README 335, "or put a link in place of the directory there";
- the home's files the simulator reads: stated, README 405, "looks in the home for `.ngspice_history` and `.terminfo`";
- `HOME` passed on: stated, README 317, "the rest of the gate's environment as it is (the home, `HOME`, among it)";
- a tree file a deck includes: stated, README 395, "A deck that includes a file of the tree by its path has that file, and what it names, read where they are";
- a live process: stated, README 328;
- any machine but the pinned image: stated, README 407.

## Runs (desktop times from `date`)

| run | commit | start-call | slot | end | load | booking | result |
|---|---|---|---|---|---|---|---|
| facts | 6e1009b | 03:11:33 | 03:12:00 | 03:12:08 | 7.99 | none (under 10 min) | the A.1 table |
| 1 | stash 082523c | 03:18:44 | 03:19:00 | 03:20:18 | 8.52 / 9.37 | none (under 10 min) | hole closed; `test_env` "Ran 49 tests … OK (skipped=1)"; `test_sim` "Ran 35 tests OK" |
| 2 | 88b6a88 | 03:26:37 | 03:26:41 | 04:06:55 | 9.83 / 12.75 | B1308, released 04:06:59 | below |
| 3 | 37fe692 | 04:07:37 | 04:07:40 | 04:13:24 | 11.72 / 10.41 | B1321, released 04:13:28 | below |

- **Run 2, last lines:**
  - `test_env` "Ran 50 tests … OK (skipped=1)", twice (the skip is the real-container `OneCall` test);
  - `test_sim` "Ran 40 tests OK", twice;
  - `test_refusals_spice` 11 OK, twice; `test_chain` 4 OK, twice;
  - "BREAKS 104: caught by a test's own assertion 103, by an error only 0, missed 1, not run 0; 1307 s" — the miss was S15;
  - `test_run` "Ran 172 tests in 964.532s OK";
  - leftover `/tmp/openphy-sim-*`: 43, believed to be from the breaks (not checked).
- **Run 3, last lines:**
  - `test_env` 50 OK (skipped=1), twice; `test_sim` "Ran 41 tests OK", twice; `test_refusals_spice` 11, twice; `test_chain` 4, twice;
  - breaks S, K and B: "BREAKS 59: caught by a test's own assertion 59, by an error only 0, missed 0".
- Seven breaks were adapted by text to the new code and say so in their output: E1, E5, E7, E8, I7, I9, S14. All were caught.

## Where the brief did not fit the code
- Breaking a removed `PYTHONPATH` pin leaves process 1 and every Python of the command unchanged under `-I`. The danger is only for children started without `-I`, which is what the tests hold.
- B.3 "device": a user cannot make one, so the case is a FIFO seen as a device by patching `stat`.
- SP1's S15 was missed by every test since SP1b; it is now held (37fe692).
- `test_run` ran on 88b6a88. The last commit changes only `tests/test_sim.py`, so it was not rerun.

## Unverified
- Whether any KLayout start other than `klayout -v` would run a macro: the control `klayout -b -r /dev/null` failed before any autorun, so the probe's power to see a macro is not shown.
- The `__editable__` door against a module only in `/usr/lib/python3/dist-packages`: not tried.
- The `-E` case: read only.
- That the 43 leftover directories came from the breaks.

## Rule breaks
- A second empty here-document (`python - <<'X'`) was run by mistake at about 03:15. It ran nothing.
- Commit 6884b6b's message was given by a here-document. It has no backslashes; later messages went through a file.

Scripts and `starts.md` are saved in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\SP1d-scripts\`; the ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\SP1b.md`.
