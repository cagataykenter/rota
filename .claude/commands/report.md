# /report — Sprint Report Generator

> Generate a structured sprint report at sprint completion.

---

## Prerequisites

- Sprint must be complete (all tasks checked)
- Run in parallel with `/evolve` at sprint end

---

## Workflow

### Step 1: Gather Data

Collect from git and project state:

```bash
# Commits in this sprint
git log --oneline --since="<sprint start date>"

# Files changed
git diff --stat <sprint start commit>..HEAD

# Test count
.venv/bin/python -m pytest tests/ --co -q 2>/dev/null | tail -1
```

### Step 2: Generate Report

Create `docs/reports/sprint-XX-report.md` with this structure:

```markdown
# Sprint XX Report — [Sprint Name]

**Date**: YYYY-MM-DD
**Goal**: [One-line sprint goal from sprint file]
**Status**: Complete

---

## What Was Built

### Task X.1 — [Title]
- [What was implemented]
- [Key design decisions]
- Files: `path/to/file.py`

### Task X.2 — [Title]
- [What was implemented]
- Files: `path/to/file.py`

[... repeat for each task ...]

---

## Metrics

| Metric | Value |
|--------|-------|
| Tasks completed | X/Y |
| Tests added | +N (total: M) |
| Files changed | N |
| Lines added/removed | +A / -R |

---

## Architecture Decisions

- [Any ADRs created this sprint]
- [Key technical choices made]

---

## Key Code Patterns

- [Notable patterns introduced]
- [Reusable abstractions created]

---

## Figures Generated

- [List any figures created in analysis/figures/]

---

## Next Sprint Preview

Sprint XX+1 — [Name]
- [Key goals]
- [Dependencies on this sprint's work]
```

### Step 3: Commit Report

```bash
git add docs/reports/sprint-XX-report.md
git commit -m "$(cat <<'EOF'
docs: Sprint XX report — [Sprint Name]

Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>
EOF
)"
```

---

## Quality Standards

- Concrete, not vague — name specific files, functions, test counts
- Include metrics — numbers tell the story
- Link to figures — reference generated analysis outputs
- Be honest about gaps — note deferred items or known issues
