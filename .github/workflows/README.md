<h1 align="center">Workflows</h1>

# 1. Purpose

Checks that run on every push and pull request, so a change that breaks the code or lowers answer quality is caught before it is merged.

# 2. Contents

| File | Jobs |
| --- | --- |
| `ci.yml` | **backend:** install, run the tests (including the evaluation quality gate), add the evaluation report to the job summary. **frontend:** install, type-check, build. |

# 3. Usage

Runs automatically. To reproduce locally, follow the Quick start in the main README.
