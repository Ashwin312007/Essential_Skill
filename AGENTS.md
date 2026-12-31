# Agent Instructions

Before any task, pick its tier:

| Tier | When | Workflow |
|---|---|---|
| S | One small, obvious, low-risk change | Edit, verify, report. No plan or workers. |
| M | New behaviour or option, or a contained change over 2-5 files | Short plan, approval, implement, test, update docs |
| L | 6+ files, several areas, or high risk at any size | Wave plan, approval, implement, test, update docs, independent review |

High risk means authentication or authorization, secrets, payments, personal data, data migration or deletion, public API breaks, deployment, or physical hardware. High risk is always L. Otherwise, when unsure, pick the lower tier and say why.

A vague request ("make it faster", "clean up", "improve") is never S. Before editing, ask one focused question or state how you will measure the result.

For M and L, do not edit any file until the user approves the plan. If you cannot ask (headless or one-shot run), reply with the plan and your questions, then stop. Silence is not approval.

For M and L tasks, read `.agents/skills/essential-skill/SKILL.md` before planning. Then read [AGENT.md](AGENT.md) for safety and Git rules.
