# CLAUDE.md — Rota Project Rules

> Psychometric-aware campus mobility optimization platform.
> Thesis project: "Agent-Based Psychometric Route Optimization"
> Timeline: 6 months (Feb–Aug 2026) | Role: Builder + Researcher

---

## Tech Stack

| Layer | Tool | Version | Purpose |
|-------|------|---------|---------|
| Simulation | Mesa 3.x + NetworkX | 3.1+ | Agent-based campus model |
| Graph | OSMnx | 2.0+ | OSM data → NetworkX graph |
| API | FastAPI | 0.115+ | REST + SSE endpoints |
| Database | Supabase (PostgreSQL + PostGIS) | — | Storage, auth, spatial |
| LLM | OpenAI API (GPT-4o-mini) | — | Route re-ranking agent |
| Visualization | Streamlit + pydeck | — | Pilot app + dashboards |
| Analysis | pandas + scipy + matplotlib | — | Statistics + figures |
| Testing | pytest + Hypothesis | — | Unit + property-based |
| Package Manager | uv | — | Fast Python deps |
| Linting | ruff | 0.8+ | Format + lint |

**No TypeScript/Next.js** — thesis is Python-only for scientific computing ecosystem.

---

## Project Structure

```
rota/
├── src/                        # Source code
│   ├── core/                   # Cost function, persona model, graph utilities
│   ├── routing/                # A*, Dijkstra, multi-modal pathfinding
│   ├── agents/                 # Mesa agent definitions (Student, Vehicle, Shuttle)
│   ├── llm/                    # LLM re-ranking agent, prompt templates
│   └── api/                    # FastAPI app
│       ├── routers/            # Route endpoints
│       ├── middleware/         # Auth, logging
│       └── schemas/           # Pydantic models
├── simulation/                 # Mesa simulation models
│   ├── models/                 # CampusModel, FleetModel
│   ├── experiments/            # Experiment configs (A/B tests)
│   └── output/                 # Simulation results (gitignored)
├── data/                       # Data assets
│   ├── campus/                 # Campus graph JSON, building data
│   ├── osm/                    # Raw OSM extracts (gitignored)
│   ├── elevation/              # DEM tiles (gitignored)
│   └── surveys/                # Survey instruments + responses
├── analysis/                   # Thesis analysis pipeline
│   ├── figures/                # Generated figures (for thesis)
│   ├── tables/                 # Generated tables
│   └── statistics/             # Statistical test scripts
├── thesis/                     # Thesis document
│   ├── chapters/               # Chapter drafts
│   ├── figures/                # Thesis figures (curated from analysis/)
│   └── bibliography/           # BibTeX files
├── docs/                       # Project documentation
│   ├── research/findings/      # Structured research outputs
│   ├── reports/                # Sprint reports
│   └── architecture/           # Architecture docs
├── tasks/                      # Sprint files
├── scripts/                    # Utility scripts
├── tests/                      # Test suite
│   ├── unit/                   # Unit tests
│   ├── integration/            # Integration tests
│   └── property_based/         # Hypothesis tests
└── .claude/commands/           # Workflow skills
```

---

## Coding Conventions

### Python
- `from __future__ import annotations` at top of every file
- Type hints on ALL function signatures
- Google-style docstrings on **public functions only**
- Max **300 lines per file**, **50 lines per function**
- Early returns over deep nesting
- `ruff` for formatting + linting
- Named constants over magic numbers (especially cost function coefficients)

