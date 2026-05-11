"""FastAPI application for Rota campus routing API.

Run: uvicorn src.api.app:app --reload
Docs: http://localhost:8000/docs

Origins are restricted via ALLOWED_ORIGINS (comma-separated). For local
development unset it (or set to "*") to allow any origin; in production
set it to e.g. "https://rota.streamlit.app".
"""

from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routers import campus, gps, routing, survey

app = FastAPI(
    title="Rota API",
    description=(
        "Psychometric-aware campus mobility optimization API. "
        "Submit personality surveys, receive persona-weighted route suggestions "
        "for Bogazici University campus."
    ),
    version="0.2.1",
)

_allowed = [o.strip() for o in (os.environ.get("ALLOWED_ORIGINS") or "*").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed,
    allow_methods=["POST", "GET", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=3600,
)

app.include_router(survey.router)
app.include_router(routing.router)
app.include_router(campus.router)
app.include_router(gps.router)


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}
