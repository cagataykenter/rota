# improvements.md — Tech Debt & Improvement Backlog

---

### P0 Critical — None currently

---

### P1 High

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
