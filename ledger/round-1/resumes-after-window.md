# Resumes after the quiet window of 2026-12-10 (drafted by the lead inside the window, by the Write tool)

Not sent yet. Each is sent by SendMessage to its writer once booking B0907 is released (read in the
TimeSheet's data file), with the clock filled in from `date` at that moment. The common part goes at the
head of every one.

## To record first (the desk's answer, received inside the window; no clock was read)

A message from the session <the desk's session> (the Overseer desk), passing on <project 2>'s lead's
answer to the lead's request of 08:14, word for word in the transcript. In short: answer (a). From 14:30
today to 06:00 on 2026-12-11 our aibox runs may run and finish. On the desktop in that time: idle ssh
clients streaming lines; unpacking a few MB when a run ends; this session's short commands (reading
output, the ledger, a git commit). Nothing else of ours on the desktop in that window: no Docker, WSL,
Python test, build, install, or copy over about 10 MB; anything needing more than a few seconds of
desktop CPU waits until 06:00 or until their release if that comes first. Their sampler records the
desktop's load every 10 s; they will ask through the desk if they see load they cannot account for. If
they release early the desk passes it on. The desk adds nothing; <project 1>'s quiet from 08:25 to
B0907's release is unchanged. A teammate's word on another project's hours, which is what the desk is
for; it is not the owner's approval of anything else.

To measure before relying on it: how large the tree is that `env/run` packs and sends to aibox (the
terms say no copy over about 10 MB), and how many seconds of desktop CPU the packing takes.

## Common part (head of every resume)

The quiet window is over: booking B0907 was released (read at HH:MM). The clock is HH:MM (`date`).

Hours from now:
- **Until 14:30 today:** as before. Desktop: short single commands, `export OPENPHY_NO_DOCKER=1;` at the
  front of every one, no Docker. aibox: your runs through `env/run`, booked in the TimeSheet as
  `OpenPHY/<your name>` when ten minutes or more.
- **From 14:30 today to 06:00 tomorrow** the desktop is booked for another project's timings. By that
  project's leave (through the desk) our aibox runs may run and finish, and on the desktop only this is
  allowed: the idle ssh client of a run, the small unpack when it ends, and short commands (reading
  output, your ledger, a git commit). **No Python test, build or script of more than a second or two on
  the desktop in that time, and no copy over about 10 MB.** Anything else waits or runs in the image on
  aibox. If you cannot keep to that, stop and tell the lead.
- A run you expect to pass an hour: tell the lead before you start it.
- Your last message is your report, complete in itself and headed as before with "complete" added (or
  "part" and what is left). An interim sentence as the last message loses the report.

## OC3 (the one command's writer; worktree OC2, branch one-command-2, at 5aa0d7e)

One busy process on aibox. In this order:

0. `git merge seam-5` in your worktree (the seam is at 87e1856: the budget's sixth round and the plan's
   amendments since 3358a72; no file of yours). If it is not clean, stop and tell me.
1. **New, from the plan's verifier.** `gates/run` starts its Python children without `-B`: `PY` is
   `[sys.executable, "-I"]` (line 52 at 3358a72), so `python -I -B gates/run --no-tests` leaves
   `spec/__pycache__` in the tree (seen three times by the lead and once by the verifier). Mend it: `-B` on
   every child the one command starts; a test that reads every child's command for `-I` and `-B`; and a
   test that runs `--no-tests` on a copy of the tree and finds no `__pycache__` anywhere afterwards. Show
   each test failing with the mend taken out. Search the refusal harness
   (`tests/mutate.py` and what it quotes) for every line you move by this and list each one in your
   report as you did for `cleared()`: the harness is not yours to edit.
