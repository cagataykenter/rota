-- 005_kvkk_retention.sql
-- KVKK 6-month retention enforcement.
--
-- Consent text promises participant data is deleted 6 months after pilot end.
-- This migration adds:
--   1. `kvkk_deletion_log` — audit trail (who/when/how many rows)
--   2. `public.kvkk_delete_expired(retention_interval)` — idempotent
--      deletion function. Can be called manually OR scheduled.
--   3. A DISABLED pg_cron schedule. The schedule is commented out; the
--      project owner enables it after pilot end by uncommenting and
--      re-running the cron.schedule() line, OR by calling the function
--      manually from the SQL editor.
--
-- Why disabled by default:
--   Auto-deletion is destructive and forever — easier to leave it off
--   until the pilot has ended and the analytical dataset is exported.
--   The function itself is safe to call repeatedly (idempotent: deletes
--   only rows past retention).

-- ────────────────────────────────────────────────────────────────
-- 1. Audit log
-- ────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS public.kvkk_deletion_log (
    id              BIGSERIAL PRIMARY KEY,
    run_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    retention_used  INTERVAL    NOT NULL,
    gps_traces_deleted          INTEGER NOT NULL DEFAULT 0,
    session_events_deleted      INTEGER NOT NULL DEFAULT 0,
    route_choices_deleted       INTEGER NOT NULL DEFAULT 0,
    survey_responses_deleted    INTEGER NOT NULL DEFAULT 0,
    post_surveys_deleted        INTEGER NOT NULL DEFAULT 0,
    participants_anonymized     INTEGER NOT NULL DEFAULT 0,
    note            TEXT
);

COMMENT ON TABLE public.kvkk_deletion_log IS
    'Audit trail of KVKK retention sweeps. Required for proving compliance.';

-- ────────────────────────────────────────────────────────────────
-- 2. The deletion function
--    - Deletes raw GPS, raw surveys, route choices, session events
--      whose created_at < NOW() - retention.
--    - For participants past retention: nulls out personality scores,
--      archetype, pseudonym_id (keeps the row + participant_code so
--      historical ab_group balance is preserved for retrospective audit).
-- ────────────────────────────────────────────────────────────────
CREATE OR REPLACE FUNCTION public.kvkk_delete_expired(
    retention_interval INTERVAL DEFAULT '6 months'
)
RETURNS public.kvkk_deletion_log
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
DECLARE
    cutoff           TIMESTAMPTZ := NOW() - retention_interval;
    n_gps            INTEGER;
    n_events         INTEGER;
    n_routes         INTEGER;
    n_surveys        INTEGER;
    n_post           INTEGER;
    n_anon           INTEGER;
    log_row          public.kvkk_deletion_log;
BEGIN
    DELETE FROM public.gps_traces
        WHERE created_at < cutoff;
    GET DIAGNOSTICS n_gps = ROW_COUNT;

    DELETE FROM public.session_events
        WHERE created_at < cutoff;
    GET DIAGNOSTICS n_events = ROW_COUNT;

    DELETE FROM public.field_route_choices
        WHERE created_at < cutoff;
    GET DIAGNOSTICS n_routes = ROW_COUNT;

    DELETE FROM public.field_survey_responses
        WHERE created_at < cutoff;
    GET DIAGNOSTICS n_surveys = ROW_COUNT;

    DELETE FROM public.field_post_surveys
        WHERE created_at < cutoff;
    GET DIAGNOSTICS n_post = ROW_COUNT;

    -- Anonymize old participant rows: clear PII but keep id + ab_group
    -- for retrospective integrity (e.g. proving group balance to ethics
    -- board years later).
    UPDATE public.participants
        SET openness            = NULL,
            conscientiousness   = NULL,
            extraversion        = NULL,
            agreeableness       = NULL,
            neuroticism         = NULL,
            sensation_seeking   = NULL,
            archetype_name      = NULL,
            archetype_confidence= NULL,
            pseudonym_id        = NULL,
            consent_given_at    = NULL,
            updated_at          = NOW()
        WHERE created_at < cutoff
          AND openness IS NOT NULL;
    GET DIAGNOSTICS n_anon = ROW_COUNT;

    INSERT INTO public.kvkk_deletion_log (
        retention_used,
        gps_traces_deleted, session_events_deleted, route_choices_deleted,
        survey_responses_deleted, post_surveys_deleted, participants_anonymized
    ) VALUES (
        retention_interval,
        n_gps, n_events, n_routes, n_surveys, n_post, n_anon
    ) RETURNING * INTO log_row;

    RETURN log_row;
END;
$$;

COMMENT ON FUNCTION public.kvkk_delete_expired(INTERVAL) IS
    'KVKK retention sweep. Default 6 months. Idempotent. Logs every run.';

-- ────────────────────────────────────────────────────────────────
-- 3. pg_cron schedule (DISABLED — uncomment after pilot end)
-- ────────────────────────────────────────────────────────────────
-- To enable: uncomment the CREATE EXTENSION + cron.schedule lines below
-- and execute. Cron runs weekly on Sunday 03:00 UTC.
--
-- CREATE EXTENSION IF NOT EXISTS pg_cron;
--
-- SELECT cron.schedule(
--     'kvkk-weekly-retention-sweep',
--     '0 3 * * 0',                                 -- Sunday 03:00 UTC
--     $cron$ SELECT public.kvkk_delete_expired('6 months'::INTERVAL); $cron$
-- );
--
-- To stop later:
-- SELECT cron.unschedule('kvkk-weekly-retention-sweep');
--
-- To run a one-off sweep manually any time:
-- SELECT * FROM public.kvkk_delete_expired('6 months'::INTERVAL);
