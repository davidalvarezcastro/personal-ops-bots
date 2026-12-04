# personal-ops-bots

Personal automation bots. The first bounded context is an income and expense ledger operated from Telegram.

## Income / expense bot

Record cashflow with Telegram text commands or an unauthenticated local web app. Amounts are euros (cents internally).

### Setup

Python 3.12+ and [uv](https://docs.astral.sh/uv/). The Python project lives in `backend/`; the Vue app stays in `frontend/`. Compose and `.env` stay at the repository root.

```sh
cp .env.example .env
cd backend
uv sync
```

Fill `.env`:

| Variable | Meaning |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Bot token from @BotFather |
| `TELEGRAM_ALLOWED_USER_IDS` | Comma-separated Telegram user ids |
| `LEDGER_SQLITE_PATH` | SQLite file path (default `ledger.sqlite`) |
| `LOG_LEVEL` | Log severity (default `INFO`) |
| `LOG_FORMAT` | `json` or `console`. Default: console if stderr is a TTY, otherwise JSON |

```sh
set -a && source ../.env && set +a
uv run python -m income_expense_bot
```

Logs go to **stdout** as structured events (ISO-8601 UTC timestamp, level, event name, fields). JSON is one object per line. The bot token is never logged. When the process is ready to poll you should see `bot.running`. Each command emits `command.received` (or `command.rejected` if the user is not allowlisted).

### Commands

```
/start
/help
/expense <amount> [<currency>] [<category>] <merchant...> [-- <notes...>]
/income  <amount> [<currency>] [<category>] <source...> [-- <notes...>]
/balance [<start_date>] [<end_date>]
```

`/start` confirms the bot is ready and points you at `/help`. `/help` lists the same commands with syntax. Telegram's command menu is registered on startup.

Amounts accept comma or dot decimals. Optional currency follows the amount; default is EUR. Tokens: ISO codes, `€` `$` `£`, yen `JPY`/`JP¥`, yuan `¥`/`RMB`/`CNY`/`CN¥`. `/balance` without dates is the current calendar month (`Europe/Madrid`) and shows net plus totals by category, grouped by currency. Dates are `YYYY-MM-DD`.

Examples:

```
/start
/help
/expense 12,50 Mercadona
/expense 45.8 EUR Mercadillo Navidad -- Panetone y Trenza
/expense 89,90 Shopping El Corte Ingles
/expense 25,2 Groceries Mercadona
/income 1800 Salary Company
/balance
/balance 2026-11-06
/balance 2026-11-01 2026-11-30
```

Default category is `Uncategorized`. Default payment method is card (not part of the command).

### HTTP API and web app (local)

The FastAPI adapter shares the same SQLite file as the bot. **There is no login.** Do not expose this process on the public internet.

```sh
cd backend
set -a && source ../.env && set +a
uv run uvicorn income_expense_bot.interfaces.http.app:app --reload --host 127.0.0.1 --port 8000
```

CORS defaults to `http://localhost:5173` (`CORS_ORIGINS` comma-separated). Optional: `LEDGER_SQLITE_PATH` for the ledger file.

```sh
cd frontend
pnpm install
# VITE_API_BASE_URL=http://127.0.0.1:8000
pnpm dev
```

Open `http://localhost:5173`. Home is the current calendar month (`Europe/Madrid`) plus the eight newest entries.

### Raspberry Pi 3B (64-bit) — manual release

Target: Pi 3B, 1 GB RAM. **Build and push from a laptop** (`linux/arm64`). Do not build on the Pi by default (likely OOM). The image lives in GitHub Container Registry (private).

On the laptop (`write:packages`):

```sh
docker login ghcr.io
docker buildx build --platform linux/arm64 \
  -t ghcr.io/davidalvarezcastro/income-expense-bot:latest \
  -t ghcr.io/davidalvarezcastro/income-expense-bot:$(git rev-parse --short HEAD) \
  --push .
```

On the Pi (`~/personal-ops-bots`, `read:packages`), `.env` only needs Telegram secrets. Compose already sets `LEDGER_SQLITE_PATH=/data/ledger.sqlite` and `LOG_FORMAT=json`. Create `data/` as the Pi user (uid 1000), not with `sudo`, so the container can write the SQLite file.

```sh
cat > .env <<'EOF'
TELEGRAM_BOT_TOKEN=replace-me
TELEGRAM_ALLOWED_USER_IDS=123456789
EOF
chmod 600 .env
mkdir -p data
echo "$GHCR_TOKEN" | docker login ghcr.io -u davidalvarezcastro --password-stdin
docker compose pull
docker compose up -d
```

If you already created `data/` as root, fix ownership: `sudo chown -R 1000:1000 data`.

Compose bind-mounts `./data` to `/data`, restarts after crash or reboot (`unless-stopped`), caps memory at 384 MB, and publishes **no ports**. Logs: `docker compose logs -f`.

Building on the Pi is a **last resort**: stop the bot first and expect heavy swap.

### Tests and checks

```sh
cd backend
uv run pytest
uv run ruff check src tests
uv run mypy src/income_expense_bot
cd ../frontend && pnpm test && pnpm build
```
