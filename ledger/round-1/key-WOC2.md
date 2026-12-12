# Key: the errors planted in verifier WOC2's copy of the seam branch (seam-5 at 0aa3303): the one command's options after their mending

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; no gate's directory is touched, so no registry hash changes
(the planting script stops if one does). 4 plants.

## WOC2-1  (gates/run)

was:    '    ahead = at_once(chosen, jobs) if jobs > 1 and len(chosen) > 1 else {}'
became: '    ahead = at_once(chosen, jobs) if jobs > 1 and len(chosen) > 2 else {}'

With exactly two gates' controls chosen, --jobs 2 (or more) now runs them one after another and says nothing: the output is the same lines either way, so only the time, or a count of what runs at once, shows it. The mend's own test of 'N at once' names three gates, so it does not see this; its test of two gates clearing the tree at the same time then passes for the wrong reason (they never run at the same time). Reading the condition shows it; so does timing two gates with --jobs 2.

## WOC2-2  (gates/run)

was:    '    except FileNotFoundError:'
became: '    except OSError:'

remove_quietly now passes over every error of the operating system, not only 'already gone': a compiled file or __pycache__ directory that cannot be removed (no permission, a file in use) is counted as removed, nothing is raised, and Python may run it in place of the source. The function's own words say 'Every other error is raised, as before'. Reading the handler shows it; so does a compiled file the run may not remove.

## WOC2-3  (tests/test_run.py)

was:    '            self.assertEqual(max(most for most, mine in seen.values()), want, "--jobs %s: %s" % (jobs, seen))'
became: '            self.assertLessEqual(max(most for most, mine in seen.values()), want, "--jobs %s: %s" % (jobs, seen))'

The test that --jobs N runs N gates' controls at once now only holds 'never more than N': a run that used one worker whatever N is passes it. Its own words say 'two at some moment'. The mend's report says the break max_workers=1 is caught by this test; with this change it is not. Reading the assertion shows it; so does that break.

## WOC2-4  (README.md)

was:    'controls stopped part-way counts as not run.'
became: 'controls stopped part-way counts as run (the stop is itself a FAIL).'

The README now says the opposite of what the command does and of what the mend's test holds: a gate is entered as run only once its whole set of controls has run, so one that stopped part-way is named in the PART RUN line as not run. Comparing the sentence with gates/run, or with the test named '...stopped_part_way_is_named_as_not_run...', shows it.

