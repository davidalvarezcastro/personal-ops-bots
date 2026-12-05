# Tasks

## 1. Same-origin SPA and API

- [x] 1.1 Treat empty `VITE_API_BASE_URL` as same-origin (`""`) in the SPA client; verify a frontend test that requests do not target `127.0.0.1` when the env is empty (`ledger-web`)
- [x] 1.2 Serve built static assets and SPA fallback from FastAPI when `index.html` is present, without intercepting `/api/v1`; verify HTTP tests GET `/` and `/entries` return HTML and GET `/api/v1/balance` stays JSON (`ledger-http-api`)

## 2. Image and Compose

- [x] 2.1 Add a Node stage that builds `frontend/` with empty `VITE_API_BASE_URL`, copy `dist` into `/app/static`, and stop excluding all of `frontend/` from `.dockerignore`; verify Dockerfile/dockerignore tests (`income-expense-hosting`)
- [x] 2.2 Add Compose service `income-expense-web` (same GHCR image, `python -m uvicorn` on `0.0.0.0:8000`, `ports: ["8080:8000"]`, shared `./data`, `mem_limit: 192m`) and keep the bot service without `ports:`; verify hosting tests (`income-expense-hosting`)
- [x] 2.3 Document Pi LAN URL `http://<pi-ip>:8080`, phone-on-Wi-Fi, and do-not-forward-on-router; verify README deploy tests (`income-expense-hosting`)

## 3. Integration checks

- [x] 3.1 From `backend/`, run `uv run pytest` and verify the suite passes
- [x] 3.2 From `backend/`, run `uv run ruff check src tests` and `uv run mypy src/income_expense_bot` and verify no errors
- [x] 3.3 From `frontend/`, run `pnpm test` and verify the suite passes

## Workflow follow-up

- Archive the change after review.
- Laptop `buildx --push` and Pi `docker compose pull && docker compose up -d` are operator release steps, not tracked here.
