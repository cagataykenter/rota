# Sprint 3 — Psychometric Engine & LLM Agent

> **Goal**: Build the survey instrument, persona classifier, and LLM routing re-ranker.
> **Duration**: ~2 weeks (Month 2, Weeks 1-2)
> **Depends on**: Sprint 2
> **Status**: COMPLETE
> **Phase**: 2 — Psychometric Engine

## Tasks

### 3.1 — Survey Instrument Implementation
- [x] Implement TIPI-TR (10 items) with scoring logic
- [x] Implement 5 mobility supplement questions (7-point Likert)
- [x] Build Streamlit survey form (mobile-friendly)
- [x] Implement OCEAN score calculation from TIPI-TR responses
- [x] Implement persona weight derivation from survey scores
- [x] Test: survey → OCEAN → weights → cost function pipeline end-to-end
- [x] Validate: scoring matches published TIPI-TR methodology

### 3.2 — Persona Classifier
- [x] Implement K-means persona clustering from OCEAN vectors
- [x] Define 5 canonical persona archetypes with names and descriptions
- [x] Implement real-time persona assignment from survey responses
- [x] Store persona assignments in Supabase
- [x] Test: new survey response → persona cluster assignment in <1s

### 3.3 — LLM Re-Ranking Agent
- [x] Design system prompt for campus mobility agent
- [x] Design context injection format (weather, time, persona, events, top-K routes)
- [x] Implement top-K route generation (from Sprint 1 A* pathfinder)
- [x] Implement LLM re-ranking call (GPT-4o-mini)
- [x] Implement structured output parsing (ranked list + justifications)
- [x] Add response logging for reproducibility
- [x] Test: LLM re-ranks 5 routes based on context (rain → covered route for neurotic user)
- [x] Test: temperature=0 produces deterministic outputs

### 3.4 — Supabase Schema Implementation
- [x] Create users table (auth + persona profile)
- [x] Create survey_responses table
- [x] Create campus_graph tables (nodes, edges, modality_layers)
- [x] Create routes table (computed routes + costs)
- [x] Create simulation_runs table (experiment configs + results)
- [x] Enable PostGIS extension
- [x] Implement RLS policies
- [x] Run migration scripts

### 3.5 — FastAPI Endpoints
- [x] POST /api/v1/survey — Submit survey, return persona profile
- [x] POST /api/v1/route/suggest — Input: origin, destination, persona. Output: top-3 routes
- [x] GET /api/v1/campus/graph — Return campus graph data
- [x] GET /api/v1/campus/buildings — Return building list
- [x] Add Swagger/ReDoc documentation
- [x] Test: end-to-end survey → persona → route suggestion flow

### 3.6 — Chapter 4 First Draft
- [x] Write psychometric framework section
- [x] Document survey instrument (TIPI-TR + mobility supplements)
- [x] Document cost function derivation with mathematical notation
- [x] Document LLM agent architecture (deterministic + probabilistic separation)
- [x] Save to `thesis/chapters/chapter-04-draft.md`

## Validation
- Survey completion time <3 minutes (measure with 5 test runs)
- OCEAN scoring matches published TIPI-TR methodology
- LLM re-ranker produces contextually appropriate re-rankings
- API response time <2s for route suggestions
- Full pipeline: survey → persona → route → LLM re-rank works end-to-end
