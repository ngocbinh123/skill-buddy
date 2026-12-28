"""Tests for request_cost.py. Every log is made up."""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.append(str(Path(__file__).resolve().parent.parent / "skills" / "estimate-story-point" / "scripts"))

import request_cost  # noqa: E402

START = datetime(2026, 1, 15, 10, 0, 0, tzinfo=timezone.utc)
CHAT = "0a1b2c3d-example"
READ = 'python3 "/home/user/skills/estimate-story-point/scripts/story_points.py" read 12'
SET = "python3 /home/user/skills/estimate-story-point/scripts/story_points.py set 12 3"


def at(seconds):
    return (START + timedelta(seconds=seconds)).isoformat().replace("+00:00", "Z")


def user(seconds, content="private words of the user", **more):
    return dict({"type": "user", "timestamp": at(seconds), "message": {"role": "user", "content": content}}, **more)


def tool_result(seconds, call="", failed=False):
    return user(seconds, [{"type": "tool_result", "tool_use_id": call, "is_error": failed, "content": "private result"}])


def skill_text(seconds):
    return user(seconds, [{"type": "text", "text": "the text of the skill"}], isMeta=True)


def answer(seconds, name, tokens_out, command=None, tokens_in=(2, 100, 1000)):
    part = {"type": "tool_use", "id": f"call-{name}", "name": "Bash", "input": {"command": command}} if command else {"type": "text", "text": "private answer"}
    usage = dict(zip(("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"), tokens_in), output_tokens=tokens_out)
    return {"type": "assistant", "timestamp": at(seconds), "message": {"id": name, "content": [part], "usage": usage}}


ONE_REQUEST = [user(0), skill_text(0), answer(2, "a", 50, READ), tool_result(3), answer(6, "b", 30, SET)]
TWO_REQUESTS = [user(0), skill_text(0), answer(2, "a", 50, READ), tool_result(3), answer(6, "b", 30),
                user(100), answer(105, "why", 900),
                user(706), answer(708, "c", 20, SET)]


class RequestCostTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, entries, chat=CHAT, project="a-project"):
        path = self.folder / "projects" / project / f"{chat}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(entry if isinstance(entry, str) else json.dumps(entry) + "\n" for entry in entries), encoding="utf-8")
        return path

    def cost(self, now, ticket=12, **variables):
        given = dict({"CLAUDE_CONFIG_DIR": str(self.folder), "CLAUDE_CODE_SESSION_ID": CHAT}, **variables)
        with mock.patch.dict(os.environ, {name: value for name, value in given.items() if value is not None}, clear=True):
            return request_cost.read_cost(ticket, START + timedelta(seconds=now))

    def test_one_request(self):
        self.write([{"type": "mode", "mode": "x"}, user(-900), answer(-890, "old", 7000)] + ONE_REQUEST)
        self.assertEqual(self.cost(9), {"tokens_in": 2204, "tokens_out": 80, "seconds": 9})

    def test_two_requests_without_the_wait_and_the_why(self):
        self.write(TWO_REQUESTS)
        self.assertEqual(self.cost(710), {"tokens_in": 3306, "tokens_out": 100, "seconds": 10})

    def test_a_skill_that_is_started_in_other_words(self):
        self.write([user(0), answer(2, "start", 40, ""), tool_result(2), skill_text(2)] + ONE_REQUEST[2:])
        self.assertEqual(self.cost(9), {"tokens_in": 2204 + 1102, "tokens_out": 120, "seconds": 9})

    def test_an_answer_in_several_lines_counts_once(self):
        self.write(ONE_REQUEST[:3] + [answer(2, "a", 50)] + ONE_REQUEST[3:])
        self.assertEqual(self.cost(9)["tokens_out"], 80)

    def test_answers_of_another_agent_do_not_start_a_request(self):
        self.write(ONE_REQUEST[:4] + [user(4, isSidechain=True)] + ONE_REQUEST[4:])
        self.assertEqual(self.cost(9)["seconds"], 9)

    def test_a_summary_of_the_chat_does_not_start_a_request(self):
        self.write(ONE_REQUEST[:4] + [user(4, isCompactSummary=True, isMeta=False)] + ONE_REQUEST[4:])
        self.assertEqual(self.cost(9), {"tokens_in": 2204, "tokens_out": 80, "seconds": 9})

    def test_the_last_read_of_this_ticket_counts(self):
        other = [user(50), answer(52, "x", 5, READ.replace("12", "120"))]
        self.write(ONE_REQUEST[:3] + other + [user(700), answer(702, "c", 20, SET)])
        self.assertEqual(self.cost(705), {"tokens_in": 2204, "tokens_out": 70, "seconds": 7})

    def test_an_estimate_that_was_reported_already_does_not_count_again(self):
        change = [user(500), answer(503, "c", 20, SET)]
        self.write(ONE_REQUEST + [tool_result(7, "call-b")] + change)
        self.assertEqual(self.cost(504), {"tokens_in": 1102, "tokens_out": 20, "seconds": 4})
        self.write(TWO_REQUESTS + [tool_result(709, "call-c"), user(900), answer(903, "d", 25, SET)])
        self.assertEqual(self.cost(905), {"tokens_in": 1102, "tokens_out": 25, "seconds": 5})

    def test_an_estimate_whose_label_was_not_set_still_counts(self):
        again = [user(500), answer(503, "c", 20, SET)]
        for ending in ([tool_result(7, "call-b", failed=True)], []):
            self.write(ONE_REQUEST + ending + again)
            self.assertEqual(self.cost(504), {"tokens_in": 3306, "tokens_out": 100, "seconds": 10})

    def test_an_estimate_that_the_user_gave_up_does_not_count(self):
        given_up = [user(-4000), answer(-3990, "old", 7000, READ)]
        self.write(given_up + ONE_REQUEST)
        self.assertEqual(self.cost(9), {"tokens_in": 2204, "tokens_out": 80, "seconds": 9})
        self.write(given_up + TWO_REQUESTS)
        self.assertEqual(self.cost(710), {"tokens_in": 3306, "tokens_out": 100, "seconds": 10})

    def test_a_new_estimate_after_a_reported_one(self):
        again = [user(500), answer(502, "x", 5, READ), user(600), answer(601, "y", 6, SET)]
        self.write(ONE_REQUEST + [tool_result(7, "call-b")] + again)
        self.assertEqual(self.cost(603), {"tokens_in": 2204, "tokens_out": 11, "seconds": 5})

    def test_a_label_of_another_ticket_in_between_changes_nothing(self):
        other = [user(50), answer(52, "x", 5, SET.replace("set 12", "set 120"))]
        self.write(ONE_REQUEST[:3] + other + [user(700), answer(702, "c", 20, SET)])
        self.assertEqual(self.cost(705)["tokens_out"], 70)

    def test_every_way_to_name_the_ticket(self):
        for name in ("12", "'#12'", '"#12"', "https://github.com/example/notes/issues/12", '"https://github.com/example/notes/issues/12#top"'):
            self.write([user(0), answer(2, "a", 50, READ.replace("read 12", f"read {name}")), answer(6, "b", 30, SET)])
            self.assertIsNotNone(self.cost(9), name)

    def test_not_measured_without_the_log_of_this_chat(self):
        self.write(ONE_REQUEST, chat="another-chat")
        self.assertIsNone(self.cost(9))
        path = self.write(ONE_REQUEST)
        for name in (None, "", "*", "../another-chat", "another chat"):
            self.assertIsNone(self.cost(9, CLAUDE_CODE_SESSION_ID=name, CLAUDE_CODE_REMOTE_SESSION_ID=CHAT), name)
        self.write(ONE_REQUEST, project="another-project")
        self.assertIsNone(self.cost(9))
        path.unlink()
        self.assertIsNotNone(self.cost(9))

    def test_a_newer_log_of_another_chat_is_not_used(self):
        self.write(ONE_REQUEST)
        newer = self.write([user(0), answer(1, "z", 9999, READ), answer(2, "y", 9999, SET)], chat="another-chat")
        os.utime(newer, (4e9, 4e9))
        self.assertEqual(self.cost(9)["tokens_out"], 80)

    def test_not_measured_without_the_requests(self):
        for entries in ([], [user(0)], ONE_REQUEST[:4], [user(0), answer(2, "b", 30, SET)], ONE_REQUEST + [user(20)], ONE_REQUEST[1:]):
            self.write(entries)
            self.assertIsNone(self.cost(9))

    def test_not_measured_if_the_log_is_broken(self):
        no_usage = answer(6, "b", 30, SET)
        del no_usage["message"]["usage"]
        for entries in (ONE_REQUEST + ["{broken"], ONE_REQUEST[:4] + [no_usage], ["[]\n"] + ONE_REQUEST, ["1\n"] + ONE_REQUEST,
                        [dict(user(0), timestamp="yesterday")] + ONE_REQUEST[1:], [dict(user(0), message=None)] + ONE_REQUEST[1:]):
            self.write(entries)
            self.assertIsNone(self.cost(9))
        self.write(ONE_REQUEST)
        self.assertIsNone(self.cost(-5))
        self.write([]).write_bytes(b"\xff\xfe\x00")
        self.assertIsNone(self.cost(9))

    def test_the_log_stays_as_it_is(self):
        path = self.write(TWO_REQUESTS)
        before = path.read_bytes()
        self.assertEqual(set(self.cost(710)), {"tokens_in", "tokens_out", "seconds"})
        self.assertEqual((path.read_bytes(), len(list(self.folder.rglob("*.*")))), (before, 1))


if __name__ == "__main__":
    unittest.main()
