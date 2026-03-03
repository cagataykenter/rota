# /thesis-figure — Thesis Figure Generator

> Generate publication-quality figures for thesis chapters.
> All figures: 300 DPI, white background, matplotlib/seaborn, saved to analysis/figures/.

---

## When to Use

- A sprint task requires generating a thesis figure
- Updating existing figures after data/model changes
- Preparing figures for a specific thesis chapter

---

## Figure Standards

### Technical Requirements
- **DPI**: 300 (print quality)
- **Background**: White (`fig.patch.set_facecolor("white")`)
- **Format**: PNG (for thesis) + PDF (for LaTeX if needed)
- **Font size**: 10-12pt for labels, 14-16pt for titles
- **Color palette**: Consistent across all figures
- **Save path**: `analysis/figures/<descriptive_name>.png`

### Style Rules
- No chart junk — minimize gridlines, remove unnecessary borders
- Label all axes with units
- Include legend when >1 series
- Use colorblind-friendly palettes when possible
- Title should be descriptive but concise
- Add figure number comment in script: `# Figure X.Y — Description`

---

## Figure Catalog

### Chapter 3 — Methodology

| Figure | Script | Description |
|--------|--------|-------------|
| 3.1 | `visualize_persona_routes.py` | Persona route comparison (3-panel map) |
| 3.2 | `visualize_persona_routes.py` | Weight radar charts by persona type |
| 3.3 | `visualize_persona_routes.py` | Gamma matrix heatmap |
| 3.4 | `generate_synthetic_personas.py` | Persona cluster distribution (5 radar charts) |
| 3.5 | `generate_synthetic_personas.py` | Persona trait space scatter plots |

### Chapter 4 — Simulation Results

| Figure | Script | Description |
|--------|--------|-------------|
| 4.1 | TBD | Baseline vs Persona walk time box plots |
| 4.2 | TBD | Alignment score distribution by condition |
| 4.3 | TBD | Per-cluster alignment comparison |
| 4.4 | TBD | Active agents over time (time series) |
| 4.5 | TBD | Route diversity visualization |

### Chapter 5 — Survey & Validation

| Figure | Script | Description |
|--------|--------|-------------|
| 5.1 | TBD | Survey response distributions |
| 5.2 | TBD | Empirical vs literature gamma comparison |
| 5.3 | TBD | SUS/NPS scores |

---

## Workflow

### Step 1: Identify Figure

- What chapter is this for?
- What data does it show?
- Does a script already exist or need creation?

### Step 2: Create/Update Script

Scripts live in `scripts/` and follow this pattern:

```python
#!/usr/bin/env python3
"""Generate Figure X.Y — [Description]."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.pyplot as plt
import numpy as np

# ... data loading and processing ...

def main() -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    fig.patch.set_facecolor("white")

    # ... plotting ...

    out = Path("analysis/figures/figure_name.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"Saved: {out}")
    plt.close()

if __name__ == "__main__":
    main()
```

### Step 3: Generate and Verify

```bash
.venv/bin/python scripts/<figure_script>.py
```

Open the generated figure and verify:
- Labels readable
- Colors distinguishable
- Data correctly represented
- No clipping or overlap

### Step 4: Register

Update the figure catalog above and in the sprint report.

---

## Color Palette (Consistent)

```python
CLUSTER_COLORS = ["#e74c3c", "#2ecc71", "#3498db", "#f39c12", "#9b59b6"]
CONDITION_COLORS = {"baseline": "#95a5a6", "persona": "#3498db"}
TRAIT_COLORS = {
    "O": "#e74c3c", "C": "#2ecc71", "E": "#3498db",
    "A": "#f39c12", "N": "#9b59b6", "SS": "#1abc9c",
}
```
