<h1 align="center">eval page</h1>

# 1. Purpose

The evaluation dashboard at `/eval`: the headline metrics and how every question was handled.

# 2. Contents

| File | What it is |
| --- | --- |
| `page.tsx` | Fetches `GET /eval/results` and renders metric cards and a results table |

# 3. Usage

Run `python eval/run_eval.py` to refresh the data, then reload the page.
