Saved by the lead from WOC8's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. WOC8 is the verifier of the one command (gates/run, tests/test_run.py, the
top README) after its eighth round (the seam at 4c643c0), on a copy the lead had planted errors in. The key to
the plants is key-WOC8.md (its hash stood in lead.md at 08:02:40, before the planting); the score and the
lead's triage of its findings are in lead.md. A claim, not evidence: none of its runs has been redone by the
lead, and by its own word the output files of its run 3 no longer exist. The report's "&lt;", "&gt;" and
"&amp;" are as the message carried them.

# WOC8 report: the one command after its eighth round

Times come from `date` on the desktop. Times on aibox are CET; the desktop is 8 hours behind.
- My list of limits was written from the code before I opened the README. File `work\my-limits.md` was finished at **08:06:36**.
- I first opened `tree\README.md` at **08:06:55**.
- Due time 11:15. This report was written after 09:12.

**A fault of my own that you should know first.** Before probe 3 I ran `rm -rf build` in `work\b` to clear the folder. That deleted `work\b\build\woc8\p1.txt` (757 lines, probes S0–S10) and `p2.txt` (80 lines, the breaks). I had read both whole before deleting them. Every figure below from "run 3" is quoted from that reading, which is in this session's transcript; the files no longer exist. Runs 2 and 4 still have their files:
- run 2: `work\a\build\woc8\`
- run 4: `work\b\build\woc8\p3.txt`

Each run-3 figure can be redone by rerunning `woc8/probe1.py` and `woc8/breaks.py`. Both scripts are still in `work\b\woc8\`.

## Findings

### Group 1

**1. `-E` without `-I` is not refused, and a module planted beside the command is imported.**
- Where: `gates/run` line 49 tests `not sys.flags.ignore_environment`. It does not test `isolated`.
- README 335–337 says: "Started without `-I`, or with a compiled-file prefix (`-X pycache_prefix=...`), it refuses by name, exit code 2 … without `-I` its own directory, `PYTHONPATH` and the user's site directory are on its path".
- Run 3, S1: I planted `gates/tempfile.py`, which prints a marker and then hands over the real module. With `python -E gates/run --hash`, `-E -s` and `-E -s -B`, each run gave exit 0, the planted module ran, the hashes were printed, and nothing was refused.
- `-E -P -s` was not refused either, but it is safe (nothing planted was imported).
- The code comment at lines 45–48 says the same untrue thing. Neither the START test nor the report tried `-E`. The round's own brief (C.4) cites a forgery made against a check that read a flag that `-I` sets.
- Fix: test `sys.flags.isolated`.

**2. A registry field of the wrong shape gets no FAIL at all.**
- README 68–70: "a field of the wrong shape elsewhere in the registry is a FAIL that names the check it broke (`registry could not be checked: ...`)".
- Run 3, S6, and run 4: each of these gave exit 3 ("part run … no pass given") with **no FAIL line**:
  - `name: ["x"]`
  - `in_image: "yes"`
  - `entered: 1`
  - run 4: `in_image: "false"` with `name: 12`
- `in_image: "false"` is an ordinary slip (a string for a boolean). It is read as true.
- Other fields did FAIL by name or by check: `id`, `directories`, `gate`, both hashes, `work`, `command`, `controls`, `verdicts`, and each field of a control.

**3. README 323 gives a version that does not match the code.**
- README 323 says "every process left in its process group is ended (Linux, Python 3.10 or later)".
- `gates/run` line 1128 says `GROUPS = … sys.version_info >= (3, 11)`, and README 240 itself says "(Linux, Python 3.11 or later)".
- `before\README.md` said 3.11. This hunk (before-line 292 → 323) is not in the writer's list of changed hunks.
- My figures script found 3.10 as the only figure among 164 that stands nowhere else in my folder.

**4. A stated limit was removed, and it is still true.**
- `before\README.md` said: "a gate's code can read a hidden file by name, or put `build/` on its path".
- `tree\README.md` 293 now reads: "a gate's code (its own command or a control) can put `build/` on its path".
- The clause about reading a hidden file by name is gone. Nothing in the code stops a gate reading `.ledger/…`, a `*.log`, or anything under `build/` by name. No other sentence states it; my clause script found 5 of 377 before-clauses missing, and this is the only one still true and no longer stated.
- This hunk (before-line 262 → 293) is not in the writer's list either.

**5. MIDRUN does less than its docstring says.**
- Where: `tests/test_run.py` 906–919. The docstring says "the budget's child appends a byte that is not UTF-8 and a rule '*.py'". The report (line 132) says the same.
- The code appends only `b'*.py\n'`, so its `assertNotIn("is not UTF-8", out)` would pass with any value.
- The mid-run non-UTF-8 case is not held by any test. My own run (S3) shows what it does: ".gitignore was changed", exit 1.

### Group 2

**6. `.gitignore` is not read "as it stands".**
- `read_text` (line 308) turns `\r\n` and a lone `\r` into `\n` before `read_rule` sees the line.
- Run 3, S2, with git's own `status --ignored` beside it:
  - `aa/\rbb/` is read as two rules. It hides `aa/` and `bb/` at the top, where git hides nothing. That hides more than git.
  - A CR before the LF is stripped. Git does the same.
- README 270 ("A line is read as it stands") and the `ignore_rules` docstring ("nothing stripped") are untrue for CR.

**7. Later FAIL lines name the wrong change for a bad `.gitignore`.**
- README 273–274 says a bad `.gitignore` "is a FAIL that says which, wherever the tree is listed".
- Mid-run (run 3, S3, after the start's checks and after the lead's tests):
  - not UTF-8, a NUL, or a great size → ".gitignore was changed"
  - made a directory → ".gitignore **was removed**", and the end counts 413 or 400 files
  - only a link, a FIFO or an unreadable file are named for what they are
- The run fails each time; the words are not what the README promises.

**8. A FILE named `build` at the top is listed but never compared.**
- `bytes_of_the_tree` (line 1623) skips any path whose first part is `build`.
- Run 3, S7: a file `build` at the top is listed (True), and changing it gave `FAILS = []`.
- README 283–284 says the comparison "leaves out `build/` at the top too, and only it". Before the round, too.

**9. The contents of a top `.git` regular file (a worktree's) are not compared, and this is not stated.**
- Run 3, S4: "worktree file's text changed" gave exit 3 with no FAIL.
- Also unseen, as the code says: a `.git` directory emptied, or removed and put back within one step.
- README 191–192 states only the `.git` directory case.

**10. The C.4 refusal comes after Python's own start.**
- Run 3, S1: `PYTHONPATH` held a `sitecustomize.py`. Its marker printed, and then the refusal said "…nothing was run".
- The README's "before it imports anything but `sys`" is true only of the command's own imports. That code already ran in the judge's process (it could have replaced `sys.flags`). Not stated.

**11. A top-level duplicate `registered` key produces a wrong second FAIL.**
- Run 3, S6 `<top dup>`. After the duplicate key's own FAIL, the run goes on with `reg0 = {}` and prints "as fetched: the tree has third_party/ and gates/parcels.json does not list it", which is untrue (the file does list it; it could not be read).
- It also prints "ok line endings: 414 text files".
- No traceback, exit 1.

**12. The clearing can follow a link (reading only; not shown by a run).**
- Where: `remove_quietly` / `remove_directory`. If a directory becomes a link in the narrow window between the `islink` check and `os.listdir`, `listdir` follows the link and empties its target. The target may be outside the tree.
- README 148: "A symbolic link is … neither followed nor removed."
- Runs:
  - run 4 made the swap at the look itself: the `islink` check caught it ("returned 1"; all 3 outside files left).
  - run 3: 40 rounds × 25 threaded swaps removed 0 outside files and gave 1 FAIL by name.
- This window was there before the round.

**13. Keys equal only after Unicode normalisation are not caught** (run 3, "keys equal after NFC: no failure"). Not stated. Minor.

**14. Tests that hold less than they could** (my breaks, below):
- W1: the NUL check moved after the comment check passes WAYS and LISTING, because no case has a NUL in a comment.
- W3: `.gitignore` opened even when absent passes all four aimed tests, because no test runs without a `.gitignore`.
- K2: a duplicate key refused only when its two values differ passes TWICE.
- G3: TOPGIT only errors; it does not fail by its own assertion.
- O3: passes LISTING (the report says so).

## My list of limits (written 08:06, before the README)

| # | Limit (from the code) | Ended |
|---|---|---|
| 1 | a lone CR splits a line into two rules | a finding (6) |
| 2 | a CR before the LF is dropped | a finding (6); README 270 says "A line is read as it stands" |
| 3 | only the top `.gitignore` is read | stated at 255: "no ignore rule but the top `.gitignore`'s is obeyed (not a `.gitignore` below the top … nor `.git/info/exclude`, nor a user's `core.excludesFile`)" |
| 4 | `name/` hides at the top only (lists more than git) | stated at 268: "leave out a directory of that name at the tree's top only, never below it" |
| 5 | a `*.ending` rule hides every file of that ending: not listed, owned, line-checked or compared | stated at 288: "A file so hidden is not listed: it has no owner, its line endings are not checked, it is in no comparison" |
| 6 | a `__pycache__` at any depth is left out | stated at 280: "`__pycache__`, a directory of that name anywhere" |
| 7 | `*.ending` does not leave out a directory of that name | a finding (minor; the test holds `sim/zz_d.zz` listed, but no README sentence says so) |
| 8 | `.gitignore` is read whole, whatever its size | a finding (minor; 60 MB ran fine) |
| 9 | a file written into a top `.git` directory there from the start | stated at 192: "a file written into a `.git` directory that was there from the start is not seen" |
| 10 | a top `.git` file's contents changed | a finding (9) |
| 11 | a top `.git` removed and put back as the same kind | a finding (9) |
| 12 | a top `.git` made and removed within one step | a finding (no sentence) |
| 13 | a file's mode; an empty directory | stated at 190: "The comparison takes in neither a file's mode nor an empty directory." |
| 14 | a file written and removed within a step | stated at 186: "What stays open: a file changed and changed back within one step" |
| 15 | anything under `build/` at the top | stated at 283: "the comparison of the tree's bytes leaves out `build/` at the top too" |
| 16 | after `note_the_tree` fails, no comparison at all | stated at 193: "no later comparison is made in that run" |
| 17 | the `.git` kind is compared as a string | a finding (minor, no harm seen) |
| 18 | changes after the last comparison | stated at 231: "a process that one of those starts and leaves running, which can write into the tree after the run's last clearing" |
| 19 | under `--jobs`, the step named | stated at 189–190: "the one after which the change was seen, not always the one that made it" |
| 20 | keys equal only after normalisation | a finding (13) |
| 21 | the same entry twice in a list | a finding (not stated, not checked by the duplicate-key code) |
| 22 | JSON read by children | a finding (minor; README 72 says "any JSON file the command reads", which is true of `read_json` only) |
| 23 | a field outside the named ones | stated at 70: "not always the gate or the entry", but see finding 2: some get no FAIL at all |
| 24 | link-following window in the clearing | a finding (12) |
| 25 | a `__pycache__` left after three tries | stated at 144–145: "emptied and tried, three times in all, then left, its new file removed by the next clearing" |
| 26 | a compiled file written after the clearing | stated at 229–230: "A file of the kinds R1 or the third way refuses that is written after a clearing … is not seen" |
| 27 | IsADirectoryError is Linux-only | a finding (minor; no sentence) |
| 28 | a name changing kind three times is a FAIL | stated at 147: "one that changes kind at each of three tries is a FAIL by name" |
| 29 | `-E` without `-I` | a finding (1) |
| 30 | code run at startup | a finding (10) |
| 31 | `sys.flags` can be replaced | a finding (10) |
| 32 | `__name__` not `"__main__"` | stated at 339: "Imported as a module, or by `runpy` under another name, it runs nothing." |
| 33 | other `-X` options | stated at 338: "with `-X dev`, `-X importtime` or `-X frozen_modules=off`, it goes on" (three named; `utf8`, `warn_default_encoding`, `int_max_str_digits` are not named; all ran) |
| 34 | children's flags | stated at 117–119: "every Python process the one command starts … runs with `-I -B -X pycache_prefix=<dir>`" |
| 35 | `--hash` reads no `.gitignore` | a finding (minor; README 236 says only "`--hash` walks the tree for R1 and clears it first") |
| 36 | the last 40 lines of a failing test run | stated at 249–250: "only its last 40 lines are shown … unittest's own lines for the failure may not be among them" |
| 37 | no window between the first reading of the rules and the listing | none needed |

## Table 1: the report's 86 rows of limits

- My script (`work\t1.py`) found each row's quoted words at the line the row claims: 86 of 86, 0 mismatches. That only shows the lines did not move.
- Judged against the code, the words state the limit except in these rows:
  - **C4a** (335): untrue for `-E` (finding 1).
  - **R3b** (70): untrue for `name`, `in_image` and `entered`, which get no FAIL (finding 2).
  - **K35** (323): states "Python 3.10"; the code says 3.11 (finding 3).
  - **L17** (274): "says which, wherever the tree is listed" is untrue mid-run (finding 7).
  - **L10/L11/L12/U4** (270–272): true of space, BOM and line separator (each refused in S2); untrue of CR (finding 6).
  - **A8/U11** (147): true; the link sentence beside it (148) holds only outside the narrow window (finding 12).
  - **K38** (293): the row's words are there, but the clause dropped from that line is finding 4.

## Table 2: limits `before\README.md` stated

- Script `work\t2.py`: 377 clauses; 372 found word for word in the tree's README; 5 not.
- Of the 5:
  - Three were reworded and say as much or more:
    - "what it printed before them is not": now extended.
    - "`*.ending` leaves out a file of that ending anywhere": now "with the dot".
    - "`.git` at the tree's top (a directory, or a worktree's file)": now line 278.
  - Two are findings:
    - "a gate's code can read a hidden file by name": removed (finding 4).
    - "Python 3.11 or later": now 3.10 (finding 3).

## Table 3: lists of members

| List | README members | Code or run members | Lacking from the README |
|---|---|---|---|
| what the listing leaves out (278–286) | top `.git` (dir or file), `__pycache__` anywhere, `.ledger/`, `build/`, `__pycache__/`, `*.pyc`, `*.raw`, `*.log` | the same | none |
| kinds of top `.git` refused (279) | link, FIFO, socket, device | also "a name that cannot be looked at" | that one (minor) |
| ways a rule is refused (266–273) | `!`, path, plain name, `*` `?` `[`, `.`/`..`, white space before or after, BOM, line separator in front; not UTF-8, NUL, not regular, unreadable, gone | also `]`, a backslash, `!` inside a name, white space inside a name (`zz /`, `*.p y`), any character that is not printable (ZWSP and SHY, each refused in S2) | those members |
| what is stripped (270) | "nothing" | CR / CRLF | finding 6 |
| what the comparison does not take in | mode, empty directory, `.git` contents, `build/` | also a file named `build` at the top; the contents of a `.git` file | findings 8 and 9 |
| what a process left alive can reach (212–216) | next gate's files, lead's file, kept run, `build/`, a signal | the writer's table adds the registry, `.gitignore`, the fetched directories and the output; each is stated elsewhere (220, 275, 176–178, 316) | none unstated |

## Table 4: the report's lines (script count 65 of 210; rows 65)

| Report lines | How each ended |
|---|---|
| 1, 14, 17 | the header; H317 (another writer's); "times on aibox": no README sentence needed |
| 22–24 | run table: not limits |
| 28 | the 5 lines not "… ok": looked at; see the runs below |
| 32–51, 54 | the limit list: each a row of Table 1 |
| 57 | A.1 "already failed by name": true at the start; mid-run, finding 7 |
| 63, 72 | stated at 190–193 |
| 75–77 | A.6: stated at 190 and 250; test on Linux only: the guard is true |
| 81 | README 145–148: finding 12 |
| 83 | C.4: finding 1 |
| 89, 94, 97, 100, 101, 106 | break table: redone below |
| 117, 125–130 | B.4 cells "not covered": confirmed by reading the test |
| 146–148 | C table: rows found by their README words |
| 158–161 | C.4 probe: "discovery found no test" is not so; in run 3, calib/gate/tests ran 150 tests and rtl/gate/tests ran 270 |
| 166 | VNC variable: not copied; my probe hides values whose names hold PASS |
| 175–177 | C.2: see point 9 |
| 181, 183 | D: right |
| 187–193 | figures: finding 3 (3.10) was missed |
| 196 | the README hunk list leaves out two hunks: findings 3 and 4 |
| 199, 205–207 | unverified: true as stated |

## Table 5: figures (script count 164, rows 164)

- 164 figures in 133 changed lines.
- They are names of rounds, points, rules or breaks (82), "UTF-8" (2), finding numbers (5), or counted words and articles (39).
- 36 are real figures, each redone:
  - exit codes 1 and 2: `main` and line 53
  - three tries: `tries=3`
  - 40 lines: `behind_a_mark(last=40)`
  - `--jobs 1`
  - three shapes: the two regular expressions, whose three shapes are `name/`, `/name/` and `*.ending`
  - "twice", "two values": `once()`
- **The one figure that stands nowhere else is README 323 "3.10": wrong (finding 3).**

## The places a listing is made

| Line | Step | What catches a failure | Run 3 (all 9 kinds) |
|---|---|---|---|
| 1889 | `ignore_rules` at the start | `guard` | FAIL by name, exit 1 (link, FIFO and unreadable already by R1 at 1874) |
| 1893 | `tree_files` at the start | `guard` | not reached on failure |
| 1899 | `note_the_tree` | `guard` | S7: FAIL; no later comparison |
| 1908, 971, 1001, 1410 | `tree_unchanged` | its own `except Named` | FAIL "changed", "removed" or "could not all be read" (finding 7) |
| 1695 | `checked_again` | `guard` at 1916; `held_run` | FAIL "at the end of the run" |

No traceback in any of the 27 runs. A .gitignore "gone" between look and open (module level): Named "cannot be read (No such file or directory)".

## The lines of `.gitignore` and how each is read

Run 3, S2: 75 lines, each alone and beside a plain rule.
- Refused by name: space, tab, NBSP, FF, VT, BOM, U+2028, U+0085, ZWSP and SHY in front, behind, alone, and in front of or behind `*.zz`; also `zz/\ `, ` # c`, three spaces, `*.zz/`, `\#zz/`.
- Read:
  - `zz/\r` (CRLF) → `zz`
  - `aa/\rbb/` → `aa`, `bb` (finding 6)
  - `\r` alone → nothing
  - empty → nothing
  - the same rule twice → one rule
  - `a:b/`, `~zz/`, `/.zz/` → read
