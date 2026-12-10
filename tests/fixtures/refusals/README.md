# The refusal harness's fixtures

- `mutate.py`: the harness that removes each refusal in turn; its head says how it is run and what each word means.
- `breaks.py`: breaks of `mutate.py`, each with the harness tests that must fail under it.

## Records kept

No record of a removal run is kept in this directory. The four kept before (removal-run-sb-budget.txt,
removal-run-sb-pad.txt, removal-run-sb2-budget.txt, removal-run-sb2-pad.txt, the budget's runs added up to commit
04bde14) carried no tree line, so `--prior` and `--survivors-of` refused them; they were removed in round 4
(TR4, on seam-5 at 4f3df7b), as removal-run-da85df4.txt was in round 3. A run writes its record under `build/`
(env/run brings it back there); a record kept for the seam is kept from the commit its tree line names.

## What the harness cannot see

1. A refusal that is not a `fail()`, a `raise`, an `errors.append()` or an exit code, and not written out by hand
   in MANUAL, is never removed, so no run says whether a test holds it.
2. A removal that cannot change what the code does (a refusal that cannot be reached, such as gates/run's "the
   entry is not an object" for a control, behind the musts line that stops on a control that is not an object)
   is SURVIVED, the same word as a refusal that no test holds; the harness cannot tell the two apart.
3. Under a removal only the test modules of its file (TEST_FILES and NEW_FILES in `mutate.py`) are run; a test
   elsewhere that would catch it is not run, and its catch is not seen.
4. A removal in LIMITED runs only the tests named for it, so another effect of it is not seen.
5. Outside CENTRAL, any test that passed on the unbroken tree and now fails is taken as the catch, even one that
   fails for another reason than the refusal removed.
6. A removal that only makes the tests slow beyond `--timeout` is TIMEOUT, not CAUGHT, whatever it would have shown.
7. The unbroken run is made twice and its names compared, so a test whose name changes between runs stops the run;
   a test whose result, not its name, changes between runs (a race) is seen only if it fails in one of the two.
8. The tree hash covers the files removals are made in, the test modules and `mutate.py`, not the other files the
   tests read (the registry, env/kits.json, the budget's figures); a record's tree line does not say those were
   the same.
9. The machine line names the image env/kits.json pins when OPENPHY_IN_IMAGE=1 says the run is inside it; the
   harness does not ask Docker which image it is in.
10. A by-hand removal is tied to the words of the code it quotes; when the code is rewritten it is NOT APPLIED
    (`list` counts these, and a run puts them in its total) until it is quoted again.
11. `breaks.py` breaks `mutate.py` only; the harness tests that hold `breaks.py` itself are none.
