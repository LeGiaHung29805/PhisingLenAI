"""Snapshot-bound inference with a bounded cache of validated local artifacts."""
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path
from threading import BoundedSemaphore, Lock
from time import monotonic
from types import MappingProxyType
from typing import Protocol
from uuid import UUID

from phisinglenai.assessment.service import Deployment, select_deployment
from .bundle import Identity, Loaded, load
from phisinglenai.features.extractor import snapshot_features
from phisinglenai.features.schema import A, NAMES


@dataclass(frozen=True)
class LabelScore:
    label: str
    model: str
    score: float
    threshold: float
    features: tuple[str, ...]


@dataclass(frozen=True)
class Prediction:
    snapshot_id: UUID
    bundle: str
    score: float
    labels: tuple[LabelScore, ...] = ()


@dataclass(frozen=True)
class InferenceInput:
    snapshot_id: UUID
    deployment: Deployment
    url: str = field(repr=False)
    features: Mapping[str, float] = field(repr=False)
    deadline: float

    @property
    def missing(self) -> tuple[bool, ...]:
        """Mask in frozen 28/24/10 order. Never fill missing HTML values with zeros."""
        return tuple(name not in self.features for name in NAMES)


class Predictor(Protocol):
    def predict(self, item: InferenceInput) -> Prediction:
        """Return a calibrated score for exactly this immutable snapshot and bundle."""
        ...


class InvalidPrediction(ValueError):
    """Corrupt output must stop processing rather than be treated as a missing model."""


def probability(value) -> bool:
    return type(value) in (float, int) and 0 <= value <= 1 and isfinite(value)


# Never enqueue unbounded work. A late adapter can finish pure computation, but
# receives neither a DB connection nor a lease. The caller alone commits results.
_POOL = ThreadPoolExecutor(max_workers=8, thread_name_prefix="assessment")
_SLOTS = BoundedSemaphore(8)
# Bound admission separately. A pending caller holds no connection, and cannot
# submit a task until a compute slot is available within its original deadline.
_WAITERS = BoundedSemaphore(16)


def bounded_call[T](deadline: float, call: Callable[[], T]) -> T:
    if deadline <= monotonic():
        raise TimeoutError()
    if not _SLOTS.acquire(blocking=False):
        if not _WAITERS.acquire(blocking=False):
            raise TimeoutError()
        try:
            if not _SLOTS.acquire(timeout=max(0, deadline - monotonic())):
                raise TimeoutError()
        finally:
            _WAITERS.release()
    try:
        if deadline <= monotonic():
            raise TimeoutError()
        future = _POOL.submit(call)
    except BaseException:
        _SLOTS.release()
        raise
    future.add_done_callback(lambda _: _SLOTS.release())
    try:
        value = future.result(timeout=max(0, deadline - monotonic()))
        if monotonic() >= deadline:
            raise TimeoutError()
        return value
    finally:
        future.cancel()


def infer(predictor: Predictor, deployment: Deployment, snapshot_id: UUID, url: str,
          html: str | None, deadline: float) -> tuple[InferenceInput, Prediction]:
    """Check the pinned identity, schema shape and score. Never mix B1 and B3 scores."""
    def run():
        # The registry resolves the pinned object once, inside predict.
        if not isinstance(predictor, Registry) and not is_ready(predictor, deployment):
            raise RuntimeError("Bundle unavailable")
        full = deployment.mode == "B3"
        values, reason = snapshot_features(url, html if full else None)
        if ((full and reason) or tuple(values) != (NAMES if full else A)
                or any(not isfinite(v) for v in values.values())):
            raise RuntimeError("Feature coverage unavailable")
        item = InferenceInput(snapshot_id, deployment, url, MappingProxyType(values), deadline)
        return item, predictor.predict(item)

    item, result = bounded_call(deadline, run)
    if (not isinstance(result, Prediction) or result.snapshot_id != snapshot_id
            or result.bundle != deployment.bundle or not probability(result.score)):
        raise InvalidPrediction()
    return item, result


class Registry:
    """One active artifact per mode and worker. Never cache DB authorization."""

    def __init__(self, root: str, env: str):
        self.root = Path(root)
        self.env = env
        self._cache: dict[str, tuple[Identity, Loaded]] = {}
        self._locks = {mode: Lock() for mode in ("B1", "B3")}

    def resolve(self, identity: Identity) -> Loaded:
        # Called after a fresh DB check. No SQL connections held over disk/model I/O.
        with self._locks[identity.mode]:
            entry = self._cache.get(identity.mode)
            if entry is not None and entry[0] == identity and entry[1].unchanged():
                return entry[1]
            loaded = load(self.root, identity, self.env)
            self._cache[identity.mode] = (identity, loaded)
            return loaded

    def warm(self, engine):
        # A missing DB, invalid artifact or absent optional ML dependency must
        # leave liveness, history, administration and the other mode available.
        for mode in ("B1", "B3"):
            try:
                with engine.connect() as conn:
                    active = select_deployment(conn, mode)
                if active:
                    self.resolve(Identity.pinned(active))
            except Exception:
                continue

    def predict(self, item: InferenceInput):
        model = self.resolve(Identity.pinned(item.deployment))
        if monotonic() >= item.deadline:
            raise TimeoutError()
        score = model.score(item.url, item.features)
        return Prediction(item.snapshot_id, item.deployment.bundle, score)


def is_ready(predictor, deployment, fallback=None):
    if isinstance(predictor, Registry):
        predictor.resolve(Identity.pinned(deployment))
        return True
    probe = getattr(predictor, "ready", fallback)
    return (predictor is not None and callable(probe)
            and probe(deployment.bundle, deployment.artifact_hash, deployment.schema,
                      deployment.extractor, deployment.calibration) is True)
