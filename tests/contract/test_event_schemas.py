from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest
from jsonschema_rs import Draft202012Validator, ValidationError, meta

pytestmark = [pytest.mark.unit, pytest.mark.contract]

SCHEMA_DIR = Path(__file__).resolve().parents[2] / "services/shared/schemas/events"
DRAFT_2020_12 = "https://json-schema.org/draft/2020-12/schema"
TASK_CREATED = "task.created.v1"
TASK_COMPLETED = "task.completed.v1"
DAILY_DIGEST = "email.daily_digest.requested.v1"
SAMPLE_EVENTS: dict[str, dict] = {
    TASK_CREATED: {
        "event_id": "d0eb9340-e3bb-4978-b153-00cfd54d3122",
        "type": TASK_CREATED,
        "occurred_at": "2026-12-07T10:00:00Z",
        "payload": {"task_id": 456, "user_id": 123, "title": "Изучить Kafka"},
    },
    TASK_COMPLETED: {
        "event_id": "00d9f390-1aac-4aeb-a5ca-0eb03758ef2b",
        "type": TASK_COMPLETED,
        "occurred_at": "2026-12-07T10:30:00Z",
        "payload": {"task_id": 456, "user_id": 123, "completed_at": "2026-12-07T10:30:00Z"},
    },
    DAILY_DIGEST: {
        "event_id": "b98e58e7-30d6-4dcb-b581-39e8f91bd8e6",
        "type": DAILY_DIGEST,
        "occurred_at": "2026-12-07T00:00:02Z",
        "payload": {
            "user_id": 123,
            "digest_date": "2026-12-07",
            "email": "user@example.com",
            "stats": {"total": 10, "done": 6, "undone": 4},
            "undone_titles": [
                "Изучить Kafka",
                "Написать тесты",
                "Настроить Docker",
                "Подготовить документацию",
            ],
        },
    },
}


@pytest.fixture(scope="module")
def schemas() -> dict[str, dict]:
    return {
        event_type: json.loads(
            (SCHEMA_DIR / f"{event_type}.schema.json").read_text(encoding="utf-8")
        )
        for event_type in SAMPLE_EVENTS
    }


@pytest.fixture(scope="module")
def validators(schemas: dict[str, dict]) -> dict[str, Draft202012Validator]:
    return {
        event_type: Draft202012Validator(
            schema, validate_formats=True, ignore_unknown_formats=False
        )
        for event_type, schema in schemas.items()
    }


@pytest.fixture
def event(event_type: str) -> dict:
    return deepcopy(SAMPLE_EVENTS[event_type])


@pytest.mark.parametrize("event_type", SAMPLE_EVENTS)
def test_schema_declares_and_conforms_to_draft_2020_12(
    event_type: str, schemas: dict[str, dict]
) -> None:
    schema = schemas[event_type]
    assert schema["$schema"] == DRAFT_2020_12
    meta.validate(schema)


@pytest.mark.parametrize("event_type", SAMPLE_EVENTS)
@pytest.mark.parametrize("timestamp_suffix", ["Z", "+03:00", "-05:00"])
def test_accepts_valid_event(
    event_type: str, event: dict, validators: dict, timestamp_suffix: str
) -> None:
    event["occurred_at"] = event["occurred_at"].replace("Z", timestamp_suffix)
    if event_type == TASK_COMPLETED:
        payload = event["payload"]
        payload["completed_at"] = payload["completed_at"].replace("Z", timestamp_suffix)
    validators[event_type].validate(event)


@pytest.mark.parametrize("event_type", SAMPLE_EVENTS)
def test_rejects_non_object_event(event_type: str, validators: dict) -> None:
    with pytest.raises(ValidationError) as error:
        validators[event_type].validate([])

    assert list(error.value.instance_path) == []


@pytest.mark.parametrize("length", [1, 255])
def test_accepts_task_title_length_limits(validators: dict, length: int) -> None:
    event = deepcopy(SAMPLE_EVENTS[TASK_CREATED])
    event["payload"]["title"] = "я" * length
    validators[TASK_CREATED].validate(event)


def test_accepts_digest_with_empty_titles_and_zero_stats(validators: dict) -> None:
    event = deepcopy(SAMPLE_EVENTS[DAILY_DIGEST])
    event["payload"].update(undone_titles=[], stats={"total": 0, "done": 0, "undone": 0})
    validators[DAILY_DIGEST].validate(event)


def test_accepts_digest_with_twenty_titles_and_valid_leap_date(validators: dict) -> None:
    event = deepcopy(SAMPLE_EVENTS[DAILY_DIGEST])
    event["occurred_at"] = "2024-02-29T00:00:02Z"
    event["payload"].update(
        digest_date="2024-02-29",
        stats={"total": 20, "done": 0, "undone": 20},
        undone_titles=["я"] * 19 + ["я" * 255],
    )
    validators[DAILY_DIGEST].validate(event)


REQUIRED_FIELDS = [
    (event_type, container, field)
    for event_type, sample in SAMPLE_EVENTS.items()
    for container, fields in [("", sample), ("payload", sample["payload"])]
    for field in fields
] + [(DAILY_DIGEST, "payload.stats", field) for field in ("total", "done", "undone")]


