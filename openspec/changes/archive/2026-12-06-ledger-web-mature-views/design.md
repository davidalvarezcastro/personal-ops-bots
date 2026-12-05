# Design

## Context

See proposal.md. Home (`/`) holds month summary + list in `max-w-md` Inditex chrome. Year (`/year`) already has stacked CSS bars and category share rows. `GET /api/v1/entries` filters by optional `start`/`end` only. `list_recent` has no category column predicate. Selected month lives in a `ref`, not the URL, so YEAR cannot hand a month to HOME.

## Goals / Non-Goals

**Goals:**

- One query-service change so YEAR can page a category year without loading every 2026 row in the browser.
- HOME month encoded in the URL so YEAR → HOME is a normal navigation.
- Reuse YEAR share-bar markup on HOME expense categories; split income visually.
- Row activation instead of inline Edit/Delete; delete stays on the edit sheet.

**Non-Goals (design):** no new Vue path, no chart library, no SQLite migration.

## Decisions

1. **Home month is `/?month=YYYY-MM`.** `HomePage` reads `route.query.month` (valid `YYYY-MM` or default Madrid current month). Chevrons, picker, and successful create `router.replace({ query: { month } })`. YEAR March uses `router.push({ name: 'home', query: { month: '2026-03' } })` so the phone back control returns to YEAR. Invalid query is ignored (current month).

2. **`GET /api/v1/entries?category=Groceries&start=&end=`.** Optional `category`. When set: must match the expense catalog (case-insensitive lookup like create); list expenses of that exact stored name inside the same `DatePeriod` as today. When omitted, list is unchanged (income + expense). Query service passes `category: str | None` into `list_recent`; SQLAlchemy `type == expense` and `category == name` when present. Unknown name: 400 `InvalidCategoryError` (existing handler). Cursor stays `(occurred_at, id)` within that filter.

3. **Category sheet on YEAR, not a route.** Overlay listing `EntryRow` (same row → edit sheet as home). Page size 8, `See more` with cursor + year bounds + category. Close returns to the chart. Edit/delete from that sheet invalidate `expense-year` and the category list.

4. **YoY is a second `expense-year` fetch** when `occupiedYears` contains `year-1`. Show previous total under/beside the 4xl (`2025 · 20,00 EUR`). No second chart. Empty prior year: omit the line (do not fetch).

5. **HOME category chrome.** Copy YEAR’s category row: swatch + name + amount · share + 1px bar. Expense list under Expense; income list under Income (no swatches required; income is not on the year palette). Net stays `text-4xl`. Same `STACK_FILLS` / Uncategorized gray as YEAR so Groceries is the same color on both screens for a given currency’s category order (expense catalog order on home, year payload order on YEAR — accept they can differ if year omits unused cats).

6. **Row hit target.** `EntryRow` is a `button`/`li` with `cursor-pointer`; remove underline Edit/Delete. `EditSheet` gains a Delete control that raises the existing confirm modal (or confirm inside the sheet). FABs unchanged.

## Risks / Trade-offs

- **[Category filter in repository vs in-memory]** → Filter in SQL so a year of Groceries pages correctly; in-memory would break cursor semantics.
- **[Query month vs provide/inject]** → URL wins for back-stack and refresh; `replace` avoids a history entry per chevron.
- **[YoY extra HTTP]** → One extra GET only when the previous year is occupied; cheaper than a new compare endpoint.

## Migration Plan

1. Repository + query + HTTP tests for `category`.
2. HOME URL + summary split + row/sheet.
3. YEAR column navigation, category sheet, YoY line.
4. `pnpm type-check` then Vitest; backend pytest.

Existing databases unchanged.

## Open Questions

- None.
