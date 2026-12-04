# Tasks

## 1. Domain and Telegram parse

- [x] 1.1 Add `notes: str = ""` on `LedgerEntry` and record commands; verify unit tests record and persist empty notes by default (`ledger-entries`)
- [x] 1.2 Split Telegram remainder on the first `--` token before category matching; verify parser tests: notes after merchant, notes with category, no delimiter, `--` without merchant rejected, later `--` stays in notes (`ledger-entries`)
- [x] 1.3 Include non-empty notes in the Telegram record confirmation; verify formatting tests (`ledger-entries`)

## 2. Persistence

- [x] 2.1 Add SQLite `notes` column (`NOT NULL DEFAULT ''`) and ALTER on existing tables; verify integration test that a pre-notes table reads legacy rows with empty notes (`ledger-entries`)

## 3. HTTP, web, and help

- [x] 3.1 Expose `notes` on HTTP create and list (`EntryCreate` optional, `EntryOut` always); verify HTTP tests for create-with-notes and list payload (`ledger-http-api`)
- [x] 3.2 Add optional Notes on Vue capture and show non-empty notes on list rows (home and longer list); verify frontend tests (`ledger-web`)
- [x] 3.3 Update `/help` and README grammar to `[-- <notes...>]`; verify guidance/readme tests (`telegram-guidance`)

## 4. Integration checks

- [x] 4.1 From `backend/`, run `uv run pytest` and verify the suite passes
- [x] 4.2 From `backend/`, run `uv run ruff check src tests` and `uv run mypy src/income_expense_bot` and verify no errors
- [x] 4.3 From `frontend/`, run `pnpm test` and verify the suite passes

## Workflow follow-up

- Archive the change after review.
