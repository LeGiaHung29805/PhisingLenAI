"""Read-only B1 weights. No Python object deserialization or estimator fitting."""
from dataclasses import dataclass
from functools import cached_property
from urllib.parse import urlsplit
import struct

import numpy as np
from scipy.sparse import csr_matrix
from scipy.special import expit
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize as l2_normalize

from phisinglenai.features.schema import A
from phisinglenai.features.web import normalize, url_features

REFERENCE = "https://example.org/"
HASH_SIZE = 2**21
TREES = 400
HEADER = struct.Struct("<4sII")
NODE = np.dtype([("left", "<i4"), ("right", "<i4"), ("feature", "<i4"), ("value", "<f8")])
LEXICAL = HashingVectorizer(analyzer="char", ngram_range=(2, 5), n_features=HASH_SIZE,
                            norm=None, alternate_sign=False, dtype=np.float32)


def counts(url):
    canonical, host = normalize(url)
    return LEXICAL.transform([host + " " + urlsplit(canonical).path])


@dataclass(frozen=True, repr=False)
class B1:
    kept: np.ndarray
    idf: np.ndarray
    mean: np.ndarray
    scale: np.ndarray
    linear: np.ndarray
    bias: float
    roots: np.ndarray
    nodes: np.ndarray

    @classmethod
    def load(cls, blob: bytes):
        magic, width, size = HEADER.unpack_from(blob)
        if magic != b"PLA1" or not 0 < width <= HASH_SIZE or not TREES <= size <= 10_000_000:
            raise ValueError("Invalid B1 dimensions")
        pos = HEADER.size

        def read(dtype, n):
            nonlocal pos
            data = np.frombuffer(blob, dtype=dtype, count=n, offset=pos)
            pos += data.nbytes
            return data

        kept, idf = read("<i4", width), read("<f4", width)
        mean, scale = read("<f8", len(A)), read("<f8", len(A))
        linear, bias = read("<f8", width + len(A)), read("<f8", 1)
        offsets, nodes = read("<i4", TREES + 1), read(NODE, size)
        if (pos != len(blob) or not 0 <= kept[0] <= kept[-1] < HASH_SIZE
                or np.any(kept[1:] <= kept[:-1]) or np.any(idf < 1) or np.any(scale <= 0)
                or not all(np.isfinite(a).all() for a in (idf, mean, scale, linear, bias, nodes["value"]))
                or offsets[0] != 0 or offsets[-1] != size or np.any(offsets[1:] <= offsets[:-1])):
            raise ValueError("Invalid B1 weights")
        # Topological order prevents cycles. Each tree occupies a disjoint interval.
        for start, stop in zip(offsets[:-1], offsets[1:], strict=True):
            tree = nodes[start:stop]
            branch = tree["feature"] != -1
            leaves = tree[~branch]
            parents = tree[branch]
            if (np.any(parents["feature"] < 0) or np.any(parents["feature"] >= len(A))
                    or np.any(leaves["value"] < 0) or np.any(leaves["value"] > 1)):
                raise ValueError("Invalid split or leaf")
            indices = np.flatnonzero(branch) + start
            for side in ("left", "right"):
                if (np.any(leaves[side] != -1) or np.any(parents[side] <= indices)
                        or np.any(parents[side] >= stop)):
                    raise ValueError("Invalid tree edge")
        return cls(kept, idf, mean, scale, linear, float(bias[0]), offsets[:-1], nodes)

    def vector(self, row, numeric):
        if row.shape != (1, HASH_SIZE) or row.dtype != np.float32:
            raise ValueError("Invalid lexical counts")
        indices = np.searchsorted(self.kept, row.indices)
        keep = self.kept[indices.clip(max=len(self.kept) - 1)] == row.indices
        # Match TfidfTransformer(sublinear_tf=True, norm="l2") in float32.
        selected = indices[keep].astype(np.int32)
        row = csr_matrix((row.data[keep], selected, [0, len(selected)]), shape=(1, len(self.kept)))
        np.log(row.data, out=row.data)
        row.data += 1
        row.data *= self.idf[row.indices]
        row = l2_normalize(row, copy=False)
        scaled = numeric.copy()
        scaled -= self.mean
        scaled /= self.scale
        return row, np.clip(scaled, -5, 5) * .12

    def components(self, row, numeric):
        """Reuse the same sparse transform for the margin and its signed terms."""
        row, scaled = self.vector(row, numeric)
        lexical = row.data @ self.linear[row.indices]
        numeric_weights = self.linear[-len(A):]
        svm = lexical + scaled @ numeric_weights + self.bias
        return float(svm), np.append(scaled * numeric_weights, lexical)

    def forest(self, numeric):
        # Index just the required fields. Finished leaves are never traversed again.
        features, values = self.nodes["feature"], self.nodes["value"]
        left, right = self.nodes["left"], self.nodes["right"]
        active = np.arange(len(self.roots))
        at = self.roots.copy()
        for _ in range(257):
            feature = features[at[active]]
            branch = feature != -1
            if not branch.any():
                return float(values[at].mean())
            active = active[branch]
            nodes = at[active]
            at[active] = np.where(numeric[feature[branch]] <= values[nodes], left[nodes], right[nodes])
        raise ValueError("Excessive tree depth")

    @cached_property
    def reference(self):
        # Constant public reference only. Its lifetime is exactly this loaded bundle.
        url = REFERENCE
        numeric = np.asarray(url_features(url), dtype=np.float32)
        svm, terms = self.components(counts(url), numeric)
        numeric.flags.writeable = terms.flags.writeable = False
        return numeric, svm, self.forest(numeric), terms

    def margins(self, row, numeric):
        row, scaled = self.vector(row, numeric)
        svm = (row.data @ self.linear[row.indices]
               + scaled @ self.linear[-len(A):] + self.bias)
        return float(svm), self.forest(numeric)

    def score(self, url, numeric, calibration):
        return self.score_counts(counts(url), numeric, calibration)

    def score_counts(self, row, numeric, calibration):
        svm, forest = self.margins(row, numeric)
        return float(expit(calibration.linear * svm + calibration.forest * forest
                           + calibration.intercept))
