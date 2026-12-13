# The refusal harness's fixtures

- `mutate.py`: the harness that removes each refusal in turn; its head says how it is run and what each word means.
- `breaks.py`: breaks of `mutate.py`, each with the harness tests that must fail under it (a break marked "assert"
  only when each of them fails an assertion, not by an error); and (OTHER, TR6) breaks of the refusal tests' own
  helpers in tests/test_refusals_run.py and tests/test_refusals_env.py, (TR7, F12) one of env/run's and (TR8, F13
  and F14) two of gates/run's, each with the tests that must fail an assertion under it (an error is no catch
  there).

## Records kept

No record of a removal run is kept in this directory. The four kept before (removal-run-sb-budget.txt,
removal-run-sb-pad.txt, removal-run-sb2-budget.txt, removal-run-sb2-pad.txt, the budget's runs added up to commit
04bde14) carried no tree line, so `--prior` and `--survivors-of` refused them; they were removed in round 4
(TR4, on seam-5 at 4f3df7b), as removal-run-da85df4.txt was in round 3. A run writes its record under `build/`
(env/run brings it back there); a record kept for the seam is kept from the commit its tree line names.

## What the harness cannot see

1. Only the nine files of FILES are searched (env/inside.py the eighth since TR8, gates/parts the ninth since
   OC10). In them, a refusal that is not a
   `fail()`, a `raise`, an `errors.append()` or an exit code of a function whose result is the exit code
   (EXIT_CODE_FUNCTIONS), and not written out by hand in MANUAL, is never removed, so no run says whether a test
   holds it.
2. A removal that cannot change what the code does is SURVIVED, the same word as a refusal no test holds. Those
   known (a refusal that cannot be reached) go in NOT_REFUSALS: `list` prints them and a run leaves them out of its
   count. (gates/run's "the entry is not an object" was one until the one command's fifth round; it is reachable
   now, and NOT_REFUSALS is empty.) An unknown one is not told apart; `list` refuses only
   a removal whose text is the same as another's or as the unbroken file's, not one that changes nothing a test can
   observe (a second copy of a check; NOT_LISTED names those found).
3. Under a removal only the test modules of its file (TEST_FILES and NEW_FILES in `mutate.py`) are run; a test
   elsewhere that would catch it is not run, and its catch is not seen. A CENTRAL test of a module the run does not
   run is not asked for, and the removal's line says "CENTRAL not in this run" (under `--tests new` the CENTRAL
   tests in tests/test_p0a.py, for one, are not run).
4. A removal in LIMITED runs only the tests named for it, so another effect of it is not seen; a part run
   (`--names`, `--names-for`) runs only the tests it names, the same way.
5. Outside CENTRAL, any test that passed on the unbroken tree and now fails is taken as the catch, even one that
   fails for another reason than the refusal removed.
6. A removal that only makes the tests slow beyond `--timeout` is TIMEOUT, not CAUGHT, whatever it would have shown.
   A test that kills the runner ends the run there: the tests after it are not run, and the removal is UNNAMED
   unless a test failed before it.
7. The unbroken run is made twice for every group and its names compared, so a test whose name changes between runs
   stops the run; a test whose result, not its name, changes between runs (a race) is seen only if it fails in one
   of the two.
8. A test that passed on the unbroken tree and skips under a removal is not a catch; a test that skips on the
   unbroken tree is not among those kept, so its failing under a removal is no catch either.
9. The tree hash covers the files removals are made in, the test modules and `mutate.py`, not the other files the
   tests read (the registry, env/kits.json, the budget's figures); a record's tree line does not say those were
   the same.
10. The machine line names the image env/kits.json pins when OPENPHY_IN_IMAGE=1 says the run is inside it; the
    harness does not ask Docker which image it is in.
11. A by-hand removal is tied to the words of the code it quotes; when the code is rewritten it is NOT APPLIED
    (`list` counts these, and a run puts them in its total) until it is quoted again.
12. Each worker makes one copy of the tree and reuses it for every removal it runs, writing the removal in and the
    file back after; what a test leaves in the copy is there for the next removal's tests. The copy leaves out
    .git, .ledger, build, `__pycache__`, `*.pyc`, `*.raw`, `*.log` and .env-run-argv.json: a test that needs one of
    those fails on the unbroken tree and stops the run.
13. The runner is started with `-I -B`, and so are the Python children of the refusal tests (tests/test_refusals_*.py;
    since TR6 tests/test_refusals_run.py starts gates/run itself rather than through tests/test_run.py's Copy.run)
    and most of tests/test_env.py's. Four children tests/test_env.py starts have `-I` and not `-B` (TR7: named by
    their words, as its lines move): the stand-in for Docker (`"DOCKER = %r" % [sys.executable, "-I", fake]`), the
    stand-in for ssh (`OPENPHY_ENV_SSH=json.dumps([sys.executable, "-I", self.fake])`), the shell command
    (`command.replace("python -I", ...)`) and env/run started under `-X dev` (`[sys.executable, "-I", "-X", "dev",
    ...`). Those, and the children of other writers' tests (tests/test_env.py, tests/test_run.py,
    tests/test_gate_m.py, tests/breaks_gate_m.py), are theirs: the harness does not make any of them so.
