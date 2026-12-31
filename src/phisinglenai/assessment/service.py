"""Gate 1 PostgreSQL boundary. Call save_assessment inside idempotency.complete()."""
from dataclasses import dataclass
from datetime import datetime
import json
from typing import Annotated, Literal, NotRequired, TypedDict
from uuid import UUID

from pydantic import ConfigDict, Field, TypeAdapter, ValidationError, with_config
from sqlalchemy import Connection, text

from phisinglenai.api.dependencies import Principal, check_active
from phisinglenai.api.errors import Failure
from phisinglenai.evidence import audit
from phisinglenai.observability.service import RequestTrace
from phisinglenai.persistence.idempotency import LIVE, Claim


@dataclass(frozen=True)
class SnapshotRecord:
    id: UUID
    display_url: str
    hostname: str
    input_hash: str
    html_hash: str | None
    parser_version: str
    expires_at: datetime
    object_uri: str | None = None


@dataclass(frozen=True)
class Deployment:
    bundle: str
    mode: str
    artifact_hash: str
    schema: str
    extractor: str
    calibration: str
    kb: str
    questions: str
    model_revision: int
    kb_revision: int
    kb_hash: str
    artifact_uri: str = ""

    def versions(self, taxonomy: str, policy: str) -> dict:
        return {
            "bundle": self.bundle, "schema": self.schema, "extractor": self.extractor,
            "calibration": self.calibration, "kb": self.kb, "questions": self.questions,
            "taxonomy": taxonomy, "policy": policy,
        }


def select_deployment(conn: Connection, mode: str, *, lock: bool = False) -> Deployment | None:
    """Pin a compatible pair without holding its locks during inference."""
    if mode not in {"B1", "B3"}:
        return None
    # On the last check lock both pointers, the bundle, the release and one
    # eligible item/question. Keep the same readiness conditions as /ready.
    if lock:
        conn.execute(text("SELECT epoch FROM app.knowledge_control FOR SHARE"))
    guard = " FOR SHARE" if lock else ""
    row = conn.execute(text(f"""
        SELECT b.id, b.mode, b.artifact_hash, b.feature_schema, b.extractor, b.calibration,
               r.id, r.question_version, m.revision, k.revision, r.content_hash, b.artifact_uri
          FROM app.deployment m JOIN app.model_bundle b ON b.id = m.bundle_id
          JOIN app.deployment k ON k.scope = 'KNOWLEDGE'
          JOIN app.knowledge_release r ON r.id = k.release_id
         WHERE m.scope = :scope AND b.mode = :mode AND b.state = 'APPROVED'
           AND btrim(b.feature_schema) <> '' AND btrim(b.calibration) <> ''
           AND btrim(b.extractor) <> '' AND btrim(b.artifact_uri) <> ''
           AND r.state = 'PUBLISHED' AND r.valid_until > clock_timestamp()
           AND EXISTS (SELECT 1 FROM app.live_knowledge l WHERE l.id=r.id)
           AND btrim(r.question_version) <> ''
           AND EXISTS (SELECT FROM app.question q
                       WHERE q.release_id = r.id AND btrim(q.prompt) <> '' {guard})
           AND EXISTS (SELECT FROM app.knowledge_item i
                       WHERE i.release_id = r.id AND i.revoked_at IS NULL
                         AND i.reviewed_at <= clock_timestamp() AND i.expires_at > clock_timestamp()
                         AND btrim(i.guide) <> '' {guard})
         {guard}
    """), {"scope": "MODEL_" + mode, "mode": mode}).one_or_none()
    return None if row is None else Deployment(*row)


_Probability = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
_Code = Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9_]{0,63}$")]
_Version = Annotated[str, Field(min_length=1)]
_Strict = with_config(ConfigDict(extra="forbid", strict=True))


@_Strict
class _Versions(TypedDict):
    bundle: _Version
    kb: _Version
    questions: _Version
    schema: _Version
    extractor: _Version
    calibration: _Version
    taxonomy: _Version
    policy: _Version


@_Strict
class _Coverage(TypedDict):
    url: bool
    dom: bool
    text: bool
    reason: NotRequired[_Code]
    source: NotRequired[Literal["URL", "HTML", "SNAPSHOT_REF"]]


@_Strict
class _P1(TypedDict):
    score: _Probability
    level: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]


