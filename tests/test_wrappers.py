import unittest

from helpers import REPO, TempProject


class LegacyPathTest(TempProject):
    def test_old_context_path(self):
        result = self.run_script(REPO / "scripts" / "context.py", "init")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.ws / ".essential" / "MEMORY.md").is_file())

    def test_old_finder_path(self):
        result = self.run_script(REPO / "scripts" / "find_skills.py", self.ws)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Scanning workspace", result.stdout)

    def test_old_doc_manager_path_keeps_exit_codes(self):
        script = REPO / "doc_manager_skill" / "scripts" / "doc_manager.py"
        for command, code in (("git status", 0), ("npm test", 1), ("git push -f", 2)):
            with self.subTest(command=command):
                result = self.run_script(script, "check", "--tool", "Bash", "--input", command)
                self.assertEqual(result.returncode, code, result.stderr)


if __name__ == "__main__":
    unittest.main()
