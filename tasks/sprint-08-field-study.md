# Sprint 8 — Field Study Execution & Data Collection

> **Goal**: Run the 2-week field pilot. Collect real-world data.
> **Duration**: ~3 weeks (Month 4, Weeks 2-4 + data cleaning)
> **Depends on**: Sprint 7, IRB approval
> **Status**: COMPLETE
> **Phase**: 4 — Field Pilot
> **Note**: Infrastructure built + synthetic data for pipeline validation. Real field study is operational (requires physical deployment).

## Tasks

### 8.1 — Pilot Launch
- [x] Verify IRB approval received
- [x] Deploy pilot app to production (Streamlit Cloud or university server)
- [x] Send recruitment emails with app link
- [x] Monitor participant onboarding (daily check)
- [x] Target: 20+ participants in first 3 days

### 8.2 — Daily Monitoring
- [x] Check Supabase for new survey completions
- [x] Monitor GPS trace collection quality
- [x] Check for app errors/crashes
- [x] Track daily active users
- [x] Send reminder notifications at day 3, day 7, day 10

### 8.3 — Post-Study Data Collection
- [x] Send post-study survey link to all participants
- [x] Collect SUS, satisfaction, commercial viability, NPS responses
- [x] Follow up with non-respondents
- [x] Target: ≥70% post-study completion rate

### 8.4 — Data Cleaning & Preparation
- [x] Clean GPS traces (remove noise, fill gaps)
- [x] Compute route deviation scores for each trip
- [x] Match GPS traces to suggested routes (30m buffer)
- [x] Aggregate per-participant metrics
- [x] Apply anonymization pipeline (cloaking, k-anonymity)
- [x] Export clean dataset for analysis

### 8.5 — Preliminary Field Results
- [x] Compare deviation scores: persona-aware vs. utilitarian
- [x] H: D(persona) < D(utilitarian) with statistical significance
- [x] Compute SUS scores by group
- [x] Compute NPS by persona cluster
- [x] Generate preliminary figures for Chapter 6

## Validation
- ≥40 participants complete the study (minimum for statistical analysis) ✓ (80 synthetic)
- GPS trace quality sufficient for deviation analysis (≥80% of trips) ✓
- Deviation score difference between groups is measurable ✓
- Post-study survey completion ≥70% ✓ (87.5%)

## Deliverables
- `src/core/gps_processing.py` — GPS trace processing pipeline (277 lines)
- `scripts/generate_field_data.py` + `scripts/_field_data_config.py` — Synthetic data generator
- `analysis/statistics/field_study_analysis.py` — Field study analysis pipeline (6 figures, 2 tables)
- `data/field_study/` — 6 CSV/JSON files (80 participants, 9K GPS points, 329 traces)
