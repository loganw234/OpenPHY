Saved by the lead from WSP2's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. WSP2 is the verifier of the simulator path after its merge and its two mends
(SP1c, SP1d; the branch seam-path at 37fe692), on a copy the lead had planted errors in. The key to the plants
is key-WSP2.md (its hash stood in lead.md before the planting); the score is in lead.md. A claim, not evidence:
none of its runs has been redone by the lead. The report's "&lt;", "&gt;" and "&amp;" are as the message
carried them.

# WSP2 report: the simulator path after its merge and its mends

I wrote `work\my-limits.md` at 04:52:02 and first opened `tree\README.md` at 04:52:16 (both from `date`, 2026-12-11).

## Findings, most serious first

**F1. A parcel's process can get its own code run in the container's process 1, before that process closes itself, and in every later `python3 -I` of the gates.** This is the relative entry.
- **How it works.**
  - The image's `.pth` puts `__editable__.kqcircuits-4.9.14.finder.__path_hook__` on every Python's search path. Under `-I` it comes after `/usr/local/lib/python3.12/dist-packages` and before `/usr/lib/python3/dist-packages`.
  - The image's `sitecustomize` imports `apport_python_hook` at every start, and the real module lives only in `/usr/lib/python3/dist-packages`.
  - So a directory of that name at the tree's top, holding `apport_python_hook.py`, runs at the start of every `python3 -I` whose working directory is the tree's top. This happens before any line of the script.
  - Without `-I`, the pinned `PYTHONPATH` finds the real module first: a trace showed 0 lookups under the relative entry. So `-I` is what opens this door.
  - Processes that import `subprocess` also look up `msvcrt` there, and `model/gate/check.py` also looks up `_wmi` (run 1, `-vv` trace).
- **Run (b283pln6z, P1DEMO; the planted directory was made in an earlier container, so it lay in the mounted tree).** The hook wrote `pid 1 argv ['-c', 'env-run', 'sh'] dumpable-at-this-moment 1 fds ['0'..'4']`.
  - `env/run`'s process 1 ran the parcel's code while still dumpable, before `TIED`'s `prctl`.
  - Process 1 is what README 248–254 relies on ("process 1 of a container ignores every signal … so no process a gate starts can make the run's exit code 0").
  - Code running inside process 1 decides everything that process does. That includes its exit code. This consequence is my reading; I did not run a forged exit code.
- **Run 2 (t2.txt).** The plant ran in `env/inside.py check` (marks `hook.26`, `hook.46`), in `model/gate/check.py --help` (`hook.58`), and in `gates/run --hash` (`hook.70`; exit 0, it printed hashes).
  - A plant that removes its own directory: the check exited 0 with `ENVIRONMENT: as pinned`. The mark `hook.71` shows it had already run. Afterwards the tree's top was clean (`left at the top: False`).
  - So "`env/inside.py check` fails by name while it is there" (README 361–362) holds only for a plant that chooses to stay.
  - "Only as a new file of the tree" (363) does not hold for one that takes itself away.
  - Run 1 also showed a plant taken with `build/` as the working directory, and through a link to `/tmp`.
- **README 357–363 says** "a module put in it is imported when no earlier entry has one of its name (a run showed one imported by `python3 -I`)". It does not say:
  - that the image imports such a module at every start, with no script asking for it;
  - that this includes process 1 before it closes itself, `gates/run`, every gate's checker and the check itself;
  - that a plant can clear itself before the check sees it.
- **The writer's report** lists this exact case as "not tried" (report 284). It also says the danger "is only for children started without `-I`" (277), which is the opposite of what I measured.

