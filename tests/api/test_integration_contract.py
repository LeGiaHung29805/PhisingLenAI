"""The integration target and the mounted FastAPI surface have different lifecycles."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator
from openapi_spec_validator import validate

from phisinglenai.api.context import Confirm, Proposal, Revision, create_context_app
from phisinglenai.api.main import app

SPECS = Path(__file__).resolve().parents[2] / "docs/specs"
API = json.loads((SPECS / "v4.1/ENG02_OpenAPI_v4.1.json").read_text(encoding="utf8"))
EXAMPLES = json.loads(
    (SPECS / "002-hax-postgresql-handover/contracts/examples.json").read_text(encoding="utf8")
)
SCHEMAS = API["components"]["schemas"]
BASE = "/api/v1/phishing"
CONTEXT = BASE + "/assessments/{assessment}/sessions/{session}/context"
PROBES = {("get", BASE + suffix) for suffix in ("/health", "/ready")}


def schema_for(name):
    return Draft202012Validator(
        {"components": API["components"], "$ref": f"#/components/schemas/{name}"},
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    )


def routes(application):
    return {
        (verb, path)
        for path, methods in application.openapi()["paths"].items()
        for verb in methods
    }


def test_openapi_and_access_policy():
    validate(API)
    for path, methods in API["paths"].items():
        for verb, op in methods.items():
            public = (verb, path) in PROBES
            assert (op.get("security", API["security"]) == []) == public
            if not public:
                assert op["x-roles"]
                if path.startswith(BASE + "/"):
                    assert op["x-roles"] == ["USER"]
                else:
                    assert op["security"] == [{"AdminToken": []}]
                    assert "USER" not in op["x-roles"]
            assert op["responses"]["default"] == {"$ref": "#/components/responses/ApiError"}
            if verb == "delete":
                assert any(p["name"] == "Idempotency-Key" and p["in"] == "header" and p["required"]
                           for p in op["parameters"])
            elif verb != "get":
                ref = op["requestBody"]["content"]["application/json"]["schema"]["$ref"]
                fields = SCHEMAS[ref.split("/")[-1]]
                assert fields["additionalProperties"] is False
                if path.endswith("/confirm"):
                    assert set(fields["required"]) == {"request_id", "proposal_id", "revision"}
                elif path.endswith("/batch"):
                    assert fields["properties"]["items"]["items"]["$ref"].endswith("/Input")
                else:
                    assert "idempotency_key" in fields["required"]


def test_runtime_exposes_probes_assessments_trace_detail_and_models():
    # Opening any business route needs an explicit acceptance test.
    mounted = routes(app)
    assert mounted == PROBES | {
        ("get", BASE + "/mira/chat"),
        ("post", BASE + "/analyze"), ("post", BASE + "/analyze/batch"),
        ("get", BASE + "/assessments/{id}"), ("delete", BASE + "/assessments/{id}"),
        ("get", BASE + "/assessments"), ("delete", BASE + "/assessments"),
        ("get", BASE + "/deletions/{id}"), ("post", BASE + "/feedback"),
        ("post", BASE + "/verify/start"), ("post", BASE + "/verify/answer"),
        ("delete", BASE + "/verify/sessions/{id}"),
        ("get", BASE + "/preferences"), ("patch", BASE + "/preferences"),
        ("get", CONTEXT), ("post", CONTEXT + "/proposals"), ("post", CONTEXT + "/confirm"),
        ("delete", CONTEXT),
        ("get", "/api/v1/admin/access"),
        ("get", "/api/v1/admin/users"),
        ("patch", "/api/v1/admin/users/{id}/state"),
        ("put", "/api/v1/admin/users/{id}/roles"),
        ("post", "/api/v1/admin/users/{id}/proposals"),
        ("get", "/api/v1/admin/feedback"),
        ("post", "/api/v1/admin/feedback/{id}/review"),
        ("get", "/api/v1/admin/monitoring/summary"),
        ("get", "/api/v1/admin/monitoring/traces"),
        ("get", "/api/v1/admin/monitoring/compare"),
        ("get", "/api/v1/admin/agentops"),
        ("get", "/api/v1/admin/llmops"),
        ("get", "/api/v1/admin/monitoring/incidents"),
        ("post", "/api/v1/admin/monitoring/incidents/{id}/transition"),
        ("get", "/api/v1/admin/monitoring/controls"),
        ("post", "/api/v1/admin/monitoring/controls"),
        ("get", "/api/v1/admin/audit-events"),
        ("get", "/api/v1/admin/ml/runs"),
        ("get", "/api/v1/admin/monitoring/quality"),
        ("post", "/api/v1/admin/monitoring/exports"),
        ("get", "/api/v1/admin/monitoring/exports/{id}"),
        ("get", "/api/v1/admin/monitoring/exports/{id}/download"),
        ("get", "/api/v1/admin/monitoring/traces/{id}"),
        ("get", "/api/v1/admin/knowledge/gaps"),
        ("get", "/api/v1/admin/models"), ("post", "/api/v1/admin/models/promote"),
        ("post", "/api/v1/admin/rollback"),
        ("get", BASE + "/releases/current"),
        ("get", "/api/v1/context/cards"), ("post", "/api/v1/context/decision"),
        ("get", "/api/v1/admin/collection/jobs"), ("post", "/api/v1/admin/collection/jobs"),
        ("post", "/api/v1/admin/collection/jobs/{id}/stop"),
        ("get", "/api/v1/admin/sources"), ("post", "/api/v1/admin/sources"),
        ("patch", "/api/v1/admin/sources/{id}"), ("get", "/api/v1/admin/knowledge/releases"),
        ("post", "/api/v1/admin/knowledge/drafts"), ("post", "/api/v1/admin/knowledge/review"),
        ("post", "/api/v1/admin/knowledge/publish"), ("post", "/api/v1/admin/knowledge/revoke"),
    }
    assert app.version == API["info"]["version"]
    assert all(verb in API["paths"][path] for verb, path in mounted)
    response = TestClient(app).get(BASE + "/health")
    assert response.status_code == 200
    schema_for("Status").validate(response.json())
    assert response.json() == {"status": "ok"}
    assert response.headers["x-trace-id"]
    unready = TestClient(app).get(BASE + "/ready")
    assert unready.status_code == 503
    schema_for("Error").validate(unready.json())
    assert unready.headers["x-trace-id"] == unready.json()["trace_id"]
    assert "503" in API["paths"][BASE + "/ready"]["get"]["responses"]
    assert "202" in API["paths"][BASE + "/feedback"]["post"]["responses"]


def test_context_app_agrees_with_public_prefix_and_request_types():
    subapp = create_context_app(lambda: None, lambda _: None)
    local = {(verb.lower(), BASE + r.path) for r in subapp.routes for verb in r.methods}
    target = {(verb, p) for p, methods in API["paths"].items() if p.startswith(CONTEXT) for verb in methods}
    assert local == target
    for name, model in [("ContextProposal", Proposal), ("ContextConfirm", Confirm), ("ContextDelete", Revision)]:
        public_fields = SCHEMAS[name]["properties"]
        # The future public adapter consumes the extra proposal key before calling P0.
        extra = {"idempotency_key"} if name == "ContextProposal" else set()
        assert set(public_fields) == set(model.model_fields) | extra
        if name in EXAMPLES:
            model.model_validate({key: val for key, val in EXAMPLES[name].items() if key not in extra})


@pytest.mark.parametrize("name", EXAMPLES)
def test_examples(name):
    schema_for(name).validate(EXAMPLES[name])


@pytest.mark.parametrize(("name", "patch"), [
    ("Input", {"html": "", "snapshot_ref": "both"}),
    ("Input", {"owner_id": "client"}),
    ("Input", {"url": "https://user:pw@example.invalid"}),
    ("Input", {"idempotency_key": ""}),
    ("Assessment", {"p2_shadow": 0.81}),
    ("Assessment", {"p1": {"score": 1.5, "level": "HIGH"}}),
    ("Session", {"pending_question_id": None}),
    ("Session", {"p2_shadow": 0.32}),
    ("Answer", {"skip": True}),
    ("ContextConfirm", {"request_id": "invalid"}),
    ("ContextProposal", {"p1": 0.1}),
    ("PreferencePatch", {"owner": "other"}),
    ("Feedback", {"target": "free text"}),
    ("Error", {"detail": "body"}),
    ("Trace", {"llm_calls": [{"purpose": "EXPLAIN", "version": 1, "status": "SENT"}] * 2}),
])
def test_rejects_invalid_contracts(name, patch):
    assert not schema_for(name).is_valid(EXAMPLES[name] | patch)


def test_batch_limits_and_abstention():
    batch = schema_for("Batch")
    assert batch.is_valid({"items": [EXAMPLES["Input"]] * 100})
    assert not batch.is_valid({"items": [EXAMPLES["Input"]] * 101})
    abstain = EXAMPLES["Assessment"]["labels"][0]
    assert not schema_for("Label").is_valid(abstain | {"score": 0})
