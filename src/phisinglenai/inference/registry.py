"""M3 serving boundary. Only a test host can inject predictors until M5."""
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from math import isfinite
from threading import BoundedSemaphore
from time import monotonic
from types import MappingProxyType
from typing import Protocol
from uuid import UUID

from phisinglenai.assessment.service import Deployment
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
    def ready(self, bundle: str, artifact_hash: str, schema: str, extractor: str,
              calibration: str) -> bool: ...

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


def bounded_call[T](deadline: float, call: Callable[[], T]) -> T:
    if deadline <= monotonic() or not _SLOTS.acquire(blocking=False):
        raise TimeoutError()
    try:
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
        if predictor.ready(deployment.bundle, deployment.artifact_hash, deployment.schema,
                           deployment.extractor, deployment.calibration) is not True:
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
