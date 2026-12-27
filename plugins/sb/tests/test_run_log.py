"""Tests for run_log.py. They follow the arrows of the flowchart in the spec."""
import json
import unittest
from argparse import Namespace

import support
import documents
import run_log
from support import SPEC, RepoTest, make_eval, make_plan, make_report

FOLDER = "docs/specs/note-counter/"


class RunLogTest(RepoTest):
    def setUp(self) -> None:
        super().setUp()
        self.session = run_log.run_start(self.arguments(name="note-counter"))["session"]

    def arguments(self, **more):
        return Namespace(**dict({"repo": str(self.repo), "ticket": 5, "session": getattr(self, "session", "")}, **more))

    def next(self, **more):
        return run_log.run_next(self.arguments(**more))["next"]

    def step(self, skill, subject, result=None):
        return run_log.run_step(self.arguments(skill=skill, subject=subject, result=result))

    def approve(self, subject):
        return run_log.run_approve(self.arguments(subject=subject))

    def report(self, subject, **more):
        name, kind, field = run_log.REPORTS[subject]
        path = self.write(FOLDER + name, make_report(kind, **more))
        documents.finish_report(path, self.repo / FOLDER / f"{subject}.md", kind, field)
        self.step("skill-validate", subject)

    def to_approved_spec(self):
        self.write(FOLDER + "spec.md", SPEC)
        self.step("skill-brainstorm", "spec", "passed")
        self.report("spec")
        self.approve("spec")

    def to_approved_plan(self):
        self.to_approved_spec()
        self.write(FOLDER + "plan.md", make_plan(SPEC))
        self.step("skill-plan", "plan", "passed")
        self.report("plan")
        self.approve("plan")

    def to_built(self):
        self.to_approved_plan()
        self.write("skills/note-counter/SKILL.md", "x")
        self.write("skills/note-counter/evals/E1-three.md", make_eval())
        self.write("skills/note-counter/evals/E2-none.md", make_eval(identifier="E2"))
        run_log.run_phase(self.arguments(id="P1", tool="Claude"))

    def test_the_whole_flow_in_order(self):
        self.assertEqual(self.next(), "write-spec")
        self.write(FOLDER + "spec.md", SPEC)
        self.step("skill-brainstorm", "spec", "passed")
        self.assertEqual(self.next(), "validate-spec")
        self.report("spec")
        self.assertEqual(self.next(), "approve-spec")
        self.approve("spec")
        self.assertIn("**Status:** Approved", documents.read_text(self.repo / FOLDER / "spec.md"))
        self.assertEqual(self.next(), "write-plan")
        self.write(FOLDER + "plan.md", make_plan(SPEC))
        self.assertEqual(self.next(), "validate-plan")
        self.report("plan")
        self.assertEqual(self.next(), "approve-plan")
        self.approve("plan")
        self.assertEqual(self.next(), "build")

    def test_build_verify_and_approval_of_the_result(self):
        self.to_built()
        self.assertEqual(self.next(), "verify")
        self.step("skill-verify", "result", "passed")
        self.assertEqual(self.next(), "approve-result")
        self.approve("result")
        run = run_log.find_open_run(self.repo, 5)
        self.assertEqual(run_log.next_step(run, self.session)["next"], "open-pull-request")
        self.assertEqual(run_log.next_step(run, self.session, "https://example.com/1")["next"], "finished")

    def test_changed_result_is_verified_again(self):
        self.to_built()
        self.step("skill-verify", "result", "failed")
        self.assertEqual(self.next(), "repair")
        self.write("skills/note-counter/SKILL.md", "better")
        self.assertEqual(self.next(), "verify")

    def test_no_go_goes_back_and_the_new_version_is_validated(self):
        self.write(FOLDER + "spec.md", SPEC)
        self.report("spec", severity="High")
        self.assertEqual(self.next(), "write-spec")
        self.write(FOLDER + "spec.md", SPEC.replace("Count notes.", "Count all notes."))
        self.assertEqual(self.next(), "validate-spec")

    def test_third_no_go_stops_until_the_user_decides(self):
        for text in ("a", "b", "c"):
            self.write(FOLDER + "spec.md", SPEC.replace("Count notes.", text))
            self.report("spec", severity="High")
        self.assertEqual(self.next(), "stop")
        run_log.run_reset(self.arguments(check="spec"))
        self.assertEqual(self.next(), "write-spec")

    def test_verdict_in_the_report_cannot_be_faked(self):
        self.write(FOLDER + "spec.md", SPEC)
        self.report("spec", severity="High")
        path = self.repo / FOLDER / "validation.md"
        path.write_text(documents.read_text(path).replace("NO-GO", "GO"), encoding="utf-8")
        self.assertEqual(self.next(), "write-spec")

    def test_status_without_approval_in_the_log_does_not_count(self):
        self.write(FOLDER + "spec.md", SPEC.replace("Draft", "Approved"))
        self.report("spec")
        self.assertEqual(self.next(), "approve-spec")

    def test_approval_is_refused_before_the_verdict(self):
        self.write(FOLDER + "spec.md", SPEC)
        with self.assertRaises(run_log.RunError):
            self.approve("spec")

    def test_changed_spec_loses_its_approval(self):
        self.to_approved_plan()
        self.write(FOLDER + "spec.md", SPEC.replace("Draft", "Approved").replace("Count notes.", "Count more."))
        self.assertEqual(self.next(), "confirm-spec")
        self.step("skill-brainstorm", "spec", "passed")
        self.assertEqual(self.next(), "validate-spec")

    def test_other_session_needs_a_yes_and_loses_the_pull_request(self):
        self.to_built()
        self.step("skill-verify", "result", "passed")
        self.approve("result")
        self.assertEqual(run_log.next_step(run_log.find_open_run(self.repo, 5), "")["next"], "confirm-session")
        old = self.session
        self.session = run_log.run_continue(self.arguments())["session"]
        self.assertEqual(self.next(), "approve-result")
        with self.assertRaises(run_log.RunError):
            run_log.run_change(self.arguments(session=old, subject="spec"))

    def test_other_session_without_approvals_needs_no_yes(self):
        self.write(FOLDER + "spec.md", SPEC)
        self.assertEqual(self.next(session=""), "continue-session")

    def test_new_plan_after_a_changed_spec_is_no_false_alarm(self):
        self.to_approved_plan()
        run_log.run_change(self.arguments(subject="spec"))
        spec = SPEC.replace("Count notes.", "Count more.")
        self.write(FOLDER + "spec.md", spec)
        self.step("skill-brainstorm", "spec", "passed")
        self.report("spec")
        self.approve("spec")
        self.write(FOLDER + "plan.md", make_plan(spec))
        self.assertEqual(self.next(), "validate-plan")

    def test_run_of_an_older_version_goes_on(self):
        self.to_built()
        self.step("skill-verify", "result", "failed")
        self.step("skill-cook", "result", "passed")
        path = self.repo / FOLDER / "run.json"
        path.write_text(documents.read_text(path).replace("skill-cook", "skill-code"), encoding="utf-8")
        self.assertEqual(self.next(), "verify")

    def test_approved_spec_without_use_cases_stays_valid(self):
        self.to_approved_spec()
        start, end = SPEC.index("## Use cases"), SPEC.index("## Out of scope")
        old = SPEC[:start] + SPEC[end:]
        run = run_log.find_open_run(self.repo, 5)
        self.write(FOLDER + "spec.md", old.replace("Draft", "Approved"))
        for step in run.log["steps"]:
            step["fingerprint"] = documents.text_fingerprint(old)
        run.log["approvals"]["spec"]["fingerprint"] = documents.text_fingerprint(old)
        run.save()
        report = self.repo / FOLDER / "validation.md"
        documents.finish_report(report, self.repo / FOLDER / "spec.md", "validation", "Spec fingerprint")
        self.assertEqual(self.next(), "write-plan")

    def test_open_runs_are_listed(self):
        self.assertEqual(run_log.run_list(self.arguments())["open_runs"],
                         [{"ticket": 5, "name": "note-counter", "place": "this folder"}])
        self.git("checkout", "-q", "-b", "feature/5-x")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "run")
        self.git("checkout", "-q", "main")
        self.assertEqual(run_log.run_list(self.arguments())["open_runs"][0]["place"], "feature/5-x")

    def test_merged_run_is_not_open(self):
        run = run_log.find_open_run(self.repo, 5)
        run.log["approvals"]["pull-request"] = {"session": self.session, "fingerprint": "", "date": ""}
        run.save()
        self.assertEqual(len(run_log.run_list(self.arguments())["open_runs"]), 1)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "merged")
        self.assertEqual(run_log.run_list(self.arguments())["open_runs"], [])

    def test_empty_or_strange_session_in_the_log_is_refused(self):
        self.to_built()
        self.step("skill-verify", "result", "passed")
        self.approve("result")
        path = self.repo / FOLDER / "run.json"
        for session in ("", "x"):
            path.write_text(documents.read_text(path).replace(self.session, session), encoding="utf-8")
            with self.assertRaises(run_log.RunError):
                self.next(session=session)
            path.write_text(documents.read_text(path).replace(f'"session": "{session}"', f'"session": "{self.session}"'),
                            encoding="utf-8")

    def test_file_that_the_run_did_not_record_needs_a_yes_in_a_new_session(self):
        run = run_log.find_open_run(self.repo, 5)
        run.log["files_written"].append(".env")
        run.save()
        self.write(".env", "made-up")
        answer = run_log.run_next(self.arguments(session=""))
        self.assertEqual((answer["next"], answer["uncommitted"]), ("confirm-session", [".env"]))

    def test_repair_without_a_change_is_checked_again(self):
        self.to_built()
        self.step("skill-verify", "result", "failed")
        run_log.run_retry(self.arguments(check="P1"))
        self.step("skill-cook", "result", "passed")
        self.assertEqual(self.next(), "verify")
        self.assertEqual(run_log.find_open_run(self.repo, 5).log["retries"], {"spec": 0, "plan": 0, "result": 1})

    def test_check_that_was_not_done_goes_back_to_the_validation(self):
        self.write(FOLDER + "spec.md", SPEC)
        self.step("skill-brainstorm", "spec", "passed")
        self.report("spec", undone="X1")
        self.assertEqual(self.next(), "validate-spec")

    def test_verification_cannot_pass_with_a_failed_eval(self):
        self.to_built()
        self.write("skills/note-counter/evals/E1-three.md", make_eval(after="Fail"))
        with self.assertRaises(run_log.RunError):
            self.step("skill-verify", "result", "passed")

    def test_unsaved_run_of_another_ticket_is_kept(self):
        with self.assertRaises(run_log.RunError):
            run_log.run_start(self.arguments(ticket=6, name="note-counter"))

    def test_change_by_the_user_goes_to_the_owner_and_is_no_retry(self):
        self.to_approved_plan()
        for subject, skill in (("plan", "skill-plan"), ("spec", "skill-brainstorm")):
            self.assertEqual(run_log.run_change(self.arguments(subject=subject))["skill"], skill)
            self.assertEqual(self.next(), f"change-{subject}")
            self.step(skill, subject, "passed")
        self.assertEqual(self.next(), "validate-spec")
        log = run_log.find_open_run(self.repo, 5).log
        self.assertEqual(log["retries"], {"spec": 0, "plan": 0})
        self.assertEqual(len(log["user_corrections"]), 2)

    def test_another_ticket_starts_a_new_run(self):
        self.to_approved_plan()
        self.assertEqual(self.next(ticket=6), "write-spec")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "keep")
        self.session = run_log.run_start(self.arguments(ticket=6, name="note-counter"))["session"]
        self.assertEqual(self.next(ticket=6), "write-spec")
        self.assertEqual(run_log.find_open_run(self.repo, 6).log["approvals"], {})

    def test_phase_needs_an_approved_plan_and_passing_evals(self):
        self.to_approved_spec()
        with self.assertRaises(run_log.RunError):
            run_log.run_phase(self.arguments(id="P1", tool="Claude"))
        self.write(FOLDER + "plan.md", make_plan(SPEC))
        self.report("plan")
        self.approve("plan")
        with self.assertRaises(run_log.RunError):
            run_log.run_phase(self.arguments(id="P1", tool="Claude"))

    def test_retries_of_a_phase(self):
        answers = [run_log.run_retry(self.arguments(check="P1"))["may_try_again"] for _ in range(3)]
        self.assertEqual(answers, [True, True, False])
        self.assertEqual(self.next(), "stop")

    def test_incomplete_spec_is_not_recorded(self):
        self.write(FOLDER + "spec.md", SPEC.replace("## Users", "## Others"))
        with self.assertRaises(run_log.RunError):
            self.step("skill-brainstorm", "spec", "passed")

    def test_damaged_log_and_wrong_name_are_reported(self):
        self.write(FOLDER + "run.json", json.dumps({"ticket": 5}))
        with self.assertRaises(run_log.RunError):
            self.next()
        with self.assertRaises(run_log.RunError):
            run_log.Run(self.repo, "../other")

    def log(self):
        return run_log.find_open_run(self.repo, 5).log

    def use_mode(self, mode):
        return run_log.run_mode(self.arguments(set=mode))

    def approve_as(self, by, subject="spec"):
        return run_log.run_approve(self.arguments(subject=subject, by=by))

    def test_mode_is_manual_until_it_is_set(self):
        self.assertEqual(run_log.run_mode(self.arguments(set=None))["mode"], "manual")
        self.assertEqual(run_log.run_next(self.arguments())["mode"], "manual")
        self.use_mode("auto")
        self.assertEqual(run_log.run_next(self.arguments())["mode"], "auto")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "keep")
        self.session = run_log.run_start(self.arguments(ticket=6, name="note-counter", mode="auto"))["session"]
        self.assertEqual(run_log.run_next(self.arguments(ticket=6))["mode"], "auto")

    def test_model_cannot_approve_in_manual(self):
        self.write(FOLDER + "spec.md", SPEC)
        self.report("spec")
        before = documents.read_text(self.repo / FOLDER / "run.json")
        with self.assertRaises(run_log.RunError):
            self.approve_as("model")
        self.assertEqual(documents.read_text(self.repo / FOLDER / "run.json"), before)
        self.approve("spec")
        self.assertEqual(self.log()["approvals"]["spec"]["by"], "user")

    def test_model_approves_in_auto_only_after_the_check(self):
        self.use_mode("auto")
        self.write(FOLDER + "spec.md", SPEC)
        self.report("spec", severity="High")
        with self.assertRaises(run_log.RunError):
            self.approve_as("model")
        self.assertEqual(self.log()["approvals"], {})
        self.write(FOLDER + "spec.md", SPEC.replace("Count notes.", "Count all notes."))
        self.report("spec")
        with self.assertRaises(run_log.RunError):
            self.approve("spec")
        self.approve_as("model")
        self.assertEqual(self.log()["approvals"]["spec"]["by"], "model")

    def to_accepted_by_the_model(self):
        self.to_built()
        self.step("skill-verify", "result", "passed")
        self.use_mode("auto")
        self.approve_as("model", "result")

    def test_naming_auto_is_the_yes_of_the_user_to_the_pull_request(self):
        self.to_accepted_by_the_model()
        self.assertEqual(self.log()["approvals"]["result"]["by"], "model")
        self.assertEqual(self.log()["approvals"]["pull-request"]["by"], "user")
        self.assertEqual(run_log.next_step(run_log.find_open_run(self.repo, 5), self.session)["next"], "open-pull-request")

    def test_change_to_manual_shows_the_approvals_of_the_model(self):
        self.to_accepted_by_the_model()
        self.assertEqual(self.use_mode("manual")["next"], "confirm-session")
        self.assertNotIn("pull-request", self.log()["approvals"])
        self.assertEqual(self.next(), "confirm-session")
        self.session = run_log.run_continue(self.arguments())["session"]
        self.assertEqual(self.next(), "approve-result")

    def test_change_to_manual_without_an_approval_of_the_model_goes_on(self):
        self.to_approved_plan()
        self.use_mode("auto")
        self.use_mode("manual")
        self.assertEqual(self.next(), "build")

    def test_new_session_is_manual_until_auto_is_named_again(self):
        self.to_built()
        self.use_mode("auto")
        self.assertEqual(run_log.run_next(self.arguments(session=""))["mode"], "manual")
        self.session = run_log.run_continue(self.arguments())["session"]
        self.assertEqual((self.log()["mode"], self.next()), ("manual", "verify"))

    def test_auto_in_a_new_session_checks_again_and_keeps_what_is_built(self):
        self.to_built()
        self.step("skill-verify", "result", "passed")
        self.approve("result")
        self.session = run_log.run_continue(self.arguments(mode="auto"))["session"]
        self.assertEqual((self.log()["approvals"], self.next()), ({}, "validate-spec"))
        self.report("spec")
        self.approve_as("model", "spec")
        self.assertEqual(self.next(), "validate-plan")
        self.report("plan")
        self.approve_as("model", "plan")
        self.assertEqual(self.next(), "verify")
        self.step("skill-verify", "result", "passed")
        self.assertEqual(self.next(), "approve-result")

    def test_auto_does_not_take_over_changes_that_no_step_recorded(self):
        self.to_approved_spec()
        run = run_log.find_open_run(self.repo, 5)
        run.log["files_written"].append("notes.txt")
        run.save()
        self.write("notes.txt", "mine")
        with self.assertRaisesRegex(run_log.RunError, "notes.txt"):
            run_log.run_continue(self.arguments(mode="auto"))
        (self.repo / "notes.txt").unlink()
        self.write(FOLDER + "spec.md", SPEC.replace("Draft", "Approved").replace("Count notes.", "Count more."))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "my change")
        before = self.log()
        with self.assertRaisesRegex(run_log.RunError, "spec.md"):
            run_log.run_continue(self.arguments(mode="auto"))
        self.assertEqual(self.log(), before)

    def test_strange_mode_in_the_log_is_refused(self):
        run = run_log.find_open_run(self.repo, 5)
        run.log["mode"] = "yolo"
        run.save()
        with self.assertRaises(run_log.RunError):
            self.next()

    def change_as(self, by, subject="spec"):
        return run_log.run_change(self.arguments(subject=subject, by=by))

    def decide(self, point="Folder", choice="skills/note-counter", reason="The rule of the repo"):
        return run_log.run_decide(self.arguments(point=point, choice=choice, reason=reason))

    def change_and_approve(self, goal):
        self.change_as("model")
        spec = SPEC.replace("Count notes.", goal)
        self.write(FOLDER + "spec.md", spec)
        self.step("skill-brainstorm", "spec", "passed")
        self.report("spec")
        self.approve_as("model", "spec")

    def test_model_changes_an_approved_file_at_most_twice(self):
        self.to_built()
        self.use_mode("auto")
        for goal in ("a", "b"):
            self.change_and_approve(goal)
        with self.assertRaisesRegex(run_log.RunError, "2 times"):
            self.change_as("model")
        self.assertIsNone(self.log()["open_change"])
        run = run_log.find_open_run(self.repo, 5)
        run_log.clear_phase_counts(run)
        run.save()
        self.session = run_log.run_continue(self.arguments(mode="auto"))["session"]
        self.report("spec")
        self.approve_as("model", "spec")
        with self.assertRaisesRegex(run_log.RunError, "2 times"):
            self.change_as("model", "spec")
        run_log.run_reset(self.arguments(check="changes"))
        self.change_as("model")
        self.assertEqual(self.log()["user_corrections"], [])

    def test_approved_file_cannot_change_in_auto_without_the_count(self):
        self.to_approved_spec()
        self.use_mode("auto")
        self.write(FOLDER + "spec.md", SPEC.replace("Count notes.", "Count more."))
        with self.assertRaisesRegex(run_log.RunError, "change"):
            self.step("skill-brainstorm", "spec", "passed")

    def test_change_of_the_result_by_the_model_is_not_counted(self):
        self.to_built()
        self.use_mode("auto")
        for _ in range(3):
            self.change_as("model", "result")
        self.assertEqual(self.log()["changes_by_model"], 0)

    def test_change_by_the_model_needs_auto(self):
        self.to_approved_spec()
        with self.assertRaises(run_log.RunError):
            self.change_as("model")

    def test_decisions_are_kept_and_printed(self):
        with self.assertRaises(run_log.RunError):
            self.decide()
        self.use_mode("auto")
        self.decide()
        self.decide("Solution", "One script", "Counting has one answer")
        for wrong in ("", "two\nlines", "x" * 301):
            with self.assertRaises(run_log.RunError):
                self.decide(choice=wrong)
        self.assertEqual(run_log.decision_lines(run_log.find_open_run(self.repo, 5)),
                         ["- **Folder:** skills/note-counter. The rule of the repo.",
                          "- **Solution:** One script. Counting has one answer."])


if __name__ == "__main__":
    unittest.main()
