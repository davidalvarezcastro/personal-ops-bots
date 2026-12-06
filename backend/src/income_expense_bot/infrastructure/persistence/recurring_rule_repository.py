from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from income_expense_bot.domain.exception.ledger import DuplicateRecurringRuleError
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.recurring_rule import RecurringRule
from income_expense_bot.domain.repository.recurring_rule_repository import AbstractRecurringRuleRepository
from income_expense_bot.infrastructure.persistence.orm import recurring_rules_table


class SqlAlchemyRecurringRuleRepository(AbstractRecurringRuleRepository):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__()
        self._session = session

    async def _add(self, rule: RecurringRule) -> None:
        self._session.add(rule)
        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise DuplicateRecurringRuleError("recurring rule already exists") from exc

    async def get(self, rule_id: str) -> RecurringRule | None:
        return await self._session.get(RecurringRule, rule_id)

    async def list_all(self) -> list[RecurringRule]:
        stmt = select(RecurringRule).order_by(
            recurring_rules_table.c.created_on.desc(),
            recurring_rules_table.c.id.desc(),
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def list_due(self, today: date) -> list[RecurringRule]:
        stmt = select(RecurringRule).where(
            recurring_rules_table.c.enabled.is_(True),
            recurring_rules_table.c.next_due <= today,
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def find_identity(
        self,
        *,
        entry_type: EntryType,
        payee_fold: str,
        day_of_month: int,
    ) -> RecurringRule | None:
        stmt = select(RecurringRule).where(
            recurring_rules_table.c.type == entry_type,
            recurring_rules_table.c.payee_fold == payee_fold,
            recurring_rules_table.c.day_of_month == day_of_month,
        )
        result = await self._session.execute(stmt)
        return result.scalars().first()

    async def remove(self, rule: RecurringRule) -> None:
        await self._session.delete(rule)
