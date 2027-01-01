---
name: essential-skill
description: Load before any coding task that adds behaviour, touches more than one file, or involves auth, data, APIs, deployment or hardware. Sizes the task, gets approval before edits, verifies with real commands and commits cleanly. Skip only for a typo-sized change.
---

# Essential Skill

Size the task, do only as much process as it needs, and prove the result.

## 1. Size the task

| Tier | When | Workflow |
|---|---|---|
| S | One small, obvious, low-risk change | Edit, verify, report. No plan or workers. |
| M | New behaviour or option, or a contained change over 2-5 files | Short plan, approval, implement, test, update docs |
| L | 6+ files, several areas, or high risk at any size | Wave plan, approval, implement, test, update docs, independent review |

High risk means authentication or authorization, secrets, payments, personal data, data migration or deletion, public API breaks, deployment, sending data to a new or configurable external address, or physical hardware. High risk is always L. Otherwise, when unsure, pick the lower tier and say why.

A vague request ("make it faster", "clean up", "improve") is never S. Before editing, ask one focused question or state how you will measure the result.

Say the tier in one line before anything else. Upgrade if you discover more scope; never downgrade after showing a plan.

## 2. Approval gate

For M and L, do not edit any file until the user approves the plan. If you cannot ask (headless or one-shot run), reply with the plan and your questions, then stop. Silence is not approval. After two rejected plans, ask for the exact steps wanted. If a material requirement is ambiguous, ask one focused question before planning.

## 3. Discover (read-only)

- Read project rules not already in context (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) and check `git status --short`.
- Never print secrets or force-push. Ask before you push, rebase, delete, discard work or add a dependency. Before a risky command, run doc-manager's `check` if it is installed.
- If `.essential/` exists, run `python <this-skill-dir>/scripts/context.py show --ws .` before opening source files.
- Search first, then read only the lines you need.
- For an unfamiliar stack only: `python <this-skill-dir>/scripts/find_skills.py .`, and read just the relevant skill. It lists token-saving skills first: load one of those before other matches if it fits the task and does not drop checks, approval or safety rules.

## 4. Plan (M and L)

State: goal, the command that proves success, files to change (including tests and docs), steps, and risks or open questions. For L add waves and, for each delegated package, its owner, files and check.

A change to user-visible behaviour (a flag, command, endpoint or setting) includes its documentation in scope.

## 5. Execute

Work inline by default. Delegate only when packages are independent and the split saves time or adds expertise. Never invent work to fill a worker count.

- **M:** workers optional, usually none or 2-3.
- **L:** one independent reviewer is required; add workers only for packages that are truly separate.

If the platform cannot launch a reviewer, review the diff yourself and say it was a self-review.

Before delegating, read `.agents/specialist-design.md` if present. Every worker packet states: role, one deliverable, writable paths, read-only references, forbidden actions, interface contract, verify command, and when to stop and escalate. Workers in one wave never share a writable file. Launch a wave together. Workers never commit, push, deploy or touch secrets. Two retries at most, then report the blocker.

Worker receipt:

```text
Status: PASS | BLOCKED
Files modified: <paths>
Summary: <2-4 lines>
Verification: <command> -> <actual result>
Notes/blockers: <errors or interface changes>
```

## 6. Verify

Run the tests or check command and report its real result. Confirm `git status --short` shows only planned files. "Should work" is not proof. For L, the reviewer checks goal, scope, security and evidence; fix once, re-run, and report anything unresolved.

## 7. Remember and commit

- Save only durable, non-obvious facts: `python <this-skill-dir>/scripts/context.py note --ws . gotchas "..."` (sections: commands, architecture, conventions, gotchas, decisions).
- Stage explicit paths (never `git add .` or `-A`), use `type(scope): summary`, and ask before every push. Never force-push. Ask before `git init`.

## Final report

```text
Done: <what changed>
Files: <list>
Proof: <command> -> <result>
Commit: <hash and message, or none> (pushed: yes/no)
Follow-ups: <remaining work, or none>
```
