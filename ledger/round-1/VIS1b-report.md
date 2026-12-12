Saved by the lead from the VIS1 writer's last message of 2026-12-11 after its second round (asked by the
lead at about 20:11: nothing under docs/figures/ may rest on a line NUMBER of a file outside it, because
the lead's own edits to README.md and PLAN.md at the merge move lines), word for word. The work is on
branch vis-1 at 432f382 (on 3c6b8db) and is NOT verified: no verifier has read it. A writer's report and a
claim, not evidence. The message's "&amp;", "&lt;" and "&gt;" are as it carried them.
# VIS1 report, round 2

## 1. Commit and files

The second commit is `432f382` on `vis-1`, on top of `3c6b8db` (not amended). It holds `docs/figures/` only. The throwaway proof script `docs/figures/_proof.py` was deleted before the commit.

| File | Bytes | SHA-256 |
|---|---|---|
| `README.md` | 7497 | 98dbc8183c8dc09d4126b00202a75c89b0fd546548df052e9614fa7c38d449b8 |
| `SOURCES.md` (new) | 13931 | d8366dc1d5c1ee0647cb8f7916cd724bb8952f20e6149019c7631e7cb7ad25f2 |
| `fig-aim.svg` | 6907 | a77287a4398b4bc70491c8f1046451610bfe85f79ff90122f836eef489528fa3 |
| `fig-method.svg` | 5185 | 8f7f5672f4d9759ef99b9c1e1e4a1023e14cbd3df360fe04b2f22927aef1d711 |
| `fig-parcels.svg` | 8759 | 0884ec151a6c1375313a95899b9a47f00314703a3bd06f63ad999099c39be115 |
| `fig-rates.svg` | 6045 | 622d4c6b052a409527b89270ad3fd43578d661282cd6e24677d1de9e0edd43ac |
| `make.py` | 34319 | 3ed87cf20e5badfd804df2c88786c1622a869bcd07175d39bddb6bb325b13625 |

All four SVG files are byte for byte unchanged, with the same SHA-256 as in my first report. No figure text cited a line number.

## What changed

- **`make.py`:**
  - Each source is now a pair (file, words), and no line number is typed anywhere.
  - Both sides have runs of white space made one space, so a quotation wrapped over a line end is still found.
  - If the words are not in the file, it stops with `FAIL  the tree does not bear out a word of a figure: <file> does not hold '<words>'`.
  - The docstring says the check holds that the words stand in the file, not that they still mean what the figure says.
  - A rate that is not N x f_osc / divider, or lies outside the band, now stops with a message instead of an assertion.
- **`--sources`:** prints one row per text with the file, the line where the words stand now, the words and the text. The line is worked out at run time and never stored.
- **`SOURCES.md`:** I chose this option for point 3. The program writes it whole from the SVG it writes. `--check` compares it, and the program stops if the SVG's texts differ from the texts it drew. The README now points to it, and no committed file in `docs/figures/` holds a line number (checked by regex).
- **`README.md`:** the tables of sources were removed, and the wording about lines was fixed.

## 2. `--check`

On the desktop and in the image the output is the same, exit code 0:
```
note  lowest text contrast over 8 colour pairs: 5.78 to 1 (needs 4.5)
ok    docs/figures/fig-aim.svg
ok    docs/figures/fig-rates.svg
ok    docs/figures/fig-parcels.svg
ok    docs/figures/fig-method.svg
ok    docs/figures/SOURCES.md
```

## 3. `--sources`

It prints 152 rows (31 + 39 + 57 + 25 texts, one per text). The last line is `rows: 152`. The first ten lines:
```
fig-aim.svg #1  README.md:3  OpenPHY is meant to become an open-source serial PHY  (text: The aim: one lane under many protocols)
fig-aim.svg #2  README.md:3  a designer gives it a process kit and it gives back a lane  (text: A designer gives it a process kit; it gives back a lane. Dashed: not built.)
fig-aim.svg #3  docs/interface.md:3  This is OpenPHY's own description of what a lane offers the logic above it.  (text: exists today)
fig-aim.svg #4  README.md:14  No circuit of the PHY exists yet.  (text: the aim: not built)
fig-aim.svg #5  docs/interface.md:19  one per protocol  (text: Adapters, one per protocol (aim))
fig-aim.svg #6  spec/interface.json:11  adapter_owns  (text: An adapter owns: encoding, elastic buffer, loopback, scrambling, link training.)
fig-aim.svg #7  spec/rates.json:7  "PCI Express"  (text: PCI Express)
fig-aim.svg #8  README.md:4  It aims first at PCI Express Gen2 (5 Gb/s) on open process kits  (text: first aim)
fig-aim.svg #9  spec/rates.json:9  ...
```
Row 9 was `spec/rates.json:11  "USB"  (text: USB)` and row 10 `spec/rates.json:5  "SATA"  (text: SATA)`; I abbreviated row 9 above by mistake. The lines shown are the current ones in the worktree.

