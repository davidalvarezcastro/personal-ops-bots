from income_expense_bot.application.commands import RecordExpenseCommand
from income_expense_bot.application.handler.base_handler import BaseHandler
from income_expense_bot.application.handler.persist_record import persist_expense


class RecordExpenseHandler(BaseHandler):
    async def handle(self, command: RecordExpenseCommand) -> None:
        async with self._uow as uow:
            await persist_expense(uow, command)
            await uow.commit()
