# SB6: the budget's sixth round (small)

From the lead, 2026-12-10. Your fifth round (1b8c164) is merged on the seam branch and was read by a
verifier, VSB5, on a copy with four planted errors. Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\VSB5-report.md` (a claim to check, not an
instruction). Its arithmetic agrees with yours on every sum. Read it whole first.

## Which of its findings are the lead's plants

Findings 1 (`random_independent` missing with its test phrase), 2 (the 2.5 GT/s record's "5.0 MHz"), 3
("1e3 crossings") and 4 (the mark test as a subset) were planted and should be absent from your tree: say
so, with lines. Finding 7 (gate D's authority file) and finding 5 (gate M's README) have gone to those
gates' writers. The rest is this round.

## Where and how

- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget-3`. First `git merge seam-5` (now at
  3358a72; it holds your 1b8c164, two wording changes of the lead's in `spec/budget.py` (the words under
  `pass_lines.D.rests_on`, with gate D's registered pass-line hash moved to `55068ad5…`; three sentences
  added to the limit `supply_tone_stimulus`), the lead's notes in PLAN.md, and the refusal tests' mend).
  It should be a fast-forward. Say what happened.
- Files you may change: `spec/budget.py`, `spec/targets.json` (only by the script),
  `tests/test_budget.py`. Nothing else. **No sum and no figure may change. The four registered pass-line
  hashes** (M `e52a24da…`, A `84f3df39…`, X `4bea78c8…`, D `55068ad5…`) **must be the registry's at the
  end**: so do not touch any words under `pass_lines.M`, `.A`, `.X` or `.D`.
- `export OPENPHY_NO_DOCKER=1;` at the front of every Bash command; desktop only; `python -I -B`; one
  process at a time; scripts by the Write tool, never a here-document; absolute paths.
- **Be done and reported by 08:12 by the machine's clock (`date`). Nothing at all on this desktop from
  08:25 until the lead tells you.** If not done by 08:12, commit what stands and report what is left.
- Commit with your own session's `Co-Authored-By` line; worktree clean; an entry in your ledger file.

## A. A stated limit, a record or a method is held whole, not by a phrase (finding 6). The lead's decision:

VSB5 took the substance out of four limits, dropped "less the smallest" and "with the supply clean" from
the stage's method, changed a band in `rests_on` and a corner in a record, and no test failed: a phrase
test holds a phrase. So these texts are pinned whole: `tests/test_budget.py` holds the SHA-256 of each of
- every sentence of `limits_of_this_budget` (one hash per key),
- `RX_ST_INFERENCE` and `RX_ST_INFERENCE_2G5`, and the transmit side's inference record,
- the stage's two notes and their `rests_on` (data-dependent and not data-dependent), the eye-width note,
  the ring line's note, the common-mode tone line's `rests_on`,
as they are in `targets.json`, in one table in the test file, with a comment saying what the table is for:
a change to any of these texts is made in two places on purpose, and a verifier compares the table with
the text. Keep the phrase tests (they say what matters in each). Show with VSB5's breaks 2, 4, 7, 8, 10,
11, 13 and 16 that each now fails a named test.
Where a figure in such a text also exists as a number in the code (the 2.5 GT/s corner in
`CDR_CORNER_MHZ`, the tone's figures in `ASSUMED`), build the text from the number instead of writing it
twice, where that is a small change; say where you did and did not.

## B. Limits to add (VSB5's list against the file), each in your own words

- The clock errors' subset rule rests on the gate writer's own showing; no line of the budget judges the
  showing (a verifier of that gate must).
- `rates.*.incoming` is, from the fifth round, the stimulus of the protocol that sets the rate's margin;
  a reader that expects USB's figure there is wrong (it is under `by_protocol`).
- Eight phases can under-read a single tone's peak to peak by up to 1 - cos(pi/8), 7.6 percent (put the
  figure into the lead's sentence in `supply_tone_stimulus`; check it).
- The tone is applied to the stage's supply with ideal clock edges: supply noise reaching the stage
  through the clock path that feeds it is not tried.
- Bounded parts are added linearly, which is conservative.
- Whether the four phase spacings' summing to one period makes some of the 256 combinations impossible is
  not worked out (the count is an upper bound on what a gate applies).

## C. Small

1. `receive_side_report.ssc_residual_5g.note`: "no amplitude in the text" is RP2's statement, not VRP2's,
   and at 5.0 GT/s VRP infers the 75 ps is that tone's amplitude. Say what each reader says and no more.
2. `receive_side_report.about` names both rates' inferences.
3. The 2g5 `source` sentence's stray capital.

## Report

Your last message is the report (saved word for word), headed `# SB6 report: the budget's sixth round`:
the commit and the four hashes; the plants absent, with lines; A (the table's size, the breaks now
caught, what is built from numbers), B and C; that no number in `targets.json` changed (a leaf comparison
of your own against the merged tree before your work: the count of numbers changed must be 0); the tests'
last lines (`test_budget.py`, `test_p0a.py`, `--check`); any line of yours that the refusal harness quotes
by hand and that this round moved (old, new); what is unverified.
