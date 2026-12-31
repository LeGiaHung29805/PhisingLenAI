"""Optional workstation acceleration for replay. Use NumPy unless explicitly provisioned."""

import ctypes as ct
import os
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from time import monotonic

import numpy as np


@lru_cache(maxsize=1)
def library():
    target = os.environ.get("PLA_REPLAY_TREES")
    if not target or os.environ.get("APP_ENV", "replay") not in {"test", "replay"}:
        return None
    path = Path(target)
    if (
        not path.is_absolute()
        or path.is_symlink()
        or sha256(path.read_bytes()).hexdigest() != os.environ.get("PLA_REPLAY_SHA256")
    ):
        raise ValueError("Invalid native replay module")
    lib = ct.CDLL(str(path.resolve()), winmode=0x800)
    ptr = ct.c_void_p
    for fn, size in [(lib.traverse, 1), (lib.terms, 3)]:
        fn.argtypes = [ptr, ct.c_int, ptr, ct.c_int, ptr] + [ptr] * size
        fn.restype = ct.c_int
    return lib


def _args(model, x):
    from .b1 import NODE

    nodes = model.nodes
    roots = np.ascontiguousarray(model.roots, dtype="<i4")
    vector = np.ascontiguousarray(x, dtype="<f8")
    if (
        nodes.dtype != NODE
        or nodes.ndim != 1
        or not nodes.flags.c_contiguous
        or not 0 < len(nodes) <= 10_000_000
        or not 0 < roots.size <= 400
        or roots.ndim != 1
        or vector.shape != (28,)
    ):
        raise ValueError("Invalid PLA1 dimensions")
    return (
        nodes.ctypes.data_as(ct.c_void_p),
        len(nodes),
        roots.ctypes.data_as(ct.c_void_p),
        len(roots),
        vector.ctypes.data_as(ct.c_void_p),
    )


def forest(model, x):
    lib = library()
    if lib is None:
        return None
    scores = np.empty(len(model.roots), dtype="<f8")
    if lib.traverse(*_args(model, x), scores.ctypes.data):
        raise ValueError("Invalid tree or excessive depth")
    return float(scores.mean())


def contributions(model, x, reference, weights, deadline):
    lib = library()
    if lib is None:
        return None
    if monotonic() >= deadline:
        raise TimeoutError()
    output = np.zeros(28, dtype="<f8")
    base = np.ascontiguousarray(reference, dtype="<f8")
    if (
        weights.shape != (29, 29)
        or weights.dtype != "<f8"
        or not weights.flags.c_contiguous
        or base.shape != (28,)
    ):
        raise ValueError("Invalid TreeSHAP inputs")
    if lib.terms(*_args(model, x), base.ctypes.data, weights.ctypes.data, output.ctypes.data):
        raise ValueError("Invalid tree or excessive depth")
    if monotonic() >= deadline:
        raise TimeoutError()
    return output / len(model.roots)
