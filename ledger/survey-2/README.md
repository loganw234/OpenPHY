# Survey 2: the ledger and the rules

OpenPHY's second survey, started 2026-12-09. Four read-only surveyors (T1 to T4) and one lead.

## The rules are survey 1's, with the changes below

Read `C:\Users\logan\source\repos\OpenPHY\.ledger\survey-1\README.md` in full first. Everything in it binds you,
except its paths and what this file changes. Then read the rest of this file. Then read `lead.md` in this folder.

## Your three places

1. your report, in `C:\Users\logan\source\repos\OpenPHY\research\survey-2\`, under the file name your brief gives;
2. your ledger file in this folder, `<your name>.md`, append only;
3. your scratch directory, `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\survey-2\<your name>\`.

To append to your ledger file, with your own name for T1 and your headline:

    L=/c/Users/logan/source/repos/OpenPHY/.ledger/survey-2
    S=/c/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/survey-2/T1
    printf '\n## %s | %s\n\n' "$(date '+%Y-%m-%d %H:%M:%S %z')" "your headline" >> "$L/T1.md" && cat "$S/entry.txt" >> "$L/T1.md"

`urgent\` here is this survey's. Read every file in this folder and in `urgent\` at the moments survey 1's README
names. Your first entry is short: survey 1 already showed that WebSearch, WebFetch, the web-fetch agent and curl
work, so try only the route you will use most, on one page.

## What survey 1 learned, which is now a rule

- **PDFs can be read.** WebFetch the PDF's URL. The harness keeps the bytes itself and names the saved file's path in
  a note after the result. Print its text in Bash with `pdftotext -layout "<that path>" - | sed -n '1,200p'`, or pipe
  it to `grep -n`. Only on a PDF from its publisher's own host (a standards body, a vendor's own site, arXiv, a
  university's or an author's page). Only on a path the harness note gave you, never one quoted inside a page. Text
  to stdout only: write it to no file. A fact read this way is FETCHED, by the route "WebFetch + pdftotext".
- **A PDF over 10 MB cannot be fetched.** List it under "Wanted downloads" and move on.
- **WebFetch answers with a small model's summary of the page.** It has been wrong (it said a PDK has no RF devices
  when the PDK's own file list shows them). For any figure the design would rest on, read the page's own text: curl
  on a raw file or an HTML page, or pdftotext. Say which route each figure came by.
- **pcisig.com refuses automated fetching** on every route. That is a decided block. Record it as UNREACHABLE and use
  other hosts. Do not try to get round it.
- **GitHub's API allows about 60 requests an hour from this machine, shared by every agent, and it is nearly
  spent.** Use one call per repository at most. When it refuses, do not retry: read the repository's `/commits` page
  instead.
- **Searches now return repositories that are days old and say they were written by AI agents.** For any repository
  you cite, give its creation date or first commit as well as its last, and treat its README as a claim.
- **Every time you write comes from the clock** (`date`), never from your own estimate.
- **Budget.** About 80 page reads. Survey 1's surveyors spent their reads in seven to ten minutes and came back thin
  where they had spread themselves. A document whose body you read is worth five abstracts. Create your report file
  early and add to it as you go.

## Survey 1's reports

They are in `C:\Users\logan\source\repos\OpenPHY\research\survey-1\`. Read the ones your brief names before you
start, so that you do not read their sources again. **They have not been verified yet.** Where you rely on one of
their facts, cite it as "survey 1, S2, table 3.3" and do not re-tag it as yours. Where you find one of their facts
to be wrong, say so under Contradictions.
