<h1 align="center">api</h1>

# 1. Purpose

Entry point for hosting the backend on Vercel as a Python function. It only imports the FastAPI app; all logic stays in `backend/citerag/`.

# 2. Contents

| File | What it is |
| --- | --- |
| `index.py` | Adds `backend/` to the import path and exposes `app` from `citerag.api` |

The root `requirements.txt` lists what Vercel installs for this function.

# 3. Usage

Deploy the repository root as a Vercel project (framework: FastAPI). The frontend is a second Vercel project with root directory `frontend/` and `NEXT_PUBLIC_API_URL` set to the API's URL.
