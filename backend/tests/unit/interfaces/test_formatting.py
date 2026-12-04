from income_expense_bot.interfaces.telegram.formatting import format_record_confirmation


def test_confirmation_omits_empty_notes() -> None:
    text = format_record_confirmation(
        kind="Expense",
        amount_cents=1250,
        payee="Mercadona",
        category="Groceries",
    )
    assert text == "Expense recorded: 12,50 EUR at Mercadona (Groceries)"


def test_confirmation_appends_notes() -> None:
    text = format_record_confirmation(
        kind="Expense",
        amount_cents=4580,
        payee="Mercadillo Navidad",
        category="Groceries",
        notes="Panetone y Trenza",
    )
    assert text.endswith(" — Panetone y Trenza")
    assert "Mercadillo Navidad" in text
