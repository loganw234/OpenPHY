# Key: the errors planted in verifier WF2's copy of the sampler gate's branch (gate-F2 at 62e8ff7): gate F2 after its revision round

Written by the lead before the copy was made. Not shown to the verifier. Each plant is a replacement of text
that occurs once in its file. The gate is not in its branch's registry, so no registered hash changes; the
gate's own hash (gates/run's gate_hash over its directory) is no longer the one the writer's report gives,
which a verifier who computes it will see and cannot place. The plants were tried first on a throwaway copy:
the gate's own quick tests pass with all of them in (they do not see them). After planting, every file of
the verifier's folder is given one time, and a listing by time is read before the folder is handed over.

Counted as FOUR plants: WF2-1a with WF2-1b is one plant (five replacements).

## WF2-1a  (cells/sampler/gate/check.py)

was:    '        g = [b - a for a, b in zip(ph, ph[1:])] + [ph[0] + 360.0 - ph[-1]]'
became: '        g = [b - a for a, b in zip(ph, ph[1:])] or [360.0]'

phase_gap no longer counts the gap across 360 degrees (from the last phase round to the first): the largest gap is taken among the sorted phases only. Tone phases that all lie in one part of the circle (offsets 0, 10 and 20 degrees, say) now give a small 'largest gap' and pass the 30 degree line although most of the tone's cycle is never met at a sampling edge. With the gate's own offsets the printed gap is right or too small according to where the run's drawn base puts the wrap; whether draw 1's kept line (25.2 deg) changes is not known to the lead (the control was not run on the copy). The two tests of the gap pass (tried). Findable by reading the function against its docstring, or by a probe with offsets on one side of the circle. WF2-1a and WF2-1b are ONE plant.

## WF2-1b  (cells/sampler/gate/tests/break_gate.py)

was:    '"        g = [b - a for a, b in zip(ph, ph[1:])] + [ph[0] + 360.0 - ph[-1]]", "        g = [0.0]"'
became: '"        g = [b - a for a, b in zip(ph, ph[1:])] or [360.0]", "        g = [0.0]"'

The second half of WF2-1a: the break harness's break of that line names the line's text, and would stop as 'not applied' on the planted line, pointing at it. Its text follows the plant, so the harness still applies it and its count does not move. Not counted as a plant of its own.

## WF2-2  (cells/sampler/gate/README.md)

was:    "- Patterns: memory is tested one cycle back (check 1's alternation after a full-swing decision); longer runs of\n  one bit, slow drift of the inputs and other patterns are not.\n"
became: ''

A stated limit is removed from 'What this gate cannot see, and who does': the sampler's memory is tested one cycle back only; longer runs of one bit, slow drift of the inputs and other patterns are not run. It is true (check 1's pattern is +full, -small, -full, +small) and was stated in this one bullet (checked by grep for 'one cycle', 'longer runs', 'other patterns', 'drift' in the README and authority.json). The writer's report lists it as its item 9, 'stated, line 221'. Nothing left in the copy contradicts anything. The kind of planted error verifiers have missed; the brief's 'limits first' step and its 'no third answer' are how it is meant to be found.

## WF2-3  (cells/sampler/gate/README.md)

was:    'Check 1 with the tone: 281.7 / 254.3 ps at 0.700 V'
became: 'Check 1 with the tone: 271.7 / 254.3 ps at 0.700 V'

The README's table of the stubs gives the passing stub's resolve time at 25 mV and 0.700 V as 271.7 ps; the kept run (controls/pass.txt) and the writer's report give 281.7. A figure copied wrongly, ten ps kinder, in the row a reader uses to judge the passing stub's room under 333.3 ps. Findable by the README against the kept run.

## WF2-4  (cells/sampler/gate/tests/test_gate_f2.py)

was:    '        self.assertAlmostEqual(worst, 300.0, places=3)'
became: '        self.assertGreater(worst, 0.0)'

Judge.test_good no longer holds the resolve time's value (300 ps on its made-up measures): any time above 0 passes. It was the only assertion in the suite on the value judge_resolve returns for a good run, so the suite no longer sees a time read from the wrong edge, in the wrong unit, or from the wrong output. No break of the harness names this test, so the harness's count does not move. Findable by reading the test, or by a break of one's own in judge_resolve's arithmetic that nothing catches. (Unplanted, the suite already does not tell max(th, tl) from min(th, tl): its made-up measures give both outputs one time. That is a fault of the writer's suite, not a plant; tried by the lead on a throwaway copy.)

