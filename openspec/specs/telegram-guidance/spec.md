# telegram-guidance Specification

## Purpose

Orients the Telegram operator so they can tell the bot is ready and discover the commands it accepts.

## Requirements

### Requirement: Authorized operator receives a start welcome
When an authorized operator submits `/start`, the system SHALL reply with a welcome that states the bot is ready and that `/help` lists commands.

#### Scenario: Authorized start
- **WHEN** an authorized operator submits `/start`
- **THEN** the reply states the bot is ready and mentions `/help`

### Requirement: Authorized operator can list commands
When an authorized operator submits `/help`, the system SHALL reply with the supported commands and their parameter grammar, including `/start`, `/help`, `/expense`, `/income`, `/balance`, and `/recurring`. Expense and income grammar MUST show optional currency immediately after amount and MUST show optional notes after a `--` delimiter.

#### Scenario: Help lists ledger and guidance commands
- **WHEN** an authorized operator submits `/help`
- **THEN** the reply includes `/start`, `/help`, `/expense`, `/income`, `/balance`, and `/recurring` with their syntax, and expense/income syntax includes optional currency after the amount

#### Scenario: Help shows notes delimiter
- **WHEN** an authorized operator submits `/help`
- **THEN** the expense and income syntax includes `[-- <notes...>]`

### Requirement: Telegram command menu matches help
The system SHALL publish the same command names to the Telegram command menu so the client can suggest them while typing.

#### Scenario: Menu includes help and ledger commands
- **WHEN** the bot process becomes ready to receive updates
- **THEN** the Telegram command menu includes at least `/start`, `/help`, `/expense`, `/income`, `/balance`, and `/recurring`

### Requirement: Unauthorized operators do not receive guidance
The system SHALL NOT send welcome or help text to operators who are not allowlisted.

#### Scenario: Unknown operator start
- **WHEN** an operator who is not allowlisted submits `/start`
- **THEN** the system MUST NOT send a welcome or command list

#### Scenario: Unknown operator help
- **WHEN** an operator who is not allowlisted submits `/help`
- **THEN** the system MUST NOT send a command list
