from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from income_expense_bot.domain.model.currency import DEFAULT_CURRENCY
from income_expense_bot.domain.model.entry_type import EntryType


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
    source_rule_id: str | None = None


@dataclass(frozen=True)
class RecordIncomeCommand(Command):
    amount_cents: int
    payee: str
    category: str
    currency: str = DEFAULT_CURRENCY
    notes: str = ""
    occurred_at: datetime | None = None
    source_rule_id: str | None = None


@dataclass(frozen=True)
class ChangeEntryCategoryCommand(Command):
    entry_id: str
    category: str | None = None
    payee: str | None = None
    notes: str | None = None


@dataclass(frozen=True)
class DeleteLedgerEntryCommand(Command):
    entry_id: str


@dataclass(frozen=True)
class CreateRecurringRuleCommand(Command):
    entry_type: EntryType
    amount_cents: int
    payee: str
    category: str
    day_of_month: int
    currency: str = DEFAULT_CURRENCY
    notes: str = ""
    enabled: bool = True


@dataclass(frozen=True)
class UpdateRecurringRuleCommand(Command):
    rule_id: str
    amount_cents: int | None = None
    currency: str | None = None
    payee: str | None = None
    category: str | None = None
    notes: str | None = None
    day_of_month: int | None = None
    enabled: bool | None = None


@dataclass(frozen=True)
class DeleteRecurringRuleCommand(Command):
    rule_id: str
