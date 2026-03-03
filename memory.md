# memory.md — Session State

> Last updated: 2026-03-03
> Current sprint: Sprint 1 — Foundations & Campus Graph
> Sprint status: Setting up project structure

---

## Current State

- Project initialized with directory structure, pyproject.toml, CLAUDE.md, decisions.md
- 10 sprints planned covering full 6-month thesis timeline
- 5 research agents completed: Mesa 3.x, Supabase+FastAPI, TIPI-TR instruments, OSM data extraction, LLM routing architecture
- Core cost function, persona model, graph module, routing module: all done
- Campus graph downloaded: 671 nodes, 1,696 edges, 54 stairways
- 98 tests passing
- Elevation data pending (need SRTM N41E029 DEM)

## Key Decisions Made

| ADR | Decision | Date |
|-----|----------|------|
| 001 | Mesa 3.x + NetworkX (not SUMO/MATSim) | 2026-03-03 |
| 002 | TIPI Turkish as primary instrument | 2026-03-03 |
| 003 | Supabase + FastAPI backend | 2026-03-03 |
| 004 | Python-only for thesis | 2026-03-03 |
| 005 | Streamlit + pydeck visualization | 2026-03-03 |
| 006 | KVKK 5-layer anonymization | 2026-03-03 |

## Research Findings Summary

- **Mesa 3.5.0** is latest. Requires Python ≥3.12. Network space wraps NetworkX natively. 5K agents on 500-node graph: 10-200ms/step.
- **Supabase**: PostGIS + pgRouting both available. Async Python SDK v2.x. RLS with consent enforcement at DB level. Full schema designed (6 table groups).
- **TIPI-TR**: α = .81-.86, best TIPI adaptation worldwide. 10 items. Scoring key: 5 traits, each 2 items (1 normal + 1 reversed). Normalize (raw-1)/6 to [0,1].
- **OSMnx 2.x**: Direct pipeline to NetworkX. **Target campus: Bogazici University** (South, North, Hisar, Ucaksavar — all in Bebek/Hisarüstü). Steep terrain (0-120m) ideal for elevation-dependent routing. Full code pipeline in docs/research/findings/osm-campus-graph-pipeline.md.
- **LLM Architecture**: GATSim (Apache 2.0) persona-conditioned agents with 2-tier memory. LLMTraveler confirms LLaMA 3.1 8B viable for route choice. Group-and-distill reduces 120K calls to ~1,200. Cost: ~$57-189 for full campaign. Hybrid: Ollama for dev, GPT-4o-mini Batch for experiments. Full doc in docs/research/findings/llm-routing-agent-architecture.md.

## Tech Stack (Confirmed)

- Python 3.12+, Mesa 3.5, NetworkX, OSMnx 2.x
- Supabase (PostgreSQL + PostGIS + pgRouting + Auth)
- FastAPI + sse-starlette
- Streamlit + pydeck + Plotly
- OpenAI API (GPT-4o-mini) for LLM re-ranking
- pytest + Hypothesis for testing
- ruff for linting, uv for packages

## Blockers

- None currently

## Next Steps

1. Download SRTM N41E029 DEM and add elevation to campus graph
2. Manual edge annotation for 15-20 key campus edges
3. Generate thesis figures (campus map + 3 routes for 3 personas)
4. Multi-modal layer (shuttle routes, scooter zones)
5. Begin Sprint 2 (synthetic agents on Mesa)
