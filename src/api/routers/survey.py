"""Survey submission and persona profile endpoint."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from src.api.schemas.survey import PersonaResponse, SurveyRequest
from src.core.classifier import PersonaClassifier
from src.core.survey import SurveyResponse, survey_to_persona

router = APIRouter(prefix="/api/v1", tags=["survey"])

_classifier = PersonaClassifier.default()


@router.post("/survey", response_model=PersonaResponse)
def submit_survey(req: SurveyRequest) -> PersonaResponse:
    """Submit survey responses, receive persona profile and routing weights."""
    # Validate Likert range
    for i, val in enumerate(req.responses, start=1):
        if not 1 <= val <= 7:
            raise HTTPException(
                status_code=422,
                detail=f"Item {i}: value {val} not in [1, 7]",
            )

    survey = SurveyResponse(tuple(req.responses))
    result = survey_to_persona(survey)

    classification = _classifier.classify(result.persona)

    weights = result.weights
    return PersonaResponse(
        openness=result.persona.openness,
        conscientiousness=result.persona.conscientiousness,
        extraversion=result.persona.extraversion,
        agreeableness=result.persona.agreeableness,
        neuroticism=result.persona.neuroticism,
        sensation_seeking=result.persona.sensation_seeking,
        archetype_name=classification.archetype.name,
        archetype_name_tr=classification.archetype.name_tr,
        archetype_confidence=classification.confidence,
        weights={
            "time": weights.w_time,
            "scenic": weights.w_scenic,
            "elevation": weights.w_elevation,
            "reliability": weights.w_reliability,
            "carbon": weights.w_carbon,
            "crowding": weights.w_crowding,
            "weather": weights.w_weather,
            "lighting": weights.w_lighting,
        },
        mobility_scores=result.mobility_scores,
    )
