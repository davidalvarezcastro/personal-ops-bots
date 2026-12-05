# Tasks

## 1. List expenses by category

- [x] 1.1 Add optional expense `category` to `list_recent` and `LedgerEntryListQueryService.get`; unknown names never reach SQL. Verify unit tests: Groceries in 2026 excludes Transport, 2025 Groceries, and Salary.
- [x] 1.2 `GET /api/v1/entries` accepts `category` with period; 400 on an unknown name; omit `category` keeps mixed types. Verify HTTP tests for the three spec scenarios.

## 2. Home summary, URL, and rows

- [x] 2.1 Drive selected month from `/?month=YYYY-MM` (`replace` on chevron/picker/create). Verify home opens November when the query is `2026-11` and defaults to the current Madrid month when the query is missing or invalid.
- [x] 2.2 Split MonthSummary: net 4xl; expense categories with share bars/%; income categories only under income. Verify Groceries/Transport/Salary layout in HomePage tests.
- [x] 2.3 Row activation opens EditSheet; remove inline Edit/Delete; Delete from the sheet uses the existing confirm. Verify recategorize, delete, and pager-row edit still pass.

## 3. Year navigation, category sheet, YoY

- [x] 3.1 Year month columns `router.push` home with that `month` (empty months included). Verify March column → November/March home; empty February → `No hay datos`.
- [x] 3.2 Year category rows open a sheet listing `GET /api/v1/entries` with that category and the year bounds, pager 8, row edit. Verify Groceries-only list and See more stays on YEAR.
- [x] 3.3 When the previous occupied year exists, fetch `expense-year` for it and show its expense total by the current 4xl. Verify 2025+2026 shows 2025; expenses only in 2026 omit the line.
- [x] 3.4 From `frontend/`, `pnpm type-check` then `pnpm test`. Verify both succeed.

## 4. Backend suite

- [x] 4.1 `cd backend && uv run pytest` for list filter and SPA routes. Verify the suite passes.
