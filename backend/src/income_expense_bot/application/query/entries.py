from __future__ import annotations

from base64 import urlsafe_b64decode, urlsafe_b64encode
from dataclasses import dataclass
from datetime import UTC, datetime

from income_expense_bot.application.query.period import DatePeriod, MADRID
from income_expense_bot.domain.exception.ledger import InvalidCategoryError, InvalidCursorError
from income_expense_bot.domain.model.category import catalog_for
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.repository.ledger_entry_repository import AbstractLedgerEntryRepository

DEFAULT_PAGE_SIZE = 8
MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class EntryPage:
    items: tuple[LedgerEntry, ...]
    next_cursor: str | None


def encode_cursor(occurred_at: datetime, entry_id: str) -> str:
    raw = f"{occurred_at.isoformat()}\n{entry_id}".encode()
    return urlsafe_b64encode(raw).decode("ascii")


def decode_cursor(cursor: str) -> tuple[datetime, str]:
    try:
        decoded = urlsafe_b64decode(cursor.encode("ascii")).decode()
        stamp, entry_id = decoded.split("\n", 1)
        occurred_at = datetime.fromisoformat(stamp)
    except (ValueError, UnicodeDecodeError) as exc:
        raise InvalidCursorError("invalid list cursor") from exc
    if not entry_id:
        raise InvalidCursorError("invalid list cursor")
    return occurred_at, entry_id


def resolve_expense_list_category(name: str) -> str:
    lookup = {item.casefold(): item for item in catalog_for(EntryType.EXPENSE)}
    matched = lookup.get(name.strip().casefold())
    if matched is None:
        raise InvalidCategoryError(f"category is not allowed for expense: {name}")
    return matched


class LedgerEntryListQueryService:
    def __init__(self, repository: AbstractLedgerEntryRepository) -> None:
        self._repository = repository

    async def get(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        period: DatePeriod | None = None,
        category: str | None = None,
        payee: str | None = None,
    ) -> EntryPage:
        page_size = DEFAULT_PAGE_SIZE if limit is None else limit
        if page_size < 1:
            page_size = DEFAULT_PAGE_SIZE
        page_size = min(page_size, MAX_PAGE_SIZE)
        after = decode_cursor(cursor) if cursor else None
        occurred_from = period.start_utc() if period is not None else None
        occurred_before = period.end_exclusive_utc() if period is not None else None
        resolved = resolve_expense_list_category(category) if category else None
        needle = payee.strip() if payee is not None else ""
        payee_contains = needle or None
        rows = await self._repository.list_recent(
            limit=page_size + 1,
            after=after,
            occurred_from=occurred_from,
            occurred_before=occurred_before,
            category=resolved,
            payee_contains=payee_contains,
        )
        has_more = len(rows) > page_size
        items = tuple(rows[:page_size])
        next_cursor = None
        if has_more and items:
            last = items[-1]
            next_cursor = encode_cursor(last.occurred_at, last.id)
        return EntryPage(items=items, next_cursor=next_cursor)


class OccupiedMonthsQueryService:
    def __init__(self, repository: AbstractLedgerEntryRepository) -> None:
        self._repository = repository

    async def get(self) -> tuple[str, ...]:
        months: set[str] = set()
        for stamp in await self._repository.list_occurrence_times():
            aware = stamp if stamp.tzinfo is not None else stamp.replace(tzinfo=UTC)
            local = aware.astimezone(MADRID).date()
            months.add(f"{local.year:04d}-{local.month:02d}")
        return tuple(sorted(months, reverse=True))
