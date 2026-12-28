# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#   "numpy==2.1.3", "scipy==1.15.3", "scikit-learn==1.6.1", "joblib==1.5.3",
#   "catboost==1.2.10", "selectolax==1.0.2", "rapidfuzz==4.0.1", "tldextract==5.4.0",
#   "pydantic>=2.11,<3", "idna==3.22"
# ]
# ///
"""One-way offline export of private run 016. Never import in the service."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
import sys
from urllib.parse import urlsplit

import joblib
import numpy as np
from catboost import CatBoostClassifier
from scipy.sparse import hstack
from scipy.special import expit, logit
from sklearn.feature_extraction.text import HashingVectorizer

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from phisinglenai.features.web import extract, normalize
from phisinglenai.inference.b1 import HEADER, NODE, TREES
from phisinglenai.inference.bundle import RESEARCH_016, WEIGHT_FILE, digest, encode, feature_identity


def write_binary(path, estimators):
    mask, tf, scaler, svm, trees = estimators
    if (mask.dtype != bool or mask.shape != (2**21,) or len(trees) != TREES
            or not all(list(model.classes_) == [0, 1] for model in (svm, trees))
            or tf.idf_.dtype != np.float32 or not tf.sublinear_tf or tf.norm != "l2"
            or scaler.n_features_in_ != 28 or trees.n_features_in_ != 28
            or svm.n_features_in_ != mask.sum() + 28):
        raise ValueError("Unexpected run 016 architecture")
    offsets = np.cumsum([0] + [t.tree_.node_count for t in trees])
    with path.open("xb") as stream:
        stream.write(HEADER.pack(b"PLA1", mask.sum(), offsets[-1]))
        for data, dtype in ((np.flatnonzero(mask), "<i4"), (tf.idf_, "<f4"), (scaler.mean_, "<f8"),
                            (scaler.scale_, "<f8"), (svm.coef_, "<f8"), (svm.intercept_, "<f8"),
                            (offsets, "<i4")):
            stream.write(data.astype(dtype).tobytes())
        for estimator, start in zip(trees, offsets[:-1], strict=True):
            t = estimator.tree_
            nodes = np.empty(t.node_count, dtype=NODE)
            leaf = t.children_left == -1
            nodes["left"] = np.where(leaf, -1, start + t.children_left)
            nodes["right"] = np.where(leaf, -1, start + t.children_right)
            nodes["feature"] = np.where(leaf, -1, t.feature)
            nodes["value"] = np.where(leaf, t.value[:, 0, 1], t.threshold)
            stream.write(nodes.tobytes())


def reference(saved, cbm):
    """Compare original 1.6.1 estimators, including each B1 margin, on synthetic snapshots."""
    urls = ["https://example.org/", "https://tên-miền.example/Đăng-nhập",
            "http://192.0.2.2:8000/test", "https://[2001:db8::1]/a",
            "https://EXAMPLE.org/a%2Fb?x=1#discard", "https://example.org/a%2Fb?y=22",
            "https://example.org/" + "abc-" * 100, "https://a.b.example.net/path/123",
            "https://example.edu.vn/tin-tức", "http://example.test",
            "https://example.net/verify", "https://example.com.vn/terms"]
    html = ["<p>Chính sách bảo mật</p>", '<form><input type="password"></form>',
            "<title>Example</title><a href='/'>Home</a>",
            '<form><input type="text" name="otp"></form>']
    texts, vectors = [], []
    rows = []
    for i, url in enumerate(urls):
        canonical, host = normalize(url)
        texts.append(host + " " + urlsplit(canonical).path)
        page = html[i % len(html)]
        vectors.append(extract(canonical, page)[-1])
        rows.append(dict(url=url, html=page))
    abc = np.asarray(vectors, dtype=np.float32)
    a = abc[:, :28]
    keep, tf, scaler, svm, trees = saved["b1"]
    lexical = HashingVectorizer(analyzer="char", ngram_range=(2, 5), n_features=2**21,
                                norm=None, alternate_sign=False, dtype=np.float32).transform(texts)
    text = tf.transform(lexical[:, keep])
    scaled = np.clip(scaler.transform(a), -5, 5) * .12
    x = hstack([text, scaled], format="csr")
    # Parallel aggregation can change the last bit of the golden predictions.
    # Preserve the fitted estimators and sum tree outputs in index order.
    trees.set_params(n_jobs=1)
    margins = np.column_stack((svm.decision_function(x), trees.predict_proba(a)[:, 1]))
    p = saved["logistic"].predict_proba(margins)[:, 1]
    model = CatBoostClassifier()
    model.load_model(blob=cbm, format="cbm")
    raw = model.predict_proba(abc, thread_count=1)[:, 1]
    q = expit(saved["b3"]["slope"] * logit(np.clip(raw, 1e-7, 1-1e-7)) + saved["b3"]["intercept"])
    for i, row in enumerate(rows):
        vector = text[i]
        row.update(features=abc[i].tolist(), margins=margins[i].tolist(), scaled=scaled[i].tolist(),
                   indices=vector.indices.tolist(), tfidf=vector.data.tolist(), raw=raw[i],
                   b1=p[i], b3=q[i])
    return rows


def export(source, destination):
    if destination.resolve().is_relative_to(REPO):
        raise ValueError("Choose a new private directory outside the repository")
    binary, cbm = (source / "research016.joblib").read_bytes(), (source / "frozen016.cbm").read_bytes()
    # Never replace this allowlist with an argument, sidecar or DB-supplied hash.
    if digest(binary) != RESEARCH_016["B1"] or digest(cbm) != RESEARCH_016["B3"]:
        raise ValueError("Run 016 integrity check failed")
    saved = joblib.load(BytesIO(binary))
    del binary
    if (saved["status"] != "RESEARCH_ONLY" or saved["extractor"] != feature_identity()[1]
            or saved["b3"]["cbm_sha"] != digest(cbm) or list(saved["logistic"].classes_) != [0, 1]):
        raise ValueError("Invalid run metadata")
    destination.mkdir(mode=0o700)
    for mode in ("B1", "B3"):
        (destination / f"run016-{mode}").mkdir()
    write_binary(destination / "run016-B1" / WEIGHT_FILE["B1"], saved["b1"])
    (destination / "run016-B3" / WEIGHT_FILE["B3"]).write_bytes(cbm)
    linear, forest = saved["logistic"].coef_[0]
    meta = dict(
        B1=dict(kind="logistic", linear=linear, forest=forest, intercept=saved["logistic"].intercept_[0]),
        B3=dict(kind="platt", slope=saved["b3"]["slope"], intercept=saved["b3"]["intercept"]),
        thresholds=saved["thresholds"],
    )
    (destination / "calibration.json").write_bytes(encode(meta))
    (destination / "reference.json").write_bytes(encode(reference(saved, cbm)))
    for path in sorted(destination.rglob("*")):
        if path.is_file():
            print(path.name, digest(path.read_bytes()))


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    export(args.source, args.destination)
