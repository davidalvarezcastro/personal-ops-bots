# Tasks

## 1. List by payee

- [x] 1.1 Add optional payee contains to `list_recent`, the in-memory fake, and `LedgerEntryListQueryService`. Escape `%`/`_` ; treat blank as omitted. Verify `mercadona` matches Mercadona, omits Lidl, ignores notes `Mercadona`, and pages with the same filter.
- [x] 1.2 Pass `payee` on `GET /api/v1/entries`. Verify HTTP tests for case-insensitive contains, notes not searched, whitespace omitted, unbounded months, cursor stays on match. `GET /find` still returns SPA HTML.

## 2. FIND view

- [x] 2.1 Add `FIND` to `LedgerNav` (`/find`, `nav-find`) and `FindPage`: payee field, submit-only search, `fetchEntries` with `payee` and no dates, pager 8, home-style edit/delete, no FABs. Empty FIND MUST NOT call unbounded list. Verify Mercadona March 2025 + October 2026 vs Lidl; empty query lists nothing; See more; edit payee stays on the October row.
- [x] 2.2 From `frontend/`, `pnpm type-check` then `pnpm test`. Verify both succeed.
