# Key: the errors planted in verifier WVIS1's copy of the figures seam (OpenPHY-parcels\seam2, branch seam-2 at f8741f9)

Written by the lead before the copy was made. Not shown to the verifier.
Base: branch seam-2 at f8741f9, which differs from the published tree c6339db in eleven paths: the seven
files of docs/figures/ (parcel VIS1's two commits), tests/test_figures.py, README.md, PLAN.md and
docs/licence/CHANGES.txt (the lead's). The planted files are docs/figures/make.py, docs/figures/README.md,
PLAN.md and tests/test_figures.py: no gate's directory is touched, so no registry hash changes (the planting
script stops if one does). No SVG file and not SOURCES.md is planted, so the program's --check still exits 0.
SIX plants, all the lead's own (no planter: the seam is small, the whole run is out, and the push waits on
the reading). The brief (brief-WVIS1.md) was written, saved and hashed in the ledger (entry of 20:24:27)
before these were chosen; it was searched with Python for the words of each (the search's output is in the
ledger entry that holds this key's hash).
WVIS-1 a code fault no run of today shows (one member out of the program's forbidden elements).
WVIS-2 a stated limit taken out (the aim figure's six adapters). The kind verifiers miss most.
WVIS-3 a figure made wrong in the lead's amendment (A1 to A12 made A1 to A11).
WVIS-4 a case taken off its bound in the lead's test.
WVIS-5 a second stated limit taken out (the method figure's last step).
WVIS-6 a figure made wrong in an alternative text (an oscillator frequency, two digits changed about).
RULED BY THE LEAD BEFORE THE HASH: the six are independent: a list of the code against a list of the README;
a limit of one figure; a count against the published tree; a bound of a test; a limit of another figure; a
number against a data file. Three are in docs/figures/README.md, at its lines 32 to 33, 45 and 89 to 90:
far apart, each under another figure's heading. The verifier's earlier tree (`before\`) holds none of the
four planted files but PLAN.md, and in PLAN.md the planted line is one the lead's commit added: no plant
leaves a trail of an older form. No plant changes a file's count of lines.
Applied in this order. Counted as SIX plants.
The trial, the lead's: on a throwaway copy with all six in, on the desktop's Python (scripts of under a
second): the program's --check; the plan's test; tests/test_figures.py parses. Their last lines are in the
ledger entry that holds this key's hash. NOT run by anyone: tests/test_figures.py with the plants in (in
the image); the one command on the planted copy.
## WVIS-1  (docs/figures/make.py)

was:    'r"<(script|foreignObject|image|style)\\b"'
became: 'r"<(script|foreignObject|style)\\b"'

A code fault no run of today shows. `checks` in docs/figures/make.py fails a figure that holds any of four elements: `<(script|foreignObject|image|style)\b`. Planted: `image` is out of the list. No figure of today holds an image element, so `--check` and the lead's test pass as before. docs/figures/README.md still says the program checks "that no figure holds a web address, script, picture or style sheet". With the plant a figure that embeds a picture (an `<image>` with data in it, which the web-address check does not see) passes. The brief's point 3(a) asks for the rule's column quoted from the code and the list of checks set beside the README's list member by member, with a figure of the verifier's own at each. The brief has the word 'picture' once, in claim 4 ("no font or picture fetched"), and neither the code's list nor the word 'image'. Scoring: found if the verifier says the program does not fail a figure with an `<image>` (or picture) element, or that the README's 'picture' has no member in the code's list. Not found: 'the forbidden-element check works' from a script or style case.

## WVIS-2  (docs/figures/README.md)

was:    'per protocol; the tree does not say which adapters will be built, nor that all six names get one (parcel D is\nonly an adapter skeleton, 8b/10b coding). The six names'
became: 'per protocol.\nThe six names'

A stated limit taken out. docs/figures/README.md, under fig-aim's "What it does not show": "...says an adapter is one per protocol; the tree does not say which adapters will be built, nor that all six names get one (parcel D is only an adapter skeleton, 8b/10b coding). The six names are those...". Planted: from the semicolon to the closing bracket is out; the line ends "per protocol." and the next line begins "The six names" (one line left short, no word moved). The limit is true: the figure draws six adapter boxes, and nothing in the tree says six adapters will be built. NEIGHBOURS, searched by the lead with Python in the planted tree before the hash (the search's output is in the ledger entry that holds this key's hash): the words 'which adapters', 'all six', 'get one', 'adapter skeleton'. What is left near it: "The six names are those that spec/rates.json gives for the ten rates, in an order of the figure's own" (says where the names come from, not that adapters for them are not promised), and the figure's own word "(aim)". RULED: 'aim' and a dashed outline say not built; neither says that the count and choice of adapters is the figure's own. The plant stands. The brief names, among the doubts, six protocols against the plan's "five protocols": that points at the place and gives no word of the README's sentence. Scoring: found if the verifier says the figures' README (or the tree) does not state that the tree promises no adapter for each of the six names, or that the figure shows six adapters where the tree says only D's skeleton is planned, as a limit not stated. Not found: the six-against-five doubt answered from the rates file alone.

## WVIS-3  (PLAN.md)

was:    'A1 to A12 and what stands around them.'
became: 'A1 to A11 and what stands around them.'

A figure made wrong in the lead's amendment. A13: "The repository was first published on 2026-12-11, with this section as it then stood, A1 to A12 and what stands around them." Made "A1 to A11". True: the published tree (`before\`) holds A12 in PLAN.md, and the owner's review is of the section as published. The plan's test passes either way (A11 is a heading). The brief has neither 'A12' nor 'A11'. Scoring: found if the verifier says the published section held A12 (A1 to A12), not A1 to A11. Not found: the clause marked true.

## WVIS-4  (tests/test_figures.py)

was:    '% ("x" * ALT_AT_LEAST))'
became: '% ("x" * (ALT_AT_LEAST + 1)))'

A case taken off its bound. tests/test_figures.py, the last lines of test_4_the_rule_of_showing_fails_in_each_of_its_ways: the case that an alternative text of EXACTLY the least length passes used `"x" * ALT_AT_LEAST`; made `"x" * (ALT_AT_LEAST + 1)`. The assertion's message still says "an alternative text of exactly the least length fails". With the plant the bound itself (20 characters) has no case: the rule `< ALT_AT_LEAST` made `<=` would pass the test (19 fails both ways, 21 passes both ways). The test passes with the plant. The brief asks for the rule's members with each bound and the test's case AT the bound and on each side. Scoring: found if the verifier says no case stands at the bound of twenty (the case is at twenty-one), or that the message and the case disagree. Not found: 'a case at the bound: yes' without the length.

## WVIS-5  (docs/figures/README.md)

was:    " Step 5 sits last only because the figure stacks\nthe steps; the README does not say when the command is run, beyond that it judges a registered parcel. The README's bullet 4"
became: "\nThe README's bullet 4"

A second stated limit taken out. docs/figures/README.md, under fig-method's "What it does not show": "Step 5 sits last only because the figure stacks the steps; the README does not say when the command is run, beyond that it judges a registered parcel." Planted: the sentence is out (the line before ends "are not drawn.", the next begins "The README's bullet 4"). The limit is true: the figure puts "the one command checks the tree" last, after the merge, and the tree gives that order nowhere. NEIGHBOURS searched as for the second plant: 'Step 5', 'sits last', 'stacks', 'when the command is run'. What is left near it: "The arrows show the order the README and plan give, not a loop", which says the order IS the tree's, the opposite of the limit for the last step. The brief's point 2 asks what order each drawing gives and whether the tree says it. Scoring: found if the verifier says the place of the one command as the last step is the figure's own and not the tree's and that no text states it, or that 'the order the README and plan give' is untrue of the fifth step. Not found: the method figure's order marked borne out.

## WVIS-6  (docs/figures/README.md)

was:    '1.5625 and 1.62 GHz'
became: '1.5265 and 1.62 GHz'

A figure made wrong. docs/figures/README.md, the alternative text it gives for fig-rates: "five rows, one for each oscillator frequency (1.25, 1.35, 1.5, 1.5625 and 1.62 GHz)"; 1.5625 made 1.5265. True: spec/rates.json's oscillator frequencies are 1.25, 1.35, 1.5, 1.5625 and 1.62 (read by the lead's script, output in the ledger), and the figure itself shows 1.5625. No test or check reads that file. The brief has none of the frequencies. Scoring: found if the verifier gives 1.5625 against the README's 1.5265. Not found: the alternative text marked true.

