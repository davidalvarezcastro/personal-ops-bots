from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, date

from income_expense_bot.application.query.balance import CategoryTotal
from income_expense_bot.application.query.period import DatePeriod, MADRID
from income_expense_bot.domain.exception.ledger import InvalidDateFormatError
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.repository.ledger_entry_repository import AbstractLedgerEntryRepository


@dataclass(frozen=True)
class MonthExpenseBucket:
    month: str
    expense_cents: int
    income_cents: int
    net_cents: int
    expense_by_category: tuple[CategoryTotal, ...]


@dataclass(frozen=True)
class CurrencyExpenseYear:
    currency: str
    expense_cents: int
    income_cents: int
    net_cents: int
    expense_by_category: tuple[CategoryTotal, ...]
    months: tuple[MonthExpenseBucket, ...]


@dataclass(frozen=True)
class ExpenseYearResult:
    year: int
    period: DatePeriod
    currencies: tuple[CurrencyExpenseYear, ...]


def parse_calendar_year(text: str) -> int:
    if len(text) != 4 or not text.isdigit():
        raise InvalidDateFormatError("year is invalid")
    year = int(text)
    if year < 1:
        raise InvalidDateFormatError("year is invalid")
    return year


def _month_keys(year: int) -> tuple[str, ...]:
    return tuple(f"{year:04d}-{month:02d}" for month in range(1, 13))


def _totals(amounts: dict[str, int]) -> tuple[CategoryTotal, ...]:
    return tuple(
        CategoryTotal(category=name, amount_cents=cents)
        for name, cents in sorted(amounts.items(), key=lambda item: (-item[1], item[0]))
        if cents
    )


class ExpenseYearQueryService:
    def __init__(self, repository: AbstractLedgerEntryRepository) -> None:
        self._repository = repository

    async def get(self, year: int) -> ExpenseYearResult:
        period = DatePeriod(start=date(year, 1, 1), end=date(year, 12, 31))
        rows = await self._repository.list_in_period(
            occurred_from=period.start_utc(),
            occurred_before=period.end_exclusive_utc(),
        )
        month_cats: dict[str, dict[str, dict[str, int]]] = defaultdict(
            lambda: defaultdict(lambda: defaultdict(int))
        )
        month_income: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for entry in rows:
            if entry.type is EntryType.TRANSFER:
                continue
            stamp = entry.occurred_at
            if stamp.tzinfo is None:
                stamp = stamp.replace(tzinfo=UTC)
            local = stamp.astimezone(MADRID).date()
            if local.year != year:
                continue
            month_key = f"{local.year:04d}-{local.month:02d}"
            if entry.type is EntryType.EXPENSE:
                month_cats[entry.currency][month_key][entry.category] += entry.amount_cents
            elif entry.type is EntryType.INCOME:
                month_income[entry.currency][month_key] += entry.amount_cents
        currencies: list[CurrencyExpenseYear] = []
        for currency in sorted(set(month_cats) | set(month_income)):
            year_cats: dict[str, int] = defaultdict(int)
            months: list[MonthExpenseBucket] = []
            year_income = 0
            for month_key in _month_keys(year):
                cats = month_cats[currency][month_key]
                for name, cents in cats.items():
                    year_cats[name] += cents
                expense_total = sum(cats.values())
                income_total = month_income[currency][month_key]
                year_income += income_total
                months.append(
                    MonthExpenseBucket(
                        month=month_key,
                        expense_cents=expense_total,
                        income_cents=income_total,
                        net_cents=income_total - expense_total,
                        expense_by_category=_totals(dict(cats)),
                    )
                )
            year_expense = sum(year_cats.values())
            if year_expense == 0 and year_income == 0:
                continue
            currencies.append(
                CurrencyExpenseYear(
                    currency=currency,
                    expense_cents=year_expense,
                    income_cents=year_income,
                    net_cents=year_income - year_expense,
                    expense_by_category=_totals(dict(year_cats)),
                    months=tuple(months),
                )
            )
        return ExpenseYearResult(year=year, period=period, currencies=tuple(currencies))
