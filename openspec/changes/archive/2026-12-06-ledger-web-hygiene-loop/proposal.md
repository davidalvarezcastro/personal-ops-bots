# Proposal

## Why

YEAR already reports Uncategorized share, and HOME already lists expense categories with shares, but neither control opens the rows so the operator can recategorize. Hygiene is diagnosed, not operated.

## What Changes

- Activating the YEAR Uncategorized percent (the figure under the year expense total) opens the same year category sheet as activating Uncategorized in the category list.
- Activating an expense category on HOME opens a sheet of that category’s expenses in the visible month (newest first, page size 8, row edit/delete). Income category rows stay display-only.

**Assumed:** reuse the YEAR overlay sheet pattern on HOME (not a new route, not `?category=` in the URL). Existing `GET /api/v1/entries` with `category` and the month or year bounds. Closing the sheet leaves the operator on HOME or YEAR. No merchant search.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `ledger-web`: YEAR Uncategorized share opens the Uncategorized sheet; HOME expense category rows open that month’s expenses

## Impact

`YearPage.vue` Uncategorized figure; `MonthSummary.vue` / `HomePage.vue` clickable expense shares and a month-scoped category sheet. Tests for Uncategorized % → sheet and HOME Groceries → November-only Groceries. `pnpm type-check`.
