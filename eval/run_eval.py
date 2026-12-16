"""Run the CiteRAG evaluation set and write results for the dashboard.

Usage (from the repo root):
    python eval/run_eval.py                  # uses CITERAG_PROVIDER (default: extractive)
    python eval/run_eval.py --min-coverage 0.5

Writes eval/results/latest.json (read by the API and the /eval page) and
eval/results/report.md (a human-readable summary).

Scoring rules
- answerable: correct if the answer is not refused and contains every must_include phrase
  (case-insensitive). Retrieval is scored with hit@k (any gold doc in the top k) and MRR.
- unanswerable: correct if the system refuses.
- false_premise: correct if the system refuses OR answers with text that states the
  correction (must_include). Refusing a false premise is safe; correcting it is better.
- citation precision: share of citations that point at a gold document (answerable only).
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from citerag.config import get_settings  # noqa: E402
from citerag.generator import build_generator  # noqa: E402
from citerag.pipeline import CiteRAG  # noqa: E402

QUESTIONS = Path(__file__).with_name("questions.jsonl")


def load_questions(path: Path = QUESTIONS) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def contains_all(text: str, phrases: list[str]) -> bool:
    low = text.lower()
    return all(p.lower() in low for p in phrases)


def score_one(q: dict, ans: dict) -> dict:
    refused = ans["status"] == "refused"
    retrieved_docs = [r["chunk_id"].split("#")[0] for r in ans["retrieved"]]
    gold = set(q["gold_docs"])
    first_gold_rank = next((i + 1 for i, d in enumerate(retrieved_docs) if d in gold), None)
    cited_docs = [c["doc_id"] for c in ans["citations"]]

    if q["category"] == "answerable":
        correct = (not refused) and contains_all(ans["answer"], q["must_include"])
    elif q["category"] == "unanswerable":
        correct = refused
    else:  # false_premise
        correct = refused or contains_all(ans["answer"], q["must_include"])

    return {
        "id": q["id"],
        "category": q["category"],
        "question": q["question"],
        "status": ans["status"],
        "answer": ans["answer"],
        "correct": correct,
        "refused": refused,
        "coverage": round(ans["coverage"], 3),
        "hit": first_gold_rank is not None if gold else None,
        "reciprocal_rank": (1 / first_gold_rank if first_gold_rank else 0.0) if gold else None,
        "citation_precision": (
            sum(d in gold for d in cited_docs) / len(cited_docs) if (gold and cited_docs) else None
        ),
        "cited_docs": cited_docs,
        "latency_ms": ans["latency_ms"],
    }


def mean(values: list[float]) -> float | None:
    values = [v for v in values if v is not None]
    return round(statistics.mean(values), 3) if values else None


def summarize(rows: list[dict]) -> dict:
    def of(cat: str) -> list[dict]:
        return [r for r in rows if r["category"] == cat]

    answerable, unanswerable, false_premise = of("answerable"), of("unanswerable"), of("false_premise")
    return {
        "n_questions": len(rows),
        "overall_accuracy": mean([float(r["correct"]) for r in rows]),
        "answer_accuracy": mean([float(r["correct"]) for r in answerable]),
        "refusal_accuracy": mean([float(r["correct"]) for r in unanswerable]),
        "false_premise_accuracy": mean([float(r["correct"]) for r in false_premise]),
        "false_refusal_rate": mean([float(r["refused"]) for r in answerable]),
        "retrieval_hit_at_k": mean([float(r["hit"]) for r in answerable]),
        "mrr": mean([r["reciprocal_rank"] for r in answerable]),
        "citation_precision": mean([r["citation_precision"] for r in answerable]),
        "median_latency_ms": round(statistics.median(r["latency_ms"] for r in rows), 2),
    }


def write_report(result: dict, path: Path) -> None:
    s = result["summary"]
    lines = [
        "# CiteRAG evaluation report",
        "",
        f"- Run at: {result['run_at']}",
        f"- Provider: `{result['config']['provider']}`, top_k={result['config']['top_k']}, "
        f"min_coverage={result['config']['min_coverage']}",
        "",
        "| Metric | Value |",
        "|---|---|",
    ]
    lines += [f"| {k} | {v} |" for k, v in s.items()]
    lines += ["", "## Misses", ""]
    misses = [r for r in result["rows"] if not r["correct"]]
    if not misses:
        lines.append("None.")
    for r in misses:
        lines.append(f"- **{r['id']}** ({r['category']}): {r['question']} -> `{r['status']}`: {r['answer'][:160]}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(min_coverage: float | None = None, out_dir: Path | None = None) -> dict:
    settings = get_settings()
    if min_coverage is not None:
        settings = replace(settings, min_coverage=min_coverage)
    engine = CiteRAG(settings, build_generator(settings))
    rows = [score_one(q, engine.ask(q["question"]).to_dict()) for q in load_questions()]
    result = {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config": {
            "provider": engine.generator.name,
            "top_k": settings.top_k,
            "min_coverage": settings.min_coverage,
            "chunk_words": settings.chunk_words,
        },
        "summary": summarize(rows),
        "rows": rows,
    }
    out_dir = out_dir or settings.results_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "latest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    write_report(result, out_dir / "report.md")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--min-coverage", type=float, default=None)
    args = parser.parse_args()
    result = run(args.min_coverage)
    for key, value in result["summary"].items():
        print(f"{key:>24}: {value}")


if __name__ == "__main__":
    main()
