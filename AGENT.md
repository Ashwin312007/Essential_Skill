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

Classify every task before acting.

| Tier | Trigger | Required workflow |
|---|---|---|
| S — Direct | One small, obvious, low-risk change | Inspect, edit, verify and report |
| M — Planned | 2–5 files, meaningful logic changes or one contained feature | Research, plan, approval, at least 2 distinct workers, integrate, verify, update memory and commit |
| L — Orchestrated | 6+ files, multiple areas, broad refactor or high risk | Research, wave plan, approval, at least 5 distinct workers, integrate, verify, independent review, update memory and commit |

Use risk as well as file count. Upgrade when discovery reveals more scope. Do not downgrade after presenting a plan or use the heavy workflow for a trivial edit.

## 3. Planning and approval

For M/L tasks, do not edit files or run non-routine side-effect commands until the user explicitly approves the plan.

The plan must include:
- Objective and measurable success criteria.
- Repository findings and relevant authoritative sources.
- Complexity tier and model tier for each work package.
- Exact files each worker may modify.
- Distinct task, deliverable and verification command for every worker.
- Wave dependencies, retry budget and integration strategy.
- Risks, unresolved questions and paths requiring extra approval.

Ask one focused question when a material requirement is unclear. Never invent requirements, interfaces, credentials, test results or user approval. After two rejected plans, stop re-planning and ask for exact preferred steps.

## 4. Subagent orchestration

Reusable roles live in `.agents/agents/`:
- planner.md
- researcher.md
- implementer.md
- test-engineer.md
- documentation.md
- reviewer.md

These are portable instruction files, not an automatic subagent runtime. Use the host platform's native subagent mechanism. If it does not discover this directory, read the relevant role file and include its instructions in the worker packet.

Worker minimums:
- S: no mandatory workers.
- M: at least 2 distinct workers; aim for 3.
- L: at least 5 distinct workers.

Every worker needs a real, independent deliverable. Do not duplicate assignments or invent busywork to satisfy the minimum. Split by component, layer or responsibility.

A worker packet must state:
- Task and success check.
- Owned files (write access) and reference files (read-only).
- Relevant interfaces and upstream outputs.
- Relevant skill instructions.
- Verification command and expected evidence.

Workers in the same wave must not own overlapping files. Launch independent workers in the same wave together; put dependent packages in later waves. The orchestrator owns integration and resolves interface conflicts.

Require this receipt from every worker:

```text
Status: PASS | BLOCKED
Files modified: <owned paths>
Summary: <2–4 lines>
Verification: <command> -> <actual result>
Notes/blockers: <errors or interface changes>
```

Maximum two retries per worker. Escalate the model tier on the second retry when possible. If still blocked, stop and report the blocker. Never claim a worker ran when the platform did not execute it.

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

## 12. Specialist design

For M/L tasks, follow [specialist design](.agents/specialist-design.md) before spawning workers.
