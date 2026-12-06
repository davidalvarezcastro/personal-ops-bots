# Design

## Context

See proposal.md for why. `YearPage` always draws expense stacks, a hollow income rectangle, and a dashed prior-year expense outline. `columnPeak` is max of this-year monthly expense, this-year monthly income, and prior monthly expense, so salary months crush stacks. `GET /api/v1/expense-year` already returns monthly `income_cents` and `expense_cents`. HOME is unchanged.

## Goals / Non-Goals

**Goals:**
- Three-mode chart and summary in `YearPage` without new HTTP
- Shared proportional column scale in both; single-series scale in expense/income
- Native titles on expense stack vs income bar in both

**Non-Goals:**
- HOME selector
- Income category stacks or income sheet
- Persisting the mode in the URL or localStorage
- Prior-year income outline

## Decisions

1. **Local `ref<'both' | 'expense' | 'income'>` default `'both'` in `YearPage`.** Survives year changes because the page stays mounted. Alternative: `?series=` — rejected (spec: not a URL).

2. **Segmented control, three uppercase labels matching chrome (`Expense` / `Both` / `Income`).** `data-testid` `year-series-expense`, `year-series-both`, `year-series-income`. Same weight as HOME/YEAR/FIND.

3. **Layers by mode.** Both: stacks + hollow income + prior expense outline. Expense: stacks + prior outline. Income: filled black bar from `income_cents` (reuse `year-month-income-YYYY-MM`); no stacks, no legend, no prior outline.

4. **`columnPeak` follows mode.** Both: max of this-year monthly expense, this-year monthly income, and prior monthly expense (min 1) so heights are proportional. Expense: max of this-year monthly expense and prior monthly expense. Income: max of this-year monthly income. Do not clip income to the expense peak in both.

5. **Hover titles in both.** Expense stack `z-20` with `title` of that month’s expense. Income bar `pointer-events-auto` (not `none`) with `title` of that month’s income. Stack sits above the income box so overlap prefers expense. The month button still opens home. Alternative: a custom tooltip — rejected; native `title` matches the existing month chrome.

6. **Summary follows mode.** Both: today’s figures. Expense: hide `year-income` and `year-net`. Income: hero `year-income` as the large total; hide expense hero, uncategorized share, avg, peak, prior, and `year-categories`.

## Risks / Trade-offs

- [Income-only year in expense mode] → Empty stacks, 0 expense hero; currency group still shown.
- [Mode forgotten after leaving HOME] → Accept remount default `both`; no persistence this change.

## Migration Plan

SPA-only. Rollback is revert. Existing YEAR tests remain valid for default both, except column scale: salary no longer sets the peak when expense exists.

## Open Questions

None.
