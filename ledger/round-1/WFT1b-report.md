Saved by the lead from verifier WFT1's last message of 2026-12-11 after its second reading (its notice came
after the lead's ledger entry of 11:58:29; saved at the time the ledger's next entry gives), word for word.
The verifier read a second copy of the tree to be published (branch final-1 at 9fe5b7e, amendment A12 mended
on its first report) in which the lead had planted three errors; the key (key-WFT1b.md) was hashed in the
ledger at 11:58:29, before the copy was planted. Its first copy still held the five plants of the first
reading, so what it calls mends at PLAN.md 1220, 1523 and 1558 and in two test files are those plants
no longer there. A verifier's report and a claim, not evidence. The message's "&amp;", "&lt;" and "&gt;" are
as it carried them.
# WFT1b report: the mended tree

The mend answers most of my first findings. It also brings in two new errors in A12, and two smaller faults.

## Group 1

1. **A12 gives gate A's signal results the wrong way round. `tree2\PLAN.md:1512–1513`.**
   - A12 says: "interrupted by it, the gate is held; stopped, it fails by name".
   - The source is WA11's report, lines 64–69, a table from its own runs:
     - SIGSTOP: "held past 60 s (killed by my driver), no FAIL line".
     - SIGINT: "FAIL run the gate stopped on KeyboardInterrupt", "NOT PASSED (fine)".
   - So a stopped gate is held, and an interrupted one fails by name. As written, A12 is untrue about what the gate does when the parcel signals it.
   - I put this in group 1 because the brief's rule says a sentence untrue about what is checked goes there; my doubt is that no verdict changes.
   - The first half of the clause is right: "ended by the signal, the gate prints no verdict line" matches the SIGTERM and SIGKILL rows.

## Group 2

2. **A figure is wrong: "the run of gate X's 220 breaks". `tree2\PLAN.md:1493`.** The ledger, `claims\ledger-073332.md:53`, says "GATE X's whole run of its 202 breaks on 6c8e5a8".
3. **A12 says something no source says, and A12 itself shows it is not so. `tree2\PLAN.md:1487–1489`.**
   - A12 says: "so a mend made after a last verification is read by a verifier only in a later round, not before the seam or the push".
   - The ledger entry (item 3, lines 56–57) says only: "is the LAST for its work unless it brings a finding of the first group". The consequence A12 draws is not in it.
   - A12's own item at 1574 says "The mended text was given to that verifier again". This reading is that verifier reading the mend before the push.
4. **The list of what was mended leaves out two mends. `tree2\PLAN.md:1571–1574`.**
   - The list names gate A's line, the history tools' line, the item on the entry, the sentence before the owner's message, the item itself and the last paragraph.
   - It leaves out the one command's line (1523: "by the verifier's reading, with no run to show it") and the simulator path's line (1558: "five" became "six").
   - The tree also changed outside A12 (`PLAN.md:1220`, `tests/test_env.py`, `tests/test_p0a.py`). That is outside A12's scope, but no sentence of the tree records it.
5. **Limit, partly stated: the lead's six-character search did not cover where the verifier found its hits. `tree2\PLAN.md:1565–1566`.**
   - A12 says what the lead searched: "the seam's files and the three branches' commit messages". The ledger at 10:15:18 agrees: "over the seam's tracked files and the messages".
   - WPH7's hits were "in real objects" of the branches: "4 objects of the rewritten `main`; 35 of `seam-5`; 34 of `public-prep`". Older objects are not the seam's current files.
   - A12 does not say that the lead's "none is the name cut short" covers places other than the verifier's hits.

**Answer:** apart from the lead's whole run and the refusal tests' verifier, I would not let this tree be published as it stands. First, `PLAN.md:1512–1513` must give the signals the right way round ("interrupted by it, it fails by name; stopped, the gate is held"), 1493 must read 202, and the clause at 1487–1489 must come out or be marked as the lead's own inference. The list at 1572–1574 should name every mended line.

## Tables

### Limits first

I wrote the list at the `date` reading 11:59:48 and filled its last row by 11:59:57.

