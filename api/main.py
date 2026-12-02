"""Raitha Mithra API — placeholder for Phase 0.

Phase 4 adds POST /ask, which runs the LangGraph agent.
"""

from fastapi import FastAPI

app = FastAPI(title="Raitha Mithra AI API", version="0.0.1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
