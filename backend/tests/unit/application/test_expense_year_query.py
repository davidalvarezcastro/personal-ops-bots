from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from tests.unit.application.fakes import InMemoryLedgerEntryRepository

from income_expense_bot.application.query.expense_year import ExpenseYearQueryService, parse_calendar_year
from income_expense_bot.domain.exception.ledger import InvalidDateFormatError
from income_expense_bot.domain.model.entry_type import EntryType, PaymentMethod
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.model.money import Money


madrid = ZoneInfo("Europe/Madrid")


def _expense(*, cents: int, category: str, occurred_at: datetime, payee: str = "Shop") -> LedgerEntry:
    return LedgerEntry.record_expense(
        money=Money(cents=cents),
        payee=payee,
        category=category,
        occurred_at=occurred_at,
    )


async def test_year_buckets_march_and_april() -> None:
    repo = InMemoryLedgerEntryRepository()
    await repo.add(
        _expense(cents=1000, category="Groceries", occurred_at=datetime(2026, 3, 10, 12, tzinfo=madrid))
    )
    await repo.add(
        _expense(cents=500, category="Transport", occurred_at=datetime(2026, 3, 20, 12, tzinfo=madrid))
    )
    await repo.add(
        _expense(cents=200, category="Transport", occurred_at=datetime(2026, 4, 2, 12, tzinfo=madrid))
    )
    await repo.add(
        LedgerEntry.record_income(
            money=Money(cents=9999),
            payee="Job",
            category="Salary",
            occurred_at=datetime(2026, 3, 1, 12, tzinfo=madrid),
        )
    )
    result = await ExpenseYearQueryService(repo).get(2026)
    assert result.year == 2026
    assert result.period.start.isoformat() == "2026-01-01"
    assert result.period.end.isoformat() == "2026-12-31"
    assert len(result.currencies) == 1
    eur = result.currencies[0]
    assert eur.expense_cents == 1700
    assert eur.income_cents == 9999
    assert eur.net_cents == 8299
    months = {bucket.month: bucket for bucket in eur.months}
    assert len(eur.months) == 12
    assert months["2026-03"].expense_cents == 1500
    assert months["2026-03"].income_cents == 9999
    assert months["2026-03"].net_cents == 8499
    assert {row.category for row in months["2026-03"].expense_by_category} == {"Groceries", "Transport"}
    assert months["2026-04"].expense_cents == 200
    assert months["2026-01"].expense_cents == 0
    assert months["2026-01"].income_cents == 0
    assert months["2026-01"].expense_by_category == ()


async def test_salary_only_year_keeps_currency() -> None:
    repo = InMemoryLedgerEntryRepository()
    await repo.add(
        LedgerEntry.record_income(
            money=Money(cents=180000),
            payee="Job",
            category="Salary",
            occurred_at=datetime(2026, 6, 15, 12, tzinfo=madrid),
        )
    )
    result = await ExpenseYearQueryService(repo).get(2026)
    eur = result.currencies[0]
    assert eur.expense_cents == 0
    assert eur.income_cents == 180000
    assert eur.net_cents == 180000
    months = {bucket.month: bucket for bucket in eur.months}
    assert months["2026-06"].income_cents == 180000
    assert months["2026-06"].expense_cents == 0
    assert months["2026-06"].net_cents == 180000


async def test_empty_year_has_no_currencies() -> None:
    repo = InMemoryLedgerEntryRepository()
    result = await ExpenseYearQueryService(repo).get(2026)
    assert result.currencies == ()


async def test_transfers_omitted_from_year() -> None:
    repo = InMemoryLedgerEntryRepository()
    await repo.add(
        LedgerEntry(
            type=EntryType.TRANSFER,
            amount_cents=800,
            payee="X",
            category="Uncategorized",
            payment_method=PaymentMethod.CARD,
            occurred_at=datetime(2026, 3, 10, 12, tzinfo=madrid),
        )
    )
    result = await ExpenseYearQueryService(repo).get(2026)
    assert result.currencies == ()


def test_parse_calendar_year_rejects_short() -> None:
    with pytest.raises(InvalidDateFormatError):
        parse_calendar_year("26")
