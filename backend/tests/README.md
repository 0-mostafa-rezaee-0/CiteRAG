<h1 align="center">Tests</h1>

# 1. Purpose

Proof that each step works and that answer quality does not regress. No network and no API key are needed: LLM calls are mocked.

# 2. Contents

| File | What it checks |
| --- | --- |
| `conftest.py` | Shared fixtures: settings and an offline pipeline |
| `test_ingest.py` | Chunking keeps titles and sections and respects the word limit |
| `test_retriever.py` | Tokenizing, stemming, ranking and IDF weights |
| `test_gate.py` | The gate passes covered questions and blocks uncovered ones |
| `test_pipeline.py` | Cited answers, refusals, dropping invalid citations, false premises |
| `test_generator.py` | Ollama and OpenAI-compatible request formats, output parsing |
| `test_api.py` | The HTTP endpoints and input validation |
| `test_eval_gate.py` | Runs the full evaluation and fails if quality drops below the bar |

# 3. Usage

```bash
cd backend
pytest            # all tests, about 1 second
pytest -k gate    # only the gate tests
```
