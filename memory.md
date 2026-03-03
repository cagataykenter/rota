# memory.md — Session State

> Last updated: 2026-03-03
> Current sprint: Sprint 7 — Pilot App
> Sprint status: STARTING

---

## Current State

- Sprint 1 (Foundations): COMPLETE — MNL cost function, graph, A*, routing, thesis figures
- Sprint 2 (Synthetic Agents): COMPLETE — 2,000 agents, 30 baseline + 30 persona simulation runs
- Sprint 3 (Psychometric Engine): COMPLETE — survey instrument, classifier, LLM agent, API, DB schema
- Sprint 4 (LLM Integration): COMPLETE — LLM simulation model, congestion, experiment framework, dashboard
- Sprint 5 (Experiment 1): COMPLETE — 9/9 tests significant, Table 5.1, 5 figures, Istanbul feasibility
- Sprint 6 (Experiments 2-3): COMPLETE — Fleet wait -21.4%, congestion -17%, serendipity 3.1%, Ch.5 draft
- Campus graph: 740 nodes, 1,892 edges, 84 stairways (from GraphML with type-safe loader)
- 265 tests passing (unit + property-based + integration)
- Chapter 4 first draft written
- Elevation data still pending (need SRTM N41E029 DEM)

## Key Decisions Made

| ADR | Decision | Date |
|-----|----------|------|
| 001 | Mesa 3.x + NetworkX (not SUMO/MATSim) | 2026-03-03 |
| 002 | TIPI Turkish as primary instrument | 2026-03-03 |
| 003 | Supabase + FastAPI backend | 2026-03-03 |
| 004 | Python-only for thesis | 2026-03-03 |
| 005 | Streamlit + pydeck visualization | 2026-03-03 |
| 006 | KVKK 5-layer anonymization | 2026-03-03 |

## Simulation Results (Sprint 2)

| Metric | Baseline (30 runs) | Persona (30 runs) | Cohen's d |
|--------|--------------------|--------------------|-----------|
| Avg walk time | 2073.9 ± 13.7s | 2094.2 ± 13.6s | 1.49 |
| Avg alignment | 0.7214 ± 0.0003 | 0.7245 ± 0.0003 | 10.30 |
| Agent alignment (pooled) | 0.7214 | 0.7245 | 0.15 |

All tests p < 0.001. Effect size modest without elevation data.

## Blockers

- Elevation data: SRTM N41E029 DEM not downloaded (elevation_min/max = 0)
  - Without elevation, the elevation gain attribute is inactive, reducing persona differentiation
  - This is the single biggest factor limiting alignment improvement

## Sprint 5 Results (Experiment 1)

| Metric | Baseline | Persona | Cohen's d | Sig |
|--------|----------|---------|-----------|-----|
| Walk time (run) | 2073.9 ± 13.5s | 2094.2 ± 13.4s | 1.488 | *** |
| Alignment (run) | 0.7214 ± 0.0003 | 0.7245 ± 0.0003 | 10.301 | *** |
| Agent alignment | 0.7214 ± 0.0145 | 0.7245 ± 0.0253 | 0.149 | *** |
| Reserved cluster | 0.7214 | 0.7499 | 1.563 | *** |

Istanbul feasibility: 50-node graph, comparable diversity (5 unique routes each).

## Next Steps

1. Download SRTM N41E029 DEM and add elevation to campus graph
2. Execute Sprint 6: Experiments 2-3 (weather, LLM, time-of-day)
3. Re-run simulations with elevation data for stronger persona differentiation
