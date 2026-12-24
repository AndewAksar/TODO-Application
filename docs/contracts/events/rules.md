# Event Rules

## 1. Immutability

Events represent immutable facts or integration requests.

Published historical events must not be modified.

## 2. Required Event Envelope

Every event must contain:

- `event_id` — UUID string;
- `type` — exact versioned event type;
- `occurred_at` — date-time string;
- `payload` — event-specific object.

JSON Schema defines the required fields, data types, formats,
and structural constraints of each event.

## 3. Strict Validation

Event contracts use JSON Schema Draft 2020-12.

Undeclared properties are prohibited at the event envelope,
payload, and applicable nested object levels.

Validation must reject:

- missing required fields;
- null values in required fields;
- incorrect data types;
- invalid formats;
- values outside defined constraints;
- incorrect event types and versions;
- undeclared properties.

Schema validation is currently implemented through automated
contract tests using `jsonschema-rs`.

Runtime event validation is not implemented yet.

## 4. Event Type Versioning

Event types include an explicit version suffix.

Examples:

- `task.created.v1`;
- `task.completed.v1`;
- `email.daily_digest.requested.v1`.

Each schema declares its exact event type using `const`.

## 5. Compatibility and Schema Evolution

Published event contracts must remain stable.

Changes must be evaluated against existing producers and consumers.

Because contracts prohibit undeclared properties, adding an optional
field is not automatically compatible with existing validators.

For incompatible changes:

- introduce a new version, for example `task.created.v2`;
- preserve the previous version;
- update the event catalog and schemas;
- add corresponding contract tests;
- plan producer and consumer migration.

Existing consumers must remain supported until migration is complete.

## 6. Business Rules

JSON Schema validation does not replace business-logic validation.

Rules involving persisted state, relationships between field values,
or external system behavior must be implemented and tested by the
responsible service.

Examples:

- equality of task completion timestamps;
- correspondence between completion timestamps and stored `Task.done_at`;
- consistency of daily digest statistics.

## 7. Planned Delivery Semantics

Kafka delivery is planned to follow at-least-once semantics.

Duplicate deliveries are therefore possible.

Consumers must be designed for idempotent processing.

Future consumer implementation must define:

- event deduplication;
- handling of repeated deliveries;
- processing failure behavior;
- Kafka offset commit strategy.

These guarantees are not implemented by the current contract schemas.

## 8. Naming Conventions

- Use `snake_case` for JSON property names.
- Use dot-separated, versioned event type names.
- Represent UUID values as strings.
- Represent User and Task identifiers as positive integers.
