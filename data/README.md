<h1 align="center">Data</h1>

# 1. Purpose

The documents CiteRAG answers from. Kept outside the code so the corpus can be swapped without touching the pipeline.

# 2. Contents

| Folder | What it holds |
| --- | --- |
| [`corpus/`](corpus/) | Six help-center articles about a fictional note-taking app (synthetic) |

# 3. Usage

Point `CITERAG_CORPUS_DIR` at another folder of `.md` or `.txt` files to use your own documents. Remember to write new evaluation questions for them in [`../eval/questions.jsonl`](../eval/questions.jsonl).
