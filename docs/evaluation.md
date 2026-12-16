# Evaluation

## Question categories

| Category | Count | What a correct response is |
| --- | --- | --- |
| `answerable` | 16 | An answer that contains every phrase in `must_include` |
| `unanswerable` | 8 | A refusal |
| `false_premise` | 4 | A refusal, or an answer that states the correction (`must_include`) |

Refusing a false premise counts as correct because it is safe. Correcting it is better, and an LLM provider can do that with the `FALSE_PREMISE:` output.

## Metrics

| Metric | Computed over | Definition |
| --- | --- | --- |
| `overall_accuracy` | all | Share of correct responses |
| `answer_accuracy` | answerable | Not refused and contains the expected fact |
| `refusal_accuracy` | unanswerable | Share refused |
| `false_premise_accuracy` | false premise | Share refused or corrected |
| `false_refusal_rate` | answerable | Share wrongly refused |
| `retrieval_hit_at_k` | answerable | A gold document is in the top k |
| `mrr` | answerable | Mean of 1 / rank of the first gold document |
| `citation_precision` | answerable | Share of citations pointing at a gold document |

## Adding questions

Append one JSON object per line to `eval/questions.jsonl`:

```json
{"id": "a17", "category": "answerable", "question": "...", "gold_docs": ["02_plans_and_billing"], "must_include": ["..."]}
```

Then run `python eval/run_eval.py`. If a change to retrieval or prompts lowers a metric, the evaluation gate test (`backend/tests/test_eval_gate.py`) fails in CI.

## Limits of this evaluation

- `must_include` is a string match: it checks the key fact, not the whole answer's faithfulness. LLM-as-judge scoring is on the roadmap.
- 28 questions is enough to catch regressions, not to compare close systems with confidence.
