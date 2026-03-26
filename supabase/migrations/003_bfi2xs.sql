-- 003_bfi2xs.sql
-- Add BFI-2-XS convergent validity columns to field_survey_responses.
-- BFI-2-XS is a 15-item personality instrument used on return visits
-- alongside the initial TIPI-TR for convergent validity assessment.

ALTER TABLE public.field_survey_responses
    ADD COLUMN IF NOT EXISTS bfi2xs_responses INTEGER[15],
    ADD COLUMN IF NOT EXISTS bfi2xs_mobility_responses INTEGER[5],
    ADD COLUMN IF NOT EXISTS bfi2xs_ocean_scores JSONB,
    ADD COLUMN IF NOT EXISTS survey_instrument TEXT DEFAULT 'tipi_tr';

-- Make tipi_responses nullable so BFI-2-XS-only rows can be inserted
ALTER TABLE public.field_survey_responses
    ALTER COLUMN tipi_responses DROP NOT NULL;

ALTER TABLE public.field_survey_responses
    ALTER COLUMN mobility_responses DROP NOT NULL;

COMMENT ON COLUMN public.field_survey_responses.survey_instrument IS
    'Which instrument: tipi_tr (initial) or bfi2xs (return visit)';
