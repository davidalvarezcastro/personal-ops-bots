from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from uuid import uuid4

from income_expense_bot.domain.exception.ledger import (
    InvalidCategoryError,
    InvalidDayOfMonthError,
    MissingPayeeError,
)
from income_expense_bot.domain.model.category import catalog_for
from income_expense_bot.domain.model.currency import DEFAULT_CURRENCY
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.money import Money


def add_calendar_month(day: date) -> date:
    if day.month == 12:
        return date(day.year + 1, 1, day.day)
    return date(day.year, day.month + 1, day.day)


def next_due_on_or_after(day_of_month: int, today: date) -> date:
    if not 1 <= day_of_month <= 28:
        raise InvalidDayOfMonthError("day of month is invalid")
    if today.day <= day_of_month:
        return date(today.year, today.month, day_of_month)
    return add_calendar_month(date(today.year, today.month, day_of_month))


@dataclass(eq=False)
class RecurringRule:
    type: EntryType
    amount_cents: int
    payee: str
    payee_fold: str
    category: str
    day_of_month: int
    next_due: date
    created_on: date
    id: str = field(default_factory=lambda: str(uuid4()))
    currency: str = DEFAULT_CURRENCY
    notes: str = ""
    enabled: bool = True

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, RecurringRule):
            return NotImplemented
        return self.id == other.id

    def identity_key(self) -> tuple[str, str, int]:
        return (str(self.type), self.payee_fold, self.day_of_month)

    def conflicts_with(self, other: RecurringRule) -> bool:
        if self.id == other.id:
            return False
        return self.identity_key() == other.identity_key()

    def advance_after_post(self) -> None:
        self.next_due = add_calendar_month(self.next_due)

    def set_enabled(self, enabled: bool, *, today: date) -> None:
        self.enabled = enabled
        if enabled:
            self.next_due = next_due_on_or_after(self.day_of_month, today)

    def update_details(
        self,
        *,
        money: Money | None = None,
        payee: str | None = None,
        category: str | None = None,
        notes: str | None = None,
        day_of_month: int | None = None,
        today: date,
    ) -> None:
        if money is not None:
            self.amount_cents = money.cents
            self.currency = money.currency
        if payee is not None:
            cleaned = payee.strip()
            if not cleaned:
                raise MissingPayeeError("merchant is required")
            self.payee = cleaned
            self.payee_fold = cleaned.casefold()
        if category is not None:
            self.category = _canonical_category(self.type, category)
        if notes is not None:
            self.notes = notes.strip()
        if day_of_month is not None:
            _require_day(day_of_month)
            self.day_of_month = day_of_month
            if self.enabled:
                self.next_due = next_due_on_or_after(day_of_month, today)

    @classmethod
    def create(
        cls,
        *,
        entry_type: EntryType,
        money: Money,
        payee: str,
        category: str,
        day_of_month: int,
        today: date,
        notes: str = "",
        enabled: bool = True,
    ) -> RecurringRule:
        if entry_type is EntryType.TRANSFER:
            raise ValueError("recurring rules cannot be transfer")
        _require_day(day_of_month)
        cleaned = payee.strip()
        if not cleaned:
            raise MissingPayeeError("merchant is required")
        canonical = _canonical_category(entry_type, category)
        return cls(
            type=entry_type,
            amount_cents=money.cents,
            currency=money.currency,
            payee=cleaned,
            payee_fold=cleaned.casefold(),
            category=canonical,
            notes=notes.strip(),
            day_of_month=day_of_month,
            enabled=enabled,
            created_on=today,
            next_due=next_due_on_or_after(day_of_month, today),
        )


def _require_day(day_of_month: int) -> None:
    if not 1 <= day_of_month <= 28:
        raise InvalidDayOfMonthError("day of month is invalid")


def _canonical_category(entry_type: EntryType, category: str) -> str:
    name = category.strip()
    lookup = {item.casefold(): item for item in catalog_for(entry_type)}
    canonical = lookup.get(name.casefold())
    if canonical is None:
        raise InvalidCategoryError(f"category is not allowed for {entry_type}: {category}")
    return canonical
