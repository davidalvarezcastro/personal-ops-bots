from datetime import UTC, datetime
from unittest.mock import patch

import pytest

from income_expense_bot.domain.exception.ledger import InvalidCategoryError, MissingPayeeError
from income_expense_bot.domain.model.entry_type import EntryType, PaymentMethod
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.model.money import Money


def test_record_expense_never_transfer() -> None:
    before = datetime.now(UTC)
    entry = LedgerEntry.record_expense(money=Money(cents=1000), payee="Shop", category="Uncategorized")
    after = datetime.now(UTC)
    assert entry.type is EntryType.EXPENSE
    assert entry.type is not EntryType.TRANSFER
    assert entry.payment_method is PaymentMethod.CARD
    assert entry.currency == "EUR"
    assert entry.notes == ""
    assert entry.source_rule_id is None
    assert before <= entry.occurred_at <= after
    assert entry.created_at == entry.occurred_at
    assert entry.updated_at == entry.occurred_at


def test_record_expense_stores_source_rule_id() -> None:
    entry = LedgerEntry.record_expense(
        money=Money(cents=4500),
        payee="Gym",
        category="Subscriptions",
        source_rule_id="rule-1",
    )
    assert entry.source_rule_id == "rule-1"


def test_record_expense_stores_notes() -> None:
    entry = LedgerEntry.record_expense(
        money=Money(cents=4580),
        payee="Mercadillo Navidad",
        category="Groceries",
        notes="Panetone y Trenza",
    )
    assert entry.payee == "Mercadillo Navidad"
    assert entry.notes == "Panetone y Trenza"


def test_record_income_never_transfer() -> None:
    entry = LedgerEntry.record_income(money=Money(cents=180000), payee="Company", category="Salary")
    assert entry.type is EntryType.INCOME
    assert entry.type is not EntryType.TRANSFER


def test_change_category_on_expense() -> None:
    entry = LedgerEntry.record_expense(money=Money(cents=1250), payee="Mercadona", category="Uncategorized")
    entry.change_category("Groceries")
    assert entry.category == "Groceries"
    assert entry.amount_cents == 1250
    assert entry.payee == "Mercadona"


def test_change_category_rejects_income_name_on_expense() -> None:
    entry = LedgerEntry.record_expense(money=Money(cents=1250), payee="Store", category="Uncategorized")
    with pytest.raises(InvalidCategoryError):
        entry.change_category("Salary")
    assert entry.category == "Uncategorized"
    assert entry.amount_cents == 1250


def test_update_details_keeps_october_occurrence() -> None:
    occurred = datetime(2026, 10, 15, 12, tzinfo=UTC)
    recorded = datetime(2026, 12, 5, 10, tzinfo=UTC)
    with patch("income_expense_bot.domain.model.ledger_entry._utc_now", return_value=recorded):
        entry = LedgerEntry.record_expense(
            money=Money(cents=1250),
            payee="Mercadona",
            category="Groceries",
            occurred_at=occurred,
        )
    assert entry.created_at == recorded
    assert entry.updated_at == recorded
    assert entry.occurred_at == occurred
    december = datetime(2026, 12, 5, 12, tzinfo=UTC)
    with patch("income_expense_bot.domain.model.ledger_entry._utc_now", return_value=december):
        entry.update_details(payee="Mercadillo Navidad", notes="Panetone y Trenza")
    assert entry.payee == "Mercadillo Navidad"
    assert entry.notes == "Panetone y Trenza"
    assert entry.occurred_at == occurred
    assert entry.created_at == recorded
    assert entry.updated_at == december


def test_update_details_rejects_blank_payee() -> None:
    occurred = datetime(2026, 10, 15, 12, tzinfo=UTC)
    entry = LedgerEntry.record_expense(
        money=Money(cents=1250),
        payee="Mercadona",
        category="Groceries",
        occurred_at=occurred,
    )
    with pytest.raises(MissingPayeeError):
        entry.update_details(payee="  ")
    assert entry.payee == "Mercadona"
    assert entry.occurred_at == occurred
    assert entry.created_at == entry.updated_at
