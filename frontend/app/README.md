<h1 align="center">app</h1>

# 1. Purpose

The Next.js App Router pages.

# 2. Contents

| Path | Route | What it shows |
| --- | --- | --- |
| `layout.tsx` | all | Top bar with navigation |
| `page.tsx` | `/` | Question box, example questions, the answer with its status, coverage and numbered sources |
| [`eval/page.tsx`](eval/) | `/eval` | Metric cards and a per-question table, misses highlighted |
| `globals.css` | all | Plain CSS, no UI framework |

# 3. Usage

Both pages are client components that call the backend through [`../lib/api.ts`](../lib/api.ts).
