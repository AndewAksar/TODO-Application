# Event Catalog

## Status: Current

The following versioned event contracts are implemented as JSON Schema
Draft 2020-12 artifacts and covered by automated contract tests.

Event producers, consumers, and Kafka integration remain planned.

## Common Event Envelope

Every event contains four required fields:

| Field | Type | Description |
|---|---|---|
| `event_id` | UUID string | Event identifier |
| `type` | String | Exact versioned event type |
| `occurred_at` | Date-time string | Event occurrence timestamp |
| `payload` | Object | Event-specific data |

Undeclared properties are prohibited.

## 1. task.created.v1

### Meaning

A new task was successfully created for a user.

### Schema

[task.created.v1.schema.json](../../../services/shared/schemas/events/task.created.v1.schema.json)

### Payload

All fields are required.

| Field | Type | Constraints |
|---|---|---|
| `task_id` | Integer | Minimum 1 |
| `user_id` | Integer | Minimum 1 |
| `title` | String | 1–255 characters |

### Planned Producer

API Gateway.

### Planned Consumers

Future services requiring task creation events.

### Business Rules

The event must represent a successfully persisted task.

PostgreSQL remains the source of truth.

## 2. task.completed.v1

### Meaning

An existing task transitioned from incomplete to completed.

### Schema

[task.completed.v1.schema.json](../../../services/shared/schemas/events/task.completed.v1.schema.json)

### Payload

All fields are required.

| Field | Type | Constraints |
|---|---|---|
| `task_id` | Integer | Minimum 1 |
| `user_id` | Integer | Minimum 1 |
| `completed_at` | String | Date-time format |

### Planned Producer

API Gateway.

### Planned Consumers

Future services requiring task completion events.

### Business Rules

- The event represents a transition of `Task.is_done` from
  `false` to `true`.
- `occurred_at` and `payload.completed_at` must represent
  the same instant.
- Both timestamps must originate from the persisted `Task.done_at`.

Timestamp equality and correspondence to persisted data must be
verified by future producer tests. These rules are not enforced
by JSON Schema.

## 3. email.daily_digest.requested.v1

### Meaning

The Scheduler requests delivery of a daily task digest to a user.

### Schema

[email.daily_digest.requested.v1.schema.json](../../../services/shared/schemas/events/email.daily_digest.requested.v1.schema.json)

### Payload

All fields are required.

| Field | Type | Constraints |
|---|---|---|
| `user_id` | Integer | Minimum 1 |
| `digest_date` | String | Date format |
| `email` | String | Email format |
| `stats` | Object | Required statistics |
| `undone_titles` | Array of strings | Maximum 20 items; each item contains 1–255 characters |

### Statistics

All fields are required.

| Field | Type | Constraints |
|---|---|---|
| `total` | Integer | Minimum 0 |
| `done` | Integer | Minimum 0 |
| `undone` | Integer | Minimum 0 |

### Planned Producer

Scheduler Service.

### Planned Consumer

Mailer Service.

### Business Rules

- Scheduler determines when a daily digest should be requested.
- Scheduler calculates task statistics.
- Scheduler must ensure `total == done + undone`.
- Mailer processes the resulting event and sends the email.

Statistical consistency is a Scheduler business rule and is not
enforced by JSON Schema.

### Planned Processing Rules

- Consumer processing must be idempotent.
- Kafka offsets must be committed only after successful processing.

These runtime guarantees belong to subsequent implementation tasks.
