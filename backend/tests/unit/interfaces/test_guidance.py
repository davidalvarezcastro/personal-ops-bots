from datetime import date

from tests.unit.application.fakes import FakeUnitOfWork

from income_expense_bot.application.handler.record_expense import RecordExpenseHandler
from income_expense_bot.application.handler.record_income import RecordIncomeHandler
from income_expense_bot.application.query.balance import (
    AbstractBalanceReadModel,
    CategorySum,
    LedgerBalanceQueryService,
)
from income_expense_bot.application.query.period import DatePeriod
from income_expense_bot.interfaces.telegram.dispatch import TelegramDispatcher
from income_expense_bot.interfaces.telegram.guidance import HELP_REPLY, START_REPLY


class FakeReadModel(AbstractBalanceReadModel):
    async def fetch_totals(self, period: DatePeriod) -> list[CategorySum]:
        return []


def _dispatcher() -> TelegramDispatcher:
    uow = FakeUnitOfWork()
    return TelegramDispatcher(
        allowed_user_ids=frozenset({42}),
        expense_handler=RecordExpenseHandler(uow),
        income_handler=RecordIncomeHandler(uow),
        balance_query=LedgerBalanceQueryService(FakeReadModel(), today_provider=lambda: date(2026, 11, 6)),
        uow=uow,
        today_provider=lambda: date(2026, 11, 6),
    )


def test_start_and_help_copy_lists_commands() -> None:
    assert "ready" in START_REPLY.lower()
    assert "/help" in START_REPLY
    for name in ("/start", "/help", "/expense", "/income", "/balance", "/recurring"):
        assert name in HELP_REPLY
    assert "<amount>" in HELP_REPLY
    assert "[<currency>]" in HELP_REPLY
    assert "JP¥" in HELP_REPLY
    assert "RMB" in HELP_REPLY
    assert "<merchant" in HELP_REPLY or "<merchant...>" in HELP_REPLY
    assert "[-- <notes...>]" in HELP_REPLY


async def test_authorized_start_and_help() -> None:
    dispatcher = _dispatcher()
    replies: list[str] = []

    async def reply(text: str) -> None:
        replies.append(text)

    await dispatcher.handle_start(42, "/start", reply)
    assert replies == [START_REPLY]
    assert "ready" in replies[0].lower()
    assert "/help" in replies[0]

    replies.clear()
    await dispatcher.handle_help(42, "/help", reply)
    assert replies == [HELP_REPLY]
    for name in ("/start", "/help", "/expense", "/income", "/balance", "/recurring"):
        assert name in replies[0]


async def test_unauthorized_start_and_help_send_nothing() -> None:
    dispatcher = _dispatcher()
    replies: list[str] = []

    async def reply(text: str) -> None:
        replies.append(text)

    await dispatcher.handle_start(99, "/start", reply)
    await dispatcher.handle_help(99, "/help", reply)
    await dispatcher.handle_recurring(99, "/recurring", reply)
    assert replies == []


async def test_recurring_list_shows_gym_and_next_due() -> None:
    from income_expense_bot.application.commands import CreateRecurringRuleCommand
    from income_expense_bot.application.handler.create_recurring_rule import CreateRecurringRuleHandler
    from income_expense_bot.domain.model.entry_type import EntryType

    uow = FakeUnitOfWork()
    dispatcher = TelegramDispatcher(
        allowed_user_ids=frozenset({42}),
        expense_handler=RecordExpenseHandler(uow),
        income_handler=RecordIncomeHandler(uow),
        balance_query=LedgerBalanceQueryService(FakeReadModel(), today_provider=lambda: date(2026, 12, 6)),
        uow=uow,
        today_provider=lambda: date(2026, 12, 6),
    )
    await CreateRecurringRuleHandler(uow, today_provider=lambda: date(2026, 12, 6)).handle(
        CreateRecurringRuleCommand(
            entry_type=EntryType.EXPENSE,
            amount_cents=4500,
            payee="Gym",
            category="Subscriptions",
            day_of_month=1,
        )
    )
    replies: list[str] = []

    async def reply(text: str) -> None:
        replies.append(text)

    await dispatcher.handle_recurring(42, "/recurring", reply)
    assert "Gym" in replies[0]
    assert "2027-01-01" in replies[0]


async def test_recurring_add_off_and_del() -> None:
    uow = FakeUnitOfWork()
    dispatcher = TelegramDispatcher(
        allowed_user_ids=frozenset({42}),
        expense_handler=RecordExpenseHandler(uow),
        income_handler=RecordIncomeHandler(uow),
        balance_query=LedgerBalanceQueryService(FakeReadModel(), today_provider=lambda: date(2026, 12, 6)),
        uow=uow,
        today_provider=lambda: date(2026, 12, 6),
    )
    replies: list[str] = []

    async def reply(text: str) -> None:
        replies.append(text)

    await dispatcher.handle_recurring(42, "/recurring add expense 45 Subscriptions Gym 6", reply)
    assert uow.rules.items[0].payee == "Gym"
    assert "Gym" in replies[-1]
    rule_id = uow.rules.items[0].id
    await dispatcher.handle_recurring(42, f"/recurring off {rule_id}", reply)
    assert uow.rules.items[0].enabled is False
    await dispatcher.handle_recurring(42, f"/recurring del {rule_id}", reply)
    assert uow.rules.items == []
    assert uow.entries.items[0].payee == "Gym"
