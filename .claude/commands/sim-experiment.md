# /sim-experiment — Simulation Experiment Runner

> Design, run, and analyze Mesa simulation experiments.
> Handles A/B comparisons (baseline vs persona-aware), multi-run campaigns, and statistical validation.

---

## When to Use

- Running baseline vs persona-aware simulation comparisons
- Executing multi-run campaigns (N=30+ for statistical power)
- Validating agent behavior against hypotheses
- Generating simulation results for thesis chapters

---

## Workflow

### Step 1: Experiment Design

Define the experiment:

```markdown
**Experiment**: [Name]
**Hypothesis**: [What we expect to observe]
**Independent Variable**: [What changes between conditions]
**Dependent Variables**: [What we measure]
**N runs per condition**: [30 minimum for statistical tests]
**Agent count**: [2,000 default]
**Simulation duration**: [7:00-19:00 default]
```

### Step 2: Configuration

Check/create experiment config in `simulation/experiments/`:

```python
EXPERIMENT = {
    "name": "experiment_name",
    "conditions": {
        "baseline": {"use_persona_routing": False},
        "persona": {"use_persona_routing": True},
    },
    "n_runs": 30,
    "n_agents": 2000,
    "trips_per_agent": 3,
    "seed_start": 1000,  # seeds: 1000..1029
}
```

### Step 3: Run Simulations

Execute using the simulation runner:

```bash
.venv/bin/python scripts/run_simulation.py \
    --experiment <name> \
    --condition baseline \
    --n-runs 30

.venv/bin/python scripts/run_simulation.py \
    --experiment <name> \
    --condition persona \
    --n-runs 30
```

**Performance notes:**
- 2,000 agents x 720 steps (12h) ~ 1.4M agent-steps per run
- Expect ~30-60s per run depending on graph size
- 30 runs ~ 15-30 min per condition

### Step 4: Statistical Analysis

For each dependent variable:

1. **Normality test**: Shapiro-Wilk on each condition
2. **Comparison test**:
   - Normal → independent samples t-test
   - Non-normal → Mann-Whitney U test
3. **Effect size**: Cohen's d (for t-test) or rank-biserial r (for U test)
4. **Confidence intervals**: 95% CI for mean difference

Report format:

| Metric | Baseline (mean +/- SD) | Persona (mean +/- SD) | Test | p-value | Effect Size |
|--------|----------------------|---------------------|------|---------|-------------|
| Avg walk time (s) | X +/- Y | X +/- Y | t(58) | p | d |
| Avg alignment | X +/- Y | X +/- Y | t(58) | p | d |
| Completion rate | X +/- Y | X +/- Y | t(58) | p | d |

### Step 5: Figures

Generate thesis-quality figures:

1. **Box plots**: Baseline vs Persona for each metric
2. **Distribution plots**: Histograms/KDE of walk times by condition
3. **Per-cluster analysis**: How do different persona clusters behave?
4. **Time series**: Active agents over simulated time

Save to `analysis/figures/` at 300 DPI, white background.

### Step 6: Save Results

```
simulation/output/
├── <experiment>/
│   ├── baseline/
│   │   ├── run_1000.csv
│   │   ├── run_1001.csv
│   │   └── ...
│   ├── persona/
│   │   ├── run_1000.csv
│   │   └── ...
│   ├── summary_stats.csv
│   └── statistical_tests.csv
```

---

## Key Metrics (Rota-Specific)

| Metric | Description | Expected Direction |
|--------|-------------|-------------------|
| avg_walk_time_s | Mean walking time per trip | Persona may be higher (scenic routes) |
| avg_distance_m | Mean route distance | Persona may be higher |
| avg_alignment | Mean persona-route alignment (1 - persona_cost) | Persona >> Baseline |
| completion_rate | Fraction of trips completed | Both ~1.0 |
| std_alignment | Alignment variance across agents | Persona > Baseline |
| cluster_alignment | Per-cluster mean alignment | All clusters improve with persona |

---

## Statistical Power

- N=30 runs per condition gives 80% power to detect Cohen's d >= 0.74
- For smaller effects, increase to N=50 or N=100
- Always report actual power alongside p-values
