"""Content-addressed model manifests. Only local, owner-provisioned artifacts are eligible."""
from dataclasses import dataclass
from hashlib import sha256
from importlib.metadata import version
from importlib.resources import files
import json
import re
from pathlib import Path
import stat
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from phisinglenai.features.schema import A, NAMES

Hash = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Revision = Annotated[str, Field(pattern=r"^[a-f0-9]{40}$")]
Token = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")]
Count = Annotated[int, Field(ge=0)]
PREPROCESS = {
    "B1": "float32-A28+host-path-char2-5-hash21-positive-min2-tfidf-log-l2-zclip5-x0.12-v1",
    "B3": "float32-F07-catboost-cbm-logit-clip1e-7-v1",
}
WEIGHT_FILE = {"B1": "linear-forest.bin", "B3": "catboost.cbm"}
EXPORTED_B1_016 = "75ccc24a5a28a91e9dcec7e08ed32bc7541d0425c60375e6233bc8a3f1247b38"
RESEARCH_016 = {
    "B1": "d6cdc6e59ee3deb7ad2bbe5d036762d37120e2c873d9bf484cd4c3e8328443b3",
    "B3": "3695ef3787a1bbfad2f5ff1d1214b20de6f3f8738965cd355366fa91d2df4e4b",
}


def digest(blob):
    return sha256(blob).hexdigest()


def encode(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def environment(mode):
    packages = ["numpy", "scipy", "tldextract", "selectolax", "rapidfuzz", "idna",
                "scikit-learn" if mode == "B1" else "catboost"]
    return {name: version(name) for name in packages} | {
        "psl": digest(files("tldextract").joinpath(".tld_set_snapshot").read_bytes())
    }


def feature_identity():
    directory = files("phisinglenai.features")
    return tuple(digest(directory.joinpath(name).read_bytes()) for name in ("schema.json", "web.py"))


class Strict(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False, frozen=True)


class Logistic(Strict):
    kind: Literal["logistic"]
    linear: float
    forest: float
    intercept: float


class Platt(Strict):
    kind: Literal["platt"]
    slope: float = Field(gt=0)
    intercept: float


class Counts(Strict):
    tp: Count
    fp: Count
    tn: Count
    fn: Count

    def passed(self):
        return (self.tp + self.fn > 0 and 5 * self.tp >= 4 * (self.tp + self.fn)
                and 50 * self.fp < self.fp + self.tn)


class Confirmation(Strict):
    report_sha256: Hash
    split_sha256: Hash
    independent_groups: Literal[True]
    international: Counts
    vietnam: Counts
    routed_international: Counts
    routed_vietnam: Counts

    def passed(self):
        return all(part.passed() for part in (self.international, self.vietnam,
                                               self.routed_international, self.routed_vietnam))


class Manifest(Strict):
    format: Literal["phisinglenai-1"]
    bundle: Token
    mode: Literal["B1", "B3"]
    run_id: Token
    status: Literal["RESEARCH_ONLY", "RELEASE"]
    source_revision: Revision
    dataset_revision: Revision
    split_sha256: Hash
    source_sha256: Hash
    weights_sha256: Hash
    schema_sha256: Hash
    extractor_sha256: Hash
    features: list[str]
    preprocessing: str
    runtime: dict[str, str]
    threshold: float = Field(gt=0, lt=1)
    calibration: Annotated[Logistic | Platt, Field(discriminator="kind")]
    confirmation: Confirmation | None

    def identity(self, manifest_hash):
        return Identity(self.bundle, self.mode, manifest_hash, self.schema_sha256,
                        self.extractor_sha256, digest(encode(self.calibration.model_dump())),
                        f"{self.bundle}/manifest.json")

    def check(self, identity, env):
        full = self.mode == "B3"
        if (self.identity(identity.artifact_hash) != identity
                or feature_identity() != (identity.schema, identity.extractor)
                or self.preprocessing != PREPROCESS[self.mode]
                or self.runtime != environment(self.mode)
                or tuple(self.features) != (NAMES if full else A)
                or isinstance(self.calibration, Platt) != full
                or (full and self.source_sha256 != self.weights_sha256)):
            raise ValueError("Incompatible model identity")
        if self.status == "RESEARCH_ONLY":
            if env not in ("test", "replay") or self.confirmation is not None:
                raise ValueError("Research bundle restricted to isolated replay")
        elif (self.run_id == "016" or self.source_sha256 in RESEARCH_016.values()
              or self.weights_sha256 in (EXPORTED_B1_016, RESEARCH_016["B3"])
              or not self.confirmation or not self.confirmation.passed()
              or self.confirmation.split_sha256 == self.split_sha256):
            raise ValueError("Missing independent confirmation")


@dataclass(frozen=True)
class Identity:
    bundle: str
    mode: str
    artifact_hash: str
    schema: str
    extractor: str
    calibration: str
    artifact_uri: str

    @classmethod
    def pinned(cls, deployment):
        return cls(deployment.bundle, deployment.mode, deployment.artifact_hash, deployment.schema,
                   deployment.extractor, deployment.calibration, deployment.artifact_uri)


def stamp(path):
    info = path.lstat()
    if (stat.S_ISLNK(info.st_mode) or (stat.S_ISREG(info.st_mode) and info.st_nlink != 1)
            or getattr(info, "st_file_attributes", 0)
            & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError("Links are not allowed")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def checked(path, maximum, expected):
    before = stamp(path)
    if not path.is_file() or not 0 < before[2] <= maximum:
        raise ValueError("Invalid model file")
    with path.open("rb") as stream:
        blob = stream.read(before[2] + 1)
    if before != stamp(path) or digest(blob) != expected:
        raise ValueError("Model integrity error")
    return blob, before


@dataclass(frozen=True, repr=False)
class Loaded:
    manifest: Manifest
    model: object
    stamps: tuple

    def unchanged(self):
        return all(stamp(path) == original for path, original in self.stamps)

    def score(self, url, values):
        import numpy as np
        names = A if self.manifest.mode == "B1" else NAMES
        if tuple(values) != names:
            raise ValueError("Feature order mismatch")
        numeric = np.asarray(list(values.values()), dtype=np.float32)
        if numeric.shape != (len(names),) or not np.isfinite(numeric).all():
            raise ValueError("Invalid input")
        return self.model.score(url, numeric, self.manifest.calibration)


def load(root: Path, identity: Identity, env: str):
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", identity.bundle)
            or identity.artifact_uri != f"{identity.bundle}/manifest.json"):
        raise ValueError("Invalid local artifact URI")
    folder = root / identity.bundle
    stamp(root)
    stamp(folder)
    if folder.resolve(strict=True).parent != root.resolve(strict=True):
        raise ValueError("Model directory outside root")
    path = folder / "manifest.json"
    raw, first = checked(path, 32768, identity.artifact_hash)
    manifest = Manifest.model_validate_json(raw)
    if encode(manifest.model_dump()) != raw:
        raise ValueError("Noncanonical manifest")
    manifest.check(identity, env)
    weights = folder / WEIGHT_FILE[manifest.mode]
    full = manifest.mode == "B3"
    blob, second = checked(weights, (16 if full else 256) * 1024**2, manifest.weights_sha256)
    if full:
        from .b3 import B3
        model = B3.load(blob)
    else:
        from .b1 import B1
        model = B1.load(blob)
    return Loaded(manifest, model, ((path, first), (weights, second)))
