# Design

## Context

Home is `/` only: month chevrons, summary, list, FABs. Balance HTTP already totals a `start`–`end` period by category but has no monthly series. Occupied months exist (`GET /api/v1/entry-months`). Vue has no chart library. Chrome is black/white uppercase tracking. A previous `/entries` route was removed so list paging stayed on home.

## Goals

- Two-screen ledger: month home and year insights.
- Default year = Madrid current year; chart expense-by-category over 12 months; summary under the chart for that year.
- Same occupancy rule as month chevrons: disable adjacent year with no expenses.
- One HTTP round-trip for the year series.

## Decisions

1. **Nav is `HOME` | `YEAR`, not a menu.** Two destinations. A hamburger or overflow hides YEAR. A third FAB fights capture. Shared strip above month/year chrome: `text-[11px] uppercase tracking-[0.25em]`, current page `text-black`, other `text-black/45 cursor-pointer`. `router-link` to `/` and `/year`. FABs only on `HomePage`.

2. **Route `/year`.** Bookmarkable; SPA fallback already returns `index.html` for non-API paths. Add an explicit GET `/year` case in tests. Keep “no `/entries` list route”.

3. **Year as the range.** Insights are a calendar year (`YYYY-01-01` … `YYYY-12-31`, Madrid). Chevrons ±1 year; year label opens a native year control (`input type="number"` min/max or `type="month"` truncated to year — prefer a hidden number/`<input type="number">` with four digits, or reuse occupied years as a select). Occupied years = unique `YYYY` from `fetchEntryMonths()`.

4. **GET `/api/v1/expense-year?year=2026`.** Query service (read, no commands): load expense rows in that `DatePeriod`, bucket by Madrid `YYYY-MM` and category, emit 12 months always. Invalid `year` (not four digits / out of range) 400. Empty year: 200 with zeros and empty category lists — SPA still shows `No hay datos` when year `expense_cents` is 0 for every currency (or no currencies). Prefer omit empty currency groups; if none, SPA `No hay datos`.

5. **Chart without a library.** Horizontal axis 12 months (J F M …). Vertical stacked bars: category slices as `div` heights `%` of the year’s max monthly total (not of year total, so a quiet month stays short). Chrome stays black/white; stacks use a fixed 10-color palette in catalog order (not repeating gray opacities) so categories stay distinct on a phone. `Uncategorized` is always gray (`#B0B0B0`) and does not take a palette slot. Track behind each month, current Madrid month marked, native `title` on hover. Legend chips match the stacks. No Chart.js.

6. **Summary block.** Period line `2026` (or `JAN–DEC 2026`). Per currency: total expense (large), then category rows `Name  12,50 EUR  ·  40%` of that currency’s year expense. Same `formatCents`.

7. **Type-check.** Year parsing via slices/`Number(...)`, not `split("-").map(Number)` into `Date.UTC`. `pnpm type-check` in tasks.

## Risks / Trade-offs

- **[12× balance vs one year endpoint]** → One query; avoids 12 HTTP calls and timezone bugs stitching months.
- **[Color categories vs gray stacks]** → Home stays black/white; YEAR chart uses a categorical palette so stacks read without counting legend squares.
- **[Bar click → that month on home]** → Skip; YEAR is summary, HOME already has a month picker.

## Migration Plan

1. Query + HTTP + tests.
2. Strip + `/year` page + chart + summary; reuse months index.
3. `pnpm type-check` and Vitest.

Existing DBs unchanged (`occurred_at` only).

## Open Questions

- None. Year is the range; expenses only.