14. Each removal takes out one statement or one text; a refusal held twice (a second guard) is shown by neither
    removal alone. A refusal loosened and not taken out (a bound moved by one, a pattern widened) is no removal
    unless MANUAL writes that loosening out by hand, so whether a test holds the refusal's exact bound is not shown.
15. `breaks.py` breaks `mutate.py` and (OTHER) a few helpers of the refusal tests and three lines of env/run and
    gates/run, not the tests' assertions themselves; the harness tests that hold `breaks.py` itself are none.
16. In tests/test_refusals_run.py the copy's registry is given the made-up gates' hashes again before every run of
    the command (gate_copy, TR6: the fifth round's R3 wants each control's script and kept run under its gate, and
    so under its hash). A test built on gate_copy therefore never sees a gate's files change as a change of its
    hash; the tests of a changed gate are built without it. Since the sixth round `--hash` clears the tree first, so
    a compiled file a test plants is gone before the run unless the test takes the hashes before it plants and no
    more (`hashes_fixed`). A `--hash` that fails is a failure of the test by name (TR7), so a test that breaks the
    registry on purpose takes the hashes first and no more.
17. In tests/test_refusals_env.py a warning raised while env/run's code runs is printed on stderr, as Python prints
    it, and not into the text the test reads; a test there does not see a warning (TR6: gate M's printer, left in
    place by tests/test_gate_m.py, had written one into that text).
18. The tests named for a by-hand removal in a `--names-for` file are those its writer read as catching it; a run
    on them shows whether they do, not whether another test would.
19. The fixture of tests/test_refusals_run.py runs the command with OPENPHY_IN_IMAGE and OPENPHY_ENV_HOST taken
    away and OPENPHY_NO_DOCKER=1 (`Tree.env`): the command's branches for the image and for another machine are
    reached only by a test that passes its own environment or its own stand-in for env/run.
20. Compiled files are cleared twice before a gate runs: by main before anything runs and by run_one before each
    gate or control. The test that plants them
    (`test_a_pycache_beside_a_source_and_one_beside_none_are_gone_after_a_run_by_either_clearing_neither_held_alone`)
    holds the two only together: a removal of either alone ("run_one: compiled files are cleared before a gate is
    run" or "main: the tree is cleared before anything is run", WTR6's H65 and H240, H64 and H238 since TR7 took
    an entry out above them) leaves the other to do it, and survives.
21. The exit-code rule (EXIT_CODE_FUNCTIONS) takes `return N`, N > 0, in gates/run's main, env/run's main, on_host
    and docker, spec/budget.py's main, (since TR8) env/inside.py's main and (since OC10) gates/parts's main. It
    leaves out: gates/run's two
    `return 1` in remove_quietly and one in remove_directory (since OC8; a count of what was removed, which nothing
    reads); env/run's `return NOT_HERE` in
    docker (a name, not a number: held by hand in MANUAL); and every `return` of a number in any other function (a
    count, a flag or a value, not an exit code). A `sys.exit(N)` is no `return` and is not taken by the rule
    either: env/run's TIED program's `sys.exit(125)`, `sys.exit(127)` and its 127-or-126 are held by hand, and a
    code that leaves main by an exception (a traceback, exit 1) is no line of the list at all. gates/run's own look
    at its start (OC8: no `-I`, or a compiled-file prefix, ends in `sys.exit(2)` before any import but sys) is held
    by hand too (TR9: its two conditions and its exit); a removal there is shown only by a test that starts the
    copy's gates/run as a process of its own, since a test that loads gates/run as a module never runs the look
    (`__name__` is not `"__main__"` there). gates/parts's own look at its start (the same two conditions and its
    `sys.exit(2)`) is held by hand in the same way since OC10, and the same holds there: only a test that starts
    the copy's gates/parts as a process of its own shows a removal of it.
