# Spec Delta

## MODIFIED Requirements

### Requirement: Home shows current month and recent entries
When the operator opens the app's home view with no extra navigation, the system SHALL show the current calendar month summary (`Europe/Madrid`) including, per currency, income, expense, net, and totals by category, and SHALL show the eight most recent ledger entries **of that month** with type, amount, currency, payee, notes when non-empty, and category.

#### Scenario: Open home in November
- **WHEN** the operator opens the home view during November 2026
- **THEN** the visible period is November 2026 and the list shows up to eight newest November entries

#### Scenario: Empty ledger
- **WHEN** the operator opens home with no stored entries
- **THEN** home shows the message `No hay datos` rather than a zero EUR summary or an error

#### Scenario: Notes visible on a listed entry
- **GIVEN** a recent expense with payee `Mercadillo Navidad` and notes `Panetone y Trenza`
- **WHEN** the operator opens home
- **THEN** that row shows the payee and the notes `Panetone y Trenza`

#### Scenario: Other months omitted from the list
- **GIVEN** the current month is December 2026 with four December expenses and older November expenses
- **WHEN** the operator opens home
- **THEN** the list contains only December expenses

### Requirement: Operator can open a longer entry list
The system SHALL provide exactly one control on home that loads older movements **in the selected month** using the list cursor from the first eight, not a numeric offset. That control MUST keep the operator on home. Home MUST NOT offer a second control that leaves home for a separate list.

#### Scenario: See more
- **GIVEN** home is showing eight of twelve entries for the selected month
- **WHEN** the operator chooses to see more entries
- **THEN** the remaining older entries of that month become visible and the original eight are not duplicated

#### Scenario: Pager stays on home
- **GIVEN** home is showing eight of twelve entries
- **WHEN** the operator chooses to see more entries
- **THEN** the operator remains on home and edit and delete remain available on every visible row

### Requirement: Operator can record expense and income from forms
The system SHALL provide distinct expense and income capture flows. Each MUST collect amount, optional currency (default EUR), payee or source, optional notes, and an optional category from that type's catalog. On success the new entry MUST appear in the recent list and the month summary MUST include it in that currency's totals. Notes MUST be optional; omitted notes MUST store empty. After a successful create, home MUST show the current calendar month so the new occurrence is in view.

#### Scenario: Save grocery expense
- **WHEN** the operator opens expense capture, enters `12,50`, payee `Mercadona`, category `Groceries`, leaves currency as EUR, and saves
- **THEN** home lists a `Groceries` expense of 12,50 EUR for Mercadona and the EUR month expense total increases by 1250 minor units

#### Scenario: Income capture uses income categories
- **WHEN** the operator opens income capture
- **THEN** the category choices are the income catalog and MUST NOT list expense-only names such as `Groceries`

#### Scenario: Save expense with notes
- **WHEN** the operator opens expense capture, enters amount `45.8`, payee `Mercadillo Navidad`, notes `Panetone y Trenza`, and saves
- **THEN** home lists that expense with payee `Mercadillo Navidad` and notes `Panetone y Trenza`

#### Scenario: Create from a past month returns to current month
- **GIVEN** home is showing October 2026 during December 2026
- **WHEN** the operator records a new expense
- **THEN** the visible period is December 2026 and that expense is in the list

### Requirement: Interactive controls show a pointing cursor
When a pointing device hovers an add, edit, delete, save, cancel, load-older, enabled month-arrow, or month-label control, the system MUST show a pointing cursor. A disabled month arrow MUST NOT show a pointing cursor.

#### Scenario: Hover edit
- **WHEN** a pointing device hovers the edit control on a listed row
- **THEN** the cursor is a pointer

#### Scenario: Hover disabled previous month
- **GIVEN** the previous calendar month has no entries
- **WHEN** a pointing device hovers the previous-month control
- **THEN** the cursor is not a pointer

## ADDED Requirements

### Requirement: Operator can move to an adjacent month that has entries
Home MUST show previous-month, current-month label, and next-month controls in that order, using chevron controls (not `<` / `>` text). The previous control MUST be usable only when the immediately previous calendar month has at least one expense or income. The next control MUST be usable only when the immediately next calendar month has at least one expense or income. Chevrons MUST remain visible when unusable. Activating a usable chevron MUST load that month's summary and list. An empty adjacent month MUST NOT be skipped.

#### Scenario: Previous month with data
- **GIVEN** home shows December 2026 and November 2026 has expenses
- **WHEN** the operator activates previous month
- **THEN** the summary and list are November 2026

#### Scenario: December with only November also occupied
- **GIVEN** the current month is December 2026, November 2026 has expenses, and no other month has entries
- **WHEN** the operator opens home
- **THEN** previous month is usable and next month is not

#### Scenario: After previous from that December
- **GIVEN** home shows December 2026, November 2026 has expenses, and no other month has entries
- **WHEN** the operator activates previous month
- **THEN** the visible period is November 2026, previous month is not usable, and next month is usable

#### Scenario: Previous month empty disables the chevron
- **GIVEN** home shows December 2026, November 2026 has no entries, and October 2026 has entries
- **WHEN** the operator views home
- **THEN** previous month is not activatable and the visible period remains December 2026

#### Scenario: Next month empty on the current month
- **GIVEN** home shows the current calendar month and the next calendar month has no entries
- **WHEN** the operator views home
- **THEN** next month is not activatable

### Requirement: Operator can pick a calendar month
Activating the month label MUST open a month-level date picker. Choosing a month MUST load that month. When the chosen month has no expense or income, home MUST show the message `No hay datos` and MUST NOT show a zero EUR summary.

#### Scenario: Pick October
- **GIVEN** home shows December 2026
- **WHEN** the operator selects October 2026 from the month picker
- **THEN** the visible period is October 2026

#### Scenario: Pick empty November
- **GIVEN** November 2026 has no entries
- **WHEN** the operator selects November 2026 from the month picker
- **THEN** home shows the message `No hay datos` rather than a zero EUR summary or an error
