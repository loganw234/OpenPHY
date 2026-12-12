Saved by the lead from WOC7's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. WOC7 is the verifier of the one command (gates/run, tests/test_run.py
and the top README) after its seventh round (OC7, merged into the seam at a0c5959), reading a copy the
lead had planted four errors in (key-WOC7.md, hashed in the ledger before planting; the score is in
lead.md). A claim to be checked, not evidence by itself. The report's "&lt;", "&gt;" and "&amp;" are as
the message carried them.

# WOC7 report: the one command after its seventh round

Times are from `date` on the desktop (-0700). I finished my list of limits (`work\my-limits.md`) at **05:26:50**. I first opened `tree\README.md` (its diff against `before\`) at **05:27:07**, and opened the report's table of limits after that. All runs were on aibox through the start gate, as `WOC7`. `tree\` was not changed.

## Findings, most serious first

**1. A `.gitignore` that holds a byte that is not UTF-8 still ends the command in a traceback (claim 1 is only half mended).** Shown by run 2.
- In `gates/run` line 189, `ignore_rules` → `read_text` raises `UnicodeDecodeError`. That is not `Named`.
- `tree_unchanged` (1580–1584) catches only `Named`.
- Two of its callers are under no `guard`: main line 1820 (after the start's checks) and `run_tests` (main line 1822).
- What happened in run 2:
  - The budget's child appended `# \xff` to `.gitignore`. The run printed a traceback ending `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 172`, exit 1, and no FAIL line.
  - The lead's tests did the same. Again a traceback, exit 1.
- Where the code is guarded, the FAIL's words are untrue. With the byte there from the start, the run printed `FAIL  the tree's list could not be checked: an entry is missing or has the wrong shape (UnicodeDecodeError ...)`. Nothing is missing or misshapen; the file is not UTF-8. The same words come after a gate's own tests, a gate's step and the end, which are guarded.
- The round's test (`test_a_listing_that_fails_after_the_first_clearing...`) holds only the `Named` path, at the first listing:
  - my break M3 (catch only `Named` at 1805) passed it;
  - my break M1 (the run goes on after a failed listing) passed it too.

**2. A `*.ending` rule drops the dot, so the listing hides every file whose name ends in the ending's letters.** Shown by run 2.
- `gates/run` line 197 is `suffixes.add(ending.group(1))`. That group is `pyc`, `raw`, `log`; before the round it was `line[1:]`, which is `.pyc`.
- Run 2 (A1) showed all of these HIDDEN: `sim/catalog`, `docs/backlog`, `rtl/zz_verilog`, `sim/draw`, `spec/zzpyc`, `sim/log`, `sim/raw`, `sim/pyc`.
- Whole runs:
  - An unowned CRLF `zz_unowned/backlog` gave exit 3, no FAIL, and `ok    at the end of the run: 413 files, each with its owner ...`.
  - The budget's child wrote `spec/backlog` mid-run: exit 3, no FAIL.
- This contradicts the README:
  - 246: "`*.ending` leaves out a file of that ending anywhere";
  - 245–246: "a file can hide under these names and no others";
  - 254: "a file whose name ends `.pyc`, `.raw` or `.log`, anywhere".
- It also contradicts the `ignore_rules` docstring: "never more than the rule's own pattern says".
- No test holds it. My break O7 (the dot put back) passed `test_every_listing_is_the_walk...`. Every hidden case in that test (`tests/zz.raw`, `sim/zz.log`, `sim/zz.pyc`, `sim/a.zz`) has the dot, and no case has the letters without it.
- Today's tree has no such name (a Python scan of `tree\` found none), so it is right today and wrong beside it.

**3. README line 218 says the tests end a child after "450 s". The code says 300.**
- `tests/test_run.py` 26 and `tests/test_env.py` 28 both have `CHILD_LIMIT = 300`. `before\README.md` said 300 s.
- 450 stands nowhere else in my folder. It is the one figure my script found standing nowhere else, and the report's table of figures does not list it.

**4. A stated limit was taken out: "two names that differ only in case, on a file system that does not tell them apart, are not looked for".**
- It stood at `before\README.md` 242. At `tree\README.md` 268 it is replaced by "The directories of fetched files are walked for R1 and neither searched nor cleared otherwise." That sentence duplicates 133.
- Nothing in `gates/run` looks for names that differ only in case (a Python search for `casefold`/`lower()`/"case": the only hit is line 336, the binary-ending check). So the limit is still true and no longer stated.
- The report's K27 says it is "stated, 268". My script found no "differ only in case" in the README.

**5. Leading white space is stripped from a rule, so a rule hides what its own pattern does not.**
- Line 190 is `line.strip()`. In run 2 (A2), `' *.py'`, `'\t*.md'`, `'\xa0*.py'` and `'*.py\x0c'` were all accepted as `*.py`/`*.md`.
- `' *.py'` hid 114 of the 114 `.py` files. A whole run with `' *.py'` in `.gitignore` and an unowned CRLF `zz_unowned.py` gave exit 3, no FAIL, "299 files, each with its owner".
- git reads `' *.py'` as a pattern that begins with a space.
- The README (242–246) says only the three shapes are read and any other is a FAIL by name. The docstring says "never more than the rule's own pattern says". Not stated.

**6. A case the report claims is not in the test.** Report line 118 lists `sim/__pycache__/zz.py` among the "hidden" cases of `test_every_listing_is_the_walk...`. The test's `hidden` tuple (`tests/test_run.py` 3332–3333) has eight members, and that one is not among them. The report says nine.

**7. Nothing holds the listing's pass-over of a top-level `.git` file.** My break O3 (lines 293–294 removed, so a top-level `.git` file is listed) passed both `test_every_listing...` and `test_a_git_below_the_top...`. The README (247) and the `walked_files` docstring state it.

**8. A `.git` at the top of any kind is passed over unnamed, and a process can make one mid-run.**
- Run 2 (A4): a top `.git` as a link to `/tmp`, as a FIFO, or as an empty directory all gave "R1 passed".
- Run 2 (W): the budget's child made `.git/zz.py` (CRLF) at the top. The run gave exit 3 with no FAIL.
- README 247 says "`.git` at the tree's top (a directory, or a worktree's file)". A link, FIFO, socket or device named `.git` at the top is also passed over by R1 (1190–1192) and by the walk. That part is unstated. A minor finding.

**9. A `.gitignore` changed by a process mid-run.** All shown in run 2 (A3, W).
- A rule added: the run names only ".gitignore was changed". The files the new rule hides are never named and are left out of the end's checks: with `' *.py'` the end said "299 files" against 413.
- A rule of another shape, or the file made a link or a directory: one FAIL, "the tree's files could not all be read again". That step's other changes are not named one by one.
- None of this is in the README. README 242–243 speaks only of the first listing ("nothing of the tree is listed"). Minor; the run fails in every case except the traceback of finding 1.

**10. A registry key given twice is never seen.** `json.loads` keeps the last value. With a first `"gate": "nowhere/at/all/"` followed by the real one, `registry_faults` gave `[]` (run 2, B1). Unstated; minor.

**11. A wrong-shaped registry field outside R3's fields gives a FAIL that names neither the gate nor the entry.** Run 2: `FAIL  registry could not be checked: an entry is missing or has the wrong shape (TypeError: can only concatenate str (not "list") to str)`. Not a traceback. This is older than the round. README 68's promise ("each fault a FAIL line naming the gate and the entry") is about R3 only.

**12. Minor text.**
- README 56 and 247 and the `walked_files` docstring say the top `.git` is "a directory, or a worktree's file"; the code passes over any kind (finding 8).
- The comparison of the tree's bytes takes in neither a file's mode nor an empty directory. README 213 says so only of the hash. This is older than the round.

## My limits against the README

From `work\my-limits.md`. Each README line was found by a whitespace-folding Python script (`work\findq.py`).

| # | Limit (from the code) | How it ended |
|---|---|---|
| L1 | top `.git` directory never walked | stated at 247: "`.git` at the tree's top (a directory, or a worktree's file)" |
| L2 | top `.git` file passed over | stated at 247 (same words) |
| L3 | top `.git` as a link/FIFO/socket/device passed over by R1 and the walk | a finding (8) |
| L4 | a top `.git` made mid-run is hidden | stated at 245–247: "a file can hide under these names ... `.git` at the tree's top" |
| L5 | `__pycache__` anywhere; not cleared in fetched dirs | stated at 248–249: "`__pycache__`, a directory of that name anywhere ... the clearing removes every one outside the fetched directories before each step" |
| L6 | top `.ledger/` and top `build/` | stated at 250–251: "`.ledger/` at the top"; "`build/` at the top (`/build/`)" |
| L7 | `build/` out of the comparison | stated at 251–252: "the comparison of the tree's bytes leaves out `build/` at the top too, and only it" |
| L8 | `*.ending` hides names ending in the letters, dot dropped | a finding (2) |
| L9 | `x.pyc`/`x.raw`/`x.log` anywhere | stated at 254: "a file whose name ends `.pyc`, `.raw` or `.log`, anywhere" |
| L10 | leading white space stripped (`' *.py'` hides all `.py`) | a finding (5) |
| L11 | `' #x'` read as a comment (lists more) | a finding (minor; hides nothing) |
| L12 | a BOM or `\u2028` in front of a name rule becomes another name (lists more) | a finding (minor; hides nothing) |
| L13 | a rule added mid-run hides files; only `.gitignore` is named | a finding (9) |
| L14 | a rule added mid-run hides parts of the tree from the end's checks | a finding (9) |
| L15 | `.gitignore` removed mid-run | not a limit: named "removed", and what it hid named "added" (run 2) |
| L16 | `.gitignore` made a link/dir/FIFO mid-run: changes not named one by one | a finding (9) |
| L17 | `.gitignore` not UTF-8: traceback after the start's checks or the lead's tests; untrue words elsewhere | a finding (1) |
| L18 | a rule of another shape mid-run | a finding (9) |
| L19 | CR line ends | not a limit (read as LF; run 2) |
| L20 | only the top `.gitignore` is read | stated at 231–233: "no ignore rule but the top `.gitignore`'s is obeyed (not a `.gitignore` below the top ... nor `.git/info/exclude`, nor a user's `core.excludesFile`)" |
| L21 | `name/` at the top only | stated at 244–245: "leave out a directory of that name at the tree's top only, never below it" |
| L22 | a directory named `x.log` is walked | stated at 246: "leaves out a file of that ending" |
| L23 | empty directory not compared | a finding (12; older than the round) |
| L24 | mode not compared | a finding (12; older than the round) |
| L25 | written and removed within a step | stated at 179: "a file changed and changed back within one step" |
| L26 | a link made by a step: one "could not all be read" FAIL, or unlisted until the next clearing | stated at 209: "R1 or the third way refuses that is written after a clearing, before the process that would meet it starts, is not seen" |
| L27 | a hard link made by a step | stated at 209 (same words) |
| L28 | `.GIT` and `.Git` are ordinary names; case is not looked for | a finding (4) |
| L29 | a file git tracks that the rules hide is not listed | stated at 233–234: "a file git tracks that the top `.gitignore`'s rules leave out is not listed" |
| R1 | a gate that does not exist: its commands are not looked at | stated at 66–68 only as what IS done; a finding (minor: R3's text does not say a missing gate's entries go unchecked) |
| R2 | an argument not taken for a file | stated at 264–266: "A command argument that holds no `/` or `\` and has no ending ... is not taken for a file and is not checked" |
| R3 | a key given twice | a finding (10) |
| R4–R10 | other fields later; non-strings never reach `path_in_tree`; EACCES; `\udc80`; colons; white space | not limits: each gives a fault by name (run 2, B1: 0 crashes) |
| C1–C3 | R1 on a `.git` below the top; the top `.git`; writes between clearings | C1: what IS done (56–58); C2: L1–L3; C3: stated at 209 |
| M1 | listing guard's exception types | a finding (1) |
| M2, M3 | unguarded comparison at 1820 and in `run_tests` | a finding (1) |
| M4 | if `note_the_tree` fails, no later comparison | a finding (minor; the run has failed already) |
| M5 | written and removed by the start's children | stated at 179 |
| E1 | 10 s only where groups hold | stated at 219–222: "Where process groups hold (Linux, Python 3.11 or later) ... elsewhere the gate's output is read to its end with no limit, so such a process holds the run" |
| E2 | last 40 lines | stated at 227–228: "only its last 40 lines are shown (behind `    | `)" |
| E3 | gate lines unmarked | stated at 283–284: "So any line before the last may be a gate's, whatever it says." |
| E4 | children's plain opens | stated at 158–161: "the processes it starts ... open files of the tree with plain opens, guarded only by the clearing just before their step" |

## Table 1: the report's K1–K41

The quoted words were looked for by script. Every line was found, except K27.

| K | Limit from the code | README line and words |
|---|---|---|
| K1 | no `--controls`, no control | 197 "A run without `--controls` runs no control, and can pass." |
| K2 | missing work | 198 "work is not there yet is not run: a note says so, and the run can still pass." |
| K3 | registry and `gates/run` unhashed | 199 "(`gates/parcels.json`) and `gates/run` itself are under no hash" |
| K4 | only verdict and exit code | 200 "only its verdict and exit" |
| K5 | R6 masks | 201 "A difference in a kept run that R6 masks" |
| K6a, K6b | changed and changed back; changed within a step | 203 "file changed and changed back between two of those is not seen"; 204 "is taken and before the gate's process reads it, and put back after" |
| K7 | no prefix for children's children | 204 "What a Python process the command" (does not start itself runs without the prefix) |
| K8 | R1 kinds after a clearing | 209 "R1 or the third way refuses that is written after a clearing" |
| K9 | leftovers | 210 "nor is a process that one of those starts and leaves running" |
| K10 | R2 is about text | 213 "loads code by other means (`exec`, `marshal`) is run" |
| K11 | mode and empty directory | 213 "A file's mode and an empty directory are in no hash" |
| K12 | no time limit | 217 "No step of a run has a time limit" |
| K13 (two items) | the condition; what happens elsewhere | 219 "Where process groups hold (Linux, Python 3.11 or later)"; 221 "elsewhere the gate's output is read to its end with no limit, so such a process holds the run". Code: `GROUPS = ... >= (3, 11)`, `reader.join(... else None)` |
| K14 | tests unheld | 227 "waited for, with no limit, so a process they leave that holds it holds the run" |
| K15 | 40 lines | 228 "only its last 40 lines are shown". Run 3 showed 40 (WOC7 LINE 20 to 59) |
| K16 (each name) | `.git` top 247; `__pycache__` 248; `.ledger/` 250; `build/` 251; `__pycache__/` 253; `.pyc`/`.raw`/`.log` 254 | each quoted in L1–L9. The last is **false** (finding 2); 256: "A file so hidden is not listed: it has no owner" |
| K17 | build out of the comparison | 252 "`build/` at the top too, and only it" |
| K18 (two items) | other ignore files; tracked but ignored | 233 "nor `.git/info/exclude`"; 233–234 "a file git tracks that the top `.gitignore`'s rules leave out is not listed" |
| K19a, K19b | within one step; the step named under `--jobs` | 179 "changed and changed back within one step"; 182 "which is the one after which the change was seen, not always the" |
| K20 | gate lines | 284 "So any line before the last may be a gate's, whatever it says." |
| K21 | signals | 278 "or stop it (SIGSTOP), which holds the run" |
| K22 | Linux only | 273 "closes its own process to other processes on Linux only" |
| K23 | not the one command | 288 "a command that is not the one command" |
| K24a–c | terminal; saved file; tracer | 285 "a person watching at a terminal"; 286 "output saved to a file that a parcel's process can name and write"; 288 "CAP_SYS_PTRACE" |
| K25 | plain opens | 161 "and the manifests) open files of the tree with plain opens" |
| K26 | forged summary | 264 "is believed" |
| K27 | case | **NOT FOUND**: a finding (4) |
| K28 | environment checked once | 269 "The environment is checked once a run" |
| K29 | binary names / NUL near the start | 271 "a text file under such a name, or with a NUL near its start, is not checked" |
| K30 | fetched dirs | 133 "neither searched nor cleared otherwise" (also 268, which is the replacement of K27) |
| K31 | arguments not taken for files | 266 "is not taken for a file and is not checked" (run 2: `'.'`, `'..'`, `'C:x'` as arguments gave 0 faults) |
| K32 | `--hash` clears | 215 "walks the tree for R1 and clears it first" |
| K33 | `OPENPHY_IN_IMAGE=1` | 235 |
| K34 | `tar` | 167 "looks at a file and then opens it" |
| K35 | `setsid` | 291 "(`setsid`) is not" |
| K36 | R5's lock | 228 "R5's lock is held" (by reading) |
| K37 | no device | 230 "no test makes one" |
| K38 | module under `build/` | 261 "a module a gate's process writes under `build/` is one" |
| K39 | FIFO after the clearing | 162 "a FIFO put in place after that clearing" |
| K40 | arguments outside the gate | 95 (stated per the report; not re-quoted by me) |
| K41 | `sys.path` | 185 "a gate that puts the tree's top on its own `sys.path`" |

## Table 2: limits `before\README.md` stated

A script (`work\oldlimits.py`) took every sentence with a limit marker and split it into clauses. It found **122 clauses**: 110 stand word for word in `tree\README.md`, and 12 do not. Those 12:
- `.gitignore` ignores "(`*.log`, `*.raw`, a `__pycache__`), which is not listed": now at 181–182, "a file under a name the listing leaves out".
- "300 s": now **450 s, a finding (3)**.
- "holds the gate's output open does not" and "10 s ... failure by name": now at 219–222, with the condition.
- Four git clauses ("Under git ...", "Inside the image `git` is never run", "run only on the `.git` ... by device and inode", "Another setting ... is not looked for"): no longer true, git is never run (programs list below).
- "applies only some of `.gitignore`'s rules" and "a negation ... a plain file name are not applied": no longer true, they are now a FAIL by name (run 2, A2).
- "two names that differ only in case ... are not looked for": **still true, no longer stated, a finding (4)**.
- "It lists the tree with git when ...": no longer true.

## Table 3: the report's own sentences that say what is not done (outside its table)

- "One cost ... a file git tracks that the top .gitignore leaves out is not listed": README 233–234.
- "no ignore rule but the top .gitignore's is obeyed": 231–232.
- "only the last line and the exit code are the command's beyond doubt": 280–284.
- "elsewhere a leftover holds the run": 221–222.
- "only the last 40 lines": 228.
- "children's plain opens guarded only by the clearing": 158–161.
- "listed and compared between steps, and R1 refuses it at the next clearing": 209 ("written after a clearing ... is not seen").
- These need no README sentence; they are of a run only: "Not verified: whether run 2's remote process was ended", "`tests/test_env.py` not run", and "a whole run with controls". "A real race between a listing and an open" is stated at 162–163 and 167.
- The report's "sim/__pycache__/zz.py" hidden case is false of the test (finding 6).

## Table 4: figures

The script (`work\figures.txt`) found 56 changed README lines and **11 figures**; there are **11 rows**. Standing nowhere else: **[(218, '450')]**, the whole of that list.

| Line | Figure | Source | Redone |
|---|---|---|---|
| 218 | 450 | `CHILD_LIMIT = 300` (both test files) | **300: wrong** |
| 219 | 3.11 | `GROUPS = ... sys.version_info >= (3, 11)` | 3.11 |
| 221 | 10 | `HELD_OPEN_SECONDS = 10` | 10 |
| 228 | 40 | `behind_a_mark(text, last=40)` | 40 (run 3: 40 lines behind the mark) |
| 228 | 5 | the name R5 | not a figure |
| 162, 247, 268 | 1 | the name R1 | not a figure |
| 284 | 0 | example line "(0 notes)"; the code prints `(%d notes)` | an example |
| 301 | 3, 3.12 | unchanged words on a re-wrapped line | as before |

## The ten points

1. **A, the listing.**
   - What the listing leaves out, member by member, from the code against run 2 (A1):

     | Member | Code | Run 2 |
     |---|---|---|
     | `.git` at the top (any kind) | lines 291, 293 | HIDDEN |
     | `__pycache__` anywhere | `dirs_any` | `__pycache__/zz.txt` and `sim/__pycache__/zz.txt` HIDDEN |
     | `.ledger/` at the top | `dirs_top` | HIDDEN; `sim/.ledger` listed |
     | `build/` at the top | `dirs_top` | HIDDEN; `sim/build` listed |
     | any file name ending `pyc`/`raw`/`log` (letters) | line 197 | HIDDEN, including `catalog`, `zz_verilog`, `draw`, `.log` |

   - Listed: `zz.pyo`, `sim/zz.LOG`, `sim/zz.log.txt`, `sim/zz_dir.log/a.txt`, `.GIT/`, `sim/.Git/`, `zzgitfile/.git` (R1 names the last).
   - Against the README's list (247–254): five members match. The last member's words (".pyc, .raw or .log") are narrower than the code (finding 2).
   - A `.git` below the top was named by R1 as a directory (with a file or empty), as a file, and as a link (named "a symbolic link"); `third_party/.git` was named too.
   - The `.gitignore` changed by a process: see findings 1 and 9. CR line ends are read as LF.
   - Rules of 34 shapes beyond the test's ten (run 2, A2):
     - accepted: leading or trailing white space, BOM + `name/`, `\u2028zz/`, `'zz /'`, `'*.p y'`, `'*.a.b'`;
     - refused by name: `*.`, `*`, `**`, `/`, `//`, `zz//`, `*./`, `\#x/`, `/build`, `build`, BOM + `*.py`.
   - Loading a hidden file:
     - unittest discovers only `test*.py`;
     - names hidden by letters are not importable;
     - a hidden `.pyc` outside `__pycache__` is refused by R1 at the next clearing;
     - what README 256–262 says holds.
2. **B, the registry.** 12 fields × 34 values + missing, and 8 whole-registry shapes, through `registry_faults`: **0 crashes** (run 2, B1).
   - Values that gave no fault: a gate that does not exist (passed over by design), `model`, `\udc80` (looked up as byte 0x80: "does not exist"), and arguments `names_a_file` does not pick.
   - Four whole runs, all FAIL lines and no traceback:
     - `kept` 5, a command that is a string, a null control: three R3 FAILs naming gate and entry;
     - id a list and so on: one FAIL without gate or entry (finding 11);
     - an entry that is a string, and a gate with a NUL: named;
     - `--hash` on the second: `FAIL  --hash: ... TypeError: unhashable type: 'list'`, exit 1.
3. **C, git.** Every process start in `gates/run` (`work\programs.txt`) is a `python_child` (lines 418, 469, 927, 958, 1004, 1344) → `subprocess.run`/`Popen` of `sys.executable`. `git` appears only in two lines of text (41, 277).
   - A tree inside a repository is now listed by the walk, so a tracked file the top rules hide is not listed (stated at 233–234).
   - Nested `.gitignore` files and `info/exclude` no longer hide anything.
   - My copy is not a repository.
4. **D.** The four breaks, made again in run 3, were each caught by the named test's own assertion: W3 `'GATE M: PASSED' != 'GATE M: PASSED\x0c'`; W2; W5 "it read b'{}\n' through a link"; W7.
   - The container user is uid 1000 (run 1), so the moved "not root" guards skip nothing in the image.
   - The guard now on `test_no_file_but_a_regular_one_is_ever_opened` also requires Linux, so that test no longer runs on any other system.
5. **E and the claims.**
   - E sentences are true against the code (E1–E4 above). 40 lines were shown in run 3.
   - In that run the last 40 lines were all the test's own prints. Its stdout came after unittest's report in the pipe, so unittest's failure text was not among the lines shown. True to the README; worth knowing.
   - A run whose lead's tests print command-shaped lines and pass showed none of them (a passing run's output is not printed), exit 0.
   - Claim 1: half mended (finding 1).
   - Claim 2: mended; T2 caught, and my M2 (the comparison moved before the children) caught.
   - Claim 3: stated (219–222).
   - Claim 4: the line is reached. With it taken out (C4), `test_a_control_whose_must_is_no_word_is_named` failed by its own `assertIn`.
