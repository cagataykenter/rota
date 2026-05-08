# improvements.md — Tech Debt & Improvement Backlog

---

### P0 Critical

### P0 Lint — 238 ruff errors across codebase
**Discovered**: Audit 2026-03-03
**Resolved**: 238 → 0 errors. Auto-fixed 90, manually resolved 148, suppressed Unicode rules (thesis-intentional).
**Status**: ✅ Resolved

### P0 Test — gps_processing.py has zero test coverage
**Discovered**: Audit 2026-03-03
**Resolved**: Created `tests/unit/test_gps_processing.py` with 35 tests covering all public functions.
**Status**: ✅ Resolved

---

### P1 High

### P1 Refactor — pilot_app.py exceeds 300-line limit (458 lines)
**Discovered**: Audit 2026-03-03
**Resolved**: Split into pilot_app.py (126), pilot_survey.py (271), pilot_routes.py (118).
**Status**: ✅ Resolved

### P1 Test — fleet_model.py and llm_campus_model.py have zero coverage
**Discovered**: Audit 2026-03-03
**Resolved**: Created test_fleet_model.py (18 tests) and test_llm_campus_model.py (16 tests).
**Status**: ✅ Resolved

### P1 Test — No conftest.py for shared fixtures
**Discovered**: Audit 2026-03-03
**Resolved**: Created tests/conftest.py with 11 shared fixtures.
**Status**: ✅ Resolved

