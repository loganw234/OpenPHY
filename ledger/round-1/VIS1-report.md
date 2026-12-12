Saved by the lead from the writer's last message (agent transcript), 2026-12-11. Parcel VIS1 (figures for the README),
writer: one agent, model Sonnet, on branch vis-1 in its own worktree, from c6339db. Brief: brief-VIS1.md (SHA-256
a49b09ca7f74b69efc823b0d1ba2ab7d7815d0d692a65dab4b253d341cebda46). The commit it reports is 3c6b8db.
A WRITER'S REPORT IS A CLAIM. No verifier has read this parcel. It is not merged and is in no push.
The report below is the writer's text, unchanged.

# VIS1 report

## 1. The commit and its files

Commit `3c6b8db` on `vis-1`. It holds `docs/figures/` only, and `build/` is not staged.

| File | Bytes | SHA-256 |
|---|---|---|
| `docs/figures/README.md` | 21716 | 4c6b3ea6b351ac2af99bbc2add504aa30e19bc4c6620f2a596c8ff2f4aaf04b0 |
| `docs/figures/fig-aim.svg` | 6907 | a77287a4398b4bc70491c8f1046451610bfe85f79ff90122f836eef489528fa3 |
| `docs/figures/fig-method.svg` | 5185 | 8f7f5672f4d9759ef99b9c1e1e4a1023e14cbd3df360fe04b2f22927aef1d711 |
| `docs/figures/fig-parcels.svg` | 8759 | 0884ec151a6c1375313a95899b9a47f00314703a3bd06f63ad999099c39be115 |
| `docs/figures/fig-rates.svg` | 6045 | 622d4c6b052a409527b89270ad3fd43578d661282cd6e24677d1de9e0edd43ac |
| `docs/figures/make.py` | 30676 | b890c9c84b6d2b3bc24e63e056b4479dc6501221fc8b76e3637f0bb1651fecc2 |

Every SVG has no CR byte and ends with a newline (checked by script).

## 2. `make.py --check`

On the desktop, and in the image on aibox (this is the run that checked the committed files). Output of both:
```
note  lowest text contrast over 8 colour pairs: 5.78 to 1 (needs 4.5)
ok    docs/figures/fig-aim.svg
ok    docs/figures/fig-rates.svg
ok    docs/figures/fig-parcels.svg
ok    docs/figures/fig-method.svg
```
Exit code 0 in both.

The program also checks on every run:
- Size under 40 KB, and that no figure holds a web address, script, `foreignObject`, picture or `<style>`.
- No text under 14 units in a 760-wide drawing, which is 12.9 pixels at 700 wide.

## 3. The figures

Each figure was rendered at 700 and 1400 pixels and I looked at the PNGs. For text counts, the script found the texts in the SVG itself. Its count and the table's row count are equal in every figure.

| Figure | Shows | Texts by script / table rows | Renderings looked at |
|---|---|---|---|
| `fig-aim.svg` | The aim. Six protocol adapters sit on the written interface, which sits on one lane. Kits go to a profile and a generator, which gives back a lane. Solid outlines mean it exists today; dashed means the aim. | 31 / 31 | 1400 first run; 700 final |
| `fig-rates.svg` | Ten line rates from five oscillators, as a grid of oscillator against divider. The program computes N x f / D for every cell and stops if it does not match the data. | 39 / 39 | 1400 first run |
| `fig-parcels.svg` | Four registered parcels (gate written and registered, work not there yet), and six reserved. The program tests that each work file is absent. | 57 / 57 | 1400 first run; 700 final |
| `fig-method.svg` | Five steps: gate first, writer, verifier with planted errors, merge, the one command. | 25 / 25 | 1400 first run; 700 final |

What I changed after looking:
- **`fig-aim.svg`:** more room under the interface text.
- **`fig-parcels.svg`:** the F4 name ran into its directory, so cards got taller. The gap before the reserved section was widened.
- **`fig-method.svg`:** the label "The one command:" touched the command, so I moved the command right.
- **`fig-rates.svg`:** nothing to change.