6. **Printed lines** (`work\strings.txt`): 243 strings in the tree against 238 before; 7 only in the tree, 2 only before. These are exactly the report's list. The new lines are true where printed. One exception: the listing's guard prints "an entry is missing or has the wrong shape" for a `.gitignore` that is not UTF-8 (finding 1).
7. **Test loops** (`work\loops.txt`): 164 loops; **23 marked** by the script as standing in a test that differs from `before\` or is new, and **23 rows** below. The other 141 stand in tests whose text did not change. The tests the report names are all among the marked, except claim 4's test, which has no loop.
8. **Runs.**
   - `tests/test_run.py` whole: **Ran 177 tests in 1496.311s, OK**, every test ok. Load 27.62 at its start, 8.72 at its end.
   - `--hash` printed M `4361fabd…22ff`, A `01f98f9b…e063`, X `65bbb3bd…6969`, D `5a52644b…25a0`. All four equal the registry's `gate_sha256`.
9. **Text.** Checked every changed sentence of the README and of the usage text, docstrings and comments in `gates/run`. False or incomplete: README 218 (finding 3), 246 and 254 (finding 2), 268 (finding 4), and 247/56 (finding 8); the `ignore_rules` docstring (findings 2 and 5); the `walked_files` docstring (finding 8). The usage text (40–41) and the R1 docstring are true.
10. Nothing further inside the round's lines.

## Loops and the cases beside each rule (the 23 marked)

| Line, test | Cases (written out) | Code's rule; members with no case |
|---|---|---|
| 2084 git-below | `calib/gate/.git/zz.pyc`, `tests/.git/zz.cpython-312-x86_64-linux-gnu.so`, `tests/.git/__pycache__/zz.cpython-312.pyc`, `sim/.git/zz.py`, `sim/.git` (file) | R1 `.git` below the top, of any kind. No case: a `.git` as a link (it is named as a link anyway); the top `.git` as a file or link |
| 2131, 2132, 2134, 2139, 2148 hash-covers | `model/gate/__pycache__/…pyc`, `model/gate/zz.pyc`, `model/gate/.git/zz.txt`, `model/gate/zz.txt`; then the registry's entries and the output lines | `gate_hash` takes every file; complete |
| 3290 walks | modes 0o311 and 0o000 | both |
| 3291 walks | 7 pairs (report's list; verified) | every walk |
| 3299 walks | `zz_hid`, `model/gate/zz_hid`, `tests/zz_hid`, `third_party/zz_hid`, `sim/.git/zz_hid` | R1's walk |
| 3334, 3339, 3341 listing | listed: `sim/.git/zz.py`, `zz_unowned/.ledger/zz.py`, `sim/build/zz.txt`, `sim/zz_hidden.py`, `sim/.gitignore`; hidden: `.git/zz_top.py`, `.git/info/exclude`, `.ledger/zz.py`, `build/zz.txt`, `tests/zz.raw`, `sim/zz.log`, `zz_unowned/__pycache__/zz.cpython-312.pyc`, `sim/zz.pyc` (8; the report claims 9) | no case for a name ending in the letters without the dot (finding 2); none for a top `.git` file (finding 7); none for `__pycache__` at the top |
| 3366 listing | `sim/.git`, `model/gate/.git`, `third_party/.git` | R1 |
| 3370 listing | `!keep.log`, `/zz_file`, `zz_file`, `a/b/`, `*.py[co]`, `zz*/`, `**/zz/`, `./`, `../`, `zz\x/` | refusal; no case with leading white space (finding 5) |
| 3382 listing | `zz_dir/a.txt`, `sim/zz_dir/a.txt`, `zz_top/a.txt`, `sim/zz_top/a.txt`, `sim/a.zz` | top-only directories, `*.zz` with the dot |
| 3392, 3395, 3410 registry | NUL, 5000×`a`, `\ud800` × gate, script, argument, kept (12) | the three new branches; a NUL is only in the last part (my OR2 passed); `\udc80` has no case (it gives "does not exist") |
| 3480, 3483 FIFO | FIFO, socket, link to FIFO, link to regular × `read_json`, `read_bytes`, `bytes_of_the_tree`, `gate_hash` | every reader |
| 3602, 3608, 3614 verdict | separators `\x0b \x0c \x1c \x1d \x1e \x85 \u2028 \u2029 \r`; ends `\x0c \xa0 \x0b \x85 \u2028 \u3000 \x1c`; kept `\x1c`, `\u2028`, `\n` | complete for the round |

## Breaks (run 3; each alone on a fresh copy, the named test by `-k`; load 6.99 to 8.51)

| Break | Test | Result |
|---|---|---|
| A1 | git-below; listing; walks | all three FAIL by own assertion |
| A2 | listing; walks | both FAIL |
| A3 | listing | FAIL |
| A4 | listing; listing-fails | both FAIL |
| B2, B3, B4 | registry-string | each FAIL (B4 by its `self.fail` "registry_faults raised OSError") |
| W3, W2, W5, W7 | as named | each FAIL |
| T1, T2, C4 | as named | each FAIL |
| O1 | listing | FAIL |
| O2 | listing | FAIL |
| **O3** | listing; git-below | **both pass: uncaught** (finding 7) |
| O4 | listing | FAIL |
| O5 | listing | FAIL |
| O6 | git-below | FAIL (listing passes) |
| **O7** (dot put back) | listing | **passes: the dot is held by no test** (finding 2) |
| OR1 | registry-string | FAIL |
| OR2 | registry-string | passes (harmless: still a fault, other words) |
| OR3 | registry-string | FAIL |
| **M1** (run continues after a failed listing) | listing-fails | **passes** |
| M2 | start-checks | FAIL |
| **M3** (only `Named` caught at 1805) | listing-fails | **passes** (finding 1) |

That is 14 of the report's breaks (all caught) and 13 of mine (four uncaught).

## Functions probed

| Function | Inputs tried |
|---|---|
| `ignore_rules` | 35 rule shapes; `.gitignore` CRLF, CR, BOM, not UTF-8, a directory, a link, a FIFO, absent, empty |
| `walked_files` | 30 hidden or not hidden names at the top and below |
| `tree_unchanged` | 13 mid-step changes |
| `clear_bytecode` | 9 `.git` shapes |
| `path_in_tree` | 34 values, both ways of `directory_too` |
| `registry_faults` | 12 fields × 35 values, plus 8 shapes, plus a key twice |
| `main` | the listing's failure; whole runs through the start's checks and the lead's tests |

## What I ran and what I only read

Run:
- Run 1: `test_run.py` whole and `--hash`, 05:27–05:52, booking B1348, released.
- Run 2: probes, 05:52–05:57. The first start of it wrote nothing: `build/` does not exist in the container and my scripts were under it. I moved the scripts to `woc7*.log` at the top of `work\b` (a name the listing hides and the tests' copies skip). Booking B1356, released.
- Run 3: breaks, 05:57–06:00, booking B1357, released 06:00:51.

Only read: the README text, the docstrings, the report and its tables.

Not checked:
- `tests/test_env.py`.
- A whole run with controls.
- A gate's own output forging lines (README states it; WOC6 showed it).
- Systems other than the image (case-insensitive file systems).
- K40's line was not re-quoted.

**After this round, a file can be in the tree that the command neither lists nor names: a top-level `.git` a process makes mid-run, and, by the dropped dot, any file whose name merely ends in `log`, `raw` or `pyc` (or every `.py` under a rule written with a leading space). A registry no longer ends the command in a traceback (0 crashes), but a listing still does: a `.gitignore` given a byte that is not UTF-8 by the start's children or by the lead's tests ends the run in an uncaught `UnicodeDecodeError` from `tree_unchanged`.**
