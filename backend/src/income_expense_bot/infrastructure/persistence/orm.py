from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Index,
    Integer,
    MetaData,
    String,
    Table,
    TypeDecorator,
    UniqueConstraint,
)
from sqlalchemy.orm import registry

from income_expense_bot.domain.model.entry_type import EntryType, PaymentMethod
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.model.recurring_rule import RecurringRule


class UtcDateTime(TypeDecorator[datetime]):
    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: object) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)

    def process_result_value(self, value: datetime | None, dialect: object) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)


class EnumValue(TypeDecorator[Any]):
    impl = String
    cache_ok = True

    def __init__(self, enum_cls: type[Enum], length: int = 32) -> None:
        super().__init__(length)
        self._enum_cls = enum_cls

    def process_bind_param(self, value: Enum | str | None, dialect: object) -> str | None:
        if value is None:
            return None
        if isinstance(value, Enum):
            return str(value.value)
        return str(value)

    def process_result_value(self, value: str | None, dialect: object) -> Enum | None:
        if value is None:
            return None
        return self._enum_cls(value)


metadata = MetaData()
mapper_registry = registry(metadata=metadata)

ledger_entries_table = Table(
    "ledger_entries",
    metadata,
    Column("id", String, primary_key=True),
    Column("type", EnumValue(EntryType), nullable=False),
    Column("amount_cents", Integer, nullable=False),
    Column("currency", String(3), nullable=False, server_default="EUR"),
    Column("payee", String, nullable=False),
    Column("notes", String, nullable=False, server_default=""),
    Column("category", String, nullable=False),
    Column("payment_method", EnumValue(PaymentMethod), nullable=False),
    Column("occurred_at", UtcDateTime(), nullable=False),
    Column("created_at", UtcDateTime(), nullable=False),
    Column("updated_at", UtcDateTime(), nullable=False),
    Column("source_rule_id", String, nullable=True),
    CheckConstraint(
        "type IN ('expense', 'income', 'transfer')",
        name="ck_ledger_entries_type",
    ),
    Index("ix_ledger_entries_occurred_at", "occurred_at"),
    Index("ix_ledger_entries_type_occurred_at", "type", "occurred_at"),
)

recurring_rules_table = Table(
    "recurring_rules",
    metadata,
    Column("id", String, primary_key=True),
    Column("type", EnumValue(EntryType), nullable=False),
    Column("amount_cents", Integer, nullable=False),
    Column("currency", String(3), nullable=False, server_default="EUR"),
    Column("payee", String, nullable=False),
    Column("payee_fold", String, nullable=False),
    Column("notes", String, nullable=False, server_default=""),
    Column("category", String, nullable=False),
    Column("day_of_month", Integer, nullable=False),
    Column("enabled", Boolean, nullable=False),
    Column("created_on", Date, nullable=False),
    Column("next_due", Date, nullable=False),
    CheckConstraint(
        "type IN ('expense', 'income')",
        name="ck_recurring_rules_type",
    ),
    CheckConstraint(
        "day_of_month >= 1 AND day_of_month <= 28",
        name="ck_recurring_rules_day",
    ),
    UniqueConstraint("type", "payee_fold", "day_of_month", name="uq_recurring_identity"),
)

_MAPPED = False


def start_mappers() -> None:
    global _MAPPED
    if _MAPPED:
        return
    mapper_registry.map_imperatively(LedgerEntry, ledger_entries_table)
    mapper_registry.map_imperatively(RecurringRule, recurring_rules_table)
    _MAPPED = True
