# Design

## Context

See `proposal.md` for motivation. Compose today is one GHCR service (`python -m income_expense_bot`), no `ports:`, `mem_limit: 384m`, `./data:/data`. Dockerfile is Python-only; `.dockerignore` excludes `frontend/`. FastAPI has no static mount. SPA `api.ts` defaults `VITE_API_BASE_URL` to `http://127.0.0.1:8000`. Vue uses `createWebHistory`. Hosting tests assert Compose has no `ports:` anywhere. HTTP `Config.from_env` still requires Telegram env; the Pi `.env` already has it.

## Goals / Non-Goals

**Goals:**

- One GHCR image: Python runtime plus baked Vite `dist`.
- Two Compose services, shared SQLite volume, web on host `:8080` all interfaces.
- Same-origin `/api/v1` + SPA fallback; relative fetch in the production build.
- Laptop `buildx --push` (release) or `docker compose up --build` (local); Pi `pull` + `up` only (do not build on the Pi).

**Non-Goals:**

- nginx/Caddy, TLS, auth, port 80, GitHub Actions, building on the Pi, merging bot and uvicorn in one container.

## Decisions

### 1. Same image, two commands

Keep `ghcr.io/davidalvarezcastro/income-expense-bot`. Both services MAY set `build: .` next to that image name so a laptop `compose up --build` tags the GHCR name locally. Pi operators `docker compose pull` first so Compose does not build on 1 GB RAM.

Bot service: default `CMD` (`python -m income_expense_bot`). Web service: `command: python -m uvicorn income_expense_bot.interfaces.http.app:app --host 0.0.0.0 --port 8000` and `ports: ["8080:8000"]`. Using `python -m uvicorn` matches the bot entrypoint and does not require a `uvicorn` executable on `PATH` (bare `uvicorn` fails on images where the console script is missing). Web `mem_limit: 192m`. Same `user: "1000:1000"`, `env_file`, `LEDGER_SQLITE_PATH`.

**Alternative:** second GHCR package. Rejected: two pulls, two tags for one release. **Alternative:** one container, two processes. Rejected: crash/logs isolation. **Alternative:** Compose `command: uvicorn ...`. Rejected: runc `exec: "uvicorn": executable file not found in $PATH` when the image `PATH` or venv scripts do not expose that binary.

### 2. Multi-stage Dockerfile

Node (bookworm) stage: copy `frontend/` (not `node_modules`), `pnpm install --frozen-lockfile`, `VITE_API_BASE_URL=` `pnpm build`. Python stages unchanged, then `COPY --from=frontend /web/dist /app/static`. Default `CMD` stays the bot.

`.dockerignore`: stop excluding all of `frontend/`; ignore `frontend/node_modules` and `frontend/dist`. Keep `.env` out.

### 3. FastAPI serves dist when present

Mount assets and SPA fallback only if `/app/static/index.html` exists (or `LEDGER_STATIC_DIR`). Catch-all GET that is not `/api` returns `index.html`. Local `uvicorn` without dist keeps API-only behavior. CORS stays for Vite (`localhost:5173`).

### 4. Relative API base

Production build: empty `VITE_API_BASE_URL` so `fetch` uses `/api/v1/...`. Dev: `.env.example` still `http://127.0.0.1:8000`. `api.ts`: treat missing/empty as `""`.

### 5. Tests

Compose: bot service has no `ports:`; web service has `8080:8000`; both GHCR image; web command is `python -m uvicorn`. HTTP tests GET `/` and `/entries` with a temp dist dir, and `/api/v1/balance` still JSON. Frontend test or unit that empty base is same-origin. README: `http://<pi-ip>:8080`, no router forward; Pi pull before up. Update `test_docker_files.py` (no global `assert "ports:" not in text`).

## Risks / Trade-offs

- [Unauthenticated API on LAN] → Document LAN-only; do not forward 8080 on the router.
- [Pi RAM: bot 384m + web 192m] → Stay under 1 GB with OS; bump web limit only if OOM.
- [SQLite two containers] → Same bind mount + existing WAL.
- [Docker build copies frontend] → `.dockerignore` must not drop `frontend/src`.
- [Pi `up` without pull] → README: pull first so `build: .` does not run on the Pi.

## Migration Plan

1. Relative fetch + FastAPI static fallback (tests with a fixture dist).
2. Dockerfile Node stage + compose web service; hosting tests.
3. README Pi URL; `buildx --push`; Pi `pull` + `up`.
