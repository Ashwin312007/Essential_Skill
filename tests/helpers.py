"""Shared helpers: run the scripts as users do, with an isolated HOME."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / ".agents" / "skills"
DOC_MANAGER = SKILLS / "doc-manager" / "scripts" / "doc_manager.py"
CONTEXT = SKILLS / "essential-skill" / "scripts" / "context.py"
FIND_SKILLS = SKILLS / "essential-skill" / "scripts" / "find_skills.py"


class TempProject(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.ws = base / "project"
        self.home = base / "home"
        self.ws.mkdir()
        self.home.mkdir()

    def write(self, rel, text=""):
        path = self.ws / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_script(self, script, *args):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                   PYTHONIOENCODING="utf-8", DOC_MANAGER_SKILL_PATHS="")
        return subprocess.run([sys.executable, str(script)] + [str(a) for a in args],
                              cwd=str(self.ws), env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, encoding="utf-8")
