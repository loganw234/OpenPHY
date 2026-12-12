"""PLAN.md's section 12 and its lead's notes, held to spec/targets.json.

Run: python -I -B -m unittest discover -s tests -t . -p "test_plan_amendments.py" -q

Section 12 is the text from the line "## 12. Amendments after approval" to the next line that begins "## ", or
to the end of the file. A7 is the text of section 12 from the line that begins "**A7. " to the line that
begins "**A8. ". Sections 1 to 11 are the text from the line that begins "## 1. " to section 12.

What this holds, and nothing else:
1. Every occurrence in the plan of the opening words of the owner's two later answers ("Try for 5", "Hold to 6")
   goes on exactly as his words do and ends where they end. Only a line break, with indentation and a
   quotation mark "> " after it, may stand where his words have a space. After his last word may come only a
   line's end, the file's end, a closing quotation mark (straight or curly), or a closing bracket ")" or "]".
   Where his last word ends a line, the next line may not be a line of a quotation block (begin with ">").
2. Every key of limits_of_this_budget except "about" and "standing" is named in backticks in section 12.
3. Every pass-line key whose rests_on words contain "post-hoc", or the word "after" anywhere, is named in
   backticks in section 12 within a sentence or a table row that also says "after". Every "after" in the
   rests_on words was read by a script when this rule was made, and each says a decision was made, decided or
   added after something (figures, results, a review, a reading or a verifier's check).
4. Every pass-line key whose rests_on words are not exactly the plan's own words for "the plan's row" (the
   words spec/budget.py gives them) is named in backticks in A7. So a key not named in A7 has those words alone.
5. Every bracketed note in sections 1 to 11, that is every "*[" there, every bracket that opens with
   "[The lead" in any case or spacing, and every "lead's note", "lead note" or "leads note" there in any case,
   lies within a note of the form "*[The lead's note, YYYY-MM-DD: ... (Section 12: An, Am.)]*" (a line break
   may stand where a space is), whose date is a real calendar date.
   The pointer names one or more amendments, each a heading ("**An. ") in section 12, and no other "A" and a
   number stands in the note: the targets file labels some of the lead's decisions "A5", "B4" and so on, and
   only the pointer form is taken as an amendment. The approved plan has no "*[" and no lead's note of its
   own in sections 1 to 11; that was checked by a script against it when this rule was made.
6. Every name in backticks in section 12 is a key of spec/targets.json (a dotted name is followed from the top
   of the file or from any object in it, "*" standing for any key). A name with "/" in it is a path and is not
   checked.
7. Every non-blank line of the approved plan (git a638535, PLAN.md) outside the header's first paragraph
   ("**APPROVED" to the first blank line) is still in the plan word for word, once the lead's notes
   ("*[The lead's note ... ]*") are taken out and every run of white space is made one space. The approved
   text is not in the repository: APPROVED_LINES keeps, for each distinct line, its length, a hash of its
   first 12 characters and a hash of the whole (SHA-256, cut short), made by a script from the approved plan.
   It does not hold the lines' order or place, that a line is not duplicated, or that nothing was added
   between or around them; a line moved elsewhere passes. A line is looked for only where a word begins.
8. The owner's three messages of 2026-12-10 that A10 quotes (MESSAGES, taken character for character from the
   lead's brief to A10's writer) are held by check 1's rule: A10 (the text of section 12 from the line that begins
   "**A10. " to the next amendment heading or "**The budget's other limits.") quotes each, and every occurrence in
   the plan of the opening words of any line of a message goes on exactly as his words do, to the end of that
   message, and ends where it ends. Between two lines of one message may stand only a line break, or a line break
   with the lead's empty quotation line (">") and a quotation mark "> ".
9. The README's section "Licence" begins with the notice's lines that it carries, word for word once every run of
   white space is made one space: the four paragraphs of docs/licence/NOTICE from "1. Copyright" to the paragraph
   that begins "The licence's text is", headings ("1. ", "2. ") left out, in the notice's order.
10. Neither docs/licence/NOTICE, nor README.md, nor A10 names a licence with "or later", "or any later", "-or-later"
   or a "+" after "v2" or "2.0", except inside the lead's words in A10 that it is "v2", not "v2 or later", which A10
   must say exactly once.
11. The owner's two messages of 2026-12-10 that A11 quotes (MESSAGES_A11, taken character for character from the
   lead's brief to A11's writer) are held as check 8 holds A10's three: A11 quotes each, and every occurrence in
   the plan of a message's opening words goes on exactly as his words do and ends where they end.
12. Every quotation block (lines that begin ">") in A11 is one of those two messages, whole and alone, and each
   message is such a block; and no text in A11 within quotation marks (straight or curly) shares four words
   running with one of them (case aside) unless it is that message whole.
13. A10 still holds, word for word once every run of white space is made one space, its sentence "The public
   repository starts from one commit that holds the tree, made by the lead.", and that sentence is followed at
   once by a lead's note of the form "*[The lead's note, YYYY-MM-DD: ... (Section 12: An.)]*" with a real date,
   whose pointer names A11; A11 is a heading in section 12.
14. Of the lead's notes anywhere in the plan whose words say the test "holds the plan in N ways" (N a number word
   up to twenty, or digits), the newest (the latest date, then the latest place in the file) gives N equal to the
   number of checks this test class holds (its methods whose names begin "test_"). There must be one such note.

The class ReferenceSet, below the fourteen checks and not counted among them, holds spec/reference.json and
the amendments that name its members (SET_AMENDMENTS: A18, A19 and A21, read as one text) in three ways:
R1. Every member of the file has the same fields and no others. Its kit is one of env/kits.json; its tier and
   its builder are named in the file; the letter in its id says its tier. It was read by one surveyor's row and
   one second reader's row. Its line is of a kind the file names, with that kind's fields, or it has no line
   and the words for its line begin "no line". The numbers of a line stand in the line's words, which do not
   begin "no line" and hold the word of the line's kind (inside, between). Whether the line was set after a
   result is a plain true or false. No id stands twice.
R2. Those amendments together have one table row for each member and for nothing else, and the row's four
   cells after the id are the file's own words for what is made, the figure, the conditions and the line. Each
   sentence the file lists under what was not found and what was not named stands once in them, word for word
   once every run of white space is made one space. In WHICH of them a row or a sentence stands is not held.
R3. A member whose line was set after a result is named in them in a sentence that holds the word "after".
What these cannot see: whether a figure is its source's; whether a line is wise; whether a member was simulated
before its line was written; a member that should be in a set and is not; whether the first part of an id names
its member's kit; whether the rows a member gives as read are that member's rows; whether a line's unit is its
figure's; whether a line's words say what its numbers mean, beyond holding them and one word of its kind.
While no line is marked as set after a result, R3 reads nothing.

What it cannot see: it holds names, exact quotations and the approved lines, not whether any sentence is
true. A key named in the wrong place, a figure copied wrongly, a figure changed in spec/targets.json while its
rests_on words stay the row's words (check 4 sees words, not figures), a reading not marked as the lead's, a note in the wrong place, a pointer
to the wrong amendment, or a note missing where an approved sentence needs one all pass. The owner's words are
held only where they begin with the opening words above, as written (a lower-case or reworded opening is not
seen). The preamble (the plan's text before section 1) is not searched for notes. A rests_on text that says a
decision followed something without the word "after" (for example "following" or "once") is not seen by
check 3. Sentences are split at ". ", "? " or "! " before a capital letter, a backtick, an asterisk or a
bracket; a table row is one unit. A note in a bracketed form that opens neither "*[" nor "[The lead", and
says neither "lead's note" nor "lead note", is not seen by check 5. Check 1's rule for the line after the owner's
last word looks only for a line that begins ">": a line that goes on with the quotation without that mark is
not seen, and neither are words that follow the closing mark on the answer's own line. Check 5 holds a note's
date to be a real calendar date and no more: any real date passes, whenever the note was written. Two
amendment headings with the same number are not seen (the verifier WL6's findings, 2026-12-10).
It does not hold spec/targets.json to spec/budget.py: tests/test_budget.py
does, and this test reads the file as it stands.
Checks 8 to 10 (PP2, 2026-12-10, after the verifier WPP1's point 4) hold only what they name. Check 8 holds the
messages to the words in MESSAGES; that those are his words rests on the lead's brief, and nothing here compares
them with the session's transcript. A10 must quote each message whole at least once; beyond that, a quotation
whose opening words are changed, put in lower case or split across a line with no "> " is not found, and so not
held, anywhere in the plan, A10 included. Check 8 does not hold the lead's words around the quotations (the dates, the ledger
entries, the questions), nor anything the README says of the owner. Check 9 holds the README's section only for
the notice's four paragraphs, not the section's last paragraph (where the licence's text, the guide and the
changes file are), which is in other words; it does not hold the notice against the licence or the guide, nor
any other part of the notice. Check 10 reads only those three texts, and only the forms named; "any later
version" without "or", or a later version named by its number, is not seen.
Checks 11 to 13 (PP3, 2026-12-10) hold only what they name. Check 11 holds A11's messages to the words in
MESSAGES_A11; that those are his words rests on the lead's brief, and nothing here compares them with the
session's transcript, nor the times of the lead's ledger entries that A11 gives. Check 12 sees the owner's words
only in a quotation block or within quotation marks, and only where four of his words run together: three of
his words quoted, his words in a paraphrase, or a quotation set off in another way (italics, an indented block
without ">") is not seen. It does not hold the lead's words in A11 (the status report's step, the lead's
question, the decisions) to anything. Check 13 holds that A10's sentence is followed by a note pointing to A11,
not what the note says, and holds the sentence only as written: a sentence reworded or taken out fails its first
assertion. None of checks 11 to 13 holds that a rewritten history exists, that any commit of it leaves out what A11
names, that a commit carries its "Original-commit:" line, or that what the README says of the history is true.
Check 14 (PP3's mend, 2026-12-10) holds a count and nothing else: not the plan's list under the sentence the
note follows, not what the note says of when each check was added, and not that this account describes every
check. A note that gives the count in other words than "holds the plan in N ways" is not seen; a check added
under a name that does not begin "test_", or two checks made one, is not counted.
"""
import datetime
import hashlib
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ANSWERS = (
    "Try for 5Gb/s, accepting 2.5 if unable",
    "Hold to 6 if able, settling with 5 if unable",
)
OPENINGS = ("Try for 5", "Hold to 6")
SPACE = r"(?: |\n[ ]*(?:> )?)"
# The owner's three messages of 2026-12-10 that A10 quotes, character for character from the lead's brief to A10's
# writer (.ledger/round-1/brief-PP1.md, "The owner's words"); a message is a tuple of its lines. Each line has the
# opening words by which it is found: (offset of the opening in the line, the opening).
MESSAGES = (
    ("*Go ahead and make a public github remote to push to as well once you reach a decent point for it. The Readme "
     "may need updating for it as well with whats been done so far",),
    ("Address public is fine",
     "Keep the research folder out of the repo except for needed or safe items",
     "CERN-OHL-W-2.0, if needed multiple licenses can be utilized (incase the code would be better under another "
     "license)"),
    ("Leave as is, Logan W. for the name",),
)
MESSAGE_OPENINGS = (
    ((1, "Go ahead and make"),),
    ((0, "Address public is"), (0, "Keep the research folder"), (0, "CERN-OHL-W-2.0, if needed")),
    ((0, "Leave as is,"),),
)
# The owner's two messages of 2026-12-10 that A11 quotes, character for character from the lead's brief to A11's
# writer (.ledger/round-1/brief-PP3.md, "The owner's words"), in the same form as MESSAGES.
MESSAGES_A11 = (
    ("We can keep the full commit history instead of a single cleaned commit, if thats what you meant by that",),
    ("Rewrite sensitive areas if needed, keep history",),
)
MESSAGE_OPENINGS_A11 = (
    ((0, "We can keep the"),),
    ((0, "Rewrite sensitive areas"),),
)
# A10's decision that A11 withdraws, and the lead's note that must follow it.
ONE_COMMIT = "The public repository starts from one commit that holds the tree, made by the lead."
# Between two lines of one message: his line break, alone, or with the lead's empty quotation line (">") and the
# quotation mark of the next line.
LINE_BREAK = r"\n[ ]*(?:>[ ]*\n[ ]*)?(?:> )?"
OR_LATER = r"or[\s-]+(?:any[\s-]+)?later|(?:v2|2\.0)\+"
NOT_OR_LATER = r'"v2",\s+not\s+"v2\s+or\s+later"'
APPROVED_LINES = (
    '100:0fb351982b:562ad09811edc6aa0177 100:3ecb17b3c9:cd0a500fdbd07182e017 100:7ab4fb8f79:16f63fb58a0ae966bbe5 '
    '100:7f9f13518e:80819fc94410400c0b9e 100:e0ec8ddd80:a4fcd98ca45f58ea2abb 101:07b2827340:f790ee0b4e3bdfbe775a '
    '101:0f306bd141:acb183553e7007a2b748 101:36ff44ae4a:abd673b6822c03a76903 101:467446802f:d133ebfc1bb8bdfa46ff '
    '101:4efa6e7546:d6f3b127aac3abf7064e 101:611161432b:7d2e29ac7f555316ccab 101:7b9e7d099a:adcaa608b42a0a494f5a '
    '101:8029ad8123:b65e6acf71aea6f54070 101:8603ffbb3f:1575a9abb76eb85c7e09 101:908b457575:99c10f563abf1f1753ad '
    '101:c0f7724dc4:776a96a1f717ffaafaaa 101:ce52d6facc:10e806c60ff14af0a4f9 101:edaa47134a:2f6d1edfa33099d42997 '
    '102:0705c56166:064f3de4998eb30f11c8 102:1725c4a85f:152d0a5446f64943a1d1 102:3cdc8ab02a:7ffeeb5019e179c34add '
    '102:44f0cd1f13:2f68d38c793a666d43f1 102:4d550ead41:a09a445d628b064a66fb 102:9c06571ed8:6e0ee0262f60cad15e32 '
    '102:9f1147e8ab:6f710863ad3dab59c488 102:a16eed482f:ab774d586b6cb173befe 102:ab4afc6df6:e7f0e5f472cd7c0add95 '
    '102:b02c1b2afa:ee2e2d5b90febc955ca1 102:b18851556e:b014fee34813aeb35829 102:b302242bae:18b65e085f3b098d9d99 '
    '102:b93cebbfcd:5bbf2afbb560ec492f53 102:d6055bd159:f61e4ba6965f0b8d6018 102:e503dc2e15:9754a08a4969aa39bb8a '
    '103:00f05f11a6:6d0568a7111b11310389 103:0c30d5d36e:99557684157227361a00 103:135280e898:33228821c750a408394c '
    '103:2fd56644e5:4dae213011b36c373ff5 103:346730a25c:e7d70fb9e51a5c047a85 103:422261b367:51151a563c00bf53fe27 '
    '103:4d5ca73659:7c5e08aafaf1ef5cbb66 103:5f645b23ad:e481cf268c611cd402b9 103:68a2c7e75a:0ca70c6fa024ad6c19b8 '
    '103:73f5fc882f:de444ac6a0731c8908ec 103:841cc537c3:08ab689504143b8b4874 103:8bffd9ab76:9854a0cd58017924b534 '
    '103:8f3a1096a6:336d43c262eb89a01f0c 103:9c98309fed:4d44618e3c69d6a4a163 103:a0ab9f2995:4e71498d930b5ed32452 '
    '103:a9955b5d77:3a479dd58ebd9865ba9e 103:bb746d2c61:4d07a8d1491f19992d53 103:c2ef2a0701:3be6047896eaa44db6e5 '
    '103:d5f78a60fd:223b1313649125434989 103:eb1ca593b3:dcdc120049d9ac588bbe 103:f5cdceb804:64eea28ac04a5c263bc0 '
    '103:f7312950d3:e7a5ec2e569aa485df95 104:00889af685:69a0da4d3904aaf1afd3 104:0736fef81b:692d4d792274e3b59ff8 '
    '104:0d53d4ea14:eb57ca43aa8ce606c895 104:1409966a6e:54b09ad3f1cb59962a6d 104:187d6faf9a:4f7f7a7be6222085ca61 '
    '104:1a88b26da5:0219858e2a9090dd3005 104:233d71f8fb:e702f2c7eacd615fff7c 104:23f2ab3999:556219449546af4fa283 '
    '104:40835b0633:1275c95932ad80e9bc8e 104:4dd65f6b40:c85cfb9fb3b74ed12973 104:4de9a445aa:ca97059398d62a313a2d '
    '104:5120f34372:6a0e972b63af76655a85 104:58ba554632:4c0d82539af5d5970c72 104:5c300e6036:6586b692298e50ff3657 '
    '104:5e93021bfa:c88698e32da33ac638d2 104:5ef2d45b4b:513d6477637366a39b14 104:5f270550c5:f822b1111e9d812c8353 '
    '104:70566c7172:4e9652b440f54ba54a02 104:74a09134a5:4590e74598667fddea58 104:7a53a83d15:964ad2d3eefd3f21b9db '
    '104:96f5095960:373710ea18c12a5a3ace 104:a3366acfe8:c2303a1c48773f23d553 104:a86610bfc9:29ae89d0a561945da7c1 '
    '104:ac60207d25:cd5261a29244a9b1ce38 104:b0da0b45c0:9db6e5a0c98b4404b2f5 104:b695d0ec31:d00eba8e69a64635e58c '
    '104:b9a62abaea:4b122f2da2c76c9ab138 104:b9b04bb3be:ddaab9929b8a4d7f2905 104:bc05902a43:f46ae498ddd92f589299 '
    '104:bc86ef2c6f:4f788d9b98a8237170b5 104:c6f931a435:b2383f18e306c061757e 104:ca59ef64a0:909622135eff852b0510 '
    '104:d3d00411f6:f6ed54dd367a308015b6 104:d72de54f51:2e989b35dea1d3b12d9d 104:da37e3a7d8:5849129110c82606801c '
    '104:eb1f96276e:8a71c62c774be9301c6d 104:ed03bd915f:af9ed5056478544c36c3 104:fee7e3709b:5be0709179b5217c2ca3 '
    '105:0134979b1a:81a3d04834db4a356ab1 105:0209d247b0:48b4cb07315e7f47fa48 105:0449507cde:2102842a122e18d1c61f '
    '105:0c1e2d9b5b:a53417f78e7ecccac37a 105:0cad3f707a:67b7f206d355185adb7f 105:0f2ef7b006:7dea0981d55150a60092 '
    '105:12cd6e2192:24d1210e421a168b28fe 105:14c9cd8e43:23967b351009e3fefebe 105:15ec1aa990:43c1903bdf637a8e5242 '
    '105:19e2901348:9d13026c14a02e2b07f8 105:1af6637f35:5dfff80653a1ea3743e8 105:1cf5bca063:199d21252c3733888f53 '
    '105:2108731943:046a3273f85d11c6e790 105:26b96605e0:0c4a933e845a28188492 105:28f498ec49:6e95ab54bfde8b7ddbc4 '
    '105:2e49677f33:60fd116f965f74cc1c18 105:2f50db4854:9249ba8fe7bda924278a 105:328d2401c7:e8e936570b2c94640cf3 '
    '105:3528065303:4d7582ef3bd55f97386b 105:382fde9cbb:2ab4dc31fed604424bfc 105:3dedc61e03:4f309161649907c9b741 '
    '105:3ff9053528:7e04f6603a24a767fd0b 105:4215e70394:2f412559024b002d6755 105:60ad8bf3d0:392bca4b5262cd09ee17 '
    '105:64266d089c:6cc32ef57b3f984c6cc3 105:79a178bd5d:2d391a2a2d088289ef1b 105:7d5483cf5f:ad3e125ee1c2ab466504 '
    '105:8583b50d2c:9354ea5100467bda822b 105:8583b50d2c:ecf37d0c569c0ed88b66 105:99992f34e1:71f0394350fc8414c94c '
    '105:9d6548a191:82bc3713c687025cf3a1 105:9e43434bc3:2491678f6217623962c4 105:a9fe2c00dd:19bfbc05e5bf54cd90e0 '
    '105:ac434e55e1:decaeaaccd2d6fa60f2f 105:b5de251011:7f357e208a8cb06a5233 105:b745cb4e1e:e6df9b4bb32331d2f594 '
    '105:bea83e80f3:a4e821f9f4a9a85c635b 105:c294522d02:191ece5fd5e6122854c4 105:cee469ad96:f42529cc48c08b890376 '
    '105:cf16828bfb:31abcfe2b4d682d21350 105:d7396b36ff:b3727e8661dde7ad736c 105:e35df8b3da:58ca142fbd5404faae00 '
    '105:e44404b0f7:3fa8515c425a6fe091d3 105:e9a9f515d7:19571b94f28a15e239ae 105:ecd134e9a3:b876bbd5298907afb5ef '
    '105:ee01ffc778:70d22a62e9d46ecb297b 105:f5cdceb804:2f593d511e02cd085fd8 105:f5cdceb804:5cca1d4edff0e92e79a1 '
    '105:f5cdceb804:5f28b4eecb9aa82a88f3 105:feff1a2bda:857634b92bbeb929d016 106:02daa49a63:8c80a0302b8d7305c815 '
    '106:05d74c8e79:edd77efce16ec15f2b2f 106:08ef0c93ff:d6bba4df2f6bfd31db6c 106:1071525b97:e0e817e962846ac79827 '
    '106:1440e255de:9479d953f74572207ef7 106:18044ef3fc:8cbde7f0dd14715864b1 106:1b12911eb0:92adf4cb4cb6d2288496 '
    '106:36ee80a11b:b6f3237507ed6167bf75 106:400de2b9fb:7105587c28b5b5f1a1ff 106:41b77ae738:1562cebd46c797a61cb5 '
    '106:4a59b294da:abfbfdff4ca0d9252cef 106:5ee96dd8fa:6620ca13654e0e796ff6 106:6a313c8d07:cfba1b7cdcaa7da8a4e0 '
    '106:739eace82b:9307e6221dc36d2a9d9e 106:74b414371f:c099bf0fe72421ca1886 106:7ba09b837b:253075795bdfe70e8bb1 '
    '106:7fcf7f7f7a:60c76228695f43f141b1 106:801862908a:0ba64971a51e5e7a567c 106:834679acad:a0e324525ab0aa05c0a0 '
    '106:8a26fbd229:bf7ae186c4be58a30e06 106:96a0f10f22:abadadfd247500c41760 106:9860c1c89e:10c4477bbf6e725b7cc4 '
    '106:994537c919:3474fd597ac354436bab 106:99b09c5498:59d4f75592afe790d1e8 106:9d7e281b8e:53cf58e9acf5fa10f8f6 '
    '106:a98aed9220:e23438df2e15e921fd15 106:bb719b0838:279821ed1b363e057959 106:bc8c772589:f968dba546db7b7602d2 '
    '106:bcd18f162e:7ada197ad473add42051 106:bf8a0b158b:5e0c0ab5f07e8143a03c 106:c857790685:52d6d2cde4c2a5635acd '
    '106:c8d45de4da:6f3070b31a1bd020c417 106:ca4b172d43:779592d9ba935b5b5ebc 106:cb29d675a5:31563769f8ee0fd8b929 '
    '106:cd20181a78:4d9bd8396841ceb729a0 106:d5975b6ccd:5a785a7f1e0c7f3ef278 106:d5e3c55923:b69f7d7e54024dcbd86c '
    '106:dfa3b5a4cc:958b0d80dbc40b3d06b9 106:f5cdceb804:193bd2a0e45154064b07 106:f5cdceb804:1be134a89d579bb94b75 '
    '106:f5cdceb804:84fbaec34ef21086aa6a 106:f7c1b5fa1b:a710b453e9bd2c5c85d0 107:000659a89f:290e7969d3eb0b4622f4 '
    '107:08f60a9ff5:969c26e6e60b5ff838ae 107:0ebbb439cb:d2418eb6417252d17aa2 107:18cd898a58:c16533a35c7821166c93 '
    '107:2b99f66eda:a26356f6deb1e56673c5 107:2de9b73d31:447b2e58c129786e8990 107:3adaa2c14f:819d5558d98d3e51deb4 '
    '107:3b8dfa1d80:e147c413e3a728d542e2 107:3fefe6056b:b3afb314ed9e335642c3 107:416344738b:423bd80ef85efb9d282a '
    '107:4de1389baf:f5935c0e20aa185ea87c 107:5189dbb549:6a52eda6f3606b71b89c 107:56887930ac:4afaba12bed5d764802b '
    '107:569622f861:35b9f56383bf2b05db96 107:59acf540da:77f0321db785aa776f97 107:5f16396843:f12061d43b892ade895b '
    '107:602b57988e:6566a99fed88c3b2f61e 107:629127def6:ec076f1fd0399691f63b 107:62992218ca:95c00d76a037a66528a8 '
    '107:63f976d8fc:b2f423d082cd32f2b5df 107:68c8bb0ec8:f4c3373ca5a09964f6f9 107:7429825a76:fff977fdc7d22ea98de0 '
    '107:7be0aaedad:c22a3b67bd7d6ce8fea0 107:804fb200d5:2e1ede46fecc4a675ba1 107:830a1f2f4b:23514ff19ba8fd060656 '
    '107:898b58edce:84a5ca2f380926139fdd 107:8c6e67df32:8aa5fc9c39e786414088 107:8d57a33fb1:8b9596438055a25cae69 '
    '107:8e8de45299:b46016ae71e569bcfff9 107:92442df00e:ca48a278038726689751 107:97c24ec3f6:06b1031cfc0517462707 '
    '107:9b08a05674:b9f7d5c6a85390a82acd 107:a08ed6a6ca:be24ab33db18869ec58a 107:a531a7f336:0ce58615df71adbfd7dd '
    '107:bd865e6d0a:7488fa700afce8104613 107:bf337416c4:e23d6e6e9f57cab465c4 107:cbe8a42c2c:5f95d948230ae8a62dbf '
    '107:d6dd677368:6e11c195d64e3d668707 107:d7513cbe16:e8915a754cbc0b6c40bf 107:d96b618fa0:ea8783ebc835704e4976 '
    '107:dda0fbd3c0:16fb7fb281b795c68098 107:e47d8a68b7:52fb6a755e11fdba2ecb 107:e62d5f2d4e:05d8466b9d7c491b52b7 '
    '107:e8cbcac927:3148106064cdbef90754 107:ea92dabfde:d64f766826e06742632d 107:eb79228eb0:f21273b03dc81c193f71 '
    '107:edfbba2914:882c7bbbebe36a8ecd3a 107:f07b39eab7:59928dcfbd1d8b59849e 107:f20bdbc63f:e517264ab0253974d9c4 '
    '107:f24b9a9f59:dfb48bb934821fa5119c 107:f4640f4b06:613fbc76860b2144dfc3 107:f5cdceb804:f02dc5e55d79810ed245 '
    '107:f9e45fb673:eff1847592fb97cb97de 108:029decbd47:454f8408a7c3fd4db7e9 108:093b5c691d:7d4ea622596fed49d79e '
    '108:1566fa8666:acfba63b129982f5f052 108:1a5891b084:4672c3c98c743a42ad88 108:1a864a9b2f:020159ce65c049dca320 '
    '108:1d22a343d8:a53eef6d062bd643ba96 108:1f7b83078d:31aa962f5527c79531c9 108:213bac9b30:4dc1c3790711646f0e0b '
    '108:27556e1cbc:e39cfaffeceb3bfa5034 108:2bf25d492a:2c3ab6d38aacc5233583 108:32f5cefecc:71496a2c738765d6ce36 '
    '108:3de72146ad:bfb9dd4cc7f5a17ccc8c 108:47714da7eb:51e8a8537b1ee9de16fe 108:4856bec2bc:38f77f8d5dc5f8122365 '
    '108:4b6705ad66:3d3ef84bbbd221cbe3ae 108:5358b94370:702ee1e45c89dde17a00 108:5a6bdc816c:930590ed04178202f97f '
    '108:5cd1c15792:a068a27c9759a6381e26 108:5ce269740c:a5ac2577d89f8551ffb4 108:5da3db3d46:5e6e0d12eb265fc549c7 '
    '108:7808b0934b:04c2a5a94fbbf59cf41b 108:780a6e8dc9:e828e35eb261556d7e11 108:7db8010e75:44e27a0668171d5625de '
    '108:81ed549e34:45734e13baf7acfef506 108:8583b50d2c:9d37aa03b173061329bd 108:8e243251c3:7c7659767dee41eabe50 '
    '108:923f5dff5b:6d6a40ef593067da314d 108:979aeb8bcc:a29c3f88cf06b626d926 108:999be65a83:e01f0d5189c5392a440d '
    '108:9b478e522f:7777318b24cee1120d93 108:a27fb012ec:ad816d44128276da98ce 108:a8b794ff8b:41299072bff7fc50501e '
    '108:ae45475f44:7b27d62f5d76e200c9ee 108:af96514c14:cdf6f04315e5f3b22920 108:af96514c14:ff656940f607c71ee1b0 '
    '108:b6dd48634b:2f36514d9adb7dbca9c6 108:bc1bbb7ea5:f888d8ecdbea774c7977 108:c368e45f79:7eaf1309ea161c98961b '
    '108:c8e1724ac6:c8e51a60265d5f593fae 108:cb6829d4ea:4eb4dde2685a587afb81 108:d6055bd159:9d5ec624af734a9d7214 '
    '108:e1e2f190a2:e76bd53ab6ad80b75c18 108:e8ffcd6246:29b2cd3cd1318cc596c3 108:efd6bc9268:91e0d6eb9d7560931764 '
    '108:f5cdceb804:c3d791d6543828478cc0 108:f7c1b5fa1b:6429b38a5b884f1f1462 108:f7c1b5fa1b:9f45beabdaa410da6751 '
    '108:f8c55ae7e3:953169a33efe1f798e7b 109:00a651f564:7bab1cb4dad1740bab6f 109:0508df27fb:6b89b6efc2a3cfd69648 '
    '109:0560d98cab:cd1b4c25d70ff519a399 109:0aa6d192cd:f724993482b07742e016 109:0c205e5a8a:c49f9011f9221588a37c '
    '109:16dde9c4da:676060dd11b01785889e 109:19e0cf69bb:1c7bd72f8d57a0890b65 109:22d1880199:de349987cb672ce224c0 '
    '109:25ba7709ff:116e9dfa4e98434aa1a3 109:2a984831cd:a3ede288311909347576 109:2df3c30a78:4ae5dc4e9d3f0912f11a '
    '109:390ae90cef:c0bd7b263d87b4ab0a3c 109:4985598fcf:a8be5724a978b2690c52 109:4b709c3745:89d250cde8a372662bc6 '
    '109:50756097c8:bcc0414c1b8ea1693d28 109:51a226b34b:54977c63e7e45307fc5f 109:534e32647e:ed63266446b0e7bca68f '
    '109:5a8c98676b:3a5c90d4689bff60955a 109:5cd1c15792:67839f313bb349bcd663 109:6604c59817:fe76cfa1310fed048806 '
    '109:69e2010444:4411438dd19ab175972c 109:6de53d449f:f4d934bef234bec71207 109:727d53ecbb:a77fb8a9e7067729e7fb '
    '109:9268599d49:13a01d9c60cab8399b18 109:9335484503:2828c1d93d6a7e6611d9 109:974734cba0:48099856f9b6586a5efb '
    '109:99d44e509b:4c287efe57c6b18abb27 109:9b4a2c92ca:e894fbf1073f6fac3fd9 109:a21a1285c9:637b36cf6875d62ea679 '
    '109:a3794e5295:bb689a30279f3df784f0 109:af96514c14:c8c3f4bf289809e3c2b6 109:b029ee35cd:6370cbdfdd8d78ba63dd '
    '109:b05c65882d:7e18c22d2a36d56ca851 109:b7b52a4951:b56f55f30a036a3ced58 109:b88996cac6:868b6a0671b1426abadd '
    '109:ba118c107e:843626808f36878b4894 109:ba499f9e76:13ce51177f01265cdf7c 109:bca0035a3d:117be39b497b92ab3f3a '
    '109:c1bccb1c60:1eeaad60b4cd6fb5a5e8 109:c6d96eaa3f:40405dd3646603faf350 109:c966e8dca2:98585880f5e0ed46bf42 '
    '109:ca1d87ae6e:0818714651a54d71e3b6 109:cd8f10bef9:3e01890259fde9d874d0 109:d0e92dd788:8cef6c866f0f12cc1b61 '
    '109:db4ae6fca1:f01c6d28ae8d6a4c7c08 109:de10316c10:7214a7c4ba6e2754f007 109:e229a2aa0d:b35feddc2e2fae790433 '
    '109:e309b85b27:671affceae3496dfceab 109:e4d0fbe05a:07b63b72ec4c1192c719 109:ebc4b0aa2d:3853d77098f471289f30 '
    '109:ecfc92de12:39db95b26c4eccfcf966 109:ed5056d065:1c19801c46d9a47dc6f8 109:ee15a21203:d2200bc5dcdb91105056 '
    '109:ef5aa53126:26516e7cacd86097cf31 109:f44d16b0cd:3ad2625758266e6e1dc8 109:f569491cdd:63dfb4be99b107626588 '
    '109:f574a75182:df0d817c0269d5ec20e3 109:f6cc309d87:3bf9219f43f2c42fea2d 109:f7c1b5fa1b:05a16f1e45628af9c753 '
    '10:01fc9865a1:01fc9865a1123ec85949 10:1e0e2a9e39:1e0e2a9e397680a68f94 10:a15815d365:a15815d3659b06f2657d '
    '110:04e9109512:839c1d86fc96e9c947f8 110:0662243388:56cf8a8127c7b264eeb6 110:1c09082202:badf586ef31e3d96c6af '
    '110:2486b1659e:06381e0219d2ccdf3257 110:28531a0fad:727f9a3f9b7629b2efda 110:2d886e9242:07e5d3e2e286a135a7a4 '
    '110:3147b43907:6f97ddec616a30fb0272 110:31a6c6d731:d7ccdf3b3745be822c70 110:32b3acc3d9:279e12aec11b3b995fe8 '
    '110:3d2d0be638:9ff529093a85b5e136bb 110:3ddd2e6577:9daf98b085ce92494dd4 110:43a8911251:df1364d280ece2105eaa '
    '110:471e1f7a1e:237056ac2c2fa0127537 110:4d2b4e88aa:73db7f6b6f0fa53aa67e 110:56d1a020dc:f220dc59d12c6d91c602 '
    '110:5a209ef918:1cba9356388f9d109cca 110:5b000764be:47d0b26f5ffc7cf495a5 110:601d231299:d0830e581f8498187bd9 '
    '110:6441f5fcbe:d0dd5466152fc337f599 110:65e904625a:685c9bfa747813e6f217 110:667d69b2ee:1d62a4d2501724d8a3e6 '
    '110:6ad5ca7586:5db503afcde495404016 110:6c3f7b9bbd:e824175e0d6cc71a0b58 110:748df4967c:e8598541663586776bea '
    '110:795139cedf:3fa8bef08409715e2d2a 110:83c77d9051:d19552d3a3611f395283 110:87e448beb1:f21bba4540b9f6e08d61 '
    '110:a4dfc9c4ab:136d4a9f4e7f422bef02 110:a61e3b26f6:eff94f0d119ac658d2a7 110:b4c0130c8d:490237cc0cf45873d090 '
    '110:b8d9c0c25b:1b76ff637fd51b02fcd4 110:ba5104dbe6:6c29991cf7195985c13b 110:be4aa60344:898ce166c52d7b5dc7fb '
    '110:c03187d89f:4c16e5cb662ec9ee10b6 110:c597b1b802:6856e641dbdfcb8c1749 110:c620348b6c:6fbd3178a4258f0ec28b '
    '110:c650f7b908:06da8c17ed45c5730bc0 110:ca152dee58:f98e8701f8da0cd7151d 110:cb13450bd3:a511f968355aebbafc56 '
    '110:cd5ef6b46a:f5a7dfa091a3f190f343 110:e4da747bb7:0788f5198d307132ba73 110:f137cea870:c0f298ac7e3bd776f3aa '
    '110:f320988d88:df779f0fd183392c98fa 110:f4ea73c86e:9dd2632bbd88ec1a1050 110:f7c1b5fa1b:edbf523fc89cfd78713a '
    '110:fe76d3a2fe:339e736339d60b051a32 111:04b33352e1:82a4d747540d1c3c40da 111:0b406947aa:4dd62f7e0414ee81b65f '
    '111:0c17a4b758:7707380d5e130411986f 111:21df5e9673:b27a9038eed43bf0be7c 111:292aacb208:c05caa848f914b76bc0e '
    '111:30b4fbced7:6013bd21f77faff7451f 111:47f2c51963:af016a298be6f34feb13 111:5ff441b9e1:f509647d8226e735e7e2 '
    '111:646e41c7c2:d9499b32cbcc3a9e364d 111:6dc20ed675:1e31037be2e29e42ba80 111:803776ee2c:fb8c01ccc7c8bdd06272 '
    '111:9377e99467:4d2e8a18cddd392d3872 111:a102b29b65:ff2e962d50c36c574ac7 111:c5eb9401cd:8d16e3e4092d1d8eacaf '
    '111:d0dc62a09d:c769c514abeaa1ccb489 111:ee300b266c:075720aac2d7d3f222f2 111:f5cdceb804:4dd402335f83a7e2fecd '
    '112:31fac682d1:3c225ba767835e5aba6a 112:59f17adc72:52ac271c932ed47c841c 112:5b519c6b72:7450d2fe591ff919a6ae '
    '112:72c9b8f124:0448c60eb7b195380b2d 112:73f58d9296:5c1476e64f3c262c1a4b 112:77a9f904b9:f8e87b0415f20d7a8fe5 '
    '112:7970237549:e2bfc461f7b314b39536 112:9ab16e5c51:782c10fb378d2ceb165f 112:a5d5993dd2:a7f64a7061decfb91128 '
    '112:b3e08b3ecf:94e573c671db0f976d31 112:dc7119842f:45d1414599cc5fca91fa 112:f80c57510b:05e1905386da4f2e29cb '
    '114:ad48b07ec8:42ee689964aadc6c22e0 116:98b5128597:351f6a8b348a1649a09b 118:47c723ec54:bd2b03b6e15a8247821f '
    '118:9c8555456a:526243f9f9ff3c08deb8 11:3de7923b8f:3de7923b8fb1107810b3 11:8935116a27:8935116a27bc7a4fa1be '
    '11:a67070d5de:a67070d5ded00c682dad 11:b426cb65eb:b426cb65ebaed9fe41d9 11:d66d284462:d66d284462b7578bae6d '
    '120:9293246d7c:f3c952dc0e3d7c5af3ab 121:0961153c9b:475d6ed1c0a55591d92f 128:b8cff19753:56372882228fdfc8d44c '
    '129:182011859d:4c0b9718b72e49113d8a 129:6e7b2b50db:d02d6087a349925cc39d 12:804b44d5c0:804b44d5c02d1e57cf52 '
    '12:83f9a7b8b6:83f9a7b8b64502a99232 12:98e4722430:98e4722430a11e8067d8 12:d8260df009:d8260df009d57aca9319 '
    '138:fee425e192:e6f26d50f4a36900c33a 13:1b73c4993a:e6bf6539026a077d5ac2 13:32ae9fd836:0ba254b77eb2812d759b '
    '13:b3e5298dc4:6cff234575a1138313ae 142:17db95d2e9:b9a84610a5386d919eb9 144:9e63e641b8:bbf8ed78dc5ce18ac896 '
    '148:fe5ef45f6a:11e4fac3976967b53930 14:16de082f9e:eb1968c5c7282092e04c 14:51eb1bfd39:969c5c16c2189e682fa2 '
    '14:f451609ebe:d6c0a785cef0c5490451 14:f9c85e91d2:5c3aaa31a659a1d9fe96 152:dee9880888:2215c79c3751a8746c75 '
    '15:0b0a5b358e:ed2619b6b3a4dd432c65 15:8e94cb64f7:61b42a15fdda12f9c80d 1670:cf33272b5c:f5d56c85aa9bcb924106 '
    '16:8e46567223:01a11fbb35925df23674 16:980e80224b:212c1093fd4a7a4497b4 16:b0b32e8179:79a3af5f31e18515f1be '
    '16:f846adc15b:d7a74869776a73ba17d5 16:f904c83203:10acce36e406e710b86d 173:102228a701:679823989d1c8e55d15c '
    '1754:d7f37bb71c:cb4b41abd09512983389 17:05248a3c0e:efa027911885d654504a 17:2bfc916bca:797de59347cad488cb2d '
    '17:6c80cf80ad:4da1ec6f47782090102d 17:f89c6bbd2e:a0ebf7e411331417116f 18:1192aba269:3a8ef666bc75b2b02031 '
    '18:38965519bb:8f723c73555643c36a4e 18:8a41f095d5:00594d62f81109337e37 18:dc94651e96:5bfcb444f8ff29423281 '
    '19:07d2f96694:850e262995e89a5052e0 19:7e43593270:86695232bf49eeb54d1e 19:a20041f60c:29ccd18208ea617f2e0d '
    '19:add90c35a0:e423632a9b7bc8d14426 19:e43c16f28c:aa7b277ff35de3fd06eb 19:fc7181b921:877d77d0c8718af92900 '
    '1:62b67e1f68:62b67e1f685b7fef5110 20:1bd2e08384:53a617584ce150eab741 20:aded249c57:ad1abb100a6b94107e45 '
    '20:d4754458fa:94d61c4567ed7606077d 21:2c900019b9:0f4ea372cfcf56f872f3 21:6c80cf80ad:12af00ef4beed04e9832 '
    '21:9f29df3398:c3b386b62e40bfedb3f3 21:a83076b014:c506e638cfb64b934475 238:c1791c68f0:d0299889d25d4ac69feb '
    '23:1fecf6a50a:a7c1ae6cabf84a2b3d0f 23:20e88cee0c:d8ed036074ef482ef16b 23:5ea85838c2:d727d55361ec900eef48 '
    '23:d6d1b439e2:9aa2fb3b71439630d54f 243:94fa6a31c2:403d405f49ccde23246e 24:1497fd3adb:ec330cb37b570d1e1f7c '
    '24:37ccd771d9:a943a4b6c640c95e57a5 24:40a4bd13ae:30c1d05ca251b785c652 24:9f8390fa25:b53e30791317bba25361 '
    '24:cb7142d376:f45868037b8419a58a95 25:6c80cf80ad:cd31b763209ef79f63ab 25:70850e80ee:713aa18fd9d25046ce1c '
    '25:de4a036681:e0481a8f76fe8abc8837 26:9aacca9148:3134db2ab8f19872f72b 27:4d0a57c643:20b46ead03e65084d5ea '
    '28:1faa752b26:f7d924e0220031a217fb 28:a29aeef240:f373900ec934b9f7095f 28:e0437f75db:60c80b8a6ae695d25c0e '
    '29:344af1ca5f:e66564271a21629ee1a0 29:a478ec2ea2:9fe14f9e8f5af631fdbe 30:03ccf6091b:8442c78f6b7f2087e26d '
    '30:56072288d3:c8766c12c37ec19dc414 30:f33d9f140b:a90ae990074cc5ec6cdf 31:544b6af7bd:e60acb48c61fe8997b31 '
    '31:a6fb2e335a:85b1a94033534b177513 31:f408a7d68b:39fd67071aeae8fb6ea4 32:2e0bd75299:39ce920c2c6ecdd2fa61 '
    '32:6b3667d06c:a45e139111ce18b2ccf7 32:7f57f321bc:041373cc8d5bee4ce6fd 33:1523ef5079:3b79f2cbbf83e74acd60 '
    '33:79cc83d4eb:3e0c295001fd95d0d38c 33:8f8d702cbf:aa7e5516798e1a582014 33:d43a3647e8:00b612c25b83b2e8a8c8 '
    '34:4ee3af76a2:96461bbef367c35181e6 35:4b00de7bb8:be3ad9aef42311b4317d 35:d8208d55cb:79fc1883acda3a7e9a64 '
    '36:3db7b4a862:eef0411e0c4b91401eba 36:6bd5937aa9:b0d66e3982f2019f1d67 36:6d906e967e:b34bb1b89ddfed0c4ace '
    '36:aa8dbc83e0:52d661784dea2e39a22b 36:f41e68ba71:3b76c2bc1e90e3724d86 36:f941692cc1:a081f189379cb7b252c0 '
    '37:05108e4744:9489b6f4ab367042ad4f 37:6b6c4bd22f:3d756d89cb6170cce82e 37:99cea54097:70ab8d22e5797750182a '
    '37:caaf332557:6bb1dcf5b38e1bf6e1b1 38:3f62ce3cab:f0b56a890022fef3f5d5 39:6064acf6b3:bba21d454fbd2f7e16a8 '
    '39:af27f06d10:ffd29c5beeb4c0ceb8d4 3:cb3f91d54e:cb3f91d54eee30e53e35 40:24a680c4c4:acdad8307c01dfd19c5c '
    '40:5a89fd3bdd:5eb55246bc6f499eed9e 40:aab0759c92:7b88acee448acaad34af 41:2cf1e0ea17:e57a776a32dc4d898d89 '
    '41:9cae593955:ce311643046cf36cd101 41:b56a38f6c3:0958908353062f829e1a 424:48f1c9e77b:e2450cdd1edd2c26d56c '
    '42:0eebab0eb7:3b20d04ce149909d80ff 42:801337b198:942fa26cc9205b865019 43:5167127c27:6b34b687c092845eb58e '
    '43:906ffa3eaf:832bfcfb63c29f1cec92 43:af7ed4665c:7266d8043322c39fd474 43:e263a01972:22727dea1a5a2d5f9fb2 '
    '43:f60c52bb16:1e19b8056953dd6965a8 44:c3aa022877:0ed51f6c790caed16c44 44:cd5e4392df:4d4da4536582d0b1a88f '
    '45:55bc7a8f44:387ae6f1f54ea61475fe 46:511b0df53a:48b047085700603e3662 46:ce6b5171f1:63fecc58a0a0beba8222 '
    '48:3cadb3bdaf:e2bf117d77c0bf1626ca 48:6994e21313:b9f9dc524eef65306254 48:a0a6112e0e:739261a147b8edd7731a '
    '49:6b9ab03e9c:4194e61150bf3bbcad51 49:7ff6897568:a7c6fcd5d168b7c4fab5 49:af13007591:030701d511f98dd004cc '
    '49:c97b46233f:8132b8f200fa075d04fd 50:2e8f604922:4fb7327bd137d3472ec6 51:063fa7440f:2fedc80a0497694d1a31 '
    '52:ba5738a2f8:23d550233edae7bf30ab 52:c790af1cc9:bd1a9d3acdb30b6c751f 52:fa15196769:48b626dcaf60035940ed '
    '53:c556094d8a:5269d8f7a26623662efb 54:1cdd7778ff:376768e8040aab3ec9b8 54:32ce0fd666:73627051dd26c4e9f1b8 '
    '54:63922e4c3b:4b10530b404e25b209c7 54:804b459c3e:993b2ae879ffc24721f2 558:f3edb8ac9c:fb464a253273e4fb4987 '
    '55:2a113320bd:74b63d46883e4114c4fc 55:5ee96dd8fa:4ad113a08857f6c025ac 561:55652086a2:1e1515d2e2c889221b3b '
    '56:861ed97a44:ac91ba62371e15bb2949 56:a839e208e3:bdeb26156007750d1160 57:509f5a9662:9de9ac3f6fe7b3e98dab '
    '57:df40ac1bb1:f0218dde379aee2ce180 58:6bbfef2221:268b0be4152e0472f040 59:823542b3af:6ec73278c602574c7068 '
    '5:144a1bb159:144a1bb159fa822768a9 60:22f4c958ba:92c86242f6973829dd5f 60:3434d25f52:e02a567f2ec649247b13 '
    '60:40e4812b11:476cdf20e22a4945167d 60:54cb94ca88:cb875adf88d990ca519c 60:5a9eabd897:b04f42900b35714d87d9 '
    '61:11e38953e7:dabe4e3a42a274749363 61:50efe008a9:33ceffefc46c440142ce 62:231ba2a0bf:4d2211b561a4e92c597b '
    '63:30abbb8785:cb5b8d5cf48485cb85ee 63:a3914e91d7:a41b924e7227dc20492c 64:ec97b62b1d:2a2f17d4ffd4c9e85513 '
    '65:90829e90f7:36b646d53599e59341b8 65:a66dc20182:c669d142db0fee754ef3 66:49b6d3a750:db4cec26594eb5d5a973 '
    '66:93d3b4fd92:affdb6bf1f7c3a6248d3 66:9bc3aaeba8:a26f03252124e6012ee7 66:f2b926ca19:db4566bcd5a9a9b1c4db '
    '67:00e9dd3387:3f132bab241ec43a7be6 67:82cd6c3e6e:05089750f461a19cf714 68:1cb07bba3c:135a02ca4363f84dc17a '
    '68:828b54cc13:b3a4cfe8a31ce7beba2a 68:9e7c05c646:2e11ce1037b3136d7cf2 68:f734114bb3:8e9f3777a11827bc84bc '
    '69:160c9f2fbf:6d57cb379fd3c7170d83 69:8a33e0494c:55550d86556aedbc4a2f 6:295b467509:295b46750958bdeb8c1d '
    '70:19ca31c7d8:35e74a176aaccd8e82d9 70:e105e729ea:aeabe03b07d786c6b831 70:f7610328cf:8bb9aba0304c3efe460d '
    '70:fa3153d5da:d7631470eefad04feea0 71:603dd7e159:7fb09c91854500d44513 71:9f6ee411b0:f8139e03d18f4f80480d '
    '72:2c6ffbace4:e977a780251afdd78c4c 72:332689f5b6:b6ee49e8b6dc9317129e 72:8b2e27b18e:92235c5f191db2bfa681 '
    '72:c6195434e0:949ff98b79f0c7cb9549 73:0a39a3ff46:cb943cc3df6dd330524d 73:5f3aa19901:4507224deb230384d365 '
    '73:649f8022a2:69f8173d7d7fc97aaa96 73:764a06c4d3:1103770c2691ca9f37a7 73:f810fef17a:8e2280f61f595f4a30fc '
    '74:38a2332d63:ef175e829fb3f35f3daa 75:0a5664c00b:d35316f1c879d0e38fae 75:9ee17d0421:c5fa6d4ade41d9479b44 '
    '75:fe1b9776c1:4581055707a46733cfc0 76:b80d21d4c7:8cb8a2c1531df313f8d2 77:44b56105d7:31e0e40340908b966368 '
    '78:7553f492b0:29c4ab2e5f2e58528cca 78:adac55d44d:b3d69296996f6c116d6a 78:d8b7621e99:a001a927410d51380396 '
    '78:e7d82eb0e1:4f5f8027df50ec59d854 7:de97fcb635:de97fcb635416f5aeeb2 80:12d3d3a8e1:822196e5103b560b36bd '
    '80:9383351665:82c28c82df96382b3d8b 80:9f9718777d:2ac152819324b3b5d220 80:ee71bf61c1:2c5c97caead9eb64ab3c '
    '81:c839b931e7:546623589544dcf0499f 82:7fd516ab2b:2bff67482f3f15ff5be4 82:8fb7c5b711:428a1f0ee48a369e6ef4 '
    '82:9646ce0107:92f8f4153ad9d9a33551 82:de175a4f2f:ecc03c162e524e49cada 832:a49d38cfb5:15636594e0e4697024e0 '
    '83:0da3c31dcf:afeced91c418b3bbfc5b 83:48473d2396:419cc8ab016171ff6f4c 83:7491d10727:9d3b848d2174a36c979f '
    '83:b0aa9c3832:4f517ba7fe2d1407b7b1 83:df4c4265da:4a8a3687837ea8790b96 84:4d87602570:7bfd12fa627564271f66 '
    '84:7ef801e397:b4987e7cc0aa94945298 84:c61d05d0a7:d5a89c62b169473ece8c 85:4a2d676f01:b5f7597858bc5eecce81 '
    '85:f20bb4e031:d978660d1123e03ae9d2 85:f5cdceb804:85870c84f30d7f311ee4 87:0f17e8c331:0e0aef94d9a4f6f44aa3 '
    '88:0172b4babb:d9f70a4b2335ba1ea67b 88:3cc162e503:94a8b1cb066d06aa5962 88:7083a13275:46d223c1063795625446 '
    '88:9b34e567e6:371c0b992daacad27227 88:b1e22cd25f:17ec1c1832e44f2da91d 88:b6ff1fc8b0:476946f12895fa02a5d2 '
    '89:494fd8a0b8:b15c1ced4f2f57090a13 89:b5b8f8d6cb:9f79230e4eac61d1f2e7 89:d47a0bfeb4:cf4119bf153775f684ff '
    '8:4e368257ed:4e368257ed4c74df52ab 8:8b28aa2fd4:8b28aa2fd4c32c704c20 8:b024f4b278:b024f4b2788ee105a425 '
    '90:a9898f53e8:62dbfb8a9042b325f585 90:b7be4ddca7:a22b87a2ebc62bb76b22 90:f939fe72b6:e5d4bf656b55fa6aa520 '
    '91:94f5a4f61a:492120015dcfca3aacbe 91:bb45f4c3c8:d1f885eb6c05891de36c 93:1e3e6e86cb:c704803d78d68d1df1f3 '
    '93:b2938ebf84:1a19dff12a83e93a18a9 93:b719e07904:de3ad5a79c8696152993 943:d116b55d8f:3507b33532eeaffca150 '
    '94:9192e61094:bd9bc53aa97c039ce146 94:94596fa428:c2779f699ae6921aab9e 95:777fac24b4:46846a2dfb9c32bccc63 '
    '95:81eab51ea3:531d205d7d09e808f67f 95:8a8b966fbf:c03e8407acca4057e339 95:b5432a4bea:9b9b29021e63e747f71a '
    '95:c170e28334:5dff6447e8731844bbde 95:d2f579524e:1d334b68b6d4c0c58123 96:005e6bbb9e:5fd756147b33b876677e '
    '96:02e17038fe:ed890a6b1938098c8944 96:340d8c1eec:1d8ced542fc5f6fdc316 96:397bae4a91:bb3947a7163a3f49c62a '
    '96:9d23e34f90:6d5c3be50b569419add2 96:dae8b1298c:e7c258680ba358e46d34 96:e67297dcaa:fd8fb8430561241a72c9 '
    '971:3ea6928f3e:d2a2370f109e71529ff5 97:2e21c97ac5:cd8fd8a7ac6e7dd25bec 97:b153e3a372:0c1b36ed85774ec9cea8 '
    '97:b5cabbb99e:a344f5d024ae4ef309f0 98:06436a83d3:10e77e18405b1f8b9e4d 98:523fe80d27:d3f5674b78e29aaa9934 '
    '98:6836899078:e66f5f0eac68ac6490b9 98:890b88bb7a:256316645819f96529fa 98:8d581199dd:792c2c6c6d5c53c01824 '
    '98:bbd6942740:835cda767da6173a90fb 98:c40fa98328:0893c7932aced56739b1 99:13141ab2ff:1fa30d2c8eae72c32a0c '
    '99:1a2b02938e:747a05d8eb3100fd4b2e 99:7c71816162:1a9c46bceacaf90a1415 99:95ed2b34b2:f7bfe1f3df8fa82e4227 '
    '99:c9791910fd:e7d407377d46609f2f9f 99:cdb9a4d02f:89e195e7a8d92985a3b1 99:f27c19f1c8:d0787c1e5e289efb68e2 '
    '9:4199ba454d:4199ba454d6d3ae83657 9:426dcee619:426dcee619142b25a35d'
)


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def words_pattern(text):
    return SPACE.join(re.escape(w) for w in text.split(" "))


