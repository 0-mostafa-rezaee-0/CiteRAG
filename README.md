<h1 align="center">CiteRAG</h1>

<p align="center">
  <b>Retrieval-augmented answers that cite their sources, or honestly say "not enough evidence".</b><br>
  FastAPI · Next.js · BM25 written from scratch · evidence gate · pluggable LLM (offline, Ollama, any OpenAI-compatible API) · evaluation dashboard · CI quality gate
</p>

<p align="center"><b>Live demo:</b> <a href="https://citerag-psi.vercel.app">citerag-psi.vercel.app</a></p>

<p align="center">
  <img alt="tests" src="https://img.shields.io/badge/tests-23%20passing-2E7D32">
  <img alt="refusal accuracy" src="https://img.shields.io/badge/refusal%20accuracy-100%25-2E7D32">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-blue">
</p>

<details>
<summary><b>Table of Contents</b></summary>

- [1. Why this project](#1-why-this-project)
- [2. What it does](#2-what-it-does)
- [3. How it works](#3-how-it-works)
- [4. Quick start](#4-quick-start)
- [5. Choosing an LLM provider](#5-choosing-an-llm-provider)
- [6. Evaluation](#6-evaluation)
- [7. Repository structure](#7-repository-structure)
- [8. Testing and CI](#8-testing-and-ci)
- [9. Design decisions](#9-design-decisions)
- [10. Roadmap](#10-roadmap)
- [11. License](#11-license)

</details>

# 1. Why this project

Most RAG demos show the happy path: a question, a fluent answer. In real products the hard part is everything else:

- **Grounding:** can a reader check where each sentence came from?
- **Refusal:** does the system say "I don't know" when the documents don't cover the question, instead of making something up?
- **False premises:** if the question assumes something untrue ("How do I install the Linux app?" when there is none), does it correct the user?
- **Measurement:** how do you *know* any of this works, and stop it from silently getting worse?

CiteRAG is a small, complete system built around those four questions. It runs fully offline with no API key, so anyone can clone it, run the tests and reproduce the numbers.

# 2. What it does

- Answers questions over a document collection (a synthetic help center for a fictional app, **Lumen Notes**).
- Every answer sentence carries a citation like `[1]` that links to the exact chunk, with title, section and snippet.
- An **evidence gate** refuses before any LLM call when the retrieved text doesn't cover the question.
- After generation, the pipeline **verifies citations**: markers pointing at no source are dropped, and an answer with no valid citation becomes a refusal.
- An **evaluation set** of 28 questions in three categories (answerable, unanswerable, false premise) scores retrieval, answers, citations and refusals.
- A **Next.js UI** with an ask page and an evaluation dashboard.

# 3. How it works

```mermaid
flowchart LR
    Q[Question] --> R[BM25 retriever<br/>top-k chunks]
    R --> G{Evidence gate<br/>IDF-weighted coverage}
    G -- below threshold --> X[Refuse:<br/>not enough evidence]
    G -- enough --> L[Generator<br/>extractive / Ollama / OpenAI-compatible]
    L --> V{Citation check}
    V -- no valid citation --> X
    V -- ok --> A[Answer + citations]
```

1. **Ingest:** Markdown files are split into chunks of at most 120 words. Each chunk keeps its document title and section heading, so citations can say *where* in the document the evidence is.
2. **Retrieve:** an Okapi BM25 index (written from scratch, about 80 lines) returns the top 4 chunks.
3. **Gate:** the gate computes what share of the question's meaningful terms, weighted by IDF (rare words count more), appear in the retrieved chunks. Below `0.6` the system refuses without calling a model. This catches questions like *"Does Lumen Notes offer a student discount?"*: "discount" and "student" appear nowhere.
4. **Generate:** the generator writes an answer from the numbered sources only. LLM providers get a strict prompt with three allowed outputs: a cited answer, `INSUFFICIENT_EVIDENCE`, or `FALSE_PREMISE: <correction> [n]`.
5. **Verify:** citation numbers are checked against the sources actually given. The model cannot cite what it was not shown.

More detail: [docs/architecture.md](docs/architecture.md).

# 4. Quick start

**Requirements:** Python 3.11+ and Node.js 20+. No API key needed.

```bash
git clone https://github.com/0-mostafa-rezaee-0/CiteRAG.git
cd CiteRAG

# 1) Backend
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements-dev.txt
cd backend && pytest && cd ..                 # 23 tests, about 1 second
python eval/run_eval.py                       # writes eval/results/latest.json
uvicorn citerag.api:app --app-dir backend --reload --port 8000

# 2) Frontend (new terminal)
cd frontend
cp .env.example .env.local
npm install
npm run dev                                   # http://localhost:3000
```

Try the API directly:

```bash
curl -s localhost:8000/ask -H 'Content-Type: application/json' \
  -d '{"question": "How much does the Plus plan cost per month?"}' | python -m json.tool
```

Or with Docker (backend only): `docker build -f backend/Dockerfile -t citerag . && docker run -p 8000:8000 citerag`.

# 5. Choosing an LLM provider

The generator is chosen with `CITERAG_PROVIDER` (see [.env.example](.env.example)). All three return the same shape, so the API, UI and evaluation don't change.

| Provider | Cost | Setup | Use it for |
| --- | --- | --- | --- |
| `extractive` (default) | Free, offline | Nothing | Tests, CI, a deterministic baseline |
| `ollama` | Free, local | `ollama pull llama3.1:8b` | Fluent answers on your own machine |
| `openai` | Depends on the API | `CITERAG_BASE_URL` + `CITERAG_API_KEY` | Any OpenAI-compatible endpoint (OpenAI, Groq, vLLM, LM Studio...) |

```bash
CITERAG_PROVIDER=ollama CITERAG_MODEL=llama3.1:8b python eval/run_eval.py
```

Running the same evaluation across providers is the point: you can see whether a bigger model actually improves correctness, or only fluency.

# 6. Evaluation

`python eval/run_eval.py` runs [eval/questions.jsonl](eval/questions.jsonl) and writes [eval/results/latest.json](eval/results/latest.json) (shown on the dashboard) and [eval/results/report.md](eval/results/report.md).

Current results, offline `extractive` provider:

| Metric | Value | Meaning |
| --- | --- | --- |
| Overall accuracy | **96%** | 27 of 28 questions handled correctly |
| Answer accuracy | 94% | Answerable questions answered with the right fact |
| Refusal accuracy | **100%** | Every unanswerable question refused |
| False-premise handling | **100%** | Every false premise refused or corrected |
| False refusal rate | 6% | Answerable questions wrongly refused |
| Retrieval hit@4 | 100% | The right document was in the top 4 |
| Citation precision | 87% | Citations that point at the right document |

**The one miss is instructive.** *"Which formats can I export a notebook to?"* is refused because the word "formats" never appears in the docs (they say "Markdown files in a ZIP archive or a single PDF"). That is the classic weakness of lexical retrieval: vocabulary mismatch. It is exactly what the roadmap's hybrid retrieval targets, and the evaluation will show whether it helps.

How each metric is scored: [docs/evaluation.md](docs/evaluation.md).

# 7. Repository structure

```text
CiteRAG/
├── backend/            FastAPI service and the RAG pipeline
│   ├── citerag/        ingest, retriever, gate, generator, pipeline, api
│   └── tests/          unit, API and evaluation-gate tests
├── data/corpus/        the documents answered from (synthetic help center)
├── eval/               questions, scoring script, results
├── frontend/           Next.js app: ask page and evaluation dashboard
├── docs/               architecture and evaluation notes
└── .github/workflows/  CI: tests, evaluation report, frontend build
```

Every folder has its own README that explains what is inside.

# 8. Testing and CI

- `backend/tests/` covers chunking, BM25 ranking, the evidence gate, citation checking, all three providers (LLM calls are mocked with `httpx.MockTransport`) and the API.
- `test_eval_gate.py` runs the full evaluation and **fails the build if quality drops**: refusal accuracy and false-premise handling must stay at 100%, answer accuracy at 90% or more.
- GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs the tests, posts the evaluation report to the job summary, and type-checks and builds the frontend.

# 9. Design decisions

- **BM25 from scratch, no vector database.** For a few hundred chunks, BM25 is fast, explainable and needs no GPU or key. Writing it also exposes the IDF weights the evidence gate reuses.
- **Refuse before generating.** The cheapest hallucination is the one you never ask a model to produce. The gate also saves LLM calls.
- **The pipeline has the last word, not the model.** Citation checking happens in code, so a model that ignores the prompt still cannot return uncited text.
- **Synthetic corpus.** A fictional product means no licensing questions and fully reproducible evaluation. Swap in your own documents by dropping files into `data/corpus/`.

# 10. Roadmap

- [ ] Hybrid retrieval: BM25 + embeddings with reciprocal rank fusion (targets the vocabulary-mismatch miss)
- [ ] Cross-encoder re-ranking of the top 20 chunks
- [ ] LLM-as-judge scoring for faithfulness, side by side with the rule-based metrics
- [ ] Sentence-level citation checking (each sentence must be supported by the chunk it cites)
- [ ] Larger open corpus (an OpenStax textbook, CC BY 4.0) with its own question set
- [ ] Tracing with Langfuse

# 11. License

MIT. See [LICENSE](LICENSE). The documents in `data/corpus/` describe a fictional product and are synthetic.
