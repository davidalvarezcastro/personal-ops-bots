from __future__ import annotations

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from income_expense_bot.application.commands import (
    ChangeEntryCategoryCommand,
    CreateRecurringRuleCommand,
    DeleteLedgerEntryCommand,
    DeleteRecurringRuleCommand,
    RecordExpenseCommand,
    RecordIncomeCommand,
    UpdateRecurringRuleCommand,
)
from income_expense_bot.application.handler.change_entry_category import ChangeEntryCategoryHandler
from income_expense_bot.application.handler.create_recurring_rule import CreateRecurringRuleHandler
from income_expense_bot.application.handler.delete_ledger_entry import DeleteLedgerEntryHandler
from income_expense_bot.application.handler.delete_recurring_rule import DeleteRecurringRuleHandler
from income_expense_bot.application.handler.record_expense import RecordExpenseHandler
from income_expense_bot.application.handler.record_income import RecordIncomeHandler
from income_expense_bot.application.handler.update_recurring_rule import UpdateRecurringRuleHandler
from income_expense_bot.application.query.balance import LedgerBalanceQueryService
from income_expense_bot.application.query.entries import LedgerEntryListQueryService, OccupiedMonthsQueryService
from income_expense_bot.application.query.expense_year import ExpenseYearQueryService, parse_calendar_year
from income_expense_bot.application.query.period import (
    calendar_today,
    parse_iso_date,
    require_past_or_today_occurrence,
    resolve_period,
)
from income_expense_bot.config import Config
from income_expense_bot.domain.exception.ledger import (
    DuplicateRecurringRuleError,
    EntryNotFoundError,
    InvalidAmountError,
    InvalidCategoryError,
    InvalidCurrencyError,
    InvalidCursorError,
    InvalidDateFormatError,
    InvalidDateRangeError,
    InvalidDayOfMonthError,
    MissingPayeeError,
    RecurringRuleNotFoundError,
)
from income_expense_bot.domain.model.category import UNCATEGORIZED, catalog_for
from income_expense_bot.domain.model.currency import currency_or_default
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.money import Money
from income_expense_bot.infrastructure.database import (
    create_engine_from_config,
    create_schema,
    create_session_factory,
)
from income_expense_bot.infrastructure.read_model.balance_read_model import SqlBalanceReadModel
from income_expense_bot.infrastructure.unity_of_work import SqlAlchemyUnitOfWork
from income_expense_bot.interfaces.http.schemas import (
    BalanceOut,
    EntryCreate,
    EntryOut,
    EntryPageOut,
    EntryPatch,
    ExpenseYearOut,
    OccupiedMonthsOut,
    RecurringCreate,
    RecurringOut,
    RecurringPatch,
    balance_to_out,
    entry_to_out,
    expense_year_to_out,
    recurring_to_out,
)


def _cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "http://localhost:5173")
    return [part.strip() for part in raw.split(",") if part.strip()]


def _static_dir() -> Path | None:
    root = Path(os.getenv("LEDGER_STATIC_DIR", "/app/static"))
    if (root / "index.html").is_file():
        return root
    return None


def _madrid_today() -> datetime:
    return datetime.now(ZoneInfo("Europe/Madrid"))


