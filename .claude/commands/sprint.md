# /sprint — Sprint Execution

> Execute tasks from the active sprint file. Inner loop: implement, test, fix, commit.

---

## Prerequisites

- Bootstrap must be complete (memory.md, CLAUDE.md, sprint file all read)
- If not bootstrapped, run `/loop` first

---

## Workflow

### Step 1: Task Selection

1. Read the active sprint file from `tasks/`
2. Find the first unchecked task (`- [ ]`)
3. If multiple unchecked tasks exist and are independent, suggest `/parallel`
4. Announce: "Starting task X.Y — [title]"

### Step 2: Implementation

For each task:

1. **Read before write** — understand existing code before modifying
2. **Implement** the change following CLAUDE.md conventions:
   - `from __future__ import annotations` at top
   - Type hints on all signatures
   - Max 300 lines/file, 50 lines/function
   - Named constants over magic numbers
3. **Write tests** following `test_<function>_<scenario>_<expected>` naming
4. **Run tests**:
   ```bash
   .venv/bin/python -m pytest tests/unit/ -v        # unit tests
   .venv/bin/python -m pytest tests/property_based/ -v  # property tests
   ```
5. **Fix failures** (max 3 attempts per approach, then rethink)

### Step 3: Commit

Once tests pass:

```bash
git add <specific files>
git commit -m "$(cat <<'EOF'
<type>(<scope>): <description>

- Detail 1
- Detail 2

Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>
EOF
)"
```

**Commit types:** `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `sim:`, `chore:`

### Step 4: Update Sprint File

Check off completed subtasks in the sprint file:
- `- [ ]` → `- [x]`

### Step 5: Next Task or Stop

- If more unchecked tasks → repeat from Step 1
- If user says "go on" → continue to next task
- If user says "stop" / "done" / "termin" → run `/termin`
- If sprint complete → announce and suggest `/report` + `/evolve`

---

## Task Type Guides

### Code Task (feat/fix/refactor)
1. Read target files
2. Plan changes (consider plan mode for multi-file changes)
3. Implement + test + commit

### Test Task
1. Read the code being tested
2. Write tests covering happy path, edge cases, error cases
3. Run full test suite to check for regressions

### Script Task (scripts/)
1. Create script with proper `#!/usr/bin/env python3` header
2. Add `sys.path.insert(0, str(Path(__file__).resolve().parent.parent))`
3. Test by running: `.venv/bin/python scripts/<name>.py`

### Figure Task (analysis/)
1. Create/update script in `scripts/`
2. Generate to `analysis/figures/` at 300 DPI
3. White background, publication quality
4. Verify output visually

### Simulation Task
1. Configure experiment in `simulation/experiments/`
2. Run simulation
3. Save results to `simulation/output/`
4. Generate figures + statistical analysis

---

## Failure Protocol

If a test fails 3 times with the same approach:
1. Stop and summarize what's happening
2. Consider alternative approaches
3. Check if the issue is environmental (numpy pin, Mesa API, etc.)
4. Ask user for guidance if stuck
