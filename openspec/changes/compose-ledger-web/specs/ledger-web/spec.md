# Spec Delta

## ADDED Requirements

### Requirement: Hosted SPA calls the API on the same origin
When the operator opens the hosted SPA from a LAN URL (host IP and published port), the app MUST request balance, list, create, update, and delete against that same origin. It MUST NOT target `127.0.0.1` on the phone or other LAN client.

#### Scenario: Same-origin API from a LAN phone
- **WHEN** the operator opens the hosted SPA at `http://<host-ip>:8080` on a phone
- **THEN** ledger requests go to that host and port, not to localhost on the phone
