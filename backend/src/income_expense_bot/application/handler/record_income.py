from income_expense_bot.application.commands import RecordIncomeCommand
from income_expense_bot.application.handler.base_handler import BaseHandler
from income_expense_bot.application.handler.persist_record import persist_income


class RecordIncomeHandler(BaseHandler):
    async def handle(self, command: RecordIncomeCommand) -> None:
        async with self._uow as uow:
            await persist_income(uow, command)
            await uow.commit()
