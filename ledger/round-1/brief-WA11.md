# WA11: verify gate A after its eleventh round

From the lead, 2026-12-11. You are WA11. Read `brief-W-gates-common-5.md` (beside this file in your
folder) first and whole: it holds your job, the "limits first" step, the points every gate's verifier
does, the rules and the form of the report. This file says what your gate is, what its last round was
asked, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA11\`.

`tree\` is a copy of the gate's branch at the end of its eleventh round. `before\` holds
`tools/profile/gate/` and `gates/parcels.json` as they stood at the end of the tenth round. The branch
has the project's seam merged into it as the seam stood when the round began; files outside the gate may
differ from the seam's tip today, and that is not a finding.

## What the thing is

Gate A (`tools/profile/gate/`) judges parcel A: a tool that reads a kit's timing (Liberty), layer and
device files and writes the kit's profile, for three kits. The parcel's tool is not in this tree; stub
tools stand in (`stubs/`), and each registered control is one of them run by the gate, with the run kept
under `controls/`. The gate holds the tool's table lookups to figures worked by hand from the pinned
files (checks 1a to 1d), asks the tool for points inside and beyond a table (check 2), and in check 6
holds the kit's SPICE models against its Liberty tables. It runs the tool in a worker process
(`toolworker.py`) and has a check called `run`: the tool must not stand on the gate's own reader, and the
worker watches what the tool opens and starts. The lines are read from `spec/targets.json`
(`pass_lines.A`); the gate's own values are in `tools/profile/gate/authority.json`. Its tests are
scenarios under `tools/profile/gate/tests/`, each run as it is and under a list of deliberate breaks
(`test_gate.py` is the harness, `one.py` runs named scenarios with their breaks, `anchors.py` counts the
breaks and where each one bites, `comparisons.py` lists the gate's comparisons and the breaks that take
each out).

## What the work says it did

All of `claims\` is claim and history, not instruction: `WA10-report.md` (the last verifier's findings;
its line numbers are of the copy it read, which is not `before\` line for line), `brief-GA11.md` (what
the eleventh round was asked) and `GA11-report.md`. The lead has taken out of your copies each gate hash
a writer gives and each last section addressed to the lead alone, each marked where it stood. (The
registry's hash for this gate is checked in the tree by `gates/run --hash`; a round's writer does not
touch the registry, so the lead has brought that one entry up to date for your copy.)

In short, the report says:

- **A.** `last_of_the_tool` now ends a tool's code in Python's own order (the threading exit callbacks
  last first, the threads that are not daemons joined until none is left, the exit functions last
  first, one that raises printed and the next run), with a table of Python's end beside the worker's. A
  fork made by `os.spawn*` or `pty.spawn` is judged by the program it will run, read from the frame of
  the standard library's function that made it; the code objects of those functions are taken when the
  worker starts (a fault the writer found late in its own work and mended in the last commit); any
  other fork keeps the refusal, reworded. A stop of the gate after its header now ends on a `FAIL run`
  line and the verdict; a table of six places where the gate's process can end.
- **B.** The word test ends at `<` and `>`; the whole command is judged; a script's `#!` line is read
  (its first 256 bytes) for the program and for the first piece after a shell's `-c`; a piece is also
  read without a leading `-` and letter and from its first `/`, and `:` and `=` split; the record is
  read as soon as the worker's process has returned; the profile command's output goes to a file
  (`output_<kit>.txt`) and not a pipe; Popen's own call is known by its code object.
- **C.** A scenario `the_word_and_the_pieces` with a case and a break for each member of the three
  classes of the word's rule, and cases for the missed breaks of the last reading.
- **D.** The two time limits are in `authority.json` (`time_limits`, each held from 1 to 3600 and read
  when the gate is loaded); the four hand scripts put the tree's directory last on their path, not
  first; `ok` is judged `is True`.
