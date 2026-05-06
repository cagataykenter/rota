-- 004_route_choice_ab_split.sql
-- Phase B fix (2026-05-06): the original schema collapsed two orthogonal
-- concepts into one column:
--   * "ab_condition"  — experimental group (persona vs control)
--   * "transport_mode" — what the user picked in the UI (walk vs multimodal)
--
-- The pilot app was sending the transport_mode value ("walk_only" /
-- "multimodal") into routing_mode, which violated the original CHECK
-- constraint (IN 'persona', 'baseline'). Combined with the silent
-- exception handlers in pilot_routes.py, every route choice was
-- failing to persist without raising any visible error.
--
-- This migration:
--   1. Splits routing_mode into ab_condition + transport_mode.
--   2. Backfills both from the legacy column where possible.
--   3. Drops the bad CHECK constraint and adds the right ones.

ALTER TABLE public.field_route_choices
    ADD COLUMN IF NOT EXISTS ab_condition TEXT,
    ADD COLUMN IF NOT EXISTS transport_mode TEXT DEFAULT 'walk_only';

-- Backfill: any legacy row whose routing_mode is 'persona' or 'baseline'
-- represents the experimental condition; transport_mode defaults to walk.
UPDATE public.field_route_choices
SET ab_condition = routing_mode
WHERE ab_condition IS NULL
  AND routing_mode IN ('persona', 'baseline', 'control');

-- Any other legacy value (walk_only, multimodal) was a transport mode
-- that landed in the wrong column; recover it where possible.
UPDATE public.field_route_choices
SET transport_mode = routing_mode
WHERE routing_mode IN ('walk_only', 'multimodal');

-- Drop the misleading CHECK and replace with the right constraints.
ALTER TABLE public.field_route_choices
    DROP CONSTRAINT IF EXISTS field_route_choices_routing_mode_check;

ALTER TABLE public.field_route_choices
    ADD CONSTRAINT field_route_choices_ab_condition_check
        CHECK (ab_condition IN ('persona', 'control')),
    ADD CONSTRAINT field_route_choices_transport_mode_check
        CHECK (transport_mode IN ('walk_only', 'multimodal'));

-- routing_mode kept for compatibility but no longer constrained; will be
-- removed in a future migration once analysis scripts are updated.
ALTER TABLE public.field_route_choices
    ALTER COLUMN routing_mode DROP NOT NULL;

COMMENT ON COLUMN public.field_route_choices.ab_condition IS
    'Experimental group: persona = persona-weighted routes, control = utilitarian baseline';
COMMENT ON COLUMN public.field_route_choices.transport_mode IS
    'User-selected transport: walk_only or multimodal';
