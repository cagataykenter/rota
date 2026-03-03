# /sim-res — Simulation Research & Validation

> Research Mesa 3.x patterns, agent behavior validation, calibration methods,
> and sensitivity analysis approaches for the campus ABM.

---

## When to Use

- Investigating Mesa 3.x API patterns or best practices
- Validating agent behavior against real-world data
- Designing calibration or sensitivity analysis experiments
- Reviewing ABM literature for thesis methodology

---

## Research Topics

### Mesa 3.x Patterns

| Topic | Key Questions |
|-------|--------------|
| Agent scheduling | How to implement priority-based stepping? |
| Data collection | Best practices for model-level vs agent-level metrics? |
| Network space | How to use Mesa's built-in NetworkGrid vs raw NetworkX? |
| Batch running | How to run parameter sweeps efficiently? |
| Visualization | Mesa's built-in visualization vs custom Streamlit? |

### Validation Methods

| Method | Description | When to Use |
|--------|-------------|-------------|
| Face validation | Expert review of model behavior | Early development |
| Trace validation | Compare agent paths to GPS traces | After field pilot |
| Statistical validation | Compare distributions to survey data | After survey collection |
| Sensitivity analysis | Vary parameters, measure output change | Before thesis defense |

### Calibration Approaches

| Approach | Description |
|----------|-------------|
| Manual calibration | Adjust gamma matrix based on literature |
| Biogeme estimation | MNL from DCE survey data (Phase 2) |
| ABC (Approximate Bayesian) | If survey data is limited |
| Grid search | Parameter sweep over gamma values |

---

## Workflow

### Step 1: Define Research Question

State clearly:
- What aspect of the simulation needs investigation?
- What would a good answer look like?
- How does this connect to the thesis?

### Step 2: Search

1. **WebSearch**: Mesa documentation, ABM validation papers
2. **WebFetch**: Specific docs pages, GitHub issues
3. **HuggingFace**: Related papers on agent-based mobility
4. **Codebase**: Check existing `docs/research/findings/`

### Step 3: Document

Create finding file at `docs/research/findings/YYYY-MM-DD-slug.md` following the `/research` template.

### Step 4: Implement

If the research yields actionable changes:
1. Update relevant simulation code
2. Run tests: `.venv/bin/python -m pytest tests/ -v`
3. Commit with `sim:` prefix

---

## Key References

- Mesa 3.x docs: https://mesa.readthedocs.io/
- ABM validation: Wilensky & Rand (2015) "An Introduction to ABM"
- MNL estimation: Biogeme docs: https://biogeme.epfl.ch/
- Campus mobility: Relevant papers in `docs/research/findings/`

## Mesa 3.5 Gotchas (from experience)

- Use `super().__init__()` not `super().__init__(seed=...)` — seed is deprecated
- Use `get_model_vars_dataframe()` not `get_model_dataframe()`
- `self.agents` returns an AgentSet — iterate or call `.do("step")`
- DataCollector `agent_reporters` with lambdas: use `lambda a: ...` pattern
- Network-based agents: can use NetworkX directly, Mesa NetworkGrid is optional
