import json
import os
import unittest

from helpers import DOC_MANAGER, TempProject


class GateTest(TempProject):
    def setUp(self):
        super().setUp()
        self.write(".env", "SECRET=1\n")
        self.write("app/.env", "SECRET=1\n")

    def decide(self, tool, value):
        result = self.run_script(DOC_MANAGER, "check", "--tool", tool, "--input", value)
        decision = json.loads(result.stdout)["decision"]
        self.assertEqual(result.returncode, {"allow": 0, "ask": 1, "deny": 2}[decision])
        return decision

    def assert_all(self, tool, expected, values):
        for value in values:
            with self.subTest(tool=tool, input=value):
                self.assertEqual(self.decide(tool, value), expected)

    def settings(self, **permissions):
        self.write(".claude/settings.json", json.dumps({"permissions": permissions}))

    # The rows of the original bug report
    def test_chaining_is_not_auto_allowed(self):
        for value in ("git log & rm -rf /", "git diff $(rm -rf /)", "git diff x\nrm -rf /"):
            with self.subTest(input=value):
                self.assertIn(self.decide("Bash", value), ("ask", "deny"))

    def test_env_files_are_denied(self):
        self.assert_all("Read", "deny", [str(self.ws / ".env"), "app/.env"])

    def test_force_push_is_denied(self):
        self.assert_all("Bash", "deny", ["git push --force"])

    # Further cases
    def test_force_push_variants(self):
        self.assert_all("Bash", "deny", [
            "git push -f", "git push --force-with-lease", "git push origin main -f",
            "git push origin main --force", "git push --force-with-lease=main origin",
            "git push origin +main", "git push --mirror", "git push -uf origin x",
            "git -C . push -f", 'git "push" --force', "git pu''sh -f", "g\\it push -f",
            "git push $'-f'", "/usr/bin/git push -f", "sudo git push -f",
            'bash -c "git push -f"', 'eval "git push -f"', 'echo "$(git push -f)"',
            "echo `git push -f`", "(git push -f)", "git status && git push -f",
            "git push \\\n --force", "git status # it's\ngit push -f", "git push>log -f",
        ])

    def test_ordinary_commands_keep_their_decision(self):
        self.assert_all("Bash", "allow", [
            "git status", "git diff HEAD~1", "git status && git log",
            "git log --grep='git push -f'",
        ])
        self.assert_all("Bash", "ask", [
            "git push origin main", "git push -o ci.skip origin", "npm test",
        ])

    def test_writing_or_secret_reading_is_not_auto_allowed(self):
        self.assert_all("Bash", "ask", [
            "git diff > out", "git log --output=out", "git diff --ext-diff",
            "git diff --no-index /dev/null README.md",
        ])

    def test_ansi_c_quoting_cannot_hide_a_command(self):
        quote = "$'\\''"
        value = "git log {0} {0} ; touch x ; git log {0} {0}".format(quote)
        self.assert_all("Bash", "ask", [value])
        self.assert_all("Bash", "deny", [value.replace("touch x", "git push -f")])

    def test_path_tricks(self):
        self.assert_all("Read", "deny", [
            "./a/../.env", "app/.ENV.local", ".env.", "../project/.env", "secrets/key",
            "app/../secrets/key", "SECRETS/key",
        ])
        self.assert_all("Write", "deny", ["app/.env"])
        self.assert_all("Read", "allow", ["src/a.py", "src/.environment"])

    def test_symlink_to_env(self):
        try:
            os.symlink(str(self.ws / ".env"), str(self.ws / "link"))
        except (OSError, NotImplementedError):
            self.skipTest("symlinks not available")
        self.assert_all("Read", "deny", ["link"])

    def test_edit_rules_resolve_dot_dot(self):
        self.settings(allow=["Edit(src/**)"])
        self.assert_all("Edit", "allow", ["src/a.py", str(self.ws / "src" / "a.py")])
        self.assert_all("Edit", "ask", ["src/../other.py", "src/../migrations/1.sql"])

    def test_deny_rules_win(self):
        self.settings(allow=["Bash(git log:*)"], deny=["Bash(rm:*)"])
        self.assert_all("Bash", "deny", [
            "git log & rm -rf /", "git log $(rm -rf /)", "git log\nrm -rf /",
        ])

    def test_settings_cannot_allow_env_or_force_push(self):
        self.settings(allow=["Read", "Bash(git push:*)"], ask=[], deny=[])
        self.assert_all("Read", "deny", [".env"])
        self.assert_all("Bash", "deny", ["git push -f"])
        self.assert_all("Bash", "allow", ["git push origin main"])


if __name__ == "__main__":
    unittest.main()