@_Strict
class _Label(TypedDict):
    id: Annotated[str, Field(pattern=r"^T0[1-7]$")]
    model: Annotated[str, Field(pattern=r"^[A-Za-z0-9._-]{1,64}$")]
    state: Literal["SUSPECTED", "BELOW_THRESHOLD", "ABSTAIN"]
    score: _Probability | None
    threshold: _Probability | None
    evidence_ids: list[str]


@_Strict
class _Evidence(TypedDict):
    id: str
    source: Literal["URL", "HTML"]
    locator: str
    excerpt: str
    snapshot_id: str


@_Strict
class _Result(TypedDict):
    assessment_id: str
    trace_id: str
    status: Literal["OK", "DEGRADED"]
    mode: Literal["B1", "B3"]
    coverage: _Coverage
    p1: _P1
    labels: list[_Label]
    evidence: Annotated[list[_Evidence], Field(max_length=11)]  # Five ranked terms and six B0 rules
    versions: _Versions
    route: Literal["VERIFY", "SKIP", "EXPLAIN_ONLY"]
    max_turns: Annotated[int, Field(ge=0, le=3)]
    p2_shadow: None
    rule_hits: list[_Code]


_RESULT = TypeAdapter(_Result)
_REASONS = TypeAdapter(list[_Code])
_TO_DB = {"SUSPECTED": "YES", "BELOW_THRESHOLD": "NO", "ABSTAIN": "ABSTAIN"}
_TO_API = {value: key for key, value in _TO_DB.items()}


def _validate(result: dict, snapshot_id: UUID) -> _Result:
    try:
        dto = _RESULT.validate_python(result)
        UUID(dto["assessment_id"])
        UUID(dto["trace_id"])
    except (ValidationError, ValueError):
        raise Failure(503) from None
    labels = dto["labels"]
    ids = {e["id"] for e in dto["evidence"]}
    if ([label["id"] for label in labels] != [f"T0{i}" for i in range(1, 8)]
            or any(e["id"] != f"E{i:02}" or e["snapshot_id"] != str(snapshot_id)
                   for i, e in enumerate(dto["evidence"], 1))
            or len(set(dto["rule_hits"])) != len(dto["rule_hits"])):
        raise Failure(503)
    for label in labels:
        refs = label["evidence_ids"]
        if not ids.issuperset(refs) or len(set(refs)) != len(refs):
            raise Failure(503)
        if label["state"] == "ABSTAIN":
            if refs or label["score"] is not None or label["threshold"] is not None:
                raise Failure(503)
        elif (not refs or label["score"] is None or label["threshold"] is None
              or (label["state"] == "SUSPECTED") != (label["score"] >= label["threshold"])):
            raise Failure(503)
    return dto


def _require_user(conn: Connection, principal: Principal) -> None:
    if principal.role != "USER":
        raise Failure(403)
    check_active(conn, principal)


