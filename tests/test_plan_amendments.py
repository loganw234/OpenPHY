"""PLAN.md's section 12 and its lead's notes, held to spec/targets.json.

Run: python -I -B -m unittest discover -s tests -t . -p "test_plan_amendments.py" -q

What this holds, and nothing else:
1. Every occurrence in the plan of the opening words of the owner's two later answers ("Try for 5", "Hold to 6")
   goes on exactly as his words do. Only a line break, with indentation and a quotation mark "> " after it, may
   stand where his words have a space.
2. Every key of limits_of_this_budget except "about" and "standing" is named in backticks in section 12.
3. Every pass-line key whose rests_on words contain "post-hoc", or both "after" and "seen", is named in backticks
   in section 12 within a sentence or a table row that also says "after".
4. Every pass-line key whose rests_on words do not begin with the plan's own words for "the plan's row" (the words
   spec/budget.py gives them) is named in backticks in section 12.
5. Every "The lead's note" outside section 12 and after the plan's preamble is in the form
   "*[The lead's note, YYYY-MM-DD: ...]*" (a line break may stand where a space is), names at least one
   amendment (A1, A2, ...), and every amendment it names is a heading ("**An.") in section 12.
6. Every name in backticks in section 12 is a key of spec/targets.json (a dotted name is followed from the top
   of the file or from any object in it, "*" standing for any key). A name with "/" in it is a path and is not
   checked.

What it cannot see: it holds names and exact quotations, not whether any sentence is true. A key named in the
wrong place, a figure copied wrongly, a reading not marked as the lead's, a note in the wrong place or a note
missing where an approved sentence needs one all pass. The owner's words are held only where they begin with
the opening words above, as written (a lower-case or reworded opening is not seen). The preamble (the plan's
text before section 1) is not searched for notes. Sentences are split at ". ", "? " or "! " before a capital
letter, a backtick, an asterisk or a bracket; a table row is one unit.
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
            whole = re.compile(words_pattern(answer))
            places = [m.start() for m in re.finditer(words_pattern(opening), self.plan)]
            self.assertTrue(places, "the plan nowhere quotes %r" % answer)
            for at in places:
                line = self.plan.count("\n", 0, at) + 1
                self.assertTrue(whole.match(self.plan, at),
                                "PLAN.md:%d begins the owner's words %r and does not go on as he wrote them: %r"
                                % (line, answer, self.plan[at:at + len(answer) + 10]))

    def test_2_every_limit_of_the_budget_is_named_in_section_12(self):
        limits = set(self.targets["limits_of_this_budget"]) - {"about", "standing"}
        self.assertEqual(sorted(limits - self.named), [], "limits not named in backticks in section 12")

    def test_3_every_line_decided_after_figures_were_seen_is_named_beside_after(self):
        posthoc = [(p, k) for p, k, w in self.rests_on() if "post-hoc" in w or ("after" in w and "seen" in w)]
        self.assertTrue(posthoc, "no pass line rests on a decision made after figures were seen; the test reads nothing")
        said = units(self.sec12)
        missing = []
        for parcel, key in posthoc:
            here = [u for u in said if "`%s`" % key in u]
            if not any(re.search(r"\bafter\b", u) for u in here):
                missing.append("%s.%s" % (parcel, key))
        self.assertEqual(missing, [], "post-hoc lines not named in a sentence or row of section 12 that says 'after'")

    def test_4_every_line_that_does_not_rest_on_the_row_alone_is_named(self):
        departing = ["%s.%s" % (p, k) for p, k, w in self.rests_on()
                     if not w.startswith(self.row_words) and k not in self.named]
        self.assertEqual(departing, [], "pass lines resting on more than the plan's row, not named in section 12")

    def test_5_the_lead_s_notes_are_in_form_and_point_to_amendments_that_exist(self):
        body_start = self.plan.index("\n## 1. ")
        sec_start = self.plan.index("\n## 12. Amendments after approval")
        outside = self.plan[body_start:sec_start]
        headings = set(re.findall(r"^\*\*A(\d+)\. ", self.sec12, re.M))
        note = re.compile(r"\*\[The lead's\s+note,\s+\d{4}-\d{2}-\d{2}:\s+(.+?)\]\*", re.S)
        good = {m.start() + 2: m.group(1) for m in note.finditer(outside)}
        bad = []
        for m in re.finditer(r"The lead's\s+note", outside):
            line = self.plan.count("\n", 0, body_start + m.start()) + 1
            if m.start() not in good:
                bad.append("PLAN.md:%d is not in the form *[The lead's note, YYYY-MM-DD: ...]*" % line)
                continue
            points = set(re.findall(r"\bA(\d+)\b", good[m.start()]))
            if not points:
                bad.append("PLAN.md:%d names no amendment" % line)
            for n in sorted(points - headings):
                bad.append("PLAN.md:%d points to A%s, which is not a heading in section 12" % (line, n))
        self.assertTrue(good, "no lead's note found; the test reads nothing")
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
