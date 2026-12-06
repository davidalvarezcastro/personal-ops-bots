from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from tests.unit.application.fakes import InMemoryLedgerEntryRepository

import pytest

from income_expense_bot.application.query.entries import LedgerEntryListQueryService, OccupiedMonthsQueryService
from income_expense_bot.application.query.period import DatePeriod
from income_expense_bot.domain.exception.ledger import InvalidCategoryError
from income_expense_bot.domain.model.entry_type import EntryType, PaymentMethod
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.model.money import Money


def _expense(index: int, *, occurred_at: datetime | None = None) -> LedgerEntry:
    when = occurred_at or datetime(2026, 11, 1, tzinfo=UTC) + timedelta(hours=index)
    return LedgerEntry.record_expense(
        money=Money(cents=100 + index),
        payee=f"Shop {index}",
        category="Uncategorized",
        occurred_at=when,
    )


async def test_default_page_is_eight_newest() -> None:
    repo = InMemoryLedgerEntryRepository()
    for index in range(10):
        await repo.add(_expense(index))
    page = await LedgerEntryListQueryService(repo).get()
    assert [item.payee for item in page.items] == [f"Shop {i}" for i in range(9, 1, -1)]
    assert page.next_cursor is not None


async def test_second_page_via_cursor() -> None:
    repo = InMemoryLedgerEntryRepository()
    for index in range(12):
        await repo.add(_expense(index))
    service = LedgerEntryListQueryService(repo)
    first = await service.get()
    second = await service.get(cursor=first.next_cursor)
    first_ids = {item.id for item in first.items}
    second_ids = {item.id for item in second.items}
    assert first_ids.isdisjoint(second_ids)
    assert len(second.items) == 4
    assert second.next_cursor is None


async def test_newer_insert_does_not_duplicate_continued_page() -> None:
    repo = InMemoryLedgerEntryRepository()
    for index in range(10):
        await repo.add(_expense(index))
    service = LedgerEntryListQueryService(repo)
    first = await service.get()
    await repo.add(
        _expense(
            99,
            occurred_at=datetime(2026, 12, 1, tzinfo=UTC),
        )
    )
    second = await service.get(cursor=first.next_cursor)
    assert {item.id for item in first.items}.isdisjoint({item.id for item in second.items})
    assert "Shop 99" not in {item.payee for item in second.items}


async def test_transfers_omitted() -> None:
    repo = InMemoryLedgerEntryRepository()
    await repo.add(_expense(1))
    transfer = LedgerEntry(
        type=EntryType.TRANSFER,
        amount_cents=1,
        payee="X",
        category="Uncategorized",
        payment_method=PaymentMethod.CARD,
        occurred_at=datetime(2026, 11, 2, tzinfo=UTC),
    )
    await repo.add(transfer)
    page = await LedgerEntryListQueryService(repo).get()
    assert [item.payee for item in page.items] == ["Shop 1"]
    assert page.next_cursor is None


async def test_period_omits_other_months() -> None:
    repo = InMemoryLedgerEntryRepository()
    await repo.add(_expense(1, occurred_at=datetime(2026, 11, 15, 12, tzinfo=ZoneInfo("Europe/Madrid"))))
    await repo.add(_expense(2, occurred_at=datetime(2026, 12, 2, 12, tzinfo=ZoneInfo("Europe/Madrid"))))
    page = await LedgerEntryListQueryService(repo).get(period=DatePeriod(start=datetime(2026, 11, 1).date(), end=datetime(2026, 11, 30).date()))
    assert [item.payee for item in page.items] == ["Shop 1"]


async def test_omitted_period_is_all_time() -> None:
    repo = InMemoryLedgerEntryRepository()
    await repo.add(_expense(1, occurred_at=datetime(2026, 11, 15, 12, tzinfo=ZoneInfo("Europe/Madrid"))))
    await repo.add(_expense(2, occurred_at=datetime(2026, 12, 2, 12, tzinfo=ZoneInfo("Europe/Madrid"))))
    page = await LedgerEntryListQueryService(repo).get()
    assert {item.payee for item in page.items} == {"Shop 1", "Shop 2"}


