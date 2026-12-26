"""Tests for documents.py."""
import contextlib
import io
import unittest
from unittest import mock

import support
import documents
from support import SPEC, RepoTest, make_eval, make_plan, make_report


class TemplateTest(unittest.TestCase):
    def test_every_form_can_be_printed(self):
        for name in ("spec", "plan", "validation", "plan-validation", "eval", "benchmark", "pull-request"):
            output = io.StringIO()
            with mock.patch("sys.argv", ["documents.py", "template", name]), contextlib.redirect_stdout(output):
                self.assertEqual(documents.main(), 0)
            self.assertIn("TEMPLATE:", output.getvalue())


class TicketTest(unittest.TestCase):
    def test_names_the_part_that_is_absent(self):
        problems = documents.check_ticket("## Goal\n\nx\n\n## Scope\n\n- y\n\n## Acceptance criteria\n\n")
        self.assertEqual(problems, ['The ticket has no "Acceptance criteria".'])

    def test_complete_ticket(self):
        self.assertEqual(documents.check_ticket("## Goal\nx\n## Scope\ny\n## Acceptance criteria\n- [ ] z"), [])


class SpecTest(unittest.TestCase):
    def test_example_is_complete(self):
        self.assertEqual(documents.check_spec(SPEC), [])

    def test_the_empty_template_is_not_complete(self):
        template = documents.read_text(documents.TEMPLATE_FOLDER / "spec.template.md")
        self.assertTrue(any("Placeholder" in item for item in documents.check_spec(template)))

    def test_scope_item_without_eval(self):
        self.assertIn("S2 has no eval.", documents.check_spec(SPEC.replace("| Script | S2 |", "| Script | S1 |")))

    def test_use_case_without_eval_is_named(self):
        self.assertIn("The use case U2 has no eval.", documents.check_spec(SPEC.replace("| 0 | E2 |", "| 0 | |")))
        self.assertIn("The use case U2 names E9, which is not in the evals.",
                      documents.check_spec(SPEC.replace("| 0 | E2 |", "| 0 | E9 |")))

    def test_empty_harness_layer(self):
        text = SPEC.replace("| Railguard | The folder cannot be read. |", "| Railguard | |")
        self.assertIn('The harness layer "Railguard" is empty.', documents.check_spec(text))

    def test_path_outside_the_repo_is_refused(self):
        for path in ("../other", "/etc", "~/x", "C:\\x", "."):
            self.assertTrue(documents.check_spec(SPEC.replace("skills/note-counter", path)), path)

    def test_status_does_not_change_the_fingerprint(self):
        approved = SPEC.replace("Status:** Draft", "Status:** Approved")
        self.assertEqual(documents.text_fingerprint(SPEC), documents.text_fingerprint(approved))
        self.assertNotEqual(documents.text_fingerprint(SPEC), documents.text_fingerprint(SPEC + "x"))


class PlanTest(unittest.TestCase):
    def test_example_is_complete(self):
        self.assertEqual(documents.check_plan(make_plan(SPEC), SPEC), [])

    def test_missing_item(self):
        plan = make_plan(SPEC).replace("S1, S2", "S1")
        self.assertIn("No phase builds S2.", documents.check_plan(plan, SPEC))

    def test_item_that_is_not_in_the_spec(self):
        plan = make_plan(SPEC).replace("S1, S2", "S1, S2, S9")
        self.assertIn("P1 covers S9, which is not in the spec.", documents.check_plan(plan, SPEC))

    def test_wrong_order_and_no_verify_at_the_end(self):
        plan = make_plan(SPEC).replace("| Count | None |", "| Count | P2 |").replace("| Verify |", "| Other |")
        problems = documents.check_plan(plan, SPEC)
        self.assertIn("P1 depends on P2, which is not above it.", problems)
        self.assertIn("The last phase is not Verify.", problems)

    def test_plan_for_another_version(self):
        problems = documents.check_plan(make_plan(SPEC), SPEC + "\nmore\n")
        self.assertIn("The plan was made for another version of the spec.", problems)


