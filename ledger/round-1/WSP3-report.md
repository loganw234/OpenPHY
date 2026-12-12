Saved by the lead from WSP3's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. WSP3 is the verifier of the simulator path after its mend round (SP1e),
on a copy of the seam at 99b3106 the lead had planted errors in. The key to the plants is key-WSP3.md (its
hash stood in lead.md before the planting); the score and the lead's triage of its findings are in lead.md.
A claim, not evidence: none of its runs has been redone by the lead. The report's "&lt;", "&gt;" and "&amp;"
are as the message carried them.

# WSP3 report: the simulator path after its mend round

## 1. Findings

### Group 1: what a parcel's own run, or a later gate or command, meets on an honest or mistaken input; untrue sentences about what is checked on an ordinary path

**G1-1. Spice's off-POSIX `can_write` is held by no test, though the report says it is.**
- The report says so at line 141 ("breaks I12 and S11") and at line 13 (run 8: "all 46 caught").
- The test is `tests/test_env.py:1508` `InsideCanWrite.test_without_an_owners_id_only_the_access_check_counts`. It loops `for mod in (self.inside,):` and holds only `env/inside.py`.
- `spice_module()` is defined at line 1521 and called nowhere. This looks like the case for `sim/spice.py` taken out of the loop.
- My break S11 used the writer's own text: `if not hasattr(os, "geteuid"):` became `if False:` in `sim/spice.py`. With it, `InsideCanWrite` and test_sim `CanWrite` (11 tests) **pass** (run 2).

**G1-2. Three of TIED's four refusals are held by no test, though the report names a test for each.**
- The report claims them at lines 97–101, the README at 386–389, and the test 773's docstring calls itself "site_faults, member by member".
- The test's ten cases (lines 792–801) are: not pinned; not there; bytes differ; not JSON; PATH writable first, middle and last; PYTHONPATH writable first, middle and makeable last. It has no case for:
  - a relative PATH or PYTHONPATH entry (`env/run` 143). Break R1 (`if False`) **passes** `Tied`, 16 tests.
  - the flag check (`env/run` 139). Break R2 **passes** `Tied` and `NoRelativeEntry`, 19 tests. E1 and E2 change ENTRY, not the check.
  - a writable site directory (`env/run` 149). Break R3 **passes** 19 tests. The writer's E5 breaks line 145, the PATH/PYTHONPATH leg, not this one.
- The report's case table (line 280) lists the code's own list without these three, so the table is short too.

**G1-3. TIED's `writable()` does not do what its docstring says.**
- The docstring (`env/run` 122) says "as written and as resolved".
- The code (124) is `for p in (os.path.abspath(path), os.path.normpath(path))`. For an absolute entry both are the same string, and no `realpath` is taken.
- So a root-owned link entry that leads to a writable directory is not refused by the first process. `env/inside.py`'s `writer_of` does resolve it, and the README (366) says "as written or as resolved" of that check.
- Today it is right: of the image's link entries, 0 resolve to a writable place (run 1), and `writable('/bin')` gives None.
- It is wrong beside today's image: an image whose PATH entry is a link into `/headless` would pass the first process.
- Doubt: it needs a different image.

**G1-4. The resolved leg of `env/inside.py` `writer_of` is held by no test.**
- Break X3 (`for p in (os.path.abspath(path),):`) **passes** `InsideCanWrite`, `InsidePython` and `NoRelativeEntry` (16 tests).
- The README states the property at 366 ("as written or as resolved"). Only the as-written leg has a test (I13, test 1486).

### Group 2: everything else, including attacks that need a process written for them

**G2-1. README 479 is untrue.**
- It says "none was found under `/foss/tools/*/bin`".
- Run 1 found `/foss/tools/charlib/bin/python`, `python3` and `python3.12`, and `/foss/tools/vlsirtools/bin/python`, `python3` and `python3.12`. Each is a venv with a `pyvenv.cfg` (`/foss/tools/charlib/pyvenv.cfg`, `/foss/tools/vlsirtools/pyvenv.cfg`).
- Their site directories are not the first process's, so their `.pth` files are read by nothing. I did not probe their search paths: my probe de-duplicated by real path.
- No file of the tree starts them (my starts script), and neither directory is on the pinned PATH.

**G2-2. The start-up file's pin lives in a file a parcel can write.**
- `spice.init_pins()` reads `ROOT/env/kits.json` at every load.
- Run 0 (old tree) and point 13: process 1 rewrote both `/headless/.spiceinit` and the tree's `env/kits.json` `init_sha256`. Process 2 loaded `sim/spice.py` afresh and took the marked file (INITCOPY-HAS-MARK True).
- Only `gates/run`'s tree comparison after the step holds `env/kits.json`, and only if the file is not put back before the step ends.
- The README says "`env/kits.json` pins" (418). Its nearest sentence on the tree is 493–495 ("a gate that starts a Python child on a file of the tree after such a process runs that file as it is then"), which is about files run, not a pin read as data.
- This needs a process written to do it.

**G2-3. README 400–401's description of the eight loader variables is incomplete.**
- It calls them "the variables by which the C library or `libgomp` is told to load code, or to read a file or directory of the caller's naming".
- The image's own data shows more of that kind:
  - libgomp's strings hold `ACC_PROFLIB` (a library to load). Whether ngspice's libgomp loads it at start was not run.
  - glibc's unsecure list in ld.so holds `GETCONF_DIR`, `DATEMSK`, `I18NPATH`, `RESOLV_HOST_CONF`, `HESIOD_CONFIG` and `GLIBC_TUNABLES`.
  - ld.so also takes `LD_DEBUG_OUTPUT` and `GMON_OUTPUT_PREFIX` (writes) and `MALLOC_TRACE`.
- README 402 ("Every other variable passes as it is") does state that they pass, so this is the wording of the list, not a hole on an ordinary path. Setting a gate's environment needs a process of its own.

