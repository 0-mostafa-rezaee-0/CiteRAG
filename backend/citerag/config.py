"""Runtime settings, read from environment variables (see .env.example)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _env_float(name: str, default: float) -> float:
    return float(os.getenv(name, default))


def _env_int(name: str, default: int) -> int:
    return int(os.getenv(name, default))


@dataclass(frozen=True)
class Settings:
    corpus_dir: Path = field(
        default_factory=lambda: Path(os.getenv("CITERAG_CORPUS_DIR", REPO_ROOT / "data" / "corpus"))
    )
    results_path: Path = field(
        default_factory=lambda: Path(
            os.getenv("CITERAG_RESULTS_PATH", REPO_ROOT / "eval" / "results" / "latest.json")
        )
    )
    # Retrieval
    top_k: int = field(default_factory=lambda: _env_int("CITERAG_TOP_K", 4))
    chunk_words: int = field(default_factory=lambda: _env_int("CITERAG_CHUNK_WORDS", 120))
    # Evidence gate: share of the question's IDF weight that the top chunks must cover
    min_coverage: float = field(default_factory=lambda: _env_float("CITERAG_MIN_COVERAGE", 0.6))
    # Generator: "extractive" (offline, no key), "ollama" or "openai" (any OpenAI-compatible API)
    provider: str = field(default_factory=lambda: os.getenv("CITERAG_PROVIDER", "extractive"))
    model: str = field(default_factory=lambda: os.getenv("CITERAG_MODEL", "llama3.1:8b"))
    base_url: str = field(default_factory=lambda: os.getenv("CITERAG_BASE_URL", ""))
    api_key: str = field(default_factory=lambda: os.getenv("CITERAG_API_KEY", ""))
    timeout_s: float = field(default_factory=lambda: _env_float("CITERAG_TIMEOUT_S", 60.0))


def get_settings() -> Settings:
    return Settings()