def section_12(plan):
    start = plan.index("\n## 12. Amendments after approval")
    rest = plan[start + 1:]
    end = rest.find("\n## ", 1)
    return rest if end < 0 else rest[:end]


def amendment(sec12, n):
    """An: from the line that begins "**An. " to the next line that begins "**Am. " or "**The budget's other
    limits.", or to the end of section 12."""
    start = sec12.index("\n**A%d. " % n)
    m = re.compile(r"\n\*\*(?:A\d+\. |The budget's other limits\.)").search(sec12, start + 1)
    return sec12[start:m.start() if m else len(sec12)]


def amendment_10(sec12):
    return amendment(sec12, 10)


def paragraphs(text):
    """Blocks between blank lines, every run of white space made one space."""
    return [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n[ \t]*\n", text) if p.strip()]


def units(text):
    """Table rows, and sentences of the other text (paragraphs and list items)."""
    out = []
    block = []

    def flush():
        if block:
            joined = re.sub(r"\s+", " ", " ".join(block)).strip()
            out.extend(s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`*(\[\"])", joined) if s)
            block.clear()

    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("|"):
            flush()
            out.append(stripped)
        elif stripped == "" or re.match(r"(-|\d+\.) ", stripped):
            flush()
            if stripped:
                block.append(stripped)
        else:
            block.append(stripped)
    flush()
    return out


def backticked(text):
    return set(re.findall(r"`([^`\n]+)`", text))


def all_keys(obj, found=None):
    found = set() if found is None else found
    if isinstance(obj, dict):
        for k, v in obj.items():
            found.add(k)
            all_keys(v, found)
    elif isinstance(obj, list):
        for v in obj:
            all_keys(v, found)
    return found


def all_objects(obj, found=None):
    found = [] if found is None else found
    if isinstance(obj, dict):
        found.append(obj)
        for v in obj.values():
            all_objects(v, found)
    elif isinstance(obj, list):
        for v in obj:
            all_objects(v, found)
    return found


def follows(obj, parts):
    if not parts:
        return True
    if not isinstance(obj, dict):
        return False
    head, rest = parts[0], parts[1:]
    if head == "*":
        return any(follows(v, rest) for v in obj.values())
    return head in obj and follows(obj[head], rest)


class PlanAmendments(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.plan = read("PLAN.md")
        cls.sec12 = section_12(cls.plan)
        cls.targets = json.loads(read("spec", "targets.json"))
        cls.named = backticked(cls.sec12)
        budget = read("spec", "budget.py")
        row_words = set(re.findall(r'^\s*plan(?:_w)? = "([^"]+)"', budget, re.M))
        if len(row_words) != 1:
            raise AssertionError("spec/budget.py does not give one set of words for the plan's row: %r" % row_words)
        cls.row_words = row_words.pop()

    def rests_on(self):
        for parcel, held in sorted(self.targets["pass_lines"].items()):
            for key, words in sorted(held.get("rests_on", {}).items()):
                yield parcel, key, words

    def test_1_the_owners_later_answers_are_quoted_exactly_and_whole(self):
        self.assertEqual(len(OPENINGS), len(ANSWERS), "an opening without its answer, or an answer without its opening")
        for opening, answer in zip(OPENINGS, ANSWERS):
            whole = re.compile(words_pattern(answer) + r"(?=$|\n|[\"\u201d)\]])")
            places = [m.start() for m in re.finditer(words_pattern(opening), self.plan)]
            self.assertTrue(places, "the plan nowhere quotes %r" % answer)
            for at in places:
                line = self.plan.count("\n", 0, at) + 1
                m = whole.match(self.plan, at)
                self.assertTrue(m, "PLAN.md:%d begins the owner's words %r and does not go on and end as he wrote them: %r"
                                % (line, answer, self.plan[at:at + len(answer) + 10]))
                if self.plan.startswith("\n", m.end()):
                    after = self.plan[m.end() + 1:].split("\n", 1)[0]
                    self.assertFalse(re.match(r"\s*>", after),
                                     "PLAN.md:%d: the quotation of %r goes on in the next line: %r" % (line + 1, answer, after))

    def test_2_every_limit_of_the_budget_is_named_in_section_12(self):
        limits = set(self.targets["limits_of_this_budget"]) - {"about", "standing"}
        self.assertEqual(sorted(limits - self.named), [], "limits not named in backticks in section 12")

    def test_3_every_line_decided_after_figures_were_seen_is_named_beside_after(self):
        posthoc = [(p, k) for p, k, w in self.rests_on() if "post-hoc" in w or re.search(r"\bafter\b", w)]
        self.assertTrue(posthoc, "no pass line rests on a decision made after figures were seen; the test reads nothing")
        said = units(self.sec12)
        missing = []
        for parcel, key in posthoc:
            here = [u for u in said if "`%s`" % key in u]
            if not any(re.search(r"\bafter\b", u) for u in here):
                missing.append("%s.%s" % (parcel, key))
        self.assertEqual(missing, [], "post-hoc lines not named in a sentence or row of section 12 that says 'after'")

    def test_4_every_line_that_does_not_rest_on_the_row_alone_is_named_in_a7(self):
        start = self.sec12.index("\n**A7. ")
        end = self.sec12.index("\n**A8. ", start)
        in_a7 = backticked(self.sec12[start:end])
        departing = ["%s.%s" % (p, k) for p, k, w in self.rests_on()
                     if w != self.row_words and k not in in_a7]
        self.assertEqual(departing, [], "pass lines whose rests_on words are more than the plan's row, not named in A7")

    def test_5_the_lead_s_notes_are_in_form_and_point_to_amendments_that_exist(self):
        body_start = self.plan.index("\n## 1. ")
        sec_start = self.plan.index("\n## 12. Amendments after approval")
        outside = self.plan[body_start:sec_start]
        headings = set(re.findall(r"^\*\*A(\d+)\. ", self.sec12, re.M))
        # (the note's own words may not hold "]*": without that, a note that had lost its pointer was read as one
        # note together with the next note that had one, and passed; the lead's mend, 2026-12-10)
        note = re.compile(r"\*\[The lead's\s+note,\s+(\d{4}-\d{2}-\d{2}):\s+((?:(?!\]\*).)+?)"
                          r"\(Section\s+12:\s+(A\d+(?:,\s+A\d+)*)\.\)\]\*", re.S)
        spans = []
        bad = []
        for m in note.finditer(outside):
            spans.append((m.start(), m.end()))
            line = self.plan.count("\n", 0, body_start + m.start()) + 1
            try:
                datetime.date.fromisoformat(m.group(1))
            except ValueError:
                bad.append("PLAN.md:%d is dated %s, which is no date" % (line, m.group(1)))
            points = set(re.findall(r"A(\d+)", m.group(3)))
            for n in sorted(points - headings, key=int):
                bad.append("PLAN.md:%d points to A%s, which is not a heading in section 12" % (line, n))
            for n in sorted(set(re.findall(r"\bA(\d+)\b", m.group(2))) - points, key=int):
                bad.append("PLAN.md:%d names A%s outside its pointer" % (line, n))
        marks = [m.start() for m in re.finditer(r"\*\[", outside)]
        marks += [m.start() for m in re.finditer(r"lead(?:'s|s)?\s+note", outside, re.I)]
        marks += [m.start() for m in re.finditer(r"\[\s*the\s+lead", outside, re.I)]
        for at in sorted(set(marks)):
            if not any(s <= at < e for s, e in spans):
                line = self.plan.count("\n", 0, body_start + at) + 1
                bad.append("PLAN.md:%d is a bracketed or lead's note not in the form "
                           "*[The lead's note, YYYY-MM-DD: ... (Section 12: An.)]*" % line)
        self.assertTrue(spans, "no lead's note found; the test reads nothing")
        self.assertEqual(bad, [])

    def test_6_every_key_named_in_section_12_is_in_the_targets_file(self):
        keys = all_keys(self.targets)
        objects = all_objects(self.targets)
        stale = []
        for name in sorted(self.named):
            if "/" in name:
                continue
            parts = name.split(".")
            if len(parts) == 1:
                ok = name in keys
            else:
                ok = any(follows(o, parts) for o in objects)
            if not ok:
                stale.append(name)
        self.assertEqual(stale, [], "names in backticks in section 12 that spec/targets.json does not have")

    def test_7_every_approved_line_is_still_in_the_plan(self):
        wanted = {}
        for entry in "".join(APPROVED_LINES).split():
            length, head, full = entry.split(":")
            wanted.setdefault(head, []).append((int(length), full))
        self.assertTrue(wanted, "no approved line is held; the test reads nothing")
        text = re.sub(r"\*\[The lead's\s+note.*?\]\*", " ", self.plan, flags=re.S)
        flat = re.sub(r"\s+", " ", text).strip()
        found = set()
        sizes = sorted({min(int(e.split(":")[0]), 12) for e in "".join(APPROVED_LINES).split()})
        for m in re.finditer(r"(?:^| )(?=\S)", flat):
            at = m.end()
            for size in sizes:
                head = hashlib.sha256(flat[at:at + size].encode()).hexdigest()[:10]
                for length, full in wanted.get(head, ()):
                    if hashlib.sha256(flat[at:at + length].encode()).hexdigest()[:20] == full:
                        found.add((head, length, full))
        missing = sum(1 for head, entries in wanted.items() for length, full in entries
                      if (head, length, full) not in found)
        self.assertEqual(missing, 0, "approved lines no longer in the plan word for word (notes taken out)")

    def held_whole(self, messages, message_openings, n):
        """What check 1's rule finds wrong with the messages that amendment n quotes (a list, empty if nothing)."""
        a10 = amendment(self.sec12, n)
        self.assertEqual(len(messages), len(message_openings), "a message without its openings, or openings without a message")
        bad = []
        for lines, openings in zip(messages, message_openings):
            self.assertEqual(len(lines), len(openings), "a line of %r without its opening" % (lines[0],))
            for i, (offset, opening) in enumerate(openings):
                self.assertTrue(lines[i][offset:].startswith(opening), "the opening %r is not in its line" % opening)
                rest = LINE_BREAK.join(words_pattern(l) for l in lines[i:])
                whole = re.compile(rest + r"(?=$|\n|[\"”)\]])")
                places = [m.start() - offset for m in re.finditer(words_pattern(opening), self.plan)]
                if i == 0 and not re.search(words_pattern(opening), a10):
                    bad.append("A%d does not quote the owner's message that begins %r" % (n, lines[0][:40]))
                for at in places:
                    line = self.plan.count("\n", 0, at) + 1
                    m = whole.match(self.plan, at) if at >= 0 else None
                    if not m:
                        bad.append("PLAN.md:%d begins the owner's words %r and does not go on and end as he wrote them: %r"
                                   % (line, lines[i][:40], self.plan[max(at, 0):max(at, 0) + len(lines[i]) + 10]))
                        continue
                    if self.plan.startswith("\n", m.end()):
                        after = self.plan[m.end() + 1:].split("\n", 1)[0]
                        if re.match(r"\s*>", after):
                            bad.append("PLAN.md:%d: the quotation of %r goes on in the next line: %r"
                                       % (self.plan.count("\n", 0, m.end()) + 2, lines[-1][:40], after))
        return bad

    def test_8_the_owner_s_messages_in_a10_are_quoted_exactly_and_whole(self):
        self.assertEqual(self.held_whole(MESSAGES, MESSAGE_OPENINGS, 10), [])

    def test_11_the_owner_s_messages_in_a11_are_quoted_exactly_and_whole(self):
        self.assertEqual(self.held_whole(MESSAGES_A11, MESSAGE_OPENINGS_A11, 11), [])

    def test_12_a11_quotes_the_owner_in_no_other_words(self):
        a11 = amendment(self.sec12, 11)
        wanted = ["\n".join(lines) for lines in MESSAGES_A11]
        blocks = []
        for block in re.findall(r"(?:^[ ]*>.*(?:\n|$))+", a11, re.M):
            text = [re.sub(r"^[ ]*>[ ]?", "", l) for l in block.rstrip("\n").split("\n")]
            blocks.append("\n".join(l for l in text if l.strip()))
        self.assertTrue(blocks, "A11 has no quotation block; the test reads nothing")
        bad = ["A11 has a quotation block that is not one of the owner's two messages whole: %r" % b
               for b in blocks if b not in wanted]
        bad += ["A11 does not quote, as a block of its own, the owner's message %r" % w[:40]
                for w in wanted if w not in blocks]
        # A quotation in quotation marks that shares four words running with one of his messages must be the message.
        runs = set()
        for w in wanted:
            words = w.split()
            runs.update(" ".join(words[k:k + 4]).lower() for k in range(len(words) - 3))
        flat = re.sub(r"\s+", " ", a11)
        for q in re.findall(r"[\"“]([^\"“”]+)[\"”]", flat):
            words = q.split()
            if q not in wanted and any(" ".join(words[k:k + 4]).lower() in runs for k in range(len(words) - 3)):
                bad.append("A11 quotes part of the owner's words in quotation marks: %r" % q)
        self.assertEqual(bad, [])

    def test_13_a10_s_one_commit_is_withdrawn_by_a_lead_s_note_that_points_to_a11(self):
        a10 = re.sub(r"\s+", " ", amendment(self.sec12, 10))
        self.assertIn(ONE_COMMIT, a10, "A10's sentence on one commit is not in A10 as written")
        self.assertIn("\n**A11. ", self.sec12, "A11 is not a heading in section 12")
        after = a10[a10.index(ONE_COMMIT) + len(ONE_COMMIT):]
        note = re.match(r" \*\[The lead's note, (\d{4}-\d{2}-\d{2}): ((?:(?!\]\*).)+?)\(Section 12: (A\d+(?:, A\d+)*)\.\)\]\*",
                        after)
        self.assertTrue(note, "A10's sentence on one commit is not followed by a lead's note: %r" % after[:80])
        datetime.date.fromisoformat(note.group(1))
        self.assertIn("A11", re.findall(r"A\d+", note.group(3)), "the lead's note at A10's sentence does not point to A11")

    def test_14_the_newest_lead_s_note_on_the_count_of_checks_gives_the_count_this_test_holds(self):
        words = {w: i for i, w in enumerate(
            "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
            "seventeen eighteen nineteen twenty".split())}
        note = re.compile(r"\*\[The lead's\s+note,\s+(\d{4}-\d{2}-\d{2}):((?:(?!\]\*).)+?)\]\*", re.S)
        counts = []
        for m in note.finditer(self.plan):
            said = re.search(r"holds\s+the\s+plan\s+in\s+(\w+)\s+ways", m.group(2))
            if said:
                n = said.group(1).lower()
                counts.append((m.group(1), m.start(), words.get(n, int(n) if n.isdigit() else -1), said.group(1)))
        self.assertTrue(counts, "no lead's note gives the number of ways the test holds the plan; the test reads nothing")
        date, at, given, word = max(counts)
        held = sorted(n for n in dir(type(self)) if n.startswith("test_") and callable(getattr(self, n)))
        self.assertEqual(given, len(held), "PLAN.md:%d: the newest lead's note on the count says %r ways; this test holds "
                                           "%d checks: %s" % (self.plan.count("\n", 0, at) + 1, word, len(held), held))

    def test_9_the_notice_s_lines_in_the_readme_are_the_notice_s_own(self):
        notice = read("docs", "licence", "NOTICE")
        readme = read("README.md")
        start = notice.index("\n1. Copyright\n")
        end = notice.index("\nThe licence's text is ", start)
        carried = [p for p in paragraphs(notice[start:end]) if not re.match(r"\d+\. ", p)]
        self.assertTrue(any(p.startswith("Copyright ") for p in carried), "the notice's copyright line was not found")
        self.assertTrue(any(p.startswith("Source location: ") for p in carried), "the notice's source location was not found")
        self.assertEqual(len(carried), 4, "the notice's parts 1 and 2 are not the four paragraphs the README carries: %r"
                         % carried)
        at = readme.index("\n## Licence\n")
        nxt = readme.find("\n## ", at + 1)
        section = paragraphs(readme[at + len("\n## Licence\n"):nxt if nxt >= 0 else len(readme)])
        self.assertEqual(section[:len(carried)], carried,
                         "the README's section \"Licence\" does not begin with the notice's lines word for word")

    def test_10_no_licence_is_named_or_later(self):
        a10 = amendment_10(self.sec12)
        allowed = [(m.start(), m.end()) for m in re.finditer(NOT_OR_LATER, a10)]
        self.assertEqual(len(allowed), 1, "A10 does not say once, in the lead's words, that the licence is \"v2\", "
                                          "not \"v2 or later\"")
        bad = []
        for name, text, spans in (("docs/licence/NOTICE", read("docs", "licence", "NOTICE"), []),
                                  ("README.md", read("README.md"), []),
                                  ("PLAN.md A10", a10, allowed)):
            for m in re.finditer(OR_LATER, text, re.I):
                if not any(s <= m.start() < e for s, e in spans):
                    bad.append("%s: %r" % (name, text[max(0, m.start() - 40):m.end() + 10]))
        self.assertEqual(bad, [])


REFERENCE_FIELDS = ("id", "kit", "tier", "quantity", "made", "figure_words", "conditions_words", "line", "line_words",
                    "source", "read", "built_by", "known_before", "after_a_result")
LINE_FIELDS = {"inside": ("min", "max", "unit"), "between_corners": ("measured", "unit")}
LINE_WORD = {"inside": "inside", "between_corners": "between"}
MEMBER_ID = r"(?:sky|gf|sg)-([ks])-[a-z]+"
SET_AMENDMENTS = (18, 19, 21)


class ReferenceSet(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        sec12 = section_12(read("PLAN.md"))
        cls.sets = "\n".join(amendment(sec12, n) for n in SET_AMENDMENTS)
        cls.ref = json.loads(read("spec", "reference.json"))
        cls.members = cls.ref["members"]
        cls.kits = [k["id"] for k in json.loads(read("env", "kits.json"))["kits"]]

    def test_r1_every_member_is_in_form(self):
        self.assertTrue(self.members, "no member is held; the test reads nothing")
        ids = [m.get("id") for m in self.members]
        self.assertEqual(len(ids), len(set(ids)), "an id stands twice: %s" % sorted(ids))
        self.assertEqual(sorted(self.ref["line_kinds"]), sorted(LINE_FIELDS))
        self.assertEqual(sorted(LINE_WORD), sorted(LINE_FIELDS))
        bad = []
        for m in self.members:
            who = m.get("id")
            if sorted(m) != sorted(REFERENCE_FIELDS):
                bad.append("%s: its fields are %s" % (who, sorted(m)))
                continue
            named = re.fullmatch(MEMBER_ID, who)
            if not named or {"k": "kit", "s": "silicon"}[named.group(1)] != m["tier"]:
                bad.append("%s: its id does not say its tier %r" % (who, m["tier"]))
            if m["kit"] not in self.kits or m["tier"] not in self.ref["tiers"] or m["built_by"] not in self.ref["built_by"]:
                bad.append("%s: its kit, tier or builder is not one the files name" % who)
            for key in ("quantity", "made", "figure_words", "conditions_words", "line_words", "source"):
                if not isinstance(m[key], str) or not m[key].strip():
                    bad.append("%s: no words under %s" % (who, key))
            if not isinstance(m["known_before"], str):
                bad.append("%s: known_before is not words" % who)
            by = m["read"]
            if not (isinstance(by, list) and len(by) == 2 and all(isinstance(x, str) for x in by)
                    and re.match(r"RS\d ", by[0]) and re.match(r"RR\d ", by[1])):
                bad.append("%s: not read by one surveyor's row and one second reader's row: %r" % (who, by))
            if m["after_a_result"] is not True and m["after_a_result"] is not False:
                bad.append("%s: after_a_result is not true or false" % who)
            line = m["line"]
            if line is None:
                if not str(m["line_words"]).startswith("no line"):
                    bad.append("%s: it has no line and its words do not begin 'no line'" % who)
                continue
            fields = LINE_FIELDS.get(line.get("kind")) if isinstance(line, dict) else None
            if fields is None or sorted(line) != sorted(("kind",) + fields):
                bad.append("%s: its line is not of a kind the file names: %r" % (who, line))
                continue
            words = str(m["line_words"])
            if words.startswith("no line") or not re.search(r"\b%s\b" % LINE_WORD[line["kind"]], words):
                bad.append("%s: the words of its line begin 'no line' or lack the word of its kind" % who)
            numbers = [line[key] for key in fields[:-1]]
            if not all(isinstance(n, (int, float)) and not isinstance(n, bool) and n > 0 for n in numbers):
                bad.append("%s: a number of its line is not a number above 0: %r" % (who, line))
                continue
            if line["kind"] == "inside" and not line["min"] < line["max"]:
                bad.append("%s: its line's min is not below its max" % who)
            for n in numbers:
                if not re.search(r"(?<![\d.])%s(?![\d]|\.\d)" % re.escape("%g" % n), str(m["line_words"])):
                    bad.append("%s: %g of its line is not in its line's words" % (who, n))
        self.assertEqual(bad, [])

    def test_r2_the_amendments_give_each_member_one_row_with_the_file_s_words(self):
        rows = {}
        for text in self.sets.split("\n"):
            cells = [c.strip() for c in text.strip().strip("|").split("|")] if text.startswith("| ") else []
            if cells and re.fullmatch(MEMBER_ID, cells[0]):
                rows.setdefault(cells[0], []).append(cells)
        self.assertEqual(sorted(rows), sorted(m["id"] for m in self.members),
                         "the amendments' table rows and the file's members are not the same ids")
        bad = []
        for m in self.members:
            got = rows[m["id"]]
            if len(got) != 1 or len(got[0]) != 5:
                bad.append("%s: %d rows in the amendments, or a row that has not five cells" % (m["id"], len(got)))
                continue
            for at, key in ((1, "made"), (2, "figure_words"), (3, "conditions_words"), (4, "line_words")):
                if got[0][at] != m[key]:
                    bad.append("%s: the row's cell %d is not the file's %s" % (m["id"], at + 1, key))
        flat = re.sub(r"\s+", " ", self.sets)
        for key in ("nothing_found", "not_named"):
            held = self.ref[key]
            self.assertTrue(held and all(isinstance(x, str) and x.strip() for x in held), "%s holds nothing" % key)
            for x in held:
                if flat.count(re.sub(r"\s+", " ", x).strip()) != 1:
                    bad.append("%s: a sentence of the file does not stand once in the amendments: %r" % (key, x[:60]))
        self.assertEqual(bad, [])

    def test_r3_a_line_set_after_a_result_is_named_beside_after(self):
        flat = re.sub(r"\s+", " ", self.sets)
        sentences = re.split(r"(?<=[.:;]) ", flat)
        missing = [m["id"] for m in self.members if m["after_a_result"] is not False
                   and not any(m["id"] in s and re.search(r"\bafter\b", s) for s in sentences)]
        self.assertEqual(missing, [], "lines set after a result and not named in the amendments beside 'after'")


if __name__ == "__main__":
    unittest.main()