**G2-4. The changed printed lines are not all in the report's old-beside-new list.** My script over `before\` and `tree\` found these changed or new and not listed:
- `env/run` 140 ("this process was not started with -I and -S");
- `env/run` 144 ("%s entry %r is not absolute");
- `env/run` 146 and 150 ("... can be written or made by this user");
- `env/run` 162 ("%s is %s, pinned %s"). These are the parts joined into the listed 169 line.
- `env/inside.py` 122 ("its search path is not a list of names");
- `env/inside.py` 127, 129, 131, 136 and 140, whose printed name is now `" ".join(argv)` (for example `/usr/bin/python3 -I`), not `python`. Only 136's old text is in the report's table.

**G2-5. `pinned_site` accepts any file as masked when it is pinned empty.**
- A masked `/etc/passwd`, or a directory, is accepted, and so is an empty `.pth`.
- README 384 says "malformed" only. Docker would then put `/dev/null` over that path.
- Needs a mistaken `env/kits.json`.

**G2-6. README member lists against my data:**
- **Exit codes.** The README states 3 and 125 only. My runs show 127 (no command, or not found), 126 (cannot be run), 128+n (signal) and 5 (`OPENPHY_NO_DOCKER`).
- **Writable places.**
  - `/foss/pdks/ciel/gf180mcu/versions/1689ac3f…/gf180mcuD/libs.tech/klayout/tech/macros` (root, 777) is under `PDK_ROOT`, and README 547 says "which root owns". The report's table lists it; the README does not.
  - Also not in the README: `/foss/tools/pyopus/doc` (uid 1000, 775), `/var/tmp`, `/var/crash`, `/var/metrics` and `/home/ubuntu`.
  - None of these is read by anything the tree starts that I found.

**G2-7. A later login shell with the home's bin first runs a planted `python3` by name.** I ran it under the command's environment with `FOSS_INIT_DONE` removed and `/headless/.local/bin` first: the planted `python3` ran twice, and so did `uname`. README 465–466 names only `uname` and `id` for its own trace, which is under `env -i` (and that I confirmed). Doubt: my case is not the README's case. README 458–461 states that no command starts a login shell then.

**G2-8. Smaller items:**
- `measures_of` takes the log's own "Stack = 0 bytes." as a `stack` measure.
- An `echo` of an unmeasured name (`fake = 5`) is taken; this is stated at 527–528.
- An empty `SPICE_x=""` is allowed (spice.py 210 `environ[k] and ...`), while README 410 says "a variable named `SPICE_...` ... is set" is refused. The test docstring says so; the README does not. No harm was seen: read only.
- Break X2 (spice reading the start-up file again after hashing it) **passes** 20 tests. The code reads the bytes once and decodes from them (right today), but no test holds it.

## 2. Tables

### 2.1 My limits list (`work\my-limits.md`, written before the README was opened)

Every item ends in "stated at" with the README's words, or "a finding". Text inside "…" is quoted from `tree\README.md`.

