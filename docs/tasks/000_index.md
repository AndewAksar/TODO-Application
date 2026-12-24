# Task Index

Task files are historical implementation records and future work briefs.
They do not replace current architecture, API documentation, or accepted ADRs.

## Completed

- 050 — [JWT authentication](050_auth_jwt.md)
- 060 — [User-owned Tasks CRUD](060_user_owned_tasks_crud.md)
  - all five protected task routes;
  - owner-scoped service/repository behavior;
  - unit and HTTP contract tests;
  - real PostgreSQL integration-test layer.

## Implementation complete — awaiting PR verification

- 080 — [Domain Event Contracts](080_domain_event_contracts.md)
  - three versioned JSON Schema Draft 2020-12 contracts;
  - common event envelope;
  - strict schema validation;
  - 163 event contract test scenarios;
  - successful local regression testing;
  - updated event contract documentation.

## In progress

- 070 — [CI/CD Pipeline Foundation](070_ci_cd_pipeline_foundation.md)
  - CI validation, GHCR publishing, deployment workflows, and runbook
    are present;
  - successful production deployment on a VPS is not confirmed.

## Next planned task

- 090 — [API Kafka Producer](090_api_kafka_producer.md)

## Reserved future task files

The following tasks are planned and are not implemented features:

- 100 — API outbox pattern
- 110 — Scheduler daily digest flow
- 120 — Mailer Kafka consumer
- 130 — Mailer idempotency
- 140 — Static frontend
- 150 — Final testing and documentation

## Task rules

- Public HTTP behavior requires contract coverage.
- Event contract changes require schema and contract test review.
- Schema changes use Alembic.
- Follow `AGENTS.md` and the task's explicit writable/non-scope boundaries.
- Completed implementation work must include documentation-impact review.
