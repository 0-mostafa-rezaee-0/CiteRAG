<h1 align="center">Evaluation results</h1>

# 1. Purpose

The output of the most recent evaluation run, committed so the numbers in the main README can be checked and the dashboard works right after cloning.

# 2. Contents

| File | What it is |
| --- | --- |
| `latest.json` | Summary metrics, run settings and a row per question; served at `GET /eval/results` |
| `report.md` | The same results as a readable table, plus every miss |

# 3. Usage

Regenerate both files with `python eval/run_eval.py` from the repository root.
