# Plan review: the ledger and the rules

This folder is the record of the review of the lead's draft plan of record. Opened 2026-12-09.

## The rules are survey 1's, with the changes below

Read `..\survey-1\README.md` for the one rule, the tags, how to read the web, and the form of a ledger entry.
Four things differ here, and each was learned in the surveys.

1. **A brief overrides this file and survey 1's wherever they differ.** A reviewer's brief says what it may and
   may not open. Follow the brief.
2. **Fetched text may be kept while you work.** You may keep fetched pages, extracted text and your own scripts
   in your own scratch folder. Before you finish, delete everything that came from the web, list the folder, and
   say in your report that you did. Write nothing to `/tmp`, the home folder, or anywhere outside your three
   places.
3. **A figure from a PDF table is read two ways.** `pdftotext -layout` swapped or shifted rows in six tables
   in the surveys. Read the table again with `-table` or `-raw` and use a figure only where the labels agree.
4. **Report headers do not carry times.** Times go in ledger entries, from `date`.

## Your three places

- your report, under `research\plan-review\`
- your ledger file here, append only, named for you
- your scratch folder under the session scratchpad, `plan\<your name>\`

## The form of an entry

    ## <date and time from `date '+%Y-%m-%d %H:%M:%S %z'`> | <headline>

    <body>

    Measured: <what you read or ran yourself>
    Believed: <what you are taking on someone's word>
    For: <who should read this>

Append with:

    printf '\n## %s | %s\n\n' "$(date '+%Y-%m-%d %H:%M:%S %z')" "<headline>" >> "<your ledger file>" && cat "<scratch>/entry.txt" >> "<your ledger file>"

## Urgent

A note that every reviewer must see goes in `urgent\` as its own file. Read that folder when you start.
