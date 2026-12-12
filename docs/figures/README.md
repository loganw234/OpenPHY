# Figures for the README

Four original drawings, one program. `python3 -I -B docs/figures/make.py` writes them;
`python3 -I -B docs/figures/make.py --check` writes nothing, prints one line a file and exits 0 if each committed
file is what the program would write, 1 if not. The program reads the tree's data files (`spec/rates.json`,
`spec/interface.json`, `spec/targets.json`, `gates/parcels.json`, `env/kits.json`) for every number and name they
hold, keeps the few words they cannot give in one table (`WORDS`) with the file and the words each rests on, and
looks each of those words up in the tree every time it runs: a pair the tree does not bear out stops it. It also
checks, on every run, text contrast (4.5 to 1 or more), no text under 14 units in a 760-unit-wide drawing (12.9
pixels at 700 wide), line endings, size, and that no figure holds a web address, script, picture or style sheet.

Each figure has its own opaque white ground, so that it reads the same on GitHub's light and dark pages. Meaning is
never in colour alone: a solid outline and a dashed outline each come with words. Colours, fonts, line weights and
corner radii are defined once, at the head of `make.py`. No browser's rendering of these files has been seen; they
were rendered with cairosvg only, with room left around every text.

Each figure is a claim, and each text in it is traced to a file of the tree and the words there (see Sources, at the
end).

## fig-aim.svg: the aim

**Caption.** What OpenPHY aims to be: one shared lane under adapters for several protocols, made by a generator
from a process kit. Only the lane's written interface and the three kits exist today; everything dashed is the aim.

**Alt text.** Diagram: a row of six protocol adapters (PCI Express, marked first aim, USB, SATA, DisplayPort,
1000BASE-X, XAUI) above the lane's written interface, above one shared lane. A process kit goes into a process
profile and a generator, which gives back the lane. Solid outlines exist today; dashed outlines are not built.

**Where.** In the top `README.md`, after the paragraph that ends "Read it first; nothing here outranks it."

**What it does not show.** The adapters are shown one per protocol because `docs/interface.md` says an adapter is one
per protocol; the tree does not say which adapters will be built, nor that all six names get one (parcel D is
only an adapter skeleton, 8b/10b coding). The six names are those that `spec/rates.json` gives for the ten rates,
in an order of the figure's own (PCI Express first because the README names it as the first aim). It shows no
circuit, size, timing or schedule, and says nothing of which kit comes first for silicon (the README says that is
not decided). "Process profile" and "Generator" are aim boxes: the profile's shape is defined in `spec/`, but the
tool that writes one and the generator are not built. The arrows are the README's one sentence, "a designer gives it
a process kit and it gives back a lane", drawn.

## fig-rates.svg: the rates

**Caption.** The ten line rates of the plan's first range, each from an oscillator frequency and a divider (rate = N x
f_osc / divider, N = 4). Five oscillators serve all ten rates.

**Alt text.** Grid with five rows, one for each oscillator frequency (1.25, 1.35, 1.5, 1.5625 and 1.62 GHz) and three
columns, divider 4, 2 and 1. Each filled cell gives a line rate and its protocols, for example 1.25 GHz with divider
2 gives 2.5 Gb/s for PCI Express. Ten cells are filled.

**Where.** After the paragraph that begins "The first kit for silicon is not decided" in "State, 2026-12-11".

**What it does not show.** It is the plan: no oscillator, divider or lane exists (README: "No circuit of the PHY exists
yet"). It shows no jitter, phase noise or margin: whether a ring oscillator reaches these frequencies is the open
question of the first cell parcels. It shows the one route per rate that `spec/rates.json` holds, and the one
alternative route (2.5 Gb/s from 0.625 GHz) only as a footnote. The first aim is 5 Gb/s (2.5 accepted if unable),
which the grid does not mark. The figure computes N x f / divider for every cell from the data and stops if one
does not equal the file's rate. The "serves N rates" counts are the program's counts of that file's rows.

## fig-parcels.svg: the parcels and their gates

**Caption.** The parcels of `gates/parcels.json`: four registered, each with its gate written and its work not there
yet; six reserved, a name and a directory only.

**Alt text.** Cards for four registered parcels (M, A, X, D) showing each parcel's gate directory as written and
registered and its work file as not there yet; below, four reserved cell parcels (F1 to F4) and two reserved
second-wave parcels (L and C), each with only its name and directory.

**Where.** In "State, 2026-12-11", after the paragraph that ends "this file does not summarise it."

**What it does not show.** What each gate checks (the README gives that), which gate has been verified or what a
verifier found (PLAN.md section 12 and each gate's README record that), the order of the parcels beyond one
sentence, and who writes each parcel. "not there yet" is not a prediction. The program tests that the work file does
not exist in the tree and would print "present" if it did, so the figure must be regenerated when a parcel is merged.
The sentence "They start when A's SG13G2 profile has passed its seam test" is the README's for the four cell
parcels only; the figure does not say when the second wave starts beyond its being later.

## fig-method.svg: how the work is done

**Caption.** The method as the README and the plan tell it: the lead's gate first, a writer who may not change it, a
verifier told to refute on copies with planted errors, a merge through a staging branch, and the one command.

**Alt text.** Five boxes joined by downward arrows: the lead writes the gate first; a writer builds the parcel; a
verifier is told to refute; the work is merged; the one command, python -I gates/run, checks the tree.

**Where.** In "How the work is done", after "Read this before anything else here is judged."

**What it does not show.** Who the agents are or which model each uses, the ledger, the owner's decisions, how many
rounds a verifier takes, what the verifiers have found (a rate of catches is in PLAN.md section 8, which says it is
a rate for that setting), or how long anything takes. The arrows show the order the README and plan give, not a
loop: a verifier's findings and the lead's answers are not drawn. Step 5 sits last only because the figure stacks
the steps; the README does not say when the command is run, beyond that it judges a registered parcel. The README's bullet 4 describes the working record, which is not in the repository, and
the figure leaves it out.

## Sources

The table of every text of every figure, each with the file of the tree and the words there, is
[SOURCES.md](SOURCES.md). The program writes it whole, from the SVG it writes (so no text is left out), and
`--check` compares it with what the program would write. It holds no line number, since lines move when a file is
edited; `python3 -I -B docs/figures/make.py --sources` prints, for every text, the file, the line where the words
stand now, and the words. The check holds that the quoted words stand in the file; it does not hold that they still
mean what the figure says. Texts by script / rows of the table: fig-aim 31 / 31, fig-rates 39 / 39, fig-parcels 57 / 57,
fig-method 25 / 25.
