import asyncio
from datetime import date
from unittest.mock import AsyncMock, MagicMock

from telegram.ext import CommandHandler
from tests.unit.application.fakes import FakeUnitOfWork

from income_expense_bot.application.handler.post_due_recurring import PostDueRecurringHandler
from income_expense_bot.application.handler.record_expense import RecordExpenseHandler
from income_expense_bot.application.handler.record_income import RecordIncomeHandler
from income_expense_bot.application.query.balance import (
    AbstractBalanceReadModel,
    CategorySum,
    LedgerBalanceQueryService,
)
from income_expense_bot.application.query.period import DatePeriod
from income_expense_bot.config import Config
from income_expense_bot.interfaces.telegram.app import (
    MENU_COMMANDS,
    build_ptb_application,
    complete_startup,
    run_recurring_ticker,
)
from income_expense_bot.interfaces.telegram.dispatch import TelegramDispatcher


class FakeReadModel(AbstractBalanceReadModel):
    async def fetch_totals(self, period: DatePeriod) -> list[CategorySum]:
        return []


def _dispatcher() -> TelegramDispatcher:
    uow = FakeUnitOfWork()
    return TelegramDispatcher(
        allowed_user_ids=frozenset({1}),
        expense_handler=RecordExpenseHandler(uow),
        income_handler=RecordIncomeHandler(uow),
        balance_query=LedgerBalanceQueryService(FakeReadModel(), today_provider=lambda: date(2026, 11, 6)),
        uow=uow,
        today_provider=lambda: date(2026, 11, 6),
    )


def test_ptb_registers_command_handlers() -> None:
    config = Config(telegram_bot_token="token", telegram_allowed_user_ids=frozenset({1}), ledger_sqlite_path="x.sqlite")
    application = build_ptb_application(config, _dispatcher())
    names = {
        next(iter(handler.commands))
        for handler in application.handlers[0]
        if isinstance(handler, CommandHandler)
    }
    assert names == {"start", "help", "expense", "income", "balance", "recurring"}
    assert application.post_init is not None


def test_ptb_creates_schema_on_startup_when_engine_provided() -> None:
    config = Config(telegram_bot_token="token", telegram_allowed_user_ids=frozenset({1}), ledger_sqlite_path="x.sqlite")
    engine = MagicMock()
    application = build_ptb_application(config, _dispatcher(), engine=engine)
    assert application.post_init is not None
    assert application.post_shutdown is not None


async def test_startup_registers_menu_commands() -> None:
    application = MagicMock()
    application.bot = AsyncMock()
    await complete_startup(application)
    recorded = application.bot.set_my_commands.await_args.args[0]
    names = [command.command for command in recorded]
    assert names == ["start", "help", "expense", "income", "balance", "recurring"]
    assert {command.command for command in MENU_COMMANDS} == set(names)


async def test_recurring_ticker_posts_due_rule() -> None:
    uow = FakeUnitOfWork()
    from income_expense_bot.domain.model.entry_type import EntryType
    from income_expense_bot.domain.model.money import Money
    from income_expense_bot.domain.model.recurring_rule import RecurringRule

    rule = RecurringRule.create(
        entry_type=EntryType.EXPENSE,
        money=Money(cents=4500),
        payee="Gym",
        category="Subscriptions",
        day_of_month=1,
        today=date(2026, 12, 1),
    )
    await uow.rules.add(rule)
    handler = PostDueRecurringHandler(uow, today_provider=lambda: date(2026, 12, 6))
    stop = asyncio.Event()
    task = asyncio.create_task(run_recurring_ticker(handler, stop, interval=3600))
    await asyncio.sleep(0.05)
    stop.set()
    await task
    assert len(uow.entries.items) == 1
    assert uow.entries.items[0].payee == "Gym"


async def test_recurring_ticker_keeps_running_after_failure() -> None:
    calls = {"n": 0}

    class BoomThenOk:
        async def handle(self) -> None:
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("tick boom")

    stop = asyncio.Event()
    task = asyncio.create_task(run_recurring_ticker(BoomThenOk(), stop, interval=0.01))  # type: ignore[arg-type]
    await asyncio.sleep(0.05)
    stop.set()
    await task
    assert calls["n"] >= 2
