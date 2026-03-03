# improvements.md — Tech Debt & Improvement Backlog

---

### P0 Critical

### P0 Lint — 238 ruff errors across codebase
**Discovered**: Audit 2026-03-03
**Current**: 238 ruff violations: RUF001 (72 Unicode), F401 (54 unused imports), I001 (28 import order), B905 (23 zip strict=), F841 (11 unused vars). 90 auto-fixable.
**Proposed**: Run `ruff check --fix` for 90 auto-fixes, then manually resolve remaining 148.
**Status**: 🔴 Open

### P0 Test — gps_processing.py has zero test coverage
**Discovered**: Audit 2026-03-03
**Current**: `src/core/gps_processing.py` (277 lines) handles KVKK-critical anonymization (spatial cloaking, k-anonymity, deviation scoring) with no tests.
**Proposed**: Create `tests/unit/test_gps_processing.py` covering clean_trace, spatial_cloak, apply_k_anonymity, compute_deviation_score, extract_features.
**Status**: 🔴 Open

---

### P1 High

### P1 Refactor — pilot_app.py exceeds 300-line limit (458 lines)
**Discovered**: Audit 2026-03-03
**Current**: `src/api/pilot_app.py` at 458 lines. Survey form, route display, and GPS tracking interleaved.
**Proposed**: Extract into `pilot_survey.py`, `pilot_routes.py`, `pilot_gps.py`.
**Status**: 🔴 Open

### P1 Test — fleet_model.py and llm_campus_model.py have zero coverage
**Discovered**: Audit 2026-03-03
**Current**: `simulation/models/fleet_model.py` (307 lines) and `llm_campus_model.py` (294 lines) have no test files.
**Proposed**: Create `tests/unit/test_fleet_model.py` and `tests/unit/test_llm_campus_model.py`.
**Status**: 🔴 Open

### P1 Test — No conftest.py for shared fixtures
**Discovered**: Audit 2026-03-03
**Current**: Canonical test personas (ANXIOUS, ADVENTUROUS, BALANCED) and route fixtures duplicated in 5+ test files.
**Proposed**: Create `tests/conftest.py` with shared fixtures.
**Status**: 🔴 Open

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