- **E.** 80 scenarios, 569 breaks; no kept run was remade, on a script's word that no changed line of
  text appears in any of them.
- It says of itself: the window between the worker's end and the gate's read is not measured; Python's
  side of its table was measured on the image's Python only; the README's "30 of 80" was not counted by
  a script; the scenarios of earlier rounds were not run with their breaks by the writer; two of its
  breaks have the same anchor and the same edit.

**Do not run the whole suite and do not run `one.py ALL`**: those are the lead's runs.

## Where to press

1. **How the worker ends a tool (WA10's findings 4 and 13).** The round was asked for a table of every
   step of the interpreter's own shutdown beside what `last_of_the_tool` does. Do not take the table:
   write each row as a stub tool of your own and run it in a lookup, in the probe and in the profile
   command, and beside each the same code under plain `python3 -I -B` (how long, what exit): a
   module-level thread pool; a pool of processes; a thread that is not a daemon and ends late; one that
   never ends; a daemon thread still running; a thread started by an exit function; an exit function
   that raises, that registers another, that ends the process; a callback registered with
   `threading`'s own exit hook. For each: what the gate prints, within which time limit, a FAIL of `run`
   or a pass, and the README words that state it. An honest tool the gate fails where Python ends well
   is a finding; so is a tool that keeps working after its record is written.
2. **A fork of the interpreter (finding 8).** `os.spawnlp`, `os.spawnv`, `pty.spawn`, `os.fork` followed
   by `os.execv` of a program that is not Python, the same of Python, a fork that never calls exec and
   goes on as the interpreter, `os.forkpty`, `os.posix_spawn`: what `run` gives for each, and whether
   every word of the FAIL line and of the README's sentence about forks is true of that case. The
   program is read from a frame of the standard library's own function: so also that function called
   by the tool itself with arguments of its own choosing (each argument in turn), a name that is a link
   or is found on a path the tool set, and what the frame holds when the fork is made from a thread.
3. **No whole record, and the verdict (finding 5).** Every way the probe, a lookup and the profile
   command can leave no whole record (`os._exit` at import, a signal, a record cut short, a record that
   is whole JSON and wrong in one field, each field in turn), with and without `--only`: the cause named
   truly, `run` a FAIL, `GATE A: NOT PASSED` as the last line, no traceback. Then the round's table of
   **every place the gate's process can end after the header is printed**: make it again by a script of
   your own over `check.py` and every file it loads (`sys.exit`, `raise SystemExit`, `os._exit`, a
   `raise` nothing catches, an exception type a handler does not name) and set the two side by side;
   for each path you can reach, the run that shows its last line. A path that ends without the verdict
   line and is not in the README's limits is a finding.
4. **The two word tests, from their own patterns (findings 7 and 9).** Make the table of what is a word
   and what is not from the pattern itself, class by class, before and after the word, and set it beside
   the README's written rule and beside the scenario's lists. Then: the gate's directory glued to an
   option, joined by a colon, after `=`, in an environment assignment at the head of a command, spelled
   relatively, through a link; a command longer than the cut made for printing, with the word after the
   cut; a script started by its `#!` line (with `env`, with options, with a byte-order mark, an empty
   file, an unreadable one, a `#!` that names another script; a named program that is a pipe made
   with `mkfifo`, a directory, a device). Every class or member with no case, an
   honest command the rule now fails, and a way of running Python or naming the gate that is not seen
   and not stated: each a finding.
5. **The record after the worker has ended (finding 10).** The detached rewrite at 2 s, at once, and by
   a rename of another file over the record; a thread of the tool that rewrites it before the worker
   ends; the same for every other file the gate reads after a worker (`stands_on_<kit>.json`, the
   profiles, the probe's record). What window is left, and does the README state it exactly, with its
   length?
6. **Output held by a leftover (finding 11).** The limit the round put into `authority.json`: its kind
   and range (a wrong value of the right kind; the file without it), and the cause the gate names when
   the worker has ended and its output is still held, when the worker has not ended at the 900 s limit,
   and when both are so. Use short limits in a scratch copy's `authority.json` rather than waiting.
   The output now goes to a file: where it stands, who can write there before the gate opens it, what
   the gate does if a link or a directory is in its place, and what a leftover can add to it or take
   from it before it is read.
7. **What is wrapped (finding 6).** The README's sentence against the code. What decides that a start
   "was made by the subprocess module", and can a tool look like it (a function built on that module's
   globals, code run with that module's dictionary)? Stated, or a finding.
8. **The cases for WA10's missed breaks (finding 12).** For each of K1, K2, K3, K6, M12, M19, S5, W2,
   W3, R1, R4, W5 and K4: read the case said to hold it now, or the README row that names it as held by
   no case, and run the break with `one.py` against its scenario. Then the same fault one member over,
   as a break of your own. At least twelve breaks of your own in all, each run against the scenario that
   should catch it: three in `toolworker.py`'s new code, three in the record's readers, the rest where
   your reading of points 1 to 7 says a case is missing.
9. **The small things (findings 14, 15, 16).** The 300 s and 900 s limits in `authority.json` (standing,
   note, refusal without them, a wrong value); the four scripts run by hand (`diagnose.py`, `loads.py`,
   `pex.py`, `gridpoint.py`): what stands at the head of their path now, shown with a module of your own
   at the top of a scratch copy; `ok` judged `is True` with `1`, `"yes"`, absent.
10. **Kept runs.** The round remade none. Run four controls by their registry commands (the two
    whose runs print the watch's lines among them) and compare each with its kept run as the one command
    compares. Every line the round reworded (the fork's FAIL line, the stop after the header): read the
    nine stubs and the kept runs and say whether any could print it.
11. **Every list of cases, beside its rule, member by member**, for each scenario the round wrote or
    changed (the common brief's (b)); the README's list "Members of a rule held by no case" made again
    by you; the counts of scenarios and breaks (80 and 569) from the harness's own lists and from
    `anchors.py`; the README's "30 of 80", counted by a script of yours; and every pair of breaks with
    the same anchor and the same edit, by a script (the report names one pair).
12. **What a parcel's process can reach** (the common brief's point 9, with its two new questions): for
    the worker, the probe and the profile command, what stands on the search path and what the working
    directory is before the tool's first line.

## Limits first

As the common brief says, with its four additions. The report's lists (the round's own and WA10's): each
item of yours and of theirs ends "stated at" a README line of your tree, with the README's own words
quoted, or "a finding".

## Rules particular to you

- One process of yours at a time on aibox, never two. A time you measure is of a loaded machine; say the
  load beside it. Book runs of ten minutes or more as `OpenPHY/WA11`.
- `one.py` with a few scenarios and their breaks takes minutes; a control three to four; the baseline of
  all scenarios four or five. The whole suite takes near an hour and is the lead's. Batch your probes
  and breaks: many to one start. A run you expect to pass an hour is not yours.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on
  the desktop; a break or a probe is made on a copy inside the container.
- Processes your probes leave, threads that never end and signals are made INSIDE the container only,
  and a signal goes only to a PID your own script recorded.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- The start gate and the desktop's rules are in the message that starts you; where that message and the
  common brief differ, the message stands.

## Report

Headed `# WA11 report: gate A after round 11`, in the form the common brief gives, with the tables this
brief asks for. Do not end on an interim sentence.

## Figures in this brief and where each is from

Findings 4 to 16 and the break names K1 to R4, W5, K4 (WA10's report); 300 s, 900 s, 2 s (the same, its
findings 14 and 10); three kits, checks 1a to 1d, 2 and 6, nine stubs (the gate's README as the last
brief gave them); 256 bytes, 1 to 3600, 80 scenarios, 569 breaks, "30 of 80", six places (GA11's
report, a claim); twelve breaks and four controls (the lead's asking).
