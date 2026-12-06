from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.recurring_rule import RecurringRule


class AbstractRecurringRuleRepository(ABC):
    def __init__(self) -> None:
        self.seen: set[RecurringRule] = set()

    async def add(self, rule: RecurringRule) -> None:
        await self._add(rule)
        self.seen.add(rule)

    @abstractmethod
    async def _add(self, rule: RecurringRule) -> None: ...

    @abstractmethod
    async def get(self, rule_id: str) -> RecurringRule | None: ...

    @abstractmethod
    async def list_all(self) -> list[RecurringRule]: ...

    @abstractmethod
    async def list_due(self, today: date) -> list[RecurringRule]: ...

    @abstractmethod
    async def find_identity(
        self,
        *,
        entry_type: EntryType,
        payee_fold: str,
        day_of_month: int,
    ) -> RecurringRule | None: ...

    @abstractmethod
    async def remove(self, rule: RecurringRule) -> None: ...
