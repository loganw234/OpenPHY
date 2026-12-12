Saved by the lead from GF1's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. GF1 is the writer of
gate F1's revision round (the ring oscillator's gate; branch gate-F1, commit b27dde8). The report's "&lt;" and "&gt;"
are as the message carried them.

# GF1 revision report

The round is done. Gate F1 now has check 8 for the adjacent-edge jitter line, and the passing stub passes it at 71 fs rms against the 569 fs line. The four stubs each give their required verdict. pass_ring took 28.6 min and the four controls 55.2 min, under the 30 and 60 minute limits. The break harness catches 74 of 74. It is committed as `b27dde8` on branch gate-F1, after seam-5 was merged as `7bc7be4`; nothing is pushed.

## Check 8: the jitter line

**What the tools allow.**
- ngspice-47 has no pnoise analysis, and a transient carries no device noise: two noiseless runs with different seeds came out identical value for value.
- A `.noise` analysis with OSDI's PSP models does give device noise.
- So check 8 works in two steps:
  1. A `.noise` analysis of one stage at the ring's balanced point gives the density of the difference of its two output currents (1.16e-21 A²/Hz over 0.31 to 5 GHz on the stub).
  2. Half that density goes as an independent white current onto each of the eight phase nodes, in a transient of the loaded ring at 1.25 GHz.
- The figure is the rms over 40 periods of the intervals between clock edges one bit apart (phases 0, 2, 4, 6), each kind of interval less its own mean.

**1. Hand model, written in the ledger before any noisy figure.** σ_adj² = S_i·V_se/(C²·SR_d³), good to a factor of 2 either way. All its inputs come from the gate's own noiseless runs. On the stub it gave 2.75 ps for the probe's injected density, against a measured mean of 3.15 ps (ratio 1.15).

**2. Measurement on the passing stub.** 0.0710 ps rms, one-sided 95% bounds 0.065 to 0.078 ps, against 0.569 ps: PASS.

**3. Control, run on the parcel's ring every time** (limits stated beforehand in `authority.json`):
- 8a: a known source, sized by the model to move the figure by one line, moved it 1.20 times what the model predicts; the limit is a factor of 2.
- 8b: four times that density moved it 1.95 times as far, where 2 is wanted within 10%.
- 8c: the simulator's own floor is 0.165 fs, 0.0023 of the figure.
- If any of 8a to 8c fails, check 8 is not judged.

**4. Plain statement.**
- **What it measures, it resolves.** 8b shows on every run that the gate tells the line from twice the line. It cannot tell the line from 1.1 times it: with 40 periods the bounds are about ×0.92 to ×1.10, so a figure within about 10% of the line is NOT DECIDED, which is a FAIL.
- **Whether the injected noise is the ring's own, nothing in this toolset can check.** The conversion leaves out:
  - the noise of the switching half-cycles;
  - the tail's common-mode noise;
  - flicker noise. Computed by hand from the stub's spectrum, it would add about 9% to the rms from a 10 kHz lower edge (not measured).
- On the stub the gap is large (71 fs against 569 fs). On a ring within a factor of 2 of the line, a PASS should not be relied on. Whether this stays a pass line is your decision; the gate prints it as judged.

**Band and count.**
- For edges one bit apart, 10 kHz to 2.5 GHz holds 0.88 of the rms, so the upper edge leaves out about 12%. Proposal: no band (edge to edge), with sources white to at least 20 GHz.
- The 10 kHz lower edge and the 1e5 cycles do nothing for white noise; only flicker noise would feel the lower edge.
- Proposal for the count: set it by the uncertainty wanted. 40 periods give about 10% at 95% one-sided.

**Probes.** Probes 2 and 3 showed:
- the earlier 14% gap between step sizes was a different draw of the noise, not a bias of the step;
- 8 ns spacing runs equal 12 ns runs;
- a 1 ps step equals 0.5 ps for spacing (differences up to 2.1e-6 turn against sds near 1e-3).

Probe 1 (17 min, 10:09 to 10:26) ran without a TimeSheet booking; it is in the ledger.

## The other F1 items

- **Phase spacing is now decided.**
  - Centre: the run without mismatch. Spread: one pooled sd when the four stages are one subcircuit.
  - Two looks, 20 seeds then 30 more, each one-sided at 0.95 (Bonferroni, overall 0.9). Still undecided after the second look is a FAIL.
  - The stub passes at the first look: 0.00548, 0.00534 and 0.00525 of a period, upper bounds up to 0.00608, against 0.0075.
  - fail_unequal fails at the first look at all three frequencies.
