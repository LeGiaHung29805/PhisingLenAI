"""Tiny, hand-authored serialization fixtures. No training or private artifacts in CI."""
import json
from uuid import uuid4

from phisinglenai.features.schema import A, NAMES
from phisinglenai.inference.bundle import (
    Manifest, PREPROCESS, WEIGHT_FILE, digest, encode, environment, feature_identity,
)


def forest():
    import numpy as np
    from phisinglenai.inference.b1 import HEADER, NODE, TREES, counts

    index = int(counts("https://example.org/").indices[0])
    # All 400 trees use one numeric feature. Two distinct posterior probabilities.
    nodes = np.zeros(3 * TREES, dtype=NODE)
    nodes["left"] = nodes["right"] = nodes["feature"] = -1
    nodes["value"][1::3] = .2
    nodes["value"][2::3] = .8
    roots = np.arange(0, len(nodes) + 1, 3, dtype="<i4")
    nodes["feature"][::3] = 0
    nodes["value"][::3] = 20
    nodes["left"][::3] = roots[:-1] + 1
    nodes["right"][::3] = roots[:-1] + 2
    return b"".join([
        HEADER.pack(b"PLA1", 1, len(nodes)), np.asarray([index], "<i4").tobytes(),
        np.ones(1, "<f4").tobytes(), np.zeros(28, "<f8").tobytes(), np.ones(28, "<f8").tobytes(),
        np.asarray([.4, .25] + [0.] * 27 + [.1], "<f8").tobytes(), roots.tobytes(), nodes.tobytes(),
    ])


def catboost_file(path, width=62):
    from catboost import CatBoostClassifier

    features = [dict(borders=[10.] if i == 0 else [], feature_id="", feature_index=i,
                     flat_feature_index=i, has_nans=False, nan_value_treatment="AsIs") for i in range(width)]
    split = dict(border=10., float_feature_index=0, split_index=0, split_type="FloatFeature")
    classes = dict(class_label_type="Integer", class_to_label=[0, 1], classes_count=2, class_names=[0, 1])
    document = dict(features_info=dict(float_features=features),
                    oblivious_trees=[dict(leaf_values=[-1., 1.], leaf_weights=[1, 1], splits=[split])],
                    scale_and_bias=[1., [0.]], model_info={"class_params": json.dumps(classes)})
    source = path.with_suffix(".json")
    source.write_text(json.dumps(document))
    CatBoostClassifier().load_model(str(source), format="json").save_model(str(path))


def write_manifest(folder, data):
    blob = encode(data)
    (folder / "manifest.json").write_bytes(blob)
    return Manifest.model_validate_json(blob).identity(digest(blob))


def make(root, mode, *, width=62, **overrides):
    folder = root / ("fixture-" + mode + "-" + uuid4().hex)
    folder.mkdir(parents=True)
    weights = folder / WEIGHT_FILE[mode]
    if mode == "B1":
        weights.write_bytes(forest())
        calibration = dict(kind="logistic", linear=1., forest=2., intercept=-1.)
    else:
        catboost_file(weights, width)
        calibration = dict(kind="platt", slope=1.5, intercept=-.2)
    schema, extractor = feature_identity()
    data = dict(format="phisinglenai-1", bundle=folder.name, mode=mode, run_id="fixture",
                source_revision="a" * 40, dataset_revision="b" * 40, split_sha256="c" * 64,
                schema_sha256=schema, extractor_sha256=extractor, status="RESEARCH_ONLY",
                confirmation=None, preprocessing=PREPROCESS[mode], runtime=environment(mode),
                features=list(A if mode == "B1" else NAMES), threshold=.7, calibration=calibration,
                weights_sha256=digest(weights.read_bytes()), source_sha256=digest(weights.read_bytes()))
    return write_manifest(folder, data | overrides)
