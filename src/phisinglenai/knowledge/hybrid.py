"""Offline, hint-only retrieval for a closed Vietnamese query vocabulary.

Build the dense table outside assessment. Nothing here can upload user text, set
an event fact, authorize a citation or store a session. Index lifetime is local.
"""

import itertools
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

RELEASE = "VN-SCOPE-5"
PRIORITY = frozenset(("INVEST", "JOB", "RECOVERY"))
ENCODER = "gemini-embedding-2"
STRATEGIES = frozenset(("hybrid", "sparse", "dense", "rules"))
STOP = frozenset(
    [
        "toi",
        "minh",
        "em",
        "tui",
        "to",
        "tau",
        "chau",
        "ho",
        "cho",
        "vay",
        "roi",
        "voi",
        "no",
        "nhe",
        "nay",
        "do",
        "ay",
        "cua",
        "mot",
    ]
)
RRF = 8


def fold(s):
    folded = unicodedata.normalize("NFD", s.casefold().replace("đ", "d"))
    return " ".join(re.findall("[a-z0-9]+", "".join(c for c in folded if not unicodedata.combining(c))))


def terms(text):
    parts = fold(text).split()
    yield from (p for p in parts if p not in STOP)
    yield from (l + "_" + r for l, r in itertools.pairwise(parts) if l not in STOP and r not in STOP)


def _read(path):
    return json.loads(path.read_text(encoding="utf8"))