- Git, for comparison: it reads ` zz/`, BOM+`zz/`, `*.zz `, `\#zz/` as rules; it reads `aa/\rbb/` as hiding nothing.
- No line was read as hiding more than git, except the lone-CR line.

## The kinds of a top `.git` (run 3, S4)

| `.git` | At the start | Made by a process mid-run |
|---|---|---|
| directory with files | exit 3, no FAIL | FAIL "was absent and is now a directory" |
| empty directory | exit 3 | the same |
| regular file | exit 3 | FAIL "…now a regular file" |
| link to a dir, to a file, to nothing | R1 FAIL "is a symbolic link" | FAIL at the comparison, plus R1 at the end |
| FIFO | R1 FAIL | FAIL plus R1 |
| socket | R1 FAIL | FAIL plus R1 |

Changed mid-run:
- dir → file: FAIL
- dir removed: FAIL
- file → link: FAIL
- dir emptied: unseen (stated)
- dir removed and put back: unseen
- file written into the dir: unseen (stated)
- the worktree file's text: unseen (finding 9)

## The outcomes of the race (run 3, S8; load 5.8 to 6.2)

| Case | Outcome |
|---|---|
| `__pycache__` removed and made again, 800 times | 800 returned 1 |
| `.pyc` ↔ directory at the top, below it, and in a gate's directory, 800 each | all returned 1 |
| directory ↔ link to an outside directory, 1000 times | 999 returned 1; 1 FAIL by name; 0 outside files removed |
| `.pyc` ↔ link, 800 times | all returned 1 |
| 300 whole clearings beside a racer | 83 passed; 137 Named "would load in place of a source"; 80 Named R1; 0 tracebacks |
| the KIND test 30 times beside a busy thread | 30 passed |

