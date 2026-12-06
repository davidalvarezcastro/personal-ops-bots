# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

The product version lives in `VERSION`. Python, the Vue app, Compose image tags,
and the GitHub Release use that same number.

## [Unreleased]

## [1.3.0] - 2026-12-06

### Added

- Monthly recurring expense and income rules that post ordinary ledger rows on a Madrid day 1–28 (same payee and day is one charge).
- AUTO: list, create, edit, pause, resume, and delete rules, with created and next-due days. Capture FABs stay off AUTO.
- AUTO badge on HOME and FIND for auto-posted rows; YEAR is unchanged.
- Telegram `/recurring` (list, add, edit, on, off, del). Due posts are silent on Telegram and run in the bot process.

### Fixed

- AUTO edit amount stays in euros, not minor units.
- A failed due tick does not stop later hourly retries.

## [1.2.0] - 2026-12-06

### Added

- HOME and YEAR as one product: month columns open that month on home; year and home expense categories open a recategorize sheet.
- YEAR cashflow: monthly income overlay, last-year expense outlines, income/net, average, peak month, and Uncategorized share of year expense.
- FIND: payee contains search across months (page size 8), with the same edit/delete as home.
- YEAR Expense / Both / Income selector. Both uses one proportional scale; hovering a stack or income bar names that series.

### Changed

- Empty home and year copy is English `No data`.

## [1.1.0] - 2026-12-06

### Added

- Year insights: HOME/YEAR strip, stacked expense-by-category chart, and a range summary.
- Web capture date so an expense can land on a past Madrid day; month lists follow `occurred_at`.
- `created_at` on entries (Telegram still records it equal to occurrence).

### Changed

- After a web create, home stays on the occurrence month instead of jumping to today.

## [1.0.0] - 2026-12-05

First tagged release of the income/expense bot and ledger web, as running on the home Pi.

### Added

- Telegram ledger: `/expense`, `/income`, `/balance`, `/start`, and `/help`.
- Structured operator logs without the bot token.
- Compose deploy from a private GHCR image; bot has no published ports.
- Unauthenticated ledger HTTP API and Vue SPA on LAN port 8080.
- Multi-currency amounts (EUR, USD, GBP, JPY, CNY) with `¥`/`RMB` → CNY and `JP¥` → JPY.
- Optional notes after `--` on Telegram and on the web.
- Month navigation on home (occupied-month chevrons, month picker, “No data”).
- Edit merchant and notes without moving the occurrence month; `updated_at` records the last change.
- Occurrence date on each home row (`15 OCT 2026`, Europe/Madrid).

### Changed

- Sparse black-on-white home chrome; add buttons no longer cover the list.
- Python package and tests live under `backend/`; the SPA stays under `frontend/`.

### Fixed

- SQLite volume ownership so Compose can write the ledger on the Pi.
- Docker `pnpm build` type-check (`vue-tsc`) for list/spec and year-month parsing.
- Web process start via `python -m uvicorn` when `uvicorn` is not on `PATH`.

[Unreleased]: https://github.com/davidalvarezcastro/personal-ops-bots/compare/v1.3.0...HEAD
[1.3.0]: https://github.com/davidalvarezcastro/personal-ops-bots/releases/tag/v1.3.0
[1.2.0]: https://github.com/davidalvarezcastro/personal-ops-bots/releases/tag/v1.2.0
[1.1.0]: https://github.com/davidalvarezcastro/personal-ops-bots/releases/tag/v1.1.0
[1.0.0]: https://github.com/davidalvarezcastro/personal-ops-bots/releases/tag/v1.0.0
