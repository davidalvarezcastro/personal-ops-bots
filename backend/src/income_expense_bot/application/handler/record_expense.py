from income_expense_bot.application.commands import RecordExpenseCommand
from income_expense_bot.application.handler.base_handler import BaseHandler
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.model.money import Money


class RecordExpenseHandler(BaseHandler):
    async def handle(self, command: RecordExpenseCommand) -> None:
        async with self._uow as uow:
            entry = LedgerEntry.record_expense(
                money=Money(cents=command.amount_cents, currency=command.currency),
                payee=command.payee,
                category=command.category,
                notes=command.notes,
            )
            await uow.entries.add(entry)
            await uow.commit()