- I did not check after each clean return whether a compiled file was left; the "returned 1" counts cannot show it.
- The racer was a thread, not a process: the message allowed one busy process of mine.

## B.4: the code's rules and the test's members (my table, from the test)

| Rule | At the top | Below it | A directory of the name | A file of the name | A name that only begins or ends like it |
|---|---|---|---|---|---|
| top `.git` | `.git/zz_top.py`, `.git/info/exclude` | `sim/.git/zz.py` (listed) | `sim/.git` | `sim/.git` (file) | none |
| `__pycache__` | `__pycache__/zz.py` | `sim/__pycache__/zz.py`, `zz_unowned/__pycache__/…pyc` | those | `zz_unowned/zz/__pycache__` (listed) | none |
| `.ledger/` | `.ledger/zz.py` | `zz_unowned/.ledger/zz.py` (listed) | that | none | none |
| `/build/` | `build/zz.txt` | `sim/build/zz.txt` (listed) | that | none (finding 8) | none |
| `*.pyc` | `zz_top.pyc` | `sim/zz.pyc` | none | – | `tests/zzpyc` |
| `*.raw` | `zz_top.raw` | `tests/zz.raw` | none | – | none |
| `*.log` | `zz_top.log` | `sim/zz.log` | none | – | `sim/catalog`, `zz_draw` |

