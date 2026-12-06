from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import uuid4

from income_expense_bot.domain.exception.ledger import InvalidCategoryError, MissingPayeeError
from income_expense_bot.domain.model.category import catalog_for
from income_expense_bot.domain.model.currency import DEFAULT_CURRENCY
from income_expense_bot.domain.model.entry_type import EntryType, PaymentMethod
from income_expense_bot.domain.model.money import Money


def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(eq=False)
class LedgerEntry:
    amount_cents: int
    payee: str
    category: str
    type: EntryType
    id: str = field(default_factory=lambda: str(uuid4()))
    payment_method: PaymentMethod = PaymentMethod.CARD
    occurred_at: datetime = field(default_factory=_utc_now)
    currency: str = DEFAULT_CURRENCY
    notes: str = ""
    created_at: datetime = field(default_factory=_utc_now)
    updated_at: datetime = field(default_factory=_utc_now)
    source_rule_id: str | None = None

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LedgerEntry):
            return NotImplemented
        return self.id == other.id

    @classmethod
    def record_expense(
        cls,
        *,
        money: Money,
        payee: str,
        category: str,
        notes: str = "",
        occurred_at: datetime | None = None,
        source_rule_id: str | None = None,
    ) -> LedgerEntry:
        return cls._record(
            entry_type=EntryType.EXPENSE,
            money=money,
            payee=payee,
            category=category,
            notes=notes,
            occurred_at=occurred_at,
            source_rule_id=source_rule_id,
        )

    @classmethod
    def record_income(
        cls,
        *,
        money: Money,
        payee: str,
        category: str,
        notes: str = "",
        occurred_at: datetime | None = None,
        source_rule_id: str | None = None,
    ) -> LedgerEntry:
        return cls._record(
            entry_type=EntryType.INCOME,
            money=money,
            payee=payee,
            category=category,
            notes=notes,
            occurred_at=occurred_at,
            source_rule_id=source_rule_id,
        )

    @classmethod
    def _record(
        cls,
        *,
        entry_type: EntryType,
        money: Money,
        payee: str,
        category: str,
        notes: str,
        occurred_at: datetime | None,
        source_rule_id: str | None,
    ) -> LedgerEntry:
        if entry_type is EntryType.TRANSFER:
            raise ValueError("recording commands cannot create transfer entries")
        cleaned = payee.strip()
        if not cleaned:
            raise MissingPayeeError("merchant is required")
        recorded = _utc_now()
        instant = occurred_at if occurred_at is not None else recorded
        kwargs: dict[str, object] = {
            "type": entry_type,
            "amount_cents": money.cents,
            "payee": cleaned,
            "category": category,
            "payment_method": PaymentMethod.CARD,
            "currency": money.currency,
            "notes": notes.strip(),
            "occurred_at": instant,
            "created_at": recorded,
            "updated_at": recorded,
            "source_rule_id": source_rule_id,
        }
        return cls(**kwargs)  # type: ignore[arg-type]

    def change_category(self, category: str) -> None:
        self.update_details(category=category)

    def update_details(
        self,
        *,
        category: str | None = None,
        payee: str | None = None,
        notes: str | None = None,
    ) -> None:
        next_category = self.category
        next_payee = self.payee
        next_notes = self.notes
        if category is not None:
            name = category.strip()
            lookup = {item.casefold(): item for item in catalog_for(self.type)}
            canonical = lookup.get(name.casefold())
            if canonical is None:
                raise InvalidCategoryError(f"category is not allowed for {self.type}: {category}")
            next_category = canonical
        if payee is not None:
            cleaned = payee.strip()
            if not cleaned:
                raise MissingPayeeError("merchant is required")
            next_payee = cleaned
        if notes is not None:
            next_notes = notes.strip()
        if (next_category, next_payee, next_notes) == (self.category, self.payee, self.notes):
            return
        self.category = next_category
        self.payee = next_payee
        self.notes = next_notes
        self.updated_at = _utc_now()
