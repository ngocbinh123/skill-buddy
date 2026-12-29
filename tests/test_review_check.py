"""Tests for review_check.py. GitHub is replaced, so nothing leaves the computer."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import review_check  # noqa: E402


def old(place, severity="important", decided=False):
    return {"id": place, "severity": severity, "decided": decided, "file": "a.py", "line": 3, "details": f"Text of {place} with {{braces}}."}


class ReviewCheckTest(unittest.TestCase):
    def run_script(self, new, threads=(), numbered=(), text=None):
        """Return the exit code, the question or None, and the schema or None."""
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            answer = {"is_error": False, "subtype": "success", "result": f"```json\n{json.dumps(new)}\n```"}
            (folder / "answer.json").write_text(text or json.dumps(answer), encoding="utf-8")
            with mock.patch("sys.argv", ["review_check.py", str(folder / "answer.json"), "example/notes", "12", "4b1c264", name]), \
                    mock.patch("review_check.read_old", return_value=(list(threads) + list(numbered), 1)) as read, contextlib.redirect_stderr(io.StringIO()):
                code = review_check.main()
            if text is None:
                read.assert_called_once_with("example/notes", 12, "4b1c264")
            question, schema = folder / "prompt.txt", folder / "schema.json"
            return (code, question.read_text(encoding="utf-8") if question.exists() else None,
                    json.loads(schema.read_text(encoding="utf-8")) if schema.exists() else None)

    def test_only_open_important_findings_are_checked(self):
        threads = [old("C1"), old("C2", decided=True), old("C3", "nit")]
        code, question, schema = self.run_script([{"file": "b.py", "line": 7, "summary": "It is slow."}], threads, [old("F1")])
        data = json.loads(question[question.index("\n{") + 1:])
        self.assertEqual((code, {entry["id"]: entry["check"] for entry in data["old"]}), (0, {"C1": True, "C2": False, "C3": False, "F1": True}))
        self.assertIn("pull-request-files", question)
        self.assertEqual(data["old"][0]["text"], "Text of C1 with {braces}.")
        self.assertEqual(data["new"], [{"number": 0, "file": "b.py", "line": 7, "text": "It is slow."}])
        self.assertEqual(sorted(schema["required"]), ["new", "old"])

    def test_there_is_no_question_if_nothing_can_be_compared(self):
        for new, threads in (([{"summary": "It is slow."}], []), ([], []), ([], [old("C1", decided=True), old("C2", "nit")])):
            self.assertEqual(self.run_script(new, threads), (0, None, None))

    def test_an_unclear_review_gives_no_question(self):
        self.assertEqual(self.run_script([], [old("C1")], text="null"), (1, None, None))


if __name__ == "__main__":
    unittest.main()
