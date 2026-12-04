# Spec Delta

## MODIFIED Requirements

### Requirement: HTTP can list ledger entries newest first
The system SHALL list stored expense and income entries over HTTP, newest occurrence first, excluding `transfer` rows. The client MAY pass a positive page size; when omitted the page size MUST be 8. Each item MUST include id, type, amount in minor units, currency ISO code, payee, notes, category, payment method, and occurrence time. Notes MUST be an empty string when the entry has none.

#### Scenario: Default page
- **GIVEN** twelve persisted expenses with distinct occurrence times
- **WHEN** a client lists entries over HTTP with no page size and no cursor
- **THEN** the response contains the eight newest expenses in descending occurrence order

#### Scenario: Transfers omitted
- **GIVEN** a stored `transfer` row and an expense
- **WHEN** a client lists entries over HTTP
- **THEN** the transfer is absent and the expense is present

#### Scenario: Notes present on listed item
- **GIVEN** a persisted expense with payee `Mercadillo Navidad` and notes `Panetone y Trenza`
- **WHEN** a client lists entries over HTTP
- **THEN** that item's payload includes notes `Panetone y Trenza`

### Requirement: HTTP can record expense and income
The system SHALL persist an expense or income over HTTP when the body includes type, a valid amount, a non-empty payee or source, and a category allowed for that type (or omit category to store `Uncategorized`). Amount parsing MUST match Telegram (comma or dot, fraction digits allowed for that currency). Currency MAY be an ISO code, catalog symbol, or listed alias (`RMB`, `JP¥`, `¥`); when omitted it MUST be `EUR`. Aliases MUST store the matching ISO code. Optional `notes` MUST be stored as given after trim; when omitted or blank, stored notes MUST be empty.

#### Scenario: Expense created
- **WHEN** a client posts type `expense`, amount `12,50`, payee `Mercadona`, and category `Groceries`
- **THEN** the system stores 1250 EUR minor units, currency `EUR`, payee `Mercadona`, category `Groceries`, type `expense`, payment method `card`

#### Scenario: Expense created in USD
- **WHEN** a client posts type `expense`, amount `12,50`, currency `USD`, payee `Starbucks`, and category `Food & Drinks`
- **THEN** the system stores 1250 USD minor units and currency `USD`

#### Scenario: Expense created with RMB
- **WHEN** a client posts type `expense`, amount `12,50`, currency `RMB`, payee `Shop`, and category `Shopping`
- **THEN** the system stores 1250 CNY minor units and currency `CNY`

#### Scenario: Missing payee rejected
- **WHEN** a client posts type `expense` and amount `10` with an empty payee
- **THEN** the system MUST NOT persist an entry and MUST notify that merchant is required

#### Scenario: Expense created with notes
- **WHEN** a client posts type `expense`, amount `45.8`, payee `Mercadillo Navidad`, category `Groceries`, and notes `Panetone y Trenza`
- **THEN** the system stores payee `Mercadillo Navidad` and notes `Panetone y Trenza`
