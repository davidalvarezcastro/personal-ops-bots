# Spec Delta

## ADDED Requirements

### Requirement: Operator can manage recurring rules on AUTO
The ledger SHALL offer an `AUTO` view that lists recurring rules with type, amount, currency, payee, category, day of month, enabled state, created calendar day, and next due calendar day. The operator MUST create, edit, pause, resume, and delete rules there. Amount fields MUST use capture decimal text, not minor units. Type MUST be set on create only. Capture FABs MUST NOT appear on AUTO. Empty AUTO MUST show `No data`.

#### Scenario: List shows created and next
- **GIVEN** an enabled `Gym` rule created 1 November 2026 next due 1 January 2027
- **WHEN** the operator opens AUTO
- **THEN** that row shows `Gym`, created 1 November 2026, and next due 1 January 2027

#### Scenario: Empty auto
- **WHEN** the operator opens AUTO with no stored rules
- **THEN** AUTO shows the message `No data`

#### Scenario: Create from AUTO
- **WHEN** the operator creates an enabled expense rule for `Gym` of 45 EUR on day 1 from AUTO
- **THEN** AUTO lists that rule

#### Scenario: Edit keeps decimal amount
- **GIVEN** a 45 EUR `Gym` rule
- **WHEN** the operator opens that rule to edit
- **THEN** the amount field shows `45,00` and saving without a change MUST NOT store 4500 EUR

#### Scenario: Type locked on edit
- **GIVEN** an expense `Gym` rule
- **WHEN** the operator opens that rule to edit
- **THEN** the type control MUST NOT change the stored type

### Requirement: Movement rows mark auto-posted entries
HOME and FIND movement rows MUST show an `AUTO` badge when the listed entry has a generating-rule id. Manual rows MUST NOT show that badge. YEAR stacks, month totals, prior-year outlines, and year titles MUST NOT show the badge.

#### Scenario: Home gym is auto
- **GIVEN** a due rule posted a December `Gym` expense
- **WHEN** the operator opens HOME for December
- **THEN** that `Gym` row shows `AUTO`

#### Scenario: Manual mercadona has no badge
- **GIVEN** a hand-recorded Mercadona expense in December
- **WHEN** the operator opens HOME for December
- **THEN** that Mercadona row MUST NOT show `AUTO`

#### Scenario: Year chart has no badge
- **GIVEN** auto-posted December expenses
- **WHEN** the operator opens YEAR for that year
- **THEN** the month stacks and totals MUST NOT show `AUTO`

## MODIFIED Requirements

### Requirement: Operator can move between home and year
The ledger chrome SHALL show four uppercase destinations, `HOME`, `YEAR`, `FIND`, and `AUTO`, on home, year, find, and auto. Choosing `HOME` SHALL show the month home. Choosing `YEAR` SHALL show the year insights view. Choosing `FIND` SHALL show the payee find view. Choosing `AUTO` SHALL show the recurring-rules view. The current destination MUST be visually distinct from the others. Capture FABs MUST remain on home and MUST NOT appear on year, find, or auto.

#### Scenario: Open year from home
- **WHEN** the operator chooses `YEAR`
- **THEN** the year insights view is shown and the capture controls are not on that view

#### Scenario: Return to home
- **GIVEN** the operator is on year insights
- **WHEN** the operator chooses `HOME`
- **THEN** the month home is shown

#### Scenario: Open find from home
- **WHEN** the operator chooses `FIND`
- **THEN** the payee find view is shown and the capture controls are not on that view

#### Scenario: Open auto from home
- **WHEN** the operator chooses `AUTO`
- **THEN** the recurring-rules view is shown and the capture controls are not on that view
