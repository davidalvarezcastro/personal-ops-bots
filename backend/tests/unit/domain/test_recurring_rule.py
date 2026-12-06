from datetime import date

import pytest

from income_expense_bot.domain.exception.ledger import InvalidDayOfMonthError
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.money import Money
from income_expense_bot.domain.model.recurring_rule import (
    RecurringRule,
    add_calendar_month,
    next_due_on_or_after,
)


def _rule(
    *,
    payee: str = "Gym",
    day_of_month: int = 1,
    entry_type: EntryType = EntryType.EXPENSE,
    today: date = date(2026, 11, 1),
) -> RecurringRule:
    return RecurringRule.create(
        entry_type=entry_type,
        money=Money(cents=4500),
        payee=payee,
        category="Subscriptions",
        day_of_month=day_of_month,
        today=today,
    )


def test_day_29_rejected() -> None:
    with pytest.raises(InvalidDayOfMonthError):
        _rule(day_of_month=29)


def test_gym_vs_gym_same_day_conflicts() -> None:
    first = _rule(payee="Gym", day_of_month=1)
    second = _rule(payee="gym", day_of_month=1)
    assert first.conflicts_with(second)


def test_netflix_same_day_allowed() -> None:
    gym = _rule(payee="Gym", day_of_month=1)
    netflix = _rule(payee="Netflix", day_of_month=1)
    assert not gym.conflicts_with(netflix)


def test_same_payee_two_days_allowed() -> None:
    first = _rule(payee="Gym", day_of_month=1)
    fifteenth = _rule(payee="Gym", day_of_month=15)
    assert not first.conflicts_with(fifteenth)


def test_expense_and_income_same_payee_day_allowed() -> None:
    expense = _rule(payee="Gym", day_of_month=1, entry_type=EntryType.EXPENSE)
    income = RecurringRule.create(
        entry_type=EntryType.INCOME,
        money=Money(cents=180000),
        payee="Gym",
        category="Salary",
        day_of_month=1,
        today=date(2026, 11, 1),
    )
    assert not expense.conflicts_with(income)


def test_next_due_today_when_day_matches() -> None:
    assert next_due_on_or_after(6, date(2026, 12, 6)) == date(2026, 12, 6)


def test_next_due_rolls_to_next_month() -> None:
    assert next_due_on_or_after(1, date(2026, 12, 6)) == date(2027, 1, 1)


def test_advance_after_post_december_to_january() -> None:
    assert add_calendar_month(date(2026, 12, 1)) == date(2027, 1, 1)
    rule = _rule(day_of_month=1, today=date(2026, 12, 1))
    assert rule.next_due == date(2026, 12, 1)
    rule.advance_after_post()
    assert rule.next_due == date(2027, 1, 1)