## What is alive beside the command, and what reaches a child

- What is alive beside the command: not run. A whole run with controls is not mine.
- What reaches a child (run 3, S10; it stopped at the test's 300-second limit, while gate X's own tests were running):
  - The budget's child and the lead's tests: `isolated=1`, `dont_write_bytecode=1`, `no_user_site=1`, a fresh prefix, the working directory the tree.
  - `sys.path` starts with the tree's top, which is writable. The README states this for the budget child (line 199).
  - The relative `__editable__…` entry is resolved in the tree (stated at 420–424).
  - Gates' own children: not captured.

## The functions I probed

| Function | Inputs |
|---|---|
| `read_rule` / `ignore_rules` | 75 lines above; 9 bad files |
| `read_json` / `once` | duplicate keys at 6 depths, after an escape, after NFC |
| `top_git_kind` and R1 | 8 kinds |
| `tree_unchanged` | 7 changes |
| `remove_quietly` | 4 races; a link at the look |
| the C.4 check | 18 flag sets, `PYTHONPATH`, `PYTHONPYCACHEPREFIX`, runpy and an import |
| `main` | 15 registry shapes |

## The printed lines

- My script found 9 strings new in `gates/run` and none gone.
- The report's list of changed code lines covers them all.
- Each new line's words are true where printed, except the mid-run words of finding 7 and the second FAIL of finding 11.

