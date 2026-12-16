<h1 align="center">Frontend</h1>

# 1. Purpose

A small Next.js 16 (App Router, TypeScript) interface for asking questions and viewing evaluation results. It only calls the backend API; all logic lives in the backend.

# 2. Contents

| Path | What it is |
| --- | --- |
| [`app/`](app/) | Pages: the ask page and the evaluation dashboard |
| [`lib/`](lib/) | Typed API client |
| `.env.example` | `NEXT_PUBLIC_API_URL`, the backend address |
| `package.json`, `tsconfig.json`, `next.config.mjs` | Project settings |

# 3. Usage

```bash
cp .env.example .env.local
npm install
npm run dev        # http://localhost:3000 (start the backend first)
npm run build      # production build
```

Deploy for free on Vercel's Hobby plan by importing the repo with `frontend` as the root directory and setting `NEXT_PUBLIC_API_URL` to wherever the backend runs.
