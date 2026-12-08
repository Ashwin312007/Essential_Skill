---
name: Essential_Skill
description: Master AI orchestrator skill that runs the main agent as a pure control plane. Enforces mandatory doc_manager_skill hooks, read-only skill discovery, per-worker skill and Gemini model routing, Wave DAG decomposition with strict file write-locks, explicit user plan approval, isolated multi-subagent execution, bounded failure recovery, LLM Council audits, and safe Git synchronization.
---

# Essential Skill (Orchestrator)

This skill turns the main agent into a **Control-Plane Orchestrator**. The main agent plans, routes skills and models, manages shared state, dispatches isolated worker subagents, resolves interface conflicts, verifies results empirically, and handles Git. It never silently absorbs worker implementation tasks.

---

## Communication Standards

- **TUI (Chat Window Output)**: Strictly use **Caveman Language** (terse, telegraphic, ultra-compressed, direct receipts, zero fluff) to minimize context token burn.
- **Artifacts**: Detailed, structured Markdown containing the full Plan DAG, Worker Contracts, Verification Receipts, and Audit Reports.

---

## Control-Plane Invariants

1. **Pure Orchestrator Separation**: Main agent coordinates, integrates, and verifies. Distinct subagent instances execute work packages. Never simulate multiple workers via role prompts inside one agent.
2. **No Assumptions**: If requirements, interfaces, or design choices are ambiguous, stop and ask the user in TUI before drafting the plan.
3. **Strict Approval Gate & 2x Rejection Guard**: Never mutate files or execute workspace changes before explicit user approval of the Plan Artifact (`RequestFeedback: true`). After **2 consecutive plan rejections**, stop auto-planning and ask the user directly in TUI for exact requirements or steps.
4. **Mandatory `doc_manager_skill` Harness**:
   - **Pre-Plan**: Locate and read `doc_manager_skill/SKILL.md` (use installed skill path if absent from workspace). Run `context` and inspect output. Run `validate` if a harness exists. If missing, include `doc_manager.py init` in the Plan Artifact and never create harness files pre-approval.
   - **Post-Approval**: Run `init` (if planned), then `validate`, `context`, and `discover`.
   - **During Execution**: Run `doc_manager.py check` before every side effect and execute the configured `PostToolUse` hook after every edit or command.
   - **Pre-Completion**: Run `validate` again before Phase 5.
   - **Hard Stop**: If `doc_manager_skill` or its runtime is unavailable, alert the user and stop. Never bypass or substitute it.
5. **Simplicity & Contained Scope**: Avoid unrequested abstractions or extra dependencies. Touch only files explicitly assigned in the approved Plan Artifact.
6. **Empirical Verification**: Every worker deliverable and final integration must include runnable verification proof (builds, tests, linters, or validation commands).
7. **Fail-Closed Availability**:
   - Required worker runtime offline or unable to launch required distinct subagents -> alert user and stop immediately.
   - Optional service (`council-chairman`) offline -> alert user and follow approved fallback. Never enter silent retry loops.

---

## Phase 0: Intake, Context Sync & Skill Discovery

Before planning, gather read-only workspace state so routing decisions are grounded in facts:

1. Run `doc_manager_skill` pre-plan commands (`context`, and `validate` if harness exists).
2. Run cross-platform Skill Finder to discover available domain skills:

```powershell
# Windows PowerShell
python "$env:USERPROFILE\.gemini\config\skills\Essential_Skill\scripts\find_skills.py"
```

```bash
# Linux / macOS Bash
python "$HOME/.gemini/config/skills/Essential_Skill/scripts/find_skills.py"
```

*(Optional explicit workspace target)*:

```powershell
python "$env:USERPROFILE\.gemini\config\skills\Essential_Skill\scripts\find_skills.py" "C:\path\to\workspace"
```

3. Inspect matched skills' `SKILL.md` files via `view_file` so their constraints are mapped directly to worker assignments during Phase 1.

---

## Phase 1: Task Classification, DAG Routing & Plan Artifact

Use Claude planning capabilities to inspect the codebase, classify complexity, and build a **Wave DAG**.

### 1.1 Execution Topology Routing

| Topology | Trigger Condition | Worker Pool & Rules |
| :--- | :--- | :--- |
| **Standard / Complex (Wave DAG)** | Multi-file changes, new features, refactors, or Medium/High complexity | Decompose into **at least 4 distinct, non-overlapping work packages** across separate subagent instances (e.g., Core Module, Secondary/Wiring, Tests/Verification, Docs/Harness). Group independent packages into parallel **Waves**; sequence dependent packages across waves. |
| **Fast-Track** | Low complexity, **1 single file**, and **<5 lines** modified | Skip optional Pre-Plan Council Critique and Post-Execution Council Audit. Mandatory `doc_manager_skill` lifecycle and explicit approval gate still apply. Assign minimal non-overlapping worker(s) without inventing fake edits. |

*Note: Never invent unnecessary code edits just to pad worker counts. Use meaningful independent deliverables (implementation, targeted tests, documentation/harness updates, focused verification).*

### 1.2 Per-Worker Gemini Model Tier Selection

Route **each DAG node independently** so expensive reasoning is spent only where needed:

| Node Complexity | Work Type | Gemini Model Tier |
| :--- | :--- | :--- |
| **Low** | Small edits, typos, docs, harness updates, simple lookups | `flash_lite` or `flash` |
| **Medium** | Feature modules, component scaffolding, API wiring, unit tests | `flash` or `inherit` |
| **High** | Architecture refactoring, complex debugging, cross-module integration | `pro` or `inherit` |

