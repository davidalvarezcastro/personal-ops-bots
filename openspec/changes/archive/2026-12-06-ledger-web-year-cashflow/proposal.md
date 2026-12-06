# Proposal

## Why

YEAR already answers “what did I spend, by category?” It does not answer whether the year saved money, whether this year’s months ran hotter than last year, how expensive a typical month is, or how much of the ledger is still Uncategorized.

## What Changes

- The year HTTP payload includes income and net (year and per month) as well as expense stacks. Same `GET /api/v1/expense-year` path; extra fields. A year with income and no expense is a cashflow year, not `No hay datos`.
- YEAR chart keeps category stacks for this year’s expense. Each month also shows last year’s expense as a hollow outline when the previous year is occupied (second fetch of the same endpoint).
- Under the large expense figure: year income, year net, monthly average (year expense ÷ 12), the peak expense month, Uncategorized share of year expense when that category has spend, and the existing previous-year expense total when present.

**Assumed:** still `HOME` | `YEAR`; Inditex black/white; CSS only (no chart library). Stacks stay this year’s expense. Hollow outlines are previous-year **expense totals** per month, not last year’s category mix. Average divides by twelve calendar months. Net is income minus expense in that currency. Uncategorized % uses year expense, omitted when that amount is zero.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `ledger-http-api`: year history includes income and net; currencies with only income still appear
- `ledger-web`: YEAR chart outlines last year; summary shows cashflow, average, peak month, Uncategorized share

## Impact

`ExpenseYearQueryService` and HTTP `ExpenseYearOut` monthly buckets. `YearPage.vue` chart + summary. Tests for salary-only year, March vs last March outline, average/peak/Uncategorized. `pnpm type-check`.
