"""Evidence gate: decide whether the retrieved chunks can support an answer at all.

The gate measures IDF-weighted coverage: the share of the question's informative
terms (weighted by how rare they are) that appear in the top chunks. A question
about "Linux backup scheduling" scores low when the corpus never mentions
"scheduling", so CiteRAG refuses instead of guessing.
"""

from __future__ import annotations

from dataclasses import dataclass

from .retriever import BM25Retriever, Hit, tokenize


@dataclass(frozen=True)
class GateResult:
    sufficient: bool
    coverage: float
    missing_terms: list[str]


def evidence_coverage(retriever: BM25Retriever, question: str, hits: list[Hit]) -> GateResult:
    terms = sorted(set(tokenize(question)))
    if not terms or not hits:
        return GateResult(False, 0.0, terms)
    evidence = set()
    for hit in hits:
        c = hit.chunk
        evidence.update(tokenize(f"{c.title} {c.section} {c.text}"))
    total = sum(retriever.term_idf(t) for t in terms)
    covered = sum(retriever.term_idf(t) for t in terms if t in evidence)
    missing = [t for t in terms if t not in evidence]
    coverage = covered / total if total else 0.0
    return GateResult(True, round(coverage, 4), missing)


def check_evidence(
    retriever: BM25Retriever, question: str, hits: list[Hit], min_coverage: float
) -> GateResult:
    result = evidence_coverage(retriever, question, hits)
    return GateResult(result.coverage >= min_coverage and bool(hits), result.coverage, result.missing_terms)
