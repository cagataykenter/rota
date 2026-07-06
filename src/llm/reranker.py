"""LLM route re-ranking agent using GPT-4o-mini.

Takes top-K candidate routes from A*/Dijkstra and re-ranks them using
qualitative context (weather, time of day, persona, campus events).
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from src.core.classifier import Archetype
from src.core.persona import PersonaProfile
from src.routing.pathfinding import RouteResult

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Context models
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class RoutingContext:
    """Qualitative context for LLM re-ranking."""

    weather: str  # e.g. "rainy", "sunny", "cloudy"
    temperature_c: float  # celsius
    time_of_day: str  # e.g. "08:30", "14:00"
    is_dark: bool  # nighttime flag
    campus_events: list[str] = field(default_factory=list)
    special_notes: str = ""


@dataclass(frozen=True, slots=True)
class RankedRoute:
    """A single re-ranked route with justification."""

    original_rank: int  # 0-indexed position from A*
    new_rank: int  # 0-indexed position after LLM re-ranking
    score: float  # LLM-assigned score [0, 1]
    justification: str  # Brief reason for ranking


@dataclass(frozen=True, slots=True)
class ReRankResult:
    """Complete result from LLM re-ranking."""

    ranked_routes: list[RankedRoute]
    model: str
    prompt_tokens: int
    completion_tokens: int
    raw_response: str


# ---------------------------------------------------------------------------
# Prompt templates
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are a campus mobility routing assistant for Bogazici University, Istanbul.

Your task: Re-rank candidate walking routes based on the user's personality profile and current conditions.

RULES:
1. Consider ALL context: weather, time, lighting, persona traits, events.
2. Output ONLY valid JSON — no markdown, no explanation outside JSON.
3. Score each route 0.0 to 1.0 (higher = better match for this person/context).
4. Justification should be 1 sentence, referencing specific context factors.
5. Return routes sorted by score descending (best first)."""

USER_PROMPT_TEMPLATE = """Re-rank these {k} candidate routes for a campus walk.

## Persona
- Type: {archetype_name} ({archetype_description})
- Traits (0-1): O={O:.2f}, C={C:.2f}, E={E:.2f}, A={A:.2f}, N={N:.2f}, SS={SS:.2f}

## Current Conditions
- Weather: {weather}, {temperature_c}°C
- Time: {time_of_day}, Dark: {is_dark}
{events_section}
{notes_section}

## Candidate Routes
{routes_section}

## Required Output Format
```json
{{
  "rankings": [
    {{"route_index": 0, "score": 0.85, "justification": "reason"}},
    ...
  ]
}}
```"""


# ---------------------------------------------------------------------------
# Format helpers
# ---------------------------------------------------------------------------


def _format_route(i: int, route: RouteResult) -> str:
    """Format a single route for the LLM prompt."""
    return (
        f"Route {i}: {route.total_length_m:.0f}m, "
        f"{route.total_walk_time_s:.0f}s walk, "
        f"{route.total_elevation_gain_m:.1f}m elevation, "
        f"scenic={route.avg_scenic_score:.2f}, "
        f"steps={route.steps_count}, "
        f"cost={route.persona_cost:.3f}"
    )


def _format_routes_section(routes: list[RouteResult]) -> str:
    """Format all routes for the prompt."""
    return "\n".join(_format_route(i, r) for i, r in enumerate(routes))


def _format_events(events: list[str]) -> str:
    if not events:
        return ""
    return "- Events: " + "; ".join(events)


def _format_notes(notes: str) -> str:
    if not notes:
        return ""
    return f"- Notes: {notes}"


def build_rerank_prompt(
    routes: list[RouteResult],
    persona: PersonaProfile,
    archetype: Archetype,
    context: RoutingContext,
) -> str:
    """Build the user prompt for LLM re-ranking."""
    return USER_PROMPT_TEMPLATE.format(
        k=len(routes),
        archetype_name=archetype.name,
        archetype_description=archetype.description,
        O=persona.openness,
        C=persona.conscientiousness,
        E=persona.extraversion,
        A=persona.agreeableness,
        N=persona.neuroticism,
        SS=persona.sensation_seeking,
        weather=context.weather,
        temperature_c=context.temperature_c,
        time_of_day=context.time_of_day,
        is_dark=context.is_dark,
        events_section=_format_events(context.campus_events),
        notes_section=_format_notes(context.special_notes),
        routes_section=_format_routes_section(routes),
    )


# ---------------------------------------------------------------------------
# Response parsing
# ---------------------------------------------------------------------------


def parse_rerank_response(
    raw: str,
    n_routes: int,
) -> list[RankedRoute]:
    """Parse LLM JSON response into ranked routes."""
    # Strip markdown code fences if present
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = [line for line in lines if not line.strip().startswith("```")]
        text = "\n".join(lines)

    data = json.loads(text)
    rankings = data["rankings"]

    result: list[RankedRoute] = []
    for new_rank, entry in enumerate(rankings):
        result.append(
            RankedRoute(
                original_rank=int(entry["route_index"]),
                new_rank=new_rank,
                score=float(entry["score"]),
                justification=str(entry["justification"]),
            )
        )

    return result


# ---------------------------------------------------------------------------
# LLM client
# ---------------------------------------------------------------------------


@dataclass
class RouteReRanker:
    """LLM-based route re-ranking agent."""

    model: str = "gpt-4o-mini"
    temperature: float = 0.0
    max_tokens: int = 1024
    api_key: str | None = None
    _log: list[dict[str, Any]] = field(default_factory=list)

    async def rerank(
        self,
        routes: list[RouteResult],
        persona: PersonaProfile,
        archetype: Archetype,
        context: RoutingContext,
    ) -> ReRankResult:
        """Re-rank routes using the LLM."""
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=self.api_key)
        user_prompt = build_rerank_prompt(routes, persona, archetype, context)

        response = await client.chat.completions.create(
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )

        raw = response.choices[0].message.content or ""
        usage = response.usage
        prompt_tokens = usage.prompt_tokens if usage else 0
        completion_tokens = usage.completion_tokens if usage else 0

        ranked = parse_rerank_response(raw, len(routes))

        # Log for reproducibility
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "model": self.model,
            "temperature": self.temperature,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "n_routes": len(routes),
            "persona_type": archetype.name,
            "context_weather": context.weather,
            "raw_response": raw,
        }
        self._log.append(log_entry)
        logger.info("LLM rerank: %d routes, %s", len(routes), archetype.name)

        return ReRankResult(
            ranked_routes=ranked,
            model=self.model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            raw_response=raw,
        )

    @property
    def call_log(self) -> list[dict[str, Any]]:
        """Access the call log for reproducibility analysis."""
        return list(self._log)
