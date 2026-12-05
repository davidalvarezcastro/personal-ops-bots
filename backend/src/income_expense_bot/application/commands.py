from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from income_expense_bot.domain.model.currency import DEFAULT_CURRENCY


class Command:
    """Marker for write-side messages."""


@dataclass(frozen=True)
class RecordExpenseCommand(Command):
    amount_cents: int
    payee: str
    category: str
    currency: str = DEFAULT_CURRENCY
    notes: str = ""
    occurred_at: datetime | None = None


@dataclass(frozen=True)
class RecordIncomeCommand(Command):
    amount_cents: int
    payee: str
    category: str
    currency: str = DEFAULT_CURRENCY
    notes: str = ""
    occurred_at: datetime | None = None


@dataclass(frozen=True)
class ChangeEntryCategoryCommand(Command):
    entry_id: str
    category: str | None = None
    payee: str | None = None
    notes: str | None = None


@dataclass(frozen=True)
class DeleteLedgerEntryCommand(Command):
    entry_id: str
