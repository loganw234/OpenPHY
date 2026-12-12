Saved by the lead from PP3's last message of 2026-12-10 after its mend (saved within minutes of its arrival, at
the time the ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. The
mend settles the two things PP3's first report left for the lead (the two machines; the stale count at
PLAN.md 964). Its claims are claims until a verifier has read them.
# PP3 report, the mend

**The commit:** `23fee00`, on branch `public-prep`, on top of `1a915d8`. It changes only `PLAN.md` (A11 and the new lead's note) and `tests/test_plan_amendments.py`. The worktree is clean and nothing was pushed. The run passed: the test on the tree gives 14 OK, and every break failed the test meant to catch it.

## What the two became

**1. The two machines.**
- **The new decision** is at `PLAN.md:1438-1443`, a new A11 bullet, as your decision. It says:
  - the owner's second message leaves to you what is sensitive ("if needed");
  - you count as sensitive the owner's own computer's name and the paths into his user folder, and nothing A10 said is kept;
  - his tools' and method repositories' names, the build machine's name and run times stay, as A10 says, and nothing of A10's first decision is withdrawn;
  - the build machine is the machine the runs are made on (aibox);
  - the owner's own computer is another machine, a Windows computer, whose name is in the history only in four old test fixtures that kept a run's output.
- **The closing sentence** (`PLAN.md:1453-1455`) now refers to that decision. The owner's computer's name is written nowhere.

**2. The note after line 964.**
- **Where:** lines 965-970, a lead's note dated 2026-12-10 with the pointer `(Section 12: A10, A11.)`. The sentence at line 964 itself is unchanged.
- **What it says:**
  - the test now holds the plan in fourteen ways;
  - the seven listed below are the ones from before the public repository was decided;
  - checks 8 to 10 were added on 2026-12-10, in the second round of A10;
  - checks 11 to 13 came with A11;
  - check 14 came with this note and holds the count;
  - the list stops at seven, and the test file's own account at its head describes all fourteen.
- **Why fourteen:** your message says thirteen, but the new check makes it fourteen.

## The new check and its cases

`test_14_the_newest_lead_s_note_on_the_count_of_checks_gives_the_count_this_test_holds` is at line 694, with its docstring item 14 at line 62 and its limits at line 102.

| Rule | Cases |
|---|---|
| Among the lead's notes anywhere in the plan that say "holds the plan in N ways", the newest (latest date, then latest place) gives N | N is read as a number word up to twenty, or as digits; at least one such note must exist |
| N equals the number of `test_` methods in the class | The class's `test_` methods are counted; on a mismatch, the note's line and the list of checks are printed |

## The breaks

Each break was made on a copy in the container's `/tmp`; every test not named stayed ok.

| Break | What caught it |
|---|---|
| 1. "full" made "fill" in message 1 | `test_11` and `test_12` |
| 2. "history" made "histori" in message 2 | `test_11` and `test_12` |
| 3. Message 1 cut short | `test_11` and `test_12` |
| 4. The lead's note at A10 taken out | `test_13` |
| 5. A part-quotation added in quotation marks | `test_12` only |
| 6. An extra quotation block added | `test_12` only |
| 7. The note's "fourteen" made "fifteen" | `test_14`: "15 != 14 : PLAN.md:965: the newest lead's note on the count says 'fifteen' ways…" |
| 8. A `test_15` added without changing the note | `test_14`: "14 != 15 : … says 'fourteen' ways; this test holds 15 checks" |

## The run

There was one start through the gate as PP3:
- **Times:** the gate wait began at 19:20:33 and the slot opened at 19:22:31. `env/run` finished at 19:22:52 with exit 0; in the container it ran from 02:22:35 to 02:22:52 UTC.
- **Load:** 10.63 at the start and 10.64 at the end.
- **The test on the tree:** `Ran 14 tests … OK`.
- **`gates/run --hash`:** M d584157d…, A 96d60a57…, X f6466500…, D b6f7c843…, their pass-line hashes, and `third_party` c20015a2…. All unchanged.
- **`gates/run --no-tests`:** exit 3, last line `part run (the tests were not run): no pass given (5 notes)`, no FAIL.

The full output is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\pp3\run2.out`.

## Unverified

- No verifier has read `23fee00`.
- The full test suite was not run.
- That the history holds the computer's name only in those four fixtures rests on your message, not on a search of the history.
- Check 14 holds only a count. It does not check what the note says about when each check was added.

My ledger entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\PP2.md`, as you asked. A correction is appended after it: the entry gave A11's line numbers wrongly.
