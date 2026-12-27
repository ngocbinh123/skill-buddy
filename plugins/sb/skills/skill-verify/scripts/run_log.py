#!/usr/bin/env python3
"""Keep docs/specs/<name>/run.json and name the next step of a run.

Usage: python3 run_log.py <command> --help
"""
import argparse
import hashlib
import json
import re
import sys
import uuid
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional

import documents

MAX_RETRIES = 2
MAX_CHANGES_BY_MODEL = 2
MAX_DECISION_LENGTH = 300
SPEC_ROOT = Path("docs") / "specs"
SUBJECTS = ["spec", "plan", "result"]
MODES = ["manual", "auto"]
OWNERS = {"spec": "skill-brainstorm", "plan": "skill-plan", "result": "skill-cook"}
CHECKERS = {"spec": "skill-validate", "plan": "skill-validate", "result": "skill-verify"}
REPORTS = {"spec": ("validation.md", "validation", "Spec fingerprint"),
           "plan": ("plan-validation.md", "plan-validation", "Plan fingerprint")}
SESSION = re.compile(r"[0-9a-f]{12}")
OLD_SKILL_NAMES = {"skill-code": "skill-cook"}
NEW_FIELDS = {"mode", "check_again", "changes_by_model", "decisions"}  # absent in the log of an older version
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class RunError(documents.DocumentError):
    """The run cannot go on like this."""


