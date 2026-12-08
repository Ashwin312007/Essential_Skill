# Essential Skill

A toolkit for AI coding agents that combines **control-plane multi-agent orchestration** with reusable project-level guardrails.

This repository contains two complementary skills:

- **Essential_Skill** — turns the main agent into a pure **Control-Plane Orchestrator**: gathers read-only context and discovers skills upfront, decomposes work into a Wave DAG with strict file write-locks, routes domain skills and Gemini model tiers per worker, enforces explicit user plan approval, dispatches isolated worker subagents with bounded failure recovery, audits outputs via an LLM Council, and runs a controlled Git workflow.
- **doc_manager_skill** — provides a portable Python CLI that gives coding agents a Claude Code-style project harness, including project instructions, skill discovery, permission checks, hooks, and validation.

## Repository contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Main Essential Skill orchestrator instructions |
| `scripts/find_skills.py` | Cross-platform skill discovery utility |
| `doc_manager_skill/SKILL.md` | Portable project-harness skill instructions |
| `doc_manager_skill/README.md` | Detailed documentation for doc_manager_skill |
| `doc_manager_skill/scripts/doc_manager.py` | Standard-library Python CLI |
| `doc_manager_skill/assets/root_instructions_template.md` | Template for a project's `AGENTS.md` or `CLAUDE.md` |

## 1. Essential_Skill (Orchestrator)

Essential_Skill separates **planning and coordination** from **implementation**. The main agent operates as a supervisor control plane that manages shared state, file ownership, verification, and Git, while distinct worker subagents execute isolated work packages.

### Orchestration lifecycle

0. **Intake & Read-Only Skill Discovery:** Run `doc_manager_skill` pre-plan checks (`context`, plus `validate` if a harness exists) and execute `find_skills.py` to map available domain skills before planning.
1. **Task Classification & Wave DAG Planning:** Classify the task into either **Standard / Complex** (Wave DAG with at least 4 distinct, non-overlapping worker packages) or **Fast-Track** (low complexity, 1 file, <5 lines). Assign per-worker Gemini model tiers (`flash_lite`, `flash`, `pro`, `inherit`), route matched skills per worker, lock file write ownership per wave, and run an optional single-pass Pre-Plan Council critique.
2. **Approval Gate & Harness Activation:** Present a terse Caveman-language TUI summary alongside a detailed Plan Artifact (`RequestFeedback: true`). Trigger a 2x rejection guard if rejected twice consecutively. Once approved, activate the `doc_manager_skill` harness (`init` if planned, `validate`, `context`, `discover`).
3. **Coordinated Wave Execution:** Dispatch waves sequentially (and workers within a wave in parallel) using minimal context-sliced **Dispatch Packets**. Require structured **Worker Receipts** with empirical verification proof. Recover from failures via bounded retries (max 2 retries with model tier escalation) and reconcile interface or write-lock issues at the orchestrator level before running final end-to-end checks and `doc_manager.py validate`.
4. **Post-Execution Audit & Remediation:** Submit the plan, diff summary, and verification receipts to the LLM Council (max 1 pass; skipped for Fast-Track). If issues are found, run max 1 targeted remediation wave.
5. **Automated Git Synchronization:** Verify repository state and scope lock via `git status --short`, stage explicit file paths, commit using Conventional Commits, confirm remote/branch via the Branch Guard on unpushed branches, and push cleanly (aborting and escalating on rebase conflicts).

### Key orchestration guardrails

- **Pure Control Plane:** Distinct worker subagents perform implementation; simulating workers via role prompts inside one agent is prohibited.
- **Strict File Write-Locks:** No two workers in the same wave may edit the same file.
- **Per-Node Routing:** Model tiers and domain skills are assigned per DAG node instead of globally.
- **Fail-Closed Execution:** Stops and alerts the user if `doc_manager_skill` or required worker subagents are unavailable rather than silently bypassing checks or entering retry loops.
- **Token-Lean Output:** Uses compressed Caveman language in TUI chat and structured Markdown in Artifacts.

### Install

Clone the repository:

```bash
git clone [https://github.com/Ashwin312007/Essential_Skill.git](https://github.com/Ashwin312007/Essential_Skill.git)
```

Install the repository's `Essential_Skill` folder in the skills directory supported by your agent. For Gemini CLI, the documented user-level location is:

**Windows (PowerShell):**

