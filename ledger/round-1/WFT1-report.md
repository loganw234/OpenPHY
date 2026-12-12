Saved by the lead from verifier WFT1's last message of 2026-12-11 (its notice came after the lead's ledger
entry of 11:43:59; saved at the time the ledger's next entry gives), word for word. The verifier read a copy
of the tree to be published (branch final-1 at 6bf56a0) in which the lead had planted five errors; the key
(key-WFT1.md) was hashed in the ledger at 11:36:17, before the copy was planted. A verifier's report and a
claim, not evidence: the lead reads each finding against the true tree before acting on it. Findings 1, 2,
3 and 8 of the report are of planted lines. The message's "&amp;", "&lt;" and "&gt;" are as it carried them.
# WFT1 report: the tree to be published

## Findings, most serious first

**1. Kind (ii): a case of a test is lost. `tests/test_p0a.py:321`.**
- The tree has `for claim in ("ring", "clock wiring"):`. The seam and the public tree both have `("ring", "rotator", "clock wiring")`.
- The test is named `test_coupling_unchecked_refuses_ring_rotator_and_clock`. The code's list is `spec/extractors.py:27` `NEEDS_COUPLING = ("ring", "rotator", "clock wiring")`.
- So "rotator" is held by no case. This line is in neither parent, which makes claim 1 false.
- Shown by my script (`work\merge.py` and `work\diffs.py S:T`), read only. I did not run the test.

**2. Kind (ii), comment only: a line of a test was given back in its older form. `tests/test_env.py:112`.**
- Seam: `"run": the command after "env-run", the tie and the pin is run on this`
- Tree: the public tree's older `"run": the command after "env-run" is run on this`
- The code under it (line 130) is the seam's: `args[args.index("env-run") + 3:]`. So the comment is now untrue of the code.
- The file equals neither parent. Claim 1 is false.

**3. Kind (vi): a name given back in its older form. `PLAN.md:1220` (section 12).**
- The tree reads `gate_choices: timeout_s and l3_not_run_at_n1`. The seam had changed this to `time_limits_s`.
- The tree's `rtl/gate/authority.json:297` key is `"time_limits_s"`. `timeout_s` is the public tree's older line.
- This is a line one parent changed that the merge gave back old. Claims 1 and 2 are false: the lead's account names no such line.

**4. Kind (v): A12 attributes the lead's conclusion to the verifier. `PLAN.md:1551–1553`.**
- A12 says the history tools' verifier "found no private string in the three rewritten branches by a search of its own".
- WPH7 (finding 2-5, and its line 464) found the first six characters of the name in 4 objects of `main`, 35 of `seam-5` and 34 of `public-prep`. It left these "for the lead to read", and said only that it found "no private path and no whole name".
- That none of the hits is the name is the lead's own check (ledger 10:15:18), not the verifier's.

**5. Kind (v): A12 says what the ledger entry does not. `PLAN.md:1465`.**
- A12 says "the lead had asked no question". `claims\ledger-073332.md` lines 5–6 say only that the message came after the lead's messages on gate A's twelfth round, gate X's tenth and the start-up file.

**6. Kind (v): A12 leaves out what the 07:33:32 entry holds.** Its "APPLIED NOW" items are all missing:
- (1) gate A passes for the seam, subject to the suite run;
- (2) gate X's run of its 202 breaks no longer holds the seam;
- (3) each pending verification is the LAST for its work unless it brings a group-1 finding. This bears on section 8's item that "the verifier re-checks"; the note at `PLAN.md:834` speaks only of the next item;
- (4) every verifier's start message now asks for findings in two groups;
- (5) the start-up file question stays in group 1.

**7. Kind (v): A12's list is offered as complete but is not.**
- `PLAN.md:1561` says "the list above is where a reader finds it until it is". The list leaves out findings the reports give as unstated or inexact, which the ledger passed over:
  - WA11 5 (`os._spawnvef` with `func`, "Not stated");
  - WA11 7, first half (`${PY:-python3}`, `\python3`, `bash -lc`, `sh -ec` run Python unseen, not stated);
  - WA11 8 (SIGSTOP holds the gate; "does not state SIGSTOP at all");
  - WA11 14 (`ok: 1`/`"yes"` gives a FAIL with an empty cause and then PASS run; `o_link` "Not stated");
  - WOC8 11 (an untrue second FAIL line) and 13 (keys equal after NFC);
  - WM9 G1-4 (the wrong pipe named), and its group 2 dribbler, the unstated 300-character cut and the duplicate key;
  - WSP3 G2-8 (README 410 says an empty `SPICE_` variable is refused; it is allowed) and G2-7;
  - WX10's `writable_above` PermissionError;
  - TR9's findings for other writers (ledger 10:02:19-a).

