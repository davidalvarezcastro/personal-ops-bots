from collections.abc import Callable
from datetime import date

from income_expense_bot.application.commands import UpdateRecurringRuleCommand
from income_expense_bot.application.handler.base_handler import BaseHandler
from income_expense_bot.application.query.period import calendar_today
from income_expense_bot.application.unity_of_work import AbstractUnitOfWork
from income_expense_bot.domain.exception.ledger import DuplicateRecurringRuleError, RecurringRuleNotFoundError
from income_expense_bot.domain.model.money import Money


class UpdateRecurringRuleHandler(BaseHandler):
    def __init__(self, uow: AbstractUnitOfWork, today_provider: Callable[[], date] | None = None) -> None:
        super().__init__(uow)
        self._today = today_provider or calendar_today

    async def handle(self, command: UpdateRecurringRuleCommand) -> None:
        today = self._today()
        async with self._uow as uow:
            rule = await uow.rules.get(command.rule_id)
            if rule is None:
                raise RecurringRuleNotFoundError(f"rule not found: {command.rule_id}")
            money = None
            if command.amount_cents is not None or command.currency is not None:
                money = Money(
                    cents=command.amount_cents if command.amount_cents is not None else rule.amount_cents,
                    currency=command.currency if command.currency is not None else rule.currency,
                )
            rule.update_details(
                money=money,
                payee=command.payee,
                category=command.category,
                notes=command.notes,
                day_of_month=command.day_of_month,
                today=today,
            )
            if command.enabled is not None:
                rule.set_enabled(command.enabled, today=today)
            clash = await uow.rules.find_identity(
                entry_type=rule.type,
                payee_fold=rule.payee_fold,
                day_of_month=rule.day_of_month,
            )
            if clash is not None and clash.id != rule.id:
                raise DuplicateRecurringRuleError("recurring rule already exists")
            await uow.commit()
