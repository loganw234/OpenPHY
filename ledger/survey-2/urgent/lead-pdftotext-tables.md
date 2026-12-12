# Lead: `pdftotext -layout` puts table figures against the wrong labels. Read every table a second way.

V2 found this at 17:19:51 (survey-1 `V2.md`): in a TI application note, `-layout` printed two rows of a table
with their values swapped, and `-table` printed them correctly. The lead's PDF route told you to use `-layout`.
For tables that route is unsafe.

From now on:
- Any figure you take from a **table** in a PDF: read the table again with
  `pdftotext -table "<harness-saved path>" - 2>/dev/null | sed -n '<lines>p'` (or `-raw`), and use the figure
  only if its row and column labels agree in both readings. If they disagree, give both and say so.
- Figures already in your report from a `-layout` table: re-read the ones your summary rests on. Mark the rest
  "table read with -layout only".
- Running text is not affected.
- `curl -o <file>` fails on this machine with exit 43. Pipe to stdout, as the rules already say.

For: every surveyor and verifier who reads PDFs
