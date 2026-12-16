# Architecture

## Request path

```mermaid
sequenceDiagram
    participant UI as Next.js UI
    participant API as FastAPI /ask
    participant P as Pipeline
    participant R as BM25Retriever
    participant G as Evidence gate
    participant L as Generator
    UI->>API: POST {question}
    API->>P: ask(question)
    P->>R: search(question, k=4)
    R-->>P: ranked chunks
    P->>G: coverage of question terms
    alt coverage < 0.6
        P-->>API: refused (no model call)
    else enough evidence
        P->>L: question + numbered sources
        L-->>P: text with [n] markers
        P->>P: drop invalid [n]; refuse if none left
        P-->>API: answer + citations
    end
    API-->>UI: JSON
```

## Modules (`backend/citerag/`)

| Module | Job | Key idea |
| --- | --- | --- |
| `config.py` | Settings from environment variables | One frozen dataclass, sensible defaults |
| `ingest.py` | Markdown to chunks | Keeps title and section for every chunk |
| `retriever.py` | Okapi BM25 (k1=1.5, b=0.75) | Light stemming; exposes IDF to the gate |
| `gate.py` | Is there enough evidence? | IDF-weighted share of question terms found in the top chunks |
| `generator.py` | Turn sources into an answer | One interface, three providers |
| `pipeline.py` | Orchestration and citation checking | The pipeline, not the model, decides what is returned |
| `api.py` | HTTP layer | `/ask`, `/documents`, `/eval/results`, `/health` |

## Why an IDF-weighted gate

A plain "how many question words were found" check is fooled by common words. Weighting by IDF means that missing a rare, specific word ("discount", "Zapier") counts far more than missing a common one ("note", "plan"). Unanswerable questions in the evaluation set score between 0% and 44% coverage; answerable ones between 65% and 100%, so a threshold of 0.6 separates them.

## Response shape

```json
{
  "status": "answered | refused | false_premise",
  "answer": "Plus costs 4 US dollars per month ... [1]",
  "citations": [{"number": 1, "chunk_id": "02_plans_and_billing#0", "title": "Plans and Billing", "section": "Plans", "snippet": "..."}],
  "coverage": 1.0,
  "missing_terms": [],
  "provider": "extractive",
  "latency_ms": 0.2,
  "refusal_reason": ""
}
```
