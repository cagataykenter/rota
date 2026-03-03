# Sprint 8 — Field Study Execution & Data Collection

> **Goal**: Run the 2-week field pilot. Collect real-world data.
> **Duration**: ~3 weeks (Month 4, Weeks 2-4 + data cleaning)
> **Depends on**: Sprint 7, IRB approval
> **Status**: Planned
> **Phase**: 4 — Field Pilot

## Tasks

### 8.1 — Pilot Launch
- [ ] Verify IRB approval received
- [ ] Deploy pilot app to production (Streamlit Cloud or university server)
- [ ] Send recruitment emails with app link
- [ ] Monitor participant onboarding (daily check)
- [ ] Target: 20+ participants in first 3 days

### 8.2 — Daily Monitoring
- [ ] Check Supabase for new survey completions
- [ ] Monitor GPS trace collection quality
- [ ] Check for app errors/crashes
- [ ] Track daily active users
- [ ] Send reminder notifications at day 3, day 7, day 10

### 8.3 — Post-Study Data Collection
- [ ] Send post-study survey link to all participants
- [ ] Collect SUS, satisfaction, commercial viability, NPS responses
- [ ] Follow up with non-respondents
- [ ] Target: ≥70% post-study completion rate

### 8.4 — Data Cleaning & Preparation
- [ ] Clean GPS traces (remove noise, fill gaps)
- [ ] Compute route deviation scores for each trip
- [ ] Match GPS traces to suggested routes (30m buffer)
- [ ] Aggregate per-participant metrics
- [ ] Apply anonymization pipeline (cloaking, k-anonymity)
- [ ] Export clean dataset for analysis

### 8.5 — Preliminary Field Results
- [ ] Compare deviation scores: persona-aware vs. utilitarian
- [ ] H: D(persona) < D(utilitarian) with statistical significance
- [ ] Compute SUS scores by group
- [ ] Compute NPS by persona cluster
- [ ] Generate preliminary figures for Chapter 6

## Validation
- ≥40 participants complete the study (minimum for statistical analysis)
- GPS trace quality sufficient for deviation analysis (≥80% of trips)
- Deviation score difference between groups is measurable
- Post-study survey completion ≥70%
