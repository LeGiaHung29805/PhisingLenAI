"""Review every contract operation. A gap must stay visible until its own task lands."""

import json
import re
from hashlib import sha256
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from phisinglenai.api.main import app
from tests.api.test_integration_contract import API, PROBES, routes, schema_for
from tests.integration.test_database import FIXTURES

DEFERRED = {
    ("get", "/api/v1/context/cards"): "T032",
    ("post", "/api/v1/context/decision"): "T032",
    ("get", "/api/v1/admin/collection/jobs"): "T033",
    ("post", "/api/v1/admin/collection/jobs"): "T033",
    ("post", "/api/v1/admin/collection/jobs/{id}/stop"): "T033",
}
DECLARED = {(verb, path) for path, operations in API["paths"].items() for verb in operations}


def test_manifest_and_deployment_scope():
    spec = json.loads((FIXTURES / "fixture-manifest.json").read_bytes())
    assert spec["synthetic"] is True
    assert (spec["n_samples"], spec["n_annotations"], spec["n_scenarios"]) == (6, 42, 26)
    seed = (FIXTURES / "002_seed.sql").read_text(encoding="utf8")
    assert sha256(seed.encode()).hexdigest() == spec["seed_sql_sha256"]
    mounted = routes(app)
    assert len(DECLARED) == 60 and DECLARED - mounted == set(DEFERRED)
    assert not mounted - DECLARED
    assert len([p for _, p in mounted if p.startswith("/api/v1/admin/")]) == 35


@pytest.mark.parametrize("verb,path", sorted(DECLARED))
def test_anonymous_contract_boundary(verb, path):
    url = re.sub(r"\{[^}]+\}", lambda _: str(uuid4()), path)
    spec = API["paths"][path][verb]
    with TestClient(app) as client:
        response = client.request(verb, url)
    if (verb, path) in DEFERRED:
        assert response.status_code == 404 and (verb, path) not in routes(app)
    elif (verb, path) in PROBES:
        assert response.status_code in ((200,) if path.endswith("/health") else (200, 503))
    else:
        assert spec["x-roles"] and response.status_code == 401
        schema_for("Error").validate(response.json())
        assert response.json()["trace_id"] == response.headers["x-trace-id"]
        assert "no-store" in response.headers["cache-control"]
