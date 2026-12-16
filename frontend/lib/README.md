<h1 align="center">lib</h1>

# 1. Purpose

Code shared by the pages.

# 2. Contents

| File | What it is |
| --- | --- |
| `api.ts` | Typed client for the backend: `ask()` and `getEvalResults()`, plus the response types |

# 3. Usage

```ts
import { ask } from "@/lib/api";
const answer = await ask("How much does the Plus plan cost per month?");
```
