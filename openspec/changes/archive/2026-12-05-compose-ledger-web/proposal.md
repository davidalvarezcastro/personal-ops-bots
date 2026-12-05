# Proposal

## Why

Compose on the home Raspberry Pi runs only the Telegram bot and publishes no ports. The Vue ledger is a laptop-only Vite + uvicorn pair, so a phone on the home Wi-Fi cannot open it. The operator needs the same SPA and API on the Pi at `http://<pi-ip>:<port>` for LAN devices.

## What Changes

- Compose gains a second service that serves the ledger SPA and HTTP API on one origin. Host port **8080** maps to the container; devices on home Wi-Fi (including the operator's phone) open `http://<raspberry-ip>:8080`.
- The Telegram bot service stays restartable, GHCR-based, and **without** published ports.
- Both services share `./data` SQLite. Same GHCR image as today (`income-expense-bot`); the web service overrides `command` to `python -m uvicorn` (same `python` as the bot `CMD`, not a `uvicorn` binary on `PATH`).
- FastAPI serves the Vite `dist` for non-`/api` paths (history fallback for `/` and `/entries`). Production fetch uses a relative API base (not `127.0.0.1:8000`).
- Image build on the laptop still `linux/arm64` + GHCR push; Node stage builds the SPA in Docker (not on the Pi). Compose may list `build: .` plus the GHCR `image:` so a laptop `docker compose up --build` works; the Pi still `pull` then `up` and MUST NOT build.
- README: LAN URL, do not port-forward on the router (API still has no login).

**Confirmed:** home Pi; clients connect to Pi IP:port; phone on home Wi-Fi; FastAPI serves static SPA (no nginx sidecar).

**Assumed:** host port 8080; bind all interfaces (`0.0.0.0`) so LAN works; no TLS, no auth, no extra GHCR package; local `pnpm dev` + uvicorn unchanged for development.

**BREAKING (tests/docs):** hosting tests that require Compose to contain no `ports:` at all. The bot service still has none.

## Capabilities

### New Capabilities

- None

### Modified Capabilities

- `income-expense-hosting`: web Compose service with published LAN port; bot remains unexposed
- `ledger-http-api`: HTTP process serves the built SPA on the same origin as `/api/v1`
- `ledger-web`: hosted SPA calls the API on the same origin so a LAN phone works

## Impact

- Root `Dockerfile` (Node + Python stages), `.dockerignore` (`frontend/` must be buildable), `compose.yaml`
- FastAPI static/SPA fallback; `frontend` `VITE_API_BASE_URL` empty at image build
- Hosting tests and README Pi section
- Web service `mem_limit` smaller than the bot; still no GitHub Actions
