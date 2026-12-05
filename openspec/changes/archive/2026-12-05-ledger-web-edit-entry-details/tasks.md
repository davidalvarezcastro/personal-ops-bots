# Tasks

## 1. Domain and persistence

- [x] 1.1 Add `updated_at` on `LedgerEntry`; set it equal to `occurred_at` on `record_expense` / `record_income`.
- [x] 1.2 Mutate category, payee, and notes without assigning `occurred_at`; bump `updated_at` to now on success; reject blank payee and invalid category.
- [x] 1.3 ORM column + `_ensure_updated_at_column` ALTER and backfill `updated_at = occurred_at`.
- [x] 1.4 Tests: occurrence frozen on edit; October occurrence still October after December notes change; empty payee rejected; `updated_at` moves.

## 2. Application and HTTP

- [x] 2.1 Command/handler accepts optional payee and notes (omitted = unchanged).
- [x] 2.2 `EntryOut` includes `updated_at`; `EntryPatch` optional `payee` and `notes`.
- [x] 2.3 PATCH applies overlay; occurrence unchanged; list period still filters `occurred_at`.
- [x] 2.4 HTTP tests: patch payee/notes; October row listed in October after December patch; blank payee 4xx.

## 3. Web

- [x] 3.1 Types/api: `updated_at` on `Entry`; PATCH body may include payee and notes.
- [x] 3.2 `EditSheet`: merchant and notes fields; save sends category, payee, notes; optional `UPDATED …` line when Madrid day differs from occurrence.
- [x] 3.3 `EntryRow` (or equivalent): occurrence date `15 OCT 2026` in muted uppercase tracking; `Europe/Madrid`; no `split().map(Number)` into `Date.UTC`.
- [x] 3.4 Vitest: edit payee/notes stays in October; row shows occurrence date.
- [x] 3.5 From `frontend/`, `pnpm type-check` then `pnpm test` (all perms if Vitest DNS fails).

## 4. Verify

- [x] 4.1 `cd backend && uv run pytest` for domain/HTTP/persistence covering this change.
- [x] 4.2 Do not treat Vitest alone as a Docker `pnpm build` stand-in.
