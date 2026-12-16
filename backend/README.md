<h1 align="center">Backend</h1>

# 1. Purpose

The Python service: the whole RAG pipeline (ingest, retrieve, gate, generate, verify) behind a small FastAPI app.

# 2. Contents

| Path | What it is |
| --- | --- |
| [`citerag/`](citerag/) | The package: one module per pipeline step |
| [`tests/`](tests/) | Unit, API and evaluation-gate tests |
| `requirements.txt` | Runtime dependencies (FastAPI, Uvicorn, httpx, Pydantic) |
| `requirements-dev.txt` | Runtime plus pytest |
| `pytest.ini` | Test settings |
| `Dockerfile` | Container image; build it from the repository root |

# 3. Usage

From the repository root:

```bash
pip install -r backend/requirements-dev.txt
cd backend && pytest                                         # run the tests
uvicorn citerag.api:app --app-dir backend --port 8000        # from the root: start the API
```

Endpoints: `POST /ask`, `GET /documents`, `GET /eval/results`, `GET /health`. Interactive docs at `http://localhost:8000/docs`.

Settings come from environment variables; see [`../.env.example`](../.env.example).
