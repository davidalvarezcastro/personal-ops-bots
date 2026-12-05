# Spec Delta

## MODIFIED Requirements

### Requirement: Operator can record expense and income from forms
The system SHALL provide distinct expense and income capture flows. Each MUST collect amount, optional currency (default EUR), payee or source, optional notes, an occurrence calendar date, and an optional category from that type's catalog. On success the new entry MUST appear in the recent list of its occurrence month and the month summary MUST include it in that currency's totals. Notes MUST be optional; omitted notes MUST store empty. After a successful create, home MUST show the occurrence month of that entry.

#### Scenario: Save grocery expense
- **WHEN** the operator opens expense capture, enters `12,50`, payee `Mercadona`, category `Groceries`, leaves currency as EUR, and saves
- **THEN** home lists a `Groceries` expense of 12,50 EUR for Mercadona and the EUR month expense total increases by 1250 minor units

#### Scenario: Income capture uses income categories
- **WHEN** the operator opens income capture
- **THEN** the category choices are the income catalog and MUST NOT list expense-only names such as `Groceries`

#### Scenario: Save expense with notes
- **WHEN** the operator opens expense capture, enters amount `45.8`, payee `Mercadillo Navidad`, notes `Panetone y Trenza`, and saves
- **THEN** home lists that expense with payee `Mercadillo Navidad` and notes `Panetone y Trenza`

#### Scenario: Create from a past month keeps that month
- **GIVEN** home is showing October 2026 during December 2026
- **WHEN** the operator records a new expense with occurrence in October 2026
- **THEN** the visible period is October 2026 and that expense is in the list

## ADDED Requirements

### Requirement: Capture form offers an occurrence date
Expense and income capture MUST show a date control for occurrence in `Europe/Madrid`. When home is the current calendar month, the default MUST be today. When home is another month, the default MUST be the first day of that visible month. The operator MUST be able to pick another day that is today or earlier. A future day MUST NOT be submitted as a successful create.

#### Scenario: Default today on current month
- **GIVEN** home shows December 2026 and today is 6 December 2026
- **WHEN** the operator opens expense capture
- **THEN** the occurrence date is 6 December 2026

#### Scenario: Default first of a past month
- **GIVEN** home shows October 2026 during December 2026
- **WHEN** the operator opens expense capture
- **THEN** the occurrence date is 1 October 2026

#### Scenario: Backdated save
- **GIVEN** home shows December 2026
- **WHEN** the operator sets occurrence to 15 October 2026 and saves an expense
- **THEN** home shows October 2026 and the new row’s occurrence date is 15 October 2026