@pytest.mark.parametrize("event_type, container, field", REQUIRED_FIELDS)
@pytest.mark.parametrize("omit", [True, False], ids=["missing", "null"])
def test_rejects_missing_and_null_required_fields(
    event_type: str, event: dict, validators: dict, container: str, field: str, omit: bool
) -> None:
    container_path = container.split(".") if container else []
    parent = event
    for key in container_path:
        parent = parent[key]
    if omit:
        del parent[field]
    else:
        parent[field] = None

    with pytest.raises(ValidationError) as error:
        validators[event_type].validate(event)

    assert list(error.value.instance_path) == (container_path if omit else [*container_path, field])


@pytest.mark.parametrize("event_type", SAMPLE_EVENTS)
@pytest.mark.parametrize(
    "field, value",
    [
        ("event_id", "not-a-uuid"),
        ("event_id", 123),
        ("type", "other.event.v1"),
        ("type", 1),
        ("occurred_at", "2026-02-29T10:00:00Z"),
        ("occurred_at", "2026-12-07T10:00:00"),
        ("occurred_at", "2026-12-07T10:00:00+25:00"),
        ("occurred_at", 1),
        ("payload", []),
    ],
)
def test_rejects_invalid_envelope_values(
    event_type: str, event: dict, validators: dict, field: str, value: object
) -> None:
    event[field] = value
    with pytest.raises(ValidationError) as error:
        validators[event_type].validate(event)

    assert list(error.value.instance_path) == [field]


@pytest.mark.parametrize("event_type", SAMPLE_EVENTS)
def test_rejects_different_event_version(event_type: str, event: dict, validators: dict) -> None:
    event["type"] = event_type.removesuffix(".v1") + ".v2"
    with pytest.raises(ValidationError) as error:
        validators[event_type].validate(event)

    assert list(error.value.instance_path) == ["type"]


@pytest.mark.parametrize(
    "event_type, field",
    [
        (TASK_CREATED, "task_id"),
        (TASK_CREATED, "user_id"),
        (TASK_COMPLETED, "task_id"),
        (TASK_COMPLETED, "user_id"),
        (DAILY_DIGEST, "user_id"),
    ],
)
@pytest.mark.parametrize("value", [0, -1, "123", True, 1.5])
def test_rejects_invalid_identifier(
    event_type: str, event: dict, validators: dict, field: str, value: object
) -> None:
    event["payload"][field] = value
    with pytest.raises(ValidationError) as error:
        validators[event_type].validate(event)

    assert list(error.value.instance_path) == ["payload", field]


@pytest.mark.parametrize(
    "event_type, field, value, item_index",
    [
        (TASK_CREATED, "title", "", None),
        (TASK_CREATED, "title", "я" * 256, None),
        (TASK_CREATED, "title", 123, None),
        (TASK_COMPLETED, "completed_at", "yesterday", None),
        (TASK_COMPLETED, "completed_at", "2026-12-07T10:30:00", None),
        (TASK_COMPLETED, "completed_at", 123, None),
        (DAILY_DIGEST, "digest_date", "2026-02-29", None),
        (DAILY_DIGEST, "digest_date", "2026-12-07T00:00:00Z", None),
        (DAILY_DIGEST, "digest_date", 20261207, None),
        (DAILY_DIGEST, "email", "user@", None),
        (DAILY_DIGEST, "email", "not-an-email", None),
        (DAILY_DIGEST, "email", 123, None),
        (DAILY_DIGEST, "stats", [], None),
        (DAILY_DIGEST, "undone_titles", "not an array", None),
        (DAILY_DIGEST, "undone_titles", ["task"] * 21, None),
        (DAILY_DIGEST, "undone_titles", [123], 0),
        (DAILY_DIGEST, "undone_titles", [""], 0),
        (DAILY_DIGEST, "undone_titles", ["я" * 256], 0),
    ],
)
def test_rejects_invalid_payload_values(
    event_type: str,
    event: dict,
    validators: dict,
    field: str,
    value: object,
    item_index: int | None,
) -> None:
    event["payload"][field] = value
    expected_path: list[str | int] = ["payload", field]
    if item_index is not None:
        expected_path.append(item_index)

    with pytest.raises(ValidationError) as error:
        validators[event_type].validate(event)

    assert list(error.value.instance_path) == expected_path


@pytest.mark.parametrize("field", ["total", "done", "undone"])
@pytest.mark.parametrize("value", [-1, 0.5, "1", True])
def test_rejects_invalid_digest_statistics(validators: dict, field: str, value: object) -> None:
    event = deepcopy(SAMPLE_EVENTS[DAILY_DIGEST])
    event["payload"]["stats"][field] = value
    with pytest.raises(ValidationError) as error:
        validators[DAILY_DIGEST].validate(event)

    assert list(error.value.instance_path) == ["payload", "stats", field]


@pytest.mark.parametrize(
    "event_type, path, field, value",
    [
        (TASK_CREATED, (), "schema_version", 1),
        (TASK_COMPLETED, (), "schema_version", 1),
        (DAILY_DIGEST, (), "schema_version", 1),
        (TASK_CREATED, ("payload",), "description", "Extra task data"),
        (TASK_COMPLETED, ("payload",), "is_done", True),
        (DAILY_DIGEST, ("payload",), "task_id", 456),
        (DAILY_DIGEST, ("payload", "stats"), "archived", 1),
    ],
)
def test_rejects_undeclared_properties(
    event_type: str, event: dict, validators: dict, path: tuple[str, ...], field: str, value: object
) -> None:
    parent = event
    for key in path:
        parent = parent[key]
    parent[field] = value

    with pytest.raises(ValidationError) as error:
        validators[event_type].validate(event)

    assert list(error.value.instance_path) == list(path)