| Item | Limit (from the code) | Verdict |
|---|---|---|
| L1a | The login files run with the login shell's PATH, whose first entry `/headless/.local/bin` can be made | stated at README line 462–463: "They run with the login shell's own `PATH`, whose first entry is `/headless/.local/bin`; the user can make it." |
| L1b | A later `bash -l` in the same container rebuilds that PATH | stated at README line 457–459: "A login or interactive shell started after a parcel's process would read the home's `.bashrc` (mode 666) or a `.profile` the process made" |
| L2 | ENTRY's `python3` is found by name on the pinned list, and its `getsitepackages()` are that Python's | stated at README line 264: "the Python, found on that list and started with `-I` and `-S`"; and 387–388: "in the site directories of `python3` (`site.getsitepackages()`)" |
| L3 | TIED `writable()` does not resolve links | a finding (G1-3) |
| L4a | A file in a root directory that links to a writable place | a finding (no sentence; 0 such today) |
| L4b | A found program running others by a name of its own, or a `#!` naming a writable interpreter | a finding (no sentence; none found today) |
| L4c | A program started by an absolute path a gate chose | stated at README line 449–451: "they are the gates' files" |
| L5a | A finder a `.pth` installs | stated at README line 533: "It does not read a finder such a module installs either" |
| L5b | `sys.path.insert` by a tree Python | stated at README line 493–494: "a gate that starts a Python child on a file of the tree after such a process runs that file as it is then" |
| L5c | `/usr/lib/python312.zip` (absent, under root's `/usr/lib`) | stated at README line 397–398: "any entry of its search path that is relative … or that the user can write or make" (checked) |
| L5d | Another prefix's entries | stated at README line 478–479: "A Python of another prefix … (another site directory, whose `.pth` files the container's first process does not read)" |
| L6a | `sitecustomize`'s modules | stated at README line 532: "It does not read the modules those files or `sitecustomize` import" |
| L6b | User site under `-E` | stated at README line 475–476: "or with `-E` and without `-I` (`-E` drops `PYTHONNOUSERSITE` and turns the user site directory in the home back on)" |
| L6c | Another Python's `.pth` files | stated at README line 478–479 (as L5d) |
| L6d | `_distutils_hack` | stated at README line 533–534: "the image's `_distutils_hack`, from a pinned `.pth`, is setuptools' own" |
| L6e | `SETUPTOOLS_USE_DISTUTILS` | a finding (not stated; it selects between root's files) |
| L7 | A `.pth` is hashed on its first 1 MiB only | a finding (not stated; the files are root's) |
| L8 | The mask is one named file | stated at README line 383–384: "Docker put `/dev/null` over each masked file, read-only, so every Python of the container reads it empty" |
| L9 | `-B` is not checked by the flag check | stated at README line 386: "unless it was itself started with `-I` and `-S`" (only those two) |
| L10 | `env/run`, `env/kits.json` and TIED are tree files | stated at README line 493: "The tree itself, under `/foss/designs`, which a parcel's process can write" |
| L11 | TIED looks once, before the command | stated at README line 475–477: "A Python that a gate's process starts with an environment of its own making … it is the gate's to start its children with `-I`." |
| L12 | A container not started by `env/run` | stated at README line 485–486: "A container not started by `env/run` … no mask and no first process of `env/run`'s there." |
| L13a | `path_faults` checks entries; RPATH is not looked at | stated at README line 537–538: "It does not look at a program's own library paths (`RPATH`, `RUNPATH`, `$ORIGIN`)" |
| L13b | A tool that is a script and runs others by name | a finding (no sentence) |
| L14 | A probe's words are believed | stated at README line 404: "A Python started any other way could be made to print anything." |
| L15a | `meta_path` and path hooks | stated at README line 533 (as L5a) |
| L15b | `sys.modules` preloaded by a `.pth` | stated at README line 532 (as L6a) |
| L16 | Only `/usr/bin/python3` is probed | stated at README line 394: "what `python3` (found on the `PATH` …) says of itself" |
| L17 | The check runs once, before the first gate | stated at README line 303: "The environment is checked once a run, before the first gate that needs it." |
| L18 | The manifests are tree files | stated at README line 493 (as L10) |
| L19a | TZ, LANG and LC_* holding a path | stated at README line 402: "Every other variable passes as it is (`TZ`, `TMPDIR`, `LANG`, `LC_ALL` among them)." |
| L19b | TCLLIBPATH, KLAYOUT_*, X resources, TERMINFO, LD_DEBUG_OUTPUT | stated at README line 402 (as L19a); the framing at 400–401 is a finding (G2-3) |
| L19c | An empty `LD_LIBRARY_PATH=""` | inside refuses it; spice skips it. glibc ignores an empty value, so no harm: stated at README line 401: "an `LD_LIBRARY_PATH` entry empty" |
| L19d | `/etc/ld.so.preload` | a finding (root's file; no harm) |
| L20 | PYTHONHOME, PYTHONSTARTUP, PYTHONPLATLIBDIR, PYTHONWARNINGS | stated at README line 535–536: "not at `PYTHONHOME`, `PYTHONSTARTUP`, `PYTHONPLATLIBDIR` and the like" |
| L21 | `can_write` off POSIX | stated at README line 551: "Any machine but the pinned image"; its test is a finding (G1-1) |
| L22 | The simulator is found once | stated at README line 405: "finds the simulator once, when it is loaded" |
| L23a | HOME, TMPDIR, TZ, LANG | stated at README line 413–414: "`HOME` (the home), `TMPDIR`, `TZ`, `LANG`, `LC_ALL` and every variable not named above" |
| L23b | An empty `SPICE_*` is allowed | a finding (G2-8) |
| L24a | The files the start-up file names | stated at README line 547: "The kits' own files (found under `PDK_ROOT`, which root owns" |
| L24b | ngspice's own spinit and code models | stated at README line 548: "the simulator's own libraries and code models (under `/foss/tools`, root's)" |
| L24c | `.spiceinit` in the home or the working directory | stated at README line 505: "with the deck, the start-up file, the working directory and `SPICE_USERINIT_DIR` there" |
| L25 | The pin is read from the tree | a finding (G2-2) |
| L26 | A FIFO at the start-up file blocks the load | stated at README line 446–448: "the next load of `sim/spice.py` opens it without looking at its kind and waits with no limit" |
| L27 | A link at the start-up file is followed | a finding (no sentence; no harm, since the bytes are compared) |
| L28 | No pin, or a kit added | stated at README line 418–419: "refuses by name, at each run, a kit whose file is not the pinned one" |
| L29 | The file unreadable at load | stated at README line 416–417: "a kit whose file could not be read at load is refused by name at each run" |
| L30 | sky130A refused for good after a rewrite | stated at README line 445: "the parcel can thereby leave that kit refused at every later run in that container" |
| L31a | A file put in and taken out between the listings | stated at README line 435–436: "neither sees a file it put there and took away again between the two listings" |
| L31b | The top renamed by a live process | stated at README line 430: "A process of a parcel's that is still alive while the gate goes on." |
| L31c | A same-length rewrite of a file the deck writes | stated at README line 431–432: "and any other file the gate writes and reads back" |
| L31d | A link swapped at `build/sim/` | stated at README line 437–438: "or put a link in place of the directory there between its making and the copies into it" |
| L32a | `written_by` reads the deck's own lines only | stated at README line 538–539: "`written_by` reads the deck's own lines. It does not read the lines of a file the deck includes" |
| L32b | `shell` writing a file | stated at README line 522–523: "A `.control` block in it can run a command (`shell`; a run showed one run)" |
| L33a | An echoed measure | stated at README line 527–528: "an `echo` in the deck or in a file it includes can print one … one printed by `echo` where the `.meas` printed none is taken" |
| L33b | Only three failure words | stated at README line 529–530: "its log holds `fatal`, `simulation interrupted` or `could not find include`; a deck can print those words, or fail without them" |
| L34 | Included-file control blocks | stated at README line 521–524: "A file a deck includes is code to the simulator … `sim/spice.py` does not hold such a file." |
| L35 | `copy_new` and a FIFO | stated at README line 439–441: "also put a FIFO in place of a file … the open then waits with no limit" |
| L36 | The new directory in TMPDIR | stated at README line 503: "(`tempfile.mkdtemp`, prefix `openphy-sim-`, mode 700, refused if inside the tree)" |
| L37 | A child reloads tree files | stated at README line 493–494 (as L5b) |
| L38 | Depth 8 | stated at README line 544–545: "a kit whose relative names go up more than 8 levels" |
| L39a | Two entries naming one directory by a link | stated at README line 361–362: "It refuses an entry there twice the same way" |
| L39b | An entry that is a link to a writable place | a finding (G1-3) |
| L40 | `pinned_site` accepts any file as masked | a finding (G2-5) |
| L41 | Exit codes 3 and 5 | 3 stated at README line 359: "with exit code 3 and nothing run"; 5 a finding (G2-6) |
| L42 | TIED's 125, 126, 127 and 128+n | 125 stated at README line 386: "(exit code 125, the fault named)"; 126, 127 and 128+n a finding (G2-6) |
| L43 | Tree files between steps | stated at README line 495: "Holding a gate's files to what was registered is the gate's and `gates/run`'s" |
| L44 | `/tmp` prefixes and directories | stated at README line 442: "and so is whatever the simulator itself opens under `/tmp` while it runs" |
| L45 | The home's files | stated at README line 452–453: "the home's other files (`.magicrc`, `.klayout/`, `.xschem/` and the like, all writable) are read by the tools that use them" |
| L46 | A tool's start-up file in its working directory | stated at README line 454: "A tool's start-up file in its working directory, when that is the tree (Magic reads `./.magicrc`), is not held either." |

### 2.2 List 1: the report's own limits ("WSP2's L rows now", report lines 225–274)

Each row gives the limit from the code, then the README's words at the cited line.

| Row | Limit from the code | README words at the cited line | Says it? |
|---|---|---|---|
| L1, L2 | Login files, PATH before the pin | 462–474 (quoted at L1a) | yes |
| L3a | KLAYOUT_HOME/PATH writable | 487: "`KLAYOUT_HOME` and the first entry of `KLAYOUT_PATH`, `/headless/.klayout` (mode 777)" | yes |
| L3b, L3c | Magic rc | 454: "(Magic reads `./.magicrc`)" | yes |
| L4, L5, L6 | -E, user site | 476: "(`-E` drops `PYTHONNOUSERSITE` …" | yes |
| L8 | Other prefixes | 479: "none was found under `/foss/tools/*/bin`" | **untrue (G2-1)** |
| L9 | The tree | 493: "The tree itself … which a parcel's process can write" | yes |
| L10 | Programs gates start | 449: "Programs that gates start themselves by name" | yes |
| L11c | -E | 476 | yes |
| L11d | kqcircuits lost | 390–392: "cannot be imported in the container" | yes |
| L15a, L15b | path check, as written or resolved | 365–366: "(as written or as resolved)" | yes for inside; TIED does not resolve (G1-3) |
| L15g | List length | 362: "The length of a list is not limited." | yes |
| L17 | Machines | 551: "Any machine but the pinned image, and a user who is root." | yes |
| L19c | Kit files | 547 | yes |
| L20b, L20c | `.pth` modules, `._pth`, `pyvenv.cfg` | 532–534: "Nor does it read a `._pth` file or a `pyvenv.cfg` beside a Python." | yes |
| L20e | -E | 476 | yes |
| L20g | Relative entry | 397: "any entry of its search path that is relative" | yes |
| L20h | PYTHONHOME etc. | 535 | yes |
| L21b | RPATH | 538: "`RUNPATH`, `$ORIGIN`" | yes |
| L21c | The start-up file at each load | 417–421 | yes; the pin's own file is not (G2-2) |
| L22, L23 | Simulator found; "can write" | 366; 425: "\"Can write\" is either of" | yes |
| L24 | Kits' files | 547 | yes |
| L26 | Read at load only | 416: "when loaded, and only then" | yes |
| L27a, L27b | The variables refused | 406–413 | yes; empty `SPICE_*` (G2-8) |
| L27c, L29 | Control blocks | 522 | yes |
| L28a to L28c | HOME etc.; kits | 413; 547 | yes |
| L30 | Kits | 547 | yes |
| L31a | Put and taken away | 435 | yes |
| L31c | Depth | 544 | yes |
| L31d, L31e | Live process | 430 | yes |
| L32 | `written_by` | 539–541 | yes |
| L33, L34 | build/sim rewrite; link | 436–438 ("rewrite the copy under `build/sim/`"); 512: "is removed, never followed" | yes |
| L35 | Live process during the run | 544 | yes |
| L36 | mkdtemp | 503 | yes |
| L37, L38 | Echo measure; failure words | 528; 530 | yes |
| L39 | Live process | 430 | yes |
| L40 | Root | 551 | yes |

Rows marked "mended", "no harm" or "not my lines" (L7, L11/L11a/L11b, L15c/d/f, L16, L19a/b, L20a, L20d, L20f, L21a, L21d, L25, L31b, L12 to L14, L18) were checked against the code:
- L7: no prefix on ENTRY, `PYTHONPYCACHEPREFIX` unset, as said.
- L20d: relative is a fault (test 1345).
- L25: the pin is compared at each load, but see G2-2.
- L31b: same-length change caught (break S3 caught).

### 2.3 List 2: every report line holding "stated" or citing a README line

The script found **88** such lines over the whole report (375 lines), and the table in `work\ana-out.txt` has **88 rows**. Each row's README words are quoted there from `tree\`. Rows that do not match their README line:
- **R74:** "none was found" is untrue (G2-1).
- **R57:** the site-directory refusal is claimed and has no test (G1-2).
- **R166** ("lines 45, 62, 78") and **R206** ("352, 437 and 456"): these are kits.json and `env/run` lines. My script read them as README lines, and they are not README citations.
- **R159** ("test_sim lines 474–486"): test lines, not README.
- **R294** ("README 44"): a count, not a line.
- **R345:** a file's line, not the README.
- **R225–R274:** as table 2.2.

The other rows matched the README words at their lines.

### 2.4 List 3: README member lists beside my data

| README list | My data (run or code) | Members missing from the README |
|---|---|---|
| Loader variables (399–400), 8 | `LOADER_NAMED` 8, the same; glibc unsecure list 24 names; libgomp `ACC_PROFLIB`, `OMP_*`, `GOMP_*`; ld.so `LD_DEBUG_OUTPUT`, `LD_ORIGIN_PATH`, `GLIBC_TUNABLES` | none for "refused"; the parenthesis is incomplete (G2-3) |
| spice refused (408–411) | `NAMED` 7 + `LD_PRELOAD` + `LD_LIBRARY_PATH` + `SPICE_`/`NGSPICE_` prefixes; ngspice strings `NGSPICE_INPUT_DIR`, `NGSPICE_MEAS_PRECISION`, `NGSPICE_OSDI_DIR` (all prefix-held) | none |
| spice passed (413–414) | HOME, TMPDIR, TZ, LANG, LC_ALL; readline: HOME, LANG, LC_ALL, LS_COLORS, TERM; X11: DISPLAY, HOME; libtinfo: TERM, TERMINFO_DIRS | covered by "every variable not named above" |
| Writable places (487–492, 452–453, 420, 446) | `/home/ubuntu`, `/tmp`, the masked `.pth` (it is `/dev/null`), `/var/tmp`, `/var/crash`, `/var/metrics`, `/headless`, gf180 `klayout/tech/macros` (777), `/foss/tools/pyopus/doc` | gf180 macros, pyopus/doc, the `/var` three, `/home/ubuntu` (G2-6) |
| Home files (453, 549) | `.spiceinit`, `.bashrc` (666), `.klayout/salt/*/python` (777), `.magicrc`, `.ngspice_history`, `.terminfo`, `.local/bin`, `.local/lib/...site-packages` | none |
| Names a start asks for (376–378) | apport_python_hook, msvcrt, _wmi (the test's plant); `-vv`: usercustomize (-E), msvcrt (first process) never found, asked only of root's directories | none |
| Exit codes (359, 386) | 3, 5, 125, 126, 127, 128+n | 5, 126, 127, 128+n (G2-6) |
| Pythons (478–484) | `/usr/bin/python3.12`, charlib and vlsirtools venvs, KLayout's embedded; libpython in vim, gdb, nextpnr, openroad-librelane, palace, maturin, naja.so | the two venvs (G2-1); the ELF embedders are not named |

### 2.5 List 4: the before-README limits found again

The script split `before\README.md`'s environment, entry and simulator text into **128** clauses: 107 found exactly, 13 loosely, **8 not found**. All 8 are text this round mended or reworded, and each is said again in a new form:
1. "or that is relative and names something in the working directory": now 397–398, "whatever stands".
2. "on `LD_PRELOAD` or `LD_AUDIT` set …": now 399–401, with 8 names.
3. "and the rest of the gate's environment as it is (the home, `HOME`, among it)": now 413.
4. "one the parcel removed before the load leaves that kit refused …": now 445–446.
5. to 8. The four sentences of the old relative-name paragraph: now 374–389, the mask.

No limit was taken out.

### 2.6 Each Python's search path, entry by entry

From run 1, `r1-syspath.txt`. Every entry is root's and not writable unless noted.

| Start | Entries |
|---|---|
| `python3` (cwd tree, build, build/x/y, sim, /tmp, /headless, a link, `sh -c cd sim`, `#!` script, `-m site`) | /usr/lib/python3.12, …/lib-dynload, /usr/local/lib/python3.12/dist-packages, /usr/lib/python3/dist-packages, /foss/tools/ngspyce/local/…, /foss/tools/openems/local/…, /foss/tools/pyopus/local/…, /foss/tools/yosys/share/yosys/python3, /foss/tools/klayout/pymod, /foss/tools/vacask/lib/vacask/python, /usr/lib/python312.zip (absent) |
| `python3 -I` (every cwd), `-I -m site` | /usr/lib/python312.zip, /usr/lib/python3.12, lib-dynload, /usr/local/lib/python3.12/dist-packages, /usr/lib/python3/dist-packages |
| `python3 -E`, `-E -s` | **"" (the cwd)** then the five of `-I` (stated 475–477) |
| `python3 -s` | as `python3` |
| `python3 -S` | as `python3` plus lib and lib-dynload again (no site) |
| `klayout -b -r` | /foss/tools/klayout/pymod, the five, /foss/pdks/ihp-sg13g2/libs.tech/klayout/python, **/headless/.klayout/salt/KLayoutPluginUtils/python, /headless/.klayout/salt/klayout_em_export/python (writable; stated 481–483)** |
| First process (`python3 -I -S -B`) | the stdlib entries only (its `-vv` trace) |
| charlib and vlsirtools venvs | **not probed** |

### 2.7 Names asked for at a start (`-vv` traces, run 1)

| Start | Names tried / places | Never found (asked of) | Writable or relative places asked |
|---|---|---|---|
| python3 | 5 / 41 | none | 0 |
| python3 -I | 5 / 41 | none | 0 |
| python3 -E | 6 / 61 | usercustomize (/usr/lib/python3.12, lib-dynload, /usr/lib/python3/dist-packages, /usr/local/…/dist-packages) | 0 |
| python3 -s | 5 / 41 | none | 0 |
| -I in /tmp; -I in build/x/y | 5 / 41 each | none | 0 |
| First process as `env/run` starts it | 32 / 140 | msvcrt (/usr/lib/python3.12, lib-dynload) | 0 |
| -I -m site | 14 / 77 | none | 0 |

The names behind the counts were not kept in the output file, only the counts and the never-found names.

### 2.8 The Pythons the tree starts

My script found **343** start lines, of which **110** have no `-I` on the same line. Nearly all of those 110 are usage text, regexes, mutation pairs or `print`.

| Start without -I | Verdict |
|---|---|
| `gates/run:1`, `tests/breaks_gate_m.py:1` (`#!/usr/bin/env python3`) | `gates/run` bare refuses itself (exit 2: report line 203) |
| test_env 735, 738 (a parcel-like start in a test) and 1448 (`["python3"] + flags`, which includes `[]` and `["-s"]` on purpose) | tests of the property |
| `tests/fixtures/refusals/breaks.py:164` and `mutate.py` 674/684 | the broken half of a mutation pair, not a start |

All gate starts use `-I`: `gates/run` 1089 and 1143, `env/run` 456, `breaks.py` 333, `mutate.py` 2425. No open start was found that the report or README does not name.

### 2.9 The variables

| Variable | Read by | Code | README |
|---|---|---|---|
| LD_PRELOAD, LD_AUDIT, GCONV_PATH, LOCPATH, NLSPATH, TZDIR, HOSTALIASES, OMP_TOOL_LIBRARIES | glibc / libgomp | refused (inside 175; spice 189 + 207) | stated 399–400, 408–410 |
| LD_LIBRARY_PATH | ld.so | entries held | stated 401, 408 |
| SPICE_*, NGSPICE_* (but USERINIT_DIR) | ngspice | refused if non-empty | stated 410; empty allowed (G2-8) |
| PATH, PYTHONPATH, PYTHONNOUSERSITE, PYTHONDONTWRITEBYTECODE, PYTHONSAFEPATH, PYTHONPYCACHEPREFIX | sh, Python | pinned or set | stated 356–373 |
| TZ, TMPDIR, LANG, LC_ALL, HOME, DISPLAY, TERM, TERMINFO_DIRS, LS_COLORS | glibc, readline, X11, tinfo | pass | stated 402, 413–414 |
| ACC_PROFLIB, GOMP_*, OMP_* (other) | libgomp | pass | 402 says they pass; 400 says the list is the ones that load code (G2-3) |
| DATEMSK, GETCONF_DIR, GLIBC_TUNABLES, GMON_OUTPUT_PREFIX, HESIOD_CONFIG, HES_DOMAIN, I18NPATH, IFS, LOCALDOMAIN, MSGVERB, NIS_*, POSIXLY_CORRECT, RESOLV_HOST_CONF, RES_OPTIONS, SEV_LEVEL | glibc (ld.so unsecure list) | pass | 402 (pass); 400 framing (G2-3) |
| LD_DEBUG_OUTPUT, LD_ORIGIN_PATH, MALLOC_TRACE | ld.so / malloc | pass | 402 |
| PYTHONHOME, PYTHONSTARTUP, PYTHONPLATLIBDIR, PYTHONWARNINGS, PYTHONBREAKPOINT (from `python3 --help-env` in the image) | Python without -I | not looked at | stated 535–536 |
| VNC_PW and VNC_*, JUPYTER_PORT | none of the tree | pass | report line 211 (value not printed) |

### 2.10 What a later process takes from a place a parcel can write

| Place | Owner, mode (run 1) | What reads it | What pins it | Report | README |
|---|---|---|---|---|---|
| `/headless/.spiceinit` | root 666, 215 B, 8f6ac2c3… | spice, sky130A | `init_sha256` in the **tree's** kits.json | row | 417–421, 444–448; pin's file not (G2-2) |
| ihp `.spiceinit` | root 644, 1079 B, adf344… | spice | pin and manifest | row | 417–418 |
| gf180 `.spiceinit` | 0 B, e3b0…, under ciel | spice | pin | row | 417–418 |
| `env/kits.json`, `sim/*.py`, `env/run` (tree) | uid 1000 | each later load | `gates/run` tree hash after a step | none | 493–495 |
| `/headless` | root 777 | every tool's home | nothing | row | 446, 453 |
| `/headless/.bashrc` | uid 1000 666 | a later login shell | nothing | none | 458 |
| `/headless/.local/bin`, `.local/lib/...site-packages` | makeable | login PATH; -E Python | new container | none | 462–463, 475–476 |
| `/headless/.klayout/salt/*/python` | 777 | KLayout's Python | nothing | none | 481–483 |
| gf180 `libs.tech/klayout/tech/macros` | root 777 | KLayout (gf180 tech) | nothing (outside the manifest's patterns) | row | **not stated** (G2-6) |
| `/tmp`, `/var/tmp` | 1777 | simulator scratch; pycache prefixes (random names) | mode 700 for the run's own | row | 442 |
| masked `.pth` | `/dev/null` (writes "succeed", reads empty) | every Python | the mask | none | 383 |
| `.ngspice_history`, `.terminfo` | makeable | ngspice | nothing | row | 549 |
| `/foss/tools/pyopus/doc` | uid 1000 775 | nothing found | nothing | none | not stated |

### 2.11 Functions probed and their inputs

| Function | Inputs tried | Result |
|---|---|---|
| TIED `site_faults` (r2) | relative, empty, `/tmp`, makeable and link entries; PATH or PYTHONPATH unset; pin missing, extra, wrong, not JSON; without -S, without -I, without -B; command missing, `/etc/passwd`, a directory, none | 125 by name for each fault; no -B: no fault (L9); 127 / 126 / 126 / 127 |
| TIED `writable` | `/bin` (link to /usr/bin) | None; does not resolve (G1-3) |
| `pinned_list` | `/a/.../b`, `/-x`, `/+`, `/a/-/b`, `['/bin','/usr/bin']` | all accepted |
| `pinned_site` | masked `/etc/passwd`, a directory, an empty pth | accepted (G2-5) |
| `probe_faults` | exit 1 with a good line; -9; nothing; two lines; stderr; relative; writable; dict; str; `prefix ''`; `path []`; CRLF line; never ends | each named; dict/str "not a list of names"; `''`, `[]`, CRLF accepted; 120 s timeout per probe |
| `loader_faults` | TZ path, GLIBC_TUNABLES, LD_ORIGIN_PATH, LD_DEBUG_OUTPUT, MALLOC_TRACE, RESOLV_HOST_CONF, GETCONF_DIR | all pass (G2-3) |
| `inside.py check` with the plant | — | rc 0 in 2 s, "ENVIRONMENT: as pinned", no mark |
| `read_inits`, `init_pins`, `run` (point 13) | marker; same length; link to other bytes; no pin; null pin; kit added; link to the same bytes; own file with the same bytes; directory; missing; mode 0; FIFO | refused by name; refused; refused; refused; refused; refused; accepted; accepted; "was not read" ×3; **hangs** (my 20 s timeout) |
| `run` with decks (point 8) | `shell` in deck and in include; `codemodel`/`pre_osdi` of absent files; `source`; echo of a measured name; `echo fake = 5`; echo "fatal"; a file written in the run dir; one elsewhere | ran; silently accepted; run failed; "twice"; taken; failed; stray refused; not seen |
| `measures_of` | the log's "Stack = 0 bytes." | yields `stack` (G2-8) |
| `can_write` (spice, off POSIX) | break S11 | no test (G1-1) |
| `writer_of` (inside) | break X3 | no test of the resolved leg (G1-4) |

### 2.12 The loops, cases beside each rule

The script found **73** loops in test_env and test_sim; **37** are marked (their test differs from `before\`). All 37 are rows; for some, each member is given in the rows that follow.

| Loop (line) | Code's rule | Cases, member by member | Members with no case |
|---|---|---|---|
| env 513, 514 (OneCall, stand-ins) | the mask's `-v` per masked file | range over args to `--entrypoint`; each masked name (1) | — |
| env 803 (Tied site) | flags; relative; writable PATH/PP; writable site dir; .pth both ways; not JSON | other (not pinned), extra (not there), wrong bytes, "not json", rw PATH first/middle/last, rw PYTHONPATH first/middle, makeable PP last | **flags, relative, site dir** (G1-2) |
| env 966, 969 (BAD, GOODS) | not list; empty; non-str; not absolute; outside PATH_SAFE; empty part; `.`; `..`; twice | None, "/usr/bin", "/", ("/usr/bin",), [], ["usr/bin"], [""], ["/usr/bin","bin"], ":", " ", ";", "'", '"', "$", "`", "\\", "\n", "\t", "*", "/a/../b", "/..", [None], [3], "/usr/bin/", ["/"], "//", "//usr/bin", "/usr//bin", "/usr/./bin", "/.", twice adjacent, twice apart (32); GOODS "/a..b", "/a/.b", "/a/b.", ["/usr/bin","/bin"], "/A-Z_0+9.x", "/tmp", "/headless/.local/bin" (7); each as path and as pythonpath | other outside-PATH_SAFE characters (?, [, ~, #, &, \|, non-ASCII): whitelist, so no harm |
| env 1024 (pinned_site) | missing/not object; pth or masked missing or wrong kind; name not absolute, unsafe, empty part; hash short, upper, not hex, None; masked not pinned or not empty | None, [], "x", no pth, no masked, pth list, masked dict, "s/a.pth", "/s/a b.pth", "/s//a.pth", E[:63], E.upper(), "g"*64, None, masked not pinned, masked pinned H, masked [None] (17) | masked naming a non-.pth or a directory (G2-5) |
| env 1212 (InsideCheck main lines) | one FAIL line per fault | (['one','two'],['three'],1,…), ([],[],0,…) | — |
| env 1295 (settings) | PYTHONPATH unset/rw/makeable; NOUSERSITE; DONTWRITE; SAFEPATH; PYCACHEPREFIX | PYTHONPATH None; rw last, first, middle; rw/new; NOUSERSITE None; DONTWRITE None; SAFEPATH None; PYCACHEPREFIX rw | — |
| env 1317 (probe) | exit; one line; stderr; tuple; list of str | exit 1; exit 2; two ok lines; x + ok; stderr w; empty; (1,2); "not python"; None; 5; (5,…); ([5],…) | signal; never ends (I probed both: named, and 120 s) |
| env 1352, 1368, 1371 (relative) | relative whatever stands; four flags; -I and dont_write | nothing/directory/file/link/dangling/zip × first/middle/last (18); 4 flags; -I dont_write | — |
| env 1385, 1389, 1397 (loader) | 8 named; LD_LIBRARY_PATH entries | each of the 8 "/x.so"; all 8 ""; LD_PRELOAD " "; "/usr/lib:"; "lib:/usr/lib"; rw; rw/new | — |
| env 1425, 1433, 1440, 1446, 1447, 1451 (NoRelativeEntry) | the plant and three names; the mask; cwd × flags | apport_python_hook, msvcrt, _wmi; masked [1]; here/gone; here/link/gone × [-I], [], [-I,-S], [-s]; here/link | -E (I ran it: "" on the path, stated) |
| env 1508 (no euid) | both files | `(self.inside,)` only | **spice** (G1-1) |
| env 1588, 1591 (InsideMain) | main's faults | version 'u'; kit not in image; plus python not on path, tool not on path, no manifest outside the loop | — |
| sim 59 (measures) | float fails | "1.2.3", ".", "1..2" (with `else: fail`) | — |
| sim 174 (NAMED) | 7 + SPICE_/NGSPICE_ prefixes | the 7, SPICE_LIB_DIR, SPICE_SCRIPTS, SPICE_, NGSPICE_INPUT_DIR, NGSPICE_; each "" allowed | — |
| sim 474, 475, 485 (same length, missing) | deck and start-up compared by bytes | deck.spice and .spiceinit × byte 0 and -2; each removed | — |
| sim 508 (written_by) | words wrdata, write, wrs2p; bounds | 25 cases (lines 498–505, each listed in the test) | — |
| sim 537 (O_EXCL) | write_new, copy_new | both | — |
| sim 592, 595, 598, 604 (read_inits) | equal; differs; no pin; not there | good, longer, same, nopin, crlf, gone | link, FIFO, directory (I probed: G2 / stated) |
| sim 630 (every kit pinned) | each kit | `pins.items()` | — |
| sim 708 (image pins) | each kit | `kits.KITS` | — |

### 2.13 The changed printed lines

My script found **34** (`ana-out.txt` 123–156): 26 new or changed and 8 old ones gone. The report's old-beside-new list holds 3 changed and 7 new. The ones not listed are in G2-4.

### 2.14 The figures

My script found **71** figures in new README lines, number words included. The table in `work\ana-out.txt` lines 159–229 has **71 rows**; each stands elsewhere in my folder. Redone values:

| Value | README line | Redone |
|---|---|---|
| 11 entries | 358 | 11 (kits.json `path`) |
| 755 | 359, 370 | not redone for each entry (run 1 listed owners only) |
| 10 entries | 370 | 10 |
| 3 (exit) | 359, 373, 384 | 3 (break tests) |
| 125 | 386 | 125 (run 1) |
| 3.12, 4.9.14 | 375–376 | the masked file's name in kits.json |
| 256 (sha256) | 382, 417–418 | a name, not a quantity |
| 666 | 420, 445 | 666 (run 1, `.spiceinit`) |
| 777 | 446, 488 | 777 (`/headless`; `.klayout`) |
| 130 | 420, 444 | a line reference of the prose |
| 600 s | 441 | `run(timeout=600)` in code |
| 8 levels, 4 | 504–505, 544–545 | DEPTH 8 in code; "4" not redone |
| 1 (one link), 0 | 507, 395 | code |
| first, one, two, twice, once, three (words) | many | each read in its sentence; "two directories" (482) = 2 in run 1; "two `python3 -c`" (466) not redone; "only two programs" (471) not redone |

## 3. The fourteen points

1. **The property.** From `work\old` (run 0): a plant in the tree ran under `python3 -I -c pass` (mark from pid 22), with the relative entry on `sys.path -I`. From `work\a` (run 1): plants made before the start and during it, vanishing and not, in every cwd and link, `gates/run --hash`, `model/gate/check.py`, `#!`, `-m site`, `klayout -b -r` and the first process all left **no mark**. The `-vv` traces show 0 writable or relative places asked. Search paths are in 2.6. The venvs were not probed (G2-1).
2. **The mechanism.**
   - The image is pinned by digest. The mask's file reads empty; a write to it "succeeds" into `/dev/null`, and `umount` is refused.
   - pid 1 is `python3 -I -S -B`.
   - `kqcircuits` cannot be imported. klayout loses the relative name.
   - The `.pth` check reads bytes and compares hashes, so every `.pth` line form is covered by hash. Only `getsitepackages()` is read (stated at 531).
   - `writable` does not resolve (G1-3).
3. **Others' files.** 343 / 110 starts (2.8); nothing open and unnamed.
4. **inside check.** The relative entry is a fault whatever stands in cwd (18 cases plus my run). Probe cases are in 2.11; never-ending is 120 s. The check runs once before the first gate (README 303) and never after a parcel's process; a bare `env/run` runs it never.
5. **Variables.** Table 2.9; G2-3.
6. **Before the pin.** Under `env -i HOME=/headless`, the planted `uname` and `id` ran. Under the altered command env, `python3` too (G2-7). Docker's own environment could not be read from inside (pid 1 is closed). The README's "none" rests on a new container at each start, which it says (472).
7. **Lists and small things.**
   - `pinned_list` and `pinned_site` at odd values: 2.11, G2-5.
   - The entry has no pycache prefix, and `PYTHONPYCACHEPREFIX` is unset.
   - `magic --version` reads no rc; `magic -dnull -noconsole` reads both rc files (stated 452–457).
   - `klayout -v` and `-b -r` ran no autorun macro; netgen ran none.
   - `measures_of`: G2-8.
   - The table of programs started by name (not Python) was **not** made by my own script.
8. **Decks.** All run (2.11). `shell` ran from the deck and from an include, and `pre_osdi`/`codemodel` of absent files passed silently. All are stated at 521–524. Echo forms are stated at 526–530. The included files are the gates' files under `build/`, held by the gate's hash only (stated 524–525).
9. **Tests.**
   - Loops 73 / 37 (2.12).
   - The five old breaks (W1, W2, W3, W4, W6) were **all caught** by assertion.
   - Of the round's own (E3, E7, I2, S3, S11, S12), all were caught **but S11** (G1-1).
   - Of my own twelve, caught: N1, N2, N3, P1, P2, P3, X1. P2 gave a KeyError, then failed by assertion.
   - Of my own, passed: **R1, R2, R3** (G1-2), **X2** (G2-8) and **X3** (G1-4).
   - The unbroken copy: 88 OK, 1 skipped.
10. **Printed lines.** G2-4. No refusal test was run (not mine).
11. **Nothing else changed.** test_env (62), test_sim (50) and test_chain (4) were each run whole twice: all OK (test_env skipped 1, the Docker one), names and results identical, 0 differences. The control was profile gate "failing stub: a profile that gives the typical corner's chain delay at slow" (`fail_chain_at_typical`), by its registered command: exit 1, `steady()` equal to the kept run: **True**, last line "GATE A: NOT PASSED". It took 443 s at load 4.01 → 5.22.
12. **Text.**
    - README 479 is untrue (G2-1).
    - README 400–401's framing is incomplete (G2-3).
    - TIED's docstring is untrue (G1-3).
    - The test docstring at 774 ("member by member") holds less than its name (G1-2).
    - Figures are in 2.14.
13. **The start-up file.**
    - Old (run 0): the marker was taken by process 2, and the file was put back (sha 8f6ac2c3…).
    - New: refused by name, before the simulator, for each listed variant (2.11). The bytes compared are the bytes used (code; X2 untested).
    - The pin lives in the tree (G2-2). The FIFO at load hangs.
    - The stating words are at 446–448 and 439–441. What a gate prints on meeting one: nothing until something kills it. The simulator's 600 s bound does not cover the load or the copies, and I did not run a gate into one.
    - Table 2.10.
14. **Else.** G2-6 (the gf180 777 macros directory under `PDK_ROOT`; undocumented exit codes).

## 4. What was not checked, and what was run versus only read

**Not checked:**
- the venvs' search paths and site directories;
- the names behind the `-vv` counts;
- Docker's own environment for the login files;
- a full gate meeting a FIFO;
- whether ngspice's libgomp acts on `ACC_PROFLIB`;
- a programs-by-name table of my own;
- the 755 modes per entry;
- `tests/test_run.py` and the refusal tests (not mine).

**Run** (all on aibox through the start gate, one at a time):
- **Run 0** (`work\old`, the old tree, load about 6): the hole and the marker, shown in the old tree. This is the only run made from `work\old`.
- **Run 1** (`work\a`, booking B1408, 17:13:24–17:25:18 CET, load 3.5–5.6): the plants, traces, Pythons, writable places, TIED/list/probe/loader probes, login files, tools, decks and start-up variants.
- **Run 2** (`work\b`, booking B1412 09:25 → released 09:35:16; 17:25:44–17:33:53 CET, load 4.38 → 4.11): tests twice and the 23 breaks.
- **Run 3** (`work\b`, booking B1413 09:35 → released 09:43:32; 17:36:04–17:43:28 CET, load 4.01 → 5.22): the gate control.

**Only read:**
- G1-3's code;
- the empty `SPICE_` and `LD_LIBRARY_PATH` handling;
- the report's tables;
- the desktop scripts (`ana.py`, `starts.py`, `clauses.py`), which read files only.

## 5. Answer

After this round, no ordinary path I tried lets a parcel's process get its own code run by a later Python or program, or put a file in front of a kit's. With the mask no plant left a mark in any start, every search-path entry of the Pythons the tree starts is absolute and root's, and the start-up file is refused by its pin. It can still get there by these ways:
- by a deck's or included file's `.control shell` (the gate's own files, stated);
- by rewriting `env/kits.json`'s pin together with `/headless/.spiceinit`, or `sim/*.py`, between processes of one step, held only by `gates/run`'s tree comparison after the step (G2-2);
- by Pythons the mend does not reach: a `-E` start (user site and cwd, stated), KLayout's writable salt directories (stated), or the gf180 777 macros directory for a KLayout started with that technology (not stated, and not started by the tree);
- by a later login shell whose PATH puts `/headless/.local/bin` first (stated).

## 6. Times (`date`, desktop)

- Limits file finished: **09:06:59**.
- README first opened: **09:07:51**.
