"""Regressions for defects found in an independent review."""
import json
import os
import sys
import unittest

from helpers import CONTEXT, DOC_MANAGER, FIND_SKILLS, REPO, TempProject


class GateFindings(TempProject):
    def check(self, value, tool="Bash"):
        out = self.run_script(DOC_MANAGER, "check", "--tool", tool, "--input", value)
        return json.loads(out.stdout)["decision"]

    def settings(self, data):
        self.write(".claude/settings.json", json.dumps(data))

    def test_env_globs_and_names_are_denied_even_when_allowed(self):
        self.settings({"permissions": {"allow": ["Bash(cat:*)", "Bash(git diff:*)"]}})
        for command in ("git diff --no-index .e* README.md", "cat .env*", "cat .e*", "cat app/.env",
                        "cat .{env,x}", "cat .en?", "git show HEAD:.env"):
            with self.subTest(command=command):
                self.assertEqual(self.check(command), "deny")

    def test_templates_and_ordinary_commands_are_not_denied(self):
        self.assertEqual(self.check(".env.example", "Read"), "allow")
        self.assertEqual(self.check("echo .env"), "ask")
        self.assertEqual(self.check("git diff *.py"), "ask")
        self.assertEqual(self.check("git diff README.md"), "allow")

    def test_bad_settings_are_a_config_error(self):
        for data in ({"permissions": None}, {"hooks": []}, {"permissions": {"allow": "Read"}}, []):
            with self.subTest(data=data):
                self.settings(data)
                out = self.run_script(DOC_MANAGER, "check", "--tool", "Bash", "--input", "git status")
                self.assertEqual(out.returncode, 3, out.stderr)
                self.assertNotIn("Traceback", out.stderr)
        self.write("AGENTS.md", "# x\n")
        self.assertEqual(self.run_script(DOC_MANAGER, "validate").returncode, 2)

    def test_hanging_hook_times_out_and_blocks(self):
        command = '"%s" -c "import time; time.sleep(30)"' % sys.executable
        self.settings({"hooks": {"PreToolUse": [{"command": command, "timeout": 1}]}})
        out = self.run_script(DOC_MANAGER, "hook", "PreToolUse")
        self.assertEqual(out.returncode, 2)
        self.assertIn("timed out", out.stderr)


class BoundaryFindings(TempProject):
    check = GateFindings.check
    settings = GateFindings.settings

    def test_outside_paths_and_own_settings_ask(self):
        secret = (self.home / ".ssh" / "id_rsa").as_posix()
        self.assertEqual(self.check(secret, "Read"), "ask")
        self.assertEqual(self.check("src/a.py", "Read"), "allow")
        self.settings({"permissions": {"allow": ["Edit", "Read(%s)" % secret]}})
        self.assertEqual(self.check(secret, "Read"), "allow")
        self.assertEqual(self.check(".claude/settings.json", "Edit"), "ask")
        self.assertEqual(self.check("src/a.py", "Edit"), "allow")

    def test_misspelled_keys_warn(self):
        self.write("AGENTS.md", "# x\n")
        self.settings({"permissions": {"denny": ["Read"]}, "hook": {}})
        out = self.run_script(DOC_MANAGER, "validate")
        self.assertEqual(out.returncode, 1)
        self.assertIn("denny", out.stdout)


