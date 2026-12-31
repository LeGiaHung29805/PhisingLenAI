"""Replay development snapshots over an in-process HTTP transport and verify E-IDs."""
import argparse
import asyncio
import json
from pathlib import Path
from time import perf_counter

import httpx
import numpy as np
from threadpoolctl import threadpool_limits

from eval.ml.audit_baseline import replay
from eval.ml.g2_calibration import trustworthy_bundle
from eval.xai.replay_api import BODY_LIMIT, create_app, snapshot_key
from eval.xai.validate_evidence import file_cases
from phisinglenai.evidence.locators import locator
from phisinglenai.features.extractor import snapshot_features
from phisinglenai.features.schema import HTML_LIMIT
from phisingml.training.ablation import source_from_baseline
from phisingml.training.train_baselines import THREADS, load, save


def check(body, url, html, probability):
    assert body["snapshot_id"] == snapshot_key(url, html)
    np.testing.assert_allclose(body["probability"], probability, atol=1e-6, rtol=0)
    assert body["alert"] == (probability >= body["threshold"])
    features, reason = snapshot_features(url, html)
    assert body["fallback_reason"] == reason
    assert body["mode"] == ("B1" if reason else "B3")
    parts = body["attribution"]
    evidence = {entry["id"]: entry for entry in body["evidence"]}
    top = parts["top"]
    assert len(evidence) == len(body["evidence"])
    assert {item["evidence_id"] for item in top if item["evidence_id"]} == set(evidence)
    np.testing.assert_allclose(
        parts["base"] + parts["remainder"] + sum(item["contribution"] for item in top),
        parts["output"], atol=1e-5, rtol=0,
    )
    for entry in evidence.values():
        assert entry["snapshot_id"] == body["snapshot_id"]
        place, expected = locator(entry["feature"], url, html or "")
        assert entry["locator"] == place
        np.testing.assert_allclose(entry["value"], expected, atol=1e-6, rtol=1e-6)
        np.testing.assert_allclose(entry["value"], features[entry["feature"]], atol=1e-6, rtol=1e-6)
    return len(evidence), len(top)


async def run(baseline, tuned, out):
    br, source = source_from_baseline(baseline)
    meta, frame, x = load(source)
    tuning = json.loads((tuned / "run.json").read_bytes())
    if tuning["split_hash"] != br["split_hash"]:
        raise ValueError("Wrong split")
    bundle_ids = {"B1": "B1-XGBoost", "B3": "B3-CatBoost"}
    bundles = {
        route: trustworthy_bundle(tuned / f"{name}.joblib",
                                    tuning["models"][name]["validation"]["sha256"])
        for route, name in bundle_ids.items()
    }
    val = frame.split.eq("validation").to_numpy()
    frame = frame[val].reset_index(drop=True)
    x = x[val]
    matched = frame.coverage.eq(62).to_numpy()
    y = frame.label.to_numpy(dtype=bool)
    p3 = np.zeros(len(frame))
    p3[matched] = replay(bundles["B3"], x[matched])
    p1 = replay(bundles["B1"], x)
    predicted = p3 >= bundles["B3"]["threshold"]
    paired_cases = {}
    for name, truth, decision in (("TP", True, True), ("FP", False, True),
                                  ("TN", False, False), ("FN", True, False)):
        for i in np.flatnonzero(matched & (y == truth) & (predicted == decision))[:5]:
            paired_cases[int(i)] = name
    fallback = set(map(int, np.flatnonzero(~matched)))
    snapshots = file_cases(frame, set(paired_cases) | fallback, meta["hashes"])
    replay_report = {k: {"verified": 0, "top": 0, "times": [], "cases": 0} for k in bundles}
    transport = httpx.ASGITransport(app=create_app(bundles))
    async with httpx.AsyncClient(transport=transport, base_url="http://research.local") as client:
        for i, snapshot in snapshots.items():
            url = snapshot["url"]
            variants = [("B1", None, p1[i])]
            if i in paired_cases:
                variants.append(("B3", snapshot["html"], p3[i]))
            for route, html, p in variants:
                payload = {"url": url, "html": html}
                for repeat in range(6):
                    start = perf_counter()
                    response = await client.post("/research/replay", json=payload)
                    elapsed = (perf_counter() - start) * 1000
                    if response.status_code != 200:
                        raise ValueError("Unexpected replay response")
                    result = response.json()
                    stats = replay_report[route]
                    if repeat == 0:
                        evidence, top = check(result, url, html, p)
                        stats["verified"] += evidence
                        stats["top"] += top
                        stats["cases"] += 1
                        first = result
                    else:
                        assert result == first
                        stats["times"].append(elapsed)

        safe_url = "https://example.invalid/path"
        bad = await client.post("/research/replay", json={"url": "SENSITIVE_INPUT_MARKER"})
        assert bad.status_code == 422 and "SENSITIVE_INPUT_MARKER" not in bad.text
        over = await client.post("/research/replay", content=b" " * (BODY_LIMIT + 1))
        assert over.status_code == 413
        too_long = await client.post(
            "/research/replay",
            json={"url": safe_url, "html": "a" * (HTML_LIMIT + 1), "explain": False},
        )
        assert too_long.status_code == 200
        assert too_long.json()["fallback_reason"] == "HTML_TOO_LARGE"
        assert too_long.json()["mode"] == "B1"
        assert too_long.json()["attribution"] is None
    for stats in replay_report.values():
        times = stats.pop("times")
        stats["timed_requests"] = len(times)
        stats["p95_ms"] = float(np.quantile(times, .95))
    result = {"run": tuned.name, "split_hash": br["split_hash"], "measurement": "ASGI in-process",
              "b3_sample_strata": {k: list(paired_cases.values()).count(k) for k in ("TP", "FP", "TN", "FN")},
              "natural_fallback_samples": len(fallback), "routes": replay_report}
    save(out, result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    for field in ("baseline", "tuned", "out"):
        args.add_argument(field, type=Path)
    options = args.parse_args()
    with threadpool_limits(limits=THREADS):
        asyncio.run(run(options.baseline, options.tuned, options.out))
