# VB report on P0a

Tree reviewed: `...\p0a-review\OpenPHY` (commit 57b5626), read-only. All experiments were run on copies in `...\p0a-review\work-VB` with `python -I gates/run` (about 55 single-change runs), plus scripts `prof.py`, `ex.py`, `mut.sh` there. `gates/run --controls` was run once (exit 0, about 3 minutes).

## Findings, most serious first

**1. The gate hash skips every `.json` file, so the authority's data can change unseen.** `gates/run:73` (`if not name.endswith((".pyc", ".json"))`). In `model/gate/` the files `authority.json`, `fig17_lead.json`, `fig17_reader2.json` and `stubs/pass_setting.json` hold the paper's figures and the second reader's values. I ran `sed -i 's/0/1/' model/gate/authority.json` (git shows 17 lines changed), then `python -I gates/run`: exit 0. `python -I gates/run --hash` still prints `M 4c228514...ed7d345d`, the registry value. A changed value in fig17_lead.json, a changed stub setting, a new `.json` file and a deleted `.json` file also gave exit 0. This breaks "a gate whose hash has changed" and the plan's "the gate file is the authority". README line 24 says a gate changed without the registry changing fails; that is untrue for JSON. Category: made wrongly.

**2. The kept control outputs no longer match what the gate prints.** `model/gate/controls/fail_latency.txt` and `pass_loop.txt` (in VA's scope, noted only). A fresh `--controls` run differs from both kept files: the 2^-10 jitter-tolerance line (paper readings "0.541 and 0.451" fresh, "0.451 and 0.451" kept) and the 3a closed form (0.03086 / -5.03 % fresh, 0.02931 / -0.00 % kept). The plan says the failing run's output is kept; the kept outputs are not the current gate's output. Category: made wrongly (report to VA).

**3. interface.json has a figure transposed.** `spec/interface.json:24`: "65 to 157 mV", standing "confirmed". FINDINGS table 2.3 and PLAN D2 both say 65 to 175 mV. Compared by reading both. Plan says the file wins, so the wrong figure would become the authority. Category: made wrongly.

**4. A negative control is satisfied by a crash.** `gates/run:268-273`. I registered a control `must: fail` whose stub path does not exist (`model/gate/stubs/NOPE.py`) and one whose script does not exist. Output: `ok gate M, control 'bogus': failed, as it must` and the same for the second. Any nonzero exit, including a missing file or syntax error, counts as the stub failing. The control is then no evidence. Category: gap.

**5. The profile schema does not require a corner's temperature.** `spec/profile.schema.json:22` requires `process_section, supply_v, source`; `temperature_c` is optional (line 26). Plan P0: corners named by "process section, supply, temperature". Experiment: fixture with `temperature_c` removed loads. Also a corner with empty `process_section` loads, a temperature of -1000 loads, and slow, typical and fast may share one process section or have a slow supply of 9 V above fast. "The slow corner has one owner" holds only as a name. Category: gap.

**6. NaN and Infinity load as values.** `spec/profile.py` (`Quantity.__init__`; JSON `NaN` and `Infinity` are accepted by `json.load`). `supplies.core_v.value = NaN` or `Infinity`: LOADED. `gate_delay_ps` of 0 for slow and typical: LOADED. Negative delay is refused only because of the slow-below-typical rule. Category: gap.

**7. Anything under `devices` escapes "each value carries its standing".** `spec/profile.schema.json:107` (`devices`: any object); `profile.py:164 _walk_quantities` only checks nodes that already have all three of `unit`, `standing`, `source`. `devices: {"nmos": {"vth": 0.4}}` and `{"vth": {"value":0.4,"unit":"V","standing":"bogus","source":"x"}}`: both LOADED. Also: `files[].sha256` accepts "", "zzz" or "0000"; duplicate metal names load (first wins); a quantity's `corner` may name a corner that does not exist (only `gate_delay_ps` is cross-checked); a quantity may carry any unit (a delay in "V" loads); `fast` gate delay not required though D13/F1 use the fast corner. Category: gap.

**8. The standing vocabulary differs between the three owning files.** profile schema enum (`profile.schema.json:13`): measured, simulated, computed, read twice, read once, assumed. `spec/interface.json` and `spec/targets.json` use "confirmed", "confirmed, one source", "allotted". A profile therefore cannot carry a FINDINGS [V] figure under the word the rest of the tree uses. Category: gap.

**9. The rate arithmetic message is masked, and some of the plan's rate failures are named wrongly.** `gates/run:96-101` returns early when `budget.py --check` fails. `spec/budget.py` reads `rates.json`, so almost any edit to rates.json trips it first. Experiments: changing `3g0` divider 2 to 4 (line rate 3.0 vs 4 x 1.5 / 4 = 1.5), changing 3.0 to 3.1, changing a protocol, renaming an id: all report only "spec/targets.json is not what spec/budget.py writes" (the 3.1 case also prints a KeyError traceback from budget.py and 6 test errors). Only an edit that budget.py tolerates (osc 1.5 to 1.4; osc 1.62 to 1.7) gets the named "3 Gb/s is not 4 x 1.4 / 2" message. The wrong arithmetic is caught, but not by name. Category: gap.

**10. Wrong-way extractor behaviour.** `spec/extractors.py`:
 - 10a. Duplicate records: first match wins (`:58-63`). `[passed, passed-coupling-unchecked]` for the same extractor and kit ALLOWS a ring claim; the reverse order refuses. A stale "passed" masks a later "unchecked".
 - 10b. Malformed input does not raise `ExtractorRefused`: malformed JSON, empty file: `JSONDecodeError`; top-level list or null: `AttributeError`; a record that is a list: `TypeError` (`ex.py`). The plan says "refuses by name"; a caller catching `ExtractorRefused` is not protected.
 - 10c. `evidence` and `version` may be empty strings; extra keys accepted.
 Category: gap (10a is the one that lets a wrong thing pass).

**11. Registered or merged parcel with no work is not a failure.** `gates/run:274-276`: if `p["work"]` is absent the gate is only noted, even if `merged` is true. The "merged" flag is not checked against the existence of the work or a passing gate. Category: gap.

**12. docs/interface.md agreement is substring-only.** `gates/run:130-142`. Widths: `str(width) in doc`, so JSON widths `[10,20,4]` pass against a doc that says 40 (run: exit 0). Services: the id only has to appear in backticks anywhere (deleting the `transmit_idle` table row and putting the id in a stray line: exit 0). The doc's statements about each service, PIPE signals and timing are never compared. docs/interface.md line 4 says gates/run "fails if this document and that file disagree on either"; it is true only for the gross cases (added/removed width, renamed service: all caught by name). Category: gap.

**13. Crash instead of a named failure.** `gates/run:45 read_json` is not guarded. A JSON file with a trailing CRLF line appended (`spec/interface.json`) printed the CRLF fail and then `JSONDecodeError` traceback, stopping the remaining checks. A missing key in parcels.json does the same. Exit code is still 1. Category: note.

**14. Approval text in PLAN.md, section 1, line 94, is misquoted.** The owner wrote "Create it private for now". PLAN line 94 reads `> 1. Create it as private for now` (an "as" inserted), under a section header (line 42) saying "verbatim and whole". O3 (line 521) has it right. Category: made wrongly. See G below for the rest.

**15. Line-ending check: scope.** `gates/run:25`. Binary list is four extensions (.png .pdf .gds .jpg), while `.gitattributes` lists three (no .jpg). Any other binary with a CR LF byte pair fails by chance (`env/a.gz` with bytes `\r\n`: FAIL). The plan's gzipped timing files and any `.oas`, `.zip`, `.tar` would hit this. A lone CR is not caught (exit 0). Third-party text files with CRLF (kit files, the 8b/10b table) would fail the whole command, and normalising them changes the hashes P0b records. Category: note (see H).

**16. Gate-directory detection depends on the directory being called `gate`.** `gates/run:208-212`. Fine for the plan's rule (`gate/` under the first directory). A gate whose first-directory path is not the parcel's is caught (`startswith` at 185). Tested: gate under reserved cells/ring/gate, under spec/gate, under unowned zzz/gate: all caught. Category: note.

**17. Directory prefix matching has no separator rule.** `gates/run:159`, `:200` (`startswith`). A directory registered without a trailing slash ("model") overlaps "models/" (false positive); a lead directory "spec/" is not confused with "specx/" (tested: specx/a.txt flagged unowned). Registry text uses trailing slashes throughout, so no current error. Category: note.

**18. Fallback tree listing differs from git's.** `gates/run:50-57`. Outside a git repository the walk does not apply `.gitignore` (tested with `GIT_CEILING_DIRECTORIES`: `build/a.o`, `run.log` and `a.raw` were reported as "under no parcel's directories"), and inside a git repository it does. README says a clean checkout; the two give different answers. Category: note.

**19. `committed_alternative` in rates.json is never checked.** `spec/rates.json` last block: changing 0.625 to 1.25 (inside the band, contradicting "outside the band below") gives exit 0. Category: note.

**20. Schema about text is wrong about its own keywords.** `profile.schema.json` "about" lists `minimum` and omits `maxItems`; the schema uses `maxItems` (line 11) and no `minimum`. The loader handles both. Category: note.

**21. Tests that cannot fail, and tests missing.** See E below. Category: gap.

## A. The table of failure modes (python -I gates/run, one change per run)

| Failure mode | Caught | Named | Notes |
|---|---|---|---|
| parcel registered, no gate directory | yes | yes ("parcel M has no gate at model/gate") | |
| gate directory no registered parcel owns | yes | yes | also under spec/gate, cells/ring/gate, zzz/gate |
| .py file in gate changed | yes | yes ("parcel M's gate has changed") | |
| .md file in gate changed | yes | yes | |
| .json data file in gate changed | **no** | - | finding 1 |
| file in a gate sub-directory changed (.txt in controls/) | yes | yes | |
| stub .py in gate/stubs changed | yes | yes | |
| new file in gate (.py, .txt, in sub-directory) | yes | yes | |
| new .json file in gate | **no** | - | finding 1 |
| new .pyc, new empty directory, file in `__pycache__` in gate | no | - | reasonable for .pyc/pycache; empty directory unhashed; a sourceless `.pyc` in the gate dir is importable |
| file deleted from gate (.py, .txt) | yes | yes | |
| .json file deleted from gate | **no** | - | finding 1 |
| rate in rates.json with no test vector | yes | yes ("rate 3g0 has no test vector...") | |
| test vector for something that is not a rate | yes | yes | |
| test vector path that does not exist | yes | yes | |
| vector due with a parcel that is not in the registry | yes | yes | |
| vector due with a merged parcel, no path | yes | yes | |
| kit with no profile, parcel A merged | yes | yes (one line per kit) | tested with A registered and merged |
| kit with no profile, A not merged | note only | - | as designed |
| file under no owner (top-level, sub-directory, prefix `specx/`) | yes | yes | |
| file in a reserved parcel's directory (cells/ring/, calib/, rtl/) | yes | yes | |
| two parcels overlapping (same dir, nested, no-slash form, lead dir) | yes | yes | |
| duplicate parcel id | yes | yes | plus 10 knock-on lines |
| gate not under parcel's first directory | yes | yes | |
| CRLF in .py, .md, .json, .txt, extensionless `gates/run`, `.gitattributes` | yes | yes | |
| CRLF in .png/.jpg/.PNG | skipped by design | - | |
| CRLF inside an unlisted binary (.gz) | false alarm | yes | finding 15 |
| lone CR | no | - | |
| spec/targets.json edited by hand (value, whitespace, deleted) | yes | yes ("is not what spec/budget.py writes") | |
| budget.py changed without targets | yes | yes | |
| rate whose arithmetic is wrong | yes | **often not by name** | finding 9; named only when budget.py does not fail first |
| rate osc out of band | yes | yes | |
| rate count not ten; duplicate rate id | yes | partly | extra rate caught via vector message and targets mismatch; duplicate id caught by targets mismatch plus vector message |
| doc and JSON disagree on a width (added, dropped, changed) | yes | yes | |
| width differs only by substring (4 vs 40) | **no** | - | finding 12 |
| doc and JSON disagree on a service (added, renamed, row deleted) | yes | yes | |
| service id moved out of the table into prose | **no** | - | finding 12 |
| registered/merged parcel with no work | **no** (note) | - | finding 11 |
| negative control that crashes | **no** | - | finding 4 |
| malformed JSON in a data file | crash with traceback | no | finding 13 |

Failure modes the plan lists and not fully caught: "a gate whose hash has changed" (JSON, finding 1); "a rate with no test vector" and "a kit with no profile" are caught.

## B. Profile schema and loader

Understands every keyword: the set of keywords used in the schema minus `_KNOWN` is empty (script check). It refuses a keyword it does not know when it reaches that sub-schema (`pattern`, `maximum`, `oneOf`, `const`, `minLength`, `format`, `uniqueItems` all refused), but not in a sub-schema that no data reaches (a `pattern` on an absent optional property: accepted). `$ref` sibling keywords are checked. The loader refuses: wrong type, bool as number, `schema_version` 2/true/1.0, missing slow/typical/fast, missing slow/typical gate delay, empty `files`, ranges of 1 or 3 entries, strings in a range, value and range together, neither, high-to-low range, NaN range, delay at an unnamed corner, `corner` entry disagreeing, slow faster than typical, extra keys, non-object root, non-JSON, bad bytes. What passes that should not: findings 5, 6, 7, 8. "A range stays a range" holds (`value()` refuses a range; checked). Duplicate JSON keys: last wins silently. `Profile.corner()` returns the corner with its section, supply, temperature (if given).

Nothing in `gates/run` or the tests prevents another reader of profiles ("the one loader"); only convention.

## C. spec/extractors.py

No file: refuses everything by name ("does not exist"). Each of the 4 claims with "passed" and with "passed, coupling unchecked": ring, rotator, clock wiring refused by name when unchecked; "other" allowed (matches D13). Another kit or extractor refused. Unknown result, unknown claim (case, None, list) refused. Record missing a key: refused by name. Findings 10a to 10c. Also note the default path `calib/passed.json` is under parcel X's reserved directory; absent now, so everything is refused.

## D. rates.json, interface.json, interface.md

rates.json: ten rates; each of the 10 matches the plan's D6 table (rate, oscillator, divider, protocol); all N x f / D holds; band 1.25 to 1.62, N=4, dividers 1, 2, 4 match `spec/targets.json` frame; committed alternative 2.5 / 0.625 / 1 matches D6.

interface.json: widths 10, 20, 40 (FINDINGS 7); 600 mV; 5 kilohm and 120 ns; 8 to 10 ns; 106.7 ns; 100 to 300 mV; 0.8 to 1.2 V; 3.0/3.5/4.0 dB; 400/600/800/1200 by 0/3.5/6/9.5; 128 ns and the 18-bit word: all agree with FINDINGS and their standing ([V] = confirmed; SATA threshold "[V], one source"). Wrong: finding 3. The `termination_calibration` figure is marked "confirmed" but FINDINGS 26's headline sentence carries no mark: the [V] attaches to "18 of 22 slices", the SATA part is [1]; the "usually an off-chip precision resistor" has none. Standing probably overstated (note). All five `timing` values are null although FINDINGS gives answer times for four of the services; PLAN D3 says the document "gives each service's timing". The file says why (not set yet). Only two services name a PIPE signal.

interface.md: no table copied from PIPE; mentions two PIPE signal names (`TxDetectRx`, the coefficient word); matches the JSON on widths and the five services; D3 timing absent as noted.

## E. tests/test_p0a.py

24 tests, 1 skipped (the A/F1 seam test, which skips twice over, so cannot fail yet; its call `generator.first_step` is an API nobody has defined). `test_the_real_tree_refuses_until_x_has_written` does nothing if `calib/passed.json` exists (cannot fail then). Mutation test: I changed `spec/profile.py` and `spec/extractors.py` one line at a time and ran the suite. Caught (test fails): drop exactly-one, drop range order, drop slow-below-typical, drop delay-corner-name, drop clock wiring, drop rotator, ignore kit, ignore extractor, no-file fallthrough, drop result validation, drop claim validation. Survived (suite passes): drop the "corner entry says X" check; drop unknown-keyword refusal; drop `exclusiveMinimum` (supply of 0 or negative); drop `maxItems`; bool accepted as number; drop `_walk_quantities` quantity check; drop required `version`/`evidence`. No test at all for: `gates/run` (any registry check), rates.json, interface agreement, the CRLF check, the loader refusing an unknown schema keyword, temperature, standings. The names match what the tests do for the ones that exist.

## F. README.md

True: the table of places, the one command, `--controls`, "Round 1 has begun", approved 2026-12-09, licence not chosen. Untrue or loose: "if a gate has changed without the registry changing" (not for .json files, finding 1); "needs Python 3 with numpy and nothing else" (also uses git when present, and gives a different answer without it: finding 18); `--hash` is undocumented. No licence file exists (README says so).

## G. The owner's approval in PLAN.md

Against the five lines:
- Top bold line (line 3): "APPROVED by the owner, 2026-12-09. His words are at the end of section 1, and his answers are entered at O3, O4 and O9 in section 5 and in section 10." No quote. Fair. It says "apart from those entries the text is as he approved it": I did not check that.
- End of section 1 (lines 90-98): line 1 misquoted ("Create it as private for now"); lines 2, 3, 4 and `*Plan is otherwise approved` are verbatim (repr check of the lines). The sentence above the block ("in answer to four questions (whether to create a repository ...; the tool image download and three small fetches; whether the Overseer desk or TimeSheet covers ...)") is the lead's description of the questions, not marked as such; "three small fetches" and "the disk" are not in the owner's message and not in the brief I was given. The next paragraph is marked "The lead's reading".
- O3 (line 521): quote verbatim; reading marked. OK.
- O4 (lines 534-535): "Fine to download" and "No need to request for downloads" verbatim. The connecting words "and of the Overseer desk and TimeSheet" and the application of "Fine to download" to the image, the three fetches and the disk are not marked as the lead's reading (O3 and O9 mark theirs). Note.
- O9 (line 560-563): quote verbatim; reading marked. The lead's reading adds "A run of ten minutes or more ... is still booked in TimeSheet, as before": this is inside the marked reading. OK.
- Section 10 (lines 772-775): "*The owner's answer, 2026-12-09,* is quoted whole in section 1. Items 1 to 3 are answered there. Item 4 is answered for runs over an hour." Not a quote. "Items 1 to 3 are answered there" is the lead's reading: item 3 (two third-party repositories and one code table) is not named in the owner's four lines, and item 4 (runs of ten minutes, booked in TimeSheet) is a different question from the long-run rule; neither is marked as the lead's reading. "Quoted whole" is false because of the misquote above.

## H. The lead's two departures

1. Registry lists M registered and nine reserved: harmless and useful on balance. It fills the plan's "no two parcels can claim the same place" and makes later parcels' directories checkable; I checked the nine reserved directories against the plan's table and they match. Cost: any file placed in a reserved directory fails the command until P0b registers the parcel, so a lead who wants to drop a stub there (the 8b/10b table into `rtl/` or `tb/`, a kit file into `calib/`) must first edit the registry; and the "parcel with no gate" test never covers a reserved parcel. Plan text "lists only M" is now not literally true; plan lines 633-634 should be updated. Neither check is weakened.
2. CRLF: any text file rather than a script. Harmless to the plan's purpose and stricter. Cost: the binary list is short (finding 15), so a binary or a third-party file with CRLF fails the whole command, and normalising third-party files changes their hashes in P0b.

What else P0a does that the plan does not ask for: `--hash`; `merged`, `due_with`, `enters`, `entered` fields; `spec/interface.json` carries figures with standing (plan: widths and services); `committed_alternative` in rates.json; reserved list; `kits.json` `role` and `files: []`. Asked and not got: a licence file (plan lists it as the lead's in P0a; the lead documents that none is chosen, O1); the plan's D3 timing per service (null); temperature in every corner (finding 5); `.gitignore` and `.gitattributes` present and correct.

## What I checked and found right

Rates and the plan's table; ten rates and the band; kit list in `env/kits.json` against the registry's kit check; `.gitattributes` and `.gitignore` content; the gate hash recomputed (`--hash`) equals the registry for M; the unknown-gate, unowned-file, reserved-directory, overlap, vector and merged-kit checks (table); the targets-file hand-edit check; the extractor refusals by name for ring, rotator and clock wiring; `value()` refusing a range; `--controls` run once: failing stub fails the gate, passing stub passes it, exit 0; widths and figures in interface.json other than the one in finding 3.

## What I did NOT check

- `spec/budget.py` and `spec/targets.json` content, and `model/gate/` (VA's). I saw only that `--check` fails on an edit, that a controls run completes, and that the kept control outputs differ from fresh ones.
- That the M gate's authority figures (Table II, Fig. 17 readings) are right; no page images were read.
- The hash of the registry value across Windows and Linux (the registry hash was built from LF files here; I ran only on this machine with Python 3.12).
- Whether the tree is a clean checkout from git (I did not run `git status` or compare against the commit beyond using the copy).
- Section-by-section comparison of PLAN.md outside the six approval places and the P0 section; I did not verify the header claim that apart from the entries the text is as he approved it.
- Every figure in `research/FINDINGS.md` itself; I trusted its marks and compared interface.json to it.
- Any symlink, case-sensitivity, Windows path-separator or very long path behaviour of `gates/run`.
- Behaviour with a Python older than 3.12 (README says "Python 3").
- The FINDINGS items 8 to 11 beyond the ones I compared; whether PIPE tables were copied into `research/` (the plan says they are there and should not go public; not a P0a file).
