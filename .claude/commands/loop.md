# /loop — Master Orchestrator

> Entry point for every development session. Bootstraps context, runs sprint tasks, terminates cleanly.

---

## Workflow

### Phase 1: Bootstrap (READ ONLY — never skip)

Read these files in order. Do NOT start work until all are loaded:

1. `memory.md` — where we are (sprint status, blockers, decisions)
2. `CLAUDE.md` — rules (coding conventions, domain glossary, anti-patterns)
3. Active sprint file in `tasks/` — what to do next
4. `improvements.md` — don't repeat mistakes
5. `decisions.md` — don't re-debate settled decisions

Summarize in 3-5 bullet points:
- Current sprint + completion %
- Next unchecked task(s)
- Any blockers or open questions
- Environment notes (numpy pin, pyarrow issues, etc.)

### Phase 2: Sprint Execution

Run `/sprint` to execute tasks from the active sprint file.

**Task selection rules:**
- Pick the next unchecked task in order
- If multiple tasks are independent, consider `/parallel`
- If a task requires domain research, run `/research` first

**Inner loop (per task):**
1. Implement the change
2. Run relevant tests: `.venv/bin/python -m pytest tests/ -v`
3. Fix any failures (max 3 attempts, then rethink)
4. Commit with conventional format

### Phase 3: Session Termination

When the user says "done", "stop", "termin", or explicitly ends the session:

Run `/termin` to save state properly.

### Phase 4: Report + Evolve (at sprint completion)

When all tasks in a sprint are checked off:

1. Run `/report` to generate sprint report (parallel with evolve)
2. Run `/evolve` to capture learnings (parallel with report)
3. Update `memory.md` with new sprint status
4. Tell user to run `/compact` and restart `/loop`

---

## Decision Tree

```
Session Start
  ↓
Bootstrap (read 5 files)
  ↓
Any unchecked tasks? ──No──→ Sprint complete → /report + /evolve
  ↓ Yes
Tasks independent? ──Yes──→ /parallel
  ↓ No
Need research? ──Yes──→ /research → return
  ↓ No
/sprint (sequential execution)
  ↓
User says stop? ──Yes──→ /termin
  ↓ No
Loop back to task check
```

---

## Safety Rules

- NEVER skip the bootstrap. Reading memory.md prevents duplicate work.
- NEVER start a task without reading the sprint file first.
- NEVER force push to main.
- Always commit with `Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>`
- Max 400 lines per commit diff.
