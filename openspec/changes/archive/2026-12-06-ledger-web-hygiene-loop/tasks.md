# Tasks

## 1. YEAR Uncategorized share

- [x] 1.1 Make `year-uncategorized-share` activate `openCategory("Uncategorized")`. Verify two 2026 Uncategorized expenses plus Groceries: tapping the percent lists only Uncategorized and stays on YEAR.

## 2. HOME expense category sheet

- [x] 2.1 Mark HOME expense `CategoryShareList` clickable (`home-category-<name>`). Verify Groceries/Transport remain listed and Salary stays under income.
- [x] 2.2 Overlay a month-bounded category sheet (pager 8, row edit) using existing `GET /api/v1/entries` `category` + month dates. Verify November Groceries excludes Transport, October Groceries, and Salary; See more stays on HOME.
- [x] 2.3 From `frontend/`, `pnpm type-check` then `pnpm test`. Verify both succeed.
