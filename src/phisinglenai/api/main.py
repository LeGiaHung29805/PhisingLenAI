"""Public probes, protected assessments and audited trace lookup."""
from collections.abc import Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException

from phisinglenai.agents.provider import Gateway
from phisinglenai.assessment.service import select_deployment
from phisinglenai.evidence.service import EvidenceProvider
from phisinglenai.inference.registry import Predictor, Registry, is_ready
from phisinglenai.knowledge.retrieval import KnowledgeIndex
from phisinglenai.observability.service import Telemetry
from phisinglenai.orchestrator.service import AssessmentService
from phisinglenai.persistence import Database
from phisinglenai.snapshots.storage import PrivateStore

from .dependencies import AccessTokens
from .errors import Failure
from .middleware import BASE, RequestBoundary, handle_failure
from .routes.accounts import router as account_router
from .routes.admin import router as admin_router
from .routes.incidents import router as incident_router
from .routes.monitoring import router as monitoring_router
from .routes.assessments import router
from .routes.exports import router as export_router
from .routes.feedback import router as feedback_router
from .routes.models import router as model_router
from .routes.preferences import router as preferences_router
from .routes.traces import router as trace_router
from phisinglenai.agents.mira import router as mira_router
from .routes.verification import router as verification_router
from .settings import Settings


class Status(BaseModel):
    status: str


def create_app(settings: Settings | None = None, *, database: Database | None = None,
               predictor: Predictor | None = None, evidence: EvidenceProvider | None = None,
               store: PrivateStore | None = None, explainer: Gateway | None = None,
               selector: str = "V2",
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
            if database and isinstance(adapter, Registry):
                await run_in_threadpool(adapter.warm, database.engine)
            yield
        finally:
            if owns_pool:
                database.close()

    api = FastAPI(title="PhisingLenAI", version="4.1.1", lifespan=lifespan,
                  docs_url=None, redoc_url=None, openapi_url=None, redirect_slashes=False)
    api.state.settings = settings
    api.state.explainer = explainer
    api.state.assessments = AssessmentService(
        database, settings, predictor=predictor, evidence=evidence, store=store,
        selector=selector, explain_model=explainer.model if explainer else None,
    )
    adapter = api.state.assessments.predictor
    api.state.tokens = tokens
    api.state.database = database
    api.state.knowledge = KnowledgeIndex(database) if database else None
    api.state.telemetry = Telemetry(database.engine if database else None, env=settings.env)
    api.add_middleware(RequestBoundary, telemetry=api.state.telemetry, limit=settings.max_request_bytes)
    for error in (Failure, HTTPException, RequestValidationError):
        api.add_exception_handler(error, handle_failure)

    api.include_router(router)
    api.include_router(feedback_router)
    api.include_router(trace_router)
    api.include_router(model_router)
    api.include_router(admin_router)
    api.include_router(account_router)
    api.include_router(monitoring_router)
    api.include_router(incident_router)
    api.include_router(export_router)
    api.include_router(mira_router)
    api.include_router(verification_router)
    api.include_router(preferences_router)

    @api.get(BASE + "/health")
    def health() -> Status:
        return Status(status="ok")

    @api.get(BASE + "/ready")
    def ready() -> Status:
        if database is None or not tokens.keys:
            raise Failure(503, not_ready=True)
        with database.engine.connect() as conn:
            deployment = select_deployment(conn, "B1")
        if not deployment or adapter is None:
            raise Failure(503, not_ready=True)
        try:
            loaded = is_ready(adapter, deployment, model_ready)
        except Exception:
            raise Failure(503, not_ready=True) from None
        if loaded is not True:
            raise Failure(503, not_ready=True)
        return Status(status="ready")

    return api


app = create_app()
