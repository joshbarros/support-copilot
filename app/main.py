from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from app.copilot import triage

app = FastAPI(title="Support Copilot", version="0.1.0")


class Ticket(BaseModel):
    text: str


@app.get("/health")
def health() -> dict:
    return {"ok": True, "service": "support-copilot"}


@app.post("/triage")
def triage_endpoint(ticket: Ticket) -> dict:
    return triage(ticket.text)
