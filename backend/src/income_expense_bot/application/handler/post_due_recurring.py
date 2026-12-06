from collections.abc import Callable
from datetime import date

from income_expense_bot.application.commands import RecordExpenseCommand, RecordIncomeCommand
from income_expense_bot.application.handler.base_handler import BaseHandler
from income_expense_bot.application.handler.persist_record import persist_expense, persist_income
from income_expense_bot.application.query.period import calendar_today, occurrence_at_madrid_noon
from income_expense_bot.application.unity_of_work import AbstractUnitOfWork
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.recurring_rule import RecurringRule
from income_expense_bot.logging_config import get_logger


async def post_due_rules(uow: AbstractUnitOfWork, today: date) -> None:
    due = await uow.rules.list_due(today)
    for rule in due:
        await post_rule_until(uow, rule, today)


async def post_rule_until(uow: AbstractUnitOfWork, rule: RecurringRule, today: date) -> None:
    if not rule.enabled:
        return
    while rule.next_due <= today:
        occurred = occurrence_at_madrid_noon(rule.next_due)
        if rule.type is EntryType.EXPENSE:
            await persist_expense(
                uow,
                RecordExpenseCommand(
                    amount_cents=rule.amount_cents,
                    payee=rule.payee,
                    category=rule.category,
                    currency=rule.currency,
                    notes=rule.notes,
                    occurred_at=occurred,
                    source_rule_id=rule.id,
                ),
                today=today,
            )
        else:
            await persist_income(
                uow,
                RecordIncomeCommand(
                    amount_cents=rule.amount_cents,
                    payee=rule.payee,
                    category=rule.category,
                    currency=rule.currency,
                    notes=rule.notes,
                    occurred_at=occurred,
                    source_rule_id=rule.id,
                ),
                today=today,
            )
        get_logger(__name__).info("recurring.posted", rule_id=rule.id, payee=rule.payee)
        rule.advance_after_post()


class PostDueRecurringHandler(BaseHandler):
    def __init__(self, uow: AbstractUnitOfWork, today_provider: Callable[[], date] | None = None) -> None:
        super().__init__(uow)
        self._today = today_provider or calendar_today

    async def handle(self) -> None:
        today = self._today()
        async with self._uow as uow:
            await post_due_rules(uow, today)
            await uow.commit()
