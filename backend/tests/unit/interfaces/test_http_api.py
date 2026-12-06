import asyncio
from calendar import monthrange
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from income_expense_bot.application.handler.post_due_recurring import PostDueRecurringHandler
from income_expense_bot.config import Config
from income_expense_bot.domain.model.entry_type import EntryType
from income_expense_bot.domain.model.ledger_entry import LedgerEntry
from income_expense_bot.domain.model.money import Money
from income_expense_bot.domain.model.recurring_rule import RecurringRule
from income_expense_bot.infrastructure.unity_of_work import SqlAlchemyUnitOfWork
from income_expense_bot.interfaces.http.app import create_app


def _client(tmp_path: Path) -> TestClient:
    config = Config(
        telegram_bot_token="test-token",
        telegram_allowed_user_ids=frozenset({1}),
        ledger_sqlite_path=str(tmp_path / "ledger.sqlite"),
    )
    return TestClient(create_app(config))


def _seed_expense(client: TestClient, *, payee: str, occurred_at: datetime, notes: str = "") -> None:
    async def _run() -> None:
        uow = SqlAlchemyUnitOfWork(client.app.state.session_factory)
        async with uow as unit:
            await unit.entries.add(
                LedgerEntry.record_expense(
                    money=Money(cents=100),
                    payee=payee,
                    category="Groceries",
                    notes=notes,
                    occurred_at=occurred_at,
                )
            )
            await unit.commit()

    asyncio.run(_run())