22. A `--names-for` map is keyed by the removals' names, and each entry carries its removal's signature (the
    sha256 of its file, name and the text it takes out and puts in): an entry made for another list or another
    text of the removal is refused, not run under another removal. The map's file is not in the tree hash; its
    own sha256 is on the record's second line. A removal whose name or text changes needs its entry made again; an
    automatic removal's name holds its line (`gates/run:1897 exit code  return 1`), so a line added above it
    changes its name and a map that names it is refused until made again (TR9: OC8 moved every line after 43).
23. A by-hand removal's name says what it removes, and nothing checks the name against the code: it is read by
    its writer and its verifier only (TR7 renamed nine WTR6 found narrower than their code; the others were not
    all read again).
24. The counts of a run are of the machine it ran on. Many tests of gates/run and env/run are skipped off Linux,
    as root (directories closed with chmod), or without /bin/bash; a removal held only by those reads SURVIVED
    where they skip. `list` is the same everywhere; what a run catches is not.
25. `list` prints, beside each file's removals, a raw count of the forms it found by text (the cross-check); it
    prints it and never refuses on it, so a difference there stops nothing.
26. The removals of the one command's sixth round and its mend (TR7) for which no test was found, by reading, that
    would fail with them gone, each with its reason in its MANUAL comment ("none found"): read_bytes' O_NOFOLLOW;
    kind_of's character device, block device and directory; the regular-file reads of ignore_rules,
    check_line_endings, manifest_hash, check_as_fetched, check_interface, check_controls, controls_of and
    not_source_text, and not_source_text's refusal of a script that cannot be read so; tree_files' core.fsmonitor
    for rev-parse (gone in TR8 with git: the walk starts no program); run_one's drive letter (R2); still_registered for a gate whose files, or whose pass lines, cannot
    all be read; last_line_shown's three characters; the comparisons of the tree after the lead's tests, after a
    gate's own tests and at the end, and checked_again's fetched files and its stop; env/run's read_plain
    (O_NOFOLLOW, O_NONBLOCK) and its two reads through it (docker's env/kits.json, remote_side's argument file); and
    TIED's 125 and 126 and the raise of a prctl that fails; and checked_again's ok withheld beside a failure said
    at the end.
27. The removals of the one command's seventh round and the simulator path (TR8, seam a0c5959) for which no test
    was found, by reading, that would fail with them gone, each with its reason in its MANUAL comment ("none
    found"): sim/spice.py's write_new (O_EXCL, O_NOFOLLOW), copy_new's two (O_NOFOLLOW on what is copied, O_EXCL and
    O_NOFOLLOW on the copy), strays' "missing" and the log written as a new file; env/inside.py's writer_of
    looking at a path as written too, find_tool taking only a file, and main's six faults that come before or
    beside the new ones (no python3 on the PATH, the image's version, a tool, a kit not there, a kit with no
    manifest, a kit whose files differ). Thirteen in all. (TR9: the simulator path's round SP1e wrote a test for
    each; their entries keep TR8's comment under a line naming the test, and tr9-names-for.json names it, so a run
    of that map shows whether it catches.)
28. Nothing in the list removes a value of data the code reads: env/kits.json's pinned `path` and `pythonpath`
    lists, gates/parcels.json and the image's own files are read by the nine files and refused there, but a
    wrong entry in them is no removal (a removal changes code, not data), and the shell the image starts is held
    only through env/run's own text.
29. The copies the refusal tests and `mutate.py` make leave out .git at every depth and keep the top .gitignore
    (since OC7 the one command reads it in three shapes, `name/`, `/name/` and `*.ending`, and fails the tree's
    list by name on any other). So no copy of theirs holds a .git below its top, and the one command's refusal of
    one (R1) is held by tests/test_run.py only; a .gitignore below the top is in a copy only if the tree has one,
    and the command reads none there.
