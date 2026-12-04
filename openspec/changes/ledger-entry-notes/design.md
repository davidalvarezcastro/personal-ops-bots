# Design

## Context

See `proposal.md` for motivation. Today `_parse_record` takes remaining tokens after amount/currency, `split_category_and_payee` consumes a catalog prefix, and the rest is `payee`. `LedgerEntry` and SQLite have no notes column. HTTP `EntryCreate`/`EntryOut` omit notes. Vue `CaptureSheet` has amount, currency, payee, category; `EntryRow` shows payee and category only. PATCH and `EditSheet` stay category-only (proposal assumption).

## Goals / Non-Goals

**Goals:**

- Persist optional `notes` on the domain entity and SQLite without wiping the Pi DB.
- Split Telegram remainder on the first whitespace-separated `--` token before category matching.
- Thread `notes` through record commands, HTTP create/list, Vue capture and list rows.

**Non-Goals:**

- Structured line items, notes search, notes in `/balance`, Alembic, PATCH/edit of notes.

## Decisions

### 1. Field name `notes`, empty string when absent

Store `notes: str` default `""` (trim on write). JSON always includes `"notes"` so Vue need not treat missing as a third state. Null in SQLite is avoided: `NOT NULL DEFAULT ''`.

**Alternative:** `description` or `memo`. Rejected: `notes` matches the operator's "list of items" use and stays short.

### 2. Split `--` in the Telegram parser, not in category matching

After currency is consumed, find the first remaining token equal to `--`. Left of it goes to `split_category_and_payee`; right joined with spaces is notes. No `--` → notes `""`. `--` with empty left → existing `MissingPayeeError`. `--` is not a currency or category token.

**Alternative:** quoted merchant. Rejected in explore (phone typing). **Alternative:** split inside `split_category_and_payee`. Rejected: that helper owns catalog matching only.

### 3. SQLite ALTER like currency

Add `notes` `String` `nullable=False` `server_default=""`. In `create_schema`, after `create_all`, if `PRAGMA table_info` lacks `notes`, `ALTER TABLE ledger_entries ADD COLUMN notes VARCHAR NOT NULL DEFAULT ''`. Legacy rows read as empty notes.

### 4. CQRS plumbing

`RecordExpenseCommand` / `RecordIncomeCommand` grow `notes: str = ""`. Handlers pass it into `LedgerEntry.record_*`. Queries need no grouping change. List/read models return the field as stored.

HTTP: `EntryCreate.notes: str | None = None`; `EntryOut.notes: str`. Create confirmation from Telegram `format_record_confirmation` appends notes when non-empty (e.g. ` — Panetone y Trenza`).

Vue: optional Notes input on `CaptureSheet`; `api.ts` posts `notes`; `LedgerEntry` type includes `notes`; `EntryRow` shows notes under payee when `notes` is non-empty. `EntriesPage` reuses the same row.

## Risks / Trade-offs

- [Merchant names containing a standalone `--`] → Rare; documented as delimiter. Mitigation: token must be exactly `--`, so `foo--bar` stays in payee.
- [Pi SQLite without column] → Same ALTER-on-startup pattern as currency; integration test on a pre-notes table.
- [Long notes in dense list rows] → Show as secondary text; no truncation spec (CSS wrap is enough).

## Migration Plan

1. Domain field + commands + parser split; unit tests for `--`.
2. ORM column + ALTER; integration on a table created without `notes`.
3. HTTP schemas/tests; Vue capture, types, `EntryRow`; help/README.
