# Proposal

## Why

HOME and YEAR already hold the ledger, but they do not talk to each other and they do not present the same month equally well: the year chart cannot open a month, category totals on home are a flat mix of income and expense, and rows crowd the phone with Edit/Delete. The operator needs a denser, more readable pair of screens on the same two destinations.

## What Changes

- HOME month summary keeps the large net, then income and expense as two blocks. Expense categories use the same share bars and percentages as YEAR. Income categories stay a separate list under income.
- YEAR month columns are activatable: choosing a month opens HOME for that `YYYY-MM` (including empty months, which still show `No hay datos`).
- YEAR category rows are activatable: choosing a category opens a sheet of that year’s expenses in that category, newest first, with the same pager as home.
- Listed rows open the edit sheet on the row itself. Delete lives on that sheet (existing confirm). Amount, date, payee, notes, and category stay visible without Edit/Delete links.
- When the previous calendar year has expenses, YEAR shows that year’s expense total next to the current total so year-over-year is visible without a second chart.
- HTTP list accepts an optional expense category together with a date period so the YEAR category sheet does not download the whole year client-side.

**Assumed:** still `HOME` | `YEAR` only; Inditex black/white; CSS stacks (no chart library); stacked YEAR chart remains expense-only; YoY is a number, not a second series; home month is addressable as `/?month=YYYY-MM` so YEAR → HOME is bookmarkable and the back control returns to YEAR; copy stays the current English chrome plus `No hay datos`.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `ledger-web`: home summary composition; row opens edit; year columns and categories navigate; YoY figure
- `ledger-http-api`: list may filter by expense category inside a period

## Impact

`MonthSummary.vue`, `EntryRow.vue`, `EditSheet.vue`, `HomePage.vue` (query `month`), `YearPage.vue`, `router.ts`. `LedgerEntryListQueryService` + `list_recent` optional category. `GET /api/v1/entries?category=&start=&end=`. Tests: HTTP list filter, home summary, year navigation, `pnpm type-check`.
