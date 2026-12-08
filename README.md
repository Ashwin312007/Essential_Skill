# ⚡ Essential Skill

> A portable orchestration skill for AI coding agents: size the task, plan only as much as needed, run subagent workers in parallel when it helps, prove the result works, and commit cleanly.

Works with **Claude Code**, **Gemini CLI / Antigravity**, and any agent that loads `SKILL.md` files.

---

## Why

Most "workflow" skills apply the same heavy process to every task. A typo fix ends up with a plan, four subagents and a review board. Essential Skill **scales effort to risk**:

| Tier | When | What happens |
| :--- | :--- | :--- |
| **S - Direct** | 1 file, small obvious change | Edit -> verify -> commit |
| **M - Planned** | 2-5 files, one area | Short plan -> approval -> inline or 1 worker -> verify -> commit |
| **L - Orchestrated** | 6+ files, multiple areas, or high risk | Wave plan -> approval -> parallel workers -> verify -> 1 review pass -> commit |

---

## ✨ Features

- **Task sizing first.** S/M/L tiers decide which phases run. No fixed worker quotas.
- **Approval gate.** M and L tasks never touch files before you approve the plan. After 2 rejected plans, the agent stops and asks for exact steps.
- **Wave plans with write locks.** L tasks split into parallel waves. Each worker owns a set of files that doesn't overlap with others.
- **Per-worker model tiers.** Cheap models for docs and small edits, strong models for architecture and hard debugging.
- **Structured worker receipts.** Every worker returns status, files touched, and the verification command it ran.
- **Bounded recovery.** Max 2 retries per worker, escalating the model tier on the second. Then it stops and reports.
- **Proof, not promises.** Every task ends with a real build/test/lint command and its output.
- **Independent review.** L tasks get one review pass by a fresh subagent that didn't write the code.
- **Safe Git.** Explicit staging, Conventional Commits, and **no push without your OK**.
- **Skill discovery.** `scripts/find_skills.py` scans your project and suggests relevant installed skills.
- **Portable.** A tool-mapping table translates each step to Claude Code, Gemini, or plain shell.

---

## 🛠️ Structure

```
essential-skill/
├── SKILL.md              # The skill: rules, tiers, phases, formats
├── README.md
└── scripts/
    └── find_skills.py    # Scans a workspace and ranks matching installed skills
```

---

## 📦 Install

Clone into your agent's skills folder, using the folder name `essential-skill` so it matches the `name` in `SKILL.md`.

**Claude Code (personal, all projects)**
```bash
git clone https://github.com/Ashwin312007/Essential_Skill.git ~/.claude/skills/essential-skill
```

**Claude Code (one project)**
```bash
git clone https://github.com/Ashwin312007/Essential_Skill.git .claude/skills/essential-skill
```

**Gemini CLI / Antigravity**
```bash
git clone https://github.com/Ashwin312007/Essential_Skill.git ~/.gemini/config/skills/essential-skill
```

**Windows (PowerShell)**
```powershell
git clone https://github.com/Ashwin312007/Essential_Skill.git "$env:USERPROFILE\.claude\skills\essential-skill"
```

Skill folder locations differ between agents and versions. Check your agent's docs if the skill isn't picked up.

---

## 🚀 Usage

Just describe the task. The agent loads the skill when the work is bigger than a quick edit, for example:

> "Add rate limiting to the API, with tests and docs."

You'll get a plan to approve, then progress receipts, then a final report like:

```
Done: added token-bucket rate limiting to auth/users/posts routes
Files: src/middleware/rateLimit.ts, src/routes/*.ts, tests/rateLimit.test.ts, docs/api.md
Proof: npm test && npm run lint -> 48 passed, 0 lint errors
Commit: a1b2c3d feat(api): add rate limiting   (pushed: no)
Follow-ups: none
```

### Skill finder

```bash
# Linux / macOS
python ~/.claude/skills/essential-skill/scripts/find_skills.py /path/to/workspace
```
```powershell
# Windows
python "$env:USERPROFILE\.claude\skills\essential-skill\scripts\find_skills.py" "C:\path\to\workspace"
```

It detects your stack from project files (`package.json`, `Cargo.toml`, `pyproject.toml`, ...) and ranks the skills installed next to this one by keyword match.

---

## 🔌 Optional: doc_manager_skill

If your project uses `doc_manager_skill` (or a similar doc/hook harness), Essential Skill runs its `context`, `check` and `validate` steps at the right points. If it's not installed, the skill skips it. It is **not** a requirement.

---

## ⚠️ Known limitations

- `find_skills.py` reads frontmatter line by line, so multi-line YAML descriptions get cut short.
- `find_skills.py` only scans the skills folder it is installed in, and includes some hardcoded score boosts for specific skill names.
- Subagent and model-tier features depend on your agent supporting them. Without subagents, L tasks run inline, wave by wave.

---

## 🤝 Contributing

Issues and PRs are welcome, especially:
- Tool mappings for more agents
- Example tasks with the expected tier and behaviour (evals)
- Fixes for the limitations above

---

## 📄 License

MIT. Add a `LICENSE` file to the repo root before publishing.
