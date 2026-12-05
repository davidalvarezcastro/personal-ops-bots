# Spec Delta

## MODIFIED Requirements

### Requirement: Operator can open a longer entry list
The system SHALL provide exactly one control on home that loads older movements using the list cursor from the first eight, not a numeric offset. That control MUST keep the operator on home. Home MUST NOT offer a second control that leaves home for a separate list.

#### Scenario: See more
- **GIVEN** home is showing eight of twelve entries
- **WHEN** the operator chooses to see more entries
- **THEN** the remaining older entries become visible and the original eight are not duplicated

#### Scenario: Pager stays on home
- **GIVEN** home is showing eight of twelve entries
- **WHEN** the operator chooses to see more entries
- **THEN** the operator remains on home and edit and delete remain available on every visible row

### Requirement: Operator can edit and delete a listed entry
From a listed entry the operator SHALL be able to change its category (and other editable fields the form exposes) and SHALL be able to delete it after confirmation. After delete the entry MUST disappear from the list and from the month summary. Edit and delete MUST work on every row currently shown on home, including rows loaded through the longer-list control.

#### Scenario: Recategorize from the list
- **GIVEN** a listed expense with category `Uncategorized`
- **WHEN** the operator sets its category to `Transport` and saves
- **THEN** the list shows `Transport` for that row and category totals reflect the change

#### Scenario: Delete confirmed
- **GIVEN** a listed expense
- **WHEN** the operator confirms deletion
- **THEN** that row is gone from the list

#### Scenario: Edit after loading older rows
- **GIVEN** home showed eight entries and the operator loaded older rows
- **WHEN** the operator chooses edit on a row that appeared after that load
- **THEN** the edit form opens for that entry

## ADDED Requirements

### Requirement: Home chrome is black on white and uncluttered
Home MUST present summary, list, and add controls on a light background with dark text and without decorative color blocks. Add expense and add income MUST remain two distinct bottom-center controls and MUST use the same sparse chrome as the rest of home.

#### Scenario: Open home
- **WHEN** the operator opens home
- **THEN** the page is light with dark text and the two add controls sit at the bottom center

### Requirement: Add controls do not cover listed entries
Listed rows, including their edit and delete actions, MUST remain fully usable. The list MUST leave clear space above the add controls so a row is never hidden under them.

#### Scenario: Last row stays reachable
- **WHEN** home shows enough entries that the list reaches the bottom of the viewport
- **THEN** the operator can activate edit and delete on the last visible row without hitting an add control

### Requirement: Interactive controls show a pointing cursor
When a pointing device hovers an add, edit, delete, save, cancel, or load-older control, the system MUST show a pointing cursor.

#### Scenario: Hover edit
- **WHEN** a pointing device hovers the edit control on a listed row
- **THEN** the cursor is a pointer