class Run:
    """The files of one skill or agent in docs/specs/<name>/."""

    def __init__(self, repo: Path, name: str) -> None:
        if not NAME.fullmatch(name):
            raise RunError(f"Not a valid name: {name}. Use lowercase letters, numbers and hyphens.")
        self.repo = repo
        self.name = name
        self.folder = repo / SPEC_ROOT / name
        self.log_path = self.folder / "run.json"
        self.log: Dict[str, Any] = self.load()

    def load(self) -> Dict[str, Any]:
        if not self.log_path.is_file():
            return {}
        try:
            log = json.loads(self.log_path.read_text(encoding="utf-8"))
            sessions = [log["session"]] + [item["session"] for item in log["approvals"].values()]
            valid = (set(new_log(0, "", "")) - NEW_FIELDS <= set(log) and all(SESSION.fullmatch(item) for item in sessions)
                     and log.get("mode", "manual") in MODES)
        except (ValueError, KeyError, TypeError, AttributeError):
            valid = False
        if not valid:
            raise RunError(f"{self.log_path} is damaged. Restore it with Git, or ask the user.")
        for step in log["steps"]:
            step["skill"] = OLD_SKILL_NAMES.get(step["skill"], step["skill"])
        return dict({"mode": "manual", "check_again": [], "changes_by_model": 0, "decisions": []}, **log)

    def save(self) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        self.log_path.write_text(json.dumps(self.log, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def path(self, subject: str) -> Path:
        return self.folder / f"{subject}.md"

    def text(self, subject: str) -> str:
        return documents.read_text(self.path(subject))

    def fingerprint(self, subject: str) -> str:
        if subject == "result":
            return documents.result_fingerprint(self.repo, documents.result_paths(self.text("spec")))
        return documents.file_fingerprint(self.path(subject))

    def verdict(self, subject: str) -> Optional[str]:
        """Return the verdict for this version of the file, or None if there is none that counts."""
        name, kind, field = REPORTS[subject]
        if subject in self.log["check_again"] or not (self.folder / name).is_file():
            return None
        report = documents.read_text(self.folder / name)
        if documents.read_fingerprint_field(report, field) != self.fingerprint(subject):
            return None
        return documents.compute_verdict(report, kind)

    def approved(self, subject: str) -> bool:
        approval = self.log["approvals"].get(subject)
        if not approval or approval["fingerprint"] != self.fingerprint(subject):
            return False
        return subject == "result" or documents.read_status(self.text(subject)) == "Approved"

    def last_step(self, subject: str, skill: str) -> Optional[Dict[str, Any]]:
        steps = [step for step in self.log["steps"] if step["subject"] == subject and step["skill"] == skill]
        return steps[-1] if steps else None

    def repaired_since_check(self, subject: str) -> bool:
        """True if the owner of the file worked on it after the last check, even if nothing changed."""
        skills = [step["skill"] for step in self.log["steps"] if step["subject"] == subject]
        return bool(skills) and skills[-1] == OWNERS[subject]

    def changed_outside(self, subject: str) -> bool:
        """True if an approved file is not the version that was approved or recorded by its owner."""
        approval, current = self.log["approvals"].get(subject), self.fingerprint(subject)
        step = self.last_step(subject, OWNERS[subject])
        return bool(approval and approval["fingerprint"] != current and (step is None or step["fingerprint"] != current))

    def known_files(self) -> List[str]:
        """Files whose content was recorded by a step, so they are surely the work of this run."""
        found = [self.log_path]
        for subject in ("spec", "plan"):
            step = self.last_step(subject, OWNERS[subject])
            if step and self.path(subject).is_file() and step["fingerprint"] == self.fingerprint(subject):
                found.append(self.path(subject))
        return [path.relative_to(self.repo).as_posix() for path in found]

    def open_phases(self) -> List[str]:
        phases = [row["ID"] for row in documents.build_phases(self.text("plan"))]
        plan = self.fingerprint("plan")
        return [item for item in phases if self.log["phases"].get(item, {}).get("plan") != plan]

    def files_fingerprint(self) -> str:
        """Fingerprint of every file of the run except the log, so nothing can change after the yes."""
        digest = hashlib.sha256()
        for name in sorted(self.log["files_written"]):
            path = self.repo / name
            if path != self.log_path:
                digest.update(name.encode("utf-8") + b"\0" + (path.read_bytes() if path.is_file() else b"absent") + b"\0")
        return digest.hexdigest()

    def unrecorded_changes(self) -> List[str]:
        """Files of the run with changes that are not committed and that no step recorded. The user may have made them."""
        known = self.known_files()
        return [path for path in self.log["files_written"]
                if path not in known and repository_script().is_changed(self.repo, path)]

    def approved_by_model(self) -> bool:
        return any(item.get("by") == "model" for item in self.log["approvals"].values())

    def pull_request_agreed(self, session: str) -> bool:
        agreement = self.log["approvals"].get("pull-request")
        return bool(session and agreement and self.approved("result") and agreement["session"] == session
                    and agreement["fingerprint"] == self.fingerprint("result"))


def new_log(ticket: int, name: str, session: str, mode: str = "manual") -> Dict[str, Any]:
    return {"ticket": ticket, "name": name, "session": session, "mode": mode, "check_again": [], "changes_by_model": 0,
            "decisions": [], "steps": [], "phases": {}, "approvals": {},
            "open_change": None, "files_written": [], "retries": {}, "user_corrections": [], "tokens": []}


def new_session() -> str:
    return uuid.uuid4().hex[:12]


def repository_script() -> Any:
    """The two scripts need each other, so this one is loaded when it is used."""
    import repository
    return repository


def find_runs(repo: Path, ticket: int) -> List[str]:
    names = []
    for path in sorted((repo / SPEC_ROOT).glob("*/run.json")):
        if Run(repo, path.parent.name).log["ticket"] == ticket:
            names.append(path.parent.name)
    return names


def answer(step: str, skill: Optional[str], reason: str, **more: Any) -> Dict[str, Any]:
    return dict({"next": step, "skill": skill, "reason": reason}, **more)


def who_approves(run: Run) -> str:
    return "Ask the user." if run.log["mode"] == "manual" else "The mode is auto: the model approves it, or asks for a change."


def next_for_document(run: Run, subject: str) -> Optional[Dict[str, Any]]:
    """Return the next step for the spec or the plan, or None if it is approved."""
    if run.changed_outside(subject):
        return answer(f"confirm-{subject}", None, f"The approved {subject} was changed outside the run. Show what changed and "
                                                  "ask if the user keeps it. Then it is validated again.")
    verdict = None if run.repaired_since_check(subject) else run.verdict(subject)
    if verdict == "NO-GO" and not documents.report_findings(documents.read_text(run.folder / REPORTS[subject][0])):
        return answer(f"validate-{subject}", "skill-validate", "The last report has a check that was not done.")
    if verdict is None:
        return answer(f"validate-{subject}", "skill-validate", f"This version of the {subject} has no report.")
    if verdict == "NO-GO":
        return answer(f"write-{subject}", OWNERS[subject], f"This version of the {subject} is NO-GO. Use the findings.",
                      findings=(run.folder / REPORTS[subject][0]).relative_to(run.repo).as_posix())
    if not run.approved(subject):
        status = documents.read_status(run.text(subject))
        note = ' The file says "Approved", but run.json does not agree, so it does not count.' if status == "Approved" else ""
        return answer(f"approve-{subject}", None, f"The {subject} is GO, not approved yet. {who_approves(run)}{note}")
    return None


def next_for_result(run: Run, session: str) -> Dict[str, Any]:
    phases = run.open_phases()
    if phases:
        return answer("build", "skill-cook", f"Phase {phases[0]} is not built.", phase=phases[0])
    step = run.last_step("result", CHECKERS["result"])
    if (step is None or "result" in run.log["check_again"] or step["fingerprint"] != run.fingerprint("result")
            or run.repaired_since_check("result")):
        return answer("verify", "skill-verify", "This version of the result is not verified.")
    if step["result"] == "failed":
        return answer("repair", "skill-cook", "The verification of this version failed. Use its findings.")
    if not run.pull_request_agreed(session):
        return answer("approve-result", None, "The verification passed. This also needs the yes to the pull request. "
                                              + who_approves(run))
    return answer("open-pull-request", "skill-verify", "The yes to the pull request was given in this session.")


def next_step(run: Run, session: str, pull_request: Optional[str] = None,
              unknown: Optional[List[str]] = None) -> Dict[str, Any]:
    if pull_request:
        return answer("finished", None, "The pull request of this ticket exists.", pull_request=pull_request)
    exhausted = [check for check, count in run.log["retries"].items() if count > MAX_RETRIES]
    if exhausted:
        return answer("stop", None, f"The check of the {exhausted[0]} failed {MAX_RETRIES + 1} times. Say what was tried "
                                    "and ask the user.", check=exhausted[0])
    if not session or session != run.log["session"]:
        if not run.log["approvals"] and not unknown:
            return answer("continue-session", None, "This run started in another session, without approvals. Use continue. "
                                                    "The user does not have to agree.")
        found = {subject: details["date"] for subject, details in run.log["approvals"].items()}
        return answer("confirm-session", None, "This run started in another session. Show the approvals and the files "
                                               "with changes that are not committed. Ask the user to go on with them.",
                      approvals=found, uncommitted=unknown or [])
    if run.log["open_change"]:
        subject = run.log["open_change"]
        return answer(f"change-{subject}", OWNERS[subject], f"The user asked for a change of the {subject}.")
    if not run.path("spec").is_file() or not is_for_ticket(run, "spec"):
        return answer("write-spec", "skill-brainstorm", "There is no spec for this ticket.")
    waiting = next_for_document(run, "spec")
    if waiting:
        return waiting
    if not run.path("plan").is_file() or not is_for_ticket(run, "plan") or not plan_fits(run):
        return answer("write-plan", "skill-plan", "There is no plan for this version of the spec.")
    return next_for_document(run, "plan") or next_for_result(run, session)


def is_for_ticket(run: Run, subject: str) -> bool:
    issue = documents.read_field(run.text(subject), "Issue") or ""
    return re.findall(r"\d+", issue)[:1] == [str(run.log["ticket"])]


def plan_fits(run: Run) -> bool:
    return documents.read_fingerprint_field(run.text("plan"), "Spec fingerprint") == run.fingerprint("spec")


def find_open_run(repo: Path, ticket: int) -> Run:
    names = find_runs(repo, ticket)
    if not names:
        raise RunError(f"There is no run for ticket {ticket}. Use start.")
    if len(names) > 1:
        raise RunError(f"Several folders belong to ticket {ticket}: {', '.join(names)}. Ask the user which one.")
    return Run(repo, names[0])


def load_run(arguments: argparse.Namespace, check_session: bool = True) -> Run:
    run = find_open_run(Path(arguments.repo), arguments.ticket)
    if check_session and (not arguments.session or arguments.session != run.log["session"]):
        raise RunError("This session has not been confirmed by the user. Use next, then continue.")
    return run


def describe_run(log: Dict[str, Any], place: str) -> Dict[str, Any]:
    return {"ticket": log["ticket"], "name": log["name"], "place": place}


def run_list(arguments: argparse.Namespace) -> Dict[str, Any]:
    """List the runs that are not finished, in the files and on the branches."""
    repo = Path(arguments.repo)
    merged = repository_script().merged_runs(repo)
    found: Dict[int, Dict[str, Any]] = {}
    for path in sorted((repo / SPEC_ROOT).glob("*/run.json")):
        log = Run(repo, path.parent.name).log
        found[log["ticket"]] = describe_run(log, "this folder")
    for branch, log in repository_script().branch_runs(repo):
        found.setdefault(log["ticket"], describe_run(log, branch))
    return {"open_runs": [run for ticket, run in sorted(found.items()) if ticket not in merged]}


def read_mode(arguments: argparse.Namespace) -> str:
    return getattr(arguments, "mode", None) or "manual"


def run_start(arguments: argparse.Namespace) -> Dict[str, Any]:
    repo = Path(arguments.repo)
    names = find_runs(repo, arguments.ticket)
    if names:
        raise RunError(f"Ticket {arguments.ticket} already has a run: {names[0]}. Use next.")
    run = Run(repo, arguments.name)
    if run.log and repository_script().is_changed(repo, run.log_path.relative_to(repo).as_posix()):
        raise RunError(f"{run.log_path} holds the run of ticket {run.log['ticket']} and is not committed. Ask the user.")
    run.log = new_log(arguments.ticket, arguments.name, new_session(), read_mode(arguments))
    found = [run.path("spec"), run.path("plan")]
    run.log["files_written"] += [path.relative_to(repo).as_posix() for path in [run.log_path] + found
                                 if path == run.log_path or path.is_file()]
    run.save()
    return {"session": run.log["session"], "folder": run.folder.relative_to(repo).as_posix()}


def drop_approvals(run: Run) -> None:
    """In auto nobody confirms what an earlier session approved, so it is checked again. Built phases stay."""
    changed = run.unrecorded_changes()
    changed += [f"{subject}.md" for subject in run.log["approvals"] if subject in REPORTS and run.changed_outside(subject)]
    if changed:
        raise RunError(f"Changed outside the run: {', '.join(changed)}. Auto stops here. Show the changes to the user, who can "
                       "go on in manual.")
    run.log["approvals"] = {}
    run.log["check_again"] = list(SUBJECTS)


def run_mode(arguments: argparse.Namespace) -> Dict[str, Any]:
    """Show the mode, or set it after the user named it."""
    run = load_run(arguments)
    if arguments.set is None or arguments.set == run.log["mode"]:
        return {"mode": run.log["mode"]}
    run.log["mode"] = arguments.set
    result = {"mode": arguments.set}
    if arguments.set == "manual":
        run.log["approvals"].pop("pull-request", None)
        if run.approved_by_model():
            run.log["session"] = new_session()
            result["next"] = "confirm-session"
    run.save()
    return result


def run_continue(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments, check_session=False)
    run.log["mode"] = read_mode(arguments)
    if run.log["mode"] == "auto":
        drop_approvals(run)
    run.log["session"] = new_session()
    run.log["approvals"].pop("pull-request", None)
    run.save()
    return {"session": run.log["session"], "folder": run.folder.relative_to(run.repo).as_posix()}


def run_next(arguments: argparse.Namespace) -> Dict[str, Any]:
    repo = Path(arguments.repo)
    if not find_runs(repo, arguments.ticket):
        branches = repository_script().find_ticket_branches(repo, arguments.ticket)
        if branches:
            return answer("switch-branch", None, "The run of this ticket is on another branch. Ask the user before "
                                                 "switching to it.", branches=branches)
        return answer("write-spec", "skill-brainstorm", "There is no run for this ticket.")
    run = load_run(arguments, check_session=False)
    pull_request = None
    if "pull-request" in run.log["approvals"]:
        try:
            pull_request = repository_script().find_pull_request(run)
        except documents.DocumentError as error:
            if repository_script().is_pushed(repo) or run.pull_request_agreed(arguments.session):
                return answer("not-checked", None, f"Ready, pull request not checked. {error}")
    mode = run.log["mode"] if arguments.session == run.log["session"] else "manual"
    return dict(next_step(run, arguments.session, pull_request, run.unrecorded_changes()), mode=mode)


def derive_result(run: Run, skill: str, subject: str, stated: Optional[str]) -> str:
    """The verdict of a report comes from the report, not from the caller."""
    if skill != "skill-validate":
        if stated is None:
            raise RunError("Say if the step passed: --result passed or --result failed.")
        return stated
    verdict = run.verdict(subject)
    if verdict is None:
        raise RunError(f"There is no report for this version of the {subject}. Run documents.py report first.")
    return "passed" if verdict == "GO" else "failed"


def check_step(run: Run, skill: str, subject: str, result: str) -> None:
    if skill not in (OWNERS[subject], CHECKERS[subject]):
        raise RunError(f"{skill} does not work on the {subject}.")
    if skill == OWNERS[subject] and result == "passed" and subject != "result":
        approval = run.log["approvals"].get(subject)
        if run.log["mode"] == "auto" and approval and approval["fingerprint"] != run.fingerprint(subject):
            raise RunError(f"The {subject} is approved. Use change --by model before you change it.")
        text = run.text(subject)
        problems = (documents.check_spec(text) if subject == "spec" else documents.check_plan(text, run.text("spec")))
        if problems:
            raise RunError(f"The {subject} is not complete:\n- " + "\n- ".join(problems))
        if not is_for_ticket(run, subject):
            raise RunError(f"The Issue line of the {subject} does not name ticket {run.log['ticket']}.")
    if skill == "skill-verify" and result == "passed":
        check_all_evals(run)
    if subject == "result" and run.open_phases():
        raise RunError(f"Not built yet: {', '.join(run.open_phases())}.")


def check_all_evals(run: Run) -> None:
    spec = run.text("spec")
    files = documents.find_eval_files(run.repo, documents.result_paths(spec))
    wanted = [row["ID"] for row in documents.spec_evals(spec)]
    problems = [documents.check_evals(files, wanted, "after", tool) for tool in documents.TOOLS]
    if all(problems):
        raise RunError("The evals do not pass:\n- " + "\n- ".join(min(problems, key=len)))


def clear_phase_counts(run: Run) -> None:
    for check in [item for item in run.log["retries"] if item not in SUBJECTS]:
        del run.log["retries"][check]


def run_step(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    skill, subject = arguments.skill, arguments.subject
    if skill == CHECKERS[subject] and subject in run.log["check_again"]:
        run.log["check_again"].remove(subject)
    result = derive_result(run, skill, subject, arguments.result)
    check_step(run, skill, subject, result)
    run.log["steps"].append({"skill": skill, "subject": subject, "result": result,
                             "fingerprint": run.fingerprint(subject), "date": date.today().isoformat()})
    if skill == CHECKERS[subject]:
        count = run.log["retries"].get(subject, 0)
        run.log["retries"][subject] = 0 if result == "passed" else count + 1
    if skill == OWNERS[subject] and result == "passed" and run.log["open_change"] == subject:
        run.log["open_change"] = None
    if subject == "result" and result == "passed":
        clear_phase_counts(run)
    run.save()
    return {"recorded": result, "failures": run.log["retries"].get(subject, 0)}


def read_approver(run: Run, arguments: argparse.Namespace) -> str:
    approver = getattr(arguments, "by", None)
    if run.log["mode"] == "auto" and approver is None:
        raise RunError("The mode is auto. Say who approves: --by model or --by user.")
    if run.log["mode"] == "manual" and approver == "model":
        raise RunError("The mode is manual, so only the user approves. Ask the user.")
    return approver or "user"


def run_approve(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    wanted = {"spec": "approve-spec", "plan": "approve-plan", "result": "approve-result"}[arguments.subject]
    step = next_step(run, arguments.session)
    if step["next"] != wanted:
        raise RunError(f"The {arguments.subject} cannot be approved now. Next step: {step['next']}. {step['reason']}")
    details = {"fingerprint": run.fingerprint(arguments.subject), "date": date.today().isoformat(), "session": arguments.session,
               "by": read_approver(run, arguments)}
    for later in SUBJECTS[SUBJECTS.index(arguments.subject):] + ["pull-request"]:
        run.log["approvals"].pop(later, None)
    run.log["approvals"][arguments.subject] = details
    if arguments.subject == "result":
        run.log["approvals"]["pull-request"] = dict(details, by="user", files=run.files_fingerprint())
    else:
        path = run.path(arguments.subject)
        text = re.sub(r"^- \*\*Status:\*\*.*$", "- **Status:** Approved", run.text(arguments.subject), count=1, flags=re.MULTILINE)
        path.write_text(text, encoding="utf-8")
    run.save()
    return {"approved": arguments.subject}


def count_change_by_model(run: Run, subject: str) -> None:
    if run.log["mode"] != "auto":
        raise RunError("The mode is manual, so only the user asks for a change.")
    if subject == "result" or subject not in run.log["approvals"]:
        return
    if run.log["changes_by_model"] >= MAX_CHANGES_BY_MODEL:
        raise RunError(f"The model already changed an approved spec or plan {MAX_CHANGES_BY_MODEL} times. Stop and report. After "
                       "the user said how to go on: reset --check changes.")
    run.log["changes_by_model"] += 1


def run_change(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    subject = arguments.subject
    by_model = getattr(arguments, "by", None) == "model"
    if by_model:
        count_change_by_model(run, subject)
    for later in SUBJECTS[SUBJECTS.index(subject):] + ["pull-request"]:
        run.log["approvals"].pop(later, None)
    run.log["open_change"] = subject
    if not by_model:
        run.log["user_corrections"].append({"subject": subject, "date": date.today().isoformat()})
    run.save()
    return {"next": f"change-{subject}", "skill": OWNERS[subject]}


def run_phase(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    if not (run.approved("spec") and run.approved("plan")):
        raise RunError("The plan is not approved for this version of the spec.")
    rows = {row["ID"]: row for row in documents.build_phases(run.text("plan"))}
    if arguments.id not in rows:
        raise RunError(f"{arguments.id} is not a phase to build in the plan.")
    wanted = documents.find_ids(rows[arguments.id]["Evals"], "E")
    files = documents.find_eval_files(run.repo, documents.result_paths(run.text("spec")))
    problems = []
    for stage in ("before", "after"):
        problems += documents.check_evals(files, wanted, stage, arguments.tool)
    if problems:
        raise RunError(f"{arguments.id} is not done:\n- " + "\n- ".join(problems))
    run.log["phases"][arguments.id] = {"plan": run.fingerprint("plan"), "evals": wanted, "tool": arguments.tool,
                                       "date": date.today().isoformat()}
    run.log["retries"].pop(arguments.id, None)
    run.save()
    return {"built": arguments.id, "left": run.open_phases()}


def run_retry(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    run.log["retries"][arguments.check] = run.log["retries"].get(arguments.check, 0) + 1
    run.save()
    count = run.log["retries"][arguments.check]
    return {"check": arguments.check, "failures": count, "may_try_again": count <= MAX_RETRIES}


def run_reset(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    if arguments.check == "changes":
        run.log["changes_by_model"] = 0
    run.log["retries"].pop(arguments.check, None)
    run.save()
    return {"reset": arguments.check}


def run_decide(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    if run.log["mode"] != "auto":
        raise RunError("The mode is manual, so the user decides.")
    decision = {name: getattr(arguments, name).strip().rstrip(".") for name in ("point", "choice", "reason")}
    for name, text in decision.items():
        if not text or len(text.splitlines()) > 1 or len(text) > MAX_DECISION_LENGTH:
            raise RunError(f"The {name} must be one line with at most {MAX_DECISION_LENGTH} characters.")
    run.log["decisions"].append(decision)
    run.save()
    return {"decisions": len(run.log["decisions"])}


def decision_lines(run: Run) -> List[str]:
    return [f"- **{item['point']}:** {item['choice']}. {item['reason']}." for item in run.log["decisions"]]


def run_decisions(arguments: argparse.Namespace) -> Dict[str, Any]:
    return {"for_the_pull_request": decision_lines(load_run(arguments))}


def run_tokens(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    run.log["tokens"].append({"step": arguments.step, "tokens": arguments.count or "not measured"})
    run.save()
    known = [item["tokens"] for item in run.log["tokens"] if isinstance(item["tokens"], int)]
    return {"total": sum(known), "not_measured": len(run.log["tokens"]) - len(known)}


def add_command(commands: Any, name: str, function: Any, text: str, session: bool = True) -> argparse.ArgumentParser:
    command = commands.add_parser(name, help=text)
    command.add_argument("--ticket", type=int, required=True)
    command.add_argument("--repo", default=".")
    if session:
        command.add_argument("--session", required=True, help="the ID from start or continue")
    command.set_defaults(run=function)
    return command


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Keep the log of a run and name the next step.")
    commands = parser.add_subparsers(dest="command", required=True)
    start = add_command(commands, "start", run_start, "start a run for a ticket", False)
    start.add_argument("--name", required=True)
    going_on = add_command(commands, "continue", run_continue,
                           "go on in a new session. If there are approvals, only after the user said yes or named auto", False)
    for command in (start, going_on):
        command.add_argument("--mode", choices=MODES, help="auto only if the user named it in this chat")
    add_command(commands, "mode", run_mode, "show the mode, or set it after the user named it").add_argument("--set", choices=MODES)
    listing = commands.add_parser("runs", help="list the runs that are not finished")
    listing.add_argument("--repo", default=".")
    listing.set_defaults(run=run_list)
    following = add_command(commands, "next", run_next, "name the next step", False)
    following.add_argument("--session", default="", help="the ID from start or continue, if there is one")
    step = add_command(commands, "step", run_step, "record a finished step")
    step.add_argument("--skill", choices=sorted(set(OWNERS.values()) | set(CHECKERS.values())), required=True)
    step.add_argument("--subject", choices=SUBJECTS, required=True)
    step.add_argument("--result", choices=["passed", "failed"])
    approve = add_command(commands, "approve", run_approve, "record a clear yes of the user, or in auto the decision of the model")
    change = add_command(commands, "change", run_change, "record that the user, or in auto the model, wants a change")
    for command in (approve, change):
        command.add_argument("--by", choices=["user", "model"], help="needed for approve in auto. In manual it is the user")
        command.add_argument("--subject", choices=SUBJECTS, required=True)
    phase = add_command(commands, "phase", run_phase, "record a phase as built")
    phase.add_argument("--id", required=True)
    phase.add_argument("--tool", choices=documents.TOOLS, required=True)
    for name, function, text in (("retry", run_retry, "count a failed check"),
                                 ("reset", run_reset, "set a count to 0, only after the user said how to go on")):
        add_command(commands, name, function, text).add_argument("--check", required=True)
    decide = add_command(commands, "decide", run_decide, "store a decision of the model in auto, without private data")
    for name in ("point", "choice", "reason"):
        decide.add_argument(f"--{name}", required=True)
    add_command(commands, "decisions", run_decisions, "print the decisions for the pull request")
    tokens = add_command(commands, "tokens", run_tokens, "record the tokens of a step")
    tokens.add_argument("--step", required=True)
    tokens.add_argument("--count", type=int, help="as reported by the tool. Leave it out if it is not known.")
    return parser


def main() -> int:
    documents.use_utf8()
    arguments = create_parser().parse_args()
    try:
        arguments.repo = repository_script().find_root(Path(arguments.repo))
        print(json.dumps(arguments.run(arguments), indent=2))
        return 0
    except (documents.DocumentError, OSError, UnicodeDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