- **The kit's mismatch model draws per instance, whatever the device's size.** So a parcel can lower its spacing figure by splitting devices into more instances, whether or not silicon's spread falls the same way. The gate cannot see whether a split is honest; your verifier, reading the netlist, can (README line 297).
- **0.9 V option.** On the stub it reaches about 1.21 GHz (1.57 at 1.0 V) against the 1.919 GHz line, so the stub says nothing about the core supply (README line 307).

## The eight faults

1. One finiteness test (`check.finite`) prints a FAIL naming the figure.
2. Every value that decides a verdict is in `authority.json` with its reason, and the gate refuses a file without one. Lines chosen after seeing results say so, with the figures seen.
3. Kept runs were made last, each twice, compared under the masking (below).
4. The generator is the only Python child and carries `-I -B`; the test `Children` reads its command.
5. Every test has a break aimed at it.
6. The baseline ran twice with the same names and results.
7. My cannot-see list went in the ledger before the README walk. Every item ends as "stated, README line N":
   - per corner, line 317: slow judges reach, 6a/6b, 8 and 4; fast judges only cover; typical is not run;
   - the ring's own noise 320; flicker 323; the other phases and frequencies 328;
   - supply noise 330; regulator 331; layout 332; interpolator 334; mismatch and device splitting 336;
   - spacing between the frequencies and at the fast corner 338; between sweep points 339; start-up 341; duty cycle 342;
   - checks after the first FAIL 343; a generator that sizes only when the profile looks scaled 344;
   - a process outside the generator's session 346 and 170; a generator writing the tree 172;
   - a stage that recognises the stimulus 176; the kit's models 178; how ngspice reads the subset 179.

   One added, on neither list: spacing and jitter run where the tuning lands, up to 2% off the line's frequency (line 325). Per case: fail_speaks reaches only 5b, fail_slow only check 1, fail_unequal everything through check 4, pass_ring every check.
8. Lines chosen after seeing results are marked (sweep points, spacing seeds, step and run length, jitter periods and step), with the figures seen.

## For all four

- **Lines read whole.** Every key absent, of the wrong shape or unknown is a FAIL naming it, before the generator runs. The stand-in profile carries `chain_delay_ps`.
- **A line other than F1's.** `--line-ghz` marks every printed line, and the verdict is never the plain pass.
- **Unexpected error.** It ends on `FAIL   the gate itself stopped on an error: ...`.
- **Break harness.** It meets rules 1 to 5, and each break counts only if the tests it names fail. Run whole on the final files in the image:
  ```
  baseline: 78 tests, 78 passed, 0 skipped (none), the same names and results in two runs of the unbroken copy
  74 of 74 breaks caught by the tests aimed at them (0 not applied); 78 of 78 tests that passed have a break; against the baseline above
  ```
- **Time** (aibox, `--jobs 1`):

  | Stub | Time in the gate | Result |
  |---|---|---|
  | pass_ring | 1713 s (28.6 min) | PASSED |
  | fail_unequal | 1342 s | fails 4 only |
  | fail_slow | 259 s | fails 1 only |
  | fail_speaks | 0 s | fails 5b only |
  | all four controls | 3314 s (55.2 min) | |

  The cuts and what each costs are in README line 389. The longer run is kept as `--all --more-reports`.
- **Kept runs.** Made from the desktop the way gates/run makes them: `env/run -- python3 -I -B check.py ...`, standard output kept, standard error empty. Each stub ran twice, and all four pairs are the same under the masking.

## Proposed registry entry

`gates/parcels.json` is yours; this is the entry I propose:

```
gate_sha256        4523960cfdb00dba5bec3e025da9606bbe2f8dc98260268da0006b771d723253
pass_lines_sha256  6c9baaf0c6fd15e659e333a8680b29853ab31ffa51716f83dcd970e6c40dba02
in_image           true
command            ["cells/ring/gate/check.py"]
controls           the four stubs, as before
```

Each control runs `cells/ring/gate/check.py --profile cells/ring/gate/profiles/ihp-sg13g2.standin.json --sky130-profile cells/ring/gate/profiles/sky130A.standin.json --generator cells/ring/gate/stubs/<stub>.py`. fail_speaks, fail_slow and fail_unequal must fail; pass_ring must pass. Each is kept as `cells/ring/gate/controls/<stub>.txt`.

## Housekeeping

- Bookings B1056 and B1069 are released.
- All my aibox runs ended by 13:08, before 14:30, so none needed your start gate, and none is still going.
- The probes in `cells/ring/_dev` were removed and never committed.
- The ledger is `.ledger/round-1/GF1.md`, appended only.

Files are in `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F1\cells\ring\gate\`:
- check.py
- bench.py
- authority.json
- README.md
- tests\breaks.py
- tests\test_revision.py
- controls\
