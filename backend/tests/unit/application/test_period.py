from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

import pytest

from income_expense_bot.application.query.period import (
    command_occurrence,
    occurrence_at_madrid_noon,
    parse_iso_date,
    require_past_or_today_occurrence,
    resolve_period,
)
from income_expense_bot.domain.exception.ledger import InvalidDateFormatError, InvalidDateRangeError


def test_current_month() -> None:
    period = resolve_period(None, None, today=date(2026, 11, 6))
    assert period.start == date(2026, 11, 1)
    assert period.end == date(2026, 11, 30)


def test_one_day() -> None:
    period = resolve_period(date(2026, 11, 6), None, today=date(2026, 11, 6))
    assert period.start == date(2026, 11, 6)
    assert period.end == date(2026, 11, 6)


def test_inclusive_range() -> None:
    period = resolve_period(date(2026, 11, 1), date(2026, 11, 15), today=date(2026, 11, 6))
    assert period.start == date(2026, 11, 1)
    assert period.end == date(2026, 11, 15)


def test_invalid_order() -> None:
    with pytest.raises(InvalidDateRangeError):
        resolve_period(date(2026, 11, 15), date(2026, 11, 1), today=date(2026, 11, 6))


def test_invalid_format() -> None:
    with pytest.raises(InvalidDateFormatError):
        parse_iso_date("06/11/2026")


def test_occurrence_noon_stays_on_madrid_day() -> None:
    stamp = occurrence_at_madrid_noon(date(2026, 10, 15))
    local = stamp.astimezone(ZoneInfo("Europe/Madrid"))
    assert local.date() == date(2026, 10, 15)
    assert local.hour == 12


def test_future_occurrence_day_rejected() -> None:
    with pytest.raises(InvalidDateFormatError):
        require_past_or_today_occurrence(date(2026, 12, 7), today=date(2026, 12, 6))


def test_command_occurrence_none_is_now_path() -> None:
    assert command_occurrence(None, today=date(2026, 12, 6)) is None
    instant = command_occurrence(datetime(2026, 10, 15, 8, tzinfo=UTC), today=date(2026, 12, 6))
    assert instant is not None
    assert instant.astimezone(ZoneInfo("Europe/Madrid")).date() == date(2026, 10, 15)
