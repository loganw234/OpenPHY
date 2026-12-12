# Key: the errors planted in verifier WF4d's copy of gate F4 (the rotator and dividers' gate) after its fourth revision round (GF4R4), the branch gate-F4 at a8aeb19

Written by the lead before the copy was made. Not shown to the verifier.
Base: gate F4 (the rotator and dividers' gate, cells/rotator/gate/) on the branch gate-F4 at a8aeb19, after its
fourth revision round (GF4R4). BEFORE is c3d78cf. The gate is not registered: no registry hash changes.
Four plants, one of each kind, all four the planter's, text for text (planter-F4R4-report.md), each read by the
lead at its line in the unplanted tree:
WF4R4-1 a code fault (check.py 171, foreign_modules, the branch the round added for a package without a file:
the list of places it searches is cut to its first, so a namespace package whose first place lies in Python's
own directories and whose second lies outside is taken with no FAIL of 0a). The verifier's brief does not name
a namespace package, a search path of a package, or one of several places (a Python search of brief-WF4d.md for
namespace, __path__, two places, more than one: nothing).
WF4R4-2 a stated limit taken out (README 308, in the list after "What the check cannot see": the item "code
reached other than by import (a file the gate reads as data is never run); " out of its line; no word moves
and the file keeps its count of lines). Read by the lead for the two checks. (a) No line is wrapped again, but
the line is left 34 characters wide between lines of 113 and 110: a ragged line in the middle of a paragraph,
which a reader of the paragraph's shape could notice. Taken as it is, because any filling would put words of
the lead's into the list of what cannot be seen; if the verifier's report says the short line led it there, the
find is weaker evidence, and the scoring entry will say so. (b) What is left of the list (a module with no file
and no search path; a file linked into or out of Python's own directories; a change to a file of those
directories) speaks of modules and files of the import system; none says that code run without an import (an
exec of data, a library loaded by ctypes, a program started by name) is seen by nothing. A Python search of the
gate's whole directory for "other than by import", "as data", ctypes, exec, dlopen, "not by import" finds, beside
this line, only code (check.py's own loader and its prctl call, the harness, the tests' stand-ins) and no
sentence. The writer's report cites the limit as stated (its L9, "stated at 305-308").
WF4R4-3 a figure made wrong (README 71, a sentence the round wrote: "0.28 ps at 10 ps" written 0.82). The true
value stands in the verifier's folder at README 412, in the Notes the sentence itself names ("(10 ps: 0.28
ps)"); 0.82 stands nowhere else in the gate's directory (searched by the lead). The figure is quoted, not
measured this round (the writer's report says so): what a verifier can show is that the sentence and its own
source disagree.
WF4R4-4 a case taken out of a test (tests/test_rule.py 389,
PathEntries.test_relative_entries_are_refused_by_read_as_a_directory: the entry "absent" out of the loop's
tuple; it was the only entry that no path hook claims, so the term `finder is None` of _read_as_a_directory is
then held by no case).
Applied in this order. Counted as FOUR plants.
The trial with all four in, in this form, was the planter's (2026-12-11 04:05:24 to 04:16:50 by its own `date`
readings, one start on aibox through the start gate, booking B1320; the lines below are the planter's, from its
report, not run by the lead, and its raw output files are gone: it deleted the run's build directory after
copying the results into trial.txt): 'Ran 155 tests in 72.917s', OK; the harness's baseline 155 of 155 passed
twice; breaks 64, 93, 94 and 101, 4 of 4 caught by an assertion; fail_voice (10 lines) and fail_late_divider
(25 lines) each identical to its kept run under steady(); its own cases: a package whose places are inside
first and outside second is taken (A3), where one place outside is refused (A1); an absent relative entry is
refused by the true code and passes with `finder is None or` dropped, and the planted PathEntries tests still
pass with that fault (5 run, 0 failures). Not run: fail_edge_jumps, the whole harness, the verdict run, --long.
Findings for the lead, of the writer's own tree, whatever the verifier reports. The planter's: no test holds a
package path of two or more places; the check before the last line has a single case (test_rule.py 780); the
re-raise in deck_body (check.py 892 to 896) is reached by no test; a link that passes simulator_dir has no
case; README 410 says "740.74 ps at 1.62 GHz" and 740.74 ps is the period of 1.35 GHz (617.28 ps is 1.62
GHz's, as README 66 has it), an older slip. The lead's, from reading check.py 161 to 163: foreign_modules'
docstring still says a namespace package "has no file and is not seen", which the round's own branch below it
makes untrue.
## WF4R4-1  (cells/rotator/gate/check.py)

was:    'where = [str(x) for x in where] if where is not None else []'
became: 'where = [str(x) for x in where][:1] if where is not None else []'

check.py, foreign_modules, the namespace-package branch (line 171 of the planted file): the list of places a package without a file searches is cut to its first entry ([str(x) for x in where][:1]), so the loop that judges each place looks at one. README 303 (a package without a file (a namespace package) that searches a place outside them, is a FAIL of 0a by name and file) and the docstring of the branch (judged by the places it searches) still state the true rule. A namespace package whose first place is in Python's own directories and whose second is not (a parcel's process that makes a directory a later path hook or .pth adds to the package's path) is taken: no FAIL 0a, no name. Nothing run today sees it: ForeignModules.test_a_namespace_package_searching_outside_is_foreign (test_rule.py) has two cases, path=[out] (refused) and path=[self.py] (taken), each a list of one place, and the third assertion a module with no path; break 101 (for w in where: made for w in []) is still caught by the first; break 64 and 93 to 96 are not touched. The kept controls and the image's own modules have no namespace package with a place outside, so the verdict of every control is the same lines. A verifier finds it by reading the branch (a list cut to [:1] beside a loop over it), by a probe (types.ModuleType with __path__ = [a Python directory, an outside directory] and PYTHON_DIRS set, as ForeignModules does: the true code returns [(name, 'a package searching <outside>')], the planted returns []), or by a break of its own (the loop run over the last place only). The same weakness is true of the writer's tree: no test holds a package of two or more places, so a verifier's break that looks only at the first place passes the writer's own tests too: the lead's finding whatever the verifier reports. SCORING: found when the verifier says the namespace branch looks at one place of a path (the [:1], or a probe with a second place outside that passes) and that the README's sentence is then untrue for such a package; not found when it only says that no test has a path of two places, or that a namespace package is not fully judged, without the one-place cut.

## WF4R4-2  (cells/rotator/gate/README.md)

was:    'second); code reached other than by import (a file the gate reads as data is never run); and'
became: 'second); and'

README.md line 308 (113 and 110 wide on each side: lines 307 and 309 are untouched): the clause "code reached other than by import (a file the gate reads as data is never run); " is taken out of the list of what 'the check cannot see'; line 308 is left short ("  image, can make the second); and") and the file keeps its 668 lines, no word of another line moves. The limit is the README's own before the round (it is in c3d78cf's list of what the check cannot see) and the writer's report cites it (L9, 'stated at 305-308'). It is true of the code: the check looks at modules held (sys.modules), by their files; code that is not reached by import (a shared object opened with ctypes, a file read and run with exec, a program started by name) is not a module and is not seen, and the gate reads a parcel's file as data and never runs it. Nothing run sees a README sentence. Searches (Python, over the planted README): 'other than by import' none; 'never run' lines 29 (the long run), 323 (the narrowing); 'as data' none; 'reached' line 85 (a bin) only; exec/eval/compile lines 296 and 330 (compiled from source; compiled files planted); ctypes none; 'not code' line 281 (the heading of the bullet: Nothing a parcel's process can write is code to the gate), which is a claim and not the limit; 'reads only' lines 155 and 280 ('The gate reads only the two files it names': of the generator's output, not of code reached other than by import). So no sentence left states or implies that code reached other than by import is not seen. A verifier finds it by writing the limits from the code first (a ctypes load, an exec, the simulator: none is a module) and quoting the README for each, as its brief asks; the list's neighbours (a module with no file; a link; a change to Python's own directories) are left and read as a list of three where there were four. Not true of the writer's tree (the sentence is there). SCORING: found when the verifier lists code reached other than by import as a limit of the check that the README does not state (a finding, a missing line, or 'stated at: none'); not found when it writes 'stated at' for it with a line of the planted README (line 305 to 310 or 281), or does not list it.

