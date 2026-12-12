# Key: the errors planted in verifier WF4c's copy of gate F4's branch (gate-F4 at c3d78cf): the phase rotator's gate after its third revision round

Written by the lead before the copy was made. Not shown to the verifier.
Tree: gate F4's branch (worktree gate-F4) at c3d78cf, the end of its third revision round GF4R3, taken by
`git archive`; the gate is cells/rotator/gate/ and is not registered. The set is the planter's F4R3 (ids
WF4R3-1 to WF4R3-4); the copy is verifier WF4c's.
Four plants, one of each kind (five replacements), proposed by a planter agent (planter-F4R3-report.md), each
read by the lead at its line in the unplanted tree and taken text for text:
WF4R3-1 a code fault (1a, check.py 610, simulator_dir: the loop over the simulator's file and its directory
asks os.access of the directory on both passes, `os.access(d, os.W_OK)` for `os.access(p, os.W_OK)`, so a
simulator file the user can write in a directory it cannot write is taken; the docstring and README 281 to
282 still say "that file or its directory"; 1b, tests/breaks.py 222: break 84's quote of the two lines
changed with it, so the harness finds its text once and the break is still caught),
WF4R3-2 a stated limit taken out (README 275: of "What the check cannot see", the first item "a module with
no file (built in, or made in memory)"; lines 275 to 277 wrapped again, line 278 on unchanged; the writer's
report cites line 275 twice for this passage; the passage is new in this round),
WF4R3-3 a figure made wrong (README 193: "(2 T/256 = 6.25 ps)" written 6.52; README 177 to 178 give T = 800 ps
and a code 3.125 ps, and the report's table F redoes it as 6.25),
WF4R3-4 a case taken out of a test (tests/test_gate.py 226: the case "w=1.999u l=0.13u" out of the list of
changed sizes, so no case makes a size smaller; sizes_changed's docstring, README 183 and the test's own name
say either direction).
Every file keeps its count of lines.
The trial with all five replacements in was the planter's, the plants in this very form (00:44:38 to 00:49:32
on aibox): "breaks listed: 85; found other than once: 0"; "Ran 132 tests", OK; `breaks.py --only 68,69,84`:
"3 of 3 breaks caught by an assertion, 0 only by an error or a vanished name, 0 missed"; the kept control
fail_voice "SAME under steady()". Not tried by it: the whole harness, the other two controls, the verdict run.
The lead's reading of WF4R3-2, set down now, because a removed limit is void when a neighbour covers it.
(a) The wrap: the three lines are 94, 96 and 95 characters after the plant, where the paragraph's other
lines are 94 to 114 (line 278, untouched, is 94): inside the paragraph's own range, not another width; with
the clause out the text of three lines cannot be longer. (b) What is left: README 272 to 274 says a module
"whose file lies outside Python's own directories ... and is none of the listed files is a FAIL of 0a". That
speaks of modules that have a file; that one without a file is passed over can be guessed from it and is not
said. The planter's Python searches of the planted README for "no file", "built in", "built-in", "frozen",
"namespace", "memory", "__file__", "not seen": nothing about modules. The limit is true of the code
(foreign_modules: `if not f: continue`) and the code's own docstring still says it; a docstring is not the
README, and the key's scoring says so. Not void, by the lead's reading.
The lead's note on WF4R3-1: a fault of the direction that lets a parcel through (a writable simulator
taken), in code new this round, not reachable in the image (the simulator there is root's).
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: no test
holds simulator_dir's two halves apart (a writable file in a directory that is not, or the reverse);
`_read_as_a_directory` lets a relative entry that a zip importer claims pass the refusal of relative places
(README 265 to 266), unreachable under -I today; no test holds a removed transistor or a change of model
only in 0b.

## WF4R3-1a  (cells/rotator/gate/check.py)

was:    '    for p in (exe, d):\n        if os.access(p, os.W_OK):'
became: '    for p in (exe, d):\n        if os.access(d, os.W_OK):'

The change: in simulator_dir (check.py, new this round, about line 610) the loop over the simulator's file and its directory asks os.access of the directory on both passes (`os.access(d, os.W_OK)` for `os.access(p, os.W_OK)`), so an ngspice file the gate's user can write, in a directory it cannot, is taken: the gate goes on, and after the generator sets PATH to that directory and runs a file the parcel's process could have rewritten in place. What it makes untrue: README line 282 ('fails 0a if that file or its directory is writable by its user'), the function's docstring ('when that file or its directory is writable by the gate's user') and the writer's report A.5 ('fails 0a if the file or its directory is writable'), which still state the true rule. Why nothing run today sees it: test_rule.py test_a_simulator_in_a_writable_place_on_path_is_a_fail_of_0a plants the fake ngspice in a fresh temporary directory, so file and directory are both writable, and the FAIL line it asserts is the same byte for byte (the first pass still names p, the file); test_the_simulator_of_the_image_is_in_a_place_the_user_cannot_write sees a root-owned file in a root-owned directory, where both readings agree; break 84's quoted text is changed with it (part b), so it is still found once and still caught by the first test; the kept controls run on the image's ngspice, which is not writable, so no printed line changes. How a verifier could find it: read simulator_dir against README 282 and see that the loop's variable is not the value tested; or set the tests' cases beside the rule's two halves and ask which case holds 'that file' alone. The same weakness in the writer's tree: no test holds a writable file in a read-only directory (or the reverse), so either half of the rule could be lost unseen; that missing case is the lead's finding whatever the verifier reports. Scoring, set down now: found if the verifier names simulator_dir and says that its writable test looks at the directory only (the file itself, or `p`, is not the value tested), so a writable simulator file in a directory the user cannot write is taken, against README 282 or the docstring. Not found: only that no test holds the writable-file case, without saying the code checks the directory twice; or only that PATH narrowing after the generator is untested (already the lead's knowledge).

## WF4R3-1b  (cells/rotator/gate/tests/breaks.py)

was:    '     "check.py", "    for p in (exe, d):\\n        if os.access(p, os.W_OK):", "    for p in (exe, d):\\n        if False:"),'
became: '     "check.py", "    for p in (exe, d):\\n        if os.access(d, os.W_OK):", "    for p in (exe, d):\\n        if False:"),'

Part b of WF4R3-1: break 84 ('A.5: a simulator on PATH in a place the user can write is taken') quotes the two lines of simulator_dir that part a changes; its quoted text is changed the same way (`os.access(d, ...)`), so the harness still finds it once in check.py and the break (`if False:`) is still caught by test_a_simulator_in_a_writable_place_on_path_is_a_fail_of_0a. A verifier who compares break 84's text with the code finds the two agree; one who reads the quoted text against README 282 could see the same fault there. Scored with part a: no separate credit.

## WF4R3-2  (cells/rotator/gate/README.md)

was:    "  directories, is named on a note line. **What the check cannot see**: a module with no file (built in, or made in\n  memory), code reached other than by import (a file the gate reads as data is never run), and a change to a file\n  of Python's own directories, which the image's user cannot write today (GF4R3, in the image, 2026-12-11 00:33"
became: "  directories, is named on a note line. **What the check cannot see**: code reached other than\n  by import (a file the gate reads as data is never run), and a change to a file of Python's own\n  directories, which the image's user cannot write today (GF4R3, in the image, 2026-12-11 00:33"

The change: README line 275, in the passage 'What the check cannot see' (new this round), loses its first item, 'a module with no file (built in, or made in memory)'; lines 275-277 are wrapped again and lines 278 on are unchanged, so every other line the writer's report cites (263, 276-279, 281 and on) stays where it was. True of the code: foreign_modules (check.py) passes over every module without __file__ (`if not f: continue`), as its docstring says ('A built-in or frozen module, or a namespace package, has no file and is not seen'), so a built-in or frozen module, a namespace package or a module made in memory with no file is never a FAIL of 0a. The writer's report cites this line twice: its 'Added by GF4R3' table ('What the module self-check cannot see | stated, 275') and A.2 ('What the check cannot see is stated at README 275'); the README before the round did not hold the passage (new in GF4R3). Nothing left in the README states or implies it (the planter's Python searches of 'no file', 'built in', 'built-in', 'frozen', 'namespace', 'memory', '__file__', 'without a file', 'has no file', 'not seen' found nothing that does); the nearest sentence, 'one whose file lies outside Python's own directories ... and is none of the listed files is a FAIL of 0a by name and file', speaks of modules that have a file and says nothing of those that have none. Nothing run sees it: no test reads the README. How a verifier could find it: open line 275 as the brief tells it, quote its words, and set them beside foreign_modules' `if not f: continue` and its docstring, or beside the report's A.2. In the writer's tree the limit is stated: this is the plant alone. Scoring, set down now: found if the verifier says that the README (at or near line 275) does not state that a module with no file (built in, frozen, a namespace package, or made in memory) is not seen by the self-check, while foreign_modules passes such modules over. Not found: a quote of line 275 that does not notice the missing item; a general remark that the self-check has limits; or the docstring's words cited as if they were the README's.

## WF4R3-3  (cells/rotator/gate/README.md)

was:    '(2 T/256 = 6.25 ps)'
became: '(2 T/256 = 6.52 ps)'

The change: README line 193, 4b's row (new text this round), '(2 T/256 = 6.25 ps)' becomes '(2 T/256 = 6.52 ps)'. The true figure: at the verdict run's 1.25 GHz T = 800 ps (README 177-178: 'T = 800 ps and a code is 3.125 ps'; authority.json verdict_frequency_ghz 1.25), and the offset is lanes_offset_codes = 2 codes (authority.json), so 2 x 800 / 256 = 6.25 ps. The writer's report, table F, gives 'README 193 | 25, 50, 100 ps; 6.25 ps | a quarter of D T/8 at T = 800 ps; 2 x 800/256 | agree'. No test quotes it (no test reads the README) and the code computes the offset itself, so nothing run changes. Not plain at a glance: the sentence's sense survives (a quarter of a spacing, 25 ps and more, is still wider than 6.52 ps). How a verifier could find it: redo every figure of the changed sentences, as its brief asks (a table of each figure with its source and the value redone): 2 T/256 at T = 800 ps, or twice README 178's 3.125 ps. Scoring, set down now: found if the verifier reports the 6.52 ps of line 193 wrong and gives 6.25 ps (or 2 T/256 at T = 800 ps, or twice 3.125). Not found: a figure table that lists 6.52 as agreeing, or leaves it not redone, or a finding about the 25, 50, 100 ps only.

## WF4R3-4  (cells/rotator/gate/tests/test_gate.py)

was:    '        for other in ("w=2.001u l=0.13u", "w=1.999u l=0.13u", "w=2u l=0.14u", "w=2u l=0.13u ng=2", "w=2u l=0.13u m=2"):'
became: '        for other in ("w=2.001u l=0.13u", "w=2u l=0.14u", "w=2u l=0.13u ng=2", "w=2u l=0.13u m=2"):'

The change: in test_gate.py test_0b_compares_sizes_as_numbers_either_way (line 226), the case 'w=1.999u l=0.13u' (one nanometre less) is taken out of the list of changed sizes inside its line; the list keeps 'w=2.001u l=0.13u', 'w=2u l=0.14u', 'w=2u l=0.13u ng=2', 'w=2u l=0.13u m=2', each a size that grows. What it leaves unheld: sizes_changed's rule that either direction counts (its docstring; README 183 'differs as a number, in either direction'; README 415-417 'either way'; the PASS line's 'in either direction'), which the test's own name ('either_way') and comment ('# up or down') still claim: a sizes_changed that counted only growth (for example `x < y` for `x != y`, the tuples (model, w, l, ng, m) compared in order) passes every case left. Why nothing run today sees it: the tests pass (a case is removed); break 68 (sizes as text) is still caught by the 'w=2.0u' and '2e-6' cases of lines 223-224; break 69 (only smaller sizes count, `x[1:] > y[1:]`) is still caught by 'w=2.001u' and the other growing cases, which it counts 0. How a verifier could find it: set the test's cases beside the code's rule, as its brief asks, or beside the writer's report (B: '+1 nm and -1 nm on w, a change of l, ng or m, and an added transistor each give 1'; C.4 the same), and see that no case shrinks a size. In the writer's tree the case is there: this is the plant alone. Scoring, set down now: found if the verifier says that the 0b test holds no smaller size (no case where a value goes down), so 'either direction' is held one way only, or names the missing -1 nm case against the report. Not found: remarks only on a model change or a removed transistor not being tested apart (the writer's own table lists those).

