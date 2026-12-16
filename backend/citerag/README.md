<h1 align="center">citerag (package)</h1>

# 1. Purpose

The RAG pipeline, split so each step can be read, tested and replaced on its own.

# 2. Contents

| Module | Step | What it does |
| --- | --- | --- |
| `config.py` | Settings | Reads `CITERAG_*` environment variables into one dataclass |
| `ingest.py` | 1. Ingest | Splits Markdown into chunks of at most 120 words, keeping title and section |
| `retriever.py` | 2. Retrieve | Okapi BM25 written from scratch, with light stemming and IDF weights |
| `gate.py` | 3. Gate | Refuses when the top chunks cover too little of the question (IDF-weighted) |
| `generator.py` | 4. Generate | `extractive` (offline), `ollama` (local) or `openai` (any compatible API) |
| `pipeline.py` | 5. Verify | Runs steps 2 to 4, drops invalid citations, refuses uncited answers |
| `api.py` | HTTP | FastAPI app exposing the pipeline and evaluation results |

# 3. Usage

```python
from citerag.config import get_settings
from citerag.generator import build_generator
from citerag.pipeline import CiteRAG

settings = get_settings()
rag = CiteRAG(settings, build_generator(settings))
print(rag.ask("How much does the Plus plan cost per month?").to_dict())
```

To add a provider, write a class with a `name` and a `generate(question, sources)` method that returns a `Generation`, then register it in `build_generator`.
