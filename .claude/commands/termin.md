# /termin — Session Termination

> Save all session state before ending. Ensures continuity across sessions.

---

## Workflow

### Step 1: State Capture

Gather current session state:
- What sprint is active and completion %
- Which tasks were completed this session
- Which task is next
- Any blockers, open questions, or decisions made
- Any environment issues discovered

### Step 2: Update memory.md

Edit `memory.md` with:

```markdown
## Sprint Status
- Sprint N (Name): XX% complete
- Completed this session: Task X.Y, X.Z
- Next: Task X.W — [description]
- Blockers: [any blockers]

## Session Notes
- [Key decisions or discoveries from this session]
- [Environment issues if any]
```

### Step 3: Update Auto-Memory

Update `.claude/projects/.../memory/MEMORY.md` with any persistent knowledge:
- New architecture decisions
- Environment fixes discovered
- File paths for new modules
- Test count updates
- Sprint status changes

### Step 4: Update Sprint File

Ensure all completed task checkboxes are marked `[x]` in the sprint file.

### Step 5: Commit State

```bash
git add memory.md tasks/<active-sprint>.md
git commit -m "$(cat <<'EOF'
docs: update session state — Sprint N at XX%

- Completed: Task X.Y, X.Z
- Next: Task X.W

Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>
EOF
)"
```

### Step 6: Summary

Output a concise session summary:

```
=== Session Complete ===
Sprint: N — Name (XX%)
Completed:
  - Task X.Y: [what was done]
  - Task X.Z: [what was done]
Next session:
  - Task X.W: [what to do]
Tests: XXX passing
Blockers: [none | description]
```

### Step 7: Compact Instruction

Tell the user:
> Run `/compact` to compress context, then `/loop` to start the next session.

---

## Rules

- NEVER skip memory.md update — this is how continuity works
- NEVER leave uncommitted work without noting it in memory.md
- ALWAYS update the test count in auto-memory
- If the sprint is complete, note it and identify the next sprint
