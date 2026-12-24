# Event Contracts

## Status: Current

Versioned domain and integration event contracts are implemented
as JSON Schema Draft 2020-12 artifacts.

Event production, Kafka publication, consumption, and runtime
validation are not implemented yet.

## Purpose

Event contracts establish explicit communication boundaries
between application services.

They define:

- event type names and versions;
- common event envelope;
- event-specific payload structures;
- required fields;
- data types, formats, and constraints;
- compatibility and schema evolution rules.

## Implemented Contracts

| Event type | Schema |
|---|---|
| `task.created.v1` | [JSON Schema](../../../services/shared/schemas/events/task.created.v1.schema.json) |
| `task.completed.v1` | [JSON Schema](../../../services/shared/schemas/events/task.completed.v1.schema.json) |
| `email.daily_digest.requested.v1` | [JSON Schema](../../../services/shared/schemas/events/email.daily_digest.requested.v1.schema.json) |

JSON Schema files are the machine-readable source of truth
for event structure and validation constraints.

The event catalog documents event semantics and business rules.

## Validation

Automated contract tests are located in:

`tests/contract/test_event_schemas.py`

Validation uses `jsonschema-rs` with explicit format validation.

Run the contract test suite:

```bash
make test-contract
```

Contract tests do not require a running PostgreSQL database
or Kafka broker.

## Contract Evolution

Every contract change must include:

1. JSON Schema review.
2. Compatibility assessment.
3. Event catalog update.
4. Positive and negative contract tests.
5. Version migration planning for incompatible changes.

## Implementation Boundaries

Completed:

- machine-readable event contracts;
- explicit event versioning;
- automated schema contract tests.

Planned:

- API Kafka producer;
- transactional outbox;
- Scheduler event production;
- Mailer event consumption;
- consumer idempotency;
- runtime event validation.

## Related Documentation

- [Event catalog](event-catalog.md)
- [Event rules](rules.md)
- [Planned Kafka topic layout](topics.md)
- [Contract testing playbook](../../runbooks/testing/contract_tests.md)
- [Task 080 — Domain Event Contracts](../../tasks/080_domain_event_contracts.md)
