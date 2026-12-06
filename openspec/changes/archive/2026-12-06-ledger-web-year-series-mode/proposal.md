# Proposal

## Why

YEAR always overlays expense stacks, a hollow income bar, and last year’s expense outline. Salary months dwarf grocery stacks, so reading either series is hard. HOME already shows both series clearly; the selector belongs on YEAR.

## What Changes

- YEAR gains a three-way selector: expense, income, or both (overlay). Default is both, matching today’s overlay (stacks, hollow income, previous-year expense outline when that year has expense).
- Expense mode shows stacked monthly expense and previous-year expense outlines when those apply. This year’s income bars MUST be hidden. Column scale MUST follow expense (and previous-year expense), not income.
- Income mode shows monthly income as bars. Expense stacks, expense legend, and previous-year expense outlines MUST be hidden. Column scale MUST follow this year’s monthly income.
- Both keeps the overlay on one shared scale: peak of this year’s monthly expense, this year’s monthly income, and previous-year monthly expense when that outline is shown, so the two series are comparable by height. Do not clip income to the expense peak.
- In both mode, pointing at a month’s expense stack MUST show that month’s expense amount; pointing at that month’s income bar MUST show that month’s income amount.
- Both and expense summaries stay as today. Income mode shows the year income total and MUST hide net, expense hero, Uncategorized share, expense average, expense peak, previous-year expense, and expense category rows.
- Month columns, year nav, and HOME MUST NOT change with the selector. No API change.

**Assumed:** selector is session UI on YEAR (not a URL query). Switching year keeps the chosen mode. No income category stacks (monthly income is already a total). No income category sheet.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `ledger-web`: YEAR series selector (expense / income / both); both uses a shared proportional scale; hover names the pointed series

## Impact

`YearPage.vue` selector, conditional chart layers, column peak, and summary figures. Tests for each mode. `pnpm type-check`. HOME unchanged.