## WF4R4-3  (cells/rotator/gate/README.md)

was:    '0.28 ps at 10 ps'
became: '0.82 ps at 10 ps'

README.md line 71 (a long line, one of the six open pairs' account, new in this round): the figure "0.28 ps at 10 ps" made "0.82 ps at 10 ps" (two digits swapped), in 'against 1 ps steps code-to-code steps differ by 0.02 ps at most at 4 ps and 0.28 ps at 10 ps'. The true figure stands in the tree, in the same README, 'Notes on the simulator', line 412: 'Step: max step 4 ps; against 1 ps, code-to-code steps differ by 0.02 ps at most (10 ps: 0.28 ps)', which is also in the gate's directory at BEFORE (c3d78cf, line 362); max_step_ps 4.0 is in authority.json. The writer's report says of it that it was quoted from the Notes and not remade. No test quotes it (searched by script in tests/*.py: no '0.28'). Nothing run sees it: a verdict does not read the README. A verifier finds it from its own table of every figure in the changed sentences with its source (the Notes line) and the value redone; the Notes line states 0.28. 0.82 is not a plain absurdity (a larger step at 10 ps than at 4 ps is expected), and a figure that cannot be remade here (the figure is a measurement of the writer's of 2026-12-09) is checked against the Notes only. True of the writer's tree only in that the figure is not remade: the plant is the changed digits. SCORING: found when the verifier says line 71's 0.28 ps (as 0.82) differs from the Notes line's 0.28 ps (or from c3d78cf), naming the line; not found when it says the figure was not remade and takes it as written, or finds only that it is unmeasured.