| # | What the mended A12 could leave a reader believing | How it ended |
|---|---|---|
| M1 | that the list of passes is complete | stated at PLAN 1578: "The list above is the lead's selection and is not the whole of what was passed over" |
| M2 | that the whole command passes on this tree | stated at 1582–1584: "Whether the whole one command with its controls passes on the tree that holds this amendment is not recorded in the tree" |
| M3 | that the owner's message was checked against the conversation | stated at 1585–1587: "nobody has compared it with the conversation" |
| M4 | that the lead's six-character search covered the verifier's hits | partly stated at 1565: "The lead searched the seam's files and the three branches' commit messages"; nothing says it did not cover the branches' objects (finding 5) |
| M5 | that the mended lines are all named | **a finding** (4) |
| M6 | that a later mend is never verified before the push | **a finding** (3) |
| M7 | that the refusal tests were verified | stated at 1568–1570: "were with their verifier when this was written" |

### Point 1: the files (my first script on `tree2\`)

- Paths in all: 425. Tree2 387, seam 417, public 368.
- In all three trees: 247 equal to both parents, 109 equal to the seam only, 2 equal to the public tree only, 2 equal to neither.
- In the tree and the seam only: 23, all equal to the seam.
- In the tree and the public tree only: 3 equal to the public tree, 1 equal to neither.
- In the seam only: 34. In the public tree only: 4.
- The paths equal to neither parent are `PLAN.md`, `README.md` and `docs/licence/CHANGES.txt`: the three files claim 1 excepts. The missing paths are the same as in my first reading (34 research files, 4 removal-run files).