def test_balance_current_month_without_credentials(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        response = client.get("/api/v1/balance")
    assert response.status_code == 200
    payload = response.json()
    today = datetime.now(ZoneInfo("Europe/Madrid")).date()
    last = monthrange(today.year, today.month)[1]
    assert payload["start"] == today.replace(day=1).isoformat()
    assert payload["end"] == today.replace(day=last).isoformat()
    assert payload["currencies"] == [
        {
            "currency": "EUR",
            "income_cents": 0,
            "expense_cents": 0,
            "net_cents": 0,
            "expense_by_category": [],
            "income_by_category": [],
        }
    ]


def test_balance_invalid_range(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        response = client.get("/api/v1/balance", params={"start": "2026-11-15", "end": "2026-11-01"})
    assert response.status_code == 400


def test_list_entries_default_page_and_cursor(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        for index in range(12):
            created = client.post(
                "/api/v1/entries",
                json={
                    "type": "expense",
                    "amount": f"{index + 1}",
                    "payee": f"Shop {index}",
                    "category": "Groceries",
                },
            )
            assert created.status_code == 201
        first = client.get("/api/v1/entries")
        assert first.status_code == 200
        body = first.json()
        assert len(body["items"]) == 8
        assert body["next_cursor"]
        second = client.get("/api/v1/entries", params={"cursor": body["next_cursor"]})
        second_body = second.json()
        first_ids = {item["id"] for item in body["items"]}
        second_ids = {item["id"] for item in second_body["items"]}
        assert first_ids.isdisjoint(second_ids)
        assert len(second_body["items"]) == 4
        assert second_body["next_cursor"] is None


def test_list_last_page_omits_cursor(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        for index in range(3):
            client.post(
                "/api/v1/entries",
                json={"type": "expense", "amount": "1", "payee": f"Shop {index}", "category": "Groceries"},
            )
        payload = client.get("/api/v1/entries").json()
        assert len(payload["items"]) == 3
        assert payload["next_cursor"] is None


def test_list_entries_period_excludes_other_months(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        _seed_expense(client, payee="Nov", occurred_at=datetime(2026, 11, 15, 12, tzinfo=madrid))
        _seed_expense(client, payee="Dec", occurred_at=datetime(2026, 12, 2, 12, tzinfo=madrid))
        listed = client.get("/api/v1/entries", params={"start": "2026-11-01", "end": "2026-11-30"})
    assert listed.status_code == 200
    payees = [item["payee"] for item in listed.json()["items"]]
    assert payees == ["Nov"]


def test_list_entries_invalid_range(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        response = client.get("/api/v1/entries", params={"start": "2026-11-15", "end": "2026-11-01"})
    assert response.status_code == 400


def test_list_entries_category_year_excludes_others(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        _seed_expense(client, payee="G26", occurred_at=datetime(2026, 3, 10, 12, tzinfo=madrid))

        async def _extra() -> None:
            uow = SqlAlchemyUnitOfWork(client.app.state.session_factory)
            async with uow as unit:
                await unit.entries.add(
                    LedgerEntry.record_expense(
                        money=Money(cents=100),
                        payee="T26",
                        category="Transport",
                        occurred_at=datetime(2026, 4, 10, 12, tzinfo=madrid),
                    )
                )
                await unit.entries.add(
                    LedgerEntry.record_expense(
                        money=Money(cents=100),
                        payee="G25",
                        category="Groceries",
                        occurred_at=datetime(2025, 3, 10, 12, tzinfo=madrid),
                    )
                )
                await unit.entries.add(
                    LedgerEntry.record_income(
                        money=Money(cents=180000),
                        payee="Job",
                        category="Salary",
                        occurred_at=datetime(2026, 3, 10, 12, tzinfo=madrid),
                    )
                )
                await unit.commit()

        asyncio.run(_extra())
        listed = client.get(
            "/api/v1/entries",
            params={"category": "Groceries", "start": "2026-01-01", "end": "2026-12-31"},
        )
    assert listed.status_code == 200
    payees = [item["payee"] for item in listed.json()["items"]]
    assert payees == ["G26"]


def test_list_entries_unknown_category(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        response = client.get("/api/v1/entries", params={"category": "NotACatalog"})
    assert response.status_code == 400


def test_list_entries_without_category_keeps_income(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        _seed_expense(client, payee="Shop", occurred_at=datetime(2026, 11, 10, 12, tzinfo=madrid))

        async def _income() -> None:
            uow = SqlAlchemyUnitOfWork(client.app.state.session_factory)
            async with uow as unit:
                await unit.entries.add(
                    LedgerEntry.record_income(
                        money=Money(cents=180000),
                        payee="Job",
                        category="Salary",
                        occurred_at=datetime(2026, 11, 10, 12, tzinfo=madrid),
                    )
                )
                await unit.commit()

        asyncio.run(_income())
        listed = client.get("/api/v1/entries", params={"start": "2026-11-01", "end": "2026-11-30"})
    assert listed.status_code == 200
    payees = {item["payee"] for item in listed.json()["items"]}
    assert payees == {"Shop", "Job"}


def test_list_entries_payee_contains_ignores_case(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        _seed_expense(client, payee="Mercadona", occurred_at=datetime(2026, 10, 10, 12, tzinfo=madrid))
        _seed_expense(client, payee="Lidl", occurred_at=datetime(2026, 10, 11, 12, tzinfo=madrid))
        listed = client.get("/api/v1/entries", params={"payee": "mercadona"})
    assert listed.status_code == 200
    assert [item["payee"] for item in listed.json()["items"]] == ["Mercadona"]


def test_list_entries_payee_does_not_search_notes(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        _seed_expense(
            client,
            payee="Lidl",
            notes="Mercadona",
            occurred_at=datetime(2026, 10, 11, 12, tzinfo=madrid),
        )
        listed = client.get("/api/v1/entries", params={"payee": "Mercadona"})
    assert listed.status_code == 200
    assert listed.json()["items"] == []


def test_list_entries_whitespace_payee_is_omitted(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        _seed_expense(client, payee="Shop", occurred_at=datetime(2026, 11, 10, 12, tzinfo=madrid))

        async def _income() -> None:
            uow = SqlAlchemyUnitOfWork(client.app.state.session_factory)
            async with uow as unit:
                await unit.entries.add(
                    LedgerEntry.record_income(
                        money=Money(cents=180000),
                        payee="Job",
                        category="Salary",
                        occurred_at=datetime(2026, 11, 10, 12, tzinfo=madrid),
                    )
                )
                await unit.commit()

        asyncio.run(_income())
        listed = client.get("/api/v1/entries", params={"payee": "   "})
    assert listed.status_code == 200
    assert {item["payee"] for item in listed.json()["items"]} == {"Shop", "Job"}


def test_list_entries_payee_spans_months(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        _seed_expense(client, payee="Mercadona", occurred_at=datetime(2026, 10, 10, 12, tzinfo=madrid))
        _seed_expense(client, payee="Mercadona", occurred_at=datetime(2025, 3, 10, 12, tzinfo=madrid))
        listed = client.get("/api/v1/entries", params={"payee": "Mercadona"})
    assert listed.status_code == 200
    assert {item["payee"] for item in listed.json()["items"]} == {"Mercadona"}
    assert len(listed.json()["items"]) == 2


def test_list_entries_cursor_stays_on_payee(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        for index in range(12):
            _seed_expense(
                client,
                payee="Mercadona",
                occurred_at=datetime(2026, 3, 1, 12, tzinfo=madrid).replace(day=min(index + 1, 28)),
            )
        _seed_expense(client, payee="Lidl", occurred_at=datetime(2025, 1, 15, 12, tzinfo=madrid))
        first = client.get("/api/v1/entries", params={"payee": "Mercadona", "limit": 8})
        body = first.json()
        second = client.get(
            "/api/v1/entries",
            params={"payee": "Mercadona", "cursor": body["next_cursor"], "limit": 8},
        )
    assert all(item["payee"] == "Mercadona" for item in body["items"])
    assert all(item["payee"] == "Mercadona" for item in second.json()["items"])
    assert "Lidl" not in {item["payee"] for item in body["items"] + second.json()["items"]}


def test_list_entries_cursor_stays_in_november(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        for index in range(12):
            _seed_expense(
                client,
                payee=f"Nov {index}",
                occurred_at=datetime(2026, 11, 1, 12, tzinfo=madrid).replace(day=min(index + 1, 28)),
            )
        _seed_expense(client, payee="Oct", occurred_at=datetime(2026, 10, 15, 12, tzinfo=madrid))
        first = client.get(
            "/api/v1/entries",
            params={"start": "2026-11-01", "end": "2026-11-30", "limit": 8},
        )
        body = first.json()
        second = client.get(
            "/api/v1/entries",
            params={
                "start": "2026-11-01",
                "end": "2026-11-30",
                "cursor": body["next_cursor"],
            },
        )
    second_body = second.json()
    payees = [item["payee"] for item in body["items"] + second_body["items"]]
    assert all(name.startswith("Nov") for name in payees)
    assert "Oct" not in payees


def test_entry_months_occupied_only(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        _seed_expense(client, payee="Oct", occurred_at=datetime(2026, 10, 5, 12, tzinfo=madrid))
        _seed_expense(client, payee="Dec", occurred_at=datetime(2026, 12, 5, 12, tzinfo=madrid))
        response = client.get("/api/v1/entry-months")
    assert response.status_code == 200
    assert response.json()["months"] == ["2026-12", "2026-10"]


def test_categories_by_type(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        expense = client.get("/api/v1/categories", params={"type": "expense"})
        income = client.get("/api/v1/categories", params={"type": "income"})
    assert "Groceries" in expense.json()["categories"]
    assert "Salary" in income.json()["categories"]
    assert "Groceries" not in income.json()["categories"]


def test_post_expense_and_reject_empty_payee(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        ok = client.post(
            "/api/v1/entries",
            json={"type": "expense", "amount": "12,50", "payee": "Mercadona", "category": "Groceries"},
        )
        assert ok.status_code == 201
        assert ok.json()["amount_cents"] == 1250
        assert ok.json()["currency"] == "EUR"
        assert ok.json()["payee"] == "Mercadona"
        assert ok.json()["notes"] == ""
        assert ok.json()["category"] == "Groceries"
        bad = client.post(
            "/api/v1/entries",
            json={"type": "expense", "amount": "10", "payee": "  ", "category": "Groceries"},
        )
        assert bad.status_code == 400


def test_patch_and_delete_entry(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        created = client.post(
            "/api/v1/entries",
            json={"type": "expense", "amount": "5,00", "payee": "Shop", "category": "Uncategorized"},
        )
        entry_id = created.json()["id"]
        amount = created.json()["amount_cents"]
        patched = client.patch(f"/api/v1/entries/{entry_id}", json={"category": "Transport"})
        assert patched.status_code == 200
        assert patched.json()["category"] == "Transport"
        assert patched.json()["amount_cents"] == amount
        missing = client.patch("/api/v1/entries/not-there", json={"category": "Transport"})
        assert missing.status_code == 404
        deleted = client.delete(f"/api/v1/entries/{entry_id}")
        assert deleted.status_code == 204
        balance = client.get("/api/v1/balance").json()
        assert balance["currencies"][0]["expense_cents"] == 0
        gone = client.delete(f"/api/v1/entries/{entry_id}")
        assert gone.status_code == 404


def test_create_usd_and_split_balance(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        eur = client.post(
            "/api/v1/entries",
            json={"type": "expense", "amount": "10,00", "payee": "Shop", "category": "Groceries"},
        )
        usd = client.post(
            "/api/v1/entries",
            json={
                "type": "expense",
                "amount": "5,00",
                "payee": "Cafe",
                "category": "Food & Drinks",
                "currency": "USD",
            },
        )
        rejected = client.post(
            "/api/v1/entries",
            json={"type": "expense", "amount": "1", "payee": "Shop", "category": "Groceries", "currency": "INR"},
        )
        assert eur.status_code == 201
        assert eur.json()["currency"] == "EUR"
        assert usd.status_code == 201
        assert usd.json()["currency"] == "USD"
        assert usd.json()["amount_cents"] == 500
        assert rejected.status_code == 400
        rmb = client.post(
            "/api/v1/entries",
            json={
                "type": "expense",
                "amount": "12,50",
                "payee": "Shop",
                "category": "Shopping",
                "currency": "RMB",
            },
        )
        assert rmb.status_code == 201
        assert rmb.json()["currency"] == "CNY"
        assert rmb.json()["amount_cents"] == 1250
        payload = client.get("/api/v1/balance").json()
    by_code = {group["currency"]: group for group in payload["currencies"]}
    assert by_code["EUR"]["expense_cents"] == 1000
    assert by_code["USD"]["expense_cents"] == 500


def test_create_yen_and_yuan_symbol_currency(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        yen = client.post(
            "/api/v1/entries",
            json={
                "type": "expense",
                "amount": "65",
                "payee": "Konbini",
                "category": "Groceries",
                "currency": "JP¥",
            },
        )
        yuan = client.post(
            "/api/v1/entries",
            json={
                "type": "expense",
                "amount": "12,50",
                "payee": "Shop",
                "category": "Shopping",
                "currency": "¥",
            },
        )
        assert yen.status_code == 201
        assert yen.json()["currency"] == "JPY"
        assert yen.json()["amount_cents"] == 65
        assert yuan.status_code == 201
        assert yuan.json()["currency"] == "CNY"
        assert yuan.json()["amount_cents"] == 1250


def test_create_and_list_notes(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        created = client.post(
            "/api/v1/entries",
            json={
                "type": "expense",
                "amount": "45.8",
                "payee": "Mercadillo Navidad",
                "category": "Groceries",
                "notes": "Panetone y Trenza",
            },
        )
        assert created.status_code == 201
        assert created.json()["payee"] == "Mercadillo Navidad"
        assert created.json()["notes"] == "Panetone y Trenza"
        listed = client.get("/api/v1/entries").json()["items"]
        assert listed[0]["notes"] == "Panetone y Trenza"
        assert listed[0]["payee"] == "Mercadillo Navidad"
        assert listed[0]["updated_at"]
        assert listed[0]["occurred_at"]
        assert listed[0]["created_at"]
        assert listed[0]["created_at"] == listed[0]["occurred_at"]


def test_create_occurred_at_lists_in_october(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    monkeypatch.setattr(
        "income_expense_bot.application.query.period.calendar_today",
        lambda: datetime(2026, 12, 6, 12, tzinfo=madrid).date(),
    )
    with _client(tmp_path) as client:
        created = client.post(
            "/api/v1/entries",
            json={
                "type": "expense",
                "amount": "12,50",
                "payee": "Mercadona",
                "category": "Groceries",
                "occurred_at": "2026-10-15",
            },
        )
        future = client.post(
            "/api/v1/entries",
            json={
                "type": "expense",
                "amount": "1",
                "payee": "Shop",
                "category": "Groceries",
                "occurred_at": "2026-12-07",
            },
        )
        invalid = client.post(
            "/api/v1/entries",
            json={
                "type": "expense",
                "amount": "1",
                "payee": "Shop",
                "category": "Groceries",
                "occurred_at": "15-10-2026",
            },
        )
        assert created.status_code == 201
        body = created.json()
        assert body["created_at"]
        assert body["occurred_at"] != body["created_at"]
        october = client.get("/api/v1/entries", params={"start": "2026-10-01", "end": "2026-10-31"}).json()["items"]
        december = client.get("/api/v1/entries", params={"start": "2026-12-01", "end": "2026-12-31"}).json()["items"]
        assert october[0]["payee"] == "Mercadona"
        assert december == []
        assert future.status_code == 400
        assert invalid.status_code == 422


def test_patch_payee_notes_keeps_october_occurrence(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    occurred = datetime(2026, 10, 15, 12, tzinfo=madrid)
    with _client(tmp_path) as client:
        _seed_expense(client, payee="Mercadona", occurred_at=occurred)
        listed = client.get("/api/v1/entries", params={"start": "2026-10-01", "end": "2026-10-31"}).json()["items"]
        entry_id = listed[0]["id"]
        occurred_at = listed[0]["occurred_at"]
        created_at = listed[0]["created_at"]
        patched = client.patch(
            f"/api/v1/entries/{entry_id}",
            json={"payee": "Mercadillo Navidad", "notes": "Panetone y Trenza"},
        )
        assert patched.status_code == 200
        assert patched.json()["payee"] == "Mercadillo Navidad"
        assert patched.json()["notes"] == "Panetone y Trenza"
        assert patched.json()["occurred_at"] == occurred_at
        assert patched.json()["created_at"] == created_at
        assert patched.json()["updated_at"] != occurred_at
        october = client.get("/api/v1/entries", params={"start": "2026-10-01", "end": "2026-10-31"}).json()["items"]
        december = client.get("/api/v1/entries", params={"start": "2026-12-01", "end": "2026-12-31"}).json()["items"]
        assert october[0]["id"] == entry_id
        assert december == []
        blank = client.patch(f"/api/v1/entries/{entry_id}", json={"payee": "  "})
        assert blank.status_code == 400


def test_expense_year_history(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:
        _seed_expense(client, payee="Mar", occurred_at=datetime(2026, 3, 10, 12, tzinfo=madrid))
        _seed_expense(client, payee="Apr", occurred_at=datetime(2026, 4, 2, 12, tzinfo=madrid))
        ok = client.get("/api/v1/expense-year", params={"year": "2026"})
        bad = client.get("/api/v1/expense-year", params={"year": "26"})
    assert ok.status_code == 200
    body = ok.json()
    assert body["year"] == 2026
    assert body["start"] == "2026-01-01"
    assert body["end"] == "2026-12-31"
    months = body["currencies"][0]["months"]
    assert len(months) == 12
    by_month = {row["month"]: row for row in months}
    assert by_month["2026-03"]["expense_cents"] == 100
    assert by_month["2026-04"]["expense_cents"] == 100
    assert by_month["2026-01"]["expense_cents"] == 0
    assert by_month["2026-01"]["income_cents"] == 0
    assert bad.status_code == 400


def test_expense_year_includes_income_and_net(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:

        async def _seed() -> None:
            uow = SqlAlchemyUnitOfWork(client.app.state.session_factory)
            async with uow as unit:
                await unit.entries.add(
                    LedgerEntry.record_expense(
                        money=Money(cents=1500),
                        payee="Shop",
                        category="Groceries",
                        occurred_at=datetime(2026, 3, 10, 12, tzinfo=madrid),
                    )
                )
                await unit.entries.add(
                    LedgerEntry.record_income(
                        money=Money(cents=180000),
                        payee="Job",
                        category="Salary",
                        occurred_at=datetime(2026, 6, 15, 12, tzinfo=madrid),
                    )
                )
                await unit.commit()

        asyncio.run(_seed())
        ok = client.get("/api/v1/expense-year", params={"year": "2026"})
        bad = client.get("/api/v1/expense-year", params={"year": "26"})
    assert ok.status_code == 200
    eur = ok.json()["currencies"][0]
    assert eur["expense_cents"] == 1500
    assert eur["income_cents"] == 180000
    assert eur["net_cents"] == 178500
    assert bad.status_code == 400


def test_expense_year_income_only(tmp_path: Path) -> None:
    madrid = ZoneInfo("Europe/Madrid")
    with _client(tmp_path) as client:

        async def _seed() -> None:
            uow = SqlAlchemyUnitOfWork(client.app.state.session_factory)
            async with uow as unit:
                await unit.entries.add(
                    LedgerEntry.record_income(
                        money=Money(cents=180000),
                        payee="Job",
                        category="Salary",
                        occurred_at=datetime(2026, 6, 15, 12, tzinfo=madrid),
                    )
                )
                await unit.commit()

        asyncio.run(_seed())
        ok = client.get("/api/v1/expense-year", params={"year": "2026"})
    assert ok.status_code == 200
    eur = ok.json()["currencies"][0]
    assert eur["expense_cents"] == 0
    assert eur["income_cents"] == 180000
    assert eur["net_cents"] == 180000
    by_month = {row["month"]: row for row in eur["months"]}
    assert by_month["2026-06"]["income_cents"] == 180000
    assert by_month["2026-06"]["expense_cents"] == 0


def test_spa_html_does_not_shadow_api(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    dist = tmp_path / "static"
    dist.mkdir()
    (dist / "index.html").write_text("<html>ledger spa</html>", encoding="utf-8")
    monkeypatch.setenv("LEDGER_STATIC_DIR", str(dist))
    with _client(tmp_path) as client:
        home = client.get("/")
        entries = client.get("/entries")
        year = client.get("/year")
        find = client.get("/find")
        auto = client.get("/auto")
        api = client.get("/api/v1/balance")
    assert home.status_code == 200
    assert "text/html" in home.headers["content-type"]
    assert "ledger spa" in home.text
    assert entries.status_code == 200
    assert "text/html" in entries.headers["content-type"]
    assert "ledger spa" in entries.text
    assert year.status_code == 200
    assert "text/html" in year.headers["content-type"]
    assert "ledger spa" in year.text
    assert find.status_code == 200
    assert "text/html" in find.headers["content-type"]
    assert "ledger spa" in find.text
    assert auto.status_code == 200
    assert "text/html" in auto.headers["content-type"]
    assert "ledger spa" in auto.text
    assert api.status_code == 200
    assert api.headers["content-type"].startswith("application/json")
    assert "currencies" in api.json()


def test_recurring_http_crud_and_source_rule_id(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(
        "income_expense_bot.application.handler.create_recurring_rule.calendar_today",
        lambda: __import__("datetime").date(2026, 12, 6),
    )
    monkeypatch.setattr(
        "income_expense_bot.application.handler.update_recurring_rule.calendar_today",
        lambda: __import__("datetime").date(2026, 12, 6),
    )
    with _client(tmp_path) as client:
        created = client.post(
            "/api/v1/recurring",
            json={
                "type": "expense",
                "amount": "45",
                "payee": "Gym",
                "category": "Subscriptions",
                "day_of_month": 1,
            },
        )
        assert created.status_code == 201
        rule = created.json()
        assert rule["payee"] == "Gym"
        assert rule["created_on"] == "2026-12-06"
        assert rule["next_due"] == "2027-01-01"
        listed = client.get("/api/v1/recurring")
        assert listed.status_code == 200
        assert listed.json()[0]["next_due"] == "2027-01-01"
        dup = client.post(
            "/api/v1/recurring",
            json={"type": "expense", "amount": "45", "payee": "Gym", "day_of_month": 1},
        )
        assert dup.status_code == 400
        paused = client.patch(f"/api/v1/recurring/{rule['id']}", json={"enabled": False})
        assert paused.status_code == 200
        assert paused.json()["enabled"] is False

        async def _seed_due() -> str:
            uow = SqlAlchemyUnitOfWork(client.app.state.session_factory)
            due = RecurringRule.create(
                entry_type=EntryType.EXPENSE,
                money=Money(cents=900),
                payee="Netflix",
                category="Subscriptions",
                day_of_month=6,
                today=date(2026, 12, 6),
            )
            async with uow as unit:
                await unit.rules.add(due)
                await unit.commit()
            return due.id

        netflix_id = asyncio.run(_seed_due())
        assert client.patch(f"/api/v1/recurring/{netflix_id}", json={"enabled": False}).json()["enabled"] is False

        async def _tick() -> None:
            uow = SqlAlchemyUnitOfWork(client.app.state.session_factory)
            await PostDueRecurringHandler(uow, today_provider=lambda: date(2026, 12, 6)).handle()

        asyncio.run(_tick())
        assert "Netflix" not in [item["payee"] for item in client.get("/api/v1/entries").json()["items"]]

        missing = client.patch("/api/v1/recurring/missing", json={"enabled": False})
        assert missing.status_code == 404
        today_rule = client.post(
            "/api/v1/recurring",
            json={
                "type": "expense",
                "amount": "9",
                "payee": "Coffee",
                "category": "Food & Drinks",
                "day_of_month": 6,
            },
        )
        assert today_rule.status_code == 201
        entries = client.get("/api/v1/entries").json()["items"]
        coffee = next(item for item in entries if item["payee"] == "Coffee")
        assert coffee["source_rule_id"] == today_rule.json()["id"]
        nomina = client.post(
            "/api/v1/recurring",
            json={
                "type": "income",
                "amount": "1800",
                "payee": "Nomina",
                "category": "Salary",
                "day_of_month": 6,
            },
        )
        assert nomina.status_code == 201
        eur = next(row for row in client.get("/api/v1/balance").json()["currencies"] if row["currency"] == "EUR")
        assert eur["income_cents"] == 180000
        manual = client.post(
            "/api/v1/entries",
            json={"type": "expense", "amount": "12,50", "payee": "Mercadona", "category": "Groceries"},
        )
        assert manual.json()["source_rule_id"] is None
        deleted = client.delete(f"/api/v1/recurring/{today_rule.json()['id']}")
        assert deleted.status_code == 204
        still = client.get("/api/v1/entries").json()["items"]
        assert any(item["payee"] == "Coffee" for item in still)


def test_http_app_does_not_start_recurring_ticker(tmp_path: Path) -> None:
    with _client(tmp_path) as client:
        assert getattr(client.app.state, "recurring_task", None) is None

