# memory.md — Session State

> Last updated: 2026-05-08
> Current phase: Phase 2 pilot deployment — services live, awaiting Streamlit Cloud setup
> Status: Pilot app field-ready; deploying

---

## Current State

- All 10 sprints: COMPLETE
- Multi-modal extension: COMPLETE
- Phase 1 survey: COMPLETE (26 responses, 19 eligible, delta 70% validated, p=.047)
- Infrastructure design: COMPLETE
- Thesis v3 delivered to advisor 2026-04-28 (`thesis/pdf/thesis-v3-delivered-2026-04-28.docx`)
- **Phase 2 pilot field-readiness pass: COMPLETE (2026-05-06 → 2026-05-08)**
  - Phase A: venv restored, README rewritten, tz-naive crash fixed, lint clean
  - Phase B: real A/B differentiation, schema fix, security hardening, deployment scaffolding
  - P1 polish: build-version banner, no-default Likert, abandonment events
- 407 tests passing (was 393 + 14 uncollectable)

## Phase 2 Deployment Status

| Layer | Status | URL / Notes |
|---|---|---|
| Supabase | ✅ Live | Frankfurt region, 4 migrations applied (incl. 004), 60 participants seeded (30 persona / 30 control) |
| Vercel GPS endpoint | ✅ Live | `https://rota-gps-blue.vercel.app` — `/health` 200, auth 401, valid POST 200 (verified 2026-05-07) |
| Streamlit Cloud | ⏳ Pending user web setup | App not created yet; secrets template ready in `.streamlit/secrets.toml.example` |
| Phone test | ⏳ Pending | Checklist in `docs/deployment/PILOT_DEPLOYMENT.md` §4 |
| Recruitment | ⏳ Pending | Codes in `data/field_study/participant_codes.csv` |

## Critical Bugs Found & Fixed (2026-05-06)

1. **Schema CHECK constraint violation** — `field_route_choices.routing_mode` allowed only `('persona','baseline')` but app sent `('walk_only','multimodal')`. Combined with silent except blocks, every route choice was silently failing. Fixed via migration 004 (split `ab_condition` + `transport_mode`).
2. **A/B routes were identical** — both groups received the same persona-weighted routes; only justification text differed. Fixed via Yen's k-shortest + utilitarian baseline (ADR-007).
3. **8 silent `except Exception: pass` blocks** in pilot code → all replaced with `logger.warning(...)`.
4. **Tz-naive crash** in retention check would crash every returning user.
5. **GPS bearer token never sent** — JS client sent no Authorization header; every prod request would have 401'd.
6. **Timing-attack-vulnerable token compare** (`!=`) replaced with `hmac.compare_digest`.
7. **CORS wide open** (`["*"]`) → reads `ALLOWED_ORIGINS` env var.
8. **Flat-response failure mode** in surveys (defaults at neutral) → segmented_control with no default + completion gate.
9. **Participant code generator** referenced non-existent `archetype_target` column → stripped.

## Phase 1 Field Results (Real Data)

| Metric | Value |
|--------|-------|
| Responses | 26 (all undergrad) |
| Eligible | 19 (73%) |
| E divergence from norm | +1.858 Cohen's d |
| SS divergence | +1.194 Cohen's d |
| Delta validation | 16/23 (70%, p=.047) |
| Dominant archetype | Social Navigator (46%) |
| Missing archetype | Anxious Walker (0%) |

## Simulation Results

| Experiment | Key Result |
|-----------|-----------|
| Exp 1 (persona routing) | 9/9 significant, d=0.149 |
| Exp 2 (fleet) | -21.4% wait time |
| Exp 3 (congestion) | -17% peak |
| Exp 4 (multi-modal) | -43% travel time, 35% scooter |
| Boğaziçi-calibrated | +0.019 alignment (d=+41.5) |

## Infrastructure Design Output

- Network suitability: bicycle 53%, scooter 76% (23-point gap)
- Persona-optimized coverage: 0.815 (+13.9% over current)
- Year-1 recommendation: 23 scooter docks (8% adoption, 230 scooters)
- CE KPIs: 2,397 person-hours/day saved, Gini 0.007

## Thesis Deliverables

| File | Status |
|---|---|
| `thesis/pdf/thesis-v3-delivered-2026-04-28.docx` | **Canonical** — what advisor has |
| `thesis/thesis-v2.md` | Markdown source — STALE relative to delivered |
| `thesis/pdf/thesis-v3.pdf` | STALE (pre-delivery export) |
| `thesis/pdf/presentation.pdf` | 2.7 MB, 26 pages |
| `thesis/pdf/presentation.pptx` | 1.8 MB, 33 slides |
| `thesis/paper-draft-v2.md` | CHI 2027 (~7K words) |
| `thesis/bibliography/references.bib` | 59 entries |

## Recent Commits (2026-05-06 → 2026-05-08)

```
db4f1b4 fix: vercel routing — catch-all dest + include src/ in bundle
7562707 fix: drop archetype_target from participant code generator
4320105 feat: ready Phase 2 pilot for deployment (+973 / -139, 23 files)
91e1237 chore: archive delivered thesis-v3 docx + ignore Word lock files
```

## Next Steps

| Order | Task | Owner | Notes |
|---|---|---|---|
| 1 | Create Streamlit Cloud app | User (web UI) | Repo: `cagataykenter/rota`, file: `src/api/pilot_app.py`, secrets per `.streamlit/secrets.toml.example` |
| 2 | Tighten Vercel `ALLOWED_ORIGINS` | User | After Streamlit URL exists, change `*` → `https://rota-pilot.streamlit.app` |
| 3 | Phone testing (iOS Safari + Android Chrome) | User | Checklist: `docs/deployment/PILOT_DEPLOYMENT.md` §4 |
| 4 | Recruitment | User | Codes ready in `data/field_study/participant_codes.csv` |
| 5 | Daily monitoring during pilot window | User | Watch `session_events` for funnel drop-off |
| 6 | Replace synthetic Chapter 6 numbers with real Phase 2 data | — | Late May |
| 7 | Final thesis revision + defense | — | June 2026 |

## Open Items (Reduced)

- P1 OSM annotation gap (pre-existing)
- P1 TIPI-TR ceiling effect (pre-existing — BFI-2-XS available as fallback)
- P2 Turkish data hosting for KVKK (pre-existing — Frankfurt is closest)
- P2 LLM API cost mgmt (pre-existing, deferred to post-pilot)
- **NEW** Vercel Yen's compute cost: ~570 ms/route query — fine for pilot, would cache in production
- **NEW** Streamlit Cloud cold start ~3–5 s after idle — consider always-on tier or cron-pinger during pilot
- **NEW** Automated 6-month KVKK deletion job not yet wired (manual for now)
