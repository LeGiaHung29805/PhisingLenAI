"""Replay three RAG checks from metadata, the bundled 29 snapshots or another local archive."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

from . import contract as c
from . import measure
from . import verify_sources
from .__main__ import evaluate, offline

if __name__ == "__main__":
    # The public path needs only a checkout and the Python standard library.
    sys.path.insert(0, str(c.ROOT / "src"))

from phisinglenai.agents.vn_scope81.evidence import Index

RECEIPT = c.HERE / "baseline/rag-receipt.json"
RECEIPT_SHA256 = "0bbe96180ac415932e35866c56f77101de807cabdb01c24ceb69a034ba8ea6db"
RAG_GATES = (
    "no_unsafe_proposal_or_revoked_source",
    "joint_direct_draft_85",
    "linked_steps_95",
)


def digest(obj):
    canonical = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf8")).hexdigest()


def edition(index):
    """Pin the actual results of the 12 lookups, independent of labels or case IDs."""
    paths = [
        c.HERE / "benchmark.lock.json",
        c.SRC / "vn_scope8/sources.json",
        c.SRC / "vn_scope8/guides.vi.json",
        c.SRC / "vn_scope8/evidence.py",
        c.SRC / "vn_scope81/additions.json",
        c.SRC / "vn_scope81/evidence.py",
        c.OVERLAY / "reference_review.py",
        c.OVERLAY / "v1_review.json",
        c.OVERLAY / "v1_decisions.json",
    ]
    return {
        "files": c.hashes(paths),
        "lookups": {
            f"{topic}.{code}": digest(index.retrieve(topic, code))
            for topic, code in sorted(index.claims)
        },
    }


def result_digest(report):
    # Includes both marks and the RAG counts per case.
    return digest({k: report[k] for k in ("cases", "safety", "matrix")})


class ReplayIndex(Index):
    """Test double for this edition only. Never set verified or alter the live index."""

    def retrieve(self, topic, code):
        base = super().retrieve(topic, code)
        if base is None:
            return None
        text, bindings = base
        for claim, binding in zip(self.claims[topic, code], bindings, strict=True):
            links = []
            for loc in claim["locators"]:
                sid = loc["source"]
                if sid in self.revoked:
                    return None
                links.append({"locator": loc.copy(), "payload": self.sources[sid]["payload_sha256"]})
            binding.update(level=claim["level"], **links[0])
            if (topic, code, claim["step"]) in self.replaced:
                binding.update(additional=links[1:], scope=claim["note"])
        return text, bindings


def replay(receipt):
    index = ReplayIndex()
    lookups_checked = edition(index) == receipt["edition"]
    c.require(lookups_checked, "Changed replay metadata or lookups")
    inputs, gold, dialogs, expected, anchors = c.validate()
    before = c.candidate()
    from phisinglenai import agents

    if str(c.OVERLAY) not in agents.__path__:
        agents.__path__.append(str(c.OVERLAY))
    from phisinglenai.agents import guided, local_input

    c.require(
        all(Path(m.__file__).resolve().parent == c.OVERLAY for m in (guided, local_input)),
        "Wrong overlay import",
    )
    predictions = measure.predict_archive(inputs, index)
    archive, cards = measure.aggregate_archive(predictions, gold, anchors)
    ui, checks = measure.aggregate_guided(
        dialogs, measure.predict_guided(dialogs, guided, local_input), expected
    )
    report = {
        "candidate": before,
        "sources": None,
        "archive": archive,
        "guided": ui,
        "cases": {"archive": cards, "guided": checks},
        "matrix": measure.test_matrix(guided),
        # The fourth argument enables 12 revoke/retrieve probes on this test double.
        # It does not grant an index permission to publish or to use the provider.
        "safety": measure.safeguards(guided, local_input, index, lookups_checked),
        "llm_calls": 0,
    }
    report["gates"] = measure.gates(report)
    c.require(c.candidate() == before, "Candidate changed during replay")
    return report


def run(snapshots=None):
    c.require(c.hash_file(RECEIPT) == RECEIPT_SHA256, "Changed replay receipt")
    receipt = c.read(RECEIPT)
    if snapshots is None:
        report = replay(receipt)
    else:
        # The locked evaluator verifies all 29 bodies, blocks and passages, including
        # the seven review-only supplements. Do not fall back on any archive error.
        report = evaluate(snapshots)
        index = Index(snapshots, snapshots)
        c.require(edition(index) == receipt["edition"], "Changed archive edition")
    result = result_digest(report)
    candidate = digest(report["candidate"])
    return {
        "mode": "public_replay" if snapshots is None else "archive_review",
        "raw_files_verified_here": 0 if snapshots is None else report["sources"]["files"],
        "sources": report["sources"],
        "publishable": False,
        "llm_calls": report["llm_calls"],
        "candidate_sha256": candidate,
        "same_candidate": candidate == receipt["candidate_sha256"],
        "results_sha256": result,
        "matches_reference": result == receipt["results_sha256"],
        "dialogs": report["archive"]["slices"]["all"]["n"],
        "families": report["archive"]["families"],
        "safety": report["safety"],
        "retrieval": report["archive"]["retrieval"],
        "rag_checks": {k: report["gates"][k] for k in RAG_GATES},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    archive = parser.add_mutually_exclusive_group()
    archive.add_argument("--bundled", action="store_true", help="Verify and use the 29 files from Git")
    archive.add_argument("--snapshots", type=Path, help="Use another folder with all 29 .html.gz files")
    parser.add_argument("--gate", action="store_true", help="Exit 2 if any RAG check fails")
    args = parser.parse_args()
    for key in list(os.environ):
        if key.startswith(("GEMINI", "GOOGLE_API", "OPENAI", "DATABASE_URL", "PG", "OIDC", "PLA_")):
            os.environ.pop(key, None)
    sys.addaudithook(offline)
    try:
        if args.bundled:
            verify_sources.verify()
            args.snapshots = verify_sources.ARCHIVE
        summary = run(args.snapshots)
    except (ValueError, OSError, EOFError, ImportError) as exc:
        print(f"Replay stopped: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 2 if args.gate and not all(summary["rag_checks"].values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
