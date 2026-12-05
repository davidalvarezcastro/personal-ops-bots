# Spec Delta

## MODIFIED Requirements

### Requirement: Default payment method and occurrence time
The system SHALL store payment method `card` on every recorded entry in this version. When the operator does not supply an occurrence calendar day, occurrence time MUST equal recording time. The operator MUST NOT be required to supply payment method or timestamp. Telegram recording MUST omit an occurrence day so both times match.

#### Scenario: Expense without payment method
- **WHEN** an authorized operator records `/expense 10 Shop`
- **THEN** the stored entry has payment method `card` and an occurrence time equal to the recording time

#### Scenario: Telegram occurrence matches recording time
- **WHEN** an authorized operator records `/expense 10 Shop` in December 2026
- **THEN** occurrence and recording time are the same instant

### Requirement: Last update time is stored separately from occurrence
On record, `updated_at` MUST equal recording time (`created_at`). After a successful change to category, payee, or notes, `updated_at` MUST become the time of that change. Lists, month occupancy, month balances, and year expense history MUST use occurrence time, not `created_at` or `updated_at`. Recording time MUST NOT change after insert.

#### Scenario: Edit in a later month stays in the original month
- **GIVEN** an expense whose occurrence is October 2026
- **WHEN** an operator changes its notes in December 2026
- **THEN** October lists and October occupancy still include it, December occupancy does not gain it from that edit, and `updated_at` is in December 2026

#### Scenario: Backdated create lists in the occurrence month
- **GIVEN** recording time is December 2026
- **WHEN** an expense is recorded with occurrence day 15 October 2026
- **THEN** October lists and October occupancy include it, December occupancy does not gain it from that create, `created_at` is in December 2026, and occurrence remains 15 October 2026

## ADDED Requirements

### Requirement: Recording time is stored separately from occurrence
The system SHALL store `created_at` as the instant the entry is first persisted. When no occurrence day is supplied, `created_at` MUST equal occurrence time. When an occurrence day is supplied, `created_at` MUST be recording time and MUST differ from occurrence when that day is not today.

#### Scenario: Telegram create
- **WHEN** an authorized operator records `/expense 10 Shop`
- **THEN** `created_at` equals occurrence time

### Requirement: Recorded occurrence day may be in the past
The system SHALL accept an occurrence calendar day in timezone `Europe/Madrid` that is today or earlier. That day MUST become the stored occurrence (month lists use it). A day after today MUST be rejected and MUST NOT persist an entry. Amount, payee, and category rules are unchanged.

#### Scenario: October day recorded in December
- **WHEN** an authorized operator records an expense with occurrence day 15 October 2026 while today is 6 December 2026
- **THEN** the stored occurrence is 15 October 2026 in `Europe/Madrid`

#### Scenario: Future day rejected
- **WHEN** an authorized operator records an expense with occurrence day 7 December 2026 while today is 6 December 2026
- **THEN** the system MUST NOT persist an entry and MUST notify that the occurrence day is invalid
