# Spec Delta

## MODIFIED Requirements

### Requirement: Operator can edit and delete a listed entry
From a listed entry the operator SHALL be able to change its category, payee or source, and notes, and SHALL be able to delete it after confirmation. After delete the entry MUST disappear from the list and from the month summary. Edit and delete MUST work on every row currently shown on home, including rows loaded through the longer-list control. Saving an edit MUST NOT move the row to another month.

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

#### Scenario: Correct merchant and notes in a later month
- **GIVEN** home is showing October 2026 during December 2026 and a listed expense with payee `Mercadona`
- **WHEN** the operator sets payee to `Mercadillo Navidad` and notes to `Panetone y Trenza` and saves
- **THEN** that row still appears in October with the new payee and notes

## ADDED Requirements

### Requirement: Listed entries show their occurrence date
Each listed row MUST show the occurrence calendar date in timezone `Europe/Madrid` as day, month, and year, using the same sparse black-on-white uppercase chrome as other home labels. That date MUST be occurrence, not last-update.

#### Scenario: October row
- **GIVEN** a listed expense that occurred on 15 October 2026
- **WHEN** the operator views home for October 2026
- **THEN** that row shows a date for 15 October 2026
