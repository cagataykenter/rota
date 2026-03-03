"""FastAPI application for Rota campus routing API.

Run: uvicorn src.api.app:app --reload
Docs: http://localhost:8000/docs
"""

from __future__ import annotations

from fastapi import FastAPI

from src.api.routers import campus, routing, survey

app = FastAPI(
    title="Rota API",
    description=(
        "Psychometric-aware campus mobility optimization API. "
        "Submit personality surveys, receive persona-weighted route suggestions "
        "for Bogazici University campus."
    ),
    version="0.1.0",
)

app.include_router(survey.router)
app.include_router(routing.router)
app.include_router(campus.router)


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}
