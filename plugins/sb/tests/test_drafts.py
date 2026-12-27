"""Tests for drafts.py."""
import sys
import tempfile
import unittest
from pathlib import Path

import support

sys.path.insert(0, str(support.SKILL_FOLDER.parent / "create-ticket" / "scripts"))

import drafts  # noqa: E402

FEATURE = """---
title: [Skill] note-counter: count notes in subfolders
type: feature
priority: medium
---

## Goal

A writer gets the number of all notes.

## Scope

- Count the notes in subfolders too.

## Acceptance criteria

- [ ] A note in a subfolder is counted.
"""
BUG = """---
title: [Skill] note-counter: wrong number for hidden files
type: bug
priority: high
assignee: kim
parent: #12
---

## Context

The skill counts notes.

## Reproduce steps

1. Put a hidden file into `notes/`.

```text
## no heading, this is code
```

## Actual result

It says 4.
"""


class DraftsTest(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.path = Path(holder.name) / "1.md"

    def problems(self, text):
        self.path.write_text(text, encoding="utf-8")
        return drafts.check(drafts.read(self.path))

    def test_good_drafts_pass(self):
        self.assertEqual(self.problems(FEATURE), [])
        self.assertEqual(self.problems(FEATURE.replace("type: feature", "type: task")), [])
        self.assertEqual(self.problems(BUG), [])

    def test_fields_are_read(self):
        self.problems(BUG)
        draft = drafts.read(self.path)
        self.assertEqual((draft.title, draft.type, draft.priority, draft.assignee, draft.parent),
                         ("[Skill] note-counter: wrong number for hidden files", "bug", "high", "kim", "#12"))
        self.assertTrue(draft.body.startswith("## Context"))
        self.assertEqual(drafts.labels(draft), ["bug", "priority:high"])

    def test_priority_is_medium_without_a_wish(self):
        self.problems(FEATURE.replace("priority: medium\n", ""))
        self.assertEqual(drafts.labels(drafts.read(self.path)), ["enhancement", "priority:medium"])

    def test_forms_have_all_parts_in_order(self):
        for kind, parts in (("feature", ["Overview", "Goal", "Scope", "Out of scope", "Affect", "User journey", "Acceptance criteria"]),
                            ("bug", ["Context", "Environment", "Reproduce steps", "Expectation", "Actual result", "Evidence",
                                     "Proposed solution"])):
            headings = [line[3:] for line in drafts.form(kind).splitlines() if line.startswith("## ")]
            self.assertEqual(headings, parts)

    def test_line_of_the_form_that_was_not_replaced_is_refused(self):
        problems = self.problems(drafts.form("feature"))
        self.assertTrue(any("Overview" in item for item in problems), problems)

    def assert_problem(self, text, words):
        problems = self.problems(text)
        self.assertTrue(any(words in item for item in problems), (words, problems))

    def test_what_is_wrong_is_named(self):
        self.assert_problem(BUG + "\n## Evidence\n\n", "Evidence")
        self.assert_problem(BUG + "\n## Extra\n\nx\n", "Extra")
        self.assert_problem(BUG + "\n## Environment\n\nmacOS\n", "order")
        self.assert_problem(BUG + "\n## Context\n\nagain\n", "twice")
        for part in ("Goal", "Scope", "Acceptance criteria"):
            start = FEATURE.index(f"## {part}")
            end = FEATURE.find("\n## ", start)
            self.assert_problem(FEATURE[:start] + (FEATURE[end + 1:] if end > 0 else ""), part)
        self.assert_problem(FEATURE.replace("type: feature", "type: story"), "type")
        self.assert_problem(FEATURE.replace("priority: medium", "priority: urgent"), "priority")
        self.assert_problem(FEATURE.replace("title: [Skill] note-counter: count notes in subfolders", "title:"), "title")
        self.assert_problem(FEATURE.replace("[Skill] note", "note"), "[Skill]")
        self.assert_problem(FEATURE.replace("in subfolders\n", "x" * 100 + "\n", 1), "100")
        self.assert_problem(FEATURE + "\nGenerated with Claude Code\n", "signature")
        self.assert_problem(FEATURE.replace("type: feature", "typ: feature"), "typ")
        with self.assertRaisesRegex(drafts.DraftError, "---"):
            self.problems("no fields")

    def test_title_by_the_rule_of_the_repo(self):
        text = FEATURE.replace("[Skill] note-counter: count", "Repo: count").replace("type:", "title_rule: repo\ntype:")
        self.assertEqual(self.problems(text), [])

    def test_field_is_written_and_the_text_stays(self):
        self.problems(BUG)
        drafts.write_field(self.path, "number", "7")
        drafts.write_field(self.path, "number", "8")
        draft = drafts.read(self.path)
        self.assertEqual(draft.number, "8")
        self.assertEqual(self.path.read_text(encoding="utf-8").replace("number: 8\n", ""), BUG)


if __name__ == "__main__":
    unittest.main()
