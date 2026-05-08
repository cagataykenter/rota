# decisions.md — Architecture Decision Records

---

## ADR-001: Mesa 3.x + NetworkX as Primary Simulation Framework

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Need an agent-based simulation framework for campus-scale mobility modeling (500 nodes, 2,000-5,000 agents). Must be Python-native, support network-based movement, and integrate with the scientific computing ecosystem.

**Decision**: Use Mesa 3.x with NetworkX for all simulation work. SUMO is available as optional coupling layer for vehicle traffic physics only.

**Alternatives Considered**:

- SUMO (primary): Excellent for traffic physics but models roads/lanes, not open campus spaces. XML config overhead. Would be primary for city-scale but overkill for campus.
- MATSim: City/regional scale (100K+ agents). Python bindings immature ("very early stages"). Java dependency. 600-page learning curve. **Rejected.**
- AnyLogic: Best pedestrian visualization but Java-based, no Python API, licensing limitations. **Rejected.**
- NetLogo: GIS extension unreliable with Python. Logo language limits complex agent behaviors. **Rejected.**

**Consequences**:

- (+) Pure Python, seamless integration with data science stack
- (+) NetworkX natively represents campus graph (buildings as nodes, paths as edges)
- (+) Mesa's AgentSet API allows clean persona-parameterized behavior
- (-) Pure Python = slower than C++ (SUMO). Acceptable at campus scale.
- (-) No built-in traffic physics. Must implement simplified movement model.

---

## ADR-002: TIPI Turkish as Primary Psychometric Instrument

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Need a short-form Big Five instrument validated in Turkish. Must be completable in under 3 minutes to maintain pilot participation rates. BFI-10 (recommended in initial planning) has no validated Turkish adaptation.

**Decision**: Use TIPI Turkish (Atak, 2013) as primary screening instrument (10 items). BFI-2-XS (Cemalcilar et al., 2021, 15 items) as backup if higher reliability is needed. Supplement with 5 custom mobility items.

**Alternatives Considered**:

- BFI-10 (Rammstedt & John, 2007): No formal Turkish validation exists. **Rejected.**
- BFI-44 Turkish: Strong validity (α > 0.75) but 44 items = participant dropout. **Rejected for screening, available for validation study.**
- BFI-2-XS Turkish: 15 items, validated on nationally representative sample. Strong option but 50% longer than TIPI. **Backup.**
- NEO-PI-R: 240 items. Gold standard but impractical. **Rejected.**

**Consequences**:

- (+) TIPI-TR has highest reported reliability of any TIPI adaptation worldwide (α = .81-.86)
- (+) 10 items + 5 mobility = 15 questions, under 3 minutes
- (+) Well-cited source (Atak, 2013, Archives of Neuropsychiatry)
- (-) Lower reliability than full BFI-2 (trade-off for brevity)
- (-) May need BFI-2-XS fallback if TIPI-TR differentiation is insufficient

---

## ADR-003: Supabase + FastAPI as Backend Stack

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Need a backend that handles: user auth, personality profiles, campus graph storage, route computation results, simulation data, and survey responses. Must support PostGIS for spatial queries. Solo developer, thesis timeline.

**Decision**: Supabase (hosted PostgreSQL + Auth + PostGIS) for storage. FastAPI for API layer.

**Alternatives Considered**:

- SQLite + file-based: Simpler but no spatial queries, no auth, no real-time subscriptions. **Rejected for pilot phase.**
- Firebase: NoSQL, poor for relational data (personality profiles → routes → experiments). No PostGIS. **Rejected.**
- Self-hosted PostgreSQL: Full control but operational overhead. Supabase provides this with zero ops. **Rejected for thesis timeline.**

**Consequences**:

- (+) PostGIS for spatial queries (campus locations, route geometries)
- (+) Supabase Auth for pilot user management
- (+) Free tier sufficient for thesis scale
- (+) Auto-generated REST API reduces boilerplate
- (-) Vendor dependency (acceptable for thesis; data is exportable)

---

## ADR-004: Python-Only for Thesis Build

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Initial product vision included TypeScript/Next.js frontend. Thesis timeline (6 months) requires focus on scientific computing and publishable results.

