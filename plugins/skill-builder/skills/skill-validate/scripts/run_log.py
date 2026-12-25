#!/usr/bin/env python3
"""Keep docs/specs/<name>/run.json and name the next step of a run.

Usage: python3 run_log.py <command> --help
"""
import argparse
import json
import re
import sys
import uuid
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional

import documents

MAX_RETRIES = 2
SPEC_ROOT = Path("docs") / "specs"
SUBJECTS = ["spec", "plan", "result"]
OWNERS = {"spec": "skill-brainstorm", "plan": "skill-plan", "result": "skill-code"}
CHECKERS = {"spec": "skill-validate", "plan": "skill-validate", "result": "skill-verify"}
REPORTS = {"spec": ("validation.md", "validation", "Spec fingerprint"),
           "plan": ("plan-validation.md", "plan-validation", "Plan fingerprint")}
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class RunError(Exception):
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
            valid = isinstance(log, dict) and set(new_log(0, "", "")) <= set(log)
        except ValueError:
            valid = False
        if not valid:
            raise RunError(f"{self.log_path} is damaged. Restore it with Git, or ask the user.")
        return log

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
        """Return the verdict for this version of the file, or None if there is none."""
        name, kind, field = REPORTS[subject]
        if not (self.folder / name).is_file():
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

    def last_step(self, subject: str) -> Optional[Dict[str, Any]]:
        steps = [step for step in self.log["steps"] if step["subject"] == subject and step["skill"] == CHECKERS[subject]]
        return steps[-1] if steps else None

    def open_phases(self) -> List[str]:
        phases = [row["ID"] for row in documents.build_phases(self.text("plan"))]
        plan = self.fingerprint("plan")
        return [item for item in phases if self.log["phases"].get(item, {}).get("plan") != plan]

    def pull_request_agreed(self, session: str) -> bool:
        agreement = self.log["approvals"].get("pull-request")
        return bool(agreement and self.approved("result") and agreement["session"] == session
                    and agreement["fingerprint"] == self.fingerprint("result"))


def new_log(ticket: int, name: str, session: str) -> Dict[str, Any]:
    return {"ticket": ticket, "name": name, "session": session, "steps": [], "phases": {}, "approvals": {},
            "open_change": None, "files_written": [], "retries": {}, "user_corrections": [], "tokens": []}


def new_session() -> str:
    return uuid.uuid4().hex[:12]


def find_runs(repo: Path, ticket: int) -> List[str]:
    names = []
    for path in sorted((repo / SPEC_ROOT).glob("*/run.json")):
        if Run(repo, path.parent.name).log["ticket"] == ticket:
            names.append(path.parent.name)
    return names


def answer(step: str, skill: Optional[str], reason: str, **more: Any) -> Dict[str, Any]:
    return dict({"next": step, "skill": skill, "reason": reason}, **more)


def next_for_document(run: Run, subject: str) -> Optional[Dict[str, Any]]:
    """Return the next step for the spec or the plan, or None if it is approved."""
    verdict = run.verdict(subject)
    if verdict is None:
        return answer(f"validate-{subject}", "skill-validate", f"This version of the {subject} has no report.")
    if verdict == "NO-GO":
        return answer(f"write-{subject}", OWNERS[subject], f"This version of the {subject} is NO-GO. Use the findings.",
                      findings=(run.folder / REPORTS[subject][0]).relative_to(run.repo).as_posix())
    if not run.approved(subject):
        status = documents.read_status(run.text(subject))
        note = ' The file says "Approved", but run.json does not agree, so it does not count.' if status == "Approved" else ""
        return answer(f"approve-{subject}", None, f"The {subject} is GO, not approved yet. Ask the user.{note}")
    return None


def next_for_result(run: Run, session: str) -> Dict[str, Any]:
    phases = run.open_phases()
    if phases:
        return answer("build", "skill-code", f"Phase {phases[0]} is not built.", phase=phases[0])
    step = run.last_step("result")
    if step is None or step["fingerprint"] != run.fingerprint("result"):
        return answer("verify", "skill-verify", "This version of the result is not verified.")
    if step["result"] == "failed":
        return answer("repair", "skill-code", "The verification of this version failed. Use its findings.")
    if not run.pull_request_agreed(session):
        return answer("approve-result", None, "The verification passed. Ask the user to accept the result and to agree "
                                              "to the pull request.")
    return answer("open-pull-request", "skill-verify", "The user agreed in this session.")


def next_step(run: Run, session: str, pull_request: Optional[str] = None) -> Dict[str, Any]:
    if pull_request:
        return answer("finished", None, "The pull request of this ticket exists.", pull_request=pull_request)
    exhausted = [check for check, count in run.log["retries"].items() if count > MAX_RETRIES]
    if exhausted:
        return answer("stop", None, f"The check of the {exhausted[0]} failed {MAX_RETRIES + 1} times. Say what was tried "
                                    "and ask the user.", check=exhausted[0])
    if session != run.log["session"]:
        if not run.log["approvals"]:
            return answer("continue-session", None, "This run started in another session, without approvals. Use continue. "
                                                    "The user does not have to agree.")
        found = {subject: details["date"] for subject, details in run.log["approvals"].items()}
        return answer("confirm-session", None, "This run started in another session. Show the approvals and ask the user "
                                               "to go on.", approvals=found)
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
    if check_session and arguments.session != run.log["session"]:
        raise RunError("This session has not been confirmed by the user. Use next, then continue.")
    return run


