from income_expense_bot.application.commands import DeleteRecurringRuleCommand
from income_expense_bot.application.handler.base_handler import BaseHandler
from income_expense_bot.domain.exception.ledger import RecurringRuleNotFoundError


class DeleteRecurringRuleHandler(BaseHandler):
    async def handle(self, command: DeleteRecurringRuleCommand) -> None:
        async with self._uow as uow:
            rule = await uow.rules.get(command.rule_id)
            if rule is None:
                raise RecurringRuleNotFoundError(f"rule not found: {command.rule_id}")
            await uow.rules.remove(rule)
            await uow.commit()
