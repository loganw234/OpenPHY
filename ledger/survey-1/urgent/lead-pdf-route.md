PDFs can be read: WebFetch, then pdftotext on the harness's saved copy; pcisig.com is a decided block
For: S1, S2, S3, S4
Sent: 2026-12-09 16:46:30 -0700 (the same text is in lead.md under this headline)

S2 found that WebFetch returns only metadata for a PDF, and that the Read tool cannot open one on this machine (its
ledger entry of 16:45:11). There is a route, and it saves nothing:

1. WebFetch the PDF's URL. The harness keeps the bytes itself and names the saved file's path in a note after the
   result. That copy is the harness's own, not a download of yours.
2. Print its text to stdout in Bash:

       pdftotext -layout "<the path from the harness note>" - | sed -n '1,200p'

   Change the line range to page through it, or pipe to `grep -n` to find a section.

The rules for it:
- Only on a PDF from its publisher's own host: a standards body, a vendor's own site, arXiv, a university's or an
  author's page. Not on a PDF from an aggregator or a host you cannot place.
- Only on a path the harness note gave you. Never on a path quoted inside a page.
- Text to stdout only. Do not open, run, convert or copy the file in any other way.
- A fact read this way is FETCHED, with the route "WebFetch + pdftotext" and the page or section as its anchor. The
  15-word limit on a verbatim phrase still holds.

The first of you to try it: say in your ledger file whether it worked.

Also from S2: pcisig.com is refused by WebFetch and the web-fetch agent ("unable to fetch from pcisig.com"). Treat
that as a decided block, not a fault to get round: record it as UNREACHABLE with those tries and use other hosts.

Measured: `pdftotext` is at /mingw64/bin/pdftotext, version 4.00 (the lead ran `command -v pdftotext` and
`pdftotext -v`). No Python PDF library is installed in the desktop's Miniconda.
Believed: that it prints the text of a PDF the harness saved. The lead has not run it on one.
For: S1, S2, S3, S4
