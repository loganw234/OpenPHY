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
2. Every key of limits_of_this_budget except "about" and "standing" is named in backticks in section 12.
3. Every pass-line key whose rests_on words contain "post-hoc", or the word "after" anywhere, is named in
   backticks in section 12 within a sentence or a table row that also says "after". Every "after" in the
   rests_on words was read by a script when this rule was made, and each says a decision was made, decided or
   added after something (figures, results, a review, a reading or a verifier's check).
4. Every pass-line key whose rests_on words are not exactly the plan's own words for "the plan's row" (the
   words spec/budget.py gives them) is named in backticks in A7. So a key not named in A7 has those words alone.
5. Every bracketed note in sections 1 to 11, that is every "*[" there, and every "lead's note", "lead note" or
   "leads note" there in any case, lies within a note of the form
   "*[The lead's note, YYYY-MM-DD: ... (Section 12: An, Am.)]*" (a line break may stand where a space is).
   The pointer names one or more amendments, each a heading ("**An. ") in section 12, and no other "A" and a
   number stands in the note: the targets file labels some of the lead's decisions "A5", "B4" and so on, and
   only the pointer form is taken as an amendment. The approved plan has no "*[" and no lead's note of its
   own in sections 1 to 11; that was checked by a script against it when this rule was made.
6. Every name in backticks in section 12 is a key of spec/targets.json (a dotted name is followed from the top
   of the file or from any object in it, "*" standing for any key). A name with "/" in it is a path and is not
   checked.

What it cannot see: it holds names and exact quotations, not whether any sentence is true. A key named in the
wrong place, a figure copied wrongly, a reading not marked as the lead's, a note in the wrong place, a pointer
to the wrong amendment, or a note missing where an approved sentence needs one all pass. The owner's words are
held only where they begin with the opening words above, as written (a lower-case or reworded opening is not
seen). The preamble (the plan's text before section 1) is not searched for notes. A rests_on text that says a
decision followed something without the word "after" (for example "following" or "once") is not seen by
check 3. Sentences are split at ". ", "? " or "! " before a capital letter, a backtick, an asterisk or a
bracket; a table row is one unit. It does not hold spec/targets.json to spec/budget.py: tests/test_budget.py
does, and this test reads the file as it stands.
"""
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
        for opening, answer in zip(OPENINGS, ANSWERS):
            whole = re.compile(words_pattern(answer) + r"(?=$|\n|[\"\u201d)\]])")
            places = [m.start() for m in re.finditer(words_pattern(opening), self.plan)]
            self.assertTrue(places, "the plan nowhere quotes %r" % answer)
            for at in places:
                line = self.plan.count("\n", 0, at) + 1
                self.assertTrue(whole.match(self.plan, at),
                                "PLAN.md:%d begins the owner's words %r and does not go on and end as he wrote them: %r"
                                % (line, answer, self.plan[at:at + len(answer) + 10]))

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
        note = re.compile(r"\*\[The lead's\s+note,\s+\d{4}-\d{2}-\d{2}:\s+((?:(?!\]\*).)+?)"
                          r"\(Section\s+12:\s+(A\d+(?:,\s+A\d+)*)\.\)\]\*", re.S)
        spans = []
        bad = []
        for m in note.finditer(outside):
            spans.append((m.start(), m.end()))
            line = self.plan.count("\n", 0, body_start + m.start()) + 1
            points = set(re.findall(r"A(\d+)", m.group(2)))
            for n in sorted(points - headings, key=int):
                bad.append("PLAN.md:%d points to A%s, which is not a heading in section 12" % (line, n))
            for n in sorted(set(re.findall(r"\bA(\d+)\b", m.group(1))) - points, key=int):
                bad.append("PLAN.md:%d names A%s outside its pointer" % (line, n))
        marks = [m.start() for m in re.finditer(r"\*\[", outside)]
        marks += [m.start() for m in re.finditer(r"lead(?:'s|s)?\s+note", outside, re.I)]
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


if __name__ == "__main__":
    unittest.main()
