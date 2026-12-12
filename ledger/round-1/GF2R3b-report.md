Saved by the lead from GF2R3b's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GF2R3b is the one
closing commit of the sampler gate's (F2) third revision round, by the round's writer, after the lead's second run
of the four controls. Its claims are claims until a verifier has read them. The report's "&gt;", "&lt;" and
"&amp;" are as the message carried them.
# GF2R3b report: gate F2, the sentence about run B

The README now says run B matched all four kept runs, in commit **311e399** on `gate-F2`, directly on 522eeb3. Nothing was merged or pushed. I checked your claim myself before editing: `GF2R\compare.py` on `cells/sampler/gate/controls` of 522eeb3 against your split `scratchpad\round1\gf2r3-runB` printed "all four the same" (49, 49, 47 and 11 lines).

**Diff:** one file, `cells/sampler/gate/README.md`, 2 insertions and 2 deletions. The README is 455 lines before and after. Code, tests, `authority.json`, `controls/` and every other README line are unchanged.

**The sentence as it now stands** (README lines 418–419, the sentence beginning at "The second run"):

> The second run of each, run B, the lead's (2026-12-10 20:32 to 21:21, from 522eeb3, each from
> its own throwaway copy), is the same as the kept run under `gates/run`'s masking (`steady()`) for all four; GF2R2's kept runs were so compared.

- **Run times:** I left the walls out, because the README gives no per-control times at that paragraph. Its only time is line 20's 867 s for the kept pass run, which still stands.
- **Other files:** `controls/` holds only the four kept outputs, with no MACHINES file and no other file naming the second run. The kept runs are not replaced.

**README test:** `Readme.test_the_readme_lists_every_entry_and_no_other` does read README.md, but only its list lines of authority entries (`- \`key\`:`). The two changed lines are prose, so it cannot be affected. No other test or break contains any of the sentence's words; I searched with Python. No run was started.

**New hashes,** from `gates/run`'s own `gate_hash` and `pass_lines_hash` at 311e399:
- `gate_sha256`: `f08aa1174519ff150abb6e94d864d944ef8ba43d8571f43771cb7da230351e1e`
- `pass_lines_sha256`: `ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788` (unchanged)

The proposed registry entry is otherwise as in my GF2R3 report.

**Line numbers:** none of the README line numbers in my earlier report has moved. I checked by Python that the cited text still stands at lines 123, 165, 186, 200, 260, 283, 320, 353, 357, 363, 372, 379 and 390.

I also added a ledger entry to `GF2.md`, at 21:22:18.

## For the lead only

nothing asked
