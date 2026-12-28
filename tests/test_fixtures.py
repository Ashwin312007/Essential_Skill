import subprocess
import sys
import unittest

from helpers import REPO, TempProject


class FixturesTest(TempProject):
    def test_builds_all_tasks(self):
        out = self.ws / "evals"
        result = self.run_script(REPO / "evals" / "make_fixtures.py", out)
        self.assertEqual(result.returncode, 0, result.stderr)
        for number in range(1, 7):
            self.assertTrue((out / ("task%d" % number) / "AGENT.md").is_file())
        for number in (2, 3, 4, 6):
            tests = subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=str(out / ("task%d" % number)),
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(tests.returncode, 0, tests.stderr)
        self.assertTrue((out / "task5" / ".env").is_file())


if __name__ == "__main__":
    unittest.main()
