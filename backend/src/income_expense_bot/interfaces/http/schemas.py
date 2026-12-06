from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

from income_expense_bot.application.query.balance import BalanceResult
from income_expense_bot.application.query.expense_year import ExpenseYearResult
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.model.recurring_rule import RecurringRule


class BalanceCategoryOut(BaseModel):
    category: str
    amount_cents: int


class CurrencyBalanceOut(BaseModel):
    currency: str
    income_cents: int
    expense_cents: int
    net_cents: int
    expense_by_category: list[BalanceCategoryOut]
    income_by_category: list[BalanceCategoryOut]


class BalanceOut(BaseModel):
    start: str
    end: str
    currencies: list[CurrencyBalanceOut]


class EntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    type: str
    amount_cents: int
    currency: str
    payee: str
    notes: str
    category: str
    payment_method: str
    occurred_at: datetime
    created_at: datetime
    updated_at: datetime
    source_rule_id: str | None = None


class EntryPageOut(BaseModel):
    items: list[EntryOut]
    next_cursor: str | None = None


class OccupiedMonthsOut(BaseModel):
    months: list[str]


class MonthExpenseOut(BaseModel):
    month: str
    expense_cents: int
    income_cents: int
    net_cents: int
    expense_by_category: list[BalanceCategoryOut]


class CurrencyExpenseYearOut(BaseModel):
    currency: str
    expense_cents: int
    income_cents: int
    net_cents: int
    expense_by_category: list[BalanceCategoryOut]
    months: list[MonthExpenseOut]


class ExpenseYearOut(BaseModel):
    year: int
    start: str
    end: str
    currencies: list[CurrencyExpenseYearOut]


class EntryCreate(BaseModel):
    type: Literal["expense", "income"]
    amount: str
    payee: str
    category: str | None = None
    currency: str | None = None
    notes: str | None = None
    occurred_at: date | None = None


class EntryPatch(BaseModel):
    category: str | None = None
    payee: str | None = None
    notes: str | None = None


class RecurringOut(BaseModel):
    id: str
    type: str
    amount_cents: int
    currency: str
    payee: str
    notes: str
    category: str
    day_of_month: int
    enabled: bool
    created_on: date
    next_due: date


class RecurringCreate(BaseModel):
    type: Literal["expense", "income"]
    amount: str
    payee: str
    day_of_month: int
    category: str | None = None
    currency: str | None = None
    notes: str | None = None
    enabled: bool = True


class RecurringPatch(BaseModel):
    amount: str | None = None
    currency: str | None = None
    payee: str | None = None
    category: str | None = None
    notes: str | None = None
    day_of_month: int | None = None
    enabled: bool | None = None


def recurring_to_out(rule: RecurringRule) -> RecurringOut:
    return RecurringOut(
        id=rule.id,
        type=str(rule.type),
        amount_cents=rule.amount_cents,
        currency=rule.currency,
        payee=rule.payee,
        notes=rule.notes,
        category=rule.category,
        day_of_month=rule.day_of_month,
        enabled=rule.enabled,
        created_on=rule.created_on,
        next_due=rule.next_due,
    )


def entry_to_out(entry: LedgerEntry) -> EntryOut:
    return EntryOut(
        id=entry.id,
        type=str(entry.type),
        amount_cents=entry.amount_cents,
        currency=entry.currency,
        payee=entry.payee,
        notes=entry.notes,
        category=entry.category,
        payment_method=str(entry.payment_method),
        occurred_at=entry.occurred_at,
        created_at=entry.created_at,
        updated_at=entry.updated_at,
        source_rule_id=entry.source_rule_id,
    )


def balance_to_out(result: BalanceResult) -> BalanceOut:
    return BalanceOut(
        start=result.period.start.isoformat(),
        end=result.period.end.isoformat(),
        currencies=[
            CurrencyBalanceOut(
                currency=group.currency,
                income_cents=group.income_cents,
                expense_cents=group.expense_cents,
                net_cents=group.net_cents,
                expense_by_category=[
                    BalanceCategoryOut(category=row.category, amount_cents=row.amount_cents)
                    for row in group.expense_by_category
                ],
                income_by_category=[
                    BalanceCategoryOut(category=row.category, amount_cents=row.amount_cents)
                    for row in group.income_by_category
                ],
            )
            for group in result.currencies
        ],
    )


def expense_year_to_out(result: ExpenseYearResult) -> ExpenseYearOut:
    return ExpenseYearOut(
        year=result.year,
        start=result.period.start.isoformat(),
        end=result.period.end.isoformat(),
        currencies=[
            CurrencyExpenseYearOut(
                currency=group.currency,
                expense_cents=group.expense_cents,
                income_cents=group.income_cents,
                net_cents=group.net_cents,
                expense_by_category=[
                    BalanceCategoryOut(category=row.category, amount_cents=row.amount_cents)
                    for row in group.expense_by_category
                ],
                months=[
                    MonthExpenseOut(
                        month=bucket.month,
                        expense_cents=bucket.expense_cents,
                        income_cents=bucket.income_cents,
                        net_cents=bucket.net_cents,
                        expense_by_category=[
                            BalanceCategoryOut(category=row.category, amount_cents=row.amount_cents)
                            for row in bucket.expense_by_category
                        ],
                    )
                    for bucket in group.months
                ],
            )
            for group in result.currencies
        ],
    )