class VerdictTest(unittest.TestCase):
    def test_go_without_findings(self):
        self.assertEqual(documents.compute_verdict(make_report("validation"), "validation"), "GO")

    def test_check_not_done_is_no_go(self):
        self.assertEqual(documents.compute_verdict(make_report("validation", undone="X3"), "validation"), "NO-GO")

    def test_removed_check_is_no_go(self):
        report = make_report("validation").replace("| X3 | A check | OK |\n", "")
        self.assertEqual(documents.compute_verdict(report, "validation"), "NO-GO")

    def test_severity_decides(self):
        for severity, verdict in (("Critical", "NO-GO"), ("High", "NO-GO"), ("Medium", "GO"), ("Low", "GO")):
            self.assertEqual(documents.compute_verdict(make_report("validation", severity=severity), "validation"), verdict)

    def test_finding_with_another_id_still_counts(self):
        for identifier in ("1", "**F1**"):
            report = make_report("validation", severity="Critical").replace("| F1 | Critical", f"| {identifier} | Critical")
            self.assertEqual(documents.compute_verdict(report, "validation"), "NO-GO", identifier)

    def test_finding_without_fix_is_a_problem(self):
        report = make_report("validation", severity="Low").replace("| Say what counts |", "| |")
        self.assertIn("F1 has no proposed fix.", documents.check_report(report, "validation"))


class FileTest(RepoTest):
    def test_report_gets_verdict_and_fingerprint(self):
        folder = self.write("docs/specs/note-counter/spec.md", SPEC).parent
        report = self.write("docs/specs/note-counter/validation.md", make_report("validation"))
        verdict = documents.finish_report(report, folder / "spec.md", "validation", "Spec fingerprint")
        text = documents.read_text(report)
        self.assertEqual(verdict, "GO")
        self.assertIn("- **Verdict:** GO", text)
        self.assertIn(documents.text_fingerprint(SPEC), text)

    def test_use_case_without_eval_cannot_get_go(self):
        spec = self.write("docs/specs/note-counter/spec.md", SPEC.replace("| 0 | E2 |", "| 0 | |"))
        path = self.write("docs/specs/note-counter/validation.md", make_report("validation", severity="Medium"))
        with self.assertRaises(documents.DocumentError):
            documents.finish_report(path, spec, "validation", "Spec fingerprint")
        self.write("docs/specs/note-counter/validation.md", make_report("validation", severity="High").replace("| S1 |", "| U2 |"))
        self.assertEqual(documents.finish_report(path, spec, "validation", "Spec fingerprint"), "NO-GO")

    def test_eval_results_do_not_change_the_result_fingerprint(self):
        self.write("skills/note-counter/SKILL.md", "x")
        case = "skills/note-counter/evals/E1-three.md"
        self.write(case, make_eval())
        first = documents.result_fingerprint(self.repo, ["skills/note-counter"])
        self.write(case, make_eval(after="Fail"))
        self.assertEqual(first, documents.result_fingerprint(self.repo, ["skills/note-counter"]))
        self.write(case, make_eval().replace("- [ ] 3", "- [ ] any"))
        self.assertNotEqual(first, documents.result_fingerprint(self.repo, ["skills/note-counter"]))

    def test_new_case_must_fail_and_guard_case_must_pass_before_the_build(self):
        self.write("skills/note-counter/evals/E1-three.md", make_eval(before="Pass"))
        self.write("skills/note-counter/evals/E2-none.md", make_eval(before="Fail", kind="Guard", identifier="E2"))
        files = documents.find_eval_files(self.repo, ["skills/note-counter"])
        self.assertEqual(len(documents.check_evals(files, ["E1", "E2"], "before", "Claude")), 2)
        self.assertEqual(documents.check_evals(files, ["E1", "E2"], "after", "Claude"), [])
        self.assertEqual(len(documents.check_evals(files, ["E3"], "after", "Claude")), 1)


if __name__ == "__main__":
    unittest.main()
