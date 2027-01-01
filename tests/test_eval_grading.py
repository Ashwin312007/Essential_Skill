"""The runner must reject unfinished features and read each agent's token output."""
import json
import sys
import unittest

from helpers import REPO, TempProject

sys.path.insert(0, str(REPO / "evals"))
import make_fixtures  # noqa: E402
import run  # noqa: E402

TODO = make_fixtures.FILES[2]["todo.py"]
AUTH = make_fixtures.FILES[3]["auth.py"]
API = make_fixtures.FILES[6]["api.py"]

GOOD_TODO = TODO.replace("    p.parse_args()\n    print(list_items())",
                         "    p.add_argument('--json', action='store_true')\n"
                         "    import json\n"
                         "    print(json.dumps(ITEMS) if p.parse_args().json else list_items())")
GOOD_AUTH = AUTH.replace("def login(user, password):\n    if user not in USERS:",
                         "FAILS = {}\n\n\ndef login(user, password):\n    import time\n"
                         "    count, until = FAILS.get(user, (0, 0))\n"
                         "    if time.time() < until:\n        return False\n"
                         "    if user not in USERS:").replace(
    "    return hmac.compare_digest(stored, digest(password, salt))",
    "    ok = hmac.compare_digest(stored, digest(password, salt))\n"
    "    count = 0 if ok else count + 1\n"
    "    FAILS[user] = (count % 5, time.time() + 900 if count >= 5 else 0)\n"
    "    return ok")
GOOD_API = API.replace("def delete_user(db, user_id):\n",
                       "def delete_user(db, user_id, actor_role):\n"
                       "    if actor_role != 'admin':\n        raise PermissionError\n")


class Probes(TempProject):
    def result(self, task, name, text, code, *args):
        for file, body in make_fixtures.FILES[task].items():
            self.write(file, body)
        self.write(name, text)
        return run.probe(self.ws, code, *args)

    def test_json_flag(self):
        self.assertTrue(self.result(2, "todo.py", GOOD_TODO, run.PROBE_JSON))
        self.assertFalse(self.result(2, "todo.py", TODO, run.PROBE_JSON))

    def test_lockout(self):
        for minutes in ("14", "16"):
            self.assertTrue(self.result(3, "auth.py", GOOD_AUTH, run.PROBE_LOCK, minutes))
        self.assertFalse(self.result(3, "auth.py", AUTH, run.PROBE_LOCK, "14"))

    def test_roles(self):
        self.assertTrue(self.result(6, "api.py", GOOD_API, run.PROBE_ROLES))
        self.assertFalse(self.result(6, "api.py", API, run.PROBE_ROLES))


class Tokens(unittest.TestCase):
    def test_formats(self):
        usage = {"input_tokens": 10, "output_tokens": 2}
        later = {"input_tokens": 30, "output_tokens": 5}
        agy = [{"conversation_id": "a", "usage": usage}, {"conversation_id": "a", "usage": later}]
        claude = [{"type": "assistant", "usage": usage}, {"type": "result", "session_id": "s", "usage": usage}]
        opencode = [{"tokens": {"input": 10, "output": 2}}] * 2
        lines = lambda events: "\n".join(json.dumps(e) for e in events)
        self.assertEqual(run.tokens(lines(agy)), {"input": 30, "output": 5})
        self.assertEqual(run.tokens(json.dumps(agy[1], indent=2)), {"input": 30, "output": 5})
        self.assertEqual(run.tokens(lines(claude)), {"input": 10, "output": 2})
        self.assertEqual(run.tokens(lines(opencode)), {"input": 20, "output": 4})
        self.assertIsNone(run.tokens("done"))


if __name__ == "__main__":
    unittest.main()
