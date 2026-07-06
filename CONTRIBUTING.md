# Contributing & Reproducing

This repository is a research + engineering project. The environment is fully
pinned, so a clean checkout reproduces the same results.

## Prerequisites

- [`uv`](https://docs.astral.sh/uv/) (manages Python itself — you do **not** need
  a system Python 3.12; `uv` installs the pinned interpreter from `.python-version`)
- Git

## Setup (reproducible)

```bash
git clone https://github.com/cagataykenter/rota.git
cd rota
make setup          # == uv sync --extra dev  → installs Python 3.12 + locked deps
```

Determinism comes from three files: **`.python-version`** (interpreter), **`uv.lock`**
(exact dependency graph), and fixed RNG seeds (`random_state=42`) in the simulation
and calibration code.

## Everyday tasks

```bash
make test           # fast suite: unit + property-based (integration/slow excluded)
make test-all       # full 407-test suite
make lint           # ruff check
make format         # ruff format (write)
make check          # exactly what CI runs: lint + format-check + test
make demo           # Streamlit pilot app, demo mode (no DB, no keys)
make reproduce      # re-run the multi-modal simulation experiment
make help           # list all targets
```

## Reproducing the results

The campus graph and synthetic personas are tracked under `data/campus/`, so the
simulation experiments run offline:

```bash
make reproduce                                   # multi-modal experiment (Exp 4)
uv run python -m simulation.experiments.multimodal_experiment
```

Statistical analysis and thesis figures/tables are generated from `analysis/`.
The Phase-1 human survey path (Supabase-backed) is optional and documented in
[`.env.example`](.env.example) and [`docs/deployment/PILOT_DEPLOYMENT.md`](docs/deployment/PILOT_DEPLOYMENT.md).

## Conventions

- **Style:** `ruff` (lint + format). `src/` and `simulation/` are held to the full
  ruleset; one-off `scripts/` and `analysis/` utilities are scope-relaxed in
  `pyproject.toml` (`[tool.ruff.lint.per-file-ignores]`).
- **Types:** `from __future__ import annotations` + type hints on all signatures.
- **Size limits:** ≤ 300 lines per file, ≤ 50 lines per function.
- **Tests:** `test_<function>_<scenario>_<expected>`; property-based (Hypothesis)
  for the cost function, persona generation, and routing.
- **Commits:** [Conventional Commits](https://www.conventionalcommits.org/)
  (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `sim:`, `chore:`).
- **Hooks (optional):** `uv run pre-commit install` to run ruff on every commit.

## CI

Every push/PR runs `.github/workflows/ci.yml`: `ruff check` + `ruff format --check`
+ the fast test suite on Python 3.12. Keep it green.