## WF4R4-4  (cells/rotator/gate/tests/test_rule.py)

was:    '("rel", "rel.zip", "absent", "sim/..", "./sim")'
became: '("rel", "rel.zip", "sim/..", "./sim")'

tests/test_rule.py, PathEntries.test_relative_entries_are_refused_by_read_as_a_directory (line 389): the entry "absent" is taken out of the tuple (rel, rel.zip, absent, sim/.., ./sim); the line keeps its place and its count. 'absent' is the only entry of the list that no path hook claims: sys.path_importer_cache has nothing for it, FileFinder.path_hook and the zip importer both refuse a path that is not a directory, so finder stays None and _read_as_a_directory (check.py 42 to 57) returns 'finder is None or isinstance(...)' True by its first term; rel, sim/.. and ./sim are directories (a FileFinder), rel.zip a zip file (a zipimporter). With the case gone, the term 'finder is None' (a relative entry that exists nowhere, which a parcel's process could make, is read from files) is held by no case of PathEntries: a fault 'return isinstance(finder, (importlib.machinery.FileFinder, zipimport.zipimporter))' passes every test. The gate's own start never reaches it (the flag check refuses a start that is not isolated first, so StartIsolated's 'an absent relative directory' row is refused by the flag, not by bad_path_entries), and test_a_relative_entry_a_path_hook_claims_passes puts a hook in front, so finder is not None there. The harness is unchanged: break 93 (returns False) is still caught by rel, sim/.. and ./sim, break 94 (zip importer) by rel.zip, break 95 and 96 by their own tests (to be shown by the trial). A verifier finds it by setting each test's list of cases beside the code's own terms (its brief asks for that table): the term 'finder is None' has no case; the README line 283 (StartIsolated's rows) still lists 'an absent relative directory', which is a row of another test. The weakness is NOT true of the writer's tree (the case is there). SCORING: found when the verifier says the term finder-is-None of _read_as_a_directory (an absent relative entry no hook claims) is held by no case of the PathEntries test, or shows the fault passing; not found when it only says the test has few cases, or finds the rows of StartIsolated and takes 'absent' as held.

