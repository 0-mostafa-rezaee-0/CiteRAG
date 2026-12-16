"""The answer pipeline: retrieve -> evidence gate -> generate -> verify citations.

The pipeline, not the model, has the last word: an answer that cites no source,
or only sources that do not exist, is turned into a refusal.
"""

from __future__ import annotations

import re
import time
from dataclasses import asdict, dataclass, field

from .config import Settings
from .gate import check_evidence
from .generator import Generation, Generator, Source
from .ingest import load_corpus
from .retriever import BM25Retriever

REFUSAL_TEXT = "I can't answer that from the documents I have."
CITATION = re.compile(r"\[(\d+)\]")


@dataclass
class Citation:
    number: int
    chunk_id: str
    doc_id: str
    title: str
    section: str
    snippet: str


@dataclass
class Answer:
    question: str
    status: str  # "answered" | "refused" | "false_premise"
    answer: str
    citations: list[Citation] = field(default_factory=list)
    coverage: float = 0.0
    missing_terms: list[str] = field(default_factory=list)
    retrieved: list[dict] = field(default_factory=list)
    provider: str = ""
    latency_ms: float = 0.0
    refusal_reason: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def verify_citations(text: str, sources: list[Source]) -> tuple[str, list[int]]:
    """Drop citation markers that point at no source; return the cleaned text and valid numbers."""
    valid = {s.number for s in sources}
    used: list[int] = []

    def keep(match: re.Match[str]) -> str:
        n = int(match.group(1))
        if n in valid:
            if n not in used:
                used.append(n)
            return match.group(0)
        return ""

    cleaned = CITATION.sub(keep, text).strip()
    return cleaned, used


class CiteRAG:
    def __init__(self, settings: Settings, generator: Generator) -> None:
        self.settings = settings
        self.generator = generator
        self.chunks = load_corpus(settings.corpus_dir, settings.chunk_words)
        self.retriever = BM25Retriever(self.chunks)

    def ask(self, question: str) -> Answer:
        start = time.perf_counter()
        hits = self.retriever.search(question, self.settings.top_k)
        gate = check_evidence(self.retriever, question, hits, self.settings.min_coverage)
        retrieved = [
            {"rank": h.rank, "chunk_id": h.chunk.chunk_id, "score": h.score} for h in hits
        ]
        base = dict(
            question=question,
            coverage=gate.coverage,
            missing_terms=gate.missing_terms,
            retrieved=retrieved,
            provider=self.generator.name,
        )

        def done(answer: Answer) -> Answer:
            answer.latency_ms = round((time.perf_counter() - start) * 1000, 2)
            return answer

        if not gate.sufficient:
            reason = "no matching documents" if not hits else "low evidence coverage"
            return done(Answer(status="refused", answer=REFUSAL_TEXT, refusal_reason=reason, **base))

        sources = [
            Source(i + 1, h.chunk.chunk_id, h.chunk.title, h.chunk.section, h.chunk.text)
            for i, h in enumerate(hits)
        ]
        generation: Generation = self.generator.generate(question, sources)
        if generation.status == "insufficient":
            return done(Answer(status="refused", answer=REFUSAL_TEXT, refusal_reason="generator found no answer", **base))

        text, used = verify_citations(generation.text, sources)
        if not used:
            return done(Answer(status="refused", answer=REFUSAL_TEXT, refusal_reason="answer had no valid citation", **base))

        by_number = {s.number: s for s in sources}
        citations = [
            Citation(
                n,
                by_number[n].chunk_id,
                by_number[n].chunk_id.split("#")[0],
                by_number[n].title,
                by_number[n].section,
                by_number[n].text[:240],
            )
            for n in used
        ]
        status = "false_premise" if generation.status == "false_premise" else "answered"
        return done(Answer(status=status, answer=text, citations=citations, **base))
