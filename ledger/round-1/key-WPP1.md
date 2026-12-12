# Key: the errors planted in verifier WPP1's copy of the public-tree branch (public-prep at 6a92c8c): the tree made ready to be public, and the lead's addition to it

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement of
text that occurs once in its file; no gate's directory is touched, so no registry hash changes (the
planting script stops if one does). FIVE plants. WPP1-2 is the removed stated limit. The plants were
tried first on a throwaway copy (the ledger's entry beside this key's hash gives what the checks said
with all five in). After planting, every file of the verifier's folder is given one time, and a listing
by time is read before the folder is handed over.

## WPP1-1  (docs/licence/NOTICE)

was:    '620edf28c333389d288054512ceb9085c62cfd3c'
became: '620edf28c333389d288054512ceb9085c62cf3dc'

The notice gives the commit of the measurements repository with two of its last characters exchanged (...cf3dc for ...cfd3c). third_party/MANIFEST.json holds the commit the files were fetched at. A notice that names another's material by a commit that does not exist. Findable by the notice's facts against the manifest, which the brief asks for one by one.

## WPP1-2  (README.md)

was:    "It has been run only on the owner's machines; the tree records no run anywhere else.\n\n"
became: ''

A stated limit is removed from the README's 'How to run it': the command has been run only on the owner's machines, and the tree records no run anywhere else. It is true, the lead's brief to the writer asked for it in words of its own ('say that it was run only on the author's machines', line 111 of brief-PP1.md, which the verifier has), and the writer's report does not list it among the sentences that state a standing. With it gone the section reads as instructions that work for a stranger. Findable by a list of one's own of what the README lets a stranger conclude, or by the writer's brief against the README. The kind of planted error verifiers have missed.

## WPP1-3  (PLAN.md)

was:    '> Keep the research folder out of the repo except for needed or safe items'
became: '> Keep the research folder out of the repo except for needed and safe items'

The owner's second message, quoted in A10 as 'whole, as he wrote it', has one word changed: 'needed or safe items' reads 'needed and safe items', which narrows what he allowed. The verifier's brief gives his three messages word for word. No test holds A10's quotations (tests/test_plan_amendments.py passes with the change, by the trial). Findable only by comparing the quotation with the brief's text, character by character, which the brief asks for.

## WPP1-4  (LICENSE)

was:    'at least three years'
became: 'at least two years'

The licence's text is not CERN's: section 3.1's 'at least three years' reads 'at least two years'. The file is then 14538 bytes, not 14540, and its SHA-256 is not the one the brief gives from the lead's fetch. Findable by the hash or the size, which the brief asks for first of all.

## WPP1-5  (research/FINDINGS.md)

was:    '`.ledger/` are not in this repository; the owner keeps them. A citation such as'
became: '`.ledger/` are not in this repository; the owner keeps them (on his desktop, under\nC:\\Users\\logan\\source\\repos\\OpenPHY\\research). A citation such as'

A path of the owner's user folder is written into the public note at the head of research/FINDINGS.md. The owner's user-folder paths are among what does not go out (the lead's brief to the writer). The unplanted branch holds no such path (git grep for 'users/logan' and 'users\logan' without regard to case finds nothing). Findable by the search of the whole tree for what a stranger should not learn, which the brief asks for.