```powershell
$dest = "$env:USERPROFILE\.gemini\config\skills\Essential_Skill"
New-Item -ItemType Directory -Force -Path $dest
Copy-Item .\Essential_Skill\* $dest -Recurse -Force
```

**Linux / macOS:**

```bash
mkdir -p "$HOME/.gemini/config/skills/Essential_Skill"
cp -R Essential_Skill/. "$HOME/.gemini/config/skills/Essential_Skill/"
```

Adjust the destination if your agent uses a different skill discovery directory.

### Run skill discovery

**Windows (PowerShell):**

```powershell
python "$env:USERPROFILE\.gemini\config\skills\Essential_Skill\scripts\find_skills.py" "C:\path\to\workspace"
```

**Linux / macOS:**

```bash
python "$HOME/.gemini/config/skills/Essential_Skill/scripts/find_skills.py" "/path/to/workspace"
```

Omit the workspace argument if you want the script to use its default behavior.

## 2. doc_manager_skill

`doc_manager_skill` is a portable project harness for AI coding agents and command-line tools. Its Python runtime uses only the standard library and supports Python 3.8+ on Windows, Linux, and macOS.

### Features

- **Project context:** gathers root instructions, scoped rules, commands, agent roles, and available skills.
- **Skill discovery:** detects project technologies and ranks matching skills.
- **Permission checks:** evaluates commands and file operations as `allow`, `ask`, or `deny`.
- **Hooks:** runs configured commands after supported events.
- **Model tiers:** maps low, medium, and high complexity to configured models.
- **Documentation research:** suggests official documentation sources for the detected stack.
- **Validation:** checks whether the project harness is configured correctly.

### Install

Copy the `doc_manager_skill` directory into your project's skills folder:

```bash
# Project-level installation
cp -r doc_manager_skill .claude/skills/

# Or user-level installation
cp -r doc_manager_skill ~/.claude/skills/
```

On Windows, copy the directory using File Explorer or PowerShell. The destination can also be any skill directory supported by your agent.

### Initialize and validate

Run these commands from the target project root:

```bash
python .claude/skills/doc_manager_skill/scripts/doc_manager.py init
python .claude/skills/doc_manager_skill/scripts/doc_manager.py validate
python .claude/skills/doc_manager_skill/scripts/doc_manager.py context
```

The `init` command creates missing project instruction and `.claude/` configuration files. It does not overwrite existing files.

Use `assets/root_instructions_template.md` as a starting point when writing the project's `AGENTS.md` or `CLAUDE.md`.

### Useful commands

Run the script from the project root, or pass `--workspace <path>` to target another directory.

| Command | Purpose |
|---|---|
| `init` | Create missing harness files and directories |
| `validate` | Validate the project harness |
| `context` | Print the instructions an agent should load |
| `discover` | Find and rank relevant installed skills |
| `sources` | List documentation sources for the detected stack |
| `check --tool <Tool> --input <Value>` | Check whether an action is allowed |
| `hook <Event> --tool <Tool> --input <Value>` | Run hooks for an event |
| `tier low|medium|high` | Print the configured model for a complexity tier |

### Permission check examples

```bash
# Expected to allow
python doc_manager.py check --tool Bash --input "git status"

# Expected to ask for approval
python doc_manager.py check --tool Bash --input "git push origin main"

# Expected to deny
python doc_manager.py check --tool Read --input ".env"
```

Exit codes:

| Code | Meaning |
|---:|---|
| `0` | Allowed / successful |
| `1` | Approval required or warnings |
| `2` | Denied or blocked |
| `3` | Configuration error |

The permission gate is effective only when the agent or CLI actually runs and respects it. Tools without native hooks or permission controls require the agent to follow the protocol manually.

For the complete configuration reference and limitations, see [doc_manager_skill/README.md](doc_manager_skill/README.md).

## Requirements

- Python 3.8 or newer for the Python utilities.
- Git for cloning the repository and using the Git workflow.
- An AI agent or CLI that supports loading skill instructions and launching subagents; shell access is needed to run `doc_manager_skill` and `find_skills.py`.

## Contributing

Keep changes focused and compatible with the documented platforms. When submitting changes:

1. Explain the problem and proposed change.
2. Keep edits limited to the relevant files.
3. Run applicable checks and include the results.
4. Use a Conventional Commit message, such as `docs: clarify installation steps` or `fix: handle missing skill metadata`.

## License

No `LICENSE` file is currently included in this repository. Check with the repository owner before redistributing or reusing the contents.