## The loops

- Script `work\loops.txt`: 126 loops; the script marked 11; 11 rows.
- The test START (873, 883): 4 refused starts and 4 that go on; `-E` is missing (finding 1).
- The tests FIRST (896) 2 cases, WAYS (3485) 7, LISTING (3398, 3400, 3435, 3439, 3456; lists checked member by member, the 24 refused rules include U+2028), TOPGIT (3529) 2: each as the report says.

## My breaks

Run 3 (aibox), each break alone on a copy. All 9 aimed tests passed on the clean copy first.

| Break | Aimed tests | Result |
|---|---|---|
| M1 | FIRST | fails by its own assertion |
| M3w (WOC7's M3: `guard` catches only `Named`) | FIRST, WAYS, MIDRUN | all pass (the change no longer matters on this path) |
| M3x | FIRST; WAYS | FIRST fails by assertion; WAYS only errors |
| N1 | WAYS | fails by assertion |
| S1 | LISTING, FIRST | both fail by assertion |
| S2 | LISTING | fails by assertion |
| O3 | TOPGIT; LISTING | TOPGIT fails by assertion; LISTING passes |
| G1, G2 | TOPGIT | fails by assertion |
| R1 | RULES, MIDRUN | both fail by assertion |
| K1 | TWICE | fails by assertion |
| O7 | LISTING | fails by assertion |
| Q1 | LISTING | fails by assertion |
| C4b | START | fails by assertion |
| D1 | KIND | fails by assertion |
| **W1** (own) | WAYS, LISTING | **both pass** |
| W2 (own) | LISTING | fails by assertion |
| **W3** (own) | LISTING, RULES, WAYS, FIRST | **all pass** |
| W4 (own) | LISTING | fails by assertion |
| **G3** (own) | TOPGIT | **only errors** |
| G4, G5, G8 (own) | TOPGIT | fail by assertion |
| **K2** (own) | TWICE | **passes** |
| K3 (own) | TWICE | fails by assertion |
| X1 (own) | MIDRUN; RULES | MIDRUN fails by assertion; RULES passes |
| X2 (own) | START | fails by assertion |
| Z1, Z2 (own) | KIND | fail by assertion |

## The fifteen points, briefly

1. **A.1:** at all three places a process can act, all 9 kinds: a FAIL, no traceback, the run never goes on after a failed listing. The words mid-run are finding 7.
2. **A.2:** finding 6; everything else is refused or read as git reads it, or more strictly.
3. **A.3:** the table above; WOC7's O3 is now caught by TOPGIT.
4. **A.4:** the first rules are kept at every later listing.
   - A rule added and a directory filled: the new file is named as added and unowned at the end. The end counted 414 files at the start's count, i.e. nothing was dropped.
   - Rule taken out: 414. File removed: 413 (the `.gitignore` itself). File made where none: 414. A rule changed to one not read: 414, and only ".gitignore was changed".
5. **A.5:** duplicate keys are caught at every depth; finding 2; finding 11; a missing gate's directory gives 4 FAILs naming M.
6. **A.6/A.7:** mode and empty directory are unseen (stated); with 60 lines after the failure, 40 lines are shown and the failure's own words are not (stated); after `note_the_tree` fails no comparison follows, but `FAILS` holds the failure, so no pass is possible.
7. **A.8:** the writer's KIND test makes the race every time, by faking `isdir` and `listdir`; it does not wait for it. My counts are in the race table.
8. **B:** done above.
9. **C.1/C.3:** not run (they need controls). **C.4:** findings 1 and 10. **C.2:** the claim "discovery found no test" is not so in run 3; gate X ran 150 tests and gate D 270. The probe that found none must have aimed at gate M, which has no tests.
10. **D:** read; agrees.
11. Above.
12. Above.
13. **The runs:**
    - `tests/test_run.py` whole, run 2: "Ran 185 tests in 1367.862s / OK", 16:08:06–16:30:54 CET, load 2.37 at the start and 2.88 at the end.
    - 180 lines end "... ok". The other 5 are tests whose module-level FAIL prints broke the line, and each ends "ok" further down: LISTING (246→256), WAYS (262→269), the OC6 I W2 test (283→285), TOPGIT (289→291), and the OC6 K and O test (293→295).
    - `--hash`: all four gates' two hashes and the as-fetched manifest equal the registry's.
14. **Is the text true:** findings 1, 3, 4, 5, 6, 7, 8.
15. Nothing further.

## What I did not check

- C.1 and C.3 (they need runs with controls).
- What reaches a gate's or a control's child (my probe ran out of time while gate X's own tests ran).
- A process left alive outside its group.
- A real race hitting the link window.

What I ran: runs 2–4 on aibox (run 1 failed to start the tests, a mistake of mine). Everything else I read.

## The question

**After this round, can a file be in the tree that the command neither lists nor names; and can a `.gitignore`, a `.git`, a registry or a process racing the command still end it in a traceback, or in a pass that names nothing, and by which way if so?**

- **Yes:**
  - a file named `build` at the top is listed, but a change to it is never named (finding 8);
  - a change to a top `.git` worktree file is never named (finding 9).
- **No traceback was seen** in any of my runs.
- **A start without `-I` but with `-E` runs a module planted beside the command and can pass** (finding 1).
- **A registry with wrong-shaped `name`, `in_image` or `entered` gives no FAIL** (finding 2). In my runs that ended "part run" (exit 3) only because tests were not run.
