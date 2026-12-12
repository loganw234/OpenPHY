Saved by the lead from WL1's message of 2026-12-10 (saved at 07:25 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WL1 is the verifier of the lead's own writing on
the seam branch (brief-WL1.md), on a planted copy.

# WL1 report: the lead's writing on the seam branch

**Verdict: the writing should not go to the main branch as it stands.** The plan misquotes the owner's first answer ("if needed" where he wrote "if unable"). It also gives a wrong figure (416.7 ps where the arithmetic gives 400.0 ps). The one command did not finish, so I have no run result.

## Findings, most serious first

**1. The owner's first answer is misquoted in `PLAN.md`, line 519 (Measured).**
- The plan has: `> Try for 5Gb/s, accepting 2.5 if needed`.
- His message is: `Try for 5Gb/s, accepting 2.5 if unable`.
- "Needed" and "unable" are not the same condition. "If unable" is a test of capacity, which fits the lead's "shown out of reach" reading. "If needed" would permit dropping to 2.5 Gb/s for other reasons.
- The quotation is marked as a quotation, so the reader is told it is his exact words. It must read "if unable".
- It also differs from his second answer ("if able ... if unable"), so the second answer's wording is the one that matches the transcript.

**2. A wrong figure, `PLAN.md` line 532 (Measured).**
- The text says "the clock of 5 Gb/s (1.25 GHz, 416.7 ps to resolve)".
- F2's row (line 683, "half a lane clock period") gives half of 800 ps, which is 400.0 ps, not 416.7 ps.
- 416.7 ps is half the period of 1.2 GHz, which is not a rate in the plan.
- The 333.3 ps for 1.5 GHz is right and agrees with `spec/targets.json`.
- This figure is the lead's own addition and is the one a later gate would take as the 1.25 GHz line.

**3. The second answer's lead's reading is not marked as the lead's, `PLAN.md` lines 537-540 (Measured).**
- The first answer's reading is headed "*The lead's reading ... which is the lead's and not the owner's*".
- The second has no such marking.
- "If 1.5 GHz is shown out of reach, by the same kind of showing as above, the sampler is judged at 1.25 GHz without a further word of his, and he is told" is the lead's rule.
- It is stated as plain fact beside his quotation.
- He said only: "Hold to 6 if able, settling with 5 if unable". The "showing" standard, the "without a further word" and the "told" are all the lead's.
- Even "F2's row stands as written" and "raises no other cell's row" are the lead's judgments.

**4. The plan still carries the settled-looking 2.5 Gb/s commitment (Measured).**
- Line 103 (section 1): "commits its first silicon to the 2.5 Gb/s ...".
- Line 512: the recommendation says first silicon commits to 2.5.
- Line 723 says "the first chip is a 2.5 Gb/s chip", and line 376 says much the same.
- The note at 517 says it overrules the sentences at 103 and 512, but they are left in place.
- A reader of section 1 or of the recommendation is not warned.
- Lines 723 and 376 are conditional, so they are probably fine. The first two should be struck or flagged where they stand.

**5. The reading claims more than he said, and is slightly inconsistent (Measured).**
- "The cell parcels (F1 to F4) are built for and judged at 5 Gb/s at the slow corner" is the lead's.
- It sits awkwardly with the next answer, which keeps F2 at 6 Gb/s. It is marked as the lead's, so this is minor.
- The mid-sentence aside "(added after approval; the kit was not asked)" is unclear: "the kit" is not defined.

**6. Registry entry D lacks `in_image`, `gates/parcels.json`, entry D (Measured).**
- A and X carry `"in_image": true`. D does not.
- D's gate needs iverilog and yosys (`rtl/gate/check.py` lines 436 and 454, with version checks at 765-777).
- `gates/run` uses `in_image` at lines 555 and 624. Without it, D's gate and its own tests run on host Python, and the pinned-environment check is skipped for D.
- Inside the image, which is where the one command runs, this makes no difference. On any host run it would show as "no verdict" or a failure rather than letting something through. It is still an inconsistency with its neighbours.

**7. A `rests_on` quotation is not in the plan, `spec/budget.py` line 377 and `spec/targets.json` (Measured).**
- The entry for `comma_lock_words` says "the plan says only 'within a stated number of words'".
- That phrase is not in `PLAN.md`. A search for "number of words" and "stated number" found nothing, and the D row (line 680) says nothing about lock time.
- The figure 4 is marked as assumed by the lead and is honest about that, but the quoted plan sentence does not exist.
- The wording should be fixed. The 4 and 8 are also not marked "the owner's to overrule", unlike the X entry.