def run_start(arguments: argparse.Namespace) -> Dict[str, Any]:
    repo = Path(arguments.repo)
    names = find_runs(repo, arguments.ticket)
    if names:
        raise RunError(f"Ticket {arguments.ticket} already has a run: {names[0]}. Use next.")
    run = Run(repo, arguments.name)
    run.log = new_log(arguments.ticket, arguments.name, new_session())
    run.log["files_written"].append(run.log_path.relative_to(repo).as_posix())
    run.save()
    return {"session": run.log["session"], "folder": run.folder.relative_to(repo).as_posix()}


def run_continue(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments, check_session=False)
    run.log["session"] = new_session()
    run.log["approvals"].pop("pull-request", None)
    run.save()
    return {"session": run.log["session"], "folder": run.folder.relative_to(run.repo).as_posix()}


def run_next(arguments: argparse.Namespace) -> Dict[str, Any]:
    repo = Path(arguments.repo)
    if not find_runs(repo, arguments.ticket):
        import repository
        branches = repository.find_ticket_branches(repo, arguments.ticket)
        if branches:
            return answer("switch-branch", None, "The run of this ticket is on another branch. Ask the user before "
                                                 "switching to it.", branches=branches)
        return answer("write-spec", "skill-brainstorm", "There is no run for this ticket.")
    run = load_run(arguments, check_session=False)
    pull_request = None
    if "pull-request" in run.log["approvals"]:
        import repository
        pull_request = repository.find_pull_request(repo, arguments.ticket)
    return next_step(run, arguments.session, pull_request)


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
        text = run.text(subject)
        problems = (documents.check_spec(text) if subject == "spec" else documents.check_plan(text, run.text("spec")))
        if problems:
            raise RunError(f"The {subject} is not complete:\n- " + "\n- ".join(problems))
        if not is_for_ticket(run, subject):
            raise RunError(f"The Issue line of the {subject} does not name ticket {run.log['ticket']}.")
    if subject == "result" and run.open_phases():
        raise RunError(f"Not built yet: {', '.join(run.open_phases())}.")


def run_step(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    skill, subject = arguments.skill, arguments.subject
    result = derive_result(run, skill, subject, arguments.result)
    check_step(run, skill, subject, result)
    run.log["steps"].append({"skill": skill, "subject": subject, "result": result,
                             "fingerprint": run.fingerprint(subject), "date": date.today().isoformat()})
    if skill == CHECKERS[subject]:
        count = run.log["retries"].get(subject, 0)
        run.log["retries"][subject] = 0 if result == "passed" else count + 1
    if skill == OWNERS[subject] and result == "passed" and run.log["open_change"] == subject:
        run.log["open_change"] = None
    run.save()
    return {"recorded": result, "failures": run.log["retries"].get(subject, 0)}


def run_approve(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    wanted = {"spec": "approve-spec", "plan": "approve-plan", "result": "approve-result"}[arguments.subject]
    step = next_step(run, arguments.session)
    if step["next"] != wanted:
        raise RunError(f"The {arguments.subject} cannot be approved now. Next step: {step['next']}. {step['reason']}")
    details = {"fingerprint": run.fingerprint(arguments.subject), "date": date.today().isoformat(), "session": arguments.session}
    run.log["approvals"][arguments.subject] = details
    if arguments.subject == "result":
        run.log["approvals"]["pull-request"] = dict(details)
    else:
        path = run.path(arguments.subject)
        text = re.sub(r"^- \*\*Status:\*\*.*$", "- **Status:** Approved", run.text(arguments.subject), count=1, flags=re.MULTILINE)
        path.write_text(text, encoding="utf-8")
    run.save()
    return {"approved": arguments.subject}


def run_change(arguments: argparse.Namespace) -> Dict[str, Any]:
    run = load_run(arguments)
    subject = arguments.subject
    for later in SUBJECTS[SUBJECTS.index(subject):] + ["pull-request"]:
        run.log["approvals"].pop(later, None)
    run.log["open_change"] = subject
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
    run.log["retries"].pop(arguments.check, None)
    run.save()
    return {"reset": arguments.check}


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
    add_command(commands, "start", run_start, "start a run for a ticket", False).add_argument("--name", required=True)
    add_command(commands, "continue", run_continue, "go on in a new session. If there are approvals, only after the user said yes", False)
    following = add_command(commands, "next", run_next, "name the next step", False)
    following.add_argument("--session", default="", help="the ID from start or continue, if there is one")
    step = add_command(commands, "step", run_step, "record a finished step")
    step.add_argument("--skill", choices=sorted(set(OWNERS.values()) | set(CHECKERS.values())), required=True)
    step.add_argument("--subject", choices=SUBJECTS, required=True)
    step.add_argument("--result", choices=["passed", "failed"])
    for name, function, text in (("approve", run_approve, "record a clear yes of the user"),
                                 ("change", run_change, "record that the user wants a change")):
        add_command(commands, name, function, text).add_argument("--subject", choices=SUBJECTS, required=True)
    phase = add_command(commands, "phase", run_phase, "record a phase as built")
    phase.add_argument("--id", required=True)
    phase.add_argument("--tool", choices=["Claude", "Cursor"], required=True)
    for name, function, text in (("retry", run_retry, "count a failed check"),
                                 ("reset", run_reset, "set a count to 0, only after the user said how to go on")):
        add_command(commands, name, function, text).add_argument("--check", required=True)
    tokens = add_command(commands, "tokens", run_tokens, "record the tokens of a step")
    tokens.add_argument("--step", required=True)
    tokens.add_argument("--count", type=int, help="as reported by the tool. Leave it out if it is not known.")
    return parser


def main() -> int:
    arguments = create_parser().parse_args()
    try:
        print(json.dumps(arguments.run(arguments), indent=2))
        return 0
    except (RunError, documents.DocumentError, OSError, UnicodeDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
