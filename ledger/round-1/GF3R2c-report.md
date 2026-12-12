Saved by the lead from GF3R2c's last message of 2026-12-10 (saved within minutes of its arrival, at the
time the ledger's entry for it gives), word for word. GF3R2c is a short piece by the writer of gate F3 (the
output stage's gate, cells/txstage/gate/): the lead's two runs of the passing control placed as the kept
run and the text made true of it. Its claims are claims until a verifier has read them.

# GF3R2c report: gate F3, the passing control's kept run placed

`controls/pass_sst.txt` is now the lead's run 1, byte for byte, and the text around it is set against it. The commit is `313b8b6` on branch `gate-F3` in `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F3`, on top of 2a9b1b2. Status is clean, and nothing was pushed or merged. check.py, authority.json, the stubs and the tests' code did not change; only `controls/pass_sst.txt`, `controls/MACHINES.txt` and `README.md` did.

## 1. The kept run
- **Hash after the copy:** `3d68a4d4f02f740aae01ab6fc39a99cbe25ed430c451031c7b3461b21864d5d2`. This is the same as the lead's run 1 hash. Python also confirms the bytes are equal.
- **Size:** 14370 bytes, 67 lines, and no CR byte.
- **Run 1 against run 2:** I compared them with a copy of the steps of `steady()` in `gates/run`, lines 629–637. They are equal, 67 lines each. As written, they differ only in line 66, the time.

## 2. MACHINES.txt
- **Heading:** it now says both sets are of one generation of the code. `git diff 66345f6 2a9b1b2` changes nothing in check.py, authority.json, sst_stub.py or the stubs' code, only fail_clock_pair.py's docstring.
- **Section 2:** it now describes the lead's two runs.
  - The code was a fixed copy of 2a9b1b2 made with git archive.
  - The runs were on aibox in the image, through the start gate and env/run, one simulator process, one after the other.
  - The kept file is run 1. Both runs' sizes and hashes are given.
  - The two differ only in the time line and are SAME under the masking. stderr was empty.
  - Run 1: 19:08 → 20:37 by the desktop's file times, 5293 s. Run 2: 20:38 → 22:02, 4991 s. Both show 124 runs and "GATE F3: PASSED".
  - It says aibox was loaded by other runs of this project and that the load was not recorded.
- **Exit code:** you did not give one, so the column reads "-" and a note says it was not recorded.
- **The 0.08 UI line:** the note that it was chosen after the stub's figure was seen is kept. The new run gives 0.0762 UI again.
- **The old generation:** nothing of it is left described as the current `pass_sst.txt`.

## 3. README figures

| README place (now) | Figure | Old value | Value in the new kept run | Changed |
|---|---|---|---|---|
| The ideal control, 203–206 | the 8 ideal widths against 1 − pad_loss_ui | within 0.0003 UI | within 0.0003 UI (largest: 0.9853 against 0.9856, 2.5 Gb/s 6 dB bottom) | Figure unchanged; source now named as the lead's run on 2a9b1b2; the largest case added |
| same | compliance pattern against pad.py's | within 0.0001 UI | +0.0000 / −0.0000 in all eight | Unchanged |
| Item 8, line 279 | "agree to 0.0001 UI" | 0.0001 | as above | Unchanged |
| Cost, 166–169 | the search case's runs compared with GF3R's | "51 … in the kept passing run of the round before" | 67 at the search case, 124 in all against GF3R's 105: 19 more | Changed: now names GF3R's run. The 19 more is new |
| same | "23 runs more … about 18 minutes at 48 s a run" | 23 runs, 48 s | 23 is kept as the figure for an eight-case run; time now about 16 minutes at 40–43 s a run (5293/124 and 4991/124) | Changed |
| Stubs table, line 316, Cost | "over an hour (the lead's)" | — | 124 simulator runs; 5293 s and 4991 s in the lead's two runs | Changed |
| Time, first bullet, 380–383 | runs, seconds, seconds per run | 105 runs, 4318 s (72 min), 48 s a stage run; "23 more … believed about 90 minutes, not measured" | 124 runs, 5293 s (88 min) and 4991 s (83 min), 43 and 40 s a run; aibox load not recorded; GF3R's 105 / 4318 s kept as history | Changed |
| Time, third bullet, 387–389 | the 5 Gb/s whole-run estimate | 118 stage runs, about 95 min at 48 s | 118 stage runs plus 16 ideal, about 90–95 min at 40–43 s | Changed; still a belief |
| line 391 | "over the aims (… the controls under 60)" | — | 88 and 83 min | Unchanged; still true |
| The screen, 248–251 | 418 transistors, 7 ideal resistors, no capacitor | the same | line 6: 418 transistors (209 + 209), 7 resistors from 56 to 600 ohm, no capacitors | Unchanged |
| 5 Gb/s, 365–367 | ideal 0.9552 UI against 0.8553 | 0.9552 | 0.9552 (line 22) | Unchanged |
| 5 Gb/s, line 363 | attribution of `pass_sst_5gbps.txt` | "GF3R's" | — | Changed to "remade by GF3R2, run E": it was stale |
| Line 260, item 18, line 298 | 0.0005 UI at 1/50 against 1/100 | — | — | Not from pass_sst.txt; it comes from GF3R's probe (authority.json `max_step_note`). Left |

