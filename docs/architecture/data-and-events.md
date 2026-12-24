# Data and Event Model

## Current database model

PostgreSQL is the system of record. The current API uses SQLAlchemy 2.0 async,
asyncpg, `create_async_engine`, and `async_sessionmaker(...,
expire_on_commit=False)`. Alembic revisions under
`services/api_gateway/migrations/versions/` are the schema-evolution record.

Accepted ADR 0004 defines integer entity identifiers:

- `User.id`: integer primary key;
- `Task.id`: integer primary key;
- `Task.user_id`: integer foreign key to `users.id` with `ON DELETE CASCADE`.

`User.tasks` and `Task.user` form a bidirectional ORM relationship. The user
side uses `all, delete-orphan` cascade.

Current Task fields are:

- `id`, `user_id`;
- `title` (required, up to 255 characters);
- nullable `description`;
- `is_done` (required, default false);
- nullable `done_at` and `due_at` timezone-aware timestamps;
- `created_at` and `updated_at` timezone-aware timestamps.

The current task index is `ix_tasks_user_id` on `user_id`. The earlier
`(user_id, done)` index was deliberately removed when `done` became `is_done`.

## Transactions and ownership
Repositories issue queries and `flush`/`refresh`/`delete` operations. Services
own write transaction completion: successful create/update/delete operations
commit and SQLAlchemy failures roll back. Read methods do not commit. All
individual-task repository lookups include both task ID and owner ID.

## Current event contract model

Versioned event contracts are implemented as JSON Schema
Draft 2020-12 artifacts.

The following event types are defined:

- `task.created.v1`;
- `task.completed.v1`;
- `email.daily_digest.requested.v1`.

Each event contains a common envelope:

- `event_id` — UUID string;
- `type` — versioned event type;
- `occurred_at` — event occurrence timestamp;
- `payload` — event-specific data.

Event identifiers are independent of User and Task identifiers.

The accepted integer primary key strategy for database entities
remains unchanged.

Machine-readable contracts are located in:

`services/shared/schemas/events/`

Human-readable contracts and semantic rules are documented in
[Event Contracts](../contracts/events/README.md).

## Event Validation

JSON Schema defines event structure, required fields,
data types, formats, and value constraints.

Automated contract tests verify valid and invalid event instances
using `jsonschema-rs`.

Business rules involving persisted state or relationships between
field values remain the responsibility of application services.

Runtime event validation is not implemented yet.

## Planned Event Processing

PostgreSQL remains the persistent source of truth.

Future event-driven communication will introduce:

- API Kafka producer;
- transactional outbox;
- Scheduler event production;
- Mailer event consumption;
- consumer idempotency.

Scheduler will be responsible for generating daily digest requests.

Mailer will be responsible for processing those requests and
delivering email messages.

Kafka will provide asynchronous event communication between
application services.

The existence of event contracts does not imply that event
production, delivery, or consumption is operational.
