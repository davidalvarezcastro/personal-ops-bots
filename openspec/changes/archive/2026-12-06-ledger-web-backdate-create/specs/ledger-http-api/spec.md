# Spec Delta

## MODIFIED Requirements

### Requirement: HTTP can change an entry category
The system SHALL update a persisted entry's category, payee, and notes over HTTP when the id exists. Category, when supplied, MUST be allowed for that entry's type. Payee, when supplied, MUST be non-empty after trim. Notes, when supplied, MUST be stored after trim (blank becomes empty). Omitted fields MUST stay unchanged. Occurrence time MUST NOT change. Recording time MUST NOT change. Last-update time MUST become the time of a successful patch.

#### Scenario: Recategorize uncategorized expense
- **GIVEN** an expense id whose category is `Uncategorized`
- **WHEN** a client sets that entry's category to `Groceries` over HTTP
- **THEN** the stored category is `Groceries` and amount and payee are unchanged

#### Scenario: Unknown id
- **WHEN** a client updates a ledger id that does not exist
- **THEN** the system MUST NOT create an entry and MUST notify that the entry was not found

#### Scenario: Patch payee and notes keeps occurrence
- **GIVEN** an expense that occurred in October 2026
- **WHEN** a client sets payee to `Mercadillo Navidad` and notes to `Panetone y Trenza` over HTTP in December 2026
- **THEN** payee and notes are stored as given, occurrence remains October 2026, recording time is unchanged, and last-update time is in December 2026

## ADDED Requirements

### Requirement: HTTP can set occurrence day on create
The system SHALL persist an optional `occurred_at` calendar day (`YYYY-MM-DD` in `Europe/Madrid`) on HTTP create. The same field name `occurred_at` MUST be used on create and on the stored entry. When omitted, occurrence MUST equal recording time. When present, that day MUST be today or earlier and MUST become the stored occurrence used by lists and month occupancy. An invalid or future day MUST be rejected without persisting. Create MAY send a date-only value; responses MUST return `occurred_at` as an instant whose Madrid calendar day is that date.

#### Scenario: Create without occurred_at
- **WHEN** a client posts type `expense`, amount `12,50`, payee `Mercadona`, and category `Groceries` with no `occurred_at`
- **THEN** occurrence equals recording time

#### Scenario: Create with October day
- **GIVEN** today is 6 December 2026
- **WHEN** a client posts an expense with `occurred_at` `2026-10-15`
- **THEN** the stored occurrence is 15 October 2026 in `Europe/Madrid` and recording time is 6 December 2026

#### Scenario: Future occurred_at rejected
- **GIVEN** today is 6 December 2026
- **WHEN** a client posts an expense with `occurred_at` `2026-12-07`
- **THEN** the system MUST NOT persist an entry and MUST notify that the occurrence day is invalid

### Requirement: HTTP entry includes recording time
Each HTTP entry representation MUST include `occurred_at`, `created_at`, and `updated_at`.

#### Scenario: Created entry payload
- **WHEN** a client creates an expense
- **THEN** the response includes `occurred_at`, `created_at`, and `updated_at`