class RuntimeFindings(TempProject):
    def test_bad_encoding_and_missing_workspace(self):
        (self.ws / "AGENTS.md").write_bytes(b"\xff\xfe")
        self.assertEqual(self.run_script(DOC_MANAGER, "context").returncode, 0)
        out = self.run_script(CONTEXT, "note", "gotchas", "x", "--ws", "nope")
        self.assertEqual(out.returncode, 2)
        self.assertFalse((self.ws / "nope").exists())

    def test_all_flag_lists_project_mcp_servers(self):
        self.write(".mcp.json", '{"mcpServers": {"demo-server": {"command": "x"}}}')
        self.assertNotIn("demo-server", self.run_script(FIND_SKILLS, self.ws).stdout)
        self.assertIn("demo-server", self.run_script(FIND_SKILLS, self.ws, "--all").stdout)

    def test_same_size_same_mtime_edit_is_stale(self):
        path = self.write("a.py", "def alpha():\n    pass\n")
        self.run_script(CONTEXT, "init")
        before = os.stat(str(path))
        path.write_text("def bravo():\n    pass\n", encoding="utf-8")
        os.utime(str(path), ns=(before.st_atime_ns, before.st_mtime_ns))
        self.assertIn("a.py", self.run_script(CONTEXT, "stale").stdout)

    def test_path_filter_stops_at_folder_boundary(self):
        self.write("src/a.py")
        self.write("src2/b.py")
        self.run_script(CONTEXT, "init")
        out = self.run_script(CONTEXT, "show", "--path", "src").stdout
        self.assertIn("a.py", out)
        self.assertNotIn("b.py", out)

    def test_folded_description_and_gemini_root(self):
        self.write("GEMINI.md", "# rules\n")
        self.write(".agents/skills/py/SKILL.md",
                   "---\nname: py\ndescription: >\n  Helps with Python\n  code.\n---\nbody\n")
        self.assertIn("Helps with Python code.", self.run_script(DOC_MANAGER, "context").stdout)
        self.assertEqual(self.run_script(DOC_MANAGER, "validate").returncode, 0)

    def test_plain_js_is_not_react_and_opencode_skills_are_found(self):
        self.write("server.js")
        self.write(".opencode/skills/js/SKILL.md", "---\nname: js\ndescription: javascript help\n---\n")
        for script, args in ((DOC_MANAGER, ["discover"]), (FIND_SKILLS, [self.ws])):
            out = self.run_script(script, *args).stdout
            self.assertIn("javascript", out)
            self.assertNotIn("react", out.split("\n")[1])
            self.assertIn("js", out)

    def test_project_skill_needs_a_real_match(self):
        self.write(".agents/skills/cake/SKILL.md", "---\nname: cake\ndescription: baking\n---\n")
        self.assertIn("No skills matched", self.run_script(DOC_MANAGER, "discover").stdout)


class Consistency(unittest.TestCase):
    def test_tier_table_is_identical_everywhere(self):
        def table(rel):
            lines = (REPO / rel).read_text(encoding="utf-8").splitlines()
            start = lines.index("| Tier | When | Workflow |")
            return lines[start:start + 5]

        canonical = table(".agents/skills/essential-skill/SKILL.md")
        self.assertEqual(table("AGENTS.md"), canonical)
        self.assertEqual(table("AGENT.md"), canonical)


class EvalRunner(TempProject):
    def test_runner_grades_both_arms_with_a_fake_agent(self):
        agent = self.write("agent.py", "import pathlib, sys\np = pathlib.Path('README.md')\n"
                           "p.write_text(p.read_text().replace('recieve', 'receive').replace('# Todo', '# Todos'))\n"
                           "print('done')\n")
        command = '"%s" "%s" {prompt}' % (sys.executable.replace("\\", "/"), agent.as_posix())
        out = self.run_script(REPO / "evals" / "run.py", self.ws.parent / "runs", "--agent", command,
                              "--trials", "1", "--tasks", "1", "2")
        self.assertEqual(out.returncode, 0, out.stderr)
        rows = json.loads((self.ws.parent / "runs" / "results.json").read_text())
        results = {(r["arm"], r["task"]): r["result"] for r in rows}
        self.assertEqual(results[("bare", 1)], "pass")
        self.assertEqual(results[("framework", 1)], "pass")
        self.assertEqual(results[("bare", 2)], "fail")

    def test_broken_agents_never_pass(self):
        python = sys.executable.replace("\\", "/")
        commands = {"crash": '"%s" -c "raise SystemExit(1)" {prompt}' % python,
                    "silent": '"%s" -c "pass" {prompt}' % python,
                    "missing": "no-such-agent {prompt}"}
        for name, command in commands.items():
            with self.subTest(agent=name):
                runs = self.ws.parent / name
                out = self.run_script(REPO / "evals" / "run.py", runs, "--agent", command,
                                      "--trials", "1", "--tasks", "5")
                self.assertEqual(out.returncode, 0, out.stderr)
                rows = json.loads((runs / "results.json").read_text())
                self.assertEqual({r["result"] for r in rows}, {"error"})


if __name__ == "__main__":
    unittest.main()
