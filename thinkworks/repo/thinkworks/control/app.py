"""FastAPI control plane. Out of the voice hot path (MP-04)."""
from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="ThinkWorks Control Plane",
    version="0.1.0",
    description="Tenant, model, and node management. Not on the voice path.",
)


class Health(BaseModel):
    status: str
    version: str


@app.get("/healthz", response_model=Health)
def healthz() -> Health:
    return Health(status="ok", version="0.1.0")


@app.get("/")
def root() -> dict:
    return {
        "service": "thinkworks",
        "role": "control-plane",
        "docs": "/docs",
        "promise": "p99 end-to-end voice latency ≤ 300 ms",
    }
