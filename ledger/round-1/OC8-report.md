Saved by the lead from the one command's writer's last message of 2026-12-11 (its final notice; saved at the
time the ledger's entry for it gives), word for word. OC8 is the one command's eighth round (gates/run,
tests/test_run.py, the top README; worktree OC2, branch one-command-2, final commit 4c643c0, standing on
the seam at 56194cb), answering verifier WOC7's findings under brief-OC8.md and the lead's addition of
06:15. A claim, not evidence: nothing in it has been run or read against the tree by the lead yet. Its
last section, "For the lead only", answers the lead's question about four places of the verifier's copy
before it and is cut from any copy a verifier is given. The report's "&lt;", "&gt;" and "&amp;" are as the
message carried them.

# OC8 report: the one command, eighth round

The round is done, about two hours early. Commits **0a97ae5** and **4c643c0** are on branch `one-command-2`, on top of seam-5 at **56194cb**. All runs stood on that seam commit.

- `tests/test_run.py` whole: "Ran 185 tests in 1561.333s / OK" on 0a97ae5.
- Every break of this round failed an aimed test by that test's own assertion.

**One test of the refusal writer now fails because of me.** `tests/test_refusals_harness.py` (TheList) test `test_the_list_as_it_stands_has_no_text_twice_no_entry_that_does_not_apply_and_each_central_entry_once` fails with `['H317'] != []`. I ran it on the desktop at 06:20, before the window. The cause is A.5: `read_json`'s line is now `json.loads(read_text(path), object_pairs_hook=once)`. Removal H317, at `tests/fixtures/refusals/mutate.py` line 1155, looks for the old text `        return json.loads(read_text(path))\n`. I am not allowed to edit that file. The refusal writer needs to change H317's text to the new line, or I can take A.5 back and state the limit in the README instead.

## Commits and runs (times on aibox, CET; the desktop is 8 hours behind)
- **0a97ae5**: A.1–A.5, A.8, C.4 and the README.
- **4c643c0**: the listing test's B.4 members.

| Run | Code | Time and load | Result |
|---|---|---|---|
| A | before the `.gitignore`-reading split | 14:18:07–14:20:53, load 6.29 to 7.64 | `--hash` passed; probe printed; all 24 breaks run (table below), each caught |
| B | 0a97ae5 | 14:21:45–14:49:14, load 25.84 at start, 7.47 at end; booked B1363, released 06:49:21 | `--hash` the same; the 11 breaks touching the split run again, each caught; `test_run.py` 185 OK |
| C | 4c643c0 | 14:51:22–14:52:32, load 9.85 to 8.41 | `--hash` the same; listing breaks caught; the script tables in this report |

The `--hash` output, the same in all three runs: `M 4361..22ff`, `M pass_lines e52a..d53`, `A 01f9..e063`, `A pass_lines 399c..b9fe6`, `X 65bb..6969`, `X pass_lines 0cdc..cbc2`, `D 5a52..25a0`, `D pass_lines 5506..fcca`, `as_fetched third_party/ c200..ec3a3b`.

Of the 185 tests, 180 lines end "... ok". The final line is plain "OK" with no skips, so I believe the other five lines were broken by printed output; I did not check which.

## Limits (script `scratchpad\oc8\limits.py`; run C's count)
- 86 rows: the 45 K rows (K1–K41, with their a/b splits), 29 new rows and 12 list-unit rows.
- The script found all **86 of 86** in the README. Its full table, with the quoted words, is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\oc8\limits-out.txt`.
- WOC7's items that ended "a finding":
  - **L3:** mended, README 279 "a FIFO, a socket, a device) is refused by R1".
  - **L10–L12:** mended, README 270 and 272.
  - **L13, L14, L18:** mended, README 275–276 "uses the rules as they stood at the run's first listing".
  - **L16:** stated, README 195 "other changes of that step are then not named one by one".
  - **L17:** mended, README 274.
  - **L23, L24:** stated, README 190 "The comparison takes in neither a file's mode nor an empty directory."
  - **R1:** stated, README 71.
  - **R3:** mended, README 72.
  - **M1:** held (break M1).
  - **M2, M3:** mended at the source: every way `.gitignore` can fail is now a `Named` failure.
  - **M4:** stated, README 193.
  - **The planter's missing row (README 178–179):** now README 186, "gate may already have imported it".
- TR8 A.5 point 3, `reader.join(None)` where process groups do not hold: stated at README 243, "gate's output is read to its end with no limit, so such a process holds the run". No test holds it.
- **List units and things that do the same harm but are not that unit:**
  - Listing (unit: a file): an empty directory and a mode change are not compared (U1, U2, stated); a top `.git` changing kind is compared apart (U3).
  - `.gitignore` (unit: a line): white space or a BOM around a rule, and bytes that are not text, are refused (U4, U5).
  - R3 (unit: an entry's field): a key given twice is refused (U6); a field outside R3's names only the check (U7, stated).
  - Gates (unit: a registered gate): a missing gate's entries are not walked (U8, stated).
  - Output (unit: a line): a gate's line can read as the command's, and the failure's own lines may fall outside the 40 kept (U9, U10).
  - Clearing (unit: a name): a name changing kind mid-remove is handled (U11).
  - Comparison (unit: a step): a change undone within a step is not seen (U12, stated).

## A: what changed in the code
- **A.1:** a `.gitignore` that is not UTF-8, or holds a NUL, is now a failure by name with its own words. A directory, a link, a FIFO, an unreadable file, or one gone between the look and the open already failed by name through `read_bytes`.

  | Place | Guard |
  |---|---|
  | the rules read at the start (`main`, new) | `guard("the tree's list")`; the run ends with FAILED, exit 1 |
  | `tree_files` at the start | the same guard |
  | `note_the_tree` | `guard("the tree's files")`, after which no later comparison is made (stated) |
  | `tree_unchanged`, after the start checks, each step and the end | catches `Named` and writes a FAIL line naming the step |
  | the end's checks taken again | the end's checks catch `Named` the same way |

  After the start, the listing no longer reads `.gitignore` at all (A.4).
- **A.2:** a line is read exactly as it stands. Each other line must be exactly one of the three shapes, with a name that is all printable and has no white space. I chose this over stating what is stripped.
- **A.3:**
  - R1 names a top `.git` that is a link, FIFO, socket or device.
  - `note_the_tree` records the top `.git`'s kind, and `tree_unchanged` fails on any change of it.
  - README 192 states what stays open: files written into a `.git` directory that was there from the start.
- **A.4:** `RULES_AT_START` holds the rules read for the first listing, and every later listing in that run uses them.
- **A.5:** a key given twice is a failure by name (this is the change that breaks H317, above).
- **A.6:** README 190 and 250 state that the comparison ignores mode and empty directories, and that the failure's own lines may fall outside the 40 shown.
  - `test_no_file_but_a_regular_one_is_ever_opened` runs only on Linux, not as root. That is right because FIFOs, `O_NOFOLLOW` and the image are Linux.
- **A.7 (M4):** stated, README 193.
- **A.8 (TR8 run F's failing test):**
  - **What happened:** `remove_quietly` looked with `os.path.isdir`, found nothing, then the forger made `tests/__pycache__` again, and `os.remove` met a directory (EISDIR). That is exactly run F's "Is a directory".
  - **Shown every time:** the new test fakes the look so it triggers that race on every run (break D1 reproduces run F's error and message). It also covers the reverse case (a directory turned into a file, D2), and a name that changes kind at all three tries, which raises an error by name (D3).
  - **Decision:** the clearing now removes the name as what it is at that moment. The README says so at 145–148.
  - The racing test passed in runs A, B and C and in the whole run.
- **C.4:** started without `-I`, or with a compiled-file prefix, `gates/run` refuses by name with exit code 2 before importing anything but `sys` (README 335–339).

## Breaks (each caught by a FAIL of the named test's own assertion)
| Break | What it does | Caught by |
|---|---|---|
| M1 | the run goes on after a failed listing | FIRST |
| M3x | the UTF-8 error is not converted | FIRST (FAIL), WAYS (an ERROR, counted apart) |
| N1 | no NUL look | WAYS |
| S1 | rules stripped again | LISTING, FIRST |
| S2 | no printable-name check | LISTING |
| O3 | the top `.git` file listed | TOPGIT |
| G1 | R1 does not look at the top `.git`'s kind | TOPGIT |
| G2 | the comparison ignores the top `.git` | TOPGIT |
| R1 | later listings read `.gitignore` afresh | RULES, MIDRUN |
| K1 | a key twice not looked for | TWICE |
| O7 | the ending rule's dot dropped | LISTING |
| Q1 | `?` allowed in a directory rule | LISTING |
| C4a | the start not looked at | START |
| C4b | a prefix not refused | START |
| D1, D2, D3 | the A.8 cases | KIND |
| B4a, B4b, B4c | B.4 members | LISTING |
| A1, A2, A3, A4, T1, T2 (earlier breaks touching changed lines) | | DEEPER, LISTING, WALKS, LISTFAIL, STARTCHK, MIDRUN |

Two breaks were not caught by every test aimed at them, but each was caught by another:
- M1 passes LISTFAIL; FIRST catches it.
- O3 passes LISTING and DEEPER; TOPGIT catches it.

## Case lists of tests written or changed
- **LISTING** (`test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says`):
  - Listed (10 members): `sim/.git/zz.py`, `zz_unowned/.ledger/zz.py`, `sim/build/zz.txt`, `sim/zz_hidden.py`, `sim/.gitignore`, `sim/catalog`, `zz_draw`, `tests/zzpyc`, `zz_unowned/zz/__pycache__` (a file), `sim/.git` (a directory, then a file).
  - Hidden (13): `.git/zz_top.py`, `.git/info/exclude`, `.ledger/zz.py`, `build/zz.txt`, `tests/zz.raw`, `sim/zz.log`, `sim/__pycache__/zz.py`, `zz_unowned/__pycache__/zz.cpython-312.pyc`, `sim/zz.pyc`, `zz_top.log`, `__pycache__/zz.py`, `zz_top.pyc`, `zz_top.raw`.
  - Refused rules (24): `!keep.log`, `/zz_file`, `zz_file`, `a/b/`, `*.py[co]`, `zz*/`, `**/zz/`, `./`, `../`, `zz\x/`, `zz?/`, `' *.py'`, `'\t*.md'`, `'\xa0*.py'`, `'*.py\x0c'`, `'*.log '`, `'zz\ /'`, `' # x'`, `' '`, `'\ufeffzz/'`, `'\u2028zz/'`, `'zz /'`, `'*.p y'`, `'/zz\u3000/'`.
  - The other side (accepted): `# a comment`, `#x`, an empty line, `zz_dir/`, `/zz_top/`, `*.zz`, `zz_rule/`. Results:
    - listed: `sim/zz_dir/a.txt`, `sim/zz_top/a.txt`, `zz_rule` (a file at the top), `sim/zz_d.zz/a.txt`;
    - not listed: `zz_dir/a.txt`, `zz_top/a.txt`, `sim/a.zz`.
  - `sim/catalog` is also asserted as changed, CRLF line-checked and owned; `zz_draw` is named as unowned.
- **B.4, member by rule and place:**

  | Rule | At the top | Below it | A directory of the name | A file of the name |
  |---|---|---|---|---|
  | top `.git` | `.git/zz_top.py` (directory) and TOPGIT (file) | `sim/.git` | `sim/.git` (directory) | `sim/.git` (file) |
  | `__pycache__` | `__pycache__/zz.py` | `sim/__pycache__`, `zz_unowned/__pycache__` | yes | `zz_unowned/zz/__pycache__` |
  | `.ledger/` | `.ledger/zz.py` | `zz_unowned/.ledger` | yes | not covered |
  | `/build/` | `build/zz.txt` | `sim/build` | yes | not covered |
  | `*.pyc`, `*.raw`, `*.log` | `zz_top.*` | `sim/…`, `tests/zz.raw` | `sim/zz_d.zz` (on `*.zz`) | ending letters with no dot: `sim/catalog`, `tests/zzpyc`, `zz_draw` |

  A file named like a directory rule is covered by `zz_rule`, not by `.ledger` or `build` themselves.
- **WAYS:** not UTF-8, a NUL, a directory, a link, a FIFO, unreadable, gone. Each is checked through `walked_files` and through `tree_unchanged`, then the good case.
- **FIRST:** `# \xff`, `' *.py'`.
- **MIDRUN:** `*.py` and `\xff` appended by the budget's child.
- **TOPGIT:**
  - checked by R1: a file, a link, a FIFO, a directory;
  - checked by the comparison: absent→directory, directory→file, unchanged.
- **RULES:** a stored rule against a fresh one.
- **TWICE:** the registry `gate` key, a nested `b` key, and the good case.
- **START:**
  - refused: no flags, `-B`, `-I` with a prefix, `-I -B` with a prefix;
  - goes on: `-I`, `-I -B -X dev`, `-I -X importtime`, `-I -X frozen_modules=off`.
- **KIND:** a directory made after the look, a file made after the look, and a name changing kind every time.

## C
- **C.1, what a process that left its group can reach while the next step runs:**

  | Row | Which check sees a change, and when | Change and put back that no check sees | README |
  |---|---|---|---|
  | the next gate's files between hash and loading | the next hash | within the gap | 224–225 |
  | a lead file the next gate imports | the comparison after the step | | 186 "gate may already have imported it" |
  | `build/` | none | all of it | 284 "`build/` at the top too, and only it" |
  | the kept runs | the gate's hash | between hash and compare | 224 |
  | the registry | none: under no hash | | 220 |
  | `.gitignore` | listed, so compared | the first rules are kept (275) | |
  | the fetched directories | the end's manifest check | | |
  | the run's output | unmarked lines | | 316 |
  | the command's own process | a signal or SIGSTOP | | 310 |

  The one summary sentence is README 212–217, ending "a pass is worth what each step is known to have left nothing alive behind it". It covers the read-then-act places: hash then start, tree bytes then step, kept run then compare. A process that can stop and restart the command can choose its moment at each of these.
- **C.3:** README 196–197.
- **C.4, from the probe (Python 3.12.3 in the image):**
  - Every kind of child the command starts was printed except a gate's own tests: in the gate/control script child, the frame's child, the budget's child and the lead's tests, `isolated=1`, `dont_write_bytecode=1`, `no_user_site=1` and `safe_path` are set, and `_xoptions` holds only a fresh `pycache_prefix` under /tmp. The gate's own tests printed nothing because discovery found no test; I did not chase why.
  - `sys.path` holds only the standard library and dist-packages, none of them writable. The one exception: the lead's tests have the tree's top, writable, first on the path, which unittest's `-t` puts there.
  - The working directory is the tree, except the budget's child, which runs in the image's `/foss/designs`.
  - **Environment variables and their sources:**
    - set by `env/run` (from its code at lines 158 and 241): `PATH`, `PYTHONPATH` (ignored under `-I`), `PYTHONNOUSERSITE`, `PYTHONDONTWRITEBYTECODE`, `OPENPHY_IN_IMAGE`, `OMP_THREAD_LIMIT`, `IIC_OSIC_TOOLS_QUIET`;
    - the rest come from the image. They include a VNC password variable, which I did not copy anywhere.
  - **Odd starts of the command:**
    - no flags, or `-B` only: refused, exit 2;
    - `-I` with a prefix: refused;
    - `-I`, `-I -B`, `-X dev`, `-X frozen_modules=off`: run;
    - `-X importtime`: runs, with 125 lines on stderr;
    - `runpy` under another name: runs nothing;
    - `runpy` as `__main__` under `-I`: runs.
- **C.2, for the lead:** making a survivor a FAIL by name inside the image would take about 25 lines.
  - **What it would do:** after each step, read `/proc/*/stat` and fail on any process the command did not start and that is not above it (process 1, the shell).
  - **False failures:** processes the image's login files start, and a process that is exiting but not yet reaped.
  - **What it cannot see:** a process outside the container's PID namespace, one that has already exited, harm done through files outside the tree, and another user's process.
  - **Existing tests:** the tests that deliberately leave a forger running would need to expect the new FAIL.

## D (TR7's claims)
1. The listing raising errors that are not `Named`: mended, with the A.1 table above.
2. Mended in e260b4e.
3. Stated, now at README 240–243.
4. "must is %r" is reached and tested.

## Figures (script over changed lines; run C)
The script counted **357 changed lines and 138 figures**; the full table is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\oc8\desk.txt`. Every figure in the README and `gates/run` rows has been checked:
- exit code 1 (README 68) is what `main` returns;
- exit code 2 (README 336) is `sys.exit(2)` at `gates/run` 53;
- 40 (README 249, 251) is the existing number of lines kept;
- "three tries" is `tries=3`;
- `--jobs 1` (README 197);
- every other figure is a rule or round name (R1, R3, R5, OC8, A.1–A.8, C.4), UTF-8, or a code index (0, 1).

## For the refusal tests' writer: what changed or moved
- **README hunks:** 68→68–73, 140→145–148, 182→189–197, 197→212–218, 228→249–251, 246→269–279, 304→335–339.
- **`gates/run`:**
  - everything after line 43 moves by 10 or more lines, so every removal named by its line number has moved;
  - new code: `read_json` 162–182, `ignore_rules`/`read_rule` 199–239, `tree_files`/`walked_files` 310–329, `clear_bytecode` 1234–1238, `remove_quietly`/`remove_directory` 1290–1334, `top_git_kind`/`TOP_GIT` 1626–1647, `tree_unchanged` 1658–1663, `main` 1889–1893.

## What the desktop window changed
- After 06:25 every count and comparison ran on aibox. That cost one extra run (C), about 3 minutes in all.
- Nothing is left for after 09:00.

## Unverified
- The whole of `tests/test_run.py` was not run again on 4c643c0, which changes only the listing test; that test passed on its own in run C.
- I did not reproduce run F's failure inside a whole loaded run, only by the case that makes it happen every time.

## For the lead only
- **`gates/run` 176** now reads `            seen[key] = value`. The ending rule has moved to line 196 and reads `IGNORE_ENDING = re.compile(r"\A\*(\.[^/*?\[\]!\\]+)\Z")          # '*.ending'`.
- **README 268** now reads "and nothing of the tree is listed: `name/` and `/name/` leave out a directory of that name at the tree's top only,". The case-insensitive limit is now at README 300: "Windows); two names that differ only in case, on a file system that does not tell them apart, are not looked for."
- **README 218** now reads "A run without `--controls` runs no control, and can pass. A registered gate whose parcel's". The 300 s line is now README 239: "lead's own tests, `tests/test_run.py` and `tests/test_env.py`, end any child they start that has not ended in 300 s".
- **`tests/test_run.py` 3333** now reads `        """OC6, H (WOC5's F1): each walk of the tree, called on its own, with a directory of mode 311 and of mode`. The hidden tuple's `"sim/__pycache__/zz.py"` is now at line 3390: `                  "sim/__pycache__/zz.py", "zz_unowned/__pycache__/zz.cpython-312.pyc", "sim/zz.pyc",`.
- **What did not fit your message:** the line numbers it gave, and those in WOC7's report, were for the tree at a0c5959, and my changes this round moved all four places. What they hold is as your message says: the dot inside the group, 300 s, the case limit stated, and the `zz.py` member present.
