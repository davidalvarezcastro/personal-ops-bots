# Tasks

## 1. Year expense query and HTTP

- [x] 1.1 Add a read-side service that, for a Madrid calendar year, returns 12 monthly expense buckets by category per currency (income and transfers omitted).
- [x] 1.2 `GET /api/v1/expense-year?year=YYYY` JSON; 400 on invalid year; empty year is a 200 with no currency groups or zero totals.
- [x] 1.3 Tests: March+April mix; invalid year; months with no expense still present.

## 2. Web chrome and year view

- [x] 2.1 Router `/year`; shared `HOME`/`YEAR` strip on home and year; FABs only on home; SPA GET `/year` still HTML.
- [x] 2.2 Year page: default Madrid current year; chevrons from occupied years (`entry-months`); year pick; `No hay datos` when no expenses.
- [x] 2.3 CSS stacked monthly bars + legend; summary under chart (range, total, categories, %).
- [x] 2.4 Types/api client for the year payload; no `split().map(Number)` into `Date.UTC`.
- [x] 2.5 Vitest: open YEAR, default year, empty year, strip active state; `pnpm type-check` then `pnpm test`.

## 3. Verify

- [x] 3.1 `cd backend && uv run pytest` for the year endpoint and SPA `/year`.
