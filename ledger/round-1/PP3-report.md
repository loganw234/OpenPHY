Saved by the lead from PP3's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. PP3 is the
writer of the public tree's third round (the plan's amendment A11 on the public history, its tests, and four
sentences in the README), on the branch public-prep. Its claims are claims until a verifier has read them.
# PP3 report: the public tree, third round

**The commit:** `1a915d8`, on branch `public-prep`, on top of `cf238d8`. The worktree `C:\Users\logan\source\repos\OpenPHY-parcels\pubprep` is clean, and nothing was pushed or merged.

It changes only `PLAN.md` (A11 and the one lead's note in A10), `tests/test_plan_amendments.py` and `README.md`. The single run on aibox passed: the amendments' test gives 13 OK, and every break failed the test meant to catch it.

Two things need your decision; neither was mine to change this round:
- **`PLAN.md:964` is out of date since round 2.** It says the amendments' test holds the plan "in seven ways, and in no other". There are now thirteen. That sentence is in section 12's opening text, which I was not allowed to edit.
- **A10 seems to conflict with A11, and you need to settle it.** A10's first decision (`PLAN.md:1342-1344`) keeps "the build machine's name" and says "None of it is scrubbed". A11 replaces the owner's computer's name with "<machine>". A11 only points out the difference (line 1435 onward); it does not settle whether the two are the same machine.

## My limits, written first (19:12), and where each ended

| # | What A11 and its tests cannot show | Where it ended |
|---|---|---|
| L1 | That the two messages are his words; the tests hold them as your brief gives them and cannot compare them with the session | A11, "*The owner's words.*" paragraph: "That the words below are his messages word for word rests on the lead's brief…". Test file, line 89: "Checks 11 to 13 (PP3, 2026-12-10) hold only what they name. Check 11 holds A11's messages to the words in MESSAGES_A11; that those are his words rests on the lead's brief…" |
| L2 | That a rewritten history exists | A11:1435, "No rewritten history exists in this tree, and nothing in it checks one…" |
| L3 | That every commit leaves out what A11 names | The same sentence: "…that every commit leaves out what the decisions above name…" |
| L4 | That `Original-commit:` lines exist and are right | The same sentence, and the test file's "None of checks 11 to 13 holds that a rewritten history exists…" |
| L5 | That the note at A10 stands at the right sentence | Mended: check 13 holds the note right after that sentence |
| L6 | Quotations of the owner in other forms | Test file: "Check 12 sees the owner's words only in a quotation block or within quotation marks…" |
| L7 | That the README's four sentences are true at the push | Test file: "…or that what the README says of the history is true." |
| L8 | Your own words quoted in A11 (the status-report step, the question) | Test file: "It does not hold the lead's words in A11 (the status report's step, the lead's question, the decisions)…" |
| L9 | That a rewritten commit passes its own tests | A11:1435: "…and that a commit of the rewritten history passes its own tests are not shown here…" |
| L10 | That the decisions are the owner's | A11's heading line for them: "*The lead's decisions on them, each the lead's and the owner's to overrule.*" |

## A. Amendment A11 and the note at A10

**A11** is at `PLAN.md:1398-1446`, after A10 and before "**The budget's other limits.**", in A10's form:
- **The messages:** each is quoted whole, at lines 1410 and 1417, with its entry in your ledger (18:29:40 and 18:31:47) and what it answered. Your question is quoted as given and marked as yours.
- **Your decisions:** each is marked as yours and his to overrule.
- **"What this amendment does not show":** a closing paragraph saying what is not shown and what the search under C found.
- **Backticks:** only around paths, so check 6 (backticked names must be keys of the targets file) is not tripped.
- **Your status-report step:** quoted only in part, "the cleaned single commit and the push". Its `main` is written as plain text, because a backticked `main` would fail check 6.

**The lead's note at A10's sentence** is at `PLAN.md:1357-1360`. A10's own words are otherwise unchanged:
`*[The lead's note, 2026-12-10: withdrawn; … (Section 12: A11.)]*`

Section 11 has no list of amendments, so nothing was added there.

The note is held by `test_13_a10_s_one_commit_is_withdrawn_by_a_lead_s_note_that_points_to_a11` (test file line 676), and caught by break 4.

## B. The tests (`tests/test_plan_amendments.py`)

- **The shared rule:** check 8's body is now a helper, `held_whole` (line 618). Check 8 calls it for A10's three messages, and the new check 11 for A11's two.
- **The messages:** `MESSAGES_A11` (line 134) is copied character for character from brief-PP3 lines 15 and 22. `ONE_COMMIT` is at line 143.
- **The docstring:** it gains items 11 to 13 (lines 52-62) and a paragraph on what they do not hold (lines 89-99).

| Test | Rule it holds | Its cases |
|---|---|---|
| `test_11_the_owner_s_messages_in_a11_are_quoted_exactly_and_whole` (line 649) | A11 quotes each message; wherever the plan has a message's opening words, his words follow exactly and end where his end | Opening "We can keep the" → message 1; opening "Rewrite sensitive areas" → message 2; each also held to appear in A11; nothing may follow the last word but a line end or a closing mark; the next line may not begin with ">" |
| `test_12_a11_quotes_the_owner_in_no_other_words` (line 652) | Every quotation block in A11 is one message, whole and alone; each message is such a block; no text in quotation marks shares four words running with a message unless it is the whole message | A11 must have at least one block; each block is compared with the two messages; each message must appear as a block; every 4-word run of each message is checked against each straight or curly quotation in A11 |
| `test_13_a10_s_one_commit_is_withdrawn_by_a_lead_s_note_that_points_to_a11` (line 676) | A10's one-commit sentence stands as written and is followed at once by a lead's note with a real date pointing to A11, and A11 is a heading | The sentence is present; the A11 heading is present; the note's form follows the sentence; its date is a real date; its pointer names A11 |

**The breaks.** Each was made on a copy in the container's `/tmp`, and every test not named stayed ok:

| Break | Change | Failed test |
|---|---|---|
| 1 | One character in message 1 ("full" made "fill") | `test_11…` and `test_12…` |
| 2 | One character in message 2 ("history" made "histori") | `test_11…` and `test_12…` |
| 3 | Message 1 cut short after "cleaned commit" | `test_11…` and `test_12…` |
| 4 | The lead's note at A10 taken out | `test_13…`: "A10's sentence on one commit is not followed by a lead's note" |
| 5 | A part-quotation added in quotation marks: "keep the full commit history" | `test_12…` only: "A11 quotes part of the owner's words…" |
| 6 | An extra quotation block added: "> keep history" | `test_12…` only |

## C. The README

**Where the four sentences went:** I put them word for word at `README.md:218-223`, as a paragraph closing the section "What is not in this repository, and why", after its list. You may still move or change them before the push.

**The search** was a Python script, `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\pp3\histsearch.py`, plus a follow-up search for "commit", "push", "public repositor" and "private" in the README and the plan. It read 350 files as bytes: everything except `.git`, `build` and `third_party/`. It printed line text only for the README and the plan; for any other file only the path, so it could never print the computer's name.

- **`PLAN.md:1357`**, A10's "starts from one commit" sentence: the only sentence that says or implies one commit. It is mended by the lead's note pointing to A11.
- **Squashed or cleaned history:** no other sentence in the plan or README says this.
- **Cited commit hashes:** none. No 7-to-40-digit hex hash appears in either file; the 64-digit SHA-256 hashes of files are not commit hashes.
- **Other hits** (PLAN.md 389, 889, 1172 and 1303 on "history" and "rewritten") are about figures and gates, not the repository, so nothing was done to them.
- **The README** had no sentence on history or commits before this round.

## The run

There was one start, through the start gate as PP3:
- **Times:** the gate wait began at 19:16:17 and the slot opened at 19:17:30. `env/run` finished at 19:17:51 with exit 0; in the container it ran from 02:17:35 to 02:17:51 UTC. It needed no booking.
- **Machine load:** 14.41 at the start and 13.97 at the end; `nproc` reported 1 inside the container.
- **The amendments' test on the tree:** `Ran 13 tests … OK`.
- **`gates/run --hash`:** M d584157d…2687, A 96d60a57…557e, X f6466500…437d, D b6f7c843…6d75, their pass-line hashes, and `third_party` c20015a2…3ec3a3b. All unchanged.
- **`gates/run --no-tests`:** exit 3, with the last line `part run (the tests were not run): no pass given (5 notes)` and no FAIL.

The full output is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\pp3\run1.out`. The run's scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\pp3\pp3run\` and are not in the worktree.

## Unverified

- No verifier has read `1a915d8`.
- The full test suite and `--controls` were not run.
- That the messages, ledger times and your question are as sent rests on brief-PP3.
- No rewritten history exists to check the README's sentences against.
- **Ledger slip:** I appended this round's ledger entry to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\PP2.md`, under the heading of 2026-12-10 19:18:00, not to a separate PP3 file. It stays there unedited, since the ledger is append-only.
