"""Vercel serverless entry — exposes the GPS ingest endpoint.

Vercel's Python runtime expects a top-level ``app`` ASGI handler.
The existing FastAPI app already has the /api/v1/gps router; we
import it as-is and let vercel.json route /api/v1/gps/* requests
to this file.

Why a slim wrapper instead of `src/api/app:app` directly:
  - Tightens CORS to the Streamlit Cloud origin set via env var
  - Lets us strip routers we don't need on Vercel (campus / routing /
    survey are served from inside the Streamlit app, not over HTTP)
  - Gives us one place to add Sentry / structlog later
"""

from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routers import gps

app = FastAPI(
    title="Rota GPS Ingest",
    description="Cloaked GPS ingest endpoint for the Rota field pilot.",
    version="0.2.1",
)

_allowed = (os.environ.get("ALLOWED_ORIGINS") or "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _allowed if o.strip()],
    allow_methods=["POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=3600,
)

app.include_router(gps.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "rota-gps"}
