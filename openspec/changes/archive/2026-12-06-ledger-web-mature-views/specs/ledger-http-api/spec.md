# Spec Delta

## ADDED Requirements

### Requirement: HTTP can list expenses in a category for a period
When a client lists entries with an expense category name and a start and end date, the result MUST include only expenses whose category matches that name and whose occurrence falls in that period (`Europe/Madrid`, inclusive dates). Income and other categories MUST be omitted. An unknown category name MUST be rejected without listing. Omitting category MUST keep the existing unfiltered list.

#### Scenario: Groceries in 2026
- **GIVEN** a 2026 Groceries expense, a 2026 Transport expense, and a 2025 Groceries expense
- **WHEN** a client lists entries with category `Groceries`, start `2026-01-01`, and end `2026-12-31`
- **THEN** the 2026 Groceries expense is present and the others are absent

#### Scenario: Unknown category
- **WHEN** a client lists entries with category `NotACatalog`
- **THEN** the system MUST NOT return items and MUST notify that the category is not allowed

#### Scenario: Category omitted
- **GIVEN** a Groceries expense and a Salary income in November 2026
- **WHEN** a client lists November with no category
- **THEN** both items are present
