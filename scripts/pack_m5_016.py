"""Bind the isolated 016 export to the locked serving runtime. No DB writes."""
from argparse import ArgumentParser
import json
from pathlib import Path

from phisinglenai.features.schema import A, NAMES
from phisinglenai.inference.bundle import (
    EXPORTED_B1_016, Manifest, PREPROCESS, RESEARCH_016, WEIGHT_FILE, digest, encode, environment, feature_identity, load,
)

WEIGHTS = {"B1": EXPORTED_B1_016, "B3": RESEARCH_016["B3"]}
CALIBRATION = "bafbce8ca703af22649d0bfec9599abbbb76351f2642d87d406764852fe9eee2"
FEATURES = ("47394e147c12a4274251e89e6f02df2913f7698e2fdb3848c85ffda0cd6bccc5",
            "434367634ddbda1914dc3518427023ffcd6c4760ff242c5ddec67fd47b64da76")


def pack(root):
    if not root.is_absolute() or root.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Expected a private directory outside the repository")
    metadata = (root / "calibration.json").read_bytes()
    if digest(metadata) != CALIBRATION or feature_identity() != FEATURES:
        raise ValueError("Calibration or extractor mismatch")
    meta = json.loads(metadata)
    for mode in ("B1", "B3"):
        folder = root / f"run016-{mode}"
        if folder.resolve().parent != root.resolve() or digest((folder / WEIGHT_FILE[mode]).read_bytes()) != WEIGHTS[mode]:
            raise ValueError("Export does not match 016")
        manifest = Manifest(
            format="phisinglenai-1", run_id="016", status="RESEARCH_ONLY", mode=mode, bundle=folder.name,
            source_revision="9c2852984ac120ceae62b562e0d8bea9d91b21bb",
            dataset_revision="eca603e0ecd4f698f8d4d226c088659e72681239",
            split_sha256=("dc543caa2412db6f1f97874caf3aed44f29763d9a70b8a136250bd3a3c8cc2a9"
                          if mode == "B1" else
                          "080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44"),
            source_sha256=RESEARCH_016[mode], weights_sha256=WEIGHTS[mode],
            schema_sha256=FEATURES[0], extractor_sha256=FEATURES[1],
            features=list(A if mode == "B1" else NAMES), preprocessing=PREPROCESS[mode],
            runtime=environment(mode), threshold=meta["thresholds"][mode.lower()],
            calibration=meta[mode], confirmation=None,
        )
        blob = encode(manifest.model_dump())
        with (folder / "manifest.json").open("xb") as stream:
            stream.write(blob)
        identity = manifest.identity(digest(blob))
        load(root, identity, "replay")
        print(identity.bundle, identity.artifact_hash)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("root", type=Path)
    pack(parser.parse_args().root)
