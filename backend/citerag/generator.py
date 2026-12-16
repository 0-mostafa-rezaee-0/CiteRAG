"""Answer generators behind one interface, chosen by CITERAG_PROVIDER.

- "extractive": offline baseline. Picks the source sentences that best match the
  question and cites them. No model, no key, fully deterministic (used in CI).
- "ollama": a local model through Ollama's chat API (free, runs on a laptop).
- "openai": any OpenAI-compatible chat endpoint (OpenAI, Groq, Gemini's OpenAI
  endpoint, vLLM, LM Studio...). Set CITERAG_BASE_URL and CITERAG_API_KEY.

Every generator returns text with [n] markers that point at numbered sources.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Protocol

import httpx

from .config import Settings
from .retriever import tokenize

INSUFFICIENT = "INSUFFICIENT_EVIDENCE"
FALSE_PREMISE = "FALSE_PREMISE"

SYSTEM_PROMPT = f"""You answer questions using ONLY the numbered sources provided.
Rules:
1. Every sentence of your answer must end with at least one citation like [1] or [2][3].
2. If the sources do not contain the answer, reply with exactly: {INSUFFICIENT}
3. If the question assumes something the sources contradict, reply:
   {FALSE_PREMISE}: <one sentence correcting it, with a citation>
4. Be brief: at most three sentences. Never use outside knowledge."""


@dataclass(frozen=True)
class Source:
    number: int
    chunk_id: str
    title: str
    section: str
    text: str


@dataclass(frozen=True)
class Generation:
    status: str  # "answered" | "insufficient" | "false_premise"
    text: str


class Generator(Protocol):
    name: str

    def generate(self, question: str, sources: list[Source]) -> Generation: ...


def format_sources(sources: list[Source]) -> str:
    lines = []
    for s in sources:
        where = f"{s.title} > {s.section}" if s.section else s.title
        lines.append(f"[{s.number}] ({where}) {s.text}")
    return "\n".join(lines)


def parse_model_output(raw: str) -> Generation:
    text = raw.strip()
    if text.upper().startswith(INSUFFICIENT):
        return Generation("insufficient", "")
    if text.upper().startswith(FALSE_PREMISE):
        body = text.split(":", 1)[1].strip() if ":" in text else ""
        return Generation("false_premise", body)
    return Generation("answered", text)


class ExtractiveGenerator:
    """Deterministic baseline: best-matching sentences, each with its citation."""

    name = "extractive"

    def __init__(self, max_sentences: int = 2) -> None:
        self.max_sentences = max_sentences

    def generate(self, question: str, sources: list[Source]) -> Generation:
        q_terms = set(tokenize(question))
        candidates: list[tuple[float, int, str]] = []
        for s in sources:
            for sentence in re.split(r"(?<=[.!?])\s+", s.text):
                overlap = q_terms & set(tokenize(sentence))
                if overlap:
                    # Earlier sources rank higher on ties: retrieval order is evidence too.
                    candidates.append((len(overlap) - 0.01 * s.number, s.number, sentence.strip()))
        if not candidates:
            return Generation("insufficient", "")
        candidates.sort(key=lambda c: -c[0])
        picked = candidates[: self.max_sentences]
        return Generation("answered", " ".join(f"{sent} [{num}]" for _, num, sent in picked))


class OllamaGenerator:
    name = "ollama"

    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        self.model = settings.model
        self.url = (settings.base_url or "http://localhost:11434").rstrip("/") + "/api/chat"
        self.client = client or httpx.Client(timeout=settings.timeout_s)

    def generate(self, question: str, sources: list[Source]) -> Generation:
        payload = {
            "model": self.model,
            "stream": False,
            "options": {"temperature": 0},
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Sources:\n{format_sources(sources)}\n\nQuestion: {question}"},
            ],
        }
        response = self.client.post(self.url, json=payload)
        response.raise_for_status()
        return parse_model_output(response.json()["message"]["content"])


class OpenAICompatibleGenerator:
    name = "openai"

    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        if not settings.base_url:
            raise ValueError("CITERAG_BASE_URL is required for the openai provider")
        self.model = settings.model
        self.url = settings.base_url.rstrip("/") + "/chat/completions"
        headers = {"Authorization": f"Bearer {settings.api_key}"} if settings.api_key else {}
        self.client = client or httpx.Client(timeout=settings.timeout_s, headers=headers)

    def generate(self, question: str, sources: list[Source]) -> Generation:
        payload = {
            "model": self.model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Sources:\n{format_sources(sources)}\n\nQuestion: {question}"},
            ],
        }
        response = self.client.post(self.url, json=payload)
        response.raise_for_status()
        return parse_model_output(response.json()["choices"][0]["message"]["content"])


def build_generator(settings: Settings, client: httpx.Client | None = None) -> Generator:
    provider = settings.provider.lower()
    if provider == "extractive":
        return ExtractiveGenerator()
    if provider == "ollama":
        return OllamaGenerator(settings, client)
    if provider == "openai":
        return OpenAICompatibleGenerator(settings, client)
    raise ValueError(f"Unknown CITERAG_PROVIDER: {settings.provider!r}")
