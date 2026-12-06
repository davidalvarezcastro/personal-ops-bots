# Design

## Context

See proposal.md for why. `GET /api/v1/entries` already pages newest-first with optional `start`/`end` and expense `category`. `list_recent` has no payee predicate. Chrome is `HOME` | `YEAR` only. Query service is CQRS read-only; keep payee filtering on the list query and SQLAlchemy adapter, not in domain entities.

## Goals / Non-Goals

**Goals:**
- Parameterized, case-insensitive payee contains on the existing list query
- FIND page that calls that query without dates until the operator types a trimmed query
- Same list/edit/delete chrome as home, no capture FABs

**Non-Goals:**
- FTS, ranking, or `GROUP BY` payee
- Searching notes
- Query in the URL as a product requirement (`?q=` may exist as Vue state, not a spec)
- Combining FIND with category or month
- Telegram list

## Decisions

1. **Query param `payee`, not `q`.** Matches the field name already on list items. Trim; empty/whitespace means omit the filter (HTTP). FIND never sends the param until trim is non-empty.

2. **SQLite `LOWER(payee) LIKE '%' || LOWER(:needle) || '%'` with escaped `%` and `_` in the needle.** Avoids loading the ledger into Python. Alternative: fetch unbounded and filter in the query service — rejected (no page bound). Alternative: exact match — rejected (typos and “Mercadona Extra”).

3. **New `/find` route and `FindPage`, not a HOME overlay.** HOME is month-scoped; FIND is all-time. Reuse list row + edit sheet patterns from `HomePage` (copy the smallest extract if cheaper than a shared component). Extend `fetchEntries` with optional `payee`. Add `/find` to the SPA fallback list if it is explicit.

4. **Submit-on-search, not live-as-you-type.** One list request per query; phone-friendly. Clearing the field returns to the empty FIND state without calling unbounded list.

## Risks / Trade-offs

- [Leading/trailing `LIKE` wildcards] → Fine at personal-ledger size; no extra index in this change.
- [Unicode casefold vs SQLite `LOWER`] → Accept SQLite lower for ASCII-heavy payees (Mercadona); do not add a collation extension.
- [Third nav item crowding] → Same 11px uppercase tracking as HOME/YEAR.

## Migration Plan

No schema change. Deploy API before or with SPA so old clients ignore unknown `payee`. Rollback is revert; existing lists without `payee` stay unbounded or period/category as today.

## Open Questions

None.
