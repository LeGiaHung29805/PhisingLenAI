import asyncio

import httpx
import numpy as np
import pytest

pytest.importorskip("xgboost")

from eval.xai import replay_api
from phisinglenai.features.schema import A, NAMES
from phisingml.training.vietnam_development import vector


def test_vietnam_vector_is_invariant_to_recorded_scheme():
    unknown = vector("example.vn/payment?ref=123")
    np.testing.assert_array_equal(unknown, vector("http://example.vn/payment?ref=123"))
    np.testing.assert_array_equal(unknown, vector("https://example.vn/payment?ref=123"))


def test_research_replay_links_evidence_without_reflecting_url(monkeypatch):
    bundles = {mode: {"columns": list(range(len(names))), "names": names, "threshold": .75}
               for mode, names in {"B1": A, "B3": NAMES}.items()}
    monkeypatch.setattr(replay_api, "replay", lambda bundle, x: np.array([.8]))

    def signed_margins(model, x):
        terms = np.zeros((1, len(A) + 1))
        terms[0, A.index("path_length")] = 1.
        return terms, 0.

    bundles["B1"]["model"] = object()
    monkeypatch.setattr(replay_api, "contributions", signed_margins)
    url = "https://example.invalid/reset?token=private-marker"
    async def request_cases():
        transport = httpx.ASGITransport(app=replay_api.create_app(bundles))
        async with httpx.AsyncClient(transport=transport, base_url="http://research.local") as client:
            response = await client.post("/research/replay", json={"url": url})
            error = await client.post("/research/replay", json={"url": "private-marker"})
        return response, error

    response, error = asyncio.run(request_cases())
    assert response.status_code == 200
    payload = response.json()
    assert payload["alert"]
    assert payload["mode"] == "B1"
    assert payload["evidence"][0]["snapshot_id"] == payload["snapshot_id"]
    assert payload["evidence"][0]["locator"] == "url.path"
    assert payload["attribution"]["top"][0]["evidence_id"] == payload["evidence"][0]["id"]
    assert "private-marker" not in response.text
    assert error.status_code == 422
    assert "private-marker" not in error.text
