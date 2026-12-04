# Proposal

## Why

Telegram capture treats everything after amount, optional currency, and optional category as the merchant. The operator also needs a free-text notes field (items in the basket, what was bought) without stuffing it into the payee. The web capture form and entry list must expose the same field.

## What Changes

- Optional **notes** on expense and income (free text; often a list of items). Payee/source stays the merchant or source only.
- Telegram grammar: `/expense <amount> [<currency>] [<category>] <merchant...> [-- <notes...>]` (same for `/income` with source). The delimiter is a whitespace-separated `--` token. Without `--`, all remaining text is still the merchant (backward compatible).
- HTTP create and list include optional `notes`. Omitted or blank notes store empty. Existing rows without the column read as empty notes.
- Web capture form adds an optional Notes field. Home and longer lists show notes when present.
- `/help` and README show the `--` delimiter.

**Confirmed:** delimiter `--`; notes optional; web insert + list display; same field for expense and income.

**Assumed:** field name `notes` (not a structured line-item list). First `--` token splits merchant from notes; later `--` stays in notes. Edit sheet stays category-only (no notes PATCH). Telegram record confirmation includes notes when non-empty. Notes are not used in balance totals.

## Capabilities

### New Capabilities

- None

### Modified Capabilities

- `ledger-entries`: optional notes after `--`; payee no longer swallows that text
- `ledger-http-api`: create/list expose `notes`
- `ledger-web`: capture field and list display
- `telegram-guidance`: help grammar includes `[-- <notes...>]`

## Impact

- Domain `LedgerEntry`, record commands, Telegram parser, confirmation text
- SQLite `ledger_entries.notes` plus existing-DB ALTER (same pattern as `currency`)
- HTTP schemas, Vue `CaptureSheet` / `EntryRow` / types
- README and `/help`
