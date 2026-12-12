# PH2: the public history, second round: the lead's rulings, the cases you named as untested, and a sweep that does not come from the rules

From the lead, 2026-12-10. Your first round's report is saved; a verifier reads the tool after this
round, on a copy the lead will have planted errors in. Still nothing is pushed, no repository is made,
no remote is added, `gh` is not used; the private repository stays read only to you; the computer's name
is never written or printed.

## The lead's rulings on your five questions (the owner's to overrule)

1. The four refusal fixtures: the rules stand as you wrote them (the name is rewritten in every commit).
   The tree that is pushed must agree: making the public tree's tip hold them rewritten, or not at all,
   is the lead's at the last merge, and G4 is the check of it.
2. The other person's `/home/<name>` in the fetched files under `third_party/`: left as they are. They
   are upstream's own public files, kept byte for byte and held by the manifest.
3. `research/FINDINGS.md` and `PLAN.md` naming a document's own licence words in a short phrase: kept.
4. The three outside addresses are only in dropped files: nothing to do.
5. The placeholders `<machine>` and `<home>` stand.
The word DRAFT comes out of `rules.json`; say in its `about` that the lead ruled on the list on
2026-12-10.

## What this round adds

**A. The cases your own table names as untested**, each with a test on the made-up history that fails
by its own assertion and a break it catches: the stop on a message that is not UTF-8; a mode changed
(G2); a string left only in UTF-16LE and a hit of a pattern alone (G3); HEAD pointing elsewhere,
alternates, a shallow file, grafts (G5).

**B. A test of the survey.** `survey.py` on the made-up history: each kind it looks for is found where
the test put one, and reported by place; a kind the test did not put in is not reported; the computer's
name is shown as `<machine>` in every output. A break (one kind's search taken out) caught.

**C. A sweep that does not come from the rules** (your limits 1 and 2: a rule that is missing is missing
from both tools). A sixth line of the checker, G6, whose patterns are written in `check.py` itself and
not read from `rules.json`, searched over every blob, file name and message of the rewritten repository:
any path into a Windows user folder under any drive and any user (single or doubled backslashes, forward
slashes, the `/c/` and `/mnt/c/` forms, the dashed form); `/home/<name>` and `/Users/<name>` for any
name, each distinct hit listed with its path, with a list in `check.py` of the paths allowed to hold one
(the fetched files of ruling 2, by path; the list is data in the checker and each entry has its reason);
the key and token shapes of the survey; the name in the file `work\machine-name.txt` in every case and
also with its letters separated by NULs (UTF-16LE). G6 fails on any hit that is not allowed by its list.
Tests and breaks as for the others. Say what G6 found on the two dry runs.

**D. The survey on the branch that will be pushed.** The commands for the real push begin with the
survey of `main` alone as it then stands, its table read by the lead before the rewrite. Write that into
the list of commands and into `tool\README.md`; make `runall.py` able to do the whole of it (survey,
rewrite twice with the hashes compared, check with all six lines) in one start, leaving the rewritten
repository as a bundle under `build/` (so that it comes back) beside the checker's lines and the two
tips' hashes.

**E. What a reader of an old commit should know.** A sentence for the public README beside your three:
a commit of the rewritten history may not pass its own tests where a test read one of the changed
files (say, from the dry run, which commits and files that is true of, or that you did not check and
why).

**F. The tool's own README** says, for each of G1 to G6, what it holds and what it does not, and the
limits list is brought up to date. Each limit of your first report ends as "stated" with the words
quoted, or as mended.

## Where and how

As the first round: your directory `C:\Users\logan\source\repos\OpenPHY-parcels\pubhist\`; everything
heavier than a second or two on aibox through the start gate as PH2 (the same command line as before
with PH2 in place of PH1), several things in one run, one busy process, a run of ten minutes or more
booked as `OpenPHY/PH2`; the desktop's hours; scripts by the Write tool; `python -I -B`; times from
`date`; no network. Append to your ledger file `PH1.md` under a heading for this round. If you are not
done by 21:00, report with what stands and what is left.

## Report

Your last message is the report (saved word for word), headed
`# PH2 report: the public history, second round`: A to F, each with what was done and the test and break
that holds it, by name and line; the table of each code rule beside its tests' cases, whole, as it now
stands; G6's findings on the two dry runs; the checker's six lines on each dry run; every run with its
start and end from `date`, the machine's load and its last lines; the commands for the real push, in
order; the SHA-256 of each file under `tool\` as it stands at the end; what is unverified. Do not end on
an interim sentence: if you are waiting for a run of your own, wait for it and report when it is done.
