# /audit — Code Quality Audit

> 4-phase product audit adapted for thesis-grade Python codebase.
> Scores across categories, identifies gaps, produces improvement roadmap.

---

## Workflow

### Phase 1: Orientation

Read and understand current project state:
1. `CLAUDE.md` — rules and conventions
2. `memory.md` — current sprint status
3. `improvements.md` — known debt
4. `decisions.md` — settled decisions

### Phase 2: Category Audit

Score each category 1-10 with evidence:

| # | Category | What to Check |
|---|----------|--------------|
| 1 | **Code Quality** | Ruff clean? Type hints? Max line limits? Named constants? |
| 2 | **Test Coverage** | 80% src/, 90% simulation/? Property-based tests? Edge cases? |
| 3 | **Documentation** | CLAUDE.md current? Docstrings on public functions? Research findings? |
| 4 | **Architecture** | Clean module boundaries? No circular imports? <300 lines/file? |
| 5 | **Data Pipeline** | Graph download reproducible? Scripts idempotent? Config files valid? |
| 6 | **Simulation** | Mesa model correct? Agents well-defined? Experiments reproducible? |
| 7 | **Thesis Readiness** | Figures publication-quality? Stats correct? Methods documented? |
| 8 | **Git Hygiene** | Conventional commits? No large files? .gitignore complete? |
| 9 | **Environment** | Dependencies pinned? venv reproducible? Scripts portable? |
| 10 | **Security/Privacy** | KVKK compliance? No PII in code? Anonymization ready? |

### Phase 3: Cross-Cutting Analysis

Look for patterns across categories:
- Which areas are consistently strong (8+)?
- Which areas need attention (<6)?
- Are there systemic issues (e.g., missing tests in all new modules)?

### Phase 4: Improvement Roadmap

Produce a prioritized list:

```markdown
## Audit Results — YYYY-MM-DD

**Overall Score**: X.X / 10

### Scores by Category
| Category | Score | Key Issue |
|----------|-------|-----------|
| Code Quality | X/10 | [main finding] |
| ... | ... | ... |

### Priority Improvements

#### P0 — Critical (fix this sprint)
- [ ] [Issue]: [specific fix with file path]

#### P1 — Important (fix next sprint)
- [ ] [Issue]: [specific fix]

#### P2 — Nice to Have (backlog)
- [ ] [Issue]: [specific fix]

#### P3 — Future (thesis defense prep)
- [ ] [Issue]: [specific fix]
```

Update `improvements.md` with any new items found.

---

## Scoring Guide

| Score | Meaning |
|-------|---------|
| 9-10 | Excellent — thesis defense ready |
| 7-8 | Good — minor gaps, production-worthy |
| 5-6 | Adequate — functional but needs polish |
| 3-4 | Weak — significant gaps |
| 1-2 | Critical — blocking thesis progress |

**Target: 8/10 average across all categories.**