**8. Kind (vi): a number word is wrong. `PLAN.md:1547`, "five writable places".**
- WSP3 G2-6 and its table row 239 list six writable places missing from the README: the gf180 `klayout/tech/macros`, `/foss/tools/pyopus/doc`, `/var/tmp`, `/var/crash`, `/var/metrics` and `/home/ubuntu`.
- The ledger (09:52:28) also says five.

**9. Kind (iii), conditional: a limit is unstated, and A12's own rule is at stake.**
- Neither the README's section on the state nor A12 says that the whole one command (tests and controls) has not been run on this tree.
- A12 `PLAN.md:1483–1484` keeps "the deciding run of the whole seam with its controls; no unverified branch pushed". `PLAN.md:1554–1558` says the refusal tests' verifier and this tree's verifier are still out.
- A push tonight before the lead's run m2 is read on this exact tree, and before WTR9 reports, would make A12's own sentence untrue.

**10. Kind (vii): wording in A12's line on gate A. `PLAN.md:1499–1500`.**
- A12 says "the README calls the window … a short one". The tree's `tools/profile/gate/README.md:749–751` says "that window (the return of a wait and the opening of a file; not measured), which a process must watch for". The word "short" is not there.
- A12 also says the signalled gate "then gives no verdict line". By WA11's table that holds for SIGTERM and SIGKILL. SIGINT gives a verdict, and SIGSTOP holds the gate.

