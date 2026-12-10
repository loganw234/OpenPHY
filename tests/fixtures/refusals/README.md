# The refusal harness's fixtures

- `mutate.py`: the harness that removes each refusal in turn; its head says how it is run and what each word means.
- `breaks.py`: breaks of `mutate.py`, each with the harness tests that must fail under it (a break marked "assert"
  only when each of them fails an assertion, not by an error).

## Records kept

No record of a removal run is kept in this directory. The four kept before (removal-run-sb-budget.txt,
removal-run-sb-pad.txt, removal-run-sb2-budget.txt, removal-run-sb2-pad.txt, the budget's runs added up to commit
04bde14) carried no tree line, so `--prior` and `--survivors-of` refused them; they were removed in round 4
(TR4, on seam-5 at 4f3df7b), as removal-run-da85df4.txt was in round 3. A run writes its record under `build/`
(env/run brings it back there); a record kept for the seam is kept from the commit its tree line names.

## What the harness cannot see

1. Only the seven files of FILES are searched. In them, a refusal that is not a `fail()`, a `raise`, an
   `errors.append()` or an exit code of a function whose result is the exit code (EXIT_CODE_FUNCTIONS), and not
   written out by hand in MANUAL, is never removed, so no run says whether a test holds it.
2. A removal that cannot change what the code does is SURVIVED, the same word as a refusal no test holds. Those
   known (a refusal that cannot be reached, such as gates/run's "the entry is not an object") are in NOT_REFUSALS:
   `list` prints them and a run leaves them out of its count. An unknown one is not told apart; `list` refuses only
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
13. The runner is started with `-I -B`, and so are the Python children of the refusal tests (tests/test_refusals_*.py)
    and the six of tests/test_env.py that the verifier WTR4 named; the stand-ins for Docker and ssh that
    tests/test_env.py starts at its lines 219 and 226 have `-I` and not `-B`, and the children of other writers'
    tests (tests/test_run.py, tests/test_gate_m.py, tests/breaks_gate_m.py) are theirs: the harness does not make
    any of them so.
14. Each removal takes out one statement or one text; a refusal held twice (a second guard) is shown by neither
    removal alone.
15. `breaks.py` breaks `mutate.py` only; the harness tests that hold `breaks.py` itself are none.
