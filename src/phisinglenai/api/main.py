"""Public probes, protected assessments and audited trace lookup."""
from collections.abc import Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from sqlalchemy import text
from starlette.exceptions import HTTPException

from phisinglenai.evidence.service import EvidenceProvider
from phisinglenai.inference.registry import Predictor
from phisinglenai.observability.service import Telemetry
from phisinglenai.orchestrator.service import AssessmentService
from phisinglenai.persistence import Database
from phisinglenai.snapshots.storage import PrivateStore

from .dependencies import AccessTokens
from .errors import Failure
from .middleware import BASE, RequestBoundary, handle_failure
from .routes.assessments import router
from .routes.traces import router as trace_router
from .settings import Settings


class Status(BaseModel):
    status: str


# The model adapter must verify the actual loaded artifact against this immutable identity.
DEPLOYMENT = text("""
    SELECT b.id, b.artifact_hash, b.feature_schema, b.extractor, b.calibration
    FROM app.deployment m JOIN app.model_bundle b ON b.id = m.bundle_id,
         app.deployment k JOIN app.knowledge_release r ON r.id = k.release_id
    WHERE m.scope = 'MODEL_B1' AND b.mode = 'B1' AND b.state = 'APPROVED'
      AND btrim(b.feature_schema) <> '' AND btrim(b.calibration) <> ''
      AND btrim(b.extractor) <> '' AND btrim(b.artifact_uri) <> ''
      AND k.scope = 'KNOWLEDGE' AND r.state = 'PUBLISHED' AND r.valid_until > now()
      AND btrim(r.question_version) <> ''
      AND EXISTS (SELECT FROM app.question q WHERE q.release_id = r.id AND btrim(q.prompt) <> '')
      AND EXISTS (SELECT FROM app.knowledge_item i WHERE i.release_id = r.id
                  AND i.revoked_at IS NULL AND i.reviewed_at <= now()
                  AND i.expires_at > now() AND btrim(i.guide) <> '')
""")


def create_app(settings: Settings | None = None, *, database: Database | None = None,
               predictor: Predictor | None = None, evidence: EvidenceProvider | None = None,
               store: PrivateStore | None = None,
               model_ready: Callable[[str, str, str, str, str], bool] | None = None) -> FastAPI:
    settings = settings or Settings.load()
    tokens = AccessTokens(settings)
    owns_pool = database is None and bool(settings.database_url)
    if owns_pool:
        database = Database(settings.database_url, pool_size=settings.pool_size,
                            pool_timeout=settings.pool_timeout, connect_timeout=settings.connect_timeout)

    @asynccontextmanager
    async def lifespan(_):
        try:
            yield
        finally:
            if owns_pool:
                database.close()

    api = FastAPI(title="PhisingLenAI", version="4.1.1", lifespan=lifespan,
                  docs_url=None, redoc_url=None, openapi_url=None, redirect_slashes=False)
    api.state.settings = settings
    api.state.assessments = AssessmentService(
        database, settings, predictor=predictor, evidence=evidence, store=store,
    )
    api.state.tokens = tokens
    api.state.database = database
    api.state.telemetry = Telemetry(database.engine if database else None, env=settings.env)
    api.add_middleware(RequestBoundary, telemetry=api.state.telemetry, limit=settings.max_request_bytes)
    for error in (Failure, HTTPException, RequestValidationError):
        api.add_exception_handler(error, handle_failure)

    api.include_router(router)
    api.include_router(trace_router)

    @api.get(BASE + "/health")
    def health() -> Status:
        return Status(status="ok")

    @api.get(BASE + "/ready")
    def ready() -> Status:
        if database is None or not tokens.keys:
            raise Failure(503, not_ready=True)
        with database.engine.connect() as conn:
            deployment = conn.execute(DEPLOYMENT).first()
        if not deployment or predictor is None:
            raise Failure(503, not_ready=True)
        try:
            probe = getattr(predictor, "ready", model_ready)
            loaded = probe(*deployment) if callable(probe) else False
        except Exception:
            raise Failure(503, not_ready=True) from None
        if loaded is not True:
            raise Failure(503, not_ready=True)
        return Status(status="ready")

    return api


app = create_app()