30. The test of a .gitignore rule the command does not read
    (`test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name`) has eight rules: a
    '!', a path with a '/' inside, a '*' not at the front of an ending, a '**' path, a '?', and (TR9) a space
    before a rule, a space inside an ending and a space before a directory rule's '/'; then a NUL and a byte that
    is not UTF-8. A '[', a ']', a backslash, '.' or '..' as a directory's name, and a name with a character that
    is not printable (a no-break space, a form feed, a line separator: the FAIL line would show it escaped) are
    refused by the same code and have no case of their own here (tests/test_run.py's listing test has them).
31. A test that a map names, or that a removal's module holds, and that is skipped where the run is (off Linux, as
    root, or where the image's Python lacks what it needs) passes there; one member of a loop of subtests that
    fails is reported as the test's failure, and the members after it are still run, but a removal caught by one
    member does not say which others would have caught it.
32. The temporary directory's check of a refusal run lists the directory's top entries before and after: a file
    left inside an entry that was there before, or left outside it (under the copy's build/, in the home
    directory), is not seen.
33. Two removals of the one command's eighth round (TR9, seam 4c643c0) put back a false failure rather than take a
    refusal out: remove_quietly's two `except ... continue` (a name made a directory, or a file, since the look).
    Their catch shows that TR8's run F's failure stays mended, not that a refusal is held.
34. Since OC8 the run's first listing reads the rules under a guard of their own, and a listing is taken only when
    they were read. The older guard of the listing itself ("main: the tree's list is taken under a guard, so a
    listing that fails is a FAIL line") then holds only a walk that fails after R1's clearing passed (a directory
    closed between the two); no test makes that, and its removal SURVIVED in TR9's run B (none found).
35. The rules a run keeps from its first listing (RULES_AT_START) are shown only by a whole run of the command: the
    test of the piece sets RULES_AT_START itself, so the removal of main's keeping is caught by
    `test_a_gitignore_made_unreadable_during_the_run_is_named_as_changed_and_hides_nothing` alone.
36. The starts of the command in the refusal tests (tests/test_refusals_run.py's `register_hashes` and `run`, both
    `-I -B` with no prefix, and the stand-ins for env/run that start it from the line they are given) are listed
    by a search of these files only: a start through another writer's helper (tests/test_run.py's Copy) is that
    writer's, and a stand-in's flags are those of the line it is given.
37. The removals of the simulator path's mend round (TR9, SP1e, seam 99b3106) for which no test was found, by
    reading, each with its reason in its MANUAL comment ("none found"): TIED's 125 when the first process cannot
    close itself (quoted again with the end of its line, as `sys.exit(125)` now stands twice); site_faults' look
    at the first process's own flags, at a PATH or PYTHONPATH entry that is not absolute and at a site directory
    the user can write or make, and its reads of a .pth file without following a link and without waiting;
    TIED's writable for what the user owns and for an entry as resolved; pinned_site's masked name that is not a
    string; probe_faults' search path that is not a list, and a line too large or too deep to read. Eleven in all;
    and a twelfth that the survey took as held and TR9's run G2 showed SURVIVED: probe_faults' line that is not a
    literal (SyntaxError), whose test's 'not python' parses and is refused as a ValueError.
38. A member of a tuple of named things (the loader's LOADER_NAMED, sim/spice.py's NAMED, the .pth pin) is one
    removal only where a test names that member; for the others the tuple's first member stands for them, so a
    member no test names is not removed on its own.
39. A '# L<n>' at the head of a MANUAL entry's comment is the line where its quote starts; TR9 brought 334 of them up
    to date by a script (`tr9-relines.py` in the round's scratch, not kept). Line numbers written inside a
    comment's prose (a "now at L280") are not checked by it and may have moved.
40. A run of `breaks.py` leaves a directory `openphy-mut-*` in the temporary directory for each break under which a
    harness test stops before its own cleanup (TR9 run G2: 22 entries left, 1 before and 23 after); the unbroken
    runs leave none. Which breaks leave one was not looked at.
41. A removal's id is made by `all_mutants` from where the removal stands, not from what it removes: an automatic
    removal's is `A`, its file's letter (PREFIX) and the line it starts on (`AR1128`), and a by-hand removal's is `H`
    and its place in MANUAL, counted from 0 (`H492`). So an id moves whenever a line is put above the removal in its
    file, or an entry is put before it in MANUAL, and the same id can name another removal in another commit: OC10
    put its three by-hand entries for `gates/parts` (H492 to H494) in the middle of MANUAL, so each of the 74
    by-hand removals after them has an id three higher than in a record made before OC10; and OC11 put twelve lines
    more into `gates/run` from its line 2363 on (a new function, and more lines in `passes_as`), so the 18 automatic
    removals below them (the last 18 of its 158, AR2547 to AR2673 before) each have an id twelve higher (AR2559 to
    AR2685), and three of the new ids (AR2559, AR2617, AR2626) are ids that named other removals before (counted by
    OC11's script over the two lists). A record's ids are those of the tree it was made on (its tree line gives the
    harness's hash of that tree's files, not a commit), and are read only against the list of that tree. A by-hand
    removal is found again in another tree by its name; an automatic one by its file, its kind and the text it takes
    out, since its name holds its line as its id does (item 22).
