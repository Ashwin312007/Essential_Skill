# Agent Operating Handbook

This is the canonical operating guide for AI coding agents working in this repository. Read it before changing project files.

## 1. Session startup

1. Read this file and the root AGENTS.md compatibility entrypoint.
2. Inspect the current Git branch and working tree.
3. Read relevant project documentation and durable memory, when present.
4. When Doc Manager is installed, assemble context:

```bash
python .agents/skills/doc-manager/scripts/doc_manager.py context
```

5. Discover only relevant skills and read each selected SKILL.md before using it.

AGENT.md is canonical. AGENTS.md exists for tools that look specifically for that filename. Project-specific instructions may add constraints, but do not silently discard the safety rules here.

## 2. Task sizing

| Tier | When | Workflow |
|---|---|---|
| S | One small, obvious, low-risk change | Edit, verify, report. No plan or workers. |
| M | New behaviour or option, or a contained change over 2-5 files | Short plan, approval, implement, test, update docs |
| L | 6+ files, several areas, or high risk at any size | Wave plan, approval, implement, test, update docs, independent review |

High risk means authentication or authorization, secrets, payments, personal data, data migration or deletion, public API breaks, deployment, sending data to a new or configurable external address, or physical hardware. High risk is always L. Otherwise, when unsure, pick the lower tier and say why.

A vague request ("make it faster", "clean up", "improve") is never S. Before editing, ask one focused question or state how you will measure the result.

## 3. Planning and approval

For M and L, do not edit any file until the user approves the plan. If you cannot ask (headless or one-shot run), reply with the plan and your questions, then stop. Silence is not approval. The full workflow is in `.agents/skills/essential-skill/SKILL.md`; read it for every M or L task.

## 4. Subagent orchestration

Delegate only independent packages; L work needs one independent review. Reusable roles live in `.agents/agents/` (planner, researcher, implementer, test-engineer, documentation, reviewer). They are instructions, not a runtime. Never claim a worker ran when it did not.

## 5. Skills

Canonical project skills live in `.agents/skills/<skill-name>/SKILL.md`.

- Read a skill only when its description matches the task.
- Respect its scope, tool requirements and approval gates.
- Do not load every installed skill into every worker.
- Prefer relevant project-owned skills.
- Keep skill descriptions specific enough for reliable discovery.
- Preserve legacy paths when changing installation structure.

Discover skills with:

```bash
python .agents/skills/doc-manager/scripts/doc_manager.py discover
```

The optional finder provides additional recommendations:

```bash
python .agents/skills/essential-skill/scripts/find_skills.py .
```

Skill recommendations are heuristic; check relevance before loading.

## 6. Research

For non-trivial technical work:
1. Inspect the existing implementation, README, tests, architecture notes and project decisions.
2. Identify the actual stack and version.
3. Consult official documentation for APIs, frameworks, protocols and safety-critical behavior.
4. Record source URL, section and finding used.
5. Separate documented facts from engineering judgment.
6. Report sources that could not be accessed; do not pretend they were read.

Research should answer the task's questions, not become an unrelated survey.

## 7. Implementation rules

- Follow existing conventions.
- Change only files in the approved scope.
- Prefer the smallest correct implementation.
- Do not add dependencies, abstractions or broad refactors without approval.
- Protect secrets and personal data. Never print, commit or log .env values, credentials, private keys or tokens.
- Treat generated files, migrations, production configuration and vendored code as protected unless explicitly approved.
- If a required tool, runtime or subagent is unavailable, say so and use only an approved fallback.

## 8. Verification and review

A task is not complete until behavior is checked with actual evidence.

- Run relevant unit, integration and regression tests.
- Run build, lint, type checks or validation when applicable.
- Inspect the final diff and confirm only approved paths changed.
- Report commands and actual results.
- Never replace failed verification with "should work".

L-tier work gets one independent review pass from a worker that did not implement the reviewed changes. The reviewer checks the goal, scope, code quality, security implications and verification evidence. Fix confirmed issues, rerun affected checks and report anything unresolved.

## 9. Project memory

Use .essential/MEMORY.md for durable facts that future sessions would otherwise rediscover: commands, architecture, conventions, gotchas and decisions.

```bash
python .agents/skills/essential-skill/scripts/context.py show --ws .
```

Save only stable, useful facts. Do not store task logs, secrets or obvious facts. Keep memory concise and correct stale entries.

## 10. Git safety

- Check git status --short and the current branch before work.
- Stage explicit file paths only; never use git add . or git add -A.
- Use Conventional Commits: type(scope): summary.
- Do not amend, reset, rebase, delete branches or discard user work without permission.
- Ask before pushing. Never force-push.
- Do not push to main or master without explicit authorization.
- If a rebase conflicts, abort safely and ask how to proceed.

## 11. Communication and completion

Chat updates should be short and factual. Plans and artifacts must be complete enough to review.

Final report:

```text
Done: <what changed>
Files: <relevant paths>
Proof: <commands> -> <actual results>
Commit: <hash and message, or none>
Push: <yes/no>
Follow-ups: <remaining work, or none>
```
