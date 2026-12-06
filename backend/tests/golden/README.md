# Golden fixtures

Canonical GRIL eval cases live under the shipped package so production images can run them:

`backend/app/data/golden/gril_cases.json`

(`backend/Dockerfile` copies `app/` only; `tests/` is dockerignored.)
