# Spec Delta

## MODIFIED Requirements

### Requirement: Operator can change an entry category
The system SHALL persist a new category on an existing expense or income when the name is in that entry type's catalog. Amount, type, and occurrence time MUST remain unchanged when category, payee, or notes are updated. When only category is supplied, payee MUST remain unchanged.

#### Scenario: Expense recategorized
- **GIVEN** an expense stored as `Uncategorized`
- **WHEN** an operator changes its category to `Groceries`
- **THEN** the stored category is `Groceries` and the amount is unchanged

#### Scenario: Income category rejected on expense
- **GIVEN** an expense
- **WHEN** an operator tries to set its category to `Salary`
- **THEN** the system MUST NOT change the entry and MUST notify that the category is not allowed

#### Scenario: Missing entry
- **WHEN** an operator changes the category of an id that is not stored
- **THEN** the system MUST notify that the entry was not found

## ADDED Requirements

### Requirement: Operator can change payee and notes
The system SHALL persist a new payee and notes on an existing expense or income. Payee MUST be non-empty after trim. Notes MAY be empty. Amount, currency, type, payment method, and occurrence time MUST stay unchanged.

#### Scenario: Merchant and notes corrected
- **GIVEN** an expense with payee `Mercadona` and empty notes that occurred in October 2026
- **WHEN** an operator sets payee to `Mercadillo Navidad` and notes to `Panetone y Trenza` in December 2026
- **THEN** stored payee is `Mercadillo Navidad`, notes are `Panetone y Trenza`, and occurrence remains in October 2026

#### Scenario: Empty payee rejected
- **GIVEN** a stored expense
- **WHEN** an operator sets payee to blank
- **THEN** the system MUST NOT change the entry and MUST notify that merchant is required

### Requirement: Last update time is stored separately from occurrence
On record, `updated_at` MUST equal occurrence time. After a successful change to category, payee, or notes, `updated_at` MUST become the time of that change. Lists, month occupancy, and month balances MUST use occurrence time, not `updated_at`.

#### Scenario: Edit in a later month stays in the original month
- **GIVEN** an expense whose occurrence is October 2026
- **WHEN** an operator changes its notes in December 2026
- **THEN** October lists and October occupancy still include it, December occupancy does not gain it from that edit, and `updated_at` is in December 2026
