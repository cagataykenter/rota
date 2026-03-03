# memory.md — Session State

> Last updated: 2026-03-03
> Current sprint: Sprint 9 — Analysis & Writing
> Sprint status: STARTING

---

## Current State

- Sprint 1 (Foundations): COMPLETE — MNL cost function, graph, A*, routing, thesis figures
- Sprint 2 (Synthetic Agents): COMPLETE — 2,000 agents, 30 baseline + 30 persona runs
- Sprint 3 (Psychometric Engine): COMPLETE — survey, classifier, LLM agent, API, DB schema
- Sprint 4 (LLM Integration): COMPLETE — LLM sim model, congestion, experiment framework
- Sprint 5 (Experiment 1): COMPLETE — 9/9 significant, Table 5.1, Istanbul feasibility
- Sprint 6 (Experiments 2-3): COMPLETE — Fleet -21.4%, congestion -17%, Ch.5 draft
- Sprint 7 (Pilot App): COMPLETE — Streamlit pilot app, admin dashboard, A/B, surveys
- Sprint 8 (Field Study): COMPLETE — GPS pipeline, synthetic data (80 pax), analysis (6 figs)
- 265 tests passing
- Chapters 3-5 drafted

## Sprint 8 Field Results (Synthetic)

| Metric | Control | Persona | Effect Size | Sig |
|--------|---------|---------|-------------|-----|
| Deviation | 0.64 ± 0.07 | 0.64 ± 0.08 | d=0.055 | ns |
| SUS | 48.9 ± 6.5 | 50.4 ± 6.3 | d=0.235 | ns |
| NPS | -32.4 | -2.8 | d=0.458 | ns |
| Satisfaction | 4.59 ± 0.39 | 5.14 ± 0.53 | d=1.169 | *** |
| Commercial | 4.17 ± 0.41 | 4.80 ± 0.44 | d=1.445 | *** |

87.5% post-survey response rate. 9,005 GPS points, 329 traces.

## Key Decisions Made

| ADR | Decision | Date |
|-----|----------|------|
| 001 | Mesa 3.x + NetworkX (not SUMO/MATSim) | 2026-03-03 |
| 002 | TIPI Turkish as primary instrument | 2026-03-03 |
| 003 | Supabase + FastAPI backend | 2026-03-03 |
| 004 | Python-only for thesis | 2026-03-03 |
| 005 | Streamlit + pydeck visualization | 2026-03-03 |
| 006 | KVKK 5-layer anonymization | 2026-03-03 |

## Next Steps

1. Sprint 9: Statistical analysis + thesis chapters 1, 2, 6, 7
2. Sprint 10: Thesis finalization + paper extraction + defense prep
