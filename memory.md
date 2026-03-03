# memory.md — Session State

> Last updated: 2026-03-03
> Current sprint: Sprint 4 — LLM Integration & Simulation Refinement
> Sprint status: COMPLETE

---

## Current State

- Sprint 1 (Foundations): COMPLETE — MNL cost function, graph, A*, routing, thesis figures
- Sprint 2 (Synthetic Agents): COMPLETE — 2,000 agents, 30 baseline + 30 persona simulation runs
- Sprint 3 (Psychometric Engine): COMPLETE — survey instrument, classifier, LLM agent, API, DB schema
- Sprint 4 (LLM Integration): COMPLETE — LLM simulation model, congestion, experiment framework, dashboard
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

## Next Steps

1. Download SRTM N41E029 DEM and add elevation to campus graph
2. Start Sprint 5: Experiment 1 (3-condition: baseline vs persona vs LLM)
3. Re-run simulations with elevation data for stronger persona differentiation
