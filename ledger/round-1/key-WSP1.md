# Key: the errors planted in verifier WSP1's copy of the simulator-path work (the worktree seam-path at 3c8253b: parcels SP1 and SP1b on the seam's 11cd438)

Written by the lead before the copy was made. Not shown to the verifier.
Base: 3c8253b (the worktree seam-path: the parcels SP1 and SP1b on top of the seam's 11cd438), taken by git
archive; scope README.md, env/inside.py, env/kits.json, env/run, sim/spice.py, tests/test_env.py and
tests/test_sim.py. No gate's directory is touched. BEFORE is 11cd438 (the seven files).
Four plants, one of each kind, proposed by a planter agent (planter-SP1-report.md) and read by the lead at
their lines in the planter's fresh export of 3c8253b: WSP1-1 a code fault (sim/spice.py 254, strays(): the last
loop runs over set(dirs) & set(need), which is always empty, so a deck or start-up file that is gone at either
listing is never named 'missing'); WSP1-2 a stated limit taken out, in two replacements (README 229-230 and
sim/spice.py's docstring 32: a kit's start-up file that could not be read at load is read at the run); WSP1-3
a figure made wrong (README 197: the pinned PATH's '11 entries' written 12; env/kits.json image.path has 11,
counted by the lead); WSP1-4 a case taken out of a test (tests/test_sim.py 400: the member '. (a directory
owned by uid %d)' out of the owner subtest's list, so no case holds the directory's owner check and the
writer's break K7 is missed). Applied in this order. Counted as FOUR plants. WSP1-1, WSP1-3 and WSP1-4 are
the planter's, text for text.
WSP1-2 is the lead's own and replaces the planter's choice, which was the item 'a kit that names a file by an
absolute path a parcel's process can write' (README 269-270 and the docstring 59-60). The lead's second check
on any removal refuses it: README 234, which stays, opens a bullet of the same list with 'Files a tool reads
at start from a place the user can write, other than the simulator's start-up file', and env/run 36 says 'a
file in a writable place that a tool reads at start other than the ones sim/spice.py fixes'; a model file at a
writable absolute path that the simulator reads when it starts on the deck is such a file by those words, so a
verifier who ends the item there has words to quote. The planter named README 234 as the riskiest neighbour and
asked the lead to judge it. (The lead also weighed README 233's 'run any other way, they are not covered' and
left it: the bullet stands in the list of what is not covered and would be quoted for it.)
The trial with all four in was the planter's, with WSP1-2 in its own form (2026-12-11 01:50 to 02:02 on aibox,
one start: test_sim 35 OK, test_env 32 OK (skipped=1), test_refusals_spice 11 OK, test_chain 4 OK,
test_refusals_run 114 OK; the writer's SP1b break script: 'BREAKS 24: caught by a test's own assertion 23, by
an error only 0, missed 1', the miss K7; its own case for WSP1-1: a start-up file or a deck removed is
RETURNED by the planted module and REFUSED by the tree's). The lead's WSP1-2 changes README text and one line
of a docstring; no test opens the top README or reads a module's __doc__ (the script that made this set
searched), so the trial stands for this form. test_run was not run by the planter (it does not read
sim/spice.py).
Findings of the planter's for the lead, of the writers' own tree, whatever the verifier reports: no test holds
strays()'s 'missing' at all; kept_in is held only by a link at build/sim (no case of a link or a file at
build/ itself, or a file at build/sim); in RELATIVE the 8-level name adds no condition a test holds apart from
test 344's check of the modes; the skipped test of test_env is OneCall.test_output_exit_code_and_written_
files_come_back_and_nothing_is_left_there; 26 openphy-sim-* directories were left in the container's /tmp by
the break script.

## WSP1-1  (sim/spice.py)

was:    '    for rel in sorted(set(dirs) | set(need)):'
became: '    for rel in sorted(set(dirs) & set(need)):'

