from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json

import pytest

from phisingml.datasets import import_sources as sources
from phisingml.datasets.annotation import LABELS, Review, adjudicate


def test_quarantine_and_recheck_before_processing(tmp_path, monkeypatch):
    source = dict(source=sources.REPO, revision=sources.REV, license="CC-BY-4.0",
                  license_status="APPROVED", label_map={"benign": 0, "phish": 1})
    shard = "train-000.parquet"
    blob = b"fixture" * 200000
    monkeypatch.setattr(sources, "registry", lambda: {shard: sha256(blob).hexdigest()})
    for name in ("test-000.parquet", "../train-000.parquet"):
        with pytest.raises(ValueError):
            sources.receive_training_shard(BytesIO(blob), name, tmp_path, source=source)
    for data, metadata, expected in [
        (blob, source | {"label_map": {"target": 1}}, "PENDING"),
        (blob, source | {"license_status": "REJECTED"}, "PENDING"),
        (b"corrupt", source, "REJECTED"), (blob, source, "APPROVED")
    ]:
        receipt = sources.receive_training_shard(BytesIO(data), shard, tmp_path, source=metadata)
        info = json.loads(receipt.read_bytes())
        assert info["license_status"] == expected and info["checksum"] == sha256(data).hexdigest()
        if expected != "APPROVED":
            with pytest.raises(ValueError):
                sources.approved_training_shard(receipt, source=source)
        else:
            path = sources.approved_training_shard(receipt, source=source)
            assert path.read_bytes() == data
            with pytest.raises(ValueError):
                sources.approved_training_shard(receipt, source=source | {"license_status": "REJECTED"})
            path.write_bytes(b"changed")
            with pytest.raises(ValueError):
                sources.approved_training_shard(receipt, source=source)


def test_freeze_keeps_author_and_transitive_duplicates_isolated():
    import pandas as pd
    from phisingml.datasets.split_groups import freeze, check

    rows = [dict(domain=str(i), cluster=str(i), snapshot_id=str(i), content_hash=str(i),
                 url_hash=str(i), label=i % 2, error="", author=False, shard="dev") for i in range(120)]
    rows[0].update(author=True)
    rows[1].update(domain="0")
    rows[2].update(cluster="1")
    rows[4].update(content_hash="3")
    rows[7].update(url_hash="5")
    df, rejected = freeze(pd.DataFrame(rows))
    assert dict(zip(rejected.snapshot_id, rejected.reason)) == {
        "1": "author_overlap", "2": "author_overlap", "3": "conflict", "4": "conflict", "7": "duplicate"}
    assert df.loc[df.author, "split"].tolist() == ["AUTHOR_TEST"]
    assert set(df.split) == {"train", "calibration", "validation", "test", "AUTHOR_TEST"}
    check(df)
    pd.testing.assert_frame_equal(df, freeze(pd.DataFrame(rows))[0])


def test_blind_review_unknown_support_disagreement_and_adjudication():
    samples = [f"synthetic-{i}" for i in range(100)]
    rows = [Review(sample, label, reviewer, "UNKNOWN" if label == "T07" else "YES",
                   "p", "text", adjudicated=reviewer == "c")
            for label in LABELS for sample in samples for reviewer in ("a", "b", "c")]

    def process(records):
        return adjudicate(samples, records, round_number=1, verify=lambda s, loc, text: text == "text")

    report, values = process(rows)
    assert report["T07"]["support"]["UNKNOWN"] == 100 and report["T07"]["kappa"] is None
    assert values[samples[0], "T07"] is None and values[samples[0], "T01"] == 1
    for bad in [rows[:-1], [replace(rows[0], reviewer="c"), *rows[1:]],
                [replace(rows[0], excerpt="wrong"), *rows[1:]]]:
        with pytest.raises(ValueError):
            process(bad)
    for i in range(15):
        rows[3*i] = replace(rows[3*i], value="NO")
    assert process(rows)[1] is not None
    rows[45] = replace(rows[45], value="NO")
    report, masked = process(rows)
    assert report["T01"]["disagreements"] == 16 and report["T01"]["kappa"] == 0
    assert report["T01"]["review_again"] and masked is None
