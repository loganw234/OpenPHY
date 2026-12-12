# Key: the errors planted in verifier WOC's copy of the one command's branch (one-command-controls at 67283c0)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; no gate's directory is touched, so no registry hash changes
(the planting script stops if one does). 4 plants.

## WOC-1  (gates/run)

was:    '        if p in chosen:\n            if p["id"] in ahead:\n                if p.get("in_image") and p.get("controls"):\n                    print_pending()\n                ahead[p["id"]].replay()\n            else:\n                control_set(p)\n            CONTROLS_RUN.append(p["id"])      # only once the whole set has run (an exception above stops the walk)\n'
became: '        if p in chosen:\n            CONTROLS_RUN.append(p["id"])\n            if p["id"] in ahead:\n                if p.get("in_image") and p.get("controls"):\n                    print_pending()\n                ahead[p["id"]].replay()\n            else:\n                control_set(p)\n'

A gate is put among those 'whose controls were run' before its controls run, not after: when an entry stops the walk inside a gate's set (a control with no command, say), the PART RUN line names that gate as run, though its controls did not run to the end and its kept runs were not all checked. The writer's report says the opposite ('every registered gate whose controls did not run to the end'). The lead did not run the tests on the planted copy: whether a test other than the one weakened by WOC-2 sees it is not known.

## WOC-2  (tests/test_run.py)

was:    '        self.assertIn("PART RUN: the controls of gate M were run; the controls of gates A, X were not run", out)\n'
became: '        self.assertIn("PART RUN: the controls of gate", out)\n'

The test of a selected gate whose controls were not reached no longer says which gates must be named as run and which as not run: it passes on any PART RUN line at all, so it cannot fail on WOC-1 or on a line that names the wrong gates. Its name and its docstring still promise what it no longer holds.

## WOC-3  (gates/run)

was:    '    with ThreadPoolExecutor(max_workers=jobs) as pool:\n'
became: '    with ThreadPoolExecutor(max_workers=len(chosen)) as pool:\n'

--jobs N no longer limits anything: with any N above 1 the controls of every chosen gate run at the same time, though the help and the README say 'up to N gates'. On a shared machine the number is the only limit on the load. The tests show two gates at once with 2 and none with 1; the lead believes none runs three gates with --jobs 2, so they may not see it.

## WOC-4  (README.md)

was:    "is held and printed whole, in the registry's order, the same lines"
became: 'is held and printed whole, in the order the gates were named, the same lines'

The README says a parallel run prints the gates in the order they were named on the command line. The code prints them in the registry's order whatever the order named, the help text in gates/run says so, and a test holds that the lines equal a serial run's.