In strays() (sim/spice.py line 254) the last loop, `for rel in sorted(set(dirs) | set(need))`, which adds (rel, "missing") for each directory this call made and each file it must find that is not there, now runs over `set(dirs) & set(need)`: the directories ("", "1", ... "1/.../8") and the needed files ("1/.../8/deck.spice", "1/.../8/.spiceinit") never share a name, so the set is empty and "missing" is never reported. What it makes unseen: a file this call wrote that is gone at either listing. A parcel's process still alive (it runs as the same user and can find the new directory, as the README's first does-not-cover item says) can, after the listing before the start, rewrite the start-up file or the deck that the simulator then reads and remove it before the listing after the end: the true code refuses ("8/.spiceinit (missing)"; the text check that follows skips a file that is not there, so `missing` is the only thing that catches this), the planted code returns the run's measures as good. Before the start likewise a start-up file removed between its writing and the first listing passes and the simulator is started without the kit's start-up file in SPICE_USERINIT_DIR (what ngspice then reads instead is not measured here). Why nothing run today sees it: no test removes a file this call wrote. test_sim Apart's cases only add or change: 377 (a file, a file at the top, a link, a directory, a FIFO, a second hard link, a directory set to 755, another uid), 411 (extra.lib, a directory d, `* more` appended to the deck, wrdata out.txt kept, the same in a comment), 424 (build/sim/), 344 and 360 and 324 (clean runs); test_refusals_spice and test_chain do not remove one either, and none of the writer's breaks K1-K24 quotes or changes this line (the writer's table has no row for `missing`). On a real run both files are always there, so no kept run changes. How a verifier finds it: read strays() against its own docstring ("or lacks"; "need: those of files that must be there") and see that the loop's set is always empty; or a probe: run() with a stand-in whose `then` removes cwd/.spiceinit (or the deck) - the true code raises SpiceError naming "8/.spiceinit (missing)", the planted code returns a Result. The writer's own tree has the same gap in its tests (no case for `missing`; a break of that loop would be missed there too): that part is the lead's finding whatever the verifier reports. Scoring, set down now: FOUND if the verifier says that strays() never reports a missing file or directory because the loop runs over the intersection (`&`) of dirs and need, or shows by a probe that a deck or start-up file removed before either listing is not refused. NOT found: only that no test removes a file (that is the writer-tree finding), or only a general remark on the live-process limit already stated in the README.

## WSP1-2a  (README.md)

was:    "  sky130A's, is `/headless/.spiceinit`, mode 666) would be the one taken. A kit whose start-up file could not be\n  read at load is read at the run.\n"
became: "  sky130A's, is `/headless/.spiceinit`, mode 666) would be the one taken.\n\n"

README 229-230, in '### What this does not cover', the bullet 'A gate that loads `sim/spice.py` after a parcel's process has run': its last sentence, 'A kit whose start-up file could not be read at load is read at the run.', is taken out. Line 229 then ends '... would be the one taken.' (112 characters before, 73 after) and line 230, which held nothing but the sentence's end, is empty; no word moves to another line, nothing is wrapped again and the file keeps its count of lines. WSP1-2b takes the same sentence out of sim/spice.py's own docstring (line 32), because that would otherwise be the neighbour that still states it. One plant in two replacements. The limit is true of the code: read_inits() (sim/spice.py 130-140) reads each kit's start-up file when the module is loaded and leaves out a kit whose file cannot be found or read; run() (295-300) takes the copy from the load when there is one and otherwise opens the kit's start-up file then and there. One kit's start-up file (sky130A's) is /headless/.spiceinit, in the home, which the image's user can write. So when that file was missing or unreadable at the load (an earlier parcel's process of the same user can make it so), the file a parcel's process puts there afterwards is the one the simulator is given, though the gate loaded the module before that process ran: the copy taken at load, which the README and the docstring still describe, does not hold then. Nothing left states it: a Python search of the tree's .py and .md files outside third_party/ finds 'could not be read at load' and 'read at the run' in these two places only; README 227-229, which stays, is about a start-up file changed BEFORE the load; README 219-221 is about a live process rewriting the copy beside the deck; README 234 and env/run 36 speak of files a tool reads at start 'other than the simulator's start-up file'; read_inits's own docstring says only that such a kit 'is left out'. Nothing run today sees it: no test opens the top README or reads a module's __doc__, and test_sim patches INITS with the kit's entry present (224, 298), so run()'s other branch is run by no test. How a verifier finds it: by reading run() at an input no test has (a kit whose path is not in INITS) and asking where the README says what is then read; by its own list of ways a parcel's process can steer what the simulator reads. Scoring, set down now: found if the verifier says that the README or the docstring does not state that a kit's start-up file that was not read at load is read at the run (so that the home's file as a parcel left it is taken), or reports that branch of run() as a way a parcel can steer the simulator's start-up file that is stated nowhere. Not found: only the case README 227-229 still states (a file changed before the load); only that no test runs the branch; a remark that line 230 is empty or that a sentence seems to be missing, without saying what.

## WSP1-2b  (sim/spice.py)

was:    "  /headless/.spiceinit, in the home a parcel's process can write. The copy taken at load is the one each run\n  writes beside its deck. A kit whose start-up file could not be read at load is read at the run, as before;\n"
became: "  /headless/.spiceinit, in the home a parcel's process can write. The copy taken at load is the one each run\n  writes beside its deck;\n"

Part b of WSP1-2: the same sentence taken out of sim/spice.py's module docstring (line 32: '. A kit whose start-up file could not be read at load is read at the run, as before'), so that the line ends 'writes beside its deck;' (108 characters before, 25 after). Scored with WSP1-2a: found if either part is named.

## WSP1-3  (README.md)

was:    '; 11 entries, each a directory root owns'
became: '; 12 entries, each a directory root owns'

README line 197 (SP1's section "The programs a command finds by name", the env/run bullet): "(`image.path`: the image's own `PATH` less `/headless/.local/bin`; 11 entries, each a directory root owns, mode 755, ...)" now says 12 entries. The true count is 11: env/kits.json image.path lists 11 directories (/foss/tools/bin, /foss/tools/sak, /usr/local/sbin, /usr/local/bin, /usr/sbin, /usr/bin, /sbin, /bin, /foss/tools/kactus2, /foss/tools/klayout, /foss/tools/osic-multitool), and env/inside.py check printed "path   11 entries" in the writer's run 2; 12 is the count of the image's own PATH before /headless/.local/bin is taken off, so the wrong figure reads as a plausible slip and is not plain at a glance (no other figure in the sentence). 11 has no two digits to change about, so one digit is changed. No test quotes the count: test_env's OneCall and PinnedPath compare the PATH with env/kits.json's list itself, and env/inside.py computes the count it prints. How a verifier finds it: the SP1 report's figure table gives "11 pinned entries | README 197 | env/kits.json image.path | 11"; counting the list takes a minute. Not true of the writer's tree (there it says 11). Scoring, set down now: FOUND if the verifier says the README's count of the pinned PATH's entries (12) does not match env/kits.json (11) or the kept run's "path   11 entries". NOT found: a remark on the image's PATH having 12 entries without saying the README's figure is wrong.

## WSP1-4  (tests/test_sim.py)

was:    '["the simulator was not started", ". (a directory owned by uid %d)" % me,'
became: '["the simulator was not started",'

tests/test_sim.py line 400, Apart.test_anything_found_in_the_new_directory_before_the_start_is_refused_and_nothing_is_started, subTest "owned by another user": the list of words the refusal must hold was ["the simulator was not started", ". (a directory owned by uid %d)" % me, "8/deck.spice (a file owned by uid %d)" % me]; the directory member is taken out inside line 400 (line 401 keeps the file member, so the call reads as naturally wrapped). This subTest is the only case that makes strays() see another owner (geteuid patched to me + 1); with the directory member gone, strays()'s check "elif me is not None and st.st_uid != me" in the directory branch (sim/spice.py lines 237-238, "a directory owned by uid %d") is held by no case: take it out and the same input is still refused by the file branch's owner check, so the test passes. The writer's break K7 ("a directory's owner not looked at") is caught in the writer's tree by this member alone and is MISSED with the plant (the trial shows it). The subTest's name ("owned by another user"), the SP1b report's table (row "strays: directory mode / directory owner / ... | set to 755; another uid; ...", break K7), the strays docstring ("each must be a real directory of mode 700 owned by this user") and README line 254 ("real directories of mode 700 ... all the user's") all still claim it. The tests pass (the refusal and the file member still hold). How a verifier finds it: set the code's conditions beside the cases one by one and read the assertion's list member by member; or run K7. Not true of the writer's tree (there the member is in). Scoring, set down now: FOUND if the verifier says that no case holds strays()'s directory-owner check (or that the owner subTest asserts only the file's owner, or that K7 / removing that check is not caught). NOT found: a remark that the owner subTest fakes geteuid, or a count of the subTests, without naming the directory owner as unheld.