def _hash(data):
    return sha256(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def _order(scores):
    return sorted(scores, key=lambda k: (-scores[k], k))


@dataclass(frozen=True)
class Retrieval:
    status: str
    codes: tuple[str, ...] = ()
    sparse: tuple[str, ...] = ()
    dense: tuple[str, ...] = ()
    profiles: tuple[str, ...] = ()
    epoch: int = 0


class Hybrid:
    """Rank synthetic draft hints. A real guide must go through the source registry separately."""

    def __init__(self, directory: Path, *, offline_fixture=False):
        self.enabled = False
        self.epoch = 0
        self.revoked = set()
        if offline_fixture is not True:
            return
        raw = _read(directory / "cards.json")
        profiles = _read(directory / "queries.json")
        index = _read(directory / "index.json")
        if (
            any(x["edition"] != RELEASE for x in (raw, profiles, index))
            or raw["status"] != "DRAFT_LOCAL"
            or raw["kind"] != "SYNTHETIC_HINT_ONLY"
            or index["model"] != ENCODER
            or index["dimensions"] != 768
            or index["normalized"] != "L2"
        ):
            raise ValueError("wrong release or embedding contract")
        self.cards = {c["code"]: c for c in raw["cards"]}
        queries = {q["id"]: q for q in profiles["profiles"]}
        targets = {k: c["text"] for k, c in self.cards.items()}
        controls = {c["topic"]: c["text"] for c in profiles["controls"]}
        targets.update(controls)
        self.topic = {k: c["topic"] for k, c in self.cards.items()}
        self.topic.update({k: k for k in controls})
        payload = (
            list(targets),
            list(queries),
            ["title: none | text: " + s for s in targets.values()]
            + ["task: search result | query: " + q["text"] for q in queries.values()],
        )
        self.matrix = index["scores"]
        if (
            len(self.cards) != 12
            or len(controls) != 9
            or len(queries) != 36
            or len(targets) != 21
            or set(self.matrix) != queries.keys()
            or set(self.topic.values()) != PRIORITY | controls.keys()
            or index["batch"]["status"] != 200
            or index["batch"]["received"] != len(payload[2])
            or _hash(payload) != index["payload_sha256"]
        ):
            raise ValueError("inconsistent retrieval corpus")
        for row in self.matrix.values():
            if row.keys() != targets.keys() or not all(
                type(x) in (float, int) and -1 <= x <= 1 for x in row.values()
            ):
                raise ValueError("invalid cosine matrix")
        self.aliases = defaultdict(set)
        for q in queries.values():
            for a in q["aliases"]:
                self.aliases[tuple(fold(a).split())].add(q["id"])
        self.longest = max(map(len, self.aliases))
        docs = {
            k: Counter(terms(s + " " + " ".join(self.cards.get(k, {}).get("phrases", []))))
            for k, s in targets.items()
        }
        self.mean = sum(d.total() for d in docs.values()) / len(docs)
        df = Counter(token for d in docs.values() for token in d)
        self.postings = defaultdict(dict)
        for code, doc in docs.items():
            norm = 1.2 * (0.25 + 0.75 * doc.total() / self.mean)
            for token, freq in doc.items():
                idf = math.log1p((len(docs) - df[token] + 0.5) / (df[token] + 0.5))
                self.postings[token][code] = idf * 2.2 * freq / (freq + norm)
        self.enabled = True

    def revoke(self, code):
        if self.enabled and code in self.topic:
            self.revoked.add(code)
            self.epoch += 1

    def _project(self, text):
        # A paraphrase can fire once. Long spans outweigh incidental common words.
        parts = tuple(fold(text).split())
        weights = {}
        for i in range(len(parts)):
            for j in range(min(len(parts) - i, self.longest), 0, -1):
                hits = self.aliases.get(parts[i : i + j])
                if hits:
                    for q in sorted(hits):
                        weights[q] = max(weights.get(q, 0), j * j)
                    break
        return weights

    def rank(self, text, *, strategy="hybrid", allowed=None):
        if not self.enabled or strategy == "rules":
            return Retrieval("OFF")
        if (
            strategy not in STRATEGIES
            or not isinstance(text, str)
            or len(text) > 500
            or (
                allowed is not None
                and (
                    not isinstance(allowed, (set, frozenset))
                    or not allowed.issubset(set(self.topic.values()))
                )
            )
        ):
            return Retrieval("ERROR")
        pool = [
            k
            for k, group in self.topic.items()
            if k not in self.revoked and (allowed is None or group in allowed)
        ]
        if not pool:
            return Retrieval("REVOKED" if self.revoked and allowed != set() else "MISS")
        sparse = defaultdict(float)
        dense = {}
        weights = {}
        if strategy != "dense":
            for t in sorted(set(terms(text))):
                for code, score in self.postings.get(t, {}).items():
                    if code in pool:
                        sparse[code] += score
        if strategy != "sparse":
            weights = self._project(text)
            if weights:
                total = sum(weights.values())
                for code in pool:
                    # Weighted mean of exact cosines, not a vector for the raw turn.
                    score = math.fsum(self.matrix[q][code] * w for q, w in weights.items()) / total
                    if score >= 0.68:
                        dense[code] = score
        left, right = _order(sparse)[:10], _order(dense)[:10]
        fused = defaultdict(float)
        for codes in (left, right):
            for i, k in enumerate(codes, 1):
                fused[k] += 1 / (RRF + i)
        top = tuple(_order(fused)[:5])
        return Retrieval(
            "HINT" if top else "MISS",
            top,
            tuple(left[:5]),
            tuple(right[:5]),
            tuple(sorted(weights)),
            self.epoch,
        )

    def hints(self, result, topic, *, current=False, authorized=False):
        """Recheck scope and epoch. Never return a publishable guide or user-facing citation."""
        if (
            not self.enabled
            or current is not True
            or authorized is not True
            or topic not in PRIORITY
            or result.status != "HINT"
            or result.epoch != self.epoch
        ):
            return ()
        return tuple(
            code
            for code in result.codes
            if code in self.cards and code not in self.revoked and self.topic[code] == topic
        )

    def grounded(self, result, topic, evidence, *, current=False, authorized=False):
        """Final candidates must match independently asserted in-scope predicates.

        This is a context consistency check, never an authorization to publish.
        A revoked code cannot be replaced with the opposite proposition.
        """
        if (
            not isinstance(evidence, (set, frozenset))
            or not evidence
            or len(evidence) > 2
            or not self.enabled
            or any(self.topic.get(k) != topic for k in evidence)
        ):
            return ()
        candidates = self.hints(result, topic, current=current, authorized=authorized)
        return tuple(code for code in candidates if code in evidence)