2. B for the two tests still without the proof that things ran at once ("a selection can never give a
   pass", "the environment is asked once"): the proof, or a sentence in the test's docstring and the
   README saying the test does not depend on it and why.
3. Limits 7 to 9 of your list gone through: each ends "stated, README line N" or as a sentence you add.
4. The whole of `tests/test_run.py` on the final tree, in the image on aibox (booked). In your report
   give its last lines **and the name of every test that failed or errored in any run you made this
   round**, with what you did about each.
5. `python -I -B gates/run --no-tests` on the desktop before 14:30 (exit 3, no FAIL, and no
   `__pycache__` left). Commit. `git status` clean.

Report: `# OC3 report: the one command, third round, complete`.

## GM5 (gate M's writer; worktree gate-M4, at 58992d6)

One busy process on aibox. In this order:

1. Your 18 new breaks, run (you gave about 6 minutes). A break not caught is mended by a test, not by
   taking the break out.
2. One whole run of the gate's tests on the final tree, in the image.
3. Parcel M's model against the gate as it now is: the gate requires the setting's ten keys. Read
   `model/` (parcel M's own files, not yours to edit) and say, by key, whether what the parcel gives the
   gate has each of the ten in the stated kind; if the passing control is the only thing that exercises
   it, say so. If the parcel's files need a change, write the change out in your report for the lead; do
   not make it.
4. `python -I -B gates/run --hash` on the desktop for the final hash. Commit. `git status` clean.

The whole break run (160 breaks) stays mine; I start it on aibox after your commit, so say in your report
the exact command and what its last line should read.

Report: `# GM5 report: gate M, fifth round, complete`.

## GA7 (gate A's writer; worktree gate-A5)

**Sent only after the lead has merged seam-5 into gate-A5** (the budget file is changed on both sides: its
words for gate A against the budget's later rounds; the lead resolves it, regenerates the targets file
and checks that nothing but gate A's words moved). The message then names the merge commit.

One busy process on aibox. On the merged tree, in your own order of 08:07:

1. The whole suite on aibox (about 25 minutes, booked): the baseline's and the breaks' last lines.
2. `tests/uncovered.py`, and the README's "Untested, by name" line numbers.
3. Every kept run made again by your maker, `pass_tool` and `fail_chain_at_typical` last. Then a second
   fresh run of each compared under the one command's masking: no line may differ. Tell me before the
   two long ones if together they will pass an hour.
4. All eight controls by their registry commands against the kept runs.
5. The sky130 per-arc figures from your own run, in the README where WA6's are quoted now, said to be
   yours.
6. `gates/run --hash` for the final hashes (before 14:30 on the desktop, or in the image after).
7. In your report: how long gate A's eight controls take in all under `--controls=A --jobs 1`.

Report: `# GA7 report: gate A, seventh round, complete`.

## GX6 (gate X's writer; worktree gate-X4, at c32bc58)

**Two workers allowed for the break run** (the lead has counted room on aibox: five writers, two of them
at two processes, and one run of the lead's: eight of twelve logical processors). Everything else one
process.

1. The whole break run on c32bc58 (`env/run -- python3 -I -B calib/gate/tests/breaks.py`), booked. Its
   baseline line and its last line go into the report word for word. Before it, run the unbroken suite
   twice and compare the test names: a break run whose names change between runs proves nothing (this
   happened to another gate this morning).
2. The ten kept runs made again, last, on the committed tree; a second fresh run of each; compared under
   the one command's masking: no line may differ.
3. Commit; the hash again.
4. In your report: how long the ten controls take in all under `--controls=X --jobs 1`.

On your departures: the lead takes the range 2.25 to 6.00 in place of the brief's 1.50 to 4.00, and the
side structure held by the ratio of two copies, as you argue them. They are a change to how the
approved row's control (c) is carried out, so say in `authority.json` and the README, if they do not
already, that the range and the 5/4 ratio were chosen in round 6 after the cheats' margins were computed
(a line chosen after results were seen says so). The lead enters your sentence for
`pass_lines.X.rests_on.doubled_ratio_within_percent` in the budget at the merge and adds the departure
to the plan's amendment A7.

Report: `# GX6 report: gate X round 6, complete`.

## GD7 (gate D's writer; worktree gate-D4, at 74be86d)

**Two processes allowed on aibox** for the kept runs (room counted as above); the break run as its
harness needs, but no more than two.

1. The tests on the final tree (after the `authority.json` edit).
2. The ten kept runs not yet made, `fail_rewrites_files` last and alone with its four files restored.
   A second fresh run is owed only for a sample, compared under the one command's masking with no line
   differing: the passing stub, `fail_order_of_execution` and one stub that fails N1 and L3 together.
   The lead runs `--controls=D --jobs 1` on the merged seam, which compares every registered one.
3. The README lines that hang on those runs.
4. Before the final break run, the unbroken suite twice with the test names compared (your own mend:
   show its output). Then the final break run with `--keep rtl/gate/controls/break_run.txt`. Its
   baseline line and last line go into the report word for word.
5. Final commit, `gates/run --hash`, `git status` clean.
6. **Time, to report and not to act on:** a gate run went from 81 s to about 420 s with L3. Give the
   measured total for gate D's registered controls under `--controls=D --jobs 1` (the deciding run of a
   seam is made that way), and what would cut it and at what cost in what L3 can see (fewer
   configurations simulated on the netlist for the failing stubs whose fault is elsewhere, for
   instance). Cut nothing now.
7. Your "Unverified" item on specify delays: run it if it is a matter of one short simulation;
   otherwise leave it as it stands.

For the merge: the seam's words for the two lock lines and its pass-line hash for D (55068ad5...) are
the seam's; your branch's hash of the pass lines is of your branch's file, as you said. The registry
entries (two removed, four added) are the lead's to enter from your report: repeat them in the final
report with any change.

Report: `# GD7 report: gate D round 7, complete`.

## WL3 (new; the verifier of the mended section 12)

Brief: `brief-WL3.md`. Planting script: scratchpad `round1\plant_l3.py` (four plants, PLAN.md only).
Order: key written, hashed, hash in lead.md; dry run on a throwaway copy (`test_p0a.py` and
`gates/run --no-tests` must stay as they are on the unplanted tree, and the lead says in the ledger that
it ran them or did not); `git archive 87e1856 | tar -x` into `verify\WL3\tree`; plant; `before\approved`
from main (a638535); claims: WL2-report, SB5-report, VSB4-report, VSB5-report, SB6-report. Opus (reading
a plan against a targets file with its own arithmetic is the complex kind). Started first, so that it
ends well before 14:30: its scripts run on the desktop.

## The lead's own, in order

1. Ledger: the window's end, the desk's answer, what was written inside the window.
2. Measure what `env/run` sends (size, seconds).
3. Send OC3, GM5, GX6, GD7. Start WL3.
4. Merge seam-5 into gate-A5; regenerate; check that only gate A's words moved; then send GA7.
5. When GM5 has committed: the whole break run of gate M on aibox (booked; one process).
6. As each final report comes: save it word for word; merge into seam-5 (registry, the budget's words
   where a gate proposes them, the plan's A7 where a departure is new); the tests after every registry
   change; a part run of that gate's controls on aibox; its verifier on a planted copy whose own tests
   were run first.
7. TR4 (the refusal harness) once OC3's changes are on the seam.
8. The deciding run of the seam with controls, `--jobs 1`, on aibox, booked. With gate D's controls at
   about seven minutes each it will run for hours: it is the lead's run, and may now finish in the night.