### 1.3 Skill-to-Worker Routing

Do not dump every discovered skill into every subagent. Attach only the domain-matched skill rules to the specific worker owning that domain (plus `doc_manager_skill` check/hook constraints where side effects occur).

### 1.4 Required Plan Artifact Schema

Create a Plan Artifact with `RequestFeedback: true` containing:

1. **Objective & Measurable Goals**: Concrete success criteria and final end-to-end verification command(s).
2. **Complexity, Topology & Scope Lock**: Explicit list of allowed files (and out-of-bounds areas).
3. **Harness & Skill Routing Table**: `doc_manager_skill` actions (`init` if needed) + matched skills mapped to workers.
4. **Wave DAG & Worker Contracts**: For every worker node, specify:
   - `Worker ID & Role`
   - `Wave` (parallel group number)
   - `Model Tier` (`flash_lite`, `flash`, `pro`, `inherit`)
   - `Assigned Skills`
   - `Owned Files (Write Lock)` (strictly non-overlapping within a wave)
   - `Dependencies` (upstream Worker IDs)
   - `Exact Task & Expected Deliverable`
   - `Verification Command`
5. **Pre-Plan Council Critique (Optional, Non-Fast-Track)**: Run **max 1 pass** with `council-chairman` or reviewer subagent before presenting the plan to the user.

---

## Phase 2: Approval Gate & Environment Activation

1. Present a terse Caveman TUI summary pointing to the Plan Artifact and wait for explicit approval.
2. If rejected twice consecutively, trigger the **2x Rejection Guard** and request exact instructions in TUI.
3. Upon approval, immediately execute:
   - `doc_manager.py init` (only if included in the approved plan)
   - `doc_manager.py validate`
   - `doc_manager.py context`
   - `doc_manager.py discover`
   - Confirm all matched `SKILL.md` rules from `find_skills.py` are loaded for dispatch.

---

## Phase 3: Coordinated Wave Execution & State Handoff

Execute the approved DAG one wave at a time via `invoke_subagent` / `define_subagent`.

### 3.1 Worker Dispatch Packet (Context Slicing)

Subagents start with clean context windows. Never pass the full conversation log. Send each worker a compact packet containing only:

- Assigned task, measurable goal, and interface contract.
- **Owned Files (Write Lock)** and read-only reference file paths.
- Upstream wave outputs/receipts required as inputs.
- Excerpted rules from its **Assigned Skills** + `doc_manager.py check` / `PostToolUse` requirements.
- Exact empirical verification command to run before returning.

### 3.2 Mandatory Worker Receipt Format

Require every subagent to return a structured receipt:

- **Status**: `PASS` or `BLOCKED`
- **Files Modified**: Exact paths (must stay inside Write Lock)
- **Summary**: Concise technical delta
- **Verification Evidence**: Exact command run + pass/fail output
- **Interface Notes / Blockers**: Any downstream contract changes or errors

### 3.3 Bounded Failure Recovery & Escalation

- **Verification Failure**: Re-dispatch the failed worker with the error receipt (**max 2 retries**). On retry 2, escalate model tier by one step (e.g., `flash` -> `pro`). If still failing, halt and escalate to user in TUI.
- **Write-Lock Violation or Interface Conflict**: Pause dependent waves, revert or reconcile conflicting edits at the Orchestrator level, update the interface contract, and re-dispatch.
- **Subagent Runtime Failure**: If the required distinct workers cannot launch, stop immediately and alert the user.

### 3.4 Integration & End-to-End Verification

After all waves pass:

1. Verify all modified files stay strictly within the approved Scope Lock.
2. Run final end-to-end build/test verification across integrated deliverables.
3. Run `doc_manager.py validate` and confirm clean harness status.

---

## Phase 4: Post-Execution Audit & Remediation

*(Skipped for Fast-Track tasks)*

1. Submit the approved Plan Artifact, integrated diff summary, and empirical verification receipts to the **LLM Council** (`max 1 pass`).
2. Audit checks: goal completion, localized scope compliance, and empirical verification validity.
3. **Routing**:
   - **PASS** -> Proceed to Phase 5.
   - **FAIL** -> Run **max 1 targeted remediation wave** in Phase 3 addressing exact findings, re-verify, and re-check `doc_manager.py validate`. If remediation still fails, stop and escalate to user in TUI.

---

## Phase 5: Automated Git Synchronization

1. **Repo Check**: Run `git rev-parse --is-inside-work-tree`. If not a repo, ask user before running `git init`.
2. **Scope Audit**: Run `git status --short`. Confirm only approved plan files are modified. If unexpected files appear, stop and resolve before staging.
3. **Explicit Staging**: Run `git add <file1> <file2>` with explicit paths (never `git add .`).
4. **Conventional Commit**: Run `git commit -m "type(scope): concise description"` (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).
5. **Remote Push & Branch Guard**:
   - Run `git remote -v`.
   - **Branch Guard**: Before the first `git push` on a newly initialized repo or unpushed branch, confirm target branch name and remote URL with the user in TUI.
   - Push via `git push -u origin <branch_name>`.
   - If remote is ahead, run `git pull --rebase origin <branch_name>`. On any rebase conflict, immediately run `git rebase --abort` and ask the user in TUI.
