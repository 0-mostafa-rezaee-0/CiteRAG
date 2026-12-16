<h1 align="center">Evaluation</h1>

# 1. Purpose

Measures whether CiteRAG answers correctly, cites the right documents, and refuses when it should. The same set runs against every provider, so changes can be compared with numbers instead of impressions.

# 2. Contents

| Path | What it is |
| --- | --- |
| `questions.jsonl` | 28 questions: 16 answerable, 8 unanswerable, 4 with a false premise |
| `run_eval.py` | Runs every question through the pipeline and scores it |
| [`results/`](results/) | Output of the latest run (JSON for the dashboard, Markdown report) |

# 3. Usage

From the repository root:

```bash
python eval/run_eval.py                          # default provider (extractive)
python eval/run_eval.py --min-coverage 0.5       # try another gate threshold
CITERAG_PROVIDER=ollama python eval/run_eval.py  # evaluate a local LLM
```

Metric definitions: [`../docs/evaluation.md`](../docs/evaluation.md).
