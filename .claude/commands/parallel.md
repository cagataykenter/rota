# /parallel — Maestro Pattern for Parallel Tasks

> Dispatch independent tasks to Sonnet agents in isolated git worktrees.
> Opus orchestrates, Sonnet executes, Opus merges.

---

## When to Use

- 2+ sprint tasks are **fully independent** (no shared files, types, or DB tables)
- Tasks are substantial enough to justify the overhead (>15 min each)
- Time savings outweigh merge complexity

## When NOT to Use

- Tasks share any source files
- Tasks modify the same test files
- One task depends on the output of another
- Tasks are trivial (<5 min each)

---

## Workflow

### Step 1: Independence Analysis

For each candidate task pair, check:

```
Task A files: [list files it will touch]
Task B files: [list files it will touch]
Intersection: [must be empty]
```

If intersection is non-empty → **sequential only**, abort parallel.

### Step 2: Prepare Shared Contracts

Before dispatching, establish:
- Interface definitions that both tasks must respect
- Import paths that both tasks will use
- Test file boundaries (each agent gets its own test file)

### Step 3: Dispatch

Use the Agent tool with `isolation: "worktree"` for each task:

```
Agent(
  subagent_type="general-purpose",
  isolation="worktree",
  prompt="[Detailed task description with context, file paths, conventions]"
)
```

**Prompt template for each agent:**

```
You are implementing Task X.Y for the Rota project.

## Context
[What the project is, relevant architecture]

## Task
[Exact task description from sprint file]

## Files to Create/Modify
[Specific file paths]

## Conventions
- from __future__ import annotations
- Type hints on all signatures
- Max 300 lines/file, 50 lines/function
- Test naming: test_<function>_<scenario>_<expected>
- Run tests: .venv/bin/python -m pytest tests/unit/<relevant_test>.py -v

## Acceptance Criteria
[Specific checklist]
```

### Step 4: Merge

After all agents complete:

1. Review each agent's changes
2. Check for conflicts (there should be none if independence was verified)
3. Merge changes into main branch
4. Run full test suite: `.venv/bin/python -m pytest tests/ -v`
5. Fix any integration issues

### Step 5: Commit

Single integration commit or per-task commits:

```bash
git commit -m "$(cat <<'EOF'
feat(scope): Sprint X — parallel tasks X.Y + X.Z

Task X.Y:
- [changes]

Task X.Z:
- [changes]

Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>
EOF
)"
```

---

## Safety Rules

- NEVER parallelize tasks that share files
- ALWAYS run full test suite after merge
- ALWAYS verify independence before dispatch
- If merge conflicts occur, resolve manually — don't force
- Max 3 parallel agents at once (to avoid context thrashing)