No browser's rendering was seen; cairosvg only. The final 1400 renders were regenerated but not looked at again after the last edit, which was a source string in `fig-aim.svg`'s legend.

Limits are written in full in `docs/figures/README.md` for each figure. In short:
- **Aim:** the tree does not say which adapters will be built or that all six get one. It shows no circuits or timing, and does not say which kit comes first.
- **Rates:** it is the plan, and it shows no jitter or margin. The 0.625 GHz alternative route is only a footnote.
- **Parcels:** it does not show what each gate checks or what any verifier found. The "not there yet" labels must be regenerated when a parcel merges.
- **Method:** it shows no ledger, models, catch rates or feedback loop. The arrows are an order, not a loop.

## 4. Where I was unsure

- **Six adapters on the aim figure.**
  - The sources are `docs/interface.md:19` ("one per protocol") and `spec/rates.json` (the protocol names).
  - `PLAN.md:229` says "the five protocols", but `spec/rates.json` names six (it counts XAUI and 1000BASE-X as separate). I did not find the five named.
  - I show the six names from `spec/rates.json`, headed "(aim)", and the limit is stated in the figures README.
  - The row's order is my own. PCI Express comes first only because `README.md:4` names it as the first aim.
- **"Exists today" for the interface and kits.**
  - Sources are `docs/interface.md:3` and `env/kits.json`.
  - The kits live in the pinned image, not the tree itself. The figure says "in the pinned image" (`README.md:27`).
- **Aim figure's "Process profile" box.** It is dashed, though the profile's shape and loader exist in `spec/` (`README.md:24-26`). I marked it as the aim because the tool that writes a profile does not exist (`README.md:36`).
- **Merge step.**
  - "Through a staging branch... full suite run" is `PLAN.md:825`.
  - "A later change to spec/ or to a gate is a seam commit and is verified too" is `PLAN.md:659`.
  - I merged these under "the work is merged". The README does not tell the merge step, only the plan does.
- **Step 2, "works to a brief that lists the files".** I took "the briefs list the files" from `PLAN.md:733`, which is in the first-wave text.
- **Sources table.** For data-file texts (protocol names, kit names, rates) the "words there" column is only the key or value, quoted at its line. A protocol name does not by itself say an adapter exists.
- **A stray empty scratch file.** I wrote one by mistake outside the worktree and deleted it at once.

## 5. `gates/run --no-tests`

I ran it once, in the image. There was no line about `docs/figures`; the lines that cover my files:
```
ok    line endings: 373 text files, all LF
ok    at the end of the run: 393 files, each with its owner, every text file LF, the fetched files and the registry's checks as at the start
```
Last line: `part run (the tests were not run): no pass given (5 notes)`, exit code 3, which is the expected code for this flag.

## 6. Proposed text for the top `README.md`

````
(after "Read it first; nothing here outranks it.")
![The aim: adapters for six protocols on one shared lane, made by a generator from a process kit. Solid outlines exist today, dashed outlines are not built.](docs/figures/fig-aim.svg)

(in "State, 2026-12-11", after "this file does not summarise it.")
![The registered parcels M, A, X and D each have a gate written and registered and their work not there yet; four cell parcels and two second-wave parcels are only reserved.](docs/figures/fig-parcels.svg)

(in "State, 2026-12-11", after "The first kit for silicon is not decided ...")
![Ten line rates from five oscillator frequencies and three dividers, the plan's first range; no oscillator is built.](docs/figures/fig-rates.svg)

(in "How the work is done", after "Read this before anything else here is judged.")
![Five steps: the lead writes the gate first, a writer builds the parcel, a verifier is told to refute, the work is merged, and python -I gates/run checks the tree.](docs/figures/fig-method.svg)
````
Fuller alt texts and captions for each figure are in `docs/figures/README.md`.

## 7. What I did not do

- I saw no browser rendering of any figure.
- I did not look at the final 1400 renders after the last edit.
- I did not run the lead's tests or the whole `gates/run`.
- I touched no file outside `docs/figures/`, and did not push.
- I did not read `README.md` past line 260 or `PLAN.md` beyond the lines I cite. I did not search the plan for what "the five protocols" means.
