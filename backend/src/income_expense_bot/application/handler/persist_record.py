from datetime import date

from income_expense_bot.application.commands import RecordExpenseCommand, RecordIncomeCommand
from income_expense_bot.application.query.period import calendar_today, command_occurrence
from income_expense_bot.application.unity_of_work import AbstractUnitOfWork
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.model.money import Money


async def persist_expense(
    uow: AbstractUnitOfWork, command: RecordExpenseCommand, *, today: date | None = None
) -> None:
    occurred_at = command_occurrence(command.occurred_at, today=today or calendar_today())
    entry = LedgerEntry.record_expense(
        money=Money(cents=command.amount_cents, currency=command.currency),
        payee=command.payee,
        category=command.category,
        notes=command.notes,
        occurred_at=occurred_at,
        source_rule_id=command.source_rule_id,
    )
    await uow.entries.add(entry)


async def persist_income(
    uow: AbstractUnitOfWork, command: RecordIncomeCommand, *, today: date | None = None
) -> None:
    occurred_at = command_occurrence(command.occurred_at, today=today or calendar_today())
    entry = LedgerEntry.record_income(
        money=Money(cents=command.amount_cents, currency=command.currency),
        payee=command.payee,
        category=command.category,
        notes=command.notes,
        occurred_at=occurred_at,
        source_rule_id=command.source_rule_id,
    )
    await uow.entries.add(entry)
