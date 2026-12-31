"""One request, one leased writer and one durable Gate 1 result."""
from contextlib import suppress
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from time import monotonic, perf_counter
from uuid import UUID, uuid4

import psycopg
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from phisinglenai.api.dependencies import Principal
from phisinglenai.api.errors import Failure
from phisinglenai.api.settings import Settings
from phisinglenai.assessment.policy import POLICY, TAXONOMY, gate, rule_hits
from phisinglenai.assessment.service import (
    SnapshotRecord, read_assessment, save_assessment, select_deployment,
)
from phisinglenai.evidence.service import EvidenceProvider, verify
from phisinglenai.inference.registry import InvalidPrediction, Predictor, Registry, infer
from phisinglenai.observability.service import RequestTrace
from phisinglenai.persistence import Database
from phisinglenai.persistence.idempotency import Claim, Replay, claim, complete, fail
from phisinglenai.snapshots.normalizer import NormalizedURL, normalize
from phisinglenai.snapshots.parser import PARSER_VERSION, Parsed, parse
from phisinglenai.snapshots.storage import PrivateStore, lock_snapshot
from phisinglenai.verification.service import attach_session


def digest(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


def remaining(deadline: float) -> int:
    milliseconds = int((deadline - monotonic()) * 1000)
    if milliseconds <= 0:
        raise Failure(503)
    return milliseconds


class AssessmentService:
    def __init__(self, database: Database | None, settings: Settings, *,
                 predictor: Predictor | None = None, evidence: EvidenceProvider | None = None,
                 store: PrivateStore | None = None, explain_model: str | None = None,
                 selector: str = "V2"):
        if selector != "V2" and (selector != "V3" or settings.env not in {"test", "replay"}):
            raise ValueError("Experimental selection requires isolated evaluation")
        self.explain_model = explain_model
        self.selector = selector
        if settings.env != "test" and (predictor is not None or evidence is not None):
            raise ValueError("M3 adapters are restricted to isolated tests")
        self.engine = database.engine if database else None
        self.settings = settings
        self.predictor = predictor
        if predictor is None and settings.model_root:
            self.predictor = Registry(settings.model_root, settings.env)
        self.evidence = self.predictor if isinstance(self.predictor, Registry) else evidence
        self.store = store
        if self.store is None and settings.snapshot_root:
            self.store = PrivateStore(Path(settings.snapshot_root))

    def get(self, principal: Principal, trace: RequestTrace, assessment_id: UUID) -> dict:
        if self.engine is None:
            raise Failure(503)
        with self.engine.begin() as conn:
            # read_assessment checks and holds the user grant until this transaction ends.
            result = read_assessment(conn, principal, assessment_id)
            trace.link_root(UUID(result["trace_id"]))
            attach_session(conn, principal.id, assessment_id, result, trace)
        return result

    def analyze(self, principal: Principal, trace: RequestTrace, *, url: str, idempotency_key: str,
                html: str | None = None, snapshot_ref: str | None = None,
                include_explanation: bool = False) -> dict:
        if self.engine is None:
            raise Failure(503)
        if principal.role != "USER":
            raise Failure(403)
        deadline = monotonic() + min(self.settings.assessment_timeout_ms / 1000,
                                     self.settings.lease_seconds)
        if html is not None and snapshot_ref is not None:
            raise Failure(422)
        try:
            target = normalize(url)
            reference = UUID(snapshot_ref) if snapshot_ref is not None else None
            payload = {"url": target.canonical, "html_hash": digest(html) if html is not None else None,
                       "snapshot_ref": str(reference) if reference else None,
                       "include_explanation": include_explanation}
            idempotency_key.encode("utf-8")
        except (ValueError, TypeError, AttributeError):
            raise Failure(422) from None

        ticket = claim(self.engine, self.settings, principal, "analyze", idempotency_key, payload, trace)
        if isinstance(ticket, Replay):
            return self.get(principal, trace, ticket.resource_id)
        try:
            committed = self._run(ticket, trace, target, html, reference, deadline, include_explanation)
        except (SQLAlchemyError, psycopg.Error, Failure, OSError, ValueError) as exc:
            # A conditional FAILED cannot undo COMPLETE after an ambiguous disconnect.
            # Never delete a staged object here. The orphan worker checks committed refs.
            with suppress(SQLAlchemyError, Failure):
                fail(self.engine, ticket, trace)
            if isinstance(exc, Failure):
                raise
            raise Failure(503) from None
        # Read the persisted representation, just like a retry after a lost response.
        return self.get(principal, trace, committed)

    def _snapshot(self, owner: UUID, url_hash: str, html: str | None,
                  reference: UUID | None) -> tuple[Parsed, datetime]:
        expires = datetime.now(UTC) + timedelta(days=self.settings.html_retention_days)
        if reference:
            with self.engine.connect() as conn:
                source = conn.execute(text("""
                    SELECT object_uri, html_hash, expires_at FROM app.snapshot
                    WHERE owner_id = :owner AND id = :ref AND input_hash = :url_hash
                      AND expires_at > clock_timestamp() AND object_uri IS NOT NULL
                """), {"owner": owner, "ref": reference, "url_hash": url_hash}).first()
            if source is None:
                raise Failure(404)
            if (self.store is None or source.object_uri != self.store.ref_for(reference)
                    or not source.html_hash):
                raise Failure(503)
            html = self.store.read(source.object_uri, source.html_hash).decode("utf-8")
            expires = min(expires, source.expires_at)
        parsed = parse(html)
        if reference and parsed.html is None:
            raise Failure(503)
        return parsed, expires

    def _score(self, trace, snapshot_id, url, parsed, deadline):
        selected_at = perf_counter()
        eligible = parsed.reason == "HTML_OK"
        # Reserve the last fifth of the remaining budget for verification and commit.
        with self.engine.connect() as conn:
            b3 = select_deployment(conn, "B3") if eligible else None
            b1 = select_deployment(conn, "B1")
        if self.predictor is None or (b3 is None and b1 is None):
            trace.stage("bundle_selected", 503, duration_ms=round((perf_counter()-selected_at)*1000))
            raise Failure(503, not_ready=True)
        trace.stage("bundle_selected", duration_ms=round((perf_counter()-selected_at)*1000))
        infer_at = perf_counter()
        inference_end = deadline - remaining(deadline) * 0.2 / 1000
        reason = "B3_UNAVAILABLE" if eligible else parsed.reason
        for deployment in (b3, b1):
            if not deployment:
                continue
            full = deployment.mode == "B3"
            cutoff = inference_end
            if full and b1:
                cutoff -= max(0, inference_end - monotonic()) * 0.3
            try:
                item, prediction = infer(self.predictor, deployment, snapshot_id, url, parsed.html, cutoff)
            except InvalidPrediction:
                trace.stage("inference_finished", 503, duration_ms=round((perf_counter()-infer_at)*1000))
                raise Failure(503) from None
            except Exception as exc:
                reason = "B3_TIMEOUT" if isinstance(exc, TimeoutError) else "B3_FAILED"
                continue
            trace.stage("inference_finished", duration_ms=round((perf_counter()-infer_at)*1000))
            return item, prediction, "HTML_OK" if full else reason
        trace.stage("inference_finished", 503, duration_ms=round((perf_counter()-infer_at)*1000))
        raise Failure(503)

    def _run(self, ticket: Claim, trace: RequestTrace, target: NormalizedURL, html: str | None,
             reference: UUID | None, deadline: float, include_explanation: bool) -> UUID:
        snapshot_id, assessment_id = uuid4(), uuid4()
        snapshot_at = perf_counter()
        url_hash = digest(target.canonical)
        try:
            parsed, expires = self._snapshot(ticket.principal.id, url_hash, html, reference)
        except Failure as exc:
            trace.stage("snapshot_checked", exc.status, duration_ms=round((perf_counter()-snapshot_at)*1000))
            raise
        except (ValueError, OSError):
            trace.stage("snapshot_checked", 503, duration_ms=round((perf_counter()-snapshot_at)*1000))
            raise Failure(503) from None
        trace.stage("snapshot_checked", duration_ms=round((perf_counter()-snapshot_at)*1000))
        item, prediction, reason = self._score(trace, snapshot_id, target.canonical, parsed, deadline)
        started = perf_counter()
        try:
            evidence, labels, reasons, explanation = verify(
                self.evidence, item, prediction, parsed.html,
                deadline - remaining(deadline) * 0.5 / 1000,
            )
        except Exception:
            trace.stage("evidence_checked", 503, duration_ms=round((perf_counter()-started)*1000))
            raise Failure(503) from None
        failure = (explanation or {}).get("xai_unavailable")
        trace.evidence(round((perf_counter() - started) * 1000),
                       failure or ("OK" if evidence else "NO_VERIFIED_EVIDENCE"))
        route_at = perf_counter()
        level, route, turns = gate(prediction.score)
        trace.stage("route_decided", duration_ms=round((perf_counter()-route_at)*1000))
        deployment = item.deployment
        coverage = {
            "url": True, "dom": parsed.dom, "text": parsed.text, "reason": reason,
            "source": "SNAPSHOT_REF" if reference else "HTML" if html is not None else "URL",
        }
        degraded = (reason not in ("URL_ONLY", "HTML_OK") or not evidence
                    or bool(failure))
        result = {
            "assessment_id": str(assessment_id), "trace_id": str(trace.trace_id),
            "status": "DEGRADED" if degraded else "OK", "mode": deployment.mode,
            "coverage": coverage, "p1": {"score": prediction.score, "level": level},
            "route": route, "max_turns": turns, "p2_shadow": None, "rule_hits": rule_hits(item.features),
            "versions": deployment.versions(TAXONOMY, POLICY), "evidence": evidence, "labels": labels,
        }
        uri = html_hash = None
        remaining(deadline)
        if parsed.html is not None:
            if self.store is None:
                raise Failure(503)
            html_hash = digest(parsed.html)
            uri = self.store.put(snapshot_id, parsed.html.encode("utf-8"))
        snapshot = SnapshotRecord(
            id=snapshot_id, display_url=target.display, hostname=target.hostname, input_hash=url_hash,
            html_hash=html_hash, object_uri=uri, parser_version=PARSER_VERSION, expires_at=expires,
        )

        def write(conn):
            ms = remaining(deadline)
            conn.execute(text("SELECT set_config('statement_timeout', :limit, true)"),
                         {"limit": f"{ms}ms"})
            if reference and not conn.scalar(text("""
                SELECT 1 FROM app.snapshot
                 WHERE id=:reference AND owner_id=:owner AND input_hash=:url_hash
                   AND object_uri=:ref AND html_hash=:digest AND expires_at > clock_timestamp()
                 FOR SHARE
            """), {"reference": reference, "owner": ticket.principal.id, "url_hash": url_hash,
                   "ref": self.store.ref_for(reference), "digest": html_hash}):
                raise Failure(404)
            if uri:
                lock_snapshot(conn.connection.driver_connection, snapshot_id)
                self.store.read(uri, html_hash)
            if expires <= datetime.now(UTC):
                raise Failure(503)
            saved = save_assessment(conn, claim=ticket, deployment=deployment, snapshot=snapshot,
                                    result=result, trace=trace, reasons=reasons, explanation=explanation,
                                    selector=self.selector,
                                    explain_model=self.explain_model if include_explanation else None)
            remaining(deadline)
            return saved

        return complete(self.engine, ticket, write, trace)
