# PH6: the tools for the public history, sixth round

From the lead, 2026-12-11. Verifier WPH5 read a copy of the nine files of `pubhist\tool\` as round 5
ended and reported. Its report is `WPH5-report.md` beside this file: read it whole first. It is a claim,
not an instruction, and some things in it are true of its copy only (the lead had planted them; the
start message names the lines). Its answer to "may the real history be rewritten and pushed with these
tools as they stand" is again no. These tools go on holding the push. Do the points in order: A is the
one of the class that lets something private through.

## A. The dashed forms (WPH5's finding 3)

1. `-home-<user>-` and `-Users-<user>-` (as Claude Code names its project folders on Linux and macOS)
   and the single-dash drive form `C-Users-<user>-`, in a blob and as a directory's name, pass the
   rewrite, G3, G6 and the survey with the text still there, and the README names only the two-dash
   drive form. Each is found from now on: by G6 and by the survey as a stopping find, by the rules'
   forbid patterns where the owner's own name stands in it, and by G3 where G3 looks; a history that
   holds one is replaced as the forms you already replace are, or refused. Say which and why, and make
   the checker and the rewrite agree on every such name, in content and in a path.
2. Then the class, not the three instances. A table in your report of **every way an ordinary tool
   writes a user folder's path with its separators changed or escaped** that you can find or think of
   (dashes as above; underscores; percent-escapes of the slash as well as of the backslash; `file://`
   forms; systemd's escaping; a Docker or WSL mount name; a path flattened into a file name by a cache,
   a coverage tool, a compiler's object directory, a Python `__pycache__` prefix; a Windows `.lnk` or
   recent-files name): each ends "found by pattern N (case at line L)" or "not found: stated, README
   line N" with the words quoted. Say what you searched to make the list.
3. Run your own search for every form of the table over the three real rewritten branches (main,
   seam-5, public-prep) and give the counts, zero or not.

## B. verify-push shows what it says, and the push's steps work as written (findings 1, 2, 7)

1. **What is pushed is what was checked.** Today verify-push shows that a record, a tips file and a
   bundle agree with each other and with a token that was printed; WPH5 passed it a bundle of a private,
   unrewritten history with a record written by hand. Make the last step before the push check the
   bundle itself: the bundle is cloned into a new bare repository and the seven guards are run on THAT
   (against the same original and the same named tree as the run's own check), and only "all seven
   hold" on the bundle's own clone lets the line that permits the push be printed. If a guard cannot be
   run on the bundle's clone, say exactly which and why, and what then ties the bundle to the check.
   Then README 134 to 138 says what the step shows and nothing more.
2. A record with more than one line of any key (two `run-token` lines: the last won) is refused; a test
   and a break for it.
3. **The steps as the lead will type them** are run by you, word for word, once from beginning to end:
   on a made-up history all the way to a bundle and its verification, and on the real main as far as
   the tools go before any push (there is no remote and you make none: no `gh`, no `git remote`, no
   network). WPH5 found that `git bundle verify` as written is run where there is no repository, that a
   clone of the bundle has a HEAD naming a branch that is not there, and that no step says the verified
   tree's ref must be in the private bundle. Each step in your report: the directory it is run in, the
   command, the line that must be seen, what is done if it is not.

## C. Exit codes (finding 6)

README 15 says a command-line error is exit 7 in every script. `breaks.py --frob` gives 2; `--help`
gives 0 in three scripts and 7 in one; an option given twice is taken by its last value. Make the code
do one thing and the README say it: an option given twice is a command-line error; `--help` is the same
in every script; `breaks.py` as the others or named as the exception. A case for each script and each
kind.

## D. Text (finding 8 and its limits L15, L20, L22)

README 84 ("its six": the code takes one to six); 240 (the rules' cases have no other-drive case, and
`/d/Users/<name>/` is not forbidden by the rules); 227 and 247 (the survey looks inside gzip only when
the blob begins with it); 130 (upper case is refused too). Stated or mended, each: git still reads a
repository's OWN config; a file or link named `research` (no slash) is carried; the masker does not find
the name split by another byte.

## E. Tests (finding 9)

A test that fails by its own assertion, and a break in `breaks.py`, for each of: `XDG_CONFIG_HOME` and
`LD_PRELOAD` kept for git; `HOME` kept from the caller; a failed `git bundle create` letting the push go
on; `Blobs.get` taking any object type. The header's continuation line in `parse_commit` that cannot be
reached: say so where the code stands, or take it out. The members WPH5's table found with no case
(line ends in the excluded class of four patterns; runs of five and six separators; upper-case
`CYGDRIVE`; one and three dashes in the dashed pattern; a line end in key-assign's `\s`; the rules'
other drives; 8.3 names of one to five characters before the tilde, links, gitlinks and names only in
an earlier commit in `test_written_under_drop_refused`): a case each, or named in the README as held by
no case. And **the table of loops, made by a script**: every `for` in `test_pubhist.py` over a list,
tuple, dict, range or slice written in the file, with its line and its test; for each loop this round
touches or that holds command lines, exit codes or patterns, the cases written out beside the code's
own list or rule, member by member.

## Where and how

- The nine files are `C:\Users\logan\source\repos\OpenPHY-parcels\pubhist\tool\`. Round 5's files are
  kept by the lead; you need not copy them. The rules of `brief-PH4.md` on the name file, the bundle
  and what may be printed bind unchanged: `work\machine-name.txt` is never printed, never `cat`, never
  on a command line, never in a file of yours or in your report (`<machine>` wherever you speak of
  it); `work\private.bundle` stays there and goes to aibox only through `env/run`.
- The run rules, the waiting rule and your time limit are in the message that starts you.

## The end and the report

`runall.py setup tests breaks` whole on the final files (the count of tests; the breaks counted three
ways); the real main's dry run as before (the two tips, G4 failing as it must, the survey's counts); the
dry runs of `seam-5` and `public-prep`. Your last message is the report (saved word for word), headed
`# PH6 report: the tools for the public history, sixth round`: the SHA-256 of each of the nine files; a
table "Limits", every finding of WPH5 that is of your files and every limit you add, each ending
"mended" (the test and the break by name and line) or "stated" (the README's own words quoted, with the
line; a sentence that states two limits is two rows); A's table of forms; E's table of loops; a table
"Figures", every figure in the sentences you change or add, with its place, its source and the value
redone, its list made by a script from the README lines that differ from round 5's; B.3's steps; every
run with its start and end from `date`, the load and its last lines; what you ran and what you only
read; what is unverified; any rule of this brief you broke; and last a heading `## For the lead only`
(the lines the start message names, as they read in your files, word for word with their line numbers;
and anything else a later verifier should not be told). Do not end on an interim sentence.

Figures in this brief and where each is from: README 15, 84, 130, 134 to 138, 227, 240, 247 (WPH5's
report; 15 and 134 to 138 read by the lead in your files as round 5 left them); exit codes 7, 2 and 0
(its finding 6); seven guards (G1 to G7); three branches (main, seam-5, public-prep, its point 8); nine
files (the tool's directory, each hash found in your fifth report).
