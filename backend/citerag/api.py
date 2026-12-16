"""FastAPI app: POST /ask, GET /documents, GET /eval/results, GET /health."""

from __future__ import annotations

import json
from functools import lru_cache

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import __version__
from .config import get_settings
from .generator import build_generator
from .pipeline import CiteRAG

app = FastAPI(title="CiteRAG", version=__version__)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # demo setting; restrict to your frontend's URL in production
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@lru_cache(maxsize=1)
def get_engine() -> CiteRAG:
    settings = get_settings()
    return CiteRAG(settings, build_generator(settings))


@app.get("/health")
def health() -> dict:
    engine = get_engine()
    return {"status": "ok", "version": __version__, "provider": engine.generator.name, "chunks": len(engine.chunks)}


@app.post("/ask")
def ask(request: AskRequest) -> dict:
    try:
        return get_engine().ask(request.question.strip()).to_dict()
    except Exception as exc:  # surface provider errors (e.g. model offline) as a clear 502
        raise HTTPException(status_code=502, detail=f"Answer generation failed: {exc}") from exc


@app.get("/documents")
def documents() -> list[dict]:
    seen: dict[str, dict] = {}
    for chunk in get_engine().chunks:
        doc = seen.setdefault(chunk.doc_id, {"doc_id": chunk.doc_id, "title": chunk.title, "chunks": 0})
        doc["chunks"] += 1
    return list(seen.values())


@app.get("/eval/results")
def eval_results() -> dict:
    path = get_settings().results_path
    if not path.exists():
        raise HTTPException(status_code=404, detail="No evaluation results yet. Run: python eval/run_eval.py")
    return json.loads(path.read_text(encoding="utf-8"))
