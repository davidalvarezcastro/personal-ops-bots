# income-expense-hosting Specification

## Purpose

Runs the income and expense Telegram bot as a long-lived Compose service on the operator's host, using an image published to GitHub Container Registry from a machine other than that host.

## Requirements

### Requirement: Operator can start the bot as a restartable Compose service
The system SHALL provide a committed Compose definition that starts the income/expense bot as a service that restarts after a crash or host reboot until the operator stops it.

#### Scenario: Compose brings the bot up
- **WHEN** an operator runs Compose up with a valid host environment file and the registry image available
- **THEN** the bot process is running and ready to receive Telegram updates

#### Scenario: Process restarts after crash
- **WHEN** the bot process exits unexpectedly
- **THEN** the runtime starts it again without a new manual Compose up

### Requirement: Compose uses a GitHub Container Registry image
Each committed Compose service SHALL reference the image by its GitHub Container Registry name (`ghcr.io`, repository owner, and `income-expense-bot`), not by an un-namespaced local tag only.

#### Scenario: Image field is on GHCR
- **WHEN** an operator inspects the Compose service image
- **THEN** the name starts with `ghcr.io/` and includes the owner and `income-expense-bot`

### Requirement: Image is built off the host and published to the registry
Operator documentation SHALL describe building the image on a laptop (or equivalent) for `linux/arm64` and pushing it to that registry name. Building on the Raspberry Pi MUST NOT be the documented default.

#### Scenario: Documented publish is push not load
- **WHEN** an operator follows the documented release
- **THEN** they push to GitHub Container Registry and do not copy an image tarball as the default path

### Requirement: Operator can refresh the bot from the registry
After a new image is published, the operator SHALL be able to pull it on the host and start Compose without copying a tarball. Pull then up MUST refresh both the bot and the ledger web services.

#### Scenario: Pull then up
- **WHEN** the operator is logged in to the registry and runs pull then Compose up
- **THEN** the running service uses the registry image

### Requirement: Ledger data survives container replacement
The system SHALL keep ledger records on a host directory that remains after the container is removed and created again. The bot and web services MUST use that same host directory.

#### Scenario: Recreate keeps the sqlite file
- **WHEN** the operator recreates the bot container after recording at least one ledger entry
- **THEN** the same SQLite file is still present on the host data directory

### Requirement: Secrets are not shipped in the image
The container image MUST NOT contain the Telegram bot token or a production `.env` file. The operator SHALL supply token and allowlist through the host environment at run time.

#### Scenario: Image has no token file
- **WHEN** an operator inspects the image build context and Dockerfile
- **THEN** `.env` is not copied into the image

#### Scenario: Missing token fails fast
- **WHEN** Compose starts the service without `TELEGRAM_BOT_TOKEN`
- **THEN** the process MUST NOT stay up as a healthy polling bot

### Requirement: Host does not publish Telegram listener ports
The bot Compose service MUST NOT publish ports on the host. The bot reaches Telegram by outbound connections only.

#### Scenario: No published ports
- **WHEN** the operator inspects the bot Compose service
- **THEN** it has no host port mappings

### Requirement: Operator can start ledger web on a LAN port
The committed Compose definition SHALL start a ledger web service that restarts after a crash or host reboot until the operator stops it. That service MUST publish host port 8080 so a device on the home LAN, including a phone on home Wi-Fi, can open `http://<host-ip>:8080`. Its `command` MUST start the HTTP process as `python -m uvicorn` (not a `uvicorn` executable lookup). Documentation MUST tell the operator not to forward that port on the internet router.

#### Scenario: Compose brings the web up
- **WHEN** an operator runs Compose up with the registry image available
- **THEN** the web service is listening and host port 8080 is mapped to it

#### Scenario: Web command uses the image Python
- **WHEN** an operator inspects the web Compose service command
- **THEN** it is `python -m uvicorn` with host `0.0.0.0` and port `8000`

#### Scenario: Phone on home Wi-Fi
- **WHEN** a phone on the same LAN requests `http://<host-ip>:8080/`
- **THEN** the ledger SPA document is returned without requiring a VPN or SSH tunnel
