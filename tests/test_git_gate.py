import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATE = Path(__file__).resolve().parents[1] / ".agents/skills/doc-manager/scripts/doc_manager.py"


class GitGateTest(unittest.TestCase):
    def decision(self, command, allow=None):
        with tempfile.TemporaryDirectory() as ws:
            if allow is not None:
                folder = Path(ws) / ".claude"
                folder.mkdir()
                (folder / "settings.json").write_text(
                    json.dumps({"permissions": {"allow": allow}}), encoding="utf-8")
            done = subprocess.run(
                [sys.executable, str(GATE), "check", "--tool", "Bash", "--input", command],
                cwd=ws, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        return {0: "allow", 1: "ask", 2: "deny"}.get(done.returncode, done.returncode)

    def test_commands_that_can_run_programs_or_leave_the_project_ask(self):
        for command in (
                "git -c diff.external=x diff", "git -c core.pager=x log",
                "git -p -c core.pager=x log", "git --exec-path=d diff",
                "git --config-env=diff.external=C diff", "git --config-env diff.external=C diff",
                "git -C d diff", "git --git-dir=d diff", "git --work-tree=d diff",
                "GIT_EXTERNAL_DIFF=x git diff", "GIT_PAGER=x git log", "VAR=value git diff",
                "env GIT_PAGER=x git log", "export GIT_PAGER=x; git log", "./git diff",
                "git diff && GIT_PAGER=x git log", "bash -c 'git -c core.pager=x log'",
                "git diff /dev/null /etc/hostname", "git diff ../a ../b", "git diff $HOME/a b"):
            with self.subTest(command=command):
                self.assertEqual(self.decision(command), "ask")

    def test_ordinary_git_reads_stay_allowed(self):
        for command in ("git status", "git diff", "git diff -c", "git diff main..HEAD",
                        "git diff HEAD~1 -- src/app.py", "git log --oneline -5",
                        "git --no-pager log", "git -P diff"):
            with self.subTest(command=command):
                self.assertEqual(self.decision(command), "allow")

    def test_deny_still_sees_through_prefixes(self):
        for command in ("git -c a=b push -f", "X=1 git push --force", "git -C d push -f"):
            with self.subTest(command=command):
                self.assertEqual(self.decision(command), "deny")

    def test_broad_rule_does_not_reach_outside(self):
        rules = ["Bash(cat:*)"]
        self.assertEqual(self.decision("cat README.md", rules), "allow")
        self.assertEqual(self.decision("cat ~/.ssh/id_rsa", rules), "ask")


if __name__ == "__main__":
    unittest.main()