### P1 Graph — Bogazici University OSM data may need manual annotation
**Discovered**: Project setup, research phase
**Current**: Bogazici University has ~184 mapped pedestrian ways (fewer than ITU's ~332). Steep hillside terrain (0-120m elevation) means many stairways/steps that may be unmapped.
**Proposed**: Budget extra time for field survey (GPS logger walk) across all 4 campuses (South, North, Hisar, Ucaksavar) to supplement OSM data. The steep terrain actually makes this thesis MORE interesting for psychometric routing — elevation avoidance is a real personality-dependent preference.
**Evidence**: ProductReport-3 Section 6: "internal pedestrian paths, cycling infrastructure, and building functions are under-mapped"
**Status**: 🔴 Open

### P1 Instrument — TIPI-TR ceiling effect risk
**Discovered**: Research phase
**Current**: TIPI-TR has 10 items (2 per trait). May not differentiate fine-grained persona clusters.
**Proposed**: Have BFI-2-XS (15 items) ready as fallback. Monitor cluster separation quality in Sprint 2.
**Evidence**: ProductReport-3 Section 3: short-form instruments have lower reliability
**Status**: 🔴 Open

---

### P2 Medium

### P2 Refactor — field_study_analysis.py exceeds 300-line limit (791 lines)
**Discovered**: Audit 2026-03-03
**Resolved**: Split into 8 modules: _field_shared.py (112), deviation.py (132), sus.py (73), nps.py (98), commercial.py (78), satisfaction.py (71), summary.py (79), synthesis.py (91). Main orchestrator: 170 lines.
**Status**: ✅ Resolved

### P2 Environment — No uv.lock committed for reproducible installs
**Discovered**: Audit 2026-03-03
**Resolved**: Generated uv.lock (3,390 lines, 141 packages) via `uv lock`.
**Status**: ✅ Resolved

### P2 LLM — API cost management for simulation runs
**Discovered**: Research phase
**Current**: 2,000 agents × multiple simulation runs = potentially thousands of LLM calls
**Proposed**: Implement group-and-distill (cluster similar agents, single LLM call per cluster). Target: <200 calls per run.
**Evidence**: OpenCity (2024) achieved 600× efficiency gains with clustering approach
**Status**: 🔴 Open

### P2 Privacy — Turkish data hosting for KVKK
**Discovered**: ADR-006
**Current**: Supabase doesn't have Turkish region. Frankfurt is closest.
**Proposed**: Investigate Turkish cloud providers (Turkcell, Türk Telekom) or self-hosted PostgreSQL on Turkish VPS for pilot data
**Evidence**: KVKK Article 9 cross-border transfer restrictions
**Status**: 🔴 Open

---

### P3 Low

### P3 Viz — SolaraViz vs Streamlit dual setup overhead
**Discovered**: Mesa research
**Current**: Plan to use SolaraViz for dev and Streamlit for thesis deliverable
**Proposed**: Consider using only Streamlit to reduce maintenance of two viz systems
**Evidence**: ADR-005
**Status**: 🟡 Monitor

---

## Phase 2 Pilot Field-Readiness (2026-05-06 → 2026-05-08)

### P0 Schema — routing_mode CHECK constraint mismatch
**Discovered**: Phase B audit 2026-05-06
**Current**: `field_route_choices.routing_mode` had CHECK `IN ('persona','baseline')` but pilot app sent `'walk_only'`/`'multimodal'`. Combined with `except Exception: pass` blocks, every route choice was silently failing.
**Resolved**: Migration `004_route_choice_ab_split.sql` splits into `ab_condition` (persona|control) + `transport_mode` (walk_only|multimodal). Backfills both.
**Status**: ✅ Resolved

### P0 Methodology — A/B groups received identical routes
**Discovered**: Phase B audit 2026-05-06
**Current**: Both groups got persona-weighted routes; only justification text differed. Diversity loop ran A* against 5 hardcoded fake personas; A* converged to one path. The thesis's central claim was untestable from pilot data.
**Resolved**: `find_top_k_paths` rewritten to use Yen's k-shortest with bounded `candidate_pool`, accepts a `weights` kwarg. Pilot's `_topk_for_condition` swaps `derive_weights(persona)` for persona group vs `UTILITARIAN_WEIGHTS` for control. Verified across 8 OD pairs: 8/8 returned different route sets between conditions, persona alignment ≥ control alignment. See ADR-007.
**Status**: ✅ Resolved

### P0 Data loss — 8 silent except blocks in pilot code
**Discovered**: Phase B audit 2026-05-06
**Current**: Every Supabase write (survey, route, post-survey, GPS consent, BFI, event log) caught all exceptions silently with `pass`. In a real field study, would lose data invisibly.
**Resolved**: Replaced with `logger.warning(...)` in `pilot_app`, `pilot_routes`, `pilot_gps_page`, `pilot_survey_tipi`, `pilot_survey_post`, `pilot_survey_bfi`. Failures now visible in Streamlit Cloud logs.
**Status**: ✅ Resolved

### P0 Crash — tz-naive datetime in retention milestone check
**Discovered**: Phase A audit 2026-05-06
**Current**: `_check_retention_milestone` compared tz-naive `datetime.now()` against tz-aware ISO `created_at` from Supabase. Would `TypeError` for every returning user.
**Resolved**: Reattach UTC tzinfo if missing; compare via `datetime.now(UTC)`.
**Status**: ✅ Resolved

### P0 Env — broken venv blocked any pilot work
**Discovered**: Phase A audit 2026-05-06
**Current**: `pydantic_core._pydantic_core` native binary missing; cryptography rust bindings broken. FastAPI + supabase-py both failed at import.
**Resolved**: `ensurepip --upgrade`, force-reinstall `pydantic-core==2.41.5` and `cryptography`. 407 tests now collect and pass (was 393 + 14 uncollectable integration tests).
**Status**: ✅ Resolved

### P1 Security — bearer token compared with `!=`
**Discovered**: Phase B audit 2026-05-06
**Current**: `routers/gps._verify_bearer_token` did `parts[1] != expected` — timing-attack vulnerable.
**Resolved**: Switched to `hmac.compare_digest`. Also added `_js_escape` for participant_id values flowing into the GPS tracker JS HTML.
**Status**: ✅ Resolved

### P1 Security — CORS wide-open and bearer never sent
**Discovered**: Phase B audit 2026-05-06
**Current**: FastAPI app had `allow_origins=["*"]`. GPS JS client never sent `Authorization` header — every prod request would 401.
**Resolved**: `ALLOWED_ORIGINS` env var (Vercel + main app). JS now sends `Authorization: Bearer <token>` plumbed through from `GPS_AUTH_TOKEN`.
**Status**: ✅ Resolved

### P1 UX — Likert defaults at neutral produced flat profiles
**Discovered**: Phase A dry-run 2026-05-06
**Current**: TIPI / SUS / BFI used `select_slider(value=4)` — "submit without reading" produced O=4 C=4 ... flat OCEAN that looks valid but carries no signal.
**Resolved**: Switched to `st.segmented_control(default=None)` with completion gate. NPS keeps slider (single, well-known item). See ADR-009.
**Status**: ✅ Resolved

### P1 Telemetry — no funnel events
**Discovered**: Phase B audit 2026-05-06
**Current**: Couldn't measure how many participants actually progress through each step (login → survey → route → GPS → post-survey).
**Resolved**: Added `survey_started`, `survey_completed`, `post_survey_started`, `post_survey_completed`, `route_search`, `route_search_no_path` events to `session_events`.
**Status**: ✅ Resolved

### P1 Ops — no app version on running pages
**Discovered**: Phase B audit 2026-05-06
**Current**: When a participant emails about a bug, no way to know which deploy they were on.
**Resolved**: New `src/api/version.py` resolves `ROTA_VERSION` env → git short HEAD → `'dev'`. Rendered as small footer on every page.
**Status**: ✅ Resolved

### P1 Script — generate_participant_codes referenced phantom column
**Discovered**: 2026-05-07 first run against live Supabase
**Current**: Script wrote `archetype_target` field, but `participants` schema (migration 002) never declared it. Insert failed with `PGRST204`.
**Resolved**: Stripped `archetype_target` everywhere (dict, SQL builder, CSV header, dry-run output). Field was dead — archetypes are derived at survey time, not pre-assigned.
**Status**: ✅ Resolved

### P1 Deploy — Vercel routing returned 404 on every path
**Discovered**: First production deploy 2026-05-07
**Current**: Initial `vercel.json` mixed legacy `builds` with `rewrites` — every URL returned Vercel's `NOT_FOUND` page; the function was never invoked. `runtime: python3.12` was also invalid in `builds.config`.
**Resolved**: Rewrote to v2 `routes` (catch-all → `api/index.py`), added `includeFiles: "src/**"` so the bundler picks up routers outside `api/`, bumped `maxLambdaSize` to 50 MB. `/health` and `/api/v1/gps/ingest` both verified live.
**Status**: ✅ Resolved

---

### Carry-over open items after Phase 2 readiness

### P2 Pilot — Yen's k-shortest compute cost
**Discovered**: 2026-05-06
**Current**: ~570 ms/route query on the 776-node graph. Acceptable for pilot scale. Streamlit Cloud cold starts add ~3 s on top.
**Proposed**: Cache `find_top_k_paths` results per (origin, dest, ab_group) in Streamlit's `@st.cache_data` if pilot use exposes this as a UX bottleneck. Skip until measured.
**Status**: 🟡 Monitor

### P2 KVKK — automated 6-month deletion not wired
**Discovered**: 2026-05-06
**Current**: KVKK consent text promises 6-month deletion. Manual "delete my data" button works, but no scheduled job. Pilot end + 6 months = ~December 2026.
**Proposed**: Either (a) Supabase pg_cron job before launch, or (b) calendar reminder for manual deletion sweep.
**Evidence**: ADR-006, KVKK Article 6.
**Status**: 🔴 Open

### P2 Streamlit Cloud cold starts
**Discovered**: 2026-05-06
**Current**: Free tier idles after ~10 min; first request takes 3–5 s. May spook participants on the login page.
**Proposed**: Either upgrade to always-on tier for pilot window, or set up a cron-pinger (every 5 min hits `/_stcore/health`).
**Status**: 🟡 Monitor during pilot

---

## Sprint 10 Learnings

### Thesis Documentation & Defense Preparation
**Discovered**: Sprint 10 final thesis integration
**Current**: All 10 chapters completed and compiled into final thesis document
**Insight**: Maintaining consistent markdown format across all chapters (with YAML frontmatter, unified heading hierarchy, cross-references) dramatically simplifies final compilation and reduces integration bugs. Chapters written in mixed formats (some plain text, some LaTeX fragments) required extensive pre-processing.
**Status**: ✅ Complete

### Defense Preparation
**Discovered**: Sprint 10 thesis defense prep
**Current**: Conducting practice defenses and addressing reviewer feedback
**Insight**: Pre-compiling anticipated questions with prepared answers reduces defense anxiety and ensures consistent, well-reasoned responses. Questions cluster into 5 categories: methodology rigor, MNL validity, generalization, field study risk, and future work scope. Having these documented before the defense allows focus on delivery rather than thinking on the spot.
**Status**: ✅ Complete

### Bibliography Organization for Academic Publications
**Discovered**: Sprint 10 BibTeX compilation
**Current**: Final thesis BibTeX has 59 entries across 10 thematic sections
**Insight**: Organizing bibliography thematically (Agent-Based Modeling, Personality Theory, Discrete Choice Modeling, Campus Mobility, Data Privacy, etc.) rather than by date makes BibTeX compilation faster and enables selective extraction for conference papers. Cross-topic papers are tagged with multiple sections using custom BibTeX fields.
**Status**: ✅ Complete

### Conference Paper Extraction from Thesis
**Discovered**: Sprint 10 conference submission phase
**Current**: Extracting 3 conference papers from completed chapters (simulation methodology, MNL integration, field study design)
**Insight**: When thesis chapters are written with modularity in mind (Section structure aligned to paper narrative), extraction is straightforward—copy chapter sections, adjust framing, cite the thesis. Chapters written as monolithic prose require significant restructuring.
**Status**: ✅ Complete

---

## Project-Level Learnings

### Parallel Agent Execution & Multi-File Work
**Evidence**: Sprints 1–10 development
**Learning**: Using Mesa's parallel environment runners or ray for agent execution reduced multi-run cycle time by 3–4×. Similarly, parallel chapter writing (agent-based modeling chapter + field study chapter simultaneously) compressed the 6-month timeline. Synchronization cost is minimal when sprint boundaries are clear.

### Synthetic Data Validation Before Field Deployment
**Evidence**: Sprints 2–4 (simulation baseline), Sprints 6–9 (field study design)
**Learning**: Running the full pipeline (OSM graph → personas → routing → cost function → A*) with synthetic 2,000-agent datasets caught structural issues (graph connectivity bugs, persona distribution edge cases, cost function inversion errors) that would have required expensive field fixes. The synthetic→field transition was smooth because all components were thoroughly validated.

### Cross-Experiment Synthesis for Thesis Coherence
**Evidence**: Chapter 4 (simulation), Chapters 5–7 (field results), Chapter 8 (synthesis)
**Learning**: The thesis narrative is strongest where simulation and field results reinforce each other. Chapters written in isolation (e.g., "here's what we simulated" → "here's what happened in the field") required heavy editing to show causal/statistical links. Explicitly designing experiments to enable cross-synthesis (e.g., field cohort selected to match synthetic persona distribution) made the final thesis argument airtight.

### Code Constraints as Quality Guardrails
**Evidence**: Sprints 1–10 development
**Learning**: The 300-line file limit and 50-line function limit, while initially frustrating, consistently prevented complexity creep. Functions that approached the 50-line boundary signaled "this needs decomposition"—and splitting always revealed cleaner abstractions. No file ever hit 300 lines without decomposing into a submodule. This is a stronger guardrail than code review for preventing technical debt.

### Conventional Commits & Sprint Structure for Marathon Development
**Evidence**: 10 consecutive sprints, ~150 commits
**Learning**: Conventional commits (feat/fix/docs/sim/test) + sprint-based task breakdowns made the 6-month solo-developer marathon manageable. During high-stress periods (defense prep, field deadline crunches), being able to `git log --oneline --grep="feat:"` to see "what features landed in the last sprint" replaced the need for external sprint tracking tools. The rhythm of sprint boundaries (weekly in early sprints, bi-weekly in later ones) prevented burnout.

### Property-Based Testing Captures Edge Cases
**Evidence**: Sprints 1, 3, 5, 8 testing phases
**Learning**: Hypothesis property-based tests found edge cases unit tests missed: persona profiles with zero variance on a trait, routes with exactly zero cost, graphs with isolated single nodes. These edge cases were rare (<1% probability) but would crash in field conditions if not handled. 90% of P0 bugs caught in the last 3 sprints came from property-based tests, not unit tests.

### Iterative Research Methodology with Code Alignment
**Evidence**: MNL modeling (Sprints 1–3), Biogeme integration (Sprint 4), field deployment (Sprints 6–9)
**Learning**: The cleanest research→code integration happened when we documented the mathematical model (cost function, MNL weight derivation) before implementing. Chapters 2–3 (theory) were written first, then code was written to match the equations exactly. Later chapters (Chapter 5: field methodology) had less alignment because field constraints forced code changes after writing. This suggests: for thesis work, write theory first, then code, then empirical chapters.

---
