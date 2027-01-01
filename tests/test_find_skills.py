import unittest

from helpers import FIND_SKILLS, TempProject


class FindSkillsTest(TempProject):
    def skill(self, name, frontmatter):
        self.write(".agents/skills/%s/SKILL.md" % name, "---\n%s\n---\nbody\n" % frontmatter)

    def find(self, *args):
        result = self.run_script(FIND_SKILLS, *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_matches_a_project_skill(self):
        self.write("main.py")
        self.skill("py-helper", "name: py-helper\ndescription: Helps with Python projects.")
        output = self.find(str(self.ws))
        self.assertIn("py-helper (matched: python)", output)

    def test_workspace_argument_is_optional(self):
        self.write("main.py")
        self.assertIn("Detected project keywords/technologies: python", self.find())

    def test_c_needs_a_whole_word(self):
        self.write("main.c")
        self.skill("baking-recipes", "name: baking-recipes\ndescription: Recipes for cakes.")
        self.skill("cpp-helper", "name: cpp-helper\ndescription: Modern C++ and C# tips.")
        self.skill("c-helper", "name: c-helper\ndescription: Memory safety in C.")
        output = self.find()
        self.assertIn("c-helper (matched: c)", output)
        self.assertNotIn("baking-recipes", output)
        self.assertNotIn("cpp-helper", output)

    def test_nested_c_file_is_detected(self):
        self.write("src/main.c")
        self.assertIn("technologies: c\n", self.find())

    def test_token_saving_skills_come_first(self):
        self.write("main.py")
        self.skill("py-helper", "name: py-helper\ndescription: Helps with Python projects.")
        self.skill("terse", "name: terse\ndescription: Terse replies. Cuts LLM token usage.")
        self.skill("graph", "name: graph\ndescription: A code map so agents use far fewer tokens.")
        self.skill("auth", "name: auth\ndescription: Reduces refresh token lifetime.")
        self.skill("theme", "name: theme\ndescription: Design tokens and colour usage.")
        output = self.find()
        self.assertIn("terse (saves tokens)", output)
        self.assertLess(output.index("graph (saves tokens)"), output.index("py-helper"))
        self.assertLess(output.index("terse (saves tokens)"), output.index("py-helper"))
        self.assertNotIn("auth (", output)
        self.assertNotIn("theme (", output)

    def test_no_name_is_boosted(self):
        self.skill("debugger", "name: debugger\ndescription: Debugging.")
        self.assertNotIn("debugger (matched", self.find())

    def test_fallback_names_real_skill_folders(self):
        output = self.find()
        self.assertIn("No matching domain-specific skills", output)
        self.assertIn("- essential-skill:", output)
        self.assertIn("- doc-manager:", output)

    def test_multiline_descriptions(self):
        self.write("main.py")
        for name, value in (
            ("folded", ">\n  Helps with\n  Python code."),
            ("literal", "|-\n  Helps with\n  Python code."),
            ("plain", "Helps with\n  Python code."),
            ("quoted", '"Helps with\n  Python code."'),
        ):
            self.skill(name, "name: %s\ndescription: %s\nlicense: MIT" % (name, value))
        output = self.find()
        self.assertEqual(output.count("Description: Helps with Python code.\n"), 4, output)

    def test_help_and_bad_path(self):
        self.assertIn("usage:", self.find("--help"))
        result = self.run_script(FIND_SKILLS, "no-such-dir")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not a directory", result.stderr)


if __name__ == "__main__":
    unittest.main()
