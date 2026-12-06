import json
from datetime import date
from io import StringIO

from pytest import MonkeyPatch
from tests.unit.application.fakes import FakeUnitOfWork

from income_expense_bot.application.commands import (
    CreateRecurringRuleCommand,
    DeleteRecurringRuleCommand,
    UpdateRecurringRuleCommand,
)
from income_expense_bot.application.handler.create_recurring_rule import CreateRecurringRuleHandler
from income_expense_bot.application.handler.delete_recurring_rule import DeleteRecurringRuleHandler
from income_expense_bot.application.handler.post_due_recurring import PostDueRecurringHandler
from income_expense_bot.application.handler.update_recurring_rule import UpdateRecurringRuleHandler
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.money import Money
from income_expense_bot.domain.model.recurring_rule import RecurringRule
from income_expense_bot.logging_config import configure_logging


def _gym(*, today: date, next_due: date | None = None, enabled: bool = True) -> RecurringRule:
    rule = RecurringRule.create(
        entry_type=EntryType.EXPENSE,
        money=Money(cents=4500),
        payee="Gym",
        category="Subscriptions",
        day_of_month=1,
        today=today,
        enabled=enabled,
    )
    if next_due is not None:
        rule.next_due = next_due
    return rule


async def test_catch_up_posts_two_missed_months(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_FORMAT", "json")
    buf = StringIO()
    configure_logging(stream=buf, cache_logger_on_first_use=False)
    uow = FakeUnitOfWork()
    rule = _gym(today=date(2026, 10, 1), next_due=date(2026, 11, 1))
    await uow.rules.add(rule)
    telegram_sends: list[str] = []
    await PostDueRecurringHandler(uow, today_provider=lambda: date(2026, 12, 6)).handle()
    payees = [item.payee for item in uow.entries.items]
    assert payees == ["Gym", "Gym"]
    assert all(item.source_rule_id == rule.id for item in uow.entries.items)
    assert rule.next_due == date(2027, 1, 1)
    assert telegram_sends == []
    events = [json.loads(line) for line in buf.getvalue().splitlines() if line.strip()]
    posted = [row for row in events if row.get("event") == "recurring.posted"]
    assert len(posted) == 2
    assert all("test-token" not in json.dumps(row) for row in events)
    assert posted[0]["rule_id"] == rule.id


async def test_disabled_november_is_skipped() -> None:
    uow = FakeUnitOfWork()
    rule = _gym(today=date(2026, 10, 31), next_due=date(2026, 11, 1), enabled=False)
    await uow.rules.add(rule)
    await PostDueRecurringHandler(uow, today_provider=lambda: date(2026, 11, 1)).handle()
    assert uow.entries.items == []


async def test_resume_does_not_backfill() -> None:
    uow = FakeUnitOfWork()
    rule = _gym(today=date(2026, 10, 1), enabled=False)
    await uow.rules.add(rule)
    await UpdateRecurringRuleHandler(uow, today_provider=lambda: date(2026, 12, 6)).handle(
        UpdateRecurringRuleCommand(rule_id=rule.id, enabled=True)
    )
    assert rule.next_due == date(2027, 1, 1)
    assert uow.entries.items == []


async def test_edit_amount_leaves_old_entry() -> None:
    uow = FakeUnitOfWork()
    await CreateRecurringRuleHandler(uow, today_provider=lambda: date(2026, 11, 1)).handle(
        CreateRecurringRuleCommand(
            entry_type=EntryType.EXPENSE,
            amount_cents=4500,
            payee="Gym",
            category="Subscriptions",
            day_of_month=1,
        )
    )
    assert uow.entries.items[0].amount_cents == 4500
    rule_id = uow.rules.items[0].id
    await UpdateRecurringRuleHandler(uow, today_provider=lambda: date(2026, 11, 2)).handle(
        UpdateRecurringRuleCommand(rule_id=rule_id, amount_cents=5000)
    )
    assert uow.entries.items[0].amount_cents == 4500
    assert uow.rules.items[0].amount_cents == 5000


async def test_due_income_posts_income_entry() -> None:
    uow = FakeUnitOfWork()
    await CreateRecurringRuleHandler(uow, today_provider=lambda: date(2026, 12, 1)).handle(
        CreateRecurringRuleCommand(
            entry_type=EntryType.INCOME,
            amount_cents=180000,
            payee="Nomina",
            category="Salary",
            day_of_month=1,
        )
    )
    entry = uow.entries.items[0]
    assert entry.type is EntryType.INCOME
    assert entry.payee == "Nomina"
    assert entry.amount_cents == 180000
    assert entry.source_rule_id == uow.rules.items[0].id


async def test_delete_rule_keeps_entries() -> None:
    uow = FakeUnitOfWork()
    await CreateRecurringRuleHandler(uow, today_provider=lambda: date(2026, 11, 1)).handle(
        CreateRecurringRuleCommand(
            entry_type=EntryType.EXPENSE,
            amount_cents=4500,
            payee="Gym",
            category="Subscriptions",
            day_of_month=1,
        )
    )
    rule_id = uow.rules.items[0].id
    await DeleteRecurringRuleHandler(uow).handle(DeleteRecurringRuleCommand(rule_id=rule_id))
    assert uow.rules.items == []
    assert uow.entries.items[0].payee == "Gym"
    assert uow.entries.items[0].source_rule_id == rule_id
