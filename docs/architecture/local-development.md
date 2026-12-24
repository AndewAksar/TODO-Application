# Local Development

## Status: Current

Docker Compose is the canonical runtime/tooling environment. Host-side local
targets also exist, but require a prepared virtual environment and an explicit
`DATABASE_URL`.

## Prerequisites and environment

Install Git, Make, Docker, and Docker Compose. Copy the example environment:

```bash
cp .env.example .env
```

With that file, development PostgreSQL is exposed on host port `5434` and test
PostgreSQL on `5435`; containers connect internally on port `5432`. Without an
override, Compose's development port fallback is `5432`. Values in the example
are development-only and secrets must be replaced outside local development.

## Runtime environment

```bash
make build
make up
make ps
make logs
```

`make up` starts PostgreSQL, Kafka/Zookeeper, API, scheduler and mailer
containers, Nginx, and the static placeholder. Container availability is not a
claim that the planned Kafka/scheduler/mailer product flows are implemented.

Stop and remove volumes with:

```bash
make down
```

This deletes local Compose data, so use it intentionally.

## Development database migrations

```bash
make migrate
make makemigration M="describe schema change"
```

Both use the `api-tooling` container. New revisions appear under
`services/api_gateway/migrations/versions/`. See the
[migration overview](../runbooks/db_migration.md).

## Isolated integration database

```bash
make test-db-up
make test-db-migrate
```

These start `postgres-test` and apply the real Alembic chain to database/user
`todo_test`. The test service is separate from the normal `todo` database.

## Verification commands

All following targets use `api-tooling`:

```bash
make test-unit
make test-contract
make test-integration
make test
make lint
make typecheck
```

`make test-integration` and `make test` depend on `test-db-migrate`. Unit and
contract targets use the same container image but remain database-independent.
The full target selects every non-flaky test, including integration tests.

Host-side variants are `make test-local`, `test-local-unit`,
`test-local-contract`, `test-local-integration`, `lint-local`, and
`typecheck-local`. Every local test target requires `DATABASE_URL`; use the
dedicated test database for integration execution.

## Domain Event Contract Testing

Domain event schemas are located in:

`services/shared/schemas/events/`

The contract test module is:

`tests/contract/test_event_schemas.py`

The JSON Schema validator is declared in the `test` optional
dependency set in `pyproject.toml`.

Its version is fixed in `uv.lock`.

### Docker-based execution

After changes to dependencies or files included in the tooling image,
rebuild the image when necessary:

```bash
docker compose --profile test build api-tooling
```

Run the complete contract test suite:

```bash
make test-contract
```

### Host-side execution

The domain event schema tests can also be executed directly
from the repository root:

```bash
uv run --locked --extra dev --extra api --extra test python -m pytest tests/contract/test_event_schemas.py -v
```

These schema tests require neither PostgreSQL nor Kafka.

Running pytest through `python -m pytest` makes the repository
root available for Python module resolution.

### Full Regression Testing

```bash
make test
```

The full test target automatically starts the isolated PostgreSQL
test database, applies Alembic migrations, and executes all
non-flaky tests.

## Current CI

The [CI workflow](../../.github/workflows/ci.yml) defines:

- `checks`: Ruff lint and format checks, mypy, and database-independent tests
  (excluding `integration` and `flaky` markers);
- `integration`: `make test-integration`, which provisions `postgres-test`,
  applies Alembic migrations, and runs PostgreSQL integration tests against
  the dedicated `todo_test` database and user;
- `migration-check`: applies Alembic migrations to a clean development
  PostgreSQL volume;
- `docker-smoke`: validates Compose configuration, builds and starts the runtime
  stack, waits for services, and checks API/Nginx HTTP and unauthenticated access;
- `publish-image`: publishes the API runtime image to GHCR with the full commit
  SHA tag, only on pushes to `main` after all four validation jobs succeed.

These are configured responsibilities; successful execution of all jobs was
not verified during this documentation cleanup. See the
[CI overview](../../.github/README.md) for workflow details.
