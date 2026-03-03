"""Simulation context provider for LLM re-ranking.

Generates simulated weather, time-of-day, and campus event contexts
for use in simulation experiments.
"""

from __future__ import annotations

import numpy as np

from src.llm.reranker import RoutingContext

# ---------------------------------------------------------------------------
# Weather scenarios
# ---------------------------------------------------------------------------

WEATHER_SCENARIOS: list[dict[str, object]] = [
    {"weather": "sunny", "temperature_c": 25.0},
    {"weather": "cloudy", "temperature_c": 18.0},
    {"weather": "rainy", "temperature_c": 12.0},
    {"weather": "windy", "temperature_c": 15.0},
    {"weather": "hot", "temperature_c": 35.0},
    {"weather": "cold", "temperature_c": 5.0},
]

# Probabilities for Istanbul spring semester (Mar-Jun)
WEATHER_PROBS = [0.30, 0.25, 0.20, 0.10, 0.10, 0.05]

# ---------------------------------------------------------------------------
# Campus events
# ---------------------------------------------------------------------------

CAMPUS_EVENTS: list[str] = [
    "Midterm exams at Engineering Building",
    "Construction near Science Faculty",
    "Concert at Albert Long Hall",
    "Graduation ceremony at South Campus",
    "Sports event at North Campus",
]


def generate_simulation_context(
    current_minute: int,
    *,
    rng: np.random.Generator | None = None,
    weather_override: str | None = None,
) -> RoutingContext:
    """Generate a routing context for a simulation step.

    Args:
        current_minute: Current time in minutes from midnight.
        rng: Random generator for weather selection.
        weather_override: Force a specific weather condition.
    """
    if rng is None:
        rng = np.random.default_rng()

    # Time of day
    hours = current_minute // 60
    minutes = current_minute % 60
    time_str = f"{hours:02d}:{minutes:02d}"
    is_dark = hours < 7 or hours >= 19

    # Weather
    if weather_override:
        weather = weather_override
        temp = next(
            (s["temperature_c"] for s in WEATHER_SCENARIOS
             if s["weather"] == weather_override),
            20.0,
        )
    else:
        idx = rng.choice(len(WEATHER_SCENARIOS), p=WEATHER_PROBS)
        weather = str(WEATHER_SCENARIOS[idx]["weather"])
        temp = float(WEATHER_SCENARIOS[idx]["temperature_c"])

    # Events (20% chance of an event)
    events: list[str] = []
    if rng.random() < 0.2:
        event_idx = rng.integers(len(CAMPUS_EVENTS))
        events.append(CAMPUS_EVENTS[event_idx])

    return RoutingContext(
        weather=weather,
        temperature_c=temp,
        time_of_day=time_str,
        is_dark=is_dark,
        campus_events=events,
    )
