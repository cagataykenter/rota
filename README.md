# Rota — Psychometric Campus Mobility Optimization

Personality-aware pedestrian routing for Boğaziçi University. Thesis project:
*"Agent-Based Psychometric Route Optimization."*

- **Author:** Çağatay Kenter
- **Defense:** June 2026
- **Stack:** Python 3.12 · Mesa 3.5 · NetworkX · OSMnx 2.x · FastAPI · Streamlit · Supabase (PostgreSQL + PostGIS)

---

## What's in here

| Path | What it is |
|---|---|
| `src/core/` | Persona model, MNL weight derivation, cost function, multi-modal graph |
| `src/routing/` | A* / Dijkstra and multi-modal pathfinding |
| `src/api/` | FastAPI (`app.py`) + Streamlit pilot app (`pilot_app.py`) + admin dashboard |
| `simulation/` | Mesa agent-based campus model + experiments |
| `analysis/` | Statistics and figure generation for the thesis |
| `scripts/` | Data download, simulation runners, participant code generator |
| `tests/` | 407 tests (unit + integration + property-based) |
| `thesis/` | Markdown source, generated PDFs, presentation, paper draft |
| `data/campus/` | Boğaziçi campus graph (740 nodes, 1,892 edges) |
| `supabase/migrations/` | Database schema (3 migrations) |

---

## Quickstart

### Prerequisites

- Python 3.12 (`.python-version` pins this)
- LibreOffice (only if you re-export the thesis to PDF)
- Supabase project (only for the field-pilot path; demo mode works without it)

### Install

```bash
# Bootstrap a venv with Python 3.12
/opt/homebrew/bin/python3.12 -m venv .venv
.venv/bin/python -m ensurepip --upgrade
.venv/bin/python -m pip install -e ".[dev]"
```

### Run the pilot app

**Demo mode** (no database required — fast for UX testing):

```bash
ROTA_DEMO=1 .venv/bin/python -m streamlit run src/api/pilot_app.py
```

Open http://localhost:8501 and click *Demo: Persona Grubu* or *Demo: Kontrol Grubu*.

**Field-study mode** (requires Supabase):

```bash
cp .env.example .env
# edit .env to set SUPABASE_URL, SUPABASE_SERVICE_KEY, GPS_AUTH_TOKEN, ADMIN_PASSWORD
set -a && source .env && set +a
.venv/bin/python -m streamlit run src/api/pilot_app.py
```

### Run the GPS ingest API (separate process)

The pilot app's GPS tracker POSTs to a FastAPI endpoint:

```bash
.venv/bin/python -m uvicorn src.api.app:app --reload --port 8000
# OpenAPI docs: http://localhost:8000/docs
```

### Run the admin dashboard

```bash
.venv/bin/python -m streamlit run src/api/admin_dashboard.py --server.port 8502
```

### Run tests

```bash
.venv/bin/python -m pytest             # full suite (~14s, 407 tests)
.venv/bin/python -m pytest tests/unit -q
.venv/bin/python -m pytest -m "not slow"
```

### Lint & format

```bash
.venv/bin/python -m ruff check src simulation tests
.venv/bin/python -m ruff format src simulation tests
```

---

## Environment variables

See `.env.example` for the full list. Required for field-study mode:

| Var | Purpose |
|---|---|
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_SERVICE_KEY` | Service-role key (writes participant data, never exposed to browser) |
| `API_BASE_URL` | Where the GPS tracker JS posts (default `http://localhost:8000`) |
| `GPS_AUTH_TOKEN` | Bearer token the tracker presents to the GPS endpoint |
| `ADMIN_PASSWORD` | Admin dashboard gate |
| `ROTA_DEMO` | `1`/`true` to enable demo mode (works without DB) |
| `MAPBOX_TOKEN` | Optional — defaults to CartoDB tiles, no token needed |

---

## Deploying for the field pilot

1. Generate participant codes and import to Supabase:
   ```bash
   .venv/bin/python scripts/generate_participant_codes.py --n 120
   ```
2. Apply migrations in `supabase/migrations/` via the Supabase SQL editor (in order).
3. Pick a host:
   - **Streamlit Community Cloud** — easiest; set env vars in the dashboard.
   - **Boğaziçi-hosted VPS** — preferred for KVKK (data stays in TR jurisdiction).
4. Run the pilot Streamlit and the FastAPI GPS endpoint as separate services. Set `API_BASE_URL` so the browser can reach the GPS endpoint over HTTPS.
5. Tighten CORS in `src/api/app.py` to your Streamlit origin before going live.

---

## Project status (2026-05-06)

- All 10 sprints complete; 407 tests passing
- Phase 1 survey done (26 responses, delta matrix 70% sign-confirmed, p=.047)
- Multi-modal extension shipped (5-layer graph, p-median scooter dock placement)
- Thesis v3 delivered to advisor 2026-04-28 (`thesis/pdf/thesis-v3-delivered-2026-04-28.docx`)
- **Next:** Phase 2 pilot deployment — see `tasks/sprint-08-field-study.md`

---

## Documentation

| File | Purpose |
|---|---|
| `CLAUDE.md` | Coding rules, tech stack, glossary, project structure |
| `decisions.md` | Architecture decision records (ADR-001 … ADR-006) |
| `improvements.md` | Tech-debt backlog (P0–P3) |
| `memory.md` | Session state (where we are right now) |
| `tasks/sprint-NN-*.md` | Sprint-by-sprint task lists |
| `thesis/` | The thesis itself |
