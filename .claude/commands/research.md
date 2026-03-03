# /research — Domain & Technical Research

> Structured research for domain questions, library evaluation, and methodology validation.
> Produces findings files in `docs/research/findings/`.

---

## When to Use

- A task requires domain knowledge not yet in the project
- Evaluating a library, framework, or methodology
- Validating a scientific approach (statistical tests, survey design, etc.)
- The professor raises a question requiring literature backing
- A technical approach needs benchmarking or comparison

---

## Workflow

### Step 1: Define the Question

State the research question clearly:
- "How does Mesa 3.5 handle network-based agent movement?"
- "What is the standard approach for MNL estimation from DCE data?"
- "Which Python library best fits Biogeme vs PyLogit for discrete choice?"

### Step 2: Search

Use available tools in priority order:

1. **WebSearch** — for recent documentation, papers, tutorials
2. **WebFetch** — for specific URLs (docs pages, GitHub READMEs)
3. **HuggingFace tools** — for ML/NLP papers and models
4. **Codebase search** — check if the answer is already in `docs/research/findings/`

Search strategy:
- Start broad, narrow down
- Cross-reference at least 2 sources
- Prefer official docs > blog posts > forum answers
- Note version numbers — libraries change fast

### Step 3: Synthesize

Create a finding file at `docs/research/findings/YYYY-MM-DD-slug.md`:

```markdown
# [Research Question Title]

**Date**: YYYY-MM-DD
**Context**: [Why this question matters for the thesis]
**Status**: Complete | Needs Follow-up

---

## Question

[Clear statement of what we're investigating]

## Findings

### [Subtopic 1]
- [Key finding with source reference]
- [Practical implication for Rota]

### [Subtopic 2]
- [Key finding]
- [Code example if applicable]

---

## Key Parameters

| Parameter | Value | Source |
|-----------|-------|--------|
| [name] | [value] | [reference] |

---

## Methodology

[How the research was conducted — search terms, sources consulted]

## Sources

1. [Author/Org. "Title." URL. Accessed YYYY-MM-DD.]
2. [...]

---

## Implications for Rota

- [How this affects our implementation]
- [Specific code changes or decisions needed]
- [Any follow-up research required]

## Open Questions

- [Remaining unknowns]
```

### Step 4: Integrate

After creating the finding file:

1. If a decision is needed → add ADR to `decisions.md`
2. If domain terms were learned → add to CLAUDE.md glossary
3. If implementation approach is clear → return to `/sprint` and continue
4. If the finding changes existing code → note specific files and changes needed

---

## Research Domains (Rota-Specific)

| Domain | Key Topics |
|--------|-----------|
| Psychometrics | OCEAN, TIPI-TR, BFI-2-XS, BSSS-8, trait validation |
| Discrete Choice | MNL, DCE, Biogeme, stated preference surveys |
| Campus Mobility | Pedestrian routing, accessibility, wayfinding |
| Agent-Based Modeling | Mesa 3.x, calibration, validation, sensitivity analysis |
| Graph Theory | NetworkX, OSMnx, shortest paths, centrality |
| Survey Design | IRB/Etik Kurul, KVKK compliance, Likert scales |
| Statistics | t-tests, effect sizes, ANOVA, regression, power analysis |

---

## Quality Rules

- Every claim needs a source
- Distinguish between "confirmed" and "likely" findings
- Note library version numbers — APIs change
- If a finding contradicts existing project assumptions, flag it prominently
- Keep findings actionable — "so what?" for each point
