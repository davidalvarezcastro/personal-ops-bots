# Spec Delta

## ADDED Requirements

### Requirement: Due recurring posts emit a structured event
When a due recurring rule posts a ledger entry, the system SHALL write a structured log event that includes the rule identity and MUST NOT include the Telegram bot token.

#### Scenario: Gym post logged
- **WHEN** a due `Gym` rule posts an expense
- **THEN** stdout contains a structured event naming that post and the generating rule, and no log event contains the configured bot token
