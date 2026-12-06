# Design

## Context

See proposal.md — Why. `GET /api/v1/entries` already accepts expense `category` plus `start`/`end`. YEAR already opens that list in an overlay (`openCategory`) with pager 8 and `EntryRow` → `EditSheet`. HOME `CategoryShareList` is not `clickable`. The YEAR Uncategorized percent is a `<p data-testid="year-uncategorized-share">`, not a control.

## Goals / Non-Goals

**Goals:**

- YEAR Uncategorized share calls the same `openCategory("Uncategorized")` as the category row.
- HOME expense shares use the same overlay pattern with the visible month’s bounds.
- Income rows on HOME stay text.

**Non-Goals:**

- New HTTP fields or routes.
- Merchant search.
- Category in the HOME URL.
- Income-category sheets.

## Decisions

1. **Reuse YEAR’s sheet, not a filtered home list.** The month list stays mixed-type; the sheet is the recategorize workspace. Closing restores home. Alternative: replace the list in place — loses income context while fixing Groceries.

2. **Same fetch:** `fetchEntries(null, 8, start, end, category)` with `monthBounds(selectedMonth)` on HOME and `yearBounds` on YEAR.

3. **`CategoryShareList`:** `clickable` on HOME. Optional `testid-prefix` defaulting to `year-category-` so HOME can use `home-category-` without colliding YEAR tests.

4. **Uncategorized share** is a `button` that calls `openCategory("Uncategorized")`. It is omitted when there is no Uncategorized spend (unchanged).

5. **Edit/delete in the HOME sheet** uses HOME’s existing `EditSheet` / confirm delete and invalidates `entries` + `balance` + `entry-months`.

## Risks / Trade-offs

- [Duplicated sheet markup YEAR vs HOME] → Accept copy for this change; extract only if a third caller appears.
- [HOME sheet vs FABs] → Sheet is `fixed` full-width like YEAR; FABs sit under it.

## Migration Plan

SPA-only. No SQLite or API version change.