async def test_category_filter_keeps_year_groceries() -> None:
    madrid = ZoneInfo("Europe/Madrid")
    repo = InMemoryLedgerEntryRepository()
    await repo.add(
        LedgerEntry.record_expense(
            money=Money(cents=100),
            payee="G26",
            category="Groceries",
            occurred_at=datetime(2026, 3, 10, 12, tzinfo=madrid),
        )
    )
    await repo.add(
        LedgerEntry.record_expense(
            money=Money(cents=100),
            payee="T26",
            category="Transport",
            occurred_at=datetime(2026, 4, 10, 12, tzinfo=madrid),
        )
    )
    await repo.add(
        LedgerEntry.record_expense(
            money=Money(cents=100),
            payee="G25",
            category="Groceries",
            occurred_at=datetime(2025, 3, 10, 12, tzinfo=madrid),
        )
    )
    await repo.add(
        LedgerEntry.record_income(
            money=Money(cents=180000),
            payee="Job",
            category="Salary",
            occurred_at=datetime(2026, 3, 10, 12, tzinfo=madrid),
        )
    )
    page = await LedgerEntryListQueryService(repo).get(
        period=DatePeriod(start=datetime(2026, 1, 1).date(), end=datetime(2026, 12, 31).date()),
        category="Groceries",
    )
    assert [item.payee for item in page.items] == ["G26"]


async def test_payee_contains_ignores_case_and_notes() -> None:
    madrid = ZoneInfo("Europe/Madrid")
    repo = InMemoryLedgerEntryRepository()
    await repo.add(
        LedgerEntry.record_expense(
            money=Money(cents=100),
            payee="Mercadona",
            category="Groceries",
            occurred_at=datetime(2026, 10, 10, 12, tzinfo=madrid),
        )
    )
    await repo.add(
        LedgerEntry.record_expense(
            money=Money(cents=100),
            payee="Lidl",
            category="Groceries",
            notes="Mercadona",
            occurred_at=datetime(2026, 10, 11, 12, tzinfo=madrid),
        )
    )
    page = await LedgerEntryListQueryService(repo).get(payee="mercadona")
    assert [item.payee for item in page.items] == ["Mercadona"]


async def test_blank_payee_is_omitted() -> None:
    repo = InMemoryLedgerEntryRepository()
    await repo.add(_expense(1))
    await repo.add(_expense(2))
    page = await LedgerEntryListQueryService(repo).get(payee="   ")
    assert {item.payee for item in page.items} == {"Shop 1", "Shop 2"}


async def test_payee_cursor_stays_on_match() -> None:
    madrid = ZoneInfo("Europe/Madrid")
    repo = InMemoryLedgerEntryRepository()
    for index in range(12):
        await repo.add(
            LedgerEntry.record_expense(
                money=Money(cents=100 + index),
                payee="Mercadona",
                category="Groceries",
                occurred_at=datetime(2026, 3, 1, 12, tzinfo=madrid) + timedelta(days=index),
            )
        )
    await repo.add(
        LedgerEntry.record_expense(
            money=Money(cents=50),
            payee="Lidl",
            category="Groceries",
            occurred_at=datetime(2025, 1, 1, 12, tzinfo=madrid),
        )
    )
    service = LedgerEntryListQueryService(repo)
    first = await service.get(payee="Mercadona")
    second = await service.get(payee="Mercadona", cursor=first.next_cursor)
    assert len(first.items) == 8
    assert all("Mercadona" in item.payee for item in first.items)
    assert all("Mercadona" in item.payee for item in second.items)
    assert "Lidl" not in {item.payee for item in [*first.items, *second.items]}


async def test_unknown_list_category_never_queries() -> None:
    repo = InMemoryLedgerEntryRepository()
    await repo.add(_expense(1))
    with pytest.raises(InvalidCategoryError):
        await LedgerEntryListQueryService(repo).get(category="NotACatalog")


async def test_occupied_months_skip_empty_and_transfers() -> None:
    repo = InMemoryLedgerEntryRepository()
    await repo.add(_expense(1, occurred_at=datetime(2026, 10, 5, 12, tzinfo=ZoneInfo("Europe/Madrid"))))
    await repo.add(_expense(2, occurred_at=datetime(2026, 12, 5, 12, tzinfo=ZoneInfo("Europe/Madrid"))))
    transfer = LedgerEntry(
        type=EntryType.TRANSFER,
        amount_cents=1,
        payee="X",
        category="Uncategorized",
        payment_method=PaymentMethod.CARD,
        occurred_at=datetime(2026, 11, 5, 12, tzinfo=ZoneInfo("Europe/Madrid")),
    )
    await repo.add(transfer)
    months = await OccupiedMonthsQueryService(repo).get()
    assert months == ("2026-12", "2026-10")
