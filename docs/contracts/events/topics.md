# Kafka Topics

## Status: Planned

The following topic layout describes the intended Kafka
communication model.

Event schemas are implemented, but runtime producers,
consumers, and application-level event delivery are not
implemented yet.

## Topic: `events`

### Purpose

A shared Kafka topic carrying domain and integration events.

## Planned Producers

| Service | Event type |
|---|---|
| API Gateway | `task.created.v1` |
| API Gateway | `task.completed.v1` |
| Scheduler Service | `email.daily_digest.requested.v1` |

## Planned Consumers

| Service | Event type |
|---|---|
| Mailer Service | `email.daily_digest.requested.v1` |
| Future analytics or audit services | Relevant domain events |

## Event Identification

Multiple event types may share the same Kafka topic.

Every event must contain the common event envelope:

- `event_id`;
- `type`;
- `occurred_at`;
- `payload`.

The exact versioned `type` value identifies the event contract
and supports consumer-side event routing and filtering.

## Planned Delivery Semantics

- At-least-once delivery.
- Duplicate deliveries are possible.
- Consumers must support idempotent processing.
- Kafka offsets must be committed only after successful processing.

PostgreSQL remains the persistent source of truth for application
state.

Kafka is used for asynchronous event communication, not as a
replacement for PostgreSQL.

## Implementation Boundaries

The following details must be established during subsequent
Kafka implementation tasks:

- topic provisioning;
- producer configuration;
- consumer configuration;
- message keys and partitioning;
- delivery and retry behavior;
- offset management;
- failure handling;
- runtime schema validation.

## Related Documentation

- [Event catalog](event-catalog.md)
- [Event rules](rules.md)
- [Task 080 — Domain Event Contracts](../../tasks/080_domain_event_contracts.md)
