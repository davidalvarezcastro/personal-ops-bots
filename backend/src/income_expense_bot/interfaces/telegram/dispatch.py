from __future__ import annotations

from collections.abc import Awaitable, Callable
from datetime import date

from income_expense_bot.application.commands import UpdateRecurringRuleCommand
from income_expense_bot.application.handler.create_recurring_rule import CreateRecurringRuleHandler
from income_expense_bot.application.handler.delete_recurring_rule import DeleteRecurringRuleHandler
from income_expense_bot.application.handler.record_expense import RecordExpenseHandler
from income_expense_bot.application.handler.record_income import RecordIncomeHandler
from income_expense_bot.application.handler.update_recurring_rule import UpdateRecurringRuleHandler
from income_expense_bot.application.query.balance import LedgerBalanceQueryService
from income_expense_bot.application.unity_of_work import AbstractUnitOfWork
from income_expense_bot.domain.exception.ledger import (
    InvalidAmountError,
    InvalidDateFormatError,
    InvalidDateRangeError,
    LedgerError,
    MissingPayeeError,
    UnauthorizedError,
)
from income_expense_bot.interfaces.telegram.auth import require_authorized
from income_expense_bot.interfaces.telegram.command_log import (
    command_context,
    log_command_received,
    log_command_rejected,
)
from income_expense_bot.interfaces.telegram.formatting import format_balance, format_record_confirmation
from income_expense_bot.interfaces.telegram.guidance import HELP_REPLY, START_REPLY
from income_expense_bot.interfaces.telegram.parser import (
    RecurringAddOp,
    RecurringDeleteOp,
    RecurringEditOp,
    RecurringEnableOp,
    RecurringListOp,
    parse_balance_args,
    parse_expense,
    parse_income,
    parse_recurring,
    parse_recurring_fields,
)

Reply = Callable[[str], Awaitable[None]]


class TelegramDispatcher:
    def __init__(
        self,
        *,
        allowed_user_ids: frozenset[int],
        expense_handler: RecordExpenseHandler,
        income_handler: RecordIncomeHandler,
        balance_query: LedgerBalanceQueryService,
        uow: AbstractUnitOfWork,
        today_provider: Callable[[], date],
    ) -> None:
        self._allowed = allowed_user_ids
        self._expense_handler = expense_handler
        self._income_handler = income_handler
        self._balance_query = balance_query
        self._uow = uow
        self._today = today_provider

    async def _run_authorized(
        self,
        *,
        command: str,
        user_id: int | None,
        text: str,
        action: Callable[[], Awaitable[None]],
    ) -> None:
        with command_context(command=command, user_id=user_id):
            try:
                require_authorized(user_id, self._allowed)
            except UnauthorizedError:
                log_command_rejected()
                return
            log_command_received(text)
            await action()

    async def handle_start(self, user_id: int | None, text: str, reply: Reply) -> None:
        async def action() -> None:
            await reply(START_REPLY)

        await self._run_authorized(command="start", user_id=user_id, text=text, action=action)

    async def handle_help(self, user_id: int | None, text: str, reply: Reply) -> None:
        async def action() -> None:
            await reply(HELP_REPLY)

        await self._run_authorized(command="help", user_id=user_id, text=text, action=action)

    async def handle_expense(self, user_id: int | None, text: str, reply: Reply) -> None:
        async def action() -> None:
            try:
                command = parse_expense(text)
                await self._expense_handler.handle(command)
                await reply(
                    format_record_confirmation(
                        kind="Expense",
                        amount_cents=command.amount_cents,
                        payee=command.payee,
                        category=command.category,
                        currency=command.currency,
                        notes=command.notes,
                    )
                )
            except MissingPayeeError:
                await reply("merchant is required")
            except InvalidAmountError:
                await reply("amount is invalid")
            except LedgerError as exc:
                await reply(str(exc))

        await self._run_authorized(command="expense", user_id=user_id, text=text, action=action)

    async def handle_income(self, user_id: int | None, text: str, reply: Reply) -> None:
        async def action() -> None:
            try:
                command = parse_income(text)
                await self._income_handler.handle(command)
                await reply(
                    format_record_confirmation(
                        kind="Income",
                        amount_cents=command.amount_cents,
                        payee=command.payee,
                        category=command.category,
                        currency=command.currency,
                        notes=command.notes,
                    )
                )
            except MissingPayeeError:
                await reply("source is required")
            except InvalidAmountError:
                await reply("amount is invalid")
            except LedgerError as exc:
                await reply(str(exc))

        await self._run_authorized(command="income", user_id=user_id, text=text, action=action)

    async def handle_balance(self, user_id: int | None, text: str, reply: Reply) -> None:
        async def action() -> None:
            try:
                start, end = parse_balance_args(text)
                result = await self._balance_query.get(start, end)
                await reply(format_balance(result))
            except InvalidDateFormatError:
                await reply("date is invalid")
            except InvalidDateRangeError:
                await reply("date range is invalid")
            except LedgerError as exc:
                await reply(str(exc))

        await self._run_authorized(command="balance", user_id=user_id, text=text, action=action)

    async def handle_recurring(self, user_id: int | None, text: str, reply: Reply) -> None:
        async def action() -> None:
            try:
                op = parse_recurring(text)
                if isinstance(op, RecurringListOp):
                    async with self._uow as uow:
                        rules = await uow.rules.list_all()
                    if not rules:
                        await reply("No recurring rules.")
                        return
                    lines = [
                        f"{rule.payee} · {rule.type} · day {rule.day_of_month} · "
                        f"{'on' if rule.enabled else 'off'} · next {rule.next_due.isoformat()} · {rule.id}"
                        for rule in rules
                    ]
                    await reply("\n".join(lines))
                    return
                if isinstance(op, RecurringAddOp):
                    rule = await CreateRecurringRuleHandler(self._uow, today_provider=self._today).handle(op.command)
                    await reply(f"Saved {rule.payee} next {rule.next_due.isoformat()}")
                    return
                if isinstance(op, RecurringEditOp):
                    async with self._uow as uow:
                        current = await uow.rules.get(op.rule_id)
                    if current is None:
                        await reply(f"rule not found: {op.rule_id}")
                        return
                    money, category, payee, day, notes = parse_recurring_fields(list(op.rest_tokens), current.type)
                    await UpdateRecurringRuleHandler(self._uow, today_provider=self._today).handle(
                        UpdateRecurringRuleCommand(
                            rule_id=op.rule_id,
                            amount_cents=money.cents,
                            currency=money.currency,
                            payee=payee,
                            category=category,
                            notes=notes,
                            day_of_month=day,
                        )
                    )
                    await reply(f"Updated {payee}")
                    return
                if isinstance(op, RecurringEnableOp):
                    await UpdateRecurringRuleHandler(self._uow, today_provider=self._today).handle(
                        UpdateRecurringRuleCommand(rule_id=op.rule_id, enabled=op.enabled)
                    )
                    await reply("on" if op.enabled else "off")
                    return
                if isinstance(op, RecurringDeleteOp):
                    await DeleteRecurringRuleHandler(self._uow).handle(op.command)
                    await reply("deleted")
            except LedgerError as exc:
                await reply(str(exc))

        await self._run_authorized(command="recurring", user_id=user_id, text=text, action=action)
