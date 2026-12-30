"""Replay optimizations for the validated, read-only B1 model. No training."""

from optimize import change


def apply(files):
    registry = "inference/registry.py"
    # Do not hold a per-model mutex across two filesystem lookups on a hot
    # cache hit. Still validate both stamps and re-check entry identity.
    change(
        files,
        registry,
        "        with self._locks[identity.mode]:",
        """        if self.env == "replay":
            entry = self._cache.get(identity.mode)
            if entry is not None and entry[0] == identity and entry[1].unchanged():
                if self._cache.get(identity.mode) is entry:
                    return entry[1]
        with self._locks[identity.mode]:""",
    )
    # The raw ngram counts are local to one immutable InferenceInput. XAI
    # recomputes the transform, contributions and score on the same counts.
    change(
        files,
        registry,
        "from math import isfinite",
        "from functools import cached_property\nfrom math import isfinite",
    )
    change(
        files,
        registry,
        "    @property\n    def missing(self)",
        """    @cached_property
    def lexical_counts(self):
        from .b1 import counts
        return counts(self.url)

    @property
    def missing(self)""",
    )
    change(
        files,
        registry,
        "        score = model.score(item.url, item.features)",
        """        if self.env=="replay" and item.deployment.mode=="B1" and isinstance(model,Loaded):
            score = model.score(item.url, item.features, counts=item.lexical_counts)
        else:
            score = model.score(item.url, item.features)""",
    )
    change(
        files,
        "inference/bundle.py",
        "    def score(self, url, values):",
        "    def score(self, url, values, *, counts=None):",
    )
    change(
        files,
        "inference/bundle.py",
        "        return self.model.score(url, numeric, self.manifest.calibration)",
        """        if counts is not None and self.manifest.mode=="B1":
            return self.model.score_counts(counts, numeric, self.manifest.calibration)
        return self.model.score(url, numeric, self.manifest.calibration)""",
    )
    change(
        files,
        "evidence/explain.py",
        "    return explain_b1(loaded.model, cal, x, counts(item.url), deadline)",
        """    row = vars(item).get("lexical_counts") if hasattr(item,"__dict__") else None
    return explain_b1(loaded.model, cal, x, counts(item.url) if row is None else row, deadline)""",
    )
    # Same scikit-learn analyzer, unsigned hashing, float32 term weights and
    # CSR normalization, without rebuilding an estimator per prediction.
    b1 = "inference/b1.py"
    change(
        files,
        b1,
        "from sklearn.preprocessing import normalize as l2_normalize",
        "from sklearn.feature_extraction import FeatureHasher\nfrom sklearn.utils.sparsefuncs_fast import inplace_csr_row_normalize_l2",
    )
    change(
        files,
        b1,
        "def counts(url):",
        """_ANALYZE = LEXICAL.build_analyzer()
_HASHER = FeatureHasher(input_type="string", n_features=HASH_SIZE, alternate_sign=False, dtype=np.float32)


def counts(url):""",
    )
    change(
        files,
        b1,
        '    return LEXICAL.transform([host + " " + urlsplit(canonical).path])',
        '    return _HASHER.transform([_ANALYZE(host + " " + urlsplit(canonical).path)])',
    )
    change(
        files,
        b1,
        "        row = l2_normalize(row, copy=False)",
        "        inplace_csr_row_normalize_l2(row)",
    )