**Decision**: Entire thesis build is Python-only. User-facing interfaces use Streamlit. No TypeScript, no React, no Next.js until post-graduation product pivot.

**Consequences**:

- (+) Single language, single ecosystem, single toolchain
- (+) Direct access to scipy, sklearn, mesa, networkx without bridging
- (+) Streamlit provides adequate UI for pilot study
- (-) Not a production-grade consumer app (acceptable — thesis, not product)

---

## ADR-005: Streamlit + pydeck for Visualization

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Need to visualize campus graph, routes, simulation state, and pilot dashboards. Options: Mesa's SolaraViz, Streamlit + pydeck, Dash + Plotly, custom HTML.

**Decision**: Streamlit + pydeck (deck.gl wrapper) for all visualization. st.pydeck_chart() for map layers, Plotly for metrics charts.

**Alternatives Considered**:

- Mesa SolaraViz: Built-in but limited customization, tied to simulation state. **Used for debugging only.**
- Dash + Plotly: More powerful than Streamlit but heavier setup, callback-based architecture adds complexity. **Rejected for solo developer.**
- Custom HTML/JS: Maximum flexibility but thesis-timeline-incompatible. **Rejected.**

**Consequences**:

- (+) Fastest path to interactive campus map visualization
- (+) pydeck ScatterplotLayer for buildings, PathLayer for routes
- (+) Plotly charts embedded via st.plotly_chart()
- (-) Streamlit's top-to-bottom rerun model limits interactivity

---

## ADR-006: KVKK Compliance Architecture

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Turkish data protection law (KVKK) is stricter than GDPR for academic research. No viable research exemption. GPS data classified as sensitive (2025 amendment). Psychometric data should be treated as special category.

**Decision**: Implement 5-layer anonymization: (1) pseudonymization, (2) spatial cloaking 50-100m, (3) k-anonymity k≥5, (4) differential privacy ε≤1, (5) GPS trace deletion after feature extraction. Explicit consent required for all data types. Data stored on Turkish-hosted infrastructure (Supabase region: Frankfurt is closest, but investigate Turkish hosting).

**Consequences**:

- (+) Full KVKK compliance
- (+) Ethics board approval facilitated by thorough data protection plan
- (-) Spatial cloaking reduces GPS precision for route deviation analysis
- (-) Additional implementation effort for anonymization pipeline

---

## ADR-007: A/B Differentiation via Yen's K-Shortest Paths + Utilitarian Baseline

**Status**: Accepted
**Date**: 2026-05-06

**Context**: The Phase 2 pilot's A/B design — comparing persona-aware
routing against a utilitarian control — is the load-bearing test of the
thesis's central claim. Pre-fix audit revealed the design was
non-functional: both groups received the same persona-weighted routes;
only the displayed justification text differed. Worse, the diversity loop
in `pilot_graph.py` ran A* against five hardcoded fake personas instead
of perturbing the user's persona — and A* converged to the same shortest
path regardless. For the OD pairs we tested, every query returned exactly
one route.

**Decision**: Refactor `find_top_k_paths` (`src/routing/pathfinding.py`) to
(1) use NetworkX's Yen's algorithm via `nx.shortest_simple_paths`, bounded
by `candidate_pool` to avoid exponential enumeration, and (2) accept a
`weights` kwarg so the caller can supply either persona-derived weights
(via MNL) or a fixed `UTILITARIAN_WEIGHTS` constant. The pilot's
`_topk_for_condition` selects between the two based on `ab_group`.
Alignment is always scored against the user's persona regardless of which
weights ranked the candidates, so the metric stays comparable across
groups.

