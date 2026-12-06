from datetime import date, datetime

from income_expense_bot.application.unity_of_work import AbstractUnitOfWork
from income_expense_bot.domain.exception.ledger import DuplicateRecurringRuleError
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.model.recurring_rule import RecurringRule
from income_expense_bot.domain.repository.ledger_entry_repository import AbstractLedgerEntryRepository
from income_expense_bot.domain.repository.recurring_rule_repository import AbstractRecurringRuleRepository


class InMemoryLedgerEntryRepository(AbstractLedgerEntryRepository):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[LedgerEntry] = []

    async def _add(self, entry: LedgerEntry) -> None:
        self.items.append(entry)

    async def get(self, entry_id: str) -> LedgerEntry | None:
        return next((item for item in self.items if item.id == entry_id), None)

    async def list_recent(
        self,
        *,
        limit: int,
        after: tuple[datetime, str] | None = None,
        occurred_from: datetime | None = None,
        occurred_before: datetime | None = None,
        category: str | None = None,
        payee_contains: str | None = None,
    ) -> list[LedgerEntry]:
        rows = [item for item in self.items if item.type is not EntryType.TRANSFER]
        if occurred_from is not None:
            rows = [item for item in rows if item.occurred_at >= occurred_from]
        if occurred_before is not None:
            rows = [item for item in rows if item.occurred_at < occurred_before]
        if category is not None:
            rows = [item for item in rows if item.type is EntryType.EXPENSE and item.category == category]
        if payee_contains is not None:
            needle = payee_contains.casefold()
            rows = [item for item in rows if needle in item.payee.casefold()]
        rows.sort(key=lambda item: (item.occurred_at, item.id), reverse=True)
        if after is not None:
            occurred_at, entry_id = after
            rows = [
                item
                for item in rows
                if item.occurred_at < occurred_at or (item.occurred_at == occurred_at and item.id < entry_id)
            ]
        return rows[:limit]

    async def list_in_period(
        self,
        *,
        occurred_from: datetime,
        occurred_before: datetime,
    ) -> list[LedgerEntry]:
        rows = [
            item
            for item in self.items
            if item.type is not EntryType.TRANSFER
            and item.occurred_at >= occurred_from
            and item.occurred_at < occurred_before
        ]
        rows.sort(key=lambda item: (item.occurred_at, item.id))
        return rows

    async def list_occurrence_times(self) -> list[datetime]:
        return [item.occurred_at for item in self.items if item.type is not EntryType.TRANSFER]

    async def remove(self, entry: LedgerEntry) -> None:
        self.items = [item for item in self.items if item.id != entry.id]


class InMemoryRecurringRuleRepository(AbstractRecurringRuleRepository):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[RecurringRule] = []

    async def _add(self, rule: RecurringRule) -> None:
        for existing in self.items:
            if existing.conflicts_with(rule):
                raise DuplicateRecurringRuleError("recurring rule already exists")
        self.items.append(rule)

    async def get(self, rule_id: str) -> RecurringRule | None:
        return next((item for item in self.items if item.id == rule_id), None)

    async def list_all(self) -> list[RecurringRule]:
        rows = list(self.items)
        rows.sort(key=lambda item: (item.created_on, item.id), reverse=True)
        return rows

    async def list_due(self, today: date) -> list[RecurringRule]:
        return [item for item in self.items if item.enabled and item.next_due <= today]

    async def find_identity(
        self,
        *,
        entry_type: EntryType,
        payee_fold: str,
        day_of_month: int,
    ) -> RecurringRule | None:
        return next(
            (
                item
                for item in self.items
                if item.type is entry_type
                and item.payee_fold == payee_fold
                and item.day_of_month == day_of_month
            ),
            None,
        )

    async def remove(self, rule: RecurringRule) -> None:
        self.items = [item for item in self.items if item.id != rule.id]


class FakeUnitOfWork(AbstractUnitOfWork):
    def __init__(self) -> None:
        self.entries = InMemoryLedgerEntryRepository()
        self.rules = InMemoryRecurringRuleRepository()
        self.committed = False
        self.rolled_back = False

    async def _commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True
