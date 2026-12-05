# Proposal

## Why

Home can recategorize a row but cannot fix merchant or notes. Operators delete and re-enter, which stamps a new occurrence and can move the row into the current month. A correction in December of an October expense must stay in October.

## What Changes

- The edit sheet (and HTTP PATCH) can update **payee/merchant** and **notes** as well as category. Empty notes remain allowed. Empty payee is rejected.
- **Occurrence time (`occurred_at`) MUST NOT change on edit.** Month lists, month occupancy, balance for a month, and sort order keep using occurrence, not the edit clock.
- Persist **`updated_at`**. On create it equals occurrence. On any successful field change it becomes “now” (UTC). The edit sheet MAY show that modification time in Madrid. Existing rows get `updated_at = occurred_at` on migrate.
- Each listed row on home MUST show the **occurrence calendar date** (day, month, year) in the same sparse black-on-white uppercase chrome as the rest of home.

**Assumed:** the phrase “se modificó en octubre” means the row **stays in October**; the modification stamp is December when the operator edits in December. Date on the row is occurrence (`5 DEC 2026` style), not `updated_at`.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `ledger-entries`: payee and notes are editable; occurrence is immutable on edit; `updated_at` records last change.
- `ledger-http-api`: PATCH may include payee and notes; list payload includes `updated_at`; occurrence unchanged.
- `ledger-web`: edit form includes merchant and notes; list shows occurrence date.

## Impact

- Domain `LedgerEntry` + SQLite `updated_at` (ALTER like `notes`).
- Command/handler beyond category-only; HTTP `EntryPatch` / `EntryOut`; Vue `EditSheet`, `EntryRow`, `api.ts`.
- Tests: domain (occurred_at frozen, updated_at bumps, empty payee); HTTP PATCH; Vitest date on row + edit notes/payee; `pnpm type-check`.