**Alternatives Considered**:
- Persona perturbation only (no Yen's): tested empirically — A* converges
  to a single path, perturbations don't help. **Rejected.**
- Edge-disjoint K-paths: more diverse but harder to interpret in a thesis.
  **Rejected.**
- Random-walk-based diversification: noisy, non-deterministic. **Rejected
  for thesis.**

**Consequences**:
- (+) Real diversity: 3 distinct routes per query (was 1) across 8/8 OD
  pairs tested.
- (+) Genuine A/B contrast: 8/8 pairs returned different route sets
  between conditions; persona alignment consistently ≥ control alignment.
- (+) The thesis's central methodological claim is now testable from
  pilot data.
- (-) Yen's is expensive: ~570 ms/query on the 776-node campus graph.
  Acceptable for pilot scale; would need caching for production.

---

## ADR-008: Two-Host Pilot Deployment (Streamlit Cloud + Vercel)

**Status**: Accepted
**Date**: 2026-05-06

**Context**: The Phase 2 pilot needs a public HTTPS endpoint reachable
by participant phones. Streamlit Cloud is the natural fit for the
Streamlit app (free tier, GitHub auto-deploy, mobile-friendly), but it
cannot host a FastAPI endpoint. The GPS ingest endpoint is FastAPI and
must stay separate (the pilot's GPS tracker is JS/HTML running in the
browser, not inside Streamlit's Python runtime).

**Decision**: Two-host architecture:
- **Streamlit Cloud** serves `pilot_app.py` at
  `https://rota-pilot.streamlit.app` (pending creation)
- **Vercel** (Python serverless function via `@vercel/python`) serves the
  GPS endpoint at `https://rota-gps-blue.vercel.app/api/v1/gps/ingest`
  (live as of 2026-05-07)
- Both write to the same Supabase project (Frankfurt, eu-central-1)
- A slim entry at `api/index.py` exposes only the GPS router on Vercel;
  the campus/routing/survey routers stay Streamlit-internal.
- `vercel.json` uses v2 `routes` (catch-all → `api/index.py`) and
  `includeFiles: "src/**"` so the bundle picks up the routers.

**Alternatives Considered**:
- Single Render/Fly.io host running both: needs Docker discipline, no
  free always-on tier suitable for the pilot window. **Rejected** — too
  much ops.
- Direct Supabase REST from JS: would skip the Vercel function but
  requires exposing supabase client config to the browser and managing
  RLS policies under time pressure. **Rejected.**
- Self-hosted on Boğaziçi infrastructure: KVKK-better but slow to
  provision. **Deferred** until proven needed.

**Consequences**:
- (+) Free tier on both providers covers the pilot window.
- (+) GPS bearer token + tightened CORS gate the only externally
  reachable write path; rotated independently of the Streamlit secrets.
- (+) Either layer can be redeployed/rolled back without touching the
  other.
- (-) Two deploy targets to monitor; participant bug reports require
  identifying which layer.
- (-) Vercel function cold-starts ~2 s; first GPS POST after idle is
  noticeably slow.

---

## ADR-009: No-Default Likert Inputs for Survey Integrity

**Status**: Accepted
**Date**: 2026-05-06

**Context**: TIPI-TR / SUS / BFI-2-XS pages used `st.select_slider(value=4)`
for 7-point Likert items and `value=3` for 5-point. Dry-runs showed the
"submit without reading" failure mode produces flat midpoint profiles
(O=4, C=4, … all 4) that look like valid responses but carry no signal.
With Phase 2 powered to detect a small effect, even a few flat
submissions risk obscuring the persona-routing contrast.

**Decision**: Switch to `st.segmented_control` with `default=None` for all
TIPI / BFI-2-XS / SUS / satisfaction items. Submit is gated on every item
being explicitly answered, with a list of missing item numbers when the
user tries to submit early. NPS is the only exception — single,
well-known item, mid-default is conventional.

**Alternatives Considered**:
- `st.radio` with `index=None`: works, but on mobile the 7 options stack
  vertically. **Rejected** — too much scroll.
- Force-touch / drag-required slider: not a Streamlit primitive.
  **Rejected.**
- Server-side flat-response detection: detects the symptom, not the
  cause. **Deferred** as a backstop for the analysis stage.

**Consequences**:
- (+) Every persisted survey row carries genuine engagement signal.
- (+) Mobile UX: chip-style segmented controls render touch-friendly on
  iOS Safari and Android Chrome (verified locally).
- (+) Funnel events (`survey_started`, `survey_completed`,
  `post_survey_completed`) let us measure submit-gate dropout post-pilot.
- (-) If participants don't notice the completion-progress hint, dropout
  may rise — to be monitored from the events table.
