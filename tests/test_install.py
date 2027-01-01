"""Run the README's install snippet as written, against this checkout."""
import os
import re
import shutil
import subprocess
import unittest

from helpers import REPO, TempProject


def snippet(language):
    text = (REPO / "README.md").read_text(encoding="utf-8")
    section = text.split("### Add to an existing project", 1)[1]
    code = re.search("```%s\n(.*?)```" % language, section, re.S).group(1)
    return "\n".join(l for l in code.splitlines() if not l.startswith("git clone"))


class Install(TempProject):
    def install(self, command):
        framework = self.ws / ".agent-framework"
        shutil.copytree(str(REPO / ".agents"), str(framework / ".agents"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("AGENT.md", "AGENTS.md"):
            shutil.copy(str(REPO / name), str(framework / name))
        self.write("CLAUDE.md", "mine\n")
        for _ in range(2):  # a repeat install must not overwrite anything
            done = subprocess.run(command, cwd=str(self.ws), stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, universal_newlines=True)
            self.assertEqual(done.returncode, 0, done.stdout)
        self.assertTrue((self.ws / ".agents/skills/essential-skill/SKILL.md").is_file())
        self.assertFalse((self.ws / "AGENTS.md").exists())
        self.assertEqual((self.ws / "CLAUDE.md").read_text(), "mine\n")

    @unittest.skipIf(os.name == "nt" or not shutil.which("sh"), "POSIX shell")
    def test_shell_snippet(self):
        self.install(["sh", "-c", snippet("sh")])

    @unittest.skipUnless(os.name == "nt" and shutil.which("powershell"), "Windows PowerShell")
    def test_powershell_snippet(self):
        self.install(["powershell", "-NoProfile", "-Command", snippet("powershell")])


if __name__ == "__main__":
    unittest.main()