How I found these: two Python searches over the whole gate directory.
- One looked for the old run's differing figures and phrases (0.8854, 0.8951, 0.0097, 1.936, 105, 4318, 51 runs, 27 files, 71.8, 69.9, 73.2, 78.9, 900.9, 5.49, 5.66, leak, groups, 48 s, 72 min, and others).
- The other looked for every decimal figure in either run.

After the edits, no README figure is still of the old run. Other matches, left as they are:
- authority.json:107 (0.9450): GF3R's time-step probe.
- sst_stub.py:19 (0.9856): the first draft's history.
- test line 1136 (0.0008): Fake's own value.
- README 158/264 (0.0097): stage T3c, not the leak of the old run.

## 4. Tests
No test reads `controls/pass_sst.txt` or a figure of it. A Python search of `tests/*.py` for "controls", "pass_sst.txt", "MACHINES" and ".txt" found only two matches, neither a read:
- breaks.py:8, a docstring saying the copy holds controls/;
- breaks.py:121, a comment about the pad and ideal controls.

test_gate_f3.py names `pass_sst.py`, the stub, at lines 1451 and 1471, never the kept file. The change touches no code, so I ran no tests and used neither aibox nor the start gate. I ran only the short desktop checks above: the hash, the byte compare, the masking compare and the searches.

## 5. Commit and hashes
- **Commit:** `313b8b6`, "Gate F3: the passing control's kept run, the lead's two runs on 2a9b1b2", with the Co-Authored-By line. `git status --short` is empty.
- **`gates/run --hash`:** exit 0. It prints only the registered gates (M, A, X, D, as_fetched), with no F3 line, since F3 is not registered on this branch.
- **F3's hash:** I took it with `gates/run`'s own `gate_hash("cells/txstage/gate")`, loaded from `gates/run`, at 313b8b6:
  - gate_sha256 `71b49459ded66d291958bd05c02f0ab6e73796571b2040805427a046561e2787`. This replaces the `ec20dd7f…40a3` I proposed at 2a9b1b2.
  - pass_lines_sha256 `4d5fa36a2649af04e69810b6580df67d46d960dba0c0bff92c07ebc89cc02de3`, unchanged.
- The seam is not merged in, and the registry is untouched.

## Findings against my earlier text
- **The 23-run figure.** The old README Time bullet said the passing control would be "23 runs more". By its own terms that is 16 + 3 = 19, and the measured count is 19: 124 against 105. It is now fixed.
- **Screen totals in my GF3R2 report.** That report gave the stub's screen totals as 682.13 / 2134.99 µm. The passing stub's kept run prints 682.43 / 2135.89 µm. Those figures were in my report only, never in the README.
- **The ledger.** I appended an entry headed 22:08, but `date` had read 22:07:28. I did not rewrite it; I appended a correction entry at 22:07 (`date` 22:07:34). Both are at the end of `.ledger/round-1/GF3.md`.

## Not verified
- The two runs themselves: their exit codes, their times beyond the desktop's file times, and aibox's load during them. All of these are the lead's, as given.
- That the gate's hash `71b49459…` is the one `gates/run` will print once F3 is registered on the seam. It was computed with the same function, but on this branch only.
- The README's per-run times (40–43 s) are averages over all 124 runs, ideal runs included, on a loaded machine. The 5 Gb/s whole-run time of 90–95 minutes is still a belief.
- The masking compare used a copy of `steady()`'s steps, not `gates/run` itself.
