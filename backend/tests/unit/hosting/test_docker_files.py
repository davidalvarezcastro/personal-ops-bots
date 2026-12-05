from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def test_project_version_matches_version_file() -> None:
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    pyproject = (ROOT / "backend" / "pyproject.toml").read_text(encoding="utf-8")
    package = (ROOT / "frontend" / "package.json").read_text(encoding="utf-8")
    assert f'version = "{version}"' in pyproject
    assert f'"version": "{version}"' in package


def test_dockerignore_excludes_secrets_and_data() -> None:
    text = (ROOT / ".dockerignore").read_text(encoding="utf-8")
    assert ".env" in text
    assert "data/" in text
    assert "backend/tests" in text
    assert not any(line.strip() == "frontend/" for line in text.splitlines())
    assert "frontend/node_modules" in text
    assert "frontend/dist" in text
    assert "openspec/" in text


def test_dockerfile_does_not_copy_env() -> None:
    text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "COPY .env" not in text
    assert "uv sync --frozen --no-dev" in text
    assert "python:3.12-slim" in text
    assert "income_expense_bot" in text
    assert "LEDGER_SQLITE_PATH=/data/ledger.sqlite" in text
    assert "LEDGER_STATIC_DIR=/app/static" in text
    assert "LOG_FORMAT=json" in text
    assert "node:22-bookworm-slim" in text
    assert "VITE_API_BASE_URL=" in text
    assert "pnpm build" in text
    assert "COPY --from=frontend /web/dist /app/static" in text
    assert "--uid 1000" in text
    assert "--gid 1000" in text


def test_data_sqlite_is_gitignored() -> None:
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "data/*" in gitignore
    assert "*.sqlite" in gitignore


def test_compose_uses_ghcr_and_is_unexposed() -> None:
    text = (ROOT / "compose.yaml").read_text(encoding="utf-8")
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    image = f"ghcr.io/davidalvarezcastro/income-expense-bot:{version}"
    bot, _, web = text.partition("income-expense-web:")
    assert "income-expense-bot:" in bot
    assert f"x-ledger-image: &ledger-image {image}" in text
    assert "image: *ledger-image" in bot
    assert "image: *ledger-image" in web
    assert "build:" in bot
    assert "build:" in web
    assert "ports:" not in bot
    assert '"8080:8000"' in web
    assert "0.0.0.0" in web
    assert "python" in web
    assert "-m" in web
    assert "uvicorn" in web
    assert "mem_limit: 192m" in web
    assert "restart: unless-stopped" in text
    assert "mem_limit: 384m" in bot
    assert "./data:/data" in bot
    assert "./data:/data" in web
    assert "user: \"1000:1000\"" in text
    assert ".env" in text
    assert "LEDGER_SQLITE_PATH: /data/ledger.sqlite" in text
    assert "LOG_FORMAT: json" in text