def save_assessment(conn: Connection, *, claim: Claim, deployment: Deployment,
                    snapshot: SnapshotRecord, result: dict, trace: RequestTrace,
                    reasons: list[str], explanation: dict | None = None,
                    explain_model: str | None = None, selector: str = "V2") -> UUID:
    """Persist one verified prediction without committing or leaving this connection."""
    _require_user(conn, claim.principal)
    if claim.operation != "analyze" or not conn.scalar(
        text("SELECT 1 FROM app.idempotency WHERE " + LIVE + " FOR UPDATE"), claim.params()
    ):
        raise Failure(409)
    dto = _validate(result, snapshot.id)
    try:
        reasons = _REASONS.validate_python(reasons, strict=True)
        audit.validate(explanation, mode=dto["mode"], snapshot_id=snapshot.id,
                       score=dto["p1"]["score"], evidence=dto["evidence"], hits=dto["rule_hits"])
    except (ValueError, ArithmeticError):
        raise Failure(503) from None
    versions = dto["versions"]
    if (versions != deployment.versions(versions["taxonomy"], versions["policy"])
            or dto["mode"] != deployment.mode or dto["trace_id"] != str(trace.trace_id)
            or len(set(reasons)) != len(reasons) or snapshot.expires_at.tzinfo is None
            or (snapshot.html_hash is None) != (snapshot.object_uri is None)
            or (snapshot.html_hash is None and any(e["source"] == "HTML" for e in dto["evidence"]))):
        raise Failure(503)

    aid = UUID(dto["assessment_id"])
    owner = claim.principal.id
    conn.execute(text("""
        INSERT INTO app.snapshot
            (id, owner_id, display_url, hostname, input_hash, html_hash, object_uri,
             captured_at, expires_at, coverage, parser_version)
        VALUES (:sid, :owner, :url, :host, :digest, :html, :uri,
                clock_timestamp(), :expires, CAST(:coverage AS jsonb), :parser)
    """), {"sid": snapshot.id, "owner": owner, "url": snapshot.display_url,
           "host": snapshot.hostname, "digest": snapshot.input_hash, "html": snapshot.html_hash,
           "uri": snapshot.object_uri, "expires": snapshot.expires_at,
           "coverage": json.dumps(dto["coverage"]), "parser": snapshot.parser_version})
    conn.execute(text("""
        INSERT INTO app.assessment
            (id, owner_id, snapshot_id, trace_id, bundle_id, release_id,
             policy_version, p1, mode, route, turn_limit)
        VALUES (:aid, :owner, :sid, :trace, :bundle, :kb, :policy, :score, :mode, :route, :turns)
    """), {"aid": aid, "owner": owner, "sid": snapshot.id, "trace": trace.trace_id,
           "bundle": deployment.bundle, "kb": deployment.kb, "policy": versions["policy"],
           "score": dto["p1"]["score"], "mode": deployment.mode, "route": dto["route"],
           "turns": dto["max_turns"]})
    if dto["evidence"]:
        conn.execute(text("""
            INSERT INTO app.evidence
                (assessment_id, snapshot_id, id, source, locator, excerpt_redacted, source_hash)
            SELECT :aid, :sid, id, source, locator, excerpt,
                   CASE WHEN source='HTML' THEN :html ELSE :url END
            FROM jsonb_to_recordset(CAST(:entries AS jsonb))
                 AS e(id text, source text, locator text, excerpt text)
        """), dict(aid=aid, sid=snapshot.id, html=snapshot.html_hash, url=snapshot.input_hash,
                   entries=json.dumps(dto["evidence"], allow_nan=False)))
    conn.execute(text("""
        INSERT INTO app.predicted_label
            (assessment_id, label, value, score, threshold, taxonomy, model)
        SELECT :aid, id, value, score, threshold, :taxonomy, model
        FROM jsonb_to_recordset(CAST(:entries AS jsonb))
             AS l(id text, value text, score numeric, threshold numeric, model text)
    """), dict(aid=aid, taxonomy=versions["taxonomy"], entries=json.dumps([
        dict(label, value=_TO_DB[label["state"]]) for label in dto["labels"]
    ], allow_nan=False)))
    links = [
        {"aid": aid, "label": label["id"], "eid": eid, "ordinal": ordinal}
        for label in dto["labels"] for ordinal, eid in enumerate(label["evidence_ids"])
    ]
    if links:
        conn.execute(text("""
            INSERT INTO app.label_evidence (assessment_id, label, evidence_id, ordinal)
            VALUES (:aid, :label, :eid, :ordinal)
        """), links)
    # Pin both the explicit request and the current consent generation. An old
    # assessment never gains permission when a provider or consent is added later.
    preference = conn.execute(text("""
        SELECT invite_verify,allow_explain,explain_generation FROM app.preference
        WHERE principal_id=:owner FOR SHARE
    """), {"owner": claim.principal.id}).one_or_none()
    generation = None
    if explain_model and dto["route"] == "VERIFY" and preference and preference.allow_explain:
        generation = preference.explain_generation
    # Inserting the manifest closes the evidence and label sets.
    conn.execute(text("""
        INSERT INTO app.assessment_manifest
            (assessment_id, claim_generation, versions, artifact_hash, kb_hash,
             model_revision, kb_revision, status, level, rule_hits, reasons, xai,
             selector, explain_model, explain_generation, invite_verify)
        VALUES (:aid, :generation, CAST(:versions AS jsonb), :artifact, :kb_hash,
                :model_rev, :kb_rev, :status, :level, :rules, :reasons, CAST(:xai AS jsonb),
                :selector, :model, :consent, :invite)
    """), {"aid": aid, "generation": claim.generation, "versions": json.dumps(versions),
           "artifact": deployment.artifact_hash, "kb_hash": deployment.kb_hash,
           "model_rev": deployment.model_revision, "kb_rev": deployment.kb_revision,
           "status": dto["status"], "level": dto["p1"]["level"],
           "rules": dto["rule_hits"], "reasons": reasons,
           "selector": selector, "model": explain_model if generation is not None else None,
           "invite": preference.invite_verify if preference else True,
           "consent": generation, "xai": None if explanation is None else json.dumps(explanation, allow_nan=False)})
    trace.committed(conn, aid)
    # A switch, revocation or expiry while computing must cancel every write
    # above, including the marker. complete() then fences the claim once more.
    if select_deployment(conn, deployment.mode, lock=True) != deployment:
        raise Failure(503)
    # A lock wait may have outlasted a release or an item. Compare again
    # using a fresh statement snapshot after all row locks are acquired.
    if (select_deployment(conn, deployment.mode) != deployment
            or not conn.scalar(text("SELECT :expires > clock_timestamp()"),
                               {"expires": snapshot.expires_at})):
        raise Failure(503)
    return aid


