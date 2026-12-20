"""Offline ASGI application factory for G2 replay on trusted local bundles."""
from hashlib import sha256
import json
from math import isclose

from fastapi import FastAPI, HTTPException, Request
import numpy as np
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from eval.ml.audit_baseline import replay
from eval.xai.validate_evidence import contributions
from phisinglenai.evidence.locators import locator
from phisinglenai.features.extractor import snapshot_features
from phisinglenai.features.web import normalize

BODY_LIMIT = 4 * 1024 * 1024


class ReplayInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    url: str = Field(max_length=16384)
    html: str | None = None
    explain: bool = True


def snapshot_key(url, html):
    normalized, _ = normalize(url)
    content = None if html is None else sha256(html.encode()).hexdigest()
    payload = json.dumps([normalized, content], ensure_ascii=False).encode()
    return sha256(payload).hexdigest()


def explain(bundle, row, features, snapshot, url, html):
    vector = row[:, bundle["columns"]]
    signed, _ = contributions(bundle["model"], vector)
    terms = signed[0, :-1]
    leading = np.argsort(-np.abs(terms), kind="stable")[:5]
    evidence = []
    top = []
    for rank, index in enumerate(leading, 1):
        feature = bundle["names"][index]
        term = {"feature": feature, "contribution": float(terms[index]), "evidence_id": None}
        position = locator(feature, url, html or "")
        if position is not None:
            location, value = position
            if not isclose(value, features[feature], rel_tol=1e-6, abs_tol=1e-8):
                raise ValueError("Incorrect locator values")
            evidence_id = f"E{rank:02d}"
            term["evidence_id"] = evidence_id
            evidence.append({"id": evidence_id, "snapshot_id": snapshot,
                             "locator": location, "feature": feature, "value": value})
        top.append(term)
    return {
        "scale": "raw_margin",
        "base": float(signed[0, -1]),
        "output": float(signed[0].sum()),
        "remainder": float(terms.sum() - terms[leading].sum()),
        "top": top,
    }, evidence


def create_app(bundles):
    app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

    @app.post("/research/replay")
    async def replay_snapshot(request: Request):
        body = bytearray()
        async for chunk in request.stream():
            if len(body) + len(chunk) > BODY_LIMIT:
                raise HTTPException(status_code=413, detail="snapshot body too large")
            body.extend(chunk)
        try:
            item = ReplayInput.model_validate_json(body)
            features, reason = snapshot_features(item.url, item.html)
            snapshot = snapshot_key(item.url, item.html)
        except (ValidationError, ValueError, UnicodeError):
            raise HTTPException(status_code=422, detail="invalid snapshot") from None
        route = "B1" if reason else "B3"
        bundle = bundles[route]
        row = np.array([list(features.values())], dtype=np.float32)
        p = float(replay(bundle, row)[0])
        t = float(bundle["threshold"])
        attribution, evidence = None, []
        if item.explain:
            attribution, evidence = explain(bundle, row, features, snapshot, item.url, item.html)
        return {
            "snapshot_id": snapshot, "mode": route, "fallback_reason": reason,
            "probability": p, "threshold": t, "alert": p >= t,
            "attribution": attribution, "evidence": evidence,
        }

    return app
