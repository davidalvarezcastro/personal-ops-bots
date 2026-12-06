from collections.abc import Callable
from datetime import date

from income_expense_bot.application.commands import CreateRecurringRuleCommand
from income_expense_bot.application.handler.base_handler import BaseHandler
from income_expense_bot.application.handler.post_due_recurring import post_rule_until
from income_expense_bot.application.query.period import calendar_today
from income_expense_bot.application.unity_of_work import AbstractUnitOfWork
from income_expense_bot.domain.exception.ledger import DuplicateRecurringRuleError
from income_expense_bot.domain.model.money import Money
from income_expense_bot.domain.model.recurring_rule import RecurringRule


class CreateRecurringRuleHandler(BaseHandler):
    def __init__(self, uow: AbstractUnitOfWork, today_provider: Callable[[], date] | None = None) -> None:
        super().__init__(uow)
        self._today = today_provider or calendar_today

    async def handle(self, command: CreateRecurringRuleCommand) -> RecurringRule:
        today = self._today()
        rule = RecurringRule.create(
            entry_type=command.entry_type,
            money=Money(cents=command.amount_cents, currency=command.currency),
            payee=command.payee,
            category=command.category,
            day_of_month=command.day_of_month,
            today=today,
            notes=command.notes,
            enabled=command.enabled,
        )
        async with self._uow as uow:
            existing = await uow.rules.find_identity(
                entry_type=rule.type,
                payee_fold=rule.payee_fold,
                day_of_month=rule.day_of_month,
            )
            if existing is not None:
                raise DuplicateRecurringRuleError("recurring rule already exists")
            await uow.rules.add(rule)
            if rule.enabled:
                await post_rule_until(uow, rule, today)
            await uow.commit()
        return rule
