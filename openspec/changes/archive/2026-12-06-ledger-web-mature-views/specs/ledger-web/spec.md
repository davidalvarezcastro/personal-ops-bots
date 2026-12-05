# Spec Delta

## MODIFIED Requirements

### Requirement: Operator can open a longer entry list
The system SHALL provide exactly one control on home that loads older movements **in the selected month** using the list cursor from the first eight, not a numeric offset. That control MUST keep the operator on home. Home MUST NOT offer a second control that leaves home for a separate list.

#### Scenario: See more
- **GIVEN** home is showing eight of twelve entries for the selected month
- **WHEN** the operator chooses to see more entries
- **THEN** the remaining older entries of that month become visible and the original eight are not duplicated

#### Scenario: Pager stays on home
- **GIVEN** home is showing eight of twelve entries
- **WHEN** the operator chooses to see more entries
- **THEN** the operator remains on home and activating any visible row still opens edit for that entry

### Requirement: Operator can edit and delete a listed entry
Activating a listed row SHALL open the edit sheet for that entry so the operator can change category, payee or source, and notes, and SHALL offer delete after confirmation from that sheet. After delete the entry MUST disappear from the list and from the month summary. Edit and delete MUST work on every row currently shown on home, including rows loaded through the longer-list control. Saving an edit MUST NOT move the row to another month. Listed rows MUST NOT show separate Edit and Delete text controls.

#### Scenario: Recategorize from the list
- **GIVEN** a listed expense with category `Uncategorized`
- **WHEN** the operator activates the row, sets its category to `Transport`, and saves
- **THEN** the list shows `Transport` for that row and category totals reflect the change

#### Scenario: Delete confirmed
- **GIVEN** a listed expense
- **WHEN** the operator opens that row and confirms deletion
- **THEN** that row is gone from the list

#### Scenario: Edit after loading older rows
- **GIVEN** home showed eight entries and the operator loaded older rows
- **WHEN** the operator activates a row that appeared after that load
- **THEN** the edit form opens for that entry

#### Scenario: Correct merchant and notes in a later month
- **GIVEN** home is showing October 2026 during December 2026 and a listed expense with payee `Mercadona`
- **WHEN** the operator opens that row, sets payee to `Mercadillo Navidad` and notes to `Panetone y Trenza`, and saves
- **THEN** that row still appears in October with the new payee and notes

### Requirement: Interactive controls show a pointing cursor
When a pointing device hovers an add, save, cancel, load-older, enabled month-arrow, month-label, listed row, year month column, year category row, or enabled year-arrow control, the system MUST show a pointing cursor. A disabled month or year arrow MUST NOT show a pointing cursor.

#### Scenario: Hover edit
- **WHEN** a pointing device hovers a listed row
- **THEN** the cursor is a pointer

#### Scenario: Hover disabled previous month
- **GIVEN** the previous calendar month has no entries
- **WHEN** a pointing device hovers the previous-month control
- **THEN** the cursor is not a pointer

### Requirement: Year insights show a summary of the selected range
Below the chart the system SHALL show the selected range (that calendar year) and, per currency that has expense in the range, total expense and each expense category with its amount and share of that currency’s year expense. Categories with no expense in the range MUST be omitted. When the immediately previous calendar year has at least one expense in that currency, the summary MUST also show that previous year’s expense total for comparison.

#### Scenario: Year totals
- **GIVEN** 2026 expenses of 1000 EUR Groceries and 500 EUR Transport
- **WHEN** the operator views year 2026
- **THEN** the summary names 2026, shows 1500 EUR expense, Groceries 1000 EUR, and Transport 500 EUR

#### Scenario: Previous year present
- **GIVEN** 2025 EUR expense of 2000 and 2026 EUR expense of 1500
- **WHEN** the operator views year 2026
- **THEN** the 2026 summary also shows 2000 EUR for 2025

#### Scenario: Previous year empty omits comparison
- **GIVEN** expenses only in 2026
- **WHEN** the operator views year 2026
- **THEN** the summary MUST NOT show a previous-year expense total

## ADDED Requirements

### Requirement: Home expense categories show share of monthly expense
Per currency on home, expense categories MUST list under expense with amount and share of that currency’s month expense, using the same sparse bar treatment as year category rows. Income categories MUST list under income and MUST NOT mix into the expense list.

#### Scenario: Groceries share
- **GIVEN** November 2026 EUR expense of 1000 Groceries and 500 Transport, and income of 180000 Salary
- **WHEN** the operator views home for November 2026
- **THEN** expense lists Groceries and Transport with shares, and Salary appears only under income

### Requirement: Year month column opens that month on home
Activating a year-chart month column SHALL show home for that calendar month in `Europe/Madrid`. An empty month MUST still open home and MUST show `No hay datos`.

#### Scenario: March column
- **GIVEN** year 2026 insights and expenses in March 2026
- **WHEN** the operator activates the March column
- **THEN** home’s visible period is March 2026

#### Scenario: Empty February column
- **GIVEN** year 2026 insights and no entries in February 2026
- **WHEN** the operator activates the February column
- **THEN** home shows February 2026 and `No hay datos`

### Requirement: Year category opens that year’s expenses
Activating an expense category in the year summary SHALL show a sheet of expenses in that category whose occurrence falls in the selected calendar year, newest first, page size 8 with the same cursor pager as home. Income MUST NOT appear. Closing the sheet MUST leave the operator on year insights.

#### Scenario: Groceries in 2026
- **GIVEN** two 2026 Groceries expenses and one Transport expense
- **WHEN** the operator activates Groceries on year 2026
- **THEN** the sheet lists only those Groceries expenses

#### Scenario: Pager in category sheet
- **GIVEN** twelve 2026 Groceries expenses
- **WHEN** the operator activates Groceries and then loads older rows
- **THEN** the remaining Groceries expenses of 2026 become visible without leaving year insights
