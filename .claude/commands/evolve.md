# /evolve — Self-Improving Meta-Skill

> Capture learnings from the current session and update project knowledge files.
> The system gets better with every sprint.

---

## Trigger Conditions

Run this skill when ANY of these occur:

1. A sprint is completed
2. A bug took >2 attempts to fix
3. A new architectural pattern was established
4. A convention was discovered through practice
5. A tool/library gotcha was found (Mesa API, numpy pin, etc.)
6. A decision was made that should be recorded
7. A previously unknown project constraint was discovered
8. A performance optimization was found
9. A testing strategy proved effective (or ineffective)
10. The user explicitly says "evolve" or "capture learnings"

---

## Workflow

### Step 1: Reflection

Ask these questions about the current session:

1. **What patterns emerged?** → Candidates for CONVENTIONS or CLAUDE.md
2. **What decisions were made?** → Candidates for decisions.md
3. **What went wrong?** → Candidates for improvements.md
4. **What environment issues surfaced?** → Candidates for auto-memory
5. **What would I do differently?** → Prevention rules

### Step 2: File Update Protocol

For each learning, route it to the correct file:

| Learning Type | Target File | Action |
|--------------|-------------|--------|
| Coding pattern | CLAUDE.md (Conventions) | Add rule |
| Technical decision | decisions.md | Add ADR |
| Bug prevention | improvements.md | Add P0-P3 item |
| Environment fix | MEMORY.md (auto-memory) | Add note |
| Domain knowledge | CLAUDE.md (Glossary) | Add term |
| Anti-pattern | CLAUDE.md (Anti-Patterns) | Add rule |
| Library gotcha | MEMORY.md (Environment Notes) | Add note |

### Step 3: Update Files

For each identified learning:

1. Read the target file
2. Check if the learning already exists (no duplicates)
3. Add the learning in the appropriate section
4. Keep entries concise — one line if possible, max 3 lines

### Step 4: Sprint Retrospective (at sprint end)

At sprint completion, write a brief retrospective:

```markdown
### Sprint XX Retrospective

**What went well:**
- [1-3 items]

**What could improve:**
- [1-3 items]

**Key learnings:**
- [1-3 items with file references]
```

Add this to the sprint report (via `/report`).

---

## Examples of Learnings Worth Capturing

**Good (capture these):**
- "Mesa 3.5: use `get_model_vars_dataframe()` not `get_model_dataframe()`"
- "numpy <2.1 required on Python 3.12.3 arm64 — C-extension binaries missing"
- "pyarrow broken on this env — use CSV for data files"
- "K-shortest-paths on 730-node graph times out — use pairwise shortest path instead"
- "Graph has 6 disconnected components — always route within largest WCC"

**Bad (don't capture these):**
- "Fixed a typo" — too trivial
- "Used git commit" — obvious workflow
- "Read the file before editing" — already in CLAUDE.md

---

## Anti-Duplication Rule

Before adding any learning:
1. Search existing CLAUDE.md, decisions.md, improvements.md
2. Search MEMORY.md
3. If the learning already exists, skip or update the existing entry
4. Never create duplicate entries
