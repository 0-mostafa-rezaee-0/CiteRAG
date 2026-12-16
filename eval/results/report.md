# CiteRAG evaluation report

- Run at: 2026-12-16T10:35:26+00:00
- Provider: `extractive`, top_k=4, min_coverage=0.6

| Metric | Value |
|---|---|
| n_questions | 28 |
| overall_accuracy | 0.964 |
| answer_accuracy | 0.938 |
| refusal_accuracy | 1.0 |
| false_premise_accuracy | 1.0 |
| false_refusal_rate | 0.062 |
| retrieval_hit_at_k | 1.0 |
| mrr | 1.0 |
| citation_precision | 0.867 |
| median_latency_ms | 0.17 |

## Misses

- **a14** (answerable): Which formats can I export a notebook to? -> `refused`: I can't answer that from the documents I have.
