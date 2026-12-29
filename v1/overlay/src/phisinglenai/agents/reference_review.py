"""Isolated source review dossier. Never a publisher, user answer or provider input."""

import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import Request
from phisinglenai.observability.audit import record
from sqlalchemy import text

from phisinglenai.api.dependencies import check_active
from phisinglenai.api.errors import Failure
from phisinglenai.api.routes.admin import SourceReader

from .guided import BOOK, DECISIONS_SHA, RELEASE, SOURCE, guide
from .vn_scope8.evidence import GUIDES, _read, digest
from .vn_scope81.evidence import Index

PIN = "5237696a171d3694a03a099f79258c7bc00dafcc9efc5c9fef739b0eef245989"
PATH = "/api/v1/admin/knowledge/reference-check"


def _ref(source, loc):
    link = urlsplit(source["url"])
    if link.scheme != "https" or not link.hostname or link.username or link.password:
        raise ValueError("Unexpected source URL")
    return {
        **loc,
        "payload": source["payload_sha256"],
        "url": source["url"],
        "title": source["title"],
        "captured": source["retrieved_utc"],
    }


def review(folder, rows):
    # Owner-controlled archive, never web input. Recheck hashes on each explicit
    # reviewer read. No shared cache can outlive a withdrawal or modified file.
    index = Index(folder, folder)
    edition = Path(__file__).with_name("v1_review.json").read_text(encoding="utf8")
    if digest(edition) != PIN:
        raise ValueError("Review metadata drift")
    extra = json.loads(edition)
    if index.sources.keys() & extra["sources"].keys():
        raise ValueError("Duplicate source")
    blocks = {sid: _read(meta, folder) for sid, meta in extra["sources"].items()}
    items = []
    checked = set()
    keys = set()
    for row in rows:
        topic, code = row["topic"], row["code"]
        key = topic, code
        item_id = f"context-{topic}-{code}"
        if (
            key in keys
            or key not in index.claims
            or row["id"] != item_id
            or row["source_hash"] != SOURCE
            or row["slot"] != GUIDES[topic]["states"][code]["slot"]
        ):
            raise ValueError("Unexpected item")
        keys.add(key)
        result = index.retrieve(*key)
        if not result or guide(topic, code) != row["guide"]:
            raise ValueError("Revoked or changed action")
        steps = []
        for claim, binding in zip(index.claims[key], result[1], strict=True):
            if binding["level"] == "GAP" or not binding.get("locator"):
                raise ValueError("Missing primary source")
            refs = [_ref(index.sources[loc["source"]], loc) for loc in claim["locators"]]
            name = code + "." + claim["step"]
            scope = claim.get("note", "")
            supplement = extra["steps"].get(name)
            if supplement:
                checked.add(name)
                scope = supplement["scope"]
                for loc in supplement["locators"]:
                    sid = loc["source"]
                    block = blocks[sid][loc["block"]]
                    sentences = re.split(r"(?<=[.?!])\s+", block)
                    i, j = loc["begin"], loc["end"]
                    if (
                        not 0 <= i < j <= len(sentences)
                        or digest(block) != loc["block_sha256"]
                        or digest(" ".join(sentences[i:j])) != loc["span_sha256"]
                    ):
                        raise ValueError("Supplemental span drift")
                    refs.append(_ref(extra["sources"][sid], loc))
            if not refs or (binding["level"] != "DIRECT_DRAFT") != bool(supplement):
                raise ValueError("Incomplete review")
            steps.append(
                {
                    "step": claim["step"],
                    "level": binding["level"],
                    "scope": scope,
                    "sha256": claim["action_sha256"],
                    "refs": refs,
                }
            )
            if supplement:
                # Preserve the old locators and their original judgement. A new
                # sentence is a distinct claim with its own exact source span.
                action, sid, i, j, k, bh, sh = BOOK["adaptations"][code]["steps"][claim["step"]]
                meta = extra["sources"].get(sid) or index.sources[sid]
                block = (blocks[sid] if sid in blocks else _read(meta, folder))[i]
                sentences = re.split(r"(?<=[.?!])\s+", block)
                if (
                    action not in row["guide"]
                    or digest(block) != bh
                    or not 0 <= j < k <= len(sentences)
                    or digest(" ".join(sentences[j:k])) != sh
                ):
                    raise ValueError("Current span drift")
                basis = _ref(
                    meta,
                    {
                        "source": sid,
                        "block": i,
                        "begin": j,
                        "end": k,
                        "block_sha256": bh,
                        "span_sha256": sh,
                    },
                )
                steps[-1].update(
                    prior_level=binding["level"],
                    prior_sha256=claim["action_sha256"],
                    basis=basis,
                    action=action,
                    sha256=digest(action),
                    level="DIRECT_DRAFT",
                )
        items.append(
            {"topic": topic, "code": code, "item": item_id, "guide": row["guide"], "steps": steps}
        )
    if keys != index.claims.keys() or checked != extra["steps"].keys():
        raise ValueError("Incomplete set")
    return {
        "edition": PIN,
        "decisions": DECISIONS_SHA,
        "release": RELEASE,
        "items": items,
        "verified_files": len(index.verified) + len(blocks),
        "state": "REVIEW_ONLY",
    }


def install(app):
    archive = os.environ.get("PLA_REVIEW_ARCHIVE")
    if app.state.settings.env != "replay" or not archive:
        return

    @app.get(PATH, include_in_schema=False)
    def dossier(request: Request, actor: SourceReader):
        db = request.app.state.database
        query = text("""
            SELECT k.content_hash, c.topic,c.code,c.slot,i.id,i.guide,i.source_hash
              FROM app.deployment d JOIN app.live_knowledge k ON k.id=d.release_id
              JOIN app.context_code c ON c.release_id=k.id
              JOIN app.live_item i ON i.release_id=k.id AND i.id=c.item_id
             WHERE d.scope='KNOWLEDGE' AND k.id=:release
               AND NOT EXISTS (SELECT 1 FROM app.ops_control WHERE env='replay' AND NOT rag_enabled)
             ORDER BY c.topic,c.slot,c.code
        """)
        with db.engine.begin() as conn:
            check_active(conn, actor)
            rows = conn.execute(query, {"release": RELEASE}).mappings().all()
        if not rows:
            raise Failure(409)
        try:
            result = review(Path(archive), rows)
        except (OSError, ValueError, KeyError, IndexError) as exc:
            raise Failure(503) from exc
        # No long-held connection while reading snapshots. Recheck the complete
        # live binding under the knowledge lock before auditing disclosure.
        with db.engine.begin() as conn:
            check_active(conn, actor)
            conn.execute(text("SELECT epoch FROM app.knowledge_control FOR SHARE"))
            if rows != conn.execute(query, {"release": RELEASE}).mappings().all():
                raise Failure(409)
            result["release_hash"] = rows[0]["content_hash"]
            record(
                conn,
                request,
                actor,
                "SOURCE_LIST",
                rows=len(rows),
                selection=[RELEASE, PIN, DECISIONS_SHA],
            )
        return result
