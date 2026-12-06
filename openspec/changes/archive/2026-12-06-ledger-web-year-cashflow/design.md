# Design

## Context

See proposal.md — Why. `GET /api/v1/expense-year` and `ExpenseYearQueryService` skip non-expense rows and drop currencies whose year expense is zero. `YearPage` already second-fetches the previous year when occupancy includes it, and uses that payload only for a year-level expense number. Chart scale is this year’s monthly expense max. Occupied years already come from `GET /api/v1/entry-months` (expense or income).

## Goals / Non-Goals

**Goals:**

- One query pass over the year period: expense stacks plus income/net at year and month.
- Keep the existing HTTP path and response shape; add fields.
- YEAR chart: filled stacks (this year expense), hollow bar (this year income), hollow outline (previous year monthly expense when that fetch runs).
- Summary figures derived on the client from those two payloads.
- Year chevrons follow occupancy of any cashflow (already true in `occupiedYears`); empty YEAR is no currencies because both expense and income are zero.

**Non-Goals:**

- New route or renamed `/cashflow-year` path.
- Chart.js or a third fetch.
- Previous year’s category mix in the stacks.
- Average over occupied months only.

## Decisions

1. **Keep `/api/v1/expense-year`.** Vue and Compose already call it; extra JSON fields are compatible. Alternative: new path — two clients forever.

2. **Query includes `INCOME`.** Same `list_in_period`. Transfers still skipped. Per currency keep the row if `expense_cents + income_cents > 0`. Net = income − expense (can be negative).

3. **Monthly income is a total, not income-by-category.** YEAR category drill stays expense-only. Alternative: income stacks — extra palette and mixes with expense.

4. **YoY overlay = previous year’s `expense_cents` per month.** `priorYearQuery` already exists; map `prior.months[i].expense_cents` onto this year’s column. Draw those outlines only when that currency’s previous-year `expense_cents` is greater than zero (an income-only previous year stays occupiable for chevrons, without dashed bars). Do not fetch income of the previous year for the outline.

5. **Column scale** = max of this year’s monthly expense, this year’s monthly income, and (when present) previous year’s monthly expense, so a taller last year is not clipped.

6. **CSS only.** Stacks stay `flex-col-reverse` fills. Income: absolutely positioned `border` rectangle, `h%` of scale, empty fill. Prior year: second outline, `border-dashed` or thinner stroke so it is distinct from income in black/white. Hit target remains the full month button.

7. **Client summary.** Average = `expense_cents / 12` (integer cents, same rounding as other displays). Peak = month with max `expense_cents`; ties pick the earliest month. Uncategorized % = Uncategorized amount / year expense; omit the percent when year expense is 0. Income/net always shown when the currency group is present.

8. **`data-testid`:** `year-income`, `year-net`, `year-avg`, `year-peak`, `year-uncategorized-share`, `year-month-income-YYYY-MM`, `year-month-prior-YYYY-MM`.

## Risks / Trade-offs

- [Busy columns] → Keep outlines 1px black, no fills; stacks stay the only color.
- [Income-only year vs empty stacks] → `showNoData` is `currencies.length === 0`, not “all expense zero”.
- [Average looks small in a partial year] → Spec requires ÷12; label it as monthly average of the year, not of months with spend.
- [Negative net] → Show minus with existing `formatCents`.

## Migration Plan

Ship API fields then Vue. Old SPA ignoring extra keys still works. Rollback: revert both; no SQLite change.