def read_assessment(conn: Connection, principal: Principal, assessment_id: UUID) -> dict:
    """Read the immutable P1 without re-scoring or projecting private context."""
    _require_user(conn, principal)
    row = conn.execute(text("""
        SELECT a.id, a.trace_id, a.snapshot_id, a.mode, a.p1, a.route, a.turn_limit,
               a.created_at<=clock_timestamp()-interval '30 days' AS retired,
               a.bundle_id, a.release_id, a.policy_version, s.coverage, m.versions,
               m.status, m.level, m.rule_hits, m.xai, m.invite_verify, s.input_hash, s.html_hash,
               s.html_hash IS NOT NULL AND (s.object_uri IS NULL OR s.expires_at <= clock_timestamp()) AS expired
          FROM app.assessment a
          JOIN app.snapshot s ON (s.id, s.owner_id) = (a.snapshot_id, a.owner_id)
          LEFT JOIN app.assessment_manifest m ON m.assessment_id = a.id
         WHERE a.id = :aid AND a.owner_id = :owner
         FOR SHARE OF a
    """), {"aid": assessment_id, "owner": principal.id}).one_or_none()
    if row is None:
        gone = conn.scalar(text("""
            SELECT 1 FROM app.history_tombstone WHERE assessment_id=:id AND owner_id=:owner
        """), {"id": assessment_id, "owner": principal.id})
        raise Failure(410 if gone else 404)
    if row.retired:
        raise Failure(410)
    if (not row.versions or row.versions.get("bundle") != row.bundle_id
            or row.versions.get("kb") != row.release_id or row.versions.get("policy") != row.policy_version):
        # Pre-M3 rows have no frozen manifest. Do not guess historical versions.
        raise Failure(503)
    evidence = conn.execute(text("""
        SELECT id, source, locator, excerpt_redacted AS excerpt, snapshot_id::text, source_hash
          FROM app.evidence WHERE assessment_id = :aid ORDER BY id
    """), {"aid": row.id}).mappings().all()
    evidence = [dict(entry) for entry in evidence]
    for entry in evidence:
        expected = row.html_hash if entry["source"] == "HTML" else row.input_hash
        if entry.pop("source_hash") != expected:
            raise Failure(503)
    labels = conn.execute(text("""
        SELECT p.label AS id, p.value, p.model, p.score, p.threshold, p.taxonomy,
               ARRAY(SELECT e.evidence_id FROM app.label_evidence e
                      WHERE e.assessment_id = p.assessment_id AND e.label = p.label
                      ORDER BY e.ordinal) AS evidence_ids
          FROM app.predicted_label p WHERE p.assessment_id = :aid ORDER BY p.label
    """), {"aid": row.id}).mappings().all()
    if any(label["taxonomy"] != row.versions.get("taxonomy") for label in labels):
        raise Failure(503)
    result = _validate({
        "assessment_id": str(row.id), "trace_id": str(row.trace_id), "status": row.status,
        "mode": row.mode, "coverage": row.coverage, "versions": row.versions,
        "route": row.route, "max_turns": row.turn_limit, "p2_shadow": None,
        "p1": {"score": row.p1, "level": row.level}, "rule_hits": row.rule_hits,
        "labels": [
            {"id": label["id"], "state": _TO_API.get(label["value"]), "model": label["model"],
             "score": label["score"], "threshold": label["threshold"],
             "evidence_ids": label["evidence_ids"]}
            for label in labels
        ],
        "evidence": evidence,
    }, row.snapshot_id)
    try:
        public = audit.validate(row.xai, mode=row.mode, snapshot_id=row.snapshot_id,
                                score=row.p1, evidence=evidence, hits=row.rule_hits)
    except (ValueError, ArithmeticError):
        raise Failure(503) from None
    if public and row.expired:
        public["snapshot_expired"] = True
    if not row.invite_verify:
        result["invite_verify"] = False
    return result | public
