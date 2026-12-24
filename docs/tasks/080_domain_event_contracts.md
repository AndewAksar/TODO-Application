# Task 080 — Domain Event Contracts

## Status

Implementation complete.

Documentation review and Pull Request verification pending.

## Goal

Establish explicit, versioned, machine-readable event contracts
as the foundation for future event-driven communication between
application services.

## Implemented Scope

- Common event envelope.
- Versioned event type names.
- JSON Schema Draft 2020-12 contracts.
- Strict payload validation.
- Automated schema contract tests.
- Integration of contract testing into existing project tooling.

## Event Contracts

Implemented schemas are located in:

`services/shared/schemas/events/`

| Event type | JSON Schema |
|---|---|
| `task.created.v1` | `task.created.v1.schema.json` |
| `task.completed.v1` | `task.completed.v1.schema.json` |
| `email.daily_digest.requested.v1` | `email.daily_digest.requested.v1.schema.json` |

## Event Envelope

Every event contains the following required fields:

- `event_id` — UUID string used to identify an event.
- `type` — versioned event type.
- `occurred_at` — event occurrence timestamp.
- `payload` — event-specific data.

Undeclared properties are rejected according to the implemented
JSON Schema contracts.

## Validation

JSON Schema validation is performed using:

- JSON Schema Draft 2020-12;
- `jsonschema-rs==0.64.1`;
- explicit format validation;
- positive and negative parametrized pytest scenarios.

The validator is currently a test dependency, not a runtime
dependency of application services.

## Contract Tests

Test module:

`tests/contract/test_event_schemas.py`

Coverage includes:

- schema validity;
- valid event instances;
- missing required fields;
- null values in required fields;
- invalid envelope values;
- incorrect event types and versions;
- invalid entity identifiers;
- invalid payload values;
- nested digest statistics;
- undeclared properties;
- validation error paths.

Contract tests do not require PostgreSQL or Kafka.

## Verification

Local verification results:

| Check | Result |
|---|---|
| Domain event contract tests | 163 passed |
| PostgreSQL integration tests | 10 passed |
| Full non-flaky regression suite | 314 passed |
| Ruff lint | Passed |
| Mypy | 46 source files checked successfully |

The updated GitHub Actions workflow execution must be verified
during Pull Request validation.

## Non-scope

This task does not implement:

- Kafka producers;
- Kafka consumers;
- runtime event validation;
- event publication or delivery guarantees;
- transactional outbox;
- scheduler daily digest generation;
- mailer event processing;
- consumer idempotency.

These responsibilities belong to subsequent implementation tasks.

## Next Task

Task 090 — API Kafka producer.
