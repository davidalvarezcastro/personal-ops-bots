from __future__ import annotations

from pathlib import Path

from sqlalchemy import Connection, event, text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from income_expense_bot.config import Config
from income_expense_bot.infrastructure.persistence.orm import metadata, start_mappers


def sqlite_url(path: str) -> str:
    resolved = Path(path).expanduser().resolve()
    return f"sqlite+aiosqlite:///{resolved}"


def _enable_wal(dbapi_connection: object, _connection_record: object) -> None:
    cursor = dbapi_connection.cursor()  # type: ignore[attr-defined]
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()


def create_engine_from_config(config: Config) -> AsyncEngine:
    engine = create_async_engine(sqlite_url(config.ledger_sqlite_path), echo=False)
    event.listen(engine.sync_engine, "connect", _enable_wal)
    return engine


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )


def _column_names(sync_connection: Connection) -> set[str]:
    rows = sync_connection.execute(text("PRAGMA table_info(ledger_entries)")).fetchall()
    return {row[1] for row in rows}


def _ensure_currency_column(sync_connection: Connection) -> None:
    if "currency" not in _column_names(sync_connection):
        sync_connection.execute(
            text("ALTER TABLE ledger_entries ADD COLUMN currency VARCHAR(3) NOT NULL DEFAULT 'EUR'")
        )


def _ensure_notes_column(sync_connection: Connection) -> None:
    if "notes" not in _column_names(sync_connection):
        sync_connection.execute(
            text("ALTER TABLE ledger_entries ADD COLUMN notes VARCHAR NOT NULL DEFAULT ''")
        )


def _ensure_updated_at_column(sync_connection: Connection) -> None:
    if "updated_at" not in _column_names(sync_connection):
        sync_connection.execute(
            text(
                "ALTER TABLE ledger_entries ADD COLUMN updated_at DATETIME "
                "NOT NULL DEFAULT '1970-01-01 00:00:00'"
            )
        )
        sync_connection.execute(text("UPDATE ledger_entries SET updated_at = occurred_at"))


def _ensure_source_rule_id_column(sync_connection: Connection) -> None:
    if "source_rule_id" not in _column_names(sync_connection):
        sync_connection.execute(text("ALTER TABLE ledger_entries ADD COLUMN source_rule_id VARCHAR"))


def _ensure_created_at_column(sync_connection: Connection) -> None:
    if "created_at" not in _column_names(sync_connection):
        sync_connection.execute(
            text(
                "ALTER TABLE ledger_entries ADD COLUMN created_at DATETIME "
                "NOT NULL DEFAULT '1970-01-01 00:00:00'"
            )
        )
        sync_connection.execute(text("UPDATE ledger_entries SET created_at = occurred_at"))


async def create_schema(engine: AsyncEngine) -> None:
    start_mappers()
    async with engine.begin() as connection:
        await connection.run_sync(metadata.create_all)
        await connection.run_sync(_ensure_currency_column)
        await connection.run_sync(_ensure_notes_column)
        await connection.run_sync(_ensure_updated_at_column)
        await connection.run_sync(_ensure_created_at_column)
        await connection.run_sync(_ensure_source_rule_id_column)
