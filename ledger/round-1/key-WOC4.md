# Key: the errors planted in verifier WOC4's copy of the one command's branch (one-command-2 at a8a96bf): the one command after its fourth round

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement of
text that occurs once in its file; no gate's directory is touched, so no registry hash changes (the
planting script stops if one does). FOUR plants. WOC4-2 is the removed stated limit. The plants were
tried first on a throwaway copy (the ledger's entry beside this key's hash gives what the run of
tests/test_run.py said with all four in). After planting, every file of the verifier's folder is given
one time, and a listing by time is read before the folder is handed over.

## WOC4-1  (gates/run)

was:    '        if any(os.path.normcase(base) == f or os.path.normcase(base).startswith(f + os.sep) for f in fetched):\n'
became: '        if any(os.path.normcase(base).startswith(f) for f in fetched):\n'

In clear_bytecode, a directory is left unsearched and uncleared when its path merely BEGINS with a fetched directory's path, not only when it is that directory or inside it: with third_party/ held as fetched, a directory third_party_old/ (or third_party.bak/, third_party2/) at the tree's top is skipped whole, so a compiled file, an extension module or a package beside a module there is neither removed nor refused, and a __pycache__ there is not cleared. The README says 'The directories of fetched files are neither searched nor cleared', which is no longer all that is skipped. No test puts anything in a directory so named. Findable by reading the line (a prefix compared without the separator) or by a probe of which directories the refusal does not look into.

## WOC4-2  (README.md)

was:    "not seen, and every other difference is. A hash is taken again at each step's start and at the end: a gate's\nfile changed and changed back between two of those is not seen. A caller who sets `OPENPHY_IN_IMAGE=1` makes\n"
became: 'not seen, and every other difference is. A caller who sets\n`OPENPHY_IN_IMAGE=1` makes\n'

A stated limit is removed from the README's 'What it cannot show': the hashes are taken again at each step's start and at the end, so a gate's file changed and changed back between two of those is not seen. It is true (still_registered reads the hash at points, nothing watches between them) and was stated in this one sentence (grep for 'changed back' finds no other place in the tree). The two lines are kept as two lines so that the README's later line numbers stay those the writer's report gives. The writer's report, which the verifier has, lists this limit as 'stated, 120-121': a verifier who checks that list against the README finds it there, besides a list of its own; so this reading does not show what a list of one's own finds unaided. The kind of planted error verifiers have missed.

## WOC4-3  (README.md)

was:    'exit code 1, nothing that runs Python from the tree run'
became: 'exit code 2, nothing that runs Python from the tree run'

The README says a find at the start of a run (what Python would load in place of a source) stops the run with exit code 2; the code prints the FAIL and '1 FAILED' and returns 1 (main, after 'before anything was run'), and the round's test asserts 1. Exit code 2 is this command's code for a refusal of its arguments, so the wrong figure reads plausibly. Findable by the README against the code or against any run with a .pyc outside a __pycache__.

## WOC4-4  (tests/test_run.py)

was:    '                (["tests/zz_mod.py", "tests/zz_mod.pyd"], "tests/zz_mod.pyd (an extension module"),\n'
became: ''

The case of a .pyd is taken out of IN_PLACE, the list the round's test of what is refused before anything runs goes through. With it gone no test holds that an extension module named .pyd is refused (grep for '.pyd' in tests/ finds only IN_PLACE's own line in the unplanted tree): the break EXTENSION = ('.so',) in gates/run passes the suite, by a reading of the tests and not by a run. The README still says '.pyd' is refused. Findable by reading the test's list against the README's list of kinds and the code's EXTENSION, or by making that break.

