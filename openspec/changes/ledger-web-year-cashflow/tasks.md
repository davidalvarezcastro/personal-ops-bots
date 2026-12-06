# Tasks

## 1. Year HTTP cashflow

- [x] 1.1 Extend `MonthExpenseBucket` and `CurrencyExpenseYear` with `income_cents` and `net_cents`; include `INCOME` in `ExpenseYearQueryService`; keep a currency when expense or income is non-zero. Verify a Salary-only 2026 year returns EUR income, zero expense, matching net, and June income.
- [x] 1.2 Map the new fields on HTTP `ExpenseYearOut`. Verify `GET /api/v1/expense-year?year=2026` with 1500 expense and 180000 income returns net 178500; year `26` still 400.

## 2. YEAR chart and summary

- [x] 2.1 Add the same fields to Vue `MonthExpenseBucket` / `CurrencyExpenseYear`. Scale columns by max of this-year monthly expense, this-year monthly income, and prior-year monthly expense. Verify `pnpm type-check` from `frontend/`.
- [x] 2.2 Render this-year monthly income as a hollow bar (`year-month-income-YYYY-MM`) and prior-year monthly expense as a dashed outline (`year-month-prior-YYYY-MM`) when the existing prior fetch ran. Verify March 2026 stack plus 2025 outline; Salary-only June is not `No hay datos`.
- [x] 2.3 Under the 4xl expense: income, net, average (`expense_cents / 12`), peak month, Uncategorized percent when that category has spend; keep prior-year expense total. Verify YearPage cases: 180000 / 178500; 400 March + 200 April → avg 50 and March peak; 250 Uncategorized of 1000 → 25%; income-only year enables previous chevron.

## 3. Suites

- [x] 3.1 From `frontend/`, `pnpm type-check` then `pnpm test`. Verify both succeed.
- [x] 3.2 `cd backend && uv run pytest`. Verify the suite passes.
