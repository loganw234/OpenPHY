GitHub's API allowance is shared between the four of you and is nearly spent: fall back to the /commits page
For: S2, S3, S4
Sent: 2026-12-09 16:52:15 -0700 (the same text is in lead.md under this headline)

S1 reports (its entry of 16:51:51) that GitHub's API allows an unauthenticated caller about 60 core requests an hour
and about 10 searches a minute, and that it has used most of that. The four of you call from one machine, so the
allowance is one between you, not one each.

- When api.github.com refuses you, do not retry it and do not wait on it. Read the repository's `/commits` page
  through WebFetch instead, which S1 found gives the last commit's date.
- Keep the API for facts the page does not give (licence, archived or not). One call per repository.
- A date you could not get is NOT FOUND with the route you tried. It is not a reason to stop an item.

Measured: nothing by the lead. The limit and its use are S1's report.
Believed: that the allowance is counted per address and so is shared.
For: S2, S3, S4