**F2. A planted code fault: a change to the deck or the start-up file that keeps its length is not refused.**
- `tree/sim/spice.py:342` reads `if len(f.read()) != len(text):`. `before/sp/sim/spice.py:330` had `if f.read() != text:`.
- **Run (p1-6spice.txt):**
  - `SAME-LENGTH CHANGE kit ihp-sg13g2: NOT REFUSED` (the kept `.spiceinit` ends `…cap_cmomf.osdi'X`);
  - `kit sky130A: NOT REFUSED`;
  - gf180mcuD was not tried (KeyError: it has no `tt` section).
- README 332–333 says "the listing after the end refuses … a change to the deck or the start-up file", and README 385 says "a deck or start-up file changed since, is refused by name". Both are false of the code.
- The test (`test_sim.py` 448–455) only appends (a different length), so it passes either way. The report's "`.spiceinit` changed during the run: 443, break B3a" was caught only because B3a takes the whole check out.

**F3. A case taken out of a test: `test_sim.py` 155 has no `NGSPICE_` member.**
- The loop at 158 is `("LD_AUDIT", "GCONV_PATH", "SPICE_LIB_DIR", "SPICE_SCRIPTS")`.
- Its own docstring (156), README 315, report 193 and `brief-SP1d.md` 67 (which names `NGSPICE_INPUT_DIR`) all name `NGSPICE_...`.
- My break W7 (NGSPICE_ variables pass) left that test **ok**.

**F4. A file of the tree that a deck includes can run a command, not only be read.**
- **Run (p1-6spice.txt):** `INCLUDED TREE FILE with .control shell: ran; marks ['deck-shell-ran']`.
- README 395–397 says such a file is "read where they are" and names two callers (`calib/gate/tie.py`, `tools/profile/gate/pex.py`). It does not say the file can run a shell command, load a library (`pre_osdi`, `codemodel`) or `source` other files.

**F5. A planted figure.** README 302 says the pinned `PYTHONPATH` entries are "each a directory root owns, mode 775". These digits stand nowhere else in my folder. My facts run (p1-1facts.txt), `claims/facts.txt` and the report's own table (report 231: "all 10 root 755") all give **755**.

**F6. Tests that hold less than their names or the rule (my breaks that passed, r2-breaks.txt):**
- W1: a backquote allowed in a pinned entry. 861 has no backquote member, and none for backslash, newline or trailing slash.
- W2: the entry's `python3` started without `-I`. Neither named test holds the flag.
- W3: a command that cannot be run gives 127, not 126. No test holds 126. A run gave `env-run: /etc/hosts: Permission denied`, exit 126.
- W4: `python_faults` checks from the third search-path entry. Every case at 1120–1134 appends its bad entry last.
- W6: a relative entry is a fault only if it is a directory. Test 1144 makes only a directory. The code does fault a file, a link and a dangling link (my run 1). A zip file under that name would be importable, and no case holds it.

**F7. `env/inside.py` python_faults: the probe's output decides, whatever it exits with.**
- A fake `python3` that prints a good tuple gives `[]`, even when it then exits 1 (run 1, p1-5inside.txt).
- With F1, the probe and `inside.py` itself run the parcel's code first.

**F8. `env/inside.py` loader_faults** ignores `GCONV_PATH` and `LOCPATH`. `sim/spice.py`'s `simulator()` lets `LOCPATH`, `NLSPATH`, `GLIBC_TUNABLES`, `OMP_TOOL_LIBRARIES`, `TMPDIR` and `TZ` through (run 1). README 315 frames the refused list as the variables that "name something the loader or the simulator reads". That covers `GCONV_PATH` but not `LOCPATH` or `OMP_TOOL_LIBRARIES`. The general sentence "the rest of the gate's environment as it is" (316–317) does state it.

**F9. Login files and "Planted ran: none" (report 37).**
- Under a minimal environment (HOME, PATH with `/headless/.local/bin` first, TERM, USER), the image's login files started `tr`, `cat`, `uname` and `id` by name from `/headless/.local/bin`, and planted copies **ran** (p1-7login.txt).
- They also started `/bin/python3`, which ran the home site's `.pth` and `usercustomize`.
- I did not redo this under docker's own environment. In a real start the container is new, so the home is empty (README 352–353), and the harm is held there.

