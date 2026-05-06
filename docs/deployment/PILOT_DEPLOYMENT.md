# Phase 2 Pilot Deployment

End-to-end deployment guide for the Boğaziçi field pilot.
Two-host architecture:

```
participant phone (iOS Safari / Android Chrome)
        │
        ▼  HTTPS
   ┌──────────────────┐         ┌──────────────────────┐
   │  Streamlit Cloud │         │  Vercel (Python)     │
   │  rota.streamlit  │         │  rota-gps.vercel.app │
   │  • surveys, UI   │  POST   │  • /api/v1/gps/      │
   │  • persona, route│────────▶│    ingest only       │
   │  • route choice  │         │                      │
   └─────────┬────────┘         └──────────┬───────────┘
             │                             │
             │  service-role key           │  service-role key
             ▼                             ▼
        ┌──────────────────────────────────┐
        │  Supabase (PostgreSQL + PostGIS) │
        │  participants, route_choices,    │
        │  gps_traces, session_events, …   │
        └──────────────────────────────────┘
```

Why split — Streamlit Cloud cannot host a FastAPI endpoint; Vercel cannot
host Streamlit cleanly. Splitting also lets us tighten CORS to a single
origin and rotate the GPS bearer token independently.

---

## 1. Supabase

1. Create the project (region: `eu-central-1` Frankfurt — closest to TR).
2. Apply migrations in order via SQL editor:
   - `supabase/migrations/001_initial_schema.sql`
   - `supabase/migrations/002_field_study_schema.sql`
   - `supabase/migrations/003_bfi2xs.sql`
   - `supabase/migrations/004_route_choice_ab_split.sql`  ⬅ NEW (Phase B)
3. Generate participant codes and import:
   ```bash
   .venv/bin/python scripts/generate_participant_codes.py --n 120
   # Produces data/field_study/participant_codes.{csv,sql}
   ```
   Either run the `.sql` file in the SQL editor, or let the script
   write directly when `SUPABASE_*` env vars are set.
4. Save the **service role key** and **project URL** for the next two
   sections. Do NOT use the anon key — the app's writes need elevated
   privilege and are gated on the server side.

---

## 2. Vercel (GPS endpoint)

```bash
# one-time
npm install -g vercel
vercel link        # select / create project "rota-gps"

# deploy preview
vercel
# deploy production
vercel --prod
```

Files Vercel uses:
- `vercel.json`           — routes `/api/v1/gps/*` and `/health` to `api/index.py`
- `api/index.py`          — slim FastAPI app, only the GPS router
- `api/requirements.txt`  — Python deps for the serverless function

Set these environment variables in the Vercel dashboard
(*Settings → Environment Variables*, scope = Production):

| Var | Value |
|---|---|
| `SUPABASE_URL` | from Supabase project settings |
| `SUPABASE_SERVICE_KEY` | service_role key |
| `GPS_AUTH_TOKEN` | a 32+ char random string (`openssl rand -hex 32`) |
| `ALLOWED_ORIGINS` | `https://<your-app>.streamlit.app` |

After deploy, smoke-test:
```bash
curl https://rota-gps.vercel.app/health
# {"status":"ok","service":"rota-gps"}

curl -X POST https://rota-gps.vercel.app/api/v1/gps/ingest \
  -H "Authorization: Bearer $GPS_AUTH_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"participant_id":"00000000-0000-0000-0000-000000000001","points":[{"lat":41.085,"lon":29.047,"timestamp":1700000000.0,"accuracy_m":12}]}'
# {"status":"ok","raw_count":1,"cloaked_count":1, ...}
```

---

## 3. Streamlit Cloud (pilot app)

1. Push the repo to GitHub (private is fine).
2. https://share.streamlit.io → *New app*
3. Settings:
   - **Repository:** your fork
   - **Branch:** `main`
   - **Main file path:** `src/api/pilot_app.py`
   - **Python version:** 3.12
   - **Requirements file:** `requirements.txt` (auto-detected)
4. *Advanced → Secrets* — paste from `.streamlit/secrets.toml.example`,
   filling in real values:
   ```toml
   SUPABASE_URL = "https://xxx.supabase.co"
   SUPABASE_SERVICE_KEY = "eyJ..."
   API_BASE_URL = "https://rota-gps.vercel.app"
   GPS_AUTH_TOKEN = "<same value as Vercel>"
   ADMIN_PASSWORD = "<unique>"
   ```
   Streamlit Cloud exposes secrets as both `st.secrets` AND environment
   variables, so the existing `os.environ.get(...)` calls work.
5. Deploy. The public URL `https://<app>.streamlit.app` is what
   participants visit on their phones.

---

## 4. Phone testing checklist (do BEFORE inviting participants)

Test on both iOS Safari and Android Chrome:

- [ ] Login with a real participant code → progresses to KVKK consent
- [ ] KVKK consent → progresses to TIPI-TR survey
- [ ] Sliders are usable one-handed (no zoom-out required)
- [ ] Survey submit → persona result page renders within 3s
- [ ] Route suggestion: pick origin/dest → 3 distinct routes appear
- [ ] Map renders (CartoDB tiles loading correctly)
- [ ] Select a route → GPS page loads
- [ ] Toggle GPS consent → browser permission prompt fires
- [ ] Accept → "Takip ediliyor..." status appears
- [ ] Walk 50m → point counter increments
- [ ] Stop tracking → batch flushes, response in dev tools = HTTP 200
- [ ] Check Supabase `gps_traces` table — row exists with cloaked points
- [ ] Post-study survey → SUS sliders, NPS, open text save
- [ ] Thank-you page renders, "verilerimi sil" button works

---

## 5. Day-of-launch operations

| Time | Action |
|---|---|
| T-24h | Final dry-run with 2 friends; verify Supabase rows |
| T-12h | Clear test rows: `DELETE FROM session_events; DELETE FROM gps_traces; DELETE FROM field_route_choices; DELETE FROM field_post_surveys; DELETE FROM field_survey_responses; UPDATE participants SET survey_complete=false, post_survey_complete=false, gps_consent=false, openness=NULL, conscientiousness=NULL, extraversion=NULL, agreeableness=NULL, neuroticism=NULL, sensation_seeking=NULL, archetype_name=NULL, archetype_confidence=NULL;` |
| T-1h | Send recruitment message with app URL + participant code list |
| T+0 | Watch admin dashboard / Supabase logs |
| Daily | Check `session_events` count, abandonment rate, error rate |

---

## 6. Known issues / things to watch

- **Streamlit Cloud cold starts** — first request after idle (~10 min) takes
  3–5s. Consider a cron-pinger or Streamlit's "always on" tier for the
  pilot window.
- **Vercel function size** — `api/requirements.txt` is intentionally
  slim; do not add osmnx, mesa, scipy, etc. They blow past the 250MB
  unzipped limit.
- **iOS Safari geolocation** — only works over HTTPS (Streamlit Cloud
  always serves HTTPS, ✓). Permission persists per-origin; participants
  who deny once must clear site data to be re-prompted.
- **KVKK 6-month deletion** — there is no automated job yet. Schedule a
  manual deletion task for ~6 months after pilot end, or add a
  Supabase pg_cron job before launch.

---

## 7. Rollback

If something breaks mid-pilot:
- Roll back the Streamlit app via the dashboard's deploy history (one click).
- Roll back the Vercel function via `vercel rollback`.
- Disable new participant logins by toggling all participants to
  `survey_complete = true` (they'll see the returning-user page).