def create_app(config: Config | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        settings = config or Config.from_env()
        engine = create_engine_from_config(settings)
        await create_schema(engine)
        app.state.config = settings
        app.state.engine = engine
        app.state.session_factory = create_session_factory(engine)
        yield
        await engine.dispose()

    application = FastAPI(title="income-expense ledger", lifespan=lifespan)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=_cors_origins(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.exception_handler(EntryNotFoundError)
    async def _not_found(_request: Request, exc: EntryNotFoundError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=404)

    @application.exception_handler(RecurringRuleNotFoundError)
    async def _rule_not_found(_request: Request, exc: RecurringRuleNotFoundError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=404)

    @application.exception_handler(DuplicateRecurringRuleError)
    async def _duplicate_rule(_request: Request, exc: DuplicateRecurringRuleError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    @application.exception_handler(InvalidDayOfMonthError)
    async def _bad_day(_request: Request, exc: InvalidDayOfMonthError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    @application.exception_handler(InvalidCategoryError)
    async def _bad_category(_request: Request, exc: InvalidCategoryError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    @application.exception_handler(MissingPayeeError)
    async def _missing_payee(_request: Request, exc: MissingPayeeError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    @application.exception_handler(InvalidDateRangeError)
    async def _bad_range(_request: Request, exc: InvalidDateRangeError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    @application.exception_handler(InvalidDateFormatError)
    async def _bad_date(_request: Request, exc: InvalidDateFormatError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    @application.exception_handler(InvalidCursorError)
    async def _bad_cursor(_request: Request, exc: InvalidCursorError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    @application.exception_handler(InvalidAmountError)
    async def _bad_amount(_request: Request, exc: InvalidAmountError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=422)

    @application.exception_handler(InvalidCurrencyError)
    async def _bad_currency(_request: Request, exc: InvalidCurrencyError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    def _uow(request: Request) -> SqlAlchemyUnitOfWork:
        return SqlAlchemyUnitOfWork(request.app.state.session_factory)

    def _balance_service(request: Request) -> LedgerBalanceQueryService:
        return LedgerBalanceQueryService(
            SqlBalanceReadModel(request.app.state.session_factory),
            today_provider=lambda: _madrid_today().date(),
        )

    @application.get("/api/v1/balance", response_model=BalanceOut)
    async def get_balance(
        request: Request,
        start: str | None = None,
        end: str | None = None,
    ) -> BalanceOut:
        start_date = parse_iso_date(start) if start else None
        end_date = parse_iso_date(end) if end else None
        result = await _balance_service(request).get(start_date, end_date)
        return balance_to_out(result)

    @application.get("/api/v1/entries", response_model=EntryPageOut)
    async def list_entries(
        request: Request,
        limit: int | None = Query(default=None),
        cursor: str | None = None,
        start: str | None = None,
        end: str | None = None,
        category: str | None = None,
        payee: str | None = None,
    ) -> EntryPageOut:
        start_date = parse_iso_date(start) if start else None
        end_date = parse_iso_date(end) if end else None
        period = None
        if start_date is not None or end_date is not None:
            period = resolve_period(start_date, end_date, today=_madrid_today().date())
        uow = _uow(request)
        async with uow as unit:
            page = await LedgerEntryListQueryService(unit.entries).get(
                limit=limit, cursor=cursor, period=period, category=category, payee=payee
            )
        return EntryPageOut(
            items=[entry_to_out(item) for item in page.items],
            next_cursor=page.next_cursor,
        )

    @application.get("/api/v1/expense-year", response_model=ExpenseYearOut)
    async def get_expense_year(request: Request, year: str = Query(...)) -> ExpenseYearOut:
        parsed = parse_calendar_year(year)
        uow = _uow(request)
        async with uow as unit:
            result = await ExpenseYearQueryService(unit.entries).get(parsed)
        return expense_year_to_out(result)

    @application.get("/api/v1/entry-months", response_model=OccupiedMonthsOut)
    async def list_entry_months(request: Request) -> OccupiedMonthsOut:
        uow = _uow(request)
        async with uow as unit:
            months = await OccupiedMonthsQueryService(unit.entries).get()
        return OccupiedMonthsOut(months=list(months))

    @application.post("/api/v1/entries", response_model=EntryOut, status_code=201)
    async def create_entry(request: Request, body: EntryCreate) -> EntryOut:
        currency = currency_or_default(body.currency)
        money = Money.parse(body.amount, currency=currency)
        entry_type = EntryType(body.type)
        raw_category = body.category.strip() if body.category else UNCATEGORIZED
        lookup = {name.casefold(): name for name in catalog_for(entry_type)}
        category = lookup.get(raw_category.casefold())
        if category is None:
            raise InvalidCategoryError(f"category is not allowed for {entry_type}: {raw_category}")
        occurred_instant = None
        if body.occurred_at is not None:
            occurred_instant = require_past_or_today_occurrence(body.occurred_at, today=calendar_today())
        uow = _uow(request)
        if body.type == "expense":
            await RecordExpenseHandler(uow).handle(
                RecordExpenseCommand(
                    amount_cents=money.cents,
                    payee=body.payee,
                    category=category,
                    currency=money.currency,
                    notes=(body.notes or "").strip(),
                    occurred_at=occurred_instant,
                )
            )
        else:
            await RecordIncomeHandler(uow).handle(
                RecordIncomeCommand(
                    amount_cents=money.cents,
                    payee=body.payee,
                    category=category,
                    currency=money.currency,
                    notes=(body.notes or "").strip(),
                    occurred_at=occurred_instant,
                )
            )
        async with uow as unit:
            page = await LedgerEntryListQueryService(unit.entries).get(limit=1)
        return entry_to_out(page.items[0])

    @application.patch("/api/v1/entries/{entry_id}", response_model=EntryOut)
    async def patch_entry(request: Request, entry_id: str, body: EntryPatch) -> EntryOut:
        uow = _uow(request)
        await ChangeEntryCategoryHandler(uow).handle(
            ChangeEntryCategoryCommand(
                entry_id=entry_id,
                category=body.category if "category" in body.model_fields_set else None,
                payee=body.payee if "payee" in body.model_fields_set else None,
                notes=body.notes if "notes" in body.model_fields_set else None,
            )
        )
        async with uow as unit:
            entry = await unit.entries.get(entry_id)
        if entry is None:
            raise EntryNotFoundError(f"entry not found: {entry_id}")
        return entry_to_out(entry)

    @application.delete("/api/v1/entries/{entry_id}", status_code=204)
    async def delete_entry(request: Request, entry_id: str) -> None:
        await DeleteLedgerEntryHandler(_uow(request)).handle(DeleteLedgerEntryCommand(entry_id=entry_id))

    def _rule_money_and_category(
        *,
        entry_type: EntryType,
        amount: str,
        currency: str | None,
        category: str | None,
    ) -> tuple[Money, str]:
        money = Money.parse(amount, currency=currency_or_default(currency))
        raw_category = category.strip() if category else UNCATEGORIZED
        lookup = {name.casefold(): name for name in catalog_for(entry_type)}
        canonical = lookup.get(raw_category.casefold())
        if canonical is None:
            raise InvalidCategoryError(f"category is not allowed for {entry_type}: {raw_category}")
        return money, canonical

    @application.get("/api/v1/recurring", response_model=list[RecurringOut])
    async def list_recurring(request: Request) -> list[RecurringOut]:
        uow = _uow(request)
        async with uow as unit:
            rules = await unit.rules.list_all()
        return [recurring_to_out(rule) for rule in rules]

    @application.post("/api/v1/recurring", response_model=RecurringOut, status_code=201)
    async def create_recurring(request: Request, body: RecurringCreate) -> RecurringOut:
        entry_type = EntryType(body.type)
        money, category = _rule_money_and_category(
            entry_type=entry_type,
            amount=body.amount,
            currency=body.currency,
            category=body.category,
        )
        rule = await CreateRecurringRuleHandler(_uow(request)).handle(
            CreateRecurringRuleCommand(
                entry_type=entry_type,
                amount_cents=money.cents,
                currency=money.currency,
                payee=body.payee,
                category=category,
                day_of_month=body.day_of_month,
                notes=(body.notes or "").strip(),
                enabled=body.enabled,
            )
        )
        return recurring_to_out(rule)

    @application.patch("/api/v1/recurring/{rule_id}", response_model=RecurringOut)
    async def patch_recurring(request: Request, rule_id: str, body: RecurringPatch) -> RecurringOut:
        uow = _uow(request)
        async with uow as unit:
            current = await unit.rules.get(rule_id)
        if current is None:
            raise RecurringRuleNotFoundError(f"rule not found: {rule_id}")
        amount_cents = None
        currency = body.currency if "currency" in body.model_fields_set else None
        if "amount" in body.model_fields_set and body.amount is not None:
            money = Money.parse(body.amount, currency=currency_or_default(currency or current.currency))
            amount_cents = money.cents
            currency = money.currency
        await UpdateRecurringRuleHandler(uow).handle(
            UpdateRecurringRuleCommand(
                rule_id=rule_id,
                amount_cents=amount_cents,
                currency=currency,
                payee=body.payee if "payee" in body.model_fields_set else None,
                category=body.category if "category" in body.model_fields_set else None,
                notes=body.notes if "notes" in body.model_fields_set else None,
                day_of_month=body.day_of_month if "day_of_month" in body.model_fields_set else None,
                enabled=body.enabled if "enabled" in body.model_fields_set else None,
            )
        )
        async with uow as unit:
            updated = await unit.rules.get(rule_id)
        if updated is None:
            raise RecurringRuleNotFoundError(f"rule not found: {rule_id}")
        return recurring_to_out(updated)

    @application.delete("/api/v1/recurring/{rule_id}", status_code=204)
    async def delete_recurring(request: Request, rule_id: str) -> None:
        await DeleteRecurringRuleHandler(_uow(request)).handle(DeleteRecurringRuleCommand(rule_id=rule_id))

    @application.get("/api/v1/categories")
    async def list_categories(type: str = Query(..., alias="type")) -> dict[str, Any]:
        try:
            entry_type = EntryType(type)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="type must be expense or income") from exc
        return {"type": entry_type.value, "categories": list(catalog_for(entry_type))}

    static_root = _static_dir()
    if static_root is not None:
        assets = static_root / "assets"
        if assets.is_dir():
            application.mount("/assets", StaticFiles(directory=assets), name="spa-assets")

        @application.get("/")
        async def spa_index() -> FileResponse:
            return FileResponse(static_root / "index.html")

        @application.get("/{full_path:path}")
        async def spa_fallback(full_path: str) -> FileResponse:
            if full_path == "api" or full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="not found")
            candidate = static_root / full_path
            if candidate.is_file() and candidate.resolve().is_relative_to(static_root.resolve()):
                return FileResponse(candidate)
            return FileResponse(static_root / "index.html")

    return application


app = create_app()
