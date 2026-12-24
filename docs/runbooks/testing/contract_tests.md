# Contract Test Playbook

## Status: Current

Contract tests protect observable interfaces and communication
boundaries between application components.

The repository implements two categories of contract tests:

- HTTP adapter contracts;
- domain and integration event contracts.

Both categories are designed to remain independent of real
PostgreSQL and Kafka instances.

## HTTP Adapter Contracts

Tests under `tests/contract/` exercise:

- FastAPI routing;
- dependency injection;
- authentication requirements;
- Pydantic validation;
- request and response behavior;
- HTTP status codes;
- service error mapping;
- ownership enforcement.

These tests use FastAPI TestClient and replace infrastructure
dependencies where appropriate.

FastAPI OpenAPI is the formal machine-readable HTTP contract.

Task API semantics are documented in
[Tasks API](../../api/tasks.md).

## Event Contracts

Machine-readable event contracts are located in:

`services/shared/schemas/events/`

Implemented event types:

- `task.created.v1`;
- `task.completed.v1`;
- `email.daily_digest.requested.v1`.

The event contract test module is:

`tests/contract/test_event_schemas.py`

## Validation Technology

Event contract validation uses:

- JSON Schema Draft 2020-12;
- `jsonschema-rs`;
- pytest fixtures;
- pytest parametrization;
- explicit format validation.

JSON Schema defines structural validation constraints.

Service-level business rules are verified separately.

## Event Contract Test Coverage

The event contract suite verifies:

- schema validity;
- correct event instances;
- required fields;
- missing and null values;
- event envelope constraints;
- exact event type and version;
- entity identifiers;
- payload data types and values;
- nested daily digest statistics;
- undeclared properties;
- validation error paths.

Negative test scenarios intentionally modify valid event
instances and verify that the validator rejects them.

Validation error paths are checked to ensure that rejection
occurs at the expected location.

## Test Isolation

Each mutable event test instance must be isolated from
the original sample event data.

Changes performed by one test must not affect subsequent tests.

Schemas and validators may be reused when their state remains
unchanged.

## Running Contract Tests

### Docker-based execution

```bash
make test-contract
```

### Host-side execution of event schema tests

```bash
uv run --locked --extra dev --extra api --extra test python -m pytest tests/contract/test_event_schemas.py -v
```

### Full Regression Suite

```bash
make test
```

## Continuous Integration

Database-independent contract tests are included in the
`checks` job of the CI workflow.

The CI environment installs the required optional dependency
sets from the project's lockfile.

PostgreSQL integration tests are executed separately.

## Testing Boundaries

Contract tests:

- verify communication and interface boundaries;
- remain deterministic;
- do not require a real database or broker;
- do not replace service business-logic unit tests;
- do not replace persistence integration tests;
- do not establish runtime Kafka delivery guarantees.

Future event producers and consumers require additional tests
for publication, processing, delivery failures, and idempotency.

## Related Documentation

- [Event Contracts](../../contracts/events/README.md)
- [Local Development](../../architecture/local-development.md)
- [PostgreSQL Integration Tests](integration_tests.md)
