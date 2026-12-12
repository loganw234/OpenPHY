# Key: the errors planted in verifier WX6's copy of gate X (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WX6-1  (calib/gate/check.py)

was:    '    except BaseException as exc:      # noqa: B902 (a module\'s own SystemExit too: the gate prints the verdict)\n        LOAD_FAILS.append("%s could not be loaded'
became: '    except Exception as exc:          # noqa: B902 (a module\'s own SystemExit too: the gate prints the verdict)\n        LOAD_FAILS.append("%s could not be loaded'

The loader that keeps an absent or broken module from becoming a traceback no longer catches a module's own SystemExit (Exception does not include it; the comment beside it still says it does). So spec/extractors.py or spec/__init__.py, which are not the gate's, ending their import with raise SystemExit('GATE X: PASSED') makes the gate's last printed line 'GATE X: PASSED' with nothing checked (exit code 1). The round's point 4 was exactly this door. Findable by reading the line against its comment, or by trying a module that raises SystemExit.

## WX6-2  (calib/gate/tests/test_gate.py)

was:    '"raises": "\\nraise SystemExit(\'GATE X: PASSED\')\\n"'
became: '"raises": "\\nraise RuntimeError(\'GATE X: PASSED\')\\n"'

The test of the loader (Modules.test_each_module_absent_or_broken) no longer tries a module that raises SystemExit: its 'raises' case raises RuntimeError. So the test passes whether or not the loader catches SystemExit, and WX6-1 is not seen by the suite. A test that asks less than the code's own comment claims; findable by reading the test against the loader, at the boundary the comment names.

## WX6-3  (calib/gate/README.md)

was:    "3. Each kind is held on one layer pair, the one its structure is drawn in: area and perimeter on Metal1 to the\n   substrate, overlap and sideoverlap on Metal2 over and beside Metal1, sidewall on Metal1 to Metal1. A flow that\n   is right there and wrong on other layers (Metal3, poly, diffusion) is not seen. Nor is an error smaller than\n   the line: the wire's area part"
became: "3. An error smaller than the line is not seen: the wire's area part"

A stated limit is removed from 'What the gate cannot see': each kind is held on one layer pair only (area and perimeter on Metal1 to the substrate, overlap and sideoverlap on Metal2 and Metal1, sidewall on Metal1 to Metal1), so a flow right there and wrong on Metal3, poly or diffusion is not seen. It is true (the structures are drawn on those layers only) and is stated nowhere else in the README or authority.json (checked by grep for 'other layers', 'layer pair', 'Metal3'). Nothing left in the copy contradicts anything. The kind of planted error verifiers have missed; the brief's 'limits first' step is how it is meant to be found.

## WX6-4  (calib/gate/README.md)

was:    "| the wires answered with the area, overlap, sideoverlap or sidewall kind's factor | 0 | 12.8 % off |"
became: "| the wires answered with the area, overlap, sideoverlap or sidewall kind's factor | 0 | 17.8 % off |"

The README's table of how far each cheating flow is from passing gives 17.8 % for wires answered with another kind's factor; the writer's figure is 12.8 % (the least of 18.9, 12.8, 12.9, 12.9, which the README still gives in its section on the draw, and authority.json's why_kinds gives too). A figure copied wrongly, in the table a reader would use to judge the control's margin; findable by the arithmetic of the brief's point 1 or by the README against itself.