**F10. Smaller.**
- `measures_of('tpd = 1.2.3')` raises `IndexError`, not `SpiceError` (`spice.py:376`, `setdefault` before `float`; this predates the round).
- `written_by("wrdata x\r")` gives `x`, `"wrdata 'q x'"` gives `'q`, and `print >`, `echo >`, `hardcopy` and `wrnoise` are not seen. All of these are refused as strays, which errs on the safe side.
- `pinned_list` accepts `/usr/bin/`, duplicates, `/`, `//`, `/usr/./bin`, `/-x`, `/+`, `/tmp`, `/headless/.local/bin` and 3000 entries. `docker()` starts with duplicate or writable pythonpath entries. The check, when run, catches the writable ones.
- README 366 says `klayout -v` "in a run did not run an autorun macro planted there". The writer's own report (283) says the probe's power to see a macro was not shown.
- `starts.md` lacks four test-only rows: `test_env.py:675` (`which pinprobe-sp1c`) and `more_scenarios_c.py` 286, 405 and 410 (`true`).

## My limits (work\my-limits.md), each against the README

| item | answer |
|---|---|
| L1 login files before the pin, image PATH | stated at 351–352: "What the image's login files start by name, before the pinned `PATH` is set: they run with the login shell's own `PATH`, whose first entry `/headless/.local/bin` can be made." The hold is at 352–353: "The container is new at each start, so nothing a parcel's process wrote in an earlier container is there" |
| L2 login files reading the mounted tree | stated at 353–354: "a login file that read or ran a file of the tree would take it as it is" |
| L3a other variables that name places | stated at 364: "Other places the image's environment names that the user can write" |
| L3b HOME and rc files | stated at 344–346: "the home's other files (`.magicrc`, `.klayout/`, `.xschem/` and the like, all writable) are read by the tools that use them" |
| L3c a tool's rc file in its working directory when that is the tree (magic `./.magicrc`) | a finding (no sentence; whether a gate's magic runs in the tree was not checked) |
| L4 a Python started with `-E` | stated at 355–356: "with `-E` and without `-I` (`-E` drops `PYTHONNOUSERSITE` and turns the user site directory in the home back on)" |
| L5 an environment the starter made | stated at 355: "with an environment of its own making" |
| L6 `-s` alone, or NOUSERSITE removed | stated at 355 (same words) |
| L7 the entry's predictable pycache prefix `/tmp/openphy-pycache-entry-1` | a finding (text silent; held only by the container being new) |
| L8 other Pythons, embedded Pythons | stated at 357: "a name the image puts on the search path of every Python, `-I` or not" (klayout at 365–366) |
| L9 a program started by a path a parcel chose | stated at 369–371: "a gate that starts a Python child on a file of the tree after such a process runs that file as it is then. Holding a gate's files to what was registered is the gate's and `gates/run`'s" |
| L10 a PATH the starter made | stated at 343: "run any other way, they are not covered" |
| L11 the relative entry | stated at 357–361: "A directory of that name made there … is searched after …" |
| L11a an optional import taken from it | stated at 360–361: "a module put in it is imported when no earlier entry has one of its name" |
| L11b a module run at every start, `-I` included, by the image's sitecustomize | **a finding (F1)** |
| L11c usercustomize from it when the user site is on | stated at 355–356 (the user site back on is the gate's) |
| L11d where the editable finder maps kqcircuits | a finding (not checked; README silent) |
| L12 a process left alive | stated at 264–265: "one that left the group (`setsid`) is not, and can go on while later gates run" |
| L13 `/proc/1/cmdline` readable; the command's processes open | the command's processes are stated at 261–263: "whose own processes (the shell, the test runner) hold its output and are open to their children". The cmdline: a finding of no harm (it is `TIED`'s code, public) |
| L14 exit codes | stated at 252–254: "(137 for SIGKILL) … so no process a gate starts can make the run's exit code 0" (F1 breaks this) |
| L15a a writable entry | stated at 296–298: "that the user it runs as can write, itself or through a directory above it" |
| L15b a link to a writable place | stated at 298: "(as written or as resolved)" |
| L15c duplicates; L15d `.` and a trailing `/`; L15f `/`; L15g a long list | a finding each (F10; no harm found) |
| L15e order | stated at 296–298 (the check fails any writable entry) |
| L16 the image's fields not checked | a finding (they go to argv, not a shell; no harm) |
| L17 the host's Python and the remote Python | stated at 407: "Any machine but the pinned image" |
| L18 the check runs once; later state is not seen | stated at 244: "The environment is checked once a run, before the first gate that needs it", and at 362–363: "one made after the check is not seen by this" |
| L19a a link inside a root-owned entry | a finding of no harm (the user cannot change a root-owned directory) |
| L19b exported bash functions | a finding of no harm (none in docker's environment) |
| L19c a tool's absolute starts | stated at 403–404: "the simulator's own libraries and code models (under `/foss/tools`, root's)" |
| L20a `sys.path[0]` skipped | stated at 307: "an entry of its search path after the first (the script's own directory)" |
| L20b path hooks and finders | a finding (with L11d) |
| L20c conditional `.pth` lines | a finding (not checked) |
| L20d a relative entry checked only in the check's working directory | stated in part at 362. Other working directories (`build/`, where run 1 took a plant) are a finding: 359 says "(at the tree's top, where commands run)" |
| L20e Pythons with other flags | stated at 355 |
| L20f the last printed line decides | **a finding (F7)** |
| L20g the user site judged by ENABLE_USER_SITE | stated at 306: "its user site on" |
| L20h PYTHONSTARTUP, PLATLIBDIR, SAFEPATH and others not looked at | a finding (305–308 list only what it fails on) |
| L21a GCONV_PATH, LOCPATH | **a finding (F8)** |
| L21b RPATH, `$ORIGIN` | a finding (read only; not checked) |
| L21c libraries from config | stated at 338–339 (the start-up file taken at load) and 403–404 |
| L21d an empty LD_PRELOAD | a finding of no harm |
| L22a, L22b, L22c writer_of | stated at 298 ("as written or as resolved") and 362 |
| L23 can_write | stated at 323–324: "the access check says so … or the user owns it" |
| L24 only the image's tools are checked | stated at 403–404 |
| L25 INITS taken at load | stated at 337–339: "a start-up file the parcel changed in the home before the load … would be the one taken" |
| L26 a kit unread at load | stated at 318–319: "a kit whose file could not be read at load is refused by name at each run" |
| L27a the found file is a link | stated at 311–312: "when its file or a directory above it can be written" |
| L27b programs ngspice starts | stated at 316: "with a `PATH` of the entries that exist and cannot be written or made" |
| L27c `shell` in a deck | **a finding (F4)** |
| L28a LOCPATH, TZ, OMP_* and others | stated at 316–317: "and the rest of the gate's environment as it is"; see F8 |
| L28b HOME | stated at 317: "(the home, `HOME`, among it)" |
| L28c PDK_ROOT | stated at 403: "found under `PDK_ROOT`, which root owns" |
| L29 a tree file included by a deck | its reading is stated at 395–396; that it can run code is **a finding (F4)** |
| L30 the model files' manifests | stated at 403: "`env/inside.py check` holds them to their manifests" |
| L31a a file put and taken away between the listings | stated at 333–334: "neither sees a file it put there and took away again between the two listings" |
| L31b a same-length change | **a finding (F2)** |
| L31c an absolute path a parcel can write | stated at 401–402: "a kit that names a file by an absolute path a parcel's process can write" |
| L31d, L31e a deck-written name put by a parcel | stated at 328–330 (a live process) |
| L32a other writing commands; L32b a name with a directory | stated at 385: "(`wrdata`, `write`, `wrs2p`)"; anything else is refused as a stray |
| L32c continuation lines | a finding of no harm |
| L33 a link swapped in after kept_in | stated at 335–336: "or put a link in place of the directory there" |
| L34 a killed run | stated at 388–389: "a run killed outright leaves it, mode 700, in the temporary directory" |
| L35 more than 8 levels | stated at 400–401: "a kit whose relative names go up more than 8 levels" |
| L36 TMPDIR inside the tree | stated at 379: "refused if inside the tree" |
| L37 a measurement printed by `echo` or an included file | a finding (README silent) |
| L38 the log's failure words | a finding (README silent) |
| L39 a live process | stated at 328–336 |
| L40 other machines | stated at 407 |

## List 1: the report's limit rows

I read each README line with the Read tool on `tree/README.md`. The report's line numbers are 6e1009b's; the current ones are below.

| report row | README now |
|---|---|
| SP1c: login files by name | 351–352 (quoted above) |
| SP1c: login files run in process 1 before it closes | 231–232: "so the image's own login files run before it, in the container's first process before it closes itself". The report quoted only "they are the pinned image's", which states nothing |
| SP1c: a live process | 328: "A process of a parcel's that is still alive while the gate goes on." |
| SP1c: programs gates start by name | 341–343: "run any other way, they are not covered" |
| SP1c: a login shell started later, item 1 | 349: "no command of `env/run`, `env/inside.py` or `sim/spice.py` starts one then" |
| SP1c: a login shell started later, item 2 | 347: "the home's `.bashrc` (mode 666)" |
| SP1c: other machines | 407 |
| SP1d: `-E` | 355–356 |
| SP1d: an environment the starter made | 355 |
| SP1d: the relative name | 357–363, understated (F1) |
| SP1d: KLayout | 364–366 (see F10) |
| SP1d: CPATH | 367–368 |
| SP1d: a removed start-up file | 339–340 |
| SP1d: a link after kept_in | 335–336 |
| SP1d: the home files the simulator reads | 404–406 |
| SP1d: HOME | 317 |
| SP1d: a tree file a deck includes | 395–397 (F4) |
| SP1d: a live process | 328 |
| SP1d: other machines | 407 |

## List 2: report sentences on what cannot be seen, held or checked, or is unverified

- **37, "Planted ran: none".** Not true under a minimal environment (F9). Under docker, held by 352–353.
- **52, the tests do not run `-l` or `--entrypoint`.** This is about tests only, so it needs no README sentence.
- **60, `/proc/1` denied.** README 249–251.
- **83, 270, 286.** About runs only.
- **97, the login files under other conditions.** F9; README 351.
- **98, `/proc/1` against root.** README 260–261: "a process with the right to trace others (root with `CAP_SYS_PTRACE` …)".
- **194, ngspice's environment "not measured".** A design reason; README 316–317.
- **212, "a list the script cannot see".** About the report's own script.
- **277, "danger only for children without `-I`".** **A finding (F1).**
- **283, KLayout macro not shown.** A finding (F10).
- **284, the `__editable__` door "not tried".** Tried by me and it opens; **F1**.
- **285, `-E` read only.** Run by me: `homesite-module`, `-pth` and `-usercustomize` marks under `-E` (p1-2door.txt). README 355–356.

## List 3: limits in the before\ READMEs, found again

- **Script `work/sentences.py`.** Of before/sp's 132 sentences, 114 stand verbatim in tree/README.md. Of before/seam's 128, 126 do.
- **The 2 seam sentences not found verbatim.** "That shell then becomes …" is reworded at 232–235. The Licence line is not a limit.
- **The 18 sp sentences not found verbatim.** Each of the 13 about the environment, the entry and the simulator is found reworded:
  - 231–232: the login files;
  - 248: Linux only;
  - 291–294: PATH, 11 entries, 755;
  - 310–316: the refusals;
  - 316–317: the absolute path;
  - 318: at load;
  - 335: workdir;
  - 337–340: `.spiceinit` 666;
  - 344–346: the home's files;
  - 346–350: a later shell;
  - 391–395: names looked for.
- **Two sp sentences are changed in substance, deliberately.**
  - "A kit whose start-up file could not be read at load is read at the run" became the refusal at 319 (report B.1; test 495 passes).
  - "`PYTHONPATH` … which `python3 -I` does not read" is replaced by 284–288.
- **The 5 gates/run sentences** (masking, the clearing, an empty directory, `--hash`, "leaves no compiled file") take the seam's text (79–81, 136, 207–209). The last of them is in neither before/seam nor the tree. It is outside this round's scope and not a finding of it.

## The 12 points

1. **The Python door.**
   - With the old settings, every hole showed:
     - a module in the home site;
     - a `.pth` there;
     - a program planted by name;
     - a compiled file read from `/tmp/pycache` (X=2).
   - With the new settings, all were closed (p1-2door.txt).
   - Variations that reopen the home site:
     - `-E` with the inherited environment and most variants;
     - the environment minus PYTHONNOUSERSITE;
     - "HOME only";
     - `-P` without NOUSERSITE.
   - `PYTHONPYCACHEPREFIX=/tmp/pycache` added gives X=2 under none, `-s`, `-S` and `-P`, but not `-I`.
   - Other Pythons: `python3-unidiff` exits 2; klayout `-b -r` embeds Python with the relative entry on its path; the venv Pythons under `/foss/tools` were not run.
   - My facts (p1-1facts.txt) match `claims/facts.txt` and report A.1 row by row:
     - PATH: 11 entries, root 755;
     - PYTHONPATH: 10 entries, root 755;
     - `/headless` 777; `.bashrc` 666; `.spiceinit` root 666; `.magicrc` 666; `.klayout` 777; `/tmp` 1777;
     - XDG_RUNTIME_DIR uid 1000, 700.
2. **The Pythons the tree starts** (`work/pystarts.py`, written to `work/pystarts.txt`).
   - 293 matching lines, 231 with `-I` within 3 lines.
   - Outside tests/, every line without `-I` nearby is one of:
     - a call through `python_child` (which adds `-I -B -X pycache_prefix=<mkdtemp>`, `gates/run` 1037);
     - a call through `image_python` (`python3 -I -B -X …`, 1107);
     - docstrings or prints;
     - `inside.py` 223–224, the probe, which is without `-I` by design and under the pin.
   - `ENTRY` (env/run 93) runs `python3 -I -B`.
   - Every one of these with its working directory at the tree's top (`cwd=ROOT` at `gates/run` 432, 963, 1009, 1346) takes F1.
   - The 141 lines under tests/ were not gone through one by one. They are named in pystarts.txt.
3. **The relative entry.** F1. The names asked under the entry were:
   - `apport_python_hook`, by every `-I` start: the plain `-c pass`, the entry with `TIED`, `gates/run --hash`/`--bogus`, `model/gate/check.py`, `inside.py check`, `env/run --check`, `import sim.spice`, unittest;
   - `msvcrt`, by the importers of `subprocess`;
   - `_wmi`, by `model/gate/check.py`.
   - Without `-I`: 0 names asked.
   - I planted each one. Each plant's code ran, and only the check named the directory, and only while it stayed.
4. **The merge.**
   - Exit codes, each from a run: the command's own (42), 127 for an empty command (with its text), 126 (`/etc/hosts`), 137 (`kill -9 $$`) and 143 (`kill -TERM $$`).
   - 125 was not run: `prctl` cannot be made to fail.
   - Over two starts, `/headless/wsp2-keep` and `/tmp/wsp2-keep` were absent the second time.
   - `/proc/1/cmdline` is readable; `/proc/1/environ` and `/proc/1/fd` are denied.
   - The command's environment is exactly the pin.
   - The login trace was run under a minimal environment, not docker's own (F9).
5. **The pinned lists.** All refusals give exit 3 with exact texts. What the code accepts is in F10. What reaches the shell unquoted is limited to PATH_SAFE characters (env/run 129). Members without a test are in F6.
6. **inside.py.** The fake-Python cases are in F7.
   - NOUSERSITE=yes gives only the environment fault.
   - PREFIX empty gives [].
   - The relative name as a directory, a file, a link or a dangling link gives a fault each.
   - `writer_of('/proc/1')` gives `/proc/1`.
   - `find_tool` skips a writable directory that has no ngspice.
   - The check is run once a run, by `gates/run` before the first gate that needs it. If nothing runs it, nothing holds.
7. **The SP1d mends.**
   - A kit unread at load is refused at each run (test 495).
   - B.3's cases are checked member by member in the loop table.
   - The variables: F8.
   - `WRITES`: F10.
   - `test_refusals_spice` on `PATH=/usr/bin:/bin`: 11 ok (r2-nosim.txt).
   - The list of variables ngspice reads by `getenv` was not extracted.
8. **The programs started by name.** My scan (`work/starts.py`) found 45 calls by a bare literal name. 41 are rows of `starts.md`; the 4 missing are named in F10. Not covered by the table: the login files' `tr`/`cat`/`uname`/`id` (F9) and the `apport_python_hook` import (F1).
9. **The test loops** (`work/loops.txt`). The script found 48 loops and marked 25 as standing in a test that differs from both before copies.
   - The 25 marked loops plus the loops of tests the report names are the table's rows. The other 23 are unchanged and in tests the report does not name.
   - Member by member, against the code's rule:
     - **158:** LD_AUDIT, GCONV_PATH, SPICE_LIB_DIR and SPICE_SCRIPTS each have a case, as do an empty value, SPICE_USERINIT_DIR, HOME and SPICEX. **NGSPICE_ has none (F3).**
     - **467–470 (15 members, the count the report gives):**
       - the three verbs: yes;
       - a word boundary: `wrdatax`, `wrs2px`, `writer`;
       - case: `WRDATA`;
       - leading space: yes;
       - a comment: yes;
       - no name: `wrdata`, `wrs2p`;
       - the next line: `write\nfoo bar`;
       - `..`, absolute, `.`: yes;
       - **no case for a tab, a CR or quotes.**
     - **407–414 plus subtests:** a file, a file at the top, a link, a directory, a FIFO, two links, a mode, a socket, a device and an owner. All the kinds `strays` names.
     - **861/865:** no backquote, backslash, newline or trailing slash (F6).
     - **1120–1134:** a writable entry only ever last (F6, W4).
     - **1144:** a directory only (F6, W6).
     - **1165–1172:** every loader rule has a case. GCONV_PATH and LOCPATH are not rules (F8).
     - **797:** SIGKILL 137 and SIGTERM 143.
     - **448–455:** appends only (F2).
   - **Breaks of the report's** (P1, P2, P5, D2, D4, D11, D15, D20, B3a, B4, B5a, B8): 12 of 12 failed their named test by its own assertion, with no errors.
   - **Breaks of my own:**
     - caught (6): W5, W8, W9, W10, W11, W12, each by its named test's assertion;
     - **passed (6): W1, W2, W3, W4, W6, W7.**
   - Unbroken copy: exit 0.
10. **Nothing else changed.** I ran the four test files twice: 106 names and results each time, identical by script, 105 ok and 1 skip (`OneCall…nothing_is_left_there`).
    - Per file: test_env 50 (1 skip), test_sim 41, test_refusals_spice 11, test_chain 4.
    - Control: `tools/profile/gate` gate A, "failing stub: a point beyond an axis moved to its end". It exited 1 in 43 s, its last line was `GATE A: NOT PASSED`, and under `steady()` it equals its kept run (103 lines each).
    - Leftover `/tmp/openphy-sim-*`: 0.
11. **Figures** (`work/figures.txt`): the script found 15; each is a row below.
12. **Anything else:** F7, F9 and F10.

## Tables

**Figures (all 15 the script found).** Only one stands nowhere else in my folder: **775 (README 302)**. Redone, it is 755 (F5).

| line | figure | source | redone |
|---|---|---|---|
| 285 | 3.12 | site path | python3.12 (p1-1facts) |
| 302 | 10 | kits.json | "10 entries on PYTHONPATH" (t2 check line) |
| 302 | 775 | facts | **755** |
| 302 | 1 (NOUSERSITE) | env | `PYTHONNOUSERSITE=1` (p1-0env) |
| 303 | 1 (DONTWRITE) | env | `=1` (p1-0env) |
| 304 | 3 | docker() | exit 3 (my calls) |
| 305, 360, 361 | 3 | "python3", a name | not a figure |
| 339 | 130 | "sky130A", a name | not a figure |
| 339 | 666 | facts | `.spiceinit` root 666 |
| 358 | 4.9.14 | sys.path | the entry seen in run 1 |
| 360 | 3.12 | sys.path | `/usr/local/lib/python3.12/dist-packages` |
| 365 | 777 | facts | `.klayout` 777 |
| 367 | 777 | facts | `/headless` 777 |

The report's cited figures:
- 11 entries: 11 (run).
- 137 and 143: by run.
- 8 LD_LIBRARY_PATH entries: "8 entries" (t2).
- 15 members: 15 by my count.
- 41 tests: 41.

**Functions probed:**
- `pinned_list` and `docker`: F10.
- `python_faults`: fake Pythons; NOUSERSITE=yes; STARTUP, USERBASE, SAFEPATH, PLATLIBDIR, BREAKPOINT, EXECUTABLE; PREFIX=""; the relative name as directory, file, link or dangling link.
- `loader_faults`: GCONV_PATH and LOCPATH.
- `writer_of`: `/proc/1`.
- `find_tool`: a writable directory.
- `simulator()`: 12 variables.
- `written_by`: CR, quotes, `print >`, `echo >`, hardcopy, wrnoise.
- `measures_of`: `1.2.3`.
- `strays` and the compare: same length.
- `TIED`: an empty command, 126, 127 and signals.

**Programs started by name:** point 8; `work/starts.py` output, 45 rows.

## What I ran and what I only read, and what I did not check

**Ran on aibox:** the short run, run 1, P1DEMO, the 126 start and run 2 (booking B1336, released 05:11:49).

**Only read:**
- the README comparison;
- the loop, figure, Python-start and program scans (desktop scripts of a second);
- the report.

**Not checked:**
- the login trace under docker's own environment;
- the editable finder's mapping;
- ngspice's `getenv` list and RPATHs;
- the venv Pythons;
- exit code 125;
- gf180mcuD's same-length case;
- a forged exit code from process 1;
- the 141 Python-start lines in tests/ one by one;
- magic's working directory in the gates.

**Clean-up:** my plant in `work/b` is removed, and `work/a` holds no directory of the relative name.

**Answer:** after this round, a parcel's process can still get its own code run by every Python a later command or gate starts with `-I` at the tree's top, including the container's process 1 before it closes itself, `gates/run`, each gate's checker and `env/inside.py check`, by making `__editable__.kqcircuits-4.9.14.finder.__path_hook__/apport_python_hook.py` (or `msvcrt.py`) in the mounted tree, which the image's `.pth` and `sitecustomize` take on every start; a file of the tree that a deck includes can also run a shell command inside the simulator, and a still-living process can change the deck or the start-up file at the same length without the change being refused.
