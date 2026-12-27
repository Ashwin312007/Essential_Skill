import unittest

from helpers import CONTEXT, TempProject


class ContextTest(TempProject):
    def context(self, *args):
        result = self.run_script(CONTEXT, *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_init_creates_memory_and_map_without_overwriting(self):
        self.write("app.py", "def hello():\n    pass\n")
        self.context("init")
        memory = self.ws / ".essential" / "MEMORY.md"
        self.assertIn("## Commands", memory.read_text(encoding="utf-8"))
        self.assertTrue((self.ws / ".essential" / "repo_map.md").is_file())
        memory.write_text("mine\n", encoding="utf-8")
        self.context("init")
        self.assertEqual(memory.read_text(encoding="utf-8"), "mine\n")

    def test_note_is_added_once(self):
        self.context("init")
        self.context("note", "gotchas", "run migrations first")
        self.assertIn("already noted", self.context("note", "gotchas", "run migrations first"))
        memory = (self.ws / ".essential" / "MEMORY.md").read_text(encoding="utf-8")
        self.assertEqual(memory.count("- run migrations first"), 1)

    def test_show_prints_memory_and_symbols(self):
        self.write("pkg/app.py", "def hello():\n    pass\n")
        self.context("init")
        self.context("note", "commands", "test: make test")
        output = self.context("show")
        self.assertIn("test: make test", output)
        self.assertIn("app.py (2) :: hello", output)
        self.assertNotIn("app.py", self.context("show", "--path", "missing"))

    def test_show_before_init(self):
        self.assertIn("Run: context.py init", self.context("show"))

    def test_stale_reports_changed_files(self):
        self.write("a.py", "x = 1\n")
        self.context("init")
        self.assertIn("map is fresh", self.context("stale"))
        self.write("a.py", "x = 12345\n")
        self.assertIn("a.py", self.context("stale"))


if __name__ == "__main__":
    unittest.main()
