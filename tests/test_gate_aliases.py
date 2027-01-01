"""Other tool names, symlinks and broad git rules."""
import json
import os
import unittest

from helpers import DOC_MANAGER, TempProject


class Aliases(TempProject):
    def check(self, value, tool="Bash"):
        out = self.run_script(DOC_MANAGER, "check", "--tool", tool, "--input", value)
        return json.loads(out.stdout)["decision"]

    def allow(self, *rules):
        self.write(".claude/settings.json", json.dumps({"permissions": {"allow": list(rules)}}))

    def test_other_tool_names_get_the_same_denials(self):
        self.allow("run_command", "shell", "read_file", "read", "Bash", "Read")
        for tool in ("run_command", "shell", "bash", "Shell", "run_shell_command"):
            with self.subTest(tool=tool):
                self.assertEqual(self.check("git push --force", tool), "deny")
                self.assertEqual(self.check("cat .env", tool), "deny")
        for tool in ("read_file", "read", "view_file", "write_file", "edit"):
            with self.subTest(tool=tool):
                self.assertEqual(self.check(".env", tool), "deny")

    def test_unknown_tool_is_not_allowed_to_reach_env_or_force_push(self):
        self.allow("my_runner", "mcp__x__search")
        self.assertEqual(self.check("cat .env", "my_runner"), "ask")
        self.assertEqual(self.check("git push -f", "my_runner"), "ask")
        self.assertEqual(self.check("weather today", "mcp__x__search"), "allow")

    def test_broad_git_rule_does_not_run_programs(self):
        self.allow("Bash(git:*)")
        for command in ("git -c core.pager=sh log", "git -C sub status", "git config core.pager sh",
                        "git submodule foreach ls", "git rebase -x make main", "git fetch --upload-pack=x origin",
                        "git grep -Osh x",
                        "git grep -iOsh x", "git fetch --upload-pa=x origin", "git ls-remote --exe=x .", "GIT_PAGER=sh git log", "git some-alias"):
            with self.subTest(command=command):
                self.assertEqual(self.check(command), "ask")
        for command in ("git status", "git --no-pager log -1", "git commit -m x", "git diff"):
            with self.subTest(command=command):
                self.assertEqual(self.check(command), "allow")

    def test_rule_naming_the_subcommand_or_command_still_works(self):
        self.allow("Bash(git config:*)", "Bash(git -c color.ui=never log)")
        self.assertEqual(self.check("git config user.name"), "allow")
        self.assertEqual(self.check("git -c color.ui=never log"), "allow")

    def test_symlinks_in_shell_commands_are_followed(self):
        self.write(".env", "x=1")
        self.write("notes.txt", "hi")
        outside = self.home / "key"
        outside.write_text("k")
        try:
            os.symlink(".env", str(self.ws / "link_env"))
            os.symlink("notes.txt", str(self.ws / "link_ok"))
            os.symlink(str(outside), str(self.ws / "link_out"))
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are not available")
        self.allow("Bash(cat:*)")
        self.assertEqual(self.check("cat link_env"), "deny")
        self.assertEqual(self.check("cat link_out"), "ask")
        self.assertEqual(self.check("cat link_ok"), "allow")


if __name__ == "__main__":
    unittest.main()