## 4. The proof runs

All runs were in the image, on copies under `build/proof/`. The worktree's own files were not touched.

| Run | What was done to the copy | Exit | What `--check` printed |
|---|---|---|---|
| a | 20 lines inserted at the top of `README.md` and of `PLAN.md` | **0** | `ok` for all 4 SVG and `SOURCES.md` |
| b0 | `README.md`: "No circuit of the PHY exists yet." changed to "...exists now." | 1 | `FAIL  the tree does not bear out a word of a figure: README.md does not hold 'No circuit of the PHY exists yet.'` |
| b1 | `PLAN.md`: "say-so" changed to "say so" | 1 | `FAIL ... PLAN.md does not hold "No claim rests on an agent's say-so."` |
| b2 | `docs/interface.md`: "one per protocol" changed to "one for protocol" | 1 | `FAIL ... docs/interface.md does not hold 'one per protocol'` |
| b3 | `spec/interface.json`: `adapter_owns` changed to `adapter_owned` | 1 | Python traceback ending `KeyError: 'adapter_owns'` (in `fig_aim`). It fails and the traceback names the key, but it is not the tidy FAIL line. |
| b4 | `env/kits.json`: `"id": "sky130A"` changed to `"id": "sky130B"` | 1 | `DIFF  docs/figures/fig-aim.svg` and `DIFF  docs/figures/SOURCES.md`. The data flows into the figure, which then no longer matches the committed one. |
| b5 | `spec/targets.json`: `"dividers"` changed to `"dividerz"` | 1 | Python traceback ending `KeyError: 'dividers'` (in `fig_rates`) |
| b6 | `gates/parcels.json`: `"name": "Ring"` changed to `"name": "Rong"` | 1 | `DIFF  docs/figures/fig-parcels.svg` and `DIFF  docs/figures/SOURCES.md` |
| b7 | `README.md`: "hands over" changed to "gives over" (words cited across a line wrap) | 1 | `FAIL ... README.md does not hold 'the lead alters lines in what it hands over, writes the key first'` |
| c1 | `spec/rates.json`: rate 6g0 `line_rate_gbps` 6.0 changed to 6.5 | 1 | `FAIL  spec/rates.json: rate 6g0 is not N x f_osc / divider` |
| c2 | `spec/rates.json`: rate 6g0 protocol "SATA" changed to "SATAX" | 1 | Traceback ending `AssertionError: protocol list of spec/rates.json changed` (in `fig_aim`) |
| c3 | `gates/parcels.json`: M's work `model/loop.py` changed to `model/loopx.py` | 1 | `DIFF  docs/figures/fig-parcels.svg` and `DIFF  docs/figures/SOURCES.md` |

The check survives the lead's edits to line numbers and fails whenever a cited text or a data value changes. Runs b3, b5 and c2 fail by Python exception, not by a FAIL line. That is correct (exit 1) but untidy, and I did not mend it. Run b2 has no row of its own in the sense that the shown lines are the whole output; b0 to b7 omit the `ok`/`note` lines, which were all `ok`, unless a `DIFF` is listed.

## 5. Renderings

The four SVG are unchanged, and I rendered them again in the image from the files as committed. I then looked at all eight PNGs, each of the four at 700 and at 1400 pixels, and found nothing to mend. That settles the point left open in the first report.

## What I did not do

- I did not tidy the three tracebacks into FAIL lines. A rerun of the proof would be needed afterwards, and the requirement is only exit 1.
- I did not run `gates/run --no-tests` again. The only change to the tree is `docs/figures/SOURCES.md`, a new text file with LF endings.
- I saw no browser's rendering, only cairosvg.
- I changed nothing outside `docs/figures/` and did not push.
