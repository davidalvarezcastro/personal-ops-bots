from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from income_expense_bot.application.commands import (
    CreateRecurringRuleCommand,
    DeleteRecurringRuleCommand,
    RecordExpenseCommand,
    RecordIncomeCommand,
)
from income_expense_bot.application.query.period import parse_iso_date
from income_expense_bot.domain.exception.ledger import InvalidAmountError, InvalidDayOfMonthError, MissingPayeeError
from income_expense_bot.domain.model.category import split_category_and_payee
from income_expense_bot.domain.model.currency import DEFAULT_CURRENCY, resolve_currency_token, split_amount_token
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.money import Money


def _body_tokens(text: str) -> list[str]:
    parts = text.strip().split()
    if parts and parts[0].startswith("/"):
        parts = parts[1:]
        if parts and parts[0].startswith("@"):
            parts = parts[1:]
    return parts


def _split_notes(tokens: list[str]) -> tuple[list[str], str]:
    if "--" not in tokens:
        return tokens, ""
    index = tokens.index("--")
    return tokens[:index], " ".join(tokens[index + 1 :]).strip()


def _parse_record(text: str, entry_type: EntryType) -> tuple[Money, str, str, str]:
    tokens = _body_tokens(text)
    if not tokens:
        raise InvalidAmountError("amount is required")
    amount_text, attached = split_amount_token(tokens[0])
    rest = tokens[1:]
    if attached:
        currency = attached
    elif rest:
        resolved = resolve_currency_token(rest[0])
        if resolved is not None:
            currency = resolved
            rest = rest[1:]
        else:
            currency = DEFAULT_CURRENCY
    else:
        currency = DEFAULT_CURRENCY
    money = Money.parse(amount_text, currency=currency)
    remainder, notes = _split_notes(rest)
    category, payee = split_category_and_payee(entry_type, " ".join(remainder))
    return money, category, payee, notes


def parse_expense(text: str) -> RecordExpenseCommand:
    money, category, payee, notes = _parse_record(text, EntryType.EXPENSE)
    if not payee:
        raise MissingPayeeError("merchant is required")
    return RecordExpenseCommand(
        amount_cents=money.cents,
        payee=payee,
        category=category,
        currency=money.currency,
        notes=notes,
    )


def parse_income(text: str) -> RecordIncomeCommand:
    money, category, payee, notes = _parse_record(text, EntryType.INCOME)
    if not payee:
        raise MissingPayeeError("source is required")
    return RecordIncomeCommand(
        amount_cents=money.cents,
        payee=payee,
        category=category,
        currency=money.currency,
        notes=notes,
    )


def parse_balance_args(text: str) -> tuple[date | None, date | None]:
    tokens = _body_tokens(text)
    if not tokens:
        return None, None
    if len(tokens) == 1:
        return parse_iso_date(tokens[0]), None
    if len(tokens) == 2:
        return parse_iso_date(tokens[0]), parse_iso_date(tokens[1])
    raise InvalidAmountError("too many arguments")


@dataclass(frozen=True)
class RecurringListOp:
    pass


@dataclass(frozen=True)
class RecurringAddOp:
    command: CreateRecurringRuleCommand


@dataclass(frozen=True)
class RecurringEditOp:
    rule_id: str
    rest_tokens: tuple[str, ...]


@dataclass(frozen=True)
class RecurringEnableOp:
    rule_id: str
    enabled: bool


@dataclass(frozen=True)
class RecurringDeleteOp:
    command: DeleteRecurringRuleCommand


RecurringOp = RecurringListOp | RecurringAddOp | RecurringEditOp | RecurringEnableOp | RecurringDeleteOp


def parse_recurring(text: str) -> RecurringOp:
    tokens = _body_tokens(text)
    if not tokens or tokens[0] == "list":
        return RecurringListOp()
    verb = tokens[0]
    rest = tokens[1:]
    if verb == "add":
        return RecurringAddOp(_parse_recurring_add(rest))
    if verb == "edit":
        if not rest:
            raise InvalidAmountError("rule id is required")
        return RecurringEditOp(rest[0], tuple(rest[1:]))
    if verb == "on":
        return RecurringEnableOp(_require_id(rest), True)
    if verb == "off":
        return RecurringEnableOp(_require_id(rest), False)
    if verb == "del":
        return RecurringDeleteOp(DeleteRecurringRuleCommand(rule_id=_require_id(rest)))
    raise InvalidAmountError("unknown recurring command")


def _require_id(tokens: list[str]) -> str:
    if len(tokens) != 1:
        raise InvalidAmountError("rule id is required")
    return tokens[0]


def _parse_recurring_add(tokens: list[str]) -> CreateRecurringRuleCommand:
    if len(tokens) < 2:
        raise InvalidAmountError("amount is required")
    try:
        entry_type = EntryType(tokens[0])
    except ValueError as exc:
        raise InvalidAmountError("type must be expense or income") from exc
    money, category, payee, day, notes = parse_recurring_fields(tokens[1:], entry_type)
    return CreateRecurringRuleCommand(
        entry_type=entry_type,
        amount_cents=money.cents,
        currency=money.currency,
        payee=payee,
        category=category,
        day_of_month=day,
        notes=notes,
    )


def parse_recurring_fields(
    tokens: list[str], entry_type: EntryType
) -> tuple[Money, str, str, int, str]:
    body, notes = _split_notes(tokens)
    money, category, payee, day = _money_payee_day(body, entry_type, notes)
    return money, category, payee, day, notes


def _money_payee_day(body: list[str], entry_type: EntryType, notes: str) -> tuple[Money, str, str, int]:
    if not body:
        raise InvalidAmountError("amount is required")
    try:
        day = int(body[-1])
    except ValueError as exc:
        raise InvalidDayOfMonthError("day of month is invalid") from exc
    fake = "/x " + " ".join(body[:-1])
    if notes:
        fake += " -- " + notes
    money, category, payee, _notes = _parse_record(fake, entry_type)
    if not payee:
        raise MissingPayeeError("merchant is required")
    return money, category, payee, day
