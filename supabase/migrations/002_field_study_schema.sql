-- 002_field_study_schema.sql
-- Rota project: Field study tables for pilot app (code-based auth, GPS, events)
-- These tables use service_role key (no RLS) since participants authenticate
-- via pre-generated codes, not Supabase Auth.

-- ---------------------------------------------------------------------------
-- 1. Participants (code-based auth for field study)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.participants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    participant_code TEXT UNIQUE NOT NULL,
    pseudonym_id TEXT NOT NULL,
    ab_group TEXT NOT NULL CHECK (ab_group IN ('persona', 'control')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    -- Persona (populated after survey completion)
    openness REAL CHECK (openness >= 0 AND openness <= 1),
    conscientiousness REAL CHECK (conscientiousness >= 0 AND conscientiousness <= 1),
    extraversion REAL CHECK (extraversion >= 0 AND extraversion <= 1),
    agreeableness REAL CHECK (agreeableness >= 0 AND agreeableness <= 1),
    neuroticism REAL CHECK (neuroticism >= 0 AND neuroticism <= 1),
    sensation_seeking REAL CHECK (sensation_seeking >= 0 AND sensation_seeking <= 1),
    archetype_name TEXT,
    archetype_confidence REAL,

    -- Consent & status
    gps_consent BOOLEAN DEFAULT FALSE,
    consent_given_at TIMESTAMPTZ,
    survey_complete BOOLEAN DEFAULT FALSE,
    post_survey_complete BOOLEAN DEFAULT FALSE
);

CREATE TRIGGER participants_updated_at
    BEFORE UPDATE ON public.participants
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE INDEX IF NOT EXISTS idx_participants_code
    ON public.participants(participant_code);

-- ---------------------------------------------------------------------------
-- 2. Field survey responses
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.field_survey_responses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    participant_id UUID NOT NULL REFERENCES public.participants(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    -- Raw responses
    tipi_responses INTEGER[10] NOT NULL,
    mobility_responses INTEGER[5] NOT NULL,

    -- Scored results (cached)
    ocean_scores JSONB,
    mobility_scores JSONB,

    -- Metadata
    completion_time_s REAL,
    survey_version TEXT NOT NULL DEFAULT 'v1'
);

CREATE INDEX IF NOT EXISTS idx_field_survey_participant
    ON public.field_survey_responses(participant_id);

-- ---------------------------------------------------------------------------
-- 3. Field route choices
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.field_route_choices (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    participant_id UUID NOT NULL REFERENCES public.participants(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    -- Route selection
    origin_node BIGINT NOT NULL,
    origin_name TEXT,
    destination_node BIGINT NOT NULL,
    destination_name TEXT NOT NULL,
    route_rank INTEGER NOT NULL,
    route_name TEXT,

    -- Route metrics
    path_nodes BIGINT[],
    total_length_m REAL,
    total_walk_time_s REAL,
    total_elevation_gain_m REAL,
    steps_count INTEGER DEFAULT 0,
    persona_cost REAL,
    alignment_score REAL,
    routing_mode TEXT NOT NULL CHECK (routing_mode IN ('persona', 'baseline'))
);

CREATE INDEX IF NOT EXISTS idx_field_routes_participant
    ON public.field_route_choices(participant_id);

-- ---------------------------------------------------------------------------
-- 4. GPS traces (cloaked — raw points never stored)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.gps_traces (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    participant_id UUID NOT NULL REFERENCES public.participants(id) ON DELETE CASCADE,
    route_choice_id UUID REFERENCES public.field_route_choices(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    -- Cloaked points (50m grid snapped)
    cloaked_points JSONB NOT NULL,

    -- Extracted features (retained after any further anonymization)
    total_distance_m REAL,
    duration_s REAL,
    avg_speed_ms REAL,
    max_speed_ms REAL,
    n_stops INTEGER,
    straightness_ratio REAL,

    -- Route compliance
    deviation_score REAL,
    raw_point_count INTEGER,
    cleaned_point_count INTEGER
);

CREATE INDEX IF NOT EXISTS idx_gps_traces_participant
    ON public.gps_traces(participant_id);

-- ---------------------------------------------------------------------------
-- 5. Session events (replaces CSV-based session_tracking.py)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.session_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    participant_id UUID NOT NULL REFERENCES public.participants(id) ON DELETE CASCADE,
    session_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    page TEXT,
    metadata JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_session_events_participant
    ON public.session_events(participant_id);
CREATE INDEX IF NOT EXISTS idx_session_events_type
    ON public.session_events(event_type);

-- ---------------------------------------------------------------------------
-- 6. Field post-study surveys
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.field_post_surveys (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    participant_id UUID NOT NULL REFERENCES public.participants(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    -- SUS (10 items, 1-5 scale)
    sus_responses INTEGER[10],
    sus_score REAL,

    -- Custom satisfaction (5 items, 1-7 scale)
    custom_responses INTEGER[5],
    custom_mean REAL,

    -- NPS (0-10)
    nps_score INTEGER CHECK (nps_score >= 0 AND nps_score <= 10),

    -- Open text
    open_text TEXT
);

CREATE INDEX IF NOT EXISTS idx_field_post_surveys_participant
    ON public.field_post_surveys(participant_id);