**8. The one command did not finish (Measured).**
- I ran `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run` on my tree. It ran from 05:03 to 07:23, about 2 h 20 min, and printed nothing after the registry line.
- I stopped it myself with TaskStop by the task id I recorded, and released my bookings B0999 and B1008. It would otherwise have run into the quiet window from 08:25.
- No exit code exists, so there is no result for the tests or the gates. The run took far longer than "some minutes".
- Its first lines were all ok: Python 3.12.3, line endings (271 files), as-fetched files, rates, "spec/targets.json is what spec/budget.py writes", standings, interface, and "registry: 4 registered, 6 reserved; gates, hashes, owners, rates and kits agree with the tree".
- That last line means the gate hashes and pass-line hashes agree for M, A, X and D.
- The line after it would be the lead's tests (`tests/`), which `gates/run` runs before the gate tests and which are probably what the time went on. This is Believed, because nothing printed during the wait. Please book and run it as a long run.
- `tree\` is unchanged: `diff -rq` of my pre-run copy against the tree showed no differences.

## Item 1: the owner's two messages

Both are records of `type: user`, `role: user`, string content, not sidechain, not meta, not a compact summary and not a tool result. A queue-operation record of the same text sits just before each, and later records (assistant text, tool results, a compact summary) repeat the words. I take only the `user` string records as his.

| | Transcript (record, time) | Plan's quotation |
|---|---|---|
| First | line 25170, 2026-12-10T10:56:51Z: `Try for 5Gb/s, accepting 2.5 if unable` | `Try for 5Gb/s, accepting 2.5 if needed`, **not exact** |
| Second | line 25885, 2026-12-10T11:14:38Z: `Hold to 6 if able, settling with 5 if unable` | identical, **exact and whole** |

Both messages are one line, so each quotation is whole on its point.

## Other items

**Arithmetic.**
- Half period at 1.25 GHz is 400.0 ps, so the plan's 416.7 ps is wrong (finding 2).
- Half period at 1.5 GHz is 333.3 ps, which is right.
- 4 x 1.25 / 1 = 5 Gb/s and 4 x 1.5 / 1 = 6 Gb/s, which agree with the D6 table.
- The row claims check out: F3 names 2.5 and 5 Gb/s, F4 reads "at each D", F1 is at 1.92 GHz for a 1.25 GHz oscillator, and F2 is at 1.5 GHz.

**`spec/budget.py` and `spec/targets.json` (Measured).**
- `python -I spec/budget.py --check` says "matches", and the one command's own check agrees.
- The D numbers are identical in both files: 4, 8, 5 and 3.
- The numbers 5 and 3 are computed by gate D. The kept run `rtl/gate/controls/pass_stub.txt` shows "longest run 5, largest running digital sum 3".
- The 5 and 3 are correctly worded as computed, not assumed.
- The X `rests_on` wording (factor 1.5 to 3.0, marked "the lead's decision ... the owner's to overrule") agrees with `calib/gate/authority.json` (`factor_hundredths` 150 to 300) and with the gate's checks.
  - Every capacitance structure must move by the factor.
  - The long wire's resistance must stay unchanged.
  - The plate must miss line (a) where a line exists.

**`gates/parcels.json` (Measured).**
- Every gate directory exists, and every control's command names files that exist.
- Every `kept` file exists, and its last line matches its `must` and the registered verdict strings.
- The kept D failures fail for the reasons their names give. For example, `fail_latch` fails on L2 only, the comment and string forgeries on N1, and the dropped error and the self-synchronising checker on P3.
- Every control carries the same keys: `name`, `command`, `must` and `kept`. The new X controls carry `--seed 25`, the same as their neighbours.
- All of D's controls need the image for about 100 seconds each.
- The D "work" file and the `tb/` directory are not yet in the tree. Unmerged parcels' work files are absent for M, A and X as well, so this is consistent.
- A weakness in the registry itself:
  - `gates/run` reads each control's `command`, `must` and `kept` only under `--controls`.
  - A wrong `must`, a missing kept file or a bad command would pass the plain command.
  - This would be worth a plain-run check.

**Small differences (Measured).**
- `tests/test_run.py`:
  - The `skip=` parameter is harmless.
  - The assertion changed from "failed, as it must" to "as it must", which is stronger.
  - A new `assertEqual(code, 1)` and a new exit-zero-with-count test strengthen the tests.
  - Nothing is weakened.
- `spec/profile.py`: the schema-type check now refuses a non-string type instead of crashing on an unhashable one. This is stricter.
- `sim/spice.py`: a docstring for `need=`, which agrees with the code (`measures_of` refuses a missing or twice-held measurement).

**Not checked.**
- The text of the lead's question to the owner (I did not read the transcript beyond the two messages).
- The result of the lead's tests or any gate run.
- The files under `rtl/gate/tests` and the stubs' source line by line.
- `gates/run` beyond the registry code.