`tree\` against `tree2\`: no file added or removed. Three files differ:

| File | Change | Accounted |
|---|---|---|
| `tests/test_env.py` | now equal to the seam | my finding 2, put right |
| `tests/test_p0a.py` | now equal to both parents; "rotator" is back at 321 | my finding 1, put right |
| `PLAN.md` line 1220 | `timeout_s` → `time_limits_s` | my finding 3, put right |
| `PLAN.md` line 1465 | "; the lead had asked no question" removed | my finding 5 |
| `PLAN.md` lines 1486–1495 | new item on what the entry applied | my finding 6, with groups 2 and 3 above |
| `PLAN.md` lines 1509–1515 | gate A's window and signals | my finding 10, with group 1 |
| `PLAN.md` line 1523 | "by the verifier's reading, with no run to show it" | not asked for; true (WOC8 12) |
| `PLAN.md` line 1558 | "six" | my finding 8 |
| `PLAN.md` lines 1563–1567 | history tools | my finding 4, with group 2 item 5 |
| `PLAN.md` lines 1571–1575 | item on this tree | group 2 item 4 |
| `PLAN.md` lines 1578–1588 | what this amendment does not show | my findings 7 and 9 and row L6 |

- Lines of `tree2\PLAN.md` in neither parent: 834–835 (the note in section 8) and 1460–1588 (A12). Nothing else.
- Seam lines not in `tree2\`: three, each one the public tree appended a note to (seam lines 28, 865 and 892).
- Public lines not in `tree2\`: one, `timeout_s` (the seam's change, rightly kept).
- `README.md` is unchanged from `tree\`.

### Point 2: the mended clauses

| Clause in A12 | Source, with line | Source's words and how it says it was shown | Same as the source? | Verdict |
|---|---|---|---|---|
| "followed the lead's messages on … the simulator's start-up file:" (1465) | ledger-073332:5–6 | "after the lead's messages on gate A's twelfth round, gate X's tenth and the start-up file" (the ledger's record) | yes | true |
| "each verification then pending is the last … unless it brings a finding of the first group" (1486–1488) | ledger-073332:56–57 | "is the LAST for its work unless it brings a finding of the first group" (the lead's ruling) | yes, "also the lead's" | true |
| "so a mend made after a last verification is read … only in a later round, not before the seam or the push" (1488–1489) | none | not in the entry | no | **group 2, item 3** |
| "start message … two groups, both in full, a finding the verifier cannot place going in the first" (1489–1491) | ledger-073332:58–63 | "Give your findings in two groups, both in full… a finding you cannot place goes in group 1" (ruling) | yes | true |
| "a matter of the report's form and no leave to look less" (1491–1492) | ledger-073332:59, 62 | "as a matter of the report's form and not of how hard to look"; "it is no leave to look less" | yes | true |
| "gate A's pass, subject to the lead's run of its whole suite" (1492–1493) | ledger-073332:47–49 | "PASSES FOR THE SEAM … subject to one thing still out: the lead's run of its whole suite" (ruling) | yes | true |
| "the run of gate X's 220 breaks no longer holding the seam" (1493) | ledger-073332:53 | "whole run of its 202 breaks … no longer holds the seam" | no | **group 2, item 2** |
| "the question of the simulator's start-up file kept in the first group until its writer had answered" (1493–1494) | ledger-073332:64–65 | "stays in the first group until the simulator path's writer has answered it" | yes | true |
| "the README says a process must watch for the worker's end to hit a window it has not measured" (1509) | tools/profile/gate/README.md:749–751 | "that window (… not measured), which a process must watch for the worker's end to hit" (the README's words) | yes | true |
| "the verifier found that framing untrue" (1509–1510) | WA11:28 | "It worked every time. So the README's framing … is untrue." (its runs) | yes | true |
| "ended by the signal, the gate prints no verdict line" (1512) | WA11:66–67 | "SIGTERM | rc −15, no FAIL line | none"; "SIGKILL | rc −9" (its runs) | yes | true |
| "interrupted by it, the gate is held; stopped, it fails by name" (1512–1513) | WA11:68–69 | "SIGSTOP | held past 60 s"; "SIGINT | 'FAIL run the gate stopped on KeyboardInterrupt'" (its runs) | no, reversed | **group 1** |
| "the README speaks only of signals from whatever started the gate, and not of a stop" (1513) | WA11:71; README 521 | "does not say the parcel's own process can send them, and it does not state SIGSTOP at all" | yes | true |
| "a truth value or a string that reads as a number … is taken as a number" (1514) | WA11:116 | "`value: true` is taken as 1 ps, and `\"1e3\"` as 1000 ps" (its probes) | yes | true |
| "by the verifier's reading, with no run to show it" (1523) | WOC8:97, 100–102 | "reading only; not shown by a run"; "40 rounds × 25 threaded swaps removed 0 outside files" | yes | true |
| "four exit codes and six writable places" (1558) | WSP3:77–80, 239 | "127 … 126 … 128+n … 5"; macros, pyopus/doc, "/var three", /home/ubuntu (its runs) | yes | true |
| "found, by a search of its own … no private path and no whole name" (1563–1564) | WPH7:464 | "My own search found no private path and no whole name." (its search) | yes | true |
| "listed places that hold a part of that name and left them for the lead to read" (1564–1565) | WPH7:81, 87 | "I printed places only. Whether these are an ordinary word or the name cut short is for the lead to read." | yes | true |
| "The lead searched the seam's files and the three branches' commit messages … read every place found: none is the name cut short" (1565–1566) | ledger-101518:44–47 | "Measured by the lead … over the seam's tracked files and the messages … 20 are one ordinary word … None is the name cut short." | yes | true; limit M4 |
| "That is the lead's reading … and no verifier has read it" (1566–1567) | ledger-101518 | the lead's own measure; no verifier is named | yes | true |
| list of mended lines (1572–1574) | `tree\` against `tree2\` diff | my script: 1523 and 1558 also changed | no | **group 2, item 4** |
| "The mended text was given to that verifier again" (1574) | the coordinator's message and this brief | "You are asked for a second, narrow reading of the mended tree." | yes | true |
| "this tree's verifier listed more findings … of gate A, the one command, gate M, the simulator path and gate X, and the refusal tests' writer found more" (1579–1581) | my first report, finding 7 | my reading | yes | true |
| "The lead has not set that list against the reports" (1581) | — | the lead's own statement; no source can show it | — | not refutable |
| "not recorded in the tree: the lead's run … is recorded in the ledger" (1583–1584) | ledger-100743:27–30 | "run m2 … It is the deciding run only if no file of the tree changes after it" | yes | true; m2 ran on the earlier tree, and A12 says the run is on the tree "as it is to be published" (forward-looking) |
| "a verifier compared it with the lead's own copy of it, and nobody has compared it with the conversation" (1585–1587) | my first report, point 4 | I compared it byte for byte with the brief's line and ledger-073332:8 (a script) | yes | true |

Figures in the mended lines:

| Figure | Read from | My value |
|---|---|---|
| 220 | ledger-073332:53 | **202** |
| six writable places | WSP3:239 | 6 |
| four exit codes | WSP3:77 | 4 |
| two groups | ledger-073332:59 | 2 |
| three rewritten branches | WPH7:353–357 | 3 |
| 10:15:18 | ledger-101518 | equal |
| gate A's twelfth round, gate X's tenth | ledger-073332:5 | equal |

### Point 3: my first findings

| Finding | Sentence of A12 that answers it now | Answered? |
|---|---|---|
| 4 | "found … no private path and no whole name …; it listed places … for the lead to read. … That is the lead's reading" | yes |
| 5 | 1465 now ends at "the simulator's start-up file:" | yes |
| 6 | 1486–1495, "What the same entry applied from then on …" | yes, but with errors (group 2, items 2 and 3) |
| 7 | 1578: "The list above is the lead's selection and is not the whole" | yes |
| 9 | 1582–1584: "is not recorded in the tree" | yes. "No unverified branch pushed" remains the lead's to keep |
| 10 | 1509–1513 | the window: yes. The signals: **no** (group 1) |
| L6 | 1585–1587: "nobody has compared it with the conversation" | yes |
| 1 | `tests/test_p0a.py:321` has "rotator" again | put right |
| 2 | `tests/test_env.py` is equal to the seam | put right |
| 3 | `PLAN.md:1220` reads `time_limits_s` | put right |
| 8 | 1558 reads "six" | put right |

### Point 4: what the mend took out

| Clause in `tree\` | Where it went |
|---|---|
| "the lead had asked no question" | taken out because it was untrue (finding 5) |
| "the README calls the window … a short one" | reworded, true (finding 10) |
| "which then gives no verdict line" | reworded, **wrongly** (group 1) |
| "a string of digits" | reworded, true |
| "five writable places" | "six" (finding 8) |
| "found no private string in the three rewritten branches" | reworded, true (finding 4) |
| "That report too is in the lead's ledger and not here." | now "Both reports are in the lead's ledger and not here." |
| "the list above is where a reader finds it until it is" | taken out because it was untrue (finding 7) |
| "The lead's ledger is not in this repository." | found again at 1582 |
| "No test of this section holds this amendment's words." | found again at 1584–1585 |
| "The other paragraphs … the latest on 2026-12-10 …" | found again at 1587–1588 |

### Point 5: the run

One start through the start gate, run `work\c\build\wft1b-r1\`, 18:59:25–18:59:53 UTC, load 4.81 at the start and 5.44 at the end. It took under a minute, so I made no booking.

| Command | Last lines | Exit code |
|---|---|---|
| `python3 -I gates/run --no-tests` | "ok    at the end of the run: 387 files, each with its owner, …", then "part run (the tests were not run): no pass given (5 notes)" | 3 |
| the plan's test, as its head says to run it | "Ran 14 tests in 0.394s", "OK" | 0 |

## What I did not check, and what I ran

- **Not checked:** whether the lead's six-character places are really ordinary words (I cannot see the name); the lead's run m2 and WTR9, which are outside this reading.
- **Ran:** the run above on aibox, and on the desktop my own short scripts: the merge script on `tree2\`, the comparison of `tree\` with `tree2\`, and the line diffs of `PLAN.md`.
- **Only read:** everything else.

The run's outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WFT1\work\c\build\wft1b-r1\`; the path list is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WFT1\work\merge-list2.txt`.
