"""Exercise both the metadata-only replay and the exact Git snapshot bundle."""

import gzip
import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import pytest

from eval.agents.v1_quality import contract as c
from eval.agents.v1_quality import replay as r
from eval.agents.v1_quality import verify_sources as bundle


def test_public_cli_recalculates_locked_rag_and_reports_failed_targets():
    proc = subprocess.run(
        [sys.executable, "-B", "-S", "-X", "utf8", "-m", r.__name__, "--gate"],
        cwd=c.ROOT, capture_output=True, encoding="utf8", timeout=120,
    )
    assert proc.returncode in (0, 2), proc.stderr
    data = json.loads(proc.stdout)
    assert data["mode"] == "public_replay"
    assert data["raw_files_verified_here"] == data["llm_calls"] == 0
    assert data["sources"] is None and not data["publishable"]
    assert data["families"] == 240 and data["dialogs"] == 480
    assert proc.returncode == (0 if all(data["rag_checks"].values()) else 2)
    reference = c.read(c.HERE / "baseline/result.json")
    assert data["matches_reference"] == (data["results_sha256"] == r.result_digest(reference))
    assert data["same_candidate"] == (r.digest(c.candidate()) == c.read(r.RECEIPT)["candidate_sha256"])
    if data["same_candidate"]:
        assert data["matches_reference"]
        assert data["retrieval"] == reference["archive"]["retrieval"]
        assert data["safety"] == {"count": 33, "failed": []}
        assert data["rag_checks"] == {k: reference["gates"][k] for k in r.RAG_GATES}


def test_receipt_covers_individual_answers():
    reference = c.read(c.HERE / "baseline/result.json")
    saved = c.read(r.RECEIPT)["results_sha256"]
    assert r.result_digest(reference) == saved
    mark = next(iter(reference["cases"]["archive"].values()))["marks"][0]
    mark["joint"] = not mark["joint"]
    assert r.result_digest(reference) != saved


def test_replay_respects_withdrawal_and_cannot_promote_live_index():
    replay = r.ReplayIndex()
    live = r.Index()
    assert r.edition(replay) == c.read(r.RECEIPT)["edition"]
    assert not replay.verified and not live.verified
    for key, claims in replay.claims.items():
        assert all(b["level"] == "GAP" for b in live.retrieve(*key)[1])
        for loc in (loc for claim in claims for loc in claim["locators"]):
            dropped = deepcopy(replay)
            dropped.revoke(loc["source"])
            assert dropped.retrieve(*key) is None
            assert replay.retrieve(*key) is not None
    replay.active = False
    assert not any(replay.retrieve(*key) for key in replay.claims)


def test_tampering_stops_before_scoring(tmp_path, monkeypatch):
    receipt = c.read(r.RECEIPT)
    receipt["edition"]["lookups"].popitem()
    with pytest.raises(ValueError, match="metadata or lookups"):
        r.replay(receipt)
    other = tmp_path / "changed.json"
    other.write_text(json.dumps(receipt), encoding="utf8")
    monkeypatch.setattr(r, "RECEIPT", other)
    with pytest.raises(ValueError, match="Changed replay receipt"):
        r.run()


@pytest.mark.parametrize("corrupt", [False, True])
def test_requested_archive_cannot_downgrade_to_public(tmp_path, corrupt):
    if corrupt:
        (tmp_path / "A01.html.gz").write_bytes(gzip.compress(b"changed"))
    proc = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-m", r.__name__, "--snapshots", str(tmp_path)],
        cwd=c.ROOT, capture_output=True, encoding="utf8", timeout=60,
    )
    assert proc.returncode == 1
    assert ("snapshot drift" if corrupt else "A01.html.gz") in proc.stderr
    assert not proc.stdout


def test_bundled_cli_verifies_originals_before_scoring():
    proc = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-m", r.__name__, "--bundled"],
        cwd=c.ROOT, capture_output=True, encoding="utf8", timeout=120,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["mode"] == "archive_review" and data["raw_files_verified_here"] == 29
    assert data["sources"] == {"files": 29, "steps": 24, "draft": 24, "state": "REVIEW_ONLY"}
    assert data["llm_calls"] == 0 and not data["publishable"]
    assert data["safety"]["count"] == 33
    if data["same_candidate"]:
        assert data["matches_reference"]
        assert data["retrieval"] == c.read(c.HERE / "baseline/summary.json")["archive"]["retrieval"]


def test_source_verification_is_independent_of_site_packages():
    proc = subprocess.run(
        [sys.executable, "-B", "-S", "-X", "utf8", "-m", bundle.__name__],
        cwd=c.ROOT, capture_output=True, encoding="utf8", timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == {"files": 29, "gzip_bytes": 1181356, "html_bytes": 5808317}


def test_bundle_rejects_incomplete_or_extra_files(tmp_path):
    sums = tmp_path / "SHA256SUMS"
    sums.write_bytes(b"changed")
    with pytest.raises(ValueError, match="Changed SHA256SUMS"):
        bundle.verify(tmp_path)
    sums.write_bytes((bundle.ARCHIVE / sums.name).read_bytes())
    (tmp_path / "extra.html.gz").write_bytes(b"unexpected")
    with pytest.raises(ValueError, match="extra.html.gz") as exc:
        bundle.verify(tmp_path)
    assert "A01.html.gz" in str(exc.value)


def test_repacked_file_fails_even_if_payload_matches(monkeypatch):
    original = Path.read_bytes

    def repack(path):
        data = original(path)
        if path == bundle.ARCHIVE / "A01.html.gz":
            return gzip.compress(gzip.decompress(data), compresslevel=0, mtime=0)
        return data

    monkeypatch.setattr(Path, "read_bytes", repack)
    with pytest.raises(ValueError, match="Compressed bytes changed: A01"):
        bundle.verify()