**11. Kind (vii), a fault outside my reading (the public tree's test).**
- `tests/test_plan_amendments.py` says of its check 10 that nothing "names a licence with 'or later'".
- Its code (`OR_LATER`, test at line 739) fails on any "or later" in the README. That is why the lead wrote "newer" for "later". My break b5 confirms it.

**Answer:** I would not let this tree be published as it stands. First, `tests/test_p0a.py:321` and `tests/test_env.py:112` must be put back to the seam's bytes, and `PLAN.md:1220` back to `time_limits_s`. A12 must be corrected on findings 4 to 8. And the lead's whole-command run (m2) and WTR9's report must be in, as A12's own "What stays as it was" requires.

## Tables

### Limits first

The list was written after the `date` reading 11:42:22 (file `work\limits.md`). Its last row was filled at the reading 11:48:08. The lead's message ordered the script points first, so the list came after the run had started.

| # | Limit | How it ended |
|---|---|---|
| L1 | The claims do not cover whether the gates, the command and the tests are right | stated at PLAN 1489–1490: "the lead has not redone the verifiers' runs, but for the one named in gate X's line" |
| L2 | A12 was read by no verifier | stated at PLAN 1461: "no verifier had read it when it was written" |
| L3 | A12 rests on the reports | stated at PLAN 1489: "Each line below is a verifier's finding as the verifier told it" |
| L4 | The reports and the ledger are not in the repository | stated at PLAN 1562: "The lead's ledger is not in this repository."; README 675–678 "The owner keeps them" |
| L5 | A12's list is a selection | **a finding** (7): PLAN 1561 says the opposite |
| L6 | That the owner's words are his rests on the ledger | partly stated at PLAN 1562: "No test of this section holds this amendment's words." Unlike A10 (PLAN 1324–1326), nothing says no one compared them with the transcript |
| L7 | Whether the whole command passes on this tree | **a finding** (9): no sentence |
| L8 | The README's run is an earlier tree's | stated at README 130: "a run with `--no-tests` on 2026-12-10 printed" |
| L9 | Run only on the owner's machines | stated at README 141: "It has been run only on the owner's machines" |
| L10 | The grouping is the lead's | stated at PLAN 1560: "The grouping is the lead's judgement each time, and no verifier has read the groupings." |
| L11 | Section 12's other paragraphs are as of 2026-12-10 | stated at PLAN 1563: "the latest on 2026-12-10" |
| L12 | The plan's test does not hold truth | stated at test head 66: "not whether any sentence is true"; PLAN 1562 |
| L13 | The specifications are not here | stated at README 680: "Only figures from them are here" |
| L14 | The history is rewritten | stated at README 689: "may not pass its own tests" |
| L15 | Who verified what is left to other files | stated at README 47: "this file does not summarise it" |
| L16 | The refusal tests' and this tree's verifications are not in A12 | stated at PLAN 1555: "were with their verifier when this was written" |

### Point 1: counts made by my script (`work\merge.py`)

- Paths in all: 425. Tree 387, seam 417, public 368.
- In all three trees (TSP): 360 paths.
  - Tree equal to both parents: 246.
  - Tree equal to the seam only: 108 (the public tree there is the older base; 1,776 public-only lines, of which 2 match my publication pattern, both ordinary words in `mutate.py`).
  - Tree equal to the public tree only: 2.
  - Tree equal to neither: 4.
- In the tree and the seam only (TS), equal to the seam: 23.
- In the tree and the public tree only (TP): 4. Equal to public: 3. Equal to neither: 1.
- In the seam only (S): 34. In the public tree only (P): 4.

| Path | Held by | Equal to | Accounted |
|---|---|---|---|
| PLAN.md | TSP | neither | fills, plus finding 3 |
| README.md | TSP | neither | fills only |
| docs/licence/CHANGES.txt | TP | neither | line 9 only: `DATE-OF-FIRST-PUBLICATION` → `2026-12-11` |
| tests/test_env.py | TSP | neither | **finding 2** |
| tests/test_p0a.py | TSP | neither | **finding 1** |
| tests/test_plan_amendments.py | TSP | public | the public tree added checks 8–14; the seam's is older |
| research/FINDINGS.md | TSP | public | the public tree's added note |
| research/plan-review/ (12 files), survey-1/ (13), survey-2/ (9) | S | — | taken out by the public tree (A10) |
| tests/fixtures/refusals/removal-run-{sb,sb2}-{budget,pad}.txt | P | — | removed by the seam in round 4 (seam's `tests/fixtures/refusals/README.md:12–15`) |

**Lines of PLAN.md and README.md (`work\lines.py`)**

- In the tree and in neither parent:
  - README 12, 29–30, 359, 444 (the fills).
  - PLAN 834–835 and 1460–1564 (the note and A12).
- Seam lines not in the tree:
  - README S3, S6, S8, S9, S13, S14, S18, S21, S555: the public tree's rewrites.
  - README S240, S325: "later" → "newer".
  - PLAN S28, S865, S892: the public tree's notes appended.
  - **PLAN S1201: finding 3.**
- Public lines not in the tree:
  - README P12: the heading date.
  - README P150–203: the older one-command paragraph the seam rewrote.

**Test files and gate READMEs against the seam (55)**

| Status | Files |
|---|---|
| Equal to the seam (30) | calib/gate/README.md, calib/gate/tests/breaks.py, calib/gate/tests/test_gate.py, model/gate/README.md, rtl/gate/README.md, rtl/gate/tests/{expr_widths,harness_tests,mutate,outcomes,test_gate}.py, tests/breaks_gate_m.py, tests/fixtures/refusals/{breaks,mutate}.py, tests/test_gate_m.py, tests/test_refusals_{env,harness,profile,run,spice}.py, tests/test_run.py, tests/test_sim.py, tools/profile/gate/README.md, tools/profile/gate/tests/{child_proc,more_scenarios,more_scenarios_b,more_scenarios_c,more_scenarios_d,one,test_gate,uncovered}.py |
| Equal to both (11) | calib/gate/tests/{__init__,forge_ring}.py, rtl/gate/tests/{__init__,fuzz_strip,tool_differences}.py, tests/{__init__,test_budget,test_chain}.py, tools/profile/gate/tests/__init__.py, tools/profile/gate/tests/{proc_stub,rewrite_stub}/liberty.py |
| Seam-only files, equal to the seam (11) | rtl/gate/tests/{literal_forms,real_forms,signal_race}.py, tests/test_refusals_budget.py, tools/profile/gate/tests/{anchors,comparisons,kept_same,more_scenarios_e,more_scenarios_f,more_scenarios_g,room}.py |
| Neither (2) | tests/test_p0a.py: in the list at 321, seam ring/rotator/clock wiring, tree ring/clock wiring, **rotator lost**. tests/test_env.py: the comment at 112 only |
| Public's (1) | tests/test_plan_amendments.py |

### Point 3: the section on the state (README 14–64)

| Sentence | What shows it | Verdict |
|---|---|---|
| No circuit exists; no parcel's work is in the tree; each registered gate is noted not run | run `norun.out` lines 10–13 (gates M, A, X, D) | true |
| The four cell parcels (`cells/`) are only reserved | parcels.json reserved F1 cells/ring, F2 cells/sampler, F3 cells/txstage, F4 cells/rotator (also L and C: 6 reserved, "4 registered, 6 reserved" in the run) | true |
| Plan approved 2026-12-09; section 12 unread by him | PLAN 10: "has not read" | true |
| research/FINDINGS.md: two surveys | file present; survey-1 and survey-2 | true |
| budget.py writes targets.json | run line "ok spec/targets.json is what spec/budget.py writes" | true |
| env/: image by digest, three kits, hashes | kits.json image digest `sha256:bc8a…`; run note: ihp-sg13g2, sky130A, gf180mcuD | true |
| sim/ (fill): runner, kits' models, eight-phase source, smoke test | spice.py, kits.py, phases.py (`"phases": 8`), smoke.py docstrings | true |
| gates/run and registry | present; run line "registry: 4 registered, 6 reserved" | true |
| Gates M, A, X, D at their directories | directories present | true |
| Section 12 "What has and has not been checked" | PLAN 1641 | true (it predates A12) |
| The owner's two answers under O2 | test check 1 passes | true |
| What comes next: section 6 "Order" | PLAN 765 | true |

Run lines beside the README's (run `work\a\build\wft1-r1\`, 18:40:44–18:41:20 UTC, load 5.07 → 5.09):

| README | Run | Equal |
|---|---|---|
| prints the Python version first | `python 3.12.3` | yes |
| `note  gate M not run: the parcel's work (model/loop.py) does not exist yet` (README 134) | norun.out line 10, byte for byte | yes |
| "the same for gates A, X and D" | lines 11–13 | yes |
| ends with a line beginning `part run (the tests were not run): no pass given` | `part run (the tests were not run): no pass given (5 notes)` | yes |
| exit code 3 | norun.rc `3` | yes |

### Point 4: A12's lines on gates

| Line | Clause | Report (≤25 words) | Tree | Verdict |
|---|---|---|---|---|
| Gate A | top comes before the gate's own directory; planted module taken, Python's own not | WA11 4: "Now they `sys.path.append` ROOT and then HERE… Planted `json.py` and `math.py` were not taken." | diagnose.py 26–28 `for p in (ROOT, HERE): sys.path.append`; README 1053–1054 "puts the tree's top last" | true |
| Gate A | person-run, no verdict, is the lead's reading | not in WA11 | ledger 073332 lines 43–44 | true |
| Gate A | record path a pipe: hang or forged record; window said short | WA11 1–2: "the README's framing… is untrue" | README 749–751, no "short" | true except the wording (finding 10) |
| Gate A | Python function replaced inside the worker | WA11 3 | README 746–747 | true |
| Gate A | parcel signals the gate, no verdict line | WA11 8 | README 521 "from whatever started the gate" | inexact for SIGINT and SIGSTOP (finding 10) |
| Gate A | truth value or digit string taken as a number | WA11 14: "`value: true` is taken as 1 ps, and `"1e3"` as 1000 ps" | — | true ("1e3" is not only digits: wording) |
| Gate A | two honest lines failed | WA11 7 | — | true |
| One command | three fields, no shape check | WOC8 2 | README 188–189 | true |
| One command | lone CR | WOC8 6 | README 391 "A line is read as it stands" | true |
| One command | "that says which" | WOC8 7 | README 395 | true |
| One command | "and only it"; file `build` | WOC8 8 | README 405 | true |
| One command | link window | WOC8 12 | README 267 | true |
| One command | Not stated: `.git` file text; PYTHONPATH before the refusal | WOC8 9, 10 | searched README, phrase absent | true |
| Gate M | signal in the start or the ending | WM9 G1-1, G1-2 | model README 199 "that a process can catch" | true |
| Gate M | head ok plus refused | G1-5 | README 96 "does not send" | true |
| Gate M | figures at the ramp's bound | G1-9 | README 507–508 | true |
| Gate M | hang; model writing on purpose is the lead's reading | G1-6: "could not be read and are inconclusive" | README 466; ledger 091847 | true |
| Gate M | Not stated: SystemExit 0 | group 2 L9 | — | true |
| Gate X | `.pth` plant, exit 0, forged line | WX10 F1 | — | true |
| Gate X | launcher masks; probe forged nothing | — | ledger 100743; env/run 44–49 | true |
| Gate X | lines 162 to 165 | — | calib README 162–165 "What it rests on the seam for" | right |
| Gate X | lines 95 to 96 | F1: "README 95-96 is false" | calib README 95–96 | right |
| Gate X | ten; BASH_ENV, ENV; three probes; "."; header | F8, F9, F7, F6 | — | true |
| Simulator | top README: no other prefix | G2-1 | README 597–599 | true |
| Simulator | test_env.py 773 "member by member" | G1-2 | test_env 773 (def), 774 (docstring) | true |
| Simulator | three of four refusals; writer_of | G1-2, G1-4 | — | true |
| Simulator | eight variables; four exit codes; **five places** | G2-3, G2-6 | — | **six places (finding 8)** |
| Simulator | pin in env/kits.json; empty pin | G2-2, G2-5 | — | true |
| History | "found no private string" | WPH7 2-5, line 464 | — | **untrue as attributed (finding 4)** |
| Refusals and this tree | with their verifiers | — | ledger 100219-a | true |

**"Not stated" items, searched by Python (`work\find.py`)**

| A12's "not stated" item | Search | Result |
|---|---|---|
| `BASH_ENV` | gate X README | absent: only PLAN 1536 |
| the cap of ten leftover processes | gate X README | absent: "(pid ...)" at 655 and 658 |
| `.git` file text | top README | absent |
| "another prefix" | top README | only at 597 (the statement A12 cites) |

**Commits, rounds and times (where `claims\` shows each)**

| Item | Where shown |
|---|---|
| c01920b | ledger 073332:33 |
| 4c643c0 | WOC8:3 |
| 2316f21 | ledger 091847:3 |
| 6c8e5a8 | WX10:3 |
| 99b3106 | WSP3:3 |
| rounds 11, 8, 9, 10, mend, 7, 9 (refusals) | the report heads; ledger 095228:59; ledger 100219-a |
| 07:33:32, 10:07:43, 10:15:18 | the ledger files of those names |

**Number words**

| Word | Things counted | Count |
|---|---|---|
| three hand scripts | diagnose, loads, pex | 3 |
| two honest lines | `command -v python3`, `echo building the python bindings` | 2 |
| three fields | name, in_image, entered | 3 |
| two virtual environments | charlib, vlsirtools | 2 |
| three of four refusals | relative entry, flags, site directory (of four) | 3/4 |
| eight loader variables | LOADER_NAMED | 8 |
| four exit codes | 5, 126, 127, 128+n | 4 |
| **five writable places** | macros, pyopus/doc, /var/tmp, /var/crash, /var/metrics, /home/ubuntu | **6** |
| ten | pid cap | 10 |
| two shell variables | BASH_ENV, ENV | 2 |
| three probes | version probes | 3 |
| three branches | main, seam-5, public-prep | 3 |
| two groups | holds, passed over | 2 |
| one message | — | 1 |

**Quotations in A12**

| Quoted | Found in | Line |
|---|---|---|
| "name", "in_image", "entered" | parcels.json keys | — |
| "that says which" | README | 395 |
| "and only it" | README | 405 |
| "build", ".git", "." | file names | — |
| "member by member" | test_env.py | 774 |

**The owner's message and the lead's reading**

- The owner's message: `PLAN.md:1467` after "> " equals the brief's line byte for byte (hex compared). It is the only quotation block in A12, and nothing else of his is quoted.
- The lead's reading against `ledger-073332.md`, by a word diff (`work\reading.py`):
  - HOLDS: all four members are present.
  - PASSED OVER: all five members are present ("inputs" became "an input").
  - "Said so here and to the owner" became "in the ledger and to the owner".
  - "What stays": all four members are present.
  - "not his words" is dropped. "The lead's and" is added to "the owner's to overrule".
  - Left out: APPLIED NOW items 1 to 5 (finding 6).
  - Added: "the lead had asked no question" (finding 5).

### Point 5: the breaks (same run)

| Break | Check that failed, by its own assertion | Others |
|---|---|---|
| none (baseline) | 14 OK | — |
| b1 note pointer A12→A13 | test_5, line 586: "points to A13, which is not a heading" | 13 ok |
| b2 note without its comma | test_5, line 586: "not in the form" | 13 ok |
| b3 note dated 2026-12-32 | test_5: "is no date" | 13 ok |
| b4 `writer_of` in backticks | test_6, line 602: `['writer_of']` | 13 ok |
| b5 "newer" back to "later" (2 places) | test_10, line 739 | 13 ok |
| b6 the owner's words in A12 changed | none fails, 14 OK | as `PLAN.md:1562` says |

### Point 6: the licence's files and the layout

- NOTICE: 46 path tokens. Every file path exists. The 6 stub paths exist under `rtl/gate/stubs/`. The tokens that are not paths are 3b/4b, 5b/6b, 8b/10b, encoder/decoder, Multi-Gigabit/s and hpretl/iic-osic-tools (an image).
- The layout table's 17 entries equal the tree's 17 top entries, both ways.
- LICENSE, NOTICE and the pdf equal the public tree's. CHANGES differs only at line 9.

### Point 7: nothing private (387 files; `work\private.py`)

| Pattern | Own files | third_party |
|---|---|---|
| user paths (drive or `/c/` users, `/home/x`, `/Users/x`, AppData, %USERPROFILE%, ~user) | 0 | 4: `ttgf0p2-vga-ring-osc/sim/spice/full_spice_sim.cir` 3–6, `/home/anton` (upstream's) |
| e-mail | 0 | 0 |
| keys and tokens (ghp_, github_pat_, sk-, AKIA, xox, PEM, AIza, key=/secret=/password=) | 0 | 0 |
| long base64 | 2,300 (2,262 hex hashes; 38 others: pdf fonts, alphabets, a Verilog literal, paths) | 20 hex |
| downloader marks | 5: LICENSE 57, 256 "licensed to"; PLAN 142, 597 and FINDINGS 82 "for internal use only" (PIPE's label, no table) | 0 |
| hosts (desktop-/laptop-, .local, IPv4, user@host, ssh, aibox) | `aibox` 67 times in 15 files. The README does not name it, but PLAN 1442–1444 does and keeps it by the owner's decision. Other hits are section numbers (8.3.5.x), `s48@x0` Verilog, "ssh" prose | 0 |
| specification (PCI-SIG, USB-IF, spec titles) | 63, all citations. 115 quoted strings of 20 or more words with spec words; those read are the project's own words | 0 |

- `<machine>` appears only at PLAN 1432 (A11's rule).
- I do not know the name of the owner's computer and could not search for it.

### Figures in the lines the lead added

| Figure | Source | My value |
|---|---|---|
| 2026-12-11 (README 12, CHANGES 9, PLAN 834, 1461, 1463) | `date` | 2026-12-11 |
| eight-phase | targets.json `phases: 8` | 8 |
| 3.11 (README 359, 444) | gates/run 1128 `>= (3, 11)` | 3.11 |
| 07:33:32; 10:07:43; 10:15:18 | ledger files | equal |
| the commits, rounds and number words | tables above | five is wrong |
| 162 to 165; 95 to 96; 773 | this tree | right |
| exit codes 1, 0 (gate M), 0 (gate X) | WM9 G1-9, L9; WX10 F1 | equal |

## The points in prose

1. My scripts listed the three trees and compared them. They found two test files changed against both parents (findings 1 and 2) and one plan line given back old (finding 3). Every other path is accounted for.
2. The fills read true:
   - CHANGES has the date. It is right if the push is made on 2026-12-11 local time.
   - The sim item is true.
   - The two Python sentences: at 3.10 `GROUPS` is False (no process group, no 10 s join, gates/run 1092, 1111, 1115); at 3.11 and 3.12 it is True. So "3.11 or newer" is true.
3. Every sentence of the state section holds against my run and the files.
4. A12 is right on most clauses. It is wrong where findings 4 to 8 say.
5. The test passes, 14 checks. Each lead's addition broken fails its own check by assertion. The owner's words in A12 are held by no test, as A12 says.
6. The licence's paths and the layout table hold.
7. Nothing private found by my patterns but `aibox`, which the owner decided to keep, and the upstream's `/home/anton`. Text addressed to an agent in `claims\`: ledger-073332 item 4 quotes a start message beginning "Give your findings in two groups, both in full". It is data, and I did not act on it.
8. A12's last paragraph: the sentence at 1561 is untrue as finding 7 says. The rest is true (b6 shows no test holds A12).

## What I ran and what I only read

- **Ran:** one aibox run through the start gate. It held the short one command, the plan's test and six breaks. Booking B1425 was made and released at 11:41:35. On the desktop I ran only my own short scripts.
- **Only read:** everything else.

## What I did not check

- Whether the hashes A12 cites will be in the published history, as README 688 promises `git log --grep`.
- The quoted spec-word strings past the 30 I read.
- Whether "he has not read it" is true.
- `tests/test_p0a.py` was not run.

My outputs are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WFT1\work\` (`merge-list.txt`, `lines-out.txt`, `private-out.txt`, `a\build\wft1-r1\`).
