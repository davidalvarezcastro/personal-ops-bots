# Proposal

## Why

HOME lists the newest eight rows of one month, and YEAR drills by expense category. Neither answers “how much at Mercadona?” across months. Payee is what the operator recognizes; there is no way to find those rows except paging the right month.

## What Changes

- HTTP list MAY filter by payee substring (case-insensitive contains), unbounded in time unless `start`/`end` are also sent. Cursor continuation MUST keep that filter. Empty or whitespace-only payee MUST be treated as omitted (unfiltered list).
- The SPA chrome adds a `FIND` destination. FIND shows a payee search field; after a non-empty query it lists matching expense and income rows newest first, page size 8, with the same row edit/delete as home. Empty query MUST NOT dump the unbounded ledger.
- GET `/find` MUST serve the SPA document.

**Assumed:** contains match on payee only (not notes); income and expense both; no category combo on FIND; no ranking/top-merchants view; no Telegram `/list`.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `ledger-http-api`: list entries by payee contains; SPA document for `/find`
- `ledger-web`: FIND destination with payee search, pager 8, row edit

## Impact

`LedgerEntryListQueryService` / `list_recent`, `GET /api/v1/entries` query param, Vue `FindPage` + nav + router, HTTP SPA fallback. Tests: Mercadona vs Mercado, FIND empty vs query, pager, type-check.
