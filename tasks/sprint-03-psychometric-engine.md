# Sprint 3 — Psychometric Engine & LLM Agent

> **Goal**: Build the survey instrument, persona classifier, and LLM routing re-ranker.
> **Duration**: ~2 weeks (Month 2, Weeks 1-2)
> **Depends on**: Sprint 2
> **Status**: Planned
> **Phase**: 2 — Psychometric Engine

## Tasks

### 3.1 — Survey Instrument Implementation
- [ ] Implement TIPI-TR (10 items) with scoring logic
- [ ] Implement 5 mobility supplement questions (7-point Likert)
- [ ] Build Streamlit survey form (mobile-friendly)
- [ ] Implement OCEAN score calculation from TIPI-TR responses
- [ ] Implement persona weight derivation from survey scores
- [ ] Test: survey → OCEAN → weights → cost function pipeline end-to-end
- [ ] Validate: scoring matches published TIPI-TR methodology

### 3.2 — Persona Classifier
- [ ] Implement K-means persona clustering from OCEAN vectors
- [ ] Define 5 canonical persona archetypes with names and descriptions
- [ ] Implement real-time persona assignment from survey responses
- [ ] Store persona assignments in Supabase
- [ ] Test: new survey response → persona cluster assignment in <1s

### 3.3 — LLM Re-Ranking Agent
- [ ] Design system prompt for campus mobility agent
- [ ] Design context injection format (weather, time, persona, events, top-K routes)
- [ ] Implement top-K route generation (from Sprint 1 A* pathfinder)
- [ ] Implement LLM re-ranking call (GPT-4o-mini)
- [ ] Implement structured output parsing (ranked list + justifications)
- [ ] Add response logging for reproducibility
- [ ] Test: LLM re-ranks 5 routes based on context (rain → covered route for neurotic user)
- [ ] Test: temperature=0 produces deterministic outputs

### 3.4 — Supabase Schema Implementation
- [ ] Create users table (auth + persona profile)
- [ ] Create survey_responses table
- [ ] Create campus_graph tables (nodes, edges, modality_layers)
- [ ] Create routes table (computed routes + costs)
- [ ] Create simulation_runs table (experiment configs + results)
- [ ] Enable PostGIS extension
- [ ] Implement RLS policies
- [ ] Run migration scripts

### 3.5 — FastAPI Endpoints
- [ ] POST /api/v1/survey — Submit survey, return persona profile
- [ ] POST /api/v1/route/suggest — Input: origin, destination, persona. Output: top-3 routes
- [ ] GET /api/v1/campus/graph — Return campus graph data
- [ ] GET /api/v1/campus/buildings — Return building list
- [ ] Add Swagger/ReDoc documentation
- [ ] Test: end-to-end survey → persona → route suggestion flow

### 3.6 — Chapter 4 First Draft
- [ ] Write psychometric framework section
- [ ] Document survey instrument (TIPI-TR + mobility supplements)
- [ ] Document cost function derivation with mathematical notation
- [ ] Document LLM agent architecture (deterministic + probabilistic separation)
- [ ] Save to `thesis/chapters/chapter-04-draft.md`

## Validation
- Survey completion time <3 minutes (measure with 5 test runs)
- OCEAN scoring matches published TIPI-TR methodology
- LLM re-ranker produces contextually appropriate re-rankings
- API response time <2s for route suggestions
- Full pipeline: survey → persona → route → LLM re-rank works end-to-end