### Testing
- Naming: `test_<function>_<scenario>_<expected>`
- Coverage targets: **80% src/**, **90% simulation/**
- Property-based testing with Hypothesis for: cost function, persona generation, routing algorithms
- Test behavior, not implementation

### Git
- Conventional commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `sim:`, `chore:`
- Always: `Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>`
- Max 400 lines per PR
- No force push to main

---

## Domain Glossary

| Term | Definition |
|------|-----------|
| OCEAN | Big Five personality traits: Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism |
| TIPI | Ten-Item Personality Inventory (Gosling et al., 2003) |
| TIPI-TR | Turkish adaptation (Atak, 2013) — primary survey instrument |
| BFI-2-XS | 15-item Big Five Inventory (Cemalcilar et al., 2021) — backup instrument |
| BSSS-8 | Brief Sensation Seeking Scale (8 items) — measures sensation_seeking trait |
| MNL | Multinomial Logit — discrete choice model for route preference estimation |
| WeightConfig | Dataclass holding β₀ intercepts and γ matrix for MNL weight derivation |
| γ coefficient | Personality × attribute interaction coefficient — PRIMARY THESIS OUTPUT |
| Biogeme | Python library for MNL estimation from DCE survey data (Phase 2) |
| Persona | A psychometric profile vector (O, C, E, A, N, SS) mapped to routing weights via MNL |
| Cost Function | C(r, p) = Σ βₖ(p)·fₖ(r) — persona-weighted multi-objective route cost |
| Top-K | K candidate routes from A*/Dijkstra before LLM re-ranking |
| Re-ranker | LLM agent that re-ranks Top-K routes using qualitative context |
| Digital Twin | NetworkX graph model of campus (buildings as nodes, paths as edges) |
| Alignment Score | How well assigned route matches agent's persona preference profile |
| Deviation Score | D = 1 - (\|GPS ∩ Buffer\| / \|GPS\|) — route compliance metric |
| KVKK | Turkish Personal Data Protection Law (Law No. 6698) |
| IRB/Etik Kurul | University ethics board — approval required before field pilot |
| Mesa | Python agent-based modeling framework (v3.x) |
| SUS | System Usability Scale — post-study questionnaire |
| NPS | Net Promoter Score — "would you recommend?" metric |

---

## Core Equation (MNL Formulation)

```
C(r, p) = Σₖ βₖ(p)·fₖ(r)    (k = 1..8)

Where fₖ(r) is the cost-transformed attribute vector:
  f₁ = T(r)         travel time [0,1]
  f₂ = 1 - S(r)     scenic score (inverted: high scenic = low cost)
  f₃ = E(r)         elevation gain [0,1]
  f₄ = 1 - R(r)     reliability (inverted: high reliability = low cost)
  f₅ = K(r)         carbon emission [0,1]
  f₆ = W(r)         crowding level [0,1]
  f₇ = X(r)         weather exposure [0,1]
  f₈ = 1 - L(r)     safety lighting (inverted: well-lit = low cost)

Weight derivation (MNL): βₖ(p) = β₀ₖ + Σⱼ γₖⱼ · Ψⱼ
  p = (O, C, E, A, N, SS) — 6 personality traits
  β₀ = baseline intercepts (8 values)
  γ  = personality × attribute interaction matrix (8×6)
  Weights are floored at 1e-4 and normalized: Σβₖ = 1

Phase 1: γ from literature hypotheses (DEFAULT_CONFIG in persona.py)
Phase 2: γ estimated empirically via Biogeme from DCE survey data
```

---

## Key Files (Read Order)

1. `memory.md` — Where we are (session state)
2. `CLAUDE.md` — Rules (this file)
3. Active sprint file in `tasks/`
4. `improvements.md` — Don't repeat mistakes
5. `decisions.md` — Don't re-debate

---

## Target Campus

**Bogazici University** — Istanbul, Turkey
- **South Campus**: Historic main campus on Bosphorus hillside (Bebek)
- **North Campus**: Hisarüstü, newer buildings
- **Hisar Campus**: Between South and North
- **Ucaksavar Campus**: Adjacent area
- **Elevation**: 0–120m (steep hillside, many stairs/steps)
- **Bounding box**: `(29.0363, 41.0780, 29.0573, 41.0918)` (west, south, east, north)
- **Graph stats**: 671 nodes, 1,696 edges, 54 stairways, 103.67 km total

---

## Anti-Patterns

- **No scope creep into Istanbul city-scale** — that's Chapter 7: Future Work
- **No native mobile app** — Streamlit web app for pilot
- **No commercial features** — thesis instrument only
- **No over-engineering the graph** — 15-20 annotated edges suffice
- **No full 24-parameter personas** — OCEAN + 5 mobility items for thesis
- **Never commit data/ contents** — fetched via scripts, not git
- **Max 3 fix attempts** — if something fails 3 times, rethink
