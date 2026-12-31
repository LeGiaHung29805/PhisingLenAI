"""Offline audit of run016 on the labelled PhreshPhish pilot validation split only."""
import argparse
import json
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from phisinglenai.features.extractor import snapshot_features
from phisinglenai.features.schema import A, NAMES
from phisinglenai.features.web import normalize
from phisinglenai.inference.bundle import Manifest, digest, load
from phisinglenai.snapshots.normalizer import normalize as api_normalize
from phisinglenai.snapshots.parser import PARSER_VERSION, parse
from scripts.pack_m5_016 import CALIBRATION, WEIGHTS


# The pilot files also contain other splits. Load only validation rows and
# their labels, never materialize the internal test set or the author's test.
PINS = {
    "samples.parquet": "0b4ceeea8dbbb2d21360453127e044f141ae581aac46ce154efc9342c0a94e48",
    "labels.parquet": "0d3d6c428e6cd945fb0b56a47d0093a0d1f97939d694c328696083e952d35759",
    "splits.csv": "080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44",
}


def require(condition):
    if not condition:
        raise ValueError("Unexpected pilot data or model identity")


def frozen(root, mode):
    raw = (root / f"run016-{mode}/manifest.json").read_bytes()
    manifest = Manifest.model_validate_json(raw)
    cal = (root / "calibration.json").read_bytes()
    require(digest(cal) == CALIBRATION and manifest.weights_sha256 == WEIGHTS[mode])
    source = json.loads(cal)
    require(manifest.threshold == source["thresholds"][mode.lower()])
    require(manifest.calibration.model_dump() == source[mode])
    return load(root, manifest.identity(digest(raw)), "replay")


def validation(pilot, raw):
    for name, checksum in PINS.items():
        require(digest((pilot / name).read_bytes()) == checksum)
    samples = pq.read_table(pilot / "samples.parquet", filters=[("split", "=", "validation")])
    rows = {row["snapshot_id"]: row for row in samples.to_pylist()}
    require(len(rows) == 1554 and len(set(samples["group_id"].to_pylist())) == 1314)
    labels = pq.read_table(pilot / "labels.parquet", filters=[("snapshot_id", "in", list(rows))])
    truth = dict(zip(labels["snapshot_id"].to_pylist(), labels["label"].to_pylist(), strict=True))
    require(truth.keys() == rows.keys() and sum(truth.values()) == 613)
    # Accept the six train shards or their validation-only projections.
    # Verify both payload hashes against the pinned split before inference.
    for shard in sorted(set(samples["shard"].to_pylist())):
        require(shard.startswith("train-"))
        with pq.ParquetFile(raw / shard) as source:
            for batch in source.iter_batches(batch_size=128, columns=["sha256", "url", "html"]):
                for i, key in enumerate(batch["sha256"].to_pylist()):
                    if key not in rows:
                        continue
                    row = rows.pop(key)
                    url, html = batch["url"][i].as_py(), batch["html"][i].as_py()
                    body = (html or "").encode()
                    require(row["shard"] == shard and row["url_hash"] == digest(normalize(url)[0].encode()))
                    require(row["content_hash"] == (digest(body) if body.strip() else ""))
                    yield truth[key], row, url, html
    require(not rows)


def metrics(y, positive, mask):
    y, positive = y[mask], positive[mask]
    tp, fp = int(sum(positive & y)), int(sum(positive & ~y))
    p, n = int(y.sum()), int((~y).sum())
    return dict(n=p+n, tp=tp, fn=p-tp, fp=fp, tn=n-fp,
                recall=tp/p if p else None, fpr=fp/n if n else None)

NAVIGATION = '<html><head><title>Example</title></head><body><main><p>News</p><a href="/">Home</a></main><footer>Example</footer></body></html>'


def audit(pilot, raw, models):
    b1, b3 = frozen(models, "B1"), frozen(models, "B3")
    cut1, cut3 = b1.manifest.threshold, b3.manifest.threshold
    rows = []
    stress = []
    # Paired sensitivity check only. The original labels do not describe
    # a synthetic document, so do not mix these counts into validation.
    sample_b3 = parse(NAVIGATION).reason == "HTML_OK"
    for label, row, url, html in validation(pilot, raw):
        x = row["features"]
        require(len(x) == row["coverage"] and len(x) in (28, 62))
        full = len(x) == 62
        eligible = parse(html).reason == "HTML_OK"
        require(not eligible or full)
        p1 = b1.score(url, dict(zip(A, x[:28], strict=True)))
        p3 = b3.score(url, dict(zip(NAMES, x, strict=True))) if full else None
        try:
            canonical = api_normalize(url).canonical
        except ValueError:
            accepted = False
        else:
            accepted = True
            serving, _ = snapshot_features(canonical, html if eligible else None)
            np.testing.assert_array_equal(np.asarray(list(serving.values()), dtype="float32"),
                                          np.asarray(x[:len(serving)], dtype="float32"))
        synthetic, _ = snapshot_features(url, NAVIGATION)
        fragment_score = b3.score(url, synthetic)
        stress.append((p1 >= cut1, fragment_score >= cut3, fragment_score >= 0.85))
        rows.append((label, full, eligible, p1 >= cut1, full and p3 >= cut3,
                     full and x[28] <= 512, row["lang"] == "vi", accepted))
    y, full, eligible, one, three, tiny, vi, valid = np.asarray(rows, dtype=bool).T
    require(full.sum() == 1543)
    all_rows = np.ones_like(y)
    routed = np.where(eligible, three, one)
    url_alert, fragment_alert, critical = np.array(stress, dtype=bool).T
    return {
        "navigation_stress": {
            "bytes": len(NAVIGATION.encode()),
            "n": len(stress),
            "forced_b3_critical": int(critical.sum()),
            "forced_b3_positive": int(fragment_alert.sum()),
            "url_positive": int(url_alert.sum()),
            "added_over_url": int((fragment_alert & ~url_alert).sum()),
            "removed_over_url": int((url_alert & ~fragment_alert).sum()),
            "selected": "B3" if sample_b3 else "B1",
        },
        "parser": PARSER_VERSION,
        "thresholds": [cut1, cut3],
        "B1": metrics(y, one, all_rows),
        "B3_original": metrics(y, three, full),
        "original": metrics(y, np.where(full, three, one), all_rows),
        "B3": metrics(y, three, eligible),
        "fallback": metrics(y, one, ~eligible),
        "routed": metrics(y, routed, all_rows),
        "api_valid": metrics(y, routed, valid),
        "api_rejected": {"n": int((~valid).sum()), "positive": int(y[~valid].sum())},
        "tiny": metrics(y, routed, tiny),
        "vn_by_lang": metrics(y, routed, vi),
        "vn_by_lang_B1": metrics(y, one, vi),
        "rerouted": metrics(y, routed, full & ~eligible),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("pilot", "raw", "models"):
        cli.add_argument("--" + arg, type=Path, required=True)
    print(json.dumps(audit(**vars(cli.parse_args())), indent=2))
