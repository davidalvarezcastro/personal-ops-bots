# Proposal

## Why

The ledger SPA is usable but looks like a generic Tailwind sketch (stone cards, toy-colored round FABs) and fights the operator on a phone: Edit/Delete show an arrow cursor, a second “See more” opens a list where those actions do nothing, and the add buttons cover the last rows. The operator wants a clean, minimal, easy-to-use home in the same visual language as inditex.com (black on white, generous space, obvious controls).

## What Changes

- Restyle home (summary, list, sheets, add buttons) to a black/white, low-chrome layout: no stone palette, no heavy card shadows, no pink/green toy FABs. System sans, uppercase labels where they help scan, pointer cursor on every control.
- Keep add expense/income as two fixed controls at the bottom center; restyle them to match that language. Leave enough list padding so rows (including Edit/Delete) are never under those controls.
- Home MUST expose a single “load older entries” control (the bottom pager). Remove the header “See more” that routes to `/entries`.
- **BREAKING (routes/tests):** drop the `/entries` page. Every listed row on home, including rows loaded via the pager, MUST open edit and delete.
- No HTTP API, Telegram, or Compose changes.

**Confirmed:** frontend-only; Inditex as visual reference (not logos or licensed fonts); one home view; bottom pager stays; FABs stay bottom-center.

**Assumed:** system UI font stack is enough (no ABC Monument Grotesk); `/entries` can go away because nothing else depends on it besides the header link.

## Capabilities

### New Capabilities

- None

### Modified Capabilities

- `ledger-web`: home chrome, visual language, single pager, edit/delete on every visible row

## Impact

- Vue pages under `frontend/src/features/ledger/` (`HomePage`, `EntryRow`, `CaptureSheet`, `EditSheet`, `MonthSummary`), `App.vue` / `styles.css`, `router.ts`
- Remove `EntriesPage.vue` and `/entries`
- Frontend tests (`HomePage.spec.ts`, `router.spec.ts`)
- No Python, no ledger HTTP contract
