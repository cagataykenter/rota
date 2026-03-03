-- 001_initial_schema.sql
-- Rota project: Initial database schema for Supabase (PostgreSQL + PostGIS)
-- Tables: users, survey_responses, campus graph, routes, simulation runs

-- ---------------------------------------------------------------------------
-- Extensions
-- ---------------------------------------------------------------------------

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ---------------------------------------------------------------------------
-- 1. Users (extends Supabase auth.users)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    -- Persona profile (OCEAN + SS, normalized 0-1)
    openness REAL CHECK (openness >= 0 AND openness <= 1),
    conscientiousness REAL CHECK (conscientiousness >= 0 AND conscientiousness <= 1),
    extraversion REAL CHECK (extraversion >= 0 AND extraversion <= 1),
    agreeableness REAL CHECK (agreeableness >= 0 AND agreeableness <= 1),
    neuroticism REAL CHECK (neuroticism >= 0 AND neuroticism <= 1),
    sensation_seeking REAL CHECK (sensation_seeking >= 0 AND sensation_seeking <= 1),

    -- Classifier output
    archetype_name TEXT,
    archetype_confidence REAL,

    -- Anonymization
    pseudonym_id UUID NOT NULL DEFAULT uuid_generate_v4(),
    consent_given_at TIMESTAMPTZ,
    data_retention_until TIMESTAMPTZ
);

-- Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER profiles_updated_at
    BEFORE UPDATE ON public.profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- ---------------------------------------------------------------------------
-- 2. Survey responses
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.survey_responses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    profile_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    -- Raw responses (15 items, 7-point Likert)
    tipi_responses INTEGER[10] NOT NULL,
    mobility_responses INTEGER[5] NOT NULL,

    -- Scored results (cached)
    ocean_scores JSONB,       -- {"openness": 0.6, "conscientiousness": 0.5, ...}
    mobility_scores JSONB,    -- {"sensation_seeking": 0.7, ...}

    -- Metadata
    completion_time_s REAL,   -- survey completion time in seconds
    device_type TEXT,         -- "mobile", "desktop"
    survey_version TEXT NOT NULL DEFAULT 'v1'
);

-- ---------------------------------------------------------------------------
-- 3. Campus graph (nodes + edges)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.campus_nodes (
    id BIGINT PRIMARY KEY,
    geom GEOMETRY(Point, 4326) NOT NULL,
    elevation_m REAL DEFAULT 0,
    is_building BOOLEAN DEFAULT FALSE,
    building_name TEXT,
    zone_type TEXT  -- "academic", "dormitory", "social", "entrance"
);

CREATE INDEX IF NOT EXISTS idx_campus_nodes_geom ON public.campus_nodes USING gist(geom);

CREATE TABLE IF NOT EXISTS public.campus_edges (
    id BIGSERIAL PRIMARY KEY,
    source_node BIGINT NOT NULL REFERENCES public.campus_nodes(id),
    target_node BIGINT NOT NULL REFERENCES public.campus_nodes(id),
    geom GEOMETRY(LineString, 4326),

    -- Physical attributes
    length_m REAL NOT NULL,
    grade REAL DEFAULT 0,
    is_steps BOOLEAN DEFAULT FALSE,
    surface TEXT,

    -- Annotation attributes (0-1)
    scenic_score REAL DEFAULT 0.3,
    crowding_level REAL DEFAULT 0.4,
    weather_exposure REAL DEFAULT 0.9,
    safety_lighting REAL DEFAULT 0.5,

    -- Metadata
    osm_highway TEXT,
    walk_time_s REAL
);

CREATE INDEX IF NOT EXISTS idx_campus_edges_source ON public.campus_edges(source_node);
CREATE INDEX IF NOT EXISTS idx_campus_edges_target ON public.campus_edges(target_node);

-- ---------------------------------------------------------------------------
-- 4. Computed routes
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.routes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    profile_id UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    -- Route path
    origin_node BIGINT NOT NULL,
    destination_node BIGINT NOT NULL,
    path_nodes BIGINT[] NOT NULL,
    geom GEOMETRY(LineString, 4326),

    -- Route metrics
    total_length_m REAL NOT NULL,
    total_walk_time_s REAL NOT NULL,
    total_elevation_gain_m REAL DEFAULT 0,
    steps_count INTEGER DEFAULT 0,

    -- Normalized attributes (0-1)
    travel_time REAL,
    scenic_score REAL,
    elevation_gain REAL,
    reliability REAL,
    carbon_emission REAL,
    crowding_level REAL,
    weather_exposure REAL,
    safety_lighting REAL,

    -- Cost function output
    persona_cost REAL,
    alignment_score REAL,

    -- LLM re-ranking (nullable — only filled when LLM is used)
    llm_rank INTEGER,
    llm_score REAL,
    llm_justification TEXT,
    llm_model TEXT,

    -- Context
    routing_mode TEXT NOT NULL DEFAULT 'persona' -- 'persona', 'baseline', 'llm'
);

CREATE INDEX IF NOT EXISTS idx_routes_profile ON public.routes(profile_id);

-- ---------------------------------------------------------------------------
-- 5. Simulation runs
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.simulation_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    -- Config
    name TEXT NOT NULL,
    description TEXT,
    n_agents INTEGER NOT NULL,
    trips_per_agent INTEGER NOT NULL DEFAULT 3,
    routing_mode TEXT NOT NULL, -- 'baseline', 'persona', 'llm'
    seed INTEGER,

    -- Results summary
    avg_walk_time_s REAL,
    avg_alignment_score REAL,
    std_alignment_score REAL,
    total_trips INTEGER,

    -- Full config + results as JSONB
    config JSONB,
    results_summary JSONB,

    -- Status
    status TEXT NOT NULL DEFAULT 'pending' -- 'pending', 'running', 'completed', 'failed'
);

-- ---------------------------------------------------------------------------
-- 6. Row Level Security
-- ---------------------------------------------------------------------------

ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.survey_responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.routes ENABLE ROW LEVEL SECURITY;
-- campus_nodes, campus_edges: public read
-- simulation_runs: admin only

-- Profiles: users can read/update own profile
CREATE POLICY profiles_select ON public.profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY profiles_update ON public.profiles
    FOR UPDATE USING (auth.uid() = id);

-- Survey responses: users can insert/read own
CREATE POLICY survey_insert ON public.survey_responses
    FOR INSERT WITH CHECK (auth.uid() = profile_id);

CREATE POLICY survey_select ON public.survey_responses
    FOR SELECT USING (auth.uid() = profile_id);

-- Routes: users can read own routes
CREATE POLICY routes_select ON public.routes
    FOR SELECT USING (auth.uid() = profile_id);

CREATE POLICY routes_insert ON public.routes
    FOR INSERT WITH CHECK (auth.uid() = profile_id);

-- Campus graph: public read access
ALTER TABLE public.campus_nodes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.campus_edges ENABLE ROW LEVEL SECURITY;

CREATE POLICY campus_nodes_public ON public.campus_nodes
    FOR SELECT USING (true);

CREATE POLICY campus_edges_public ON public.campus_edges
    FOR SELECT USING (true);

-- Simulation runs: authenticated users can read
ALTER TABLE public.simulation_runs ENABLE ROW LEVEL SECURITY;

CREATE POLICY simulation_runs_select ON public.simulation_runs
    FOR SELECT USING (auth.role() = 'authenticated');
