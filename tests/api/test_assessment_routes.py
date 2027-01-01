"""HTTP validation and item isolation, independent of the model and PostgreSQL."""
from contextlib import nullcontext
import json
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.exc import SQLAlchemyError

from phisinglenai.api.dependencies import Principal
from phisinglenai.api.errors import Failure
from phisinglenai.api.main import BASE, create_app
from phisinglenai.api.routes import assessments
from phisinglenai.api.settings import Settings
from tests.api.test_integration_contract import EXAMPLES, schema_for

PATH = BASE + "/analyze"
INPUT = {"url": "https://private.example/?secret=secret-input", "idempotency_key": "secret-key"}


@pytest.fixture
def authorized():
    app = create_app(Settings(env="test"))
    principal = Principal(uuid4(), "USER")
    app.dependency_overrides[assessments.user] = lambda: principal
    app.state.assessments = Mock(spec=app.state.assessments)
    with TestClient(app) as client:
        yield client, app.state.assessments, principal


def test_input_contract_and_dispatch(authorized):
    client, service, principal = authorized
    service.analyze.return_value = EXAMPLES["Assessment"]
    for extras in ({}, {"html": "", "include_explanation": True}, {"snapshot_ref": str(uuid4())}):
        response = client.post(PATH, json=INPUT | extras)
        assert response.status_code == 200
        args, kwargs = service.analyze.call_args
        assert args[0] == principal and str(args[1].trace_id) == response.headers["x-trace-id"]
        assert kwargs == dict(INPUT, html=None, snapshot_ref=None, include_explanation=False) | extras
    resource = uuid4()
    service.get.return_value = EXAMPLES["Assessment"]
    assert client.get(BASE + f"/assessments/{resource}").status_code == 200
    assert service.get.call_args.args[2] == resource
    assert client.get(BASE + "/assessments/secret-input").status_code == 422
    assert service.get.call_count == 1


@pytest.mark.parametrize("update", [
    {"owner": "secret-input"}, {"url": "file:///secret-input"}, {"url": "https://user:pw@example.com"},
    {"html": None}, {"snapshot_ref": None}, {"html": "", "snapshot_ref": "secret-input"},
    {"snapshot_ref": ""}, {"idempotency_key": " "}, {"idempotency_key": "a" * 201},
    {"idempotency_key": "a\0b"}, {"include_explanation": "false"}, {"include_explanation": 1},
])
def test_strict_validation_never_echoes_input(authorized, update, capsys):
    client, service, _ = authorized
    response = client.post(PATH, json=INPUT | update)
    assert response.status_code == 422
    schema_for("Error").validate(response.json())
    assert response.json()["trace_id"] == response.headers["x-trace-id"]
    assert "secret" not in response.text + capsys.readouterr().out
    service.analyze.assert_not_called()


@pytest.mark.parametrize("envelope", [
    {}, {"items": []}, {"items": [INPUT] * 101}, {"items": [INPUT], "owner_id": "other"},
])
def test_batch_boundaries_reject_before_dispatch(authorized, envelope):
    client, service, _ = authorized
    response = client.post(PATH + "/batch", json=envelope)
    assert response.status_code == 422
    service.analyze.assert_not_called()


def test_item_failures_and_traces_are_independent(authorized, monkeypatch, capsys):
    client, service, principal = authorized
    client.app.state.database = SimpleNamespace(engine=SimpleNamespace(begin=nullcontext))
    check, charge = Mock(), Mock()
    monkeypatch.setattr(assessments, "check_active", check)
    monkeypatch.setattr(assessments, "charge", charge)
    service.analyze.side_effect = [
        Failure(409, retry_after=5), SQLAlchemyError("secret-db"), OSError("secret-store"),
        RuntimeError("secret-error"), EXAMPLES["Assessment"],
    ]
    data = [None, *[INPUT | {"idempotency_key": f"secret-{i}"} for i in range(5)]]
    response = client.post(PATH + "/batch", json={"items": data})
    assert response.status_code == 200
    schema_for("Results").validate(response.json())
    items = response.json()["results"]
    assert [item["index"] for item in items] == list(range(6))
    assert [item["error"]["code"] for item in items[:-1]] == [
        "INVALID_REQUEST", "REQUEST_IN_PROGRESS", "UNAVAILABLE", "UNAVAILABLE", "INTERNAL_ERROR",
    ]
    assert items[1]["error"]["retryable"]
    result = items[-1]["result"]
    schema_for("MiraSafety").validate(result["safety"])
    assert result["safety"]["source"] == "phishing"
    assert result == {**EXAMPLES["Assessment"], "safety": result["safety"]}
    assert "safety" not in EXAMPLES["Assessment"]
    assert check.call_count == charge.call_count == 5
    assert all(call.args[1] == principal.id for call in charge.call_args_list)
    logs = capsys.readouterr().out
    assert "secret" not in response.text + logs
    events = [json.loads(line) for line in logs.splitlines()]
    starts = [row for row in events if row["stage"] == "request_received"]
    assert len({UUID(row["trace_id"]) for row in starts}) == 7
    assert starts[0]["trace_id"] == response.headers["x-trace-id"]
    assert [row["trace_id"] for row in starts[1:-1]] == [item["error"]["trace_id"] for item in items[:-1]]
    assert [row["data_redacted"]["item_index"] for row in starts[1:]] == list(range(6))
    assert all(row["data_redacted"]["batch_trace_id"] == starts[0]["trace_id"] for row in starts[1:])
    assert [row["data_redacted"]["http_status"] for row in events if row["stage"] == "request_finished"] == [
        422, 409, 503, 503, 500, 200, 200,
    ]
